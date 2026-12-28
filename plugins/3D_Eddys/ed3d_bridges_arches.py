# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Bridges & Arches for IngeTrazo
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
3D Bridges & Arches - masonry arch bridges and viaducts for IngeTrazo
One arch or a long run of them: piers, abutments, face walls, arch rings (brick rings or
stone voussoirs, with a keystone), barrels, deck, parapets with copings, a string course,
pillars at the parapet ends, cutwaters on the piers, end walls and wing walls.

  Arch shapes   Semicircular, segmental, elliptical, pointed (Gothic), Tudor, horseshoe and
                flat (jack) arch.
  Skew          Set a skew angle and the bridge crosses at an angle, the piers and barrels
                running with the road or river underneath, like a railway skew bridge.
  Arch infill   Fill any of the arches with a plain wall - flush or set back - with the door,
                window and fanlight holes already cut, like the railway arches used as workshops,
                garages and shops. Brick it with Brick & Block Studio and put your Period Windows
                and Period Doors in the holes. 'Add infill only' fills more arches afterwards with
                a different front.
  Where         Select a line along the middle of the bridge and it's built along it (and can be
                stretched to fit it); with nothing selected it's built at the middle of the model.

Every piece is its own group, so Scale Studio's Pieces page can lay each one flat on the print
bed: the face walls, the arch rings (one flat piece each, with their joints), the barrels (they
print standing on their end, no supports), the pier sides, deck, parapets and copings...

Sizes are real-world mm, like the other plugins - Scale Studio takes it down to your model
scale. Ctrl+Alt+Shift+B.

Version 1: arches, viaducts, skew arches and arch infill.
Version 1.1: the page tabs on two rows, so they all show at once.
Version 1.2: every piece straight in the bridge's group (not grouped by kind), so Scale Studio lays
each one flat on its own; wing walls in two halves (outer and inner), to brick both sides and glue
back to back.
Version 1.3: the arch rings built into the face walls (one piece); each piece tells Brick & Block
Studio (7.3) which side is its outside - wing wall halves both face out, the infill and pier sides
face the opening - and the hidden pieces (end walls, barrels, deck...) are marked as not walls.
Version 1.4: parapets as one piece with a flat back (wall, pillars and coping together); the end
walls get bricks on their outside.
Version 1.5: coping stones along the sloping tops of the wing walls (half on each half, so each half
keeps its flat back).
Version 1.6: parapets back to pillars and coping standing out both sides, but in two halves like the
wing walls - each half one piece (wall, half the pillars, half the coping) with a flat glue face,
bricked on its own side.
Version 1.7: decorative copings (saddleback, half-round, chamfered or flat, with drip grooves) in one
piece on top of both halves, covering the glue line - on the parapets and the wing walls - and caps
on the pillars; an arch lining, laid out flat beside the bridge, thin enough to warm and bend into
the arch (with brick courses, and the right shape for a skew arch).
Version 1.8: the arch lining plain (to finish as you like); copings made of separate-looking stones
with a recessed joint between them (2.5 x the joint G, at least 20 mm), still one piece; no drip
grooves.
Version 1.9: steel girder bridges - a Bridge type choice (masonry arches or steel girders) and a Steel
girders page: through plate girders, trough floors, box girders and deck girders, on masonry abutments
(with bearing shelves and ballast walls) and piers, one span or several, square or skew. Girders with
rounded, sloped or square ends, stiffeners and rivets, each in two halves split down the web so it lies
flat; the floor with its cross girders or troughs in one piece; bearings; railings on deck girders.
Version 1.10: criss-cross bracing under each span, between the girders - one flat piece per span.
Version 1.11: the "&" in the page tabs shows properly (it showed as "_").
Version 1.12: steel piers for steel bridges of more than one span - trestle towers (legs splayed out, struts
and criss-cross bracing, a cap beam, footings) or steel columns (a pair under each girder end with a cross
beam, knee braces and an X between them). Each frame is one flat piece.
Version 1.13: the Piers choice moved to the Spans & piers page (and Start here), under Spans.
Version 1.14: the bearings are joined to the abutment tops, pier tops or cap beams they sit on (no loose
pads); the steel settings over two pages (Steel girders, Floor & supports), the steel pier sizes on Spans &
piers, and the pages that don't apply hidden; Start here made simple - bridge type, the gap to cross and the
number of spans, abutments and overall length, height and width, skew - showing only what applies.
Version 1.15: Start here's Next button is green, with "Press Next for: ..." beside it naming the next step.
Version 1.16: a Model scale (Place & print, and Start here): type the gap to cross and the overall length
in model mm and the real-world bridge is worked out; the model sizes shown too. Still built full size.
Version 1.17: "Sizes typed in": real-world mm or model mm - in model mm every size box is the size in your
model at the model scale (1:80 first in the list, and a custom scale); the bridge is still built full size
and Scale Studio scales it down.
Version 1.18: the built-full-size warning stands out (amber box, bold).
Version 1.19: the bracing in the steel column frames and trestle bents is the full thickness of the frame,
and the bearings on a column frame are its thickness too - so each frame prints flat whichever face is
down (the braces were half thick and floated when it went down the other way).
Version 1.20: Pier frames - full-thickness braces (one piece), or slim braces with each frame in two halves
split down the middle, the slim braces on each half's glue face (CB sets how slim).
Version 1.21: truss bridges - Warren, Warren with verticals, Pratt (N), lattice girder and bowstring, each
truss side one flat piece; and pictures on Start here: click the bridge you want and it's all filled in.
Version 1.22: long steel pieces cut to fit the print bed (truss sides at a joint where they can be); rivets
along the chords of the trusses.
Version 1.23: Start here works up from the ground - what it crosses (road, railway, river, canal, lane,
valley) and the skew, the gap, the abutments, then the headroom underneath (the height worked out from
it) and the width.
Version 1.24: a gradient for steel bridges - low at the start (CG) climbing in a straight line to full
height (C) at the finish, the piers taller span by span (trestles and columns built at their own heights);
the preview shows what went wrong instead of staying blank; the key tabs no longer hidden.
Version 1.25: the gradient for brick and stone arches too - each arch level, stepping up to its height on
the gradient, the deck, parapets and string course climbing in a straight line, the infill level in each arch.
Version 1.26: the preview of the truss bridges works (it said "'float' object is not iterable").
Version 1.27: Start here's "What it crosses" step has the Height to clear box beside it - pick a road,
railway, river... or "Something else" and type your own height to clear. On a gradient CG is now the
height of the TOP at the start, so it can come right up out of the ground: on arches the start end is a
solid sloping wall, as long as it needs to be for the first arch to clear the ground. Picking a quick front
with no arches listed fills them all.
Version 1.28: on a gradient the arch rings (and keystones) stay true - each ring moves up with its arch.
Version 1.29: arches all the way down a gradient - the low ones sink into the ground, only their tops
showing (or a solid ramp, if you'd rather); with workshops, an arch with room for the door gets the unit,
one too low is bricked up or left open.
Version 1.33: on a gradient, Brick & Block Studio finds all the walls again (the face walls, parapets, end
walls, pier sides and infill), not just the wing walls.
Version 1.32: the face walls are cut back to the outside of the arch ring (and round the keystone), and
the ring fills that space right through the wall - so Brick & Block Studio's bricks or stone stop at the
ring and never cover the voussoirs.
Version 1.30: a Start again button on Start here (and "Start a new bridge" after building) - straight back
to step 1.
"""

import os
import json
import math
import copy
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QDoubleSpinBox, QComboBox, QCheckBox,
    QPushButton, QLabel, QMessageBox, QWidget, QInputDialog, QSpinBox, QTabWidget, QLineEdit
)

PLUGIN_NAME = "3D Bridges & Arches"
VERSION = "1.48"          # 1.48: made in whole sections, the flat arch lining is a piece of its own (it was counted in with section 1) and so are the wing walls when they would make the end sections too long for the print bed; 1.47: Simple and Expert at the top (Simple: one page, a few choices, Make it); the deck top at the finish beside the one at the start, with how steep it climbs; a true curve, every piece bent smoothly round your line or radius with no folds showing (or straight between the piers as before); refuges - little bays along the parapets for the track gangs; 1.46: keystones stay level on a gradient (their tops were tilted with the slope), and the string course clears them; 1.45: the string course clears the arch rings on a gradient too (it climbs while each arch stays level); 1.44: the string course is kept above the arch rings and keystones - made taller, it went through them (with a note saying so); 1.43: a bridge on a line starts where you started drawing the line (the low end of a gradient), instead of sometimes at the far end - "Start from the other end of the line" still turns it round; 1.42: the piers (and half piers at the ends) are made wide enough for the arch rings - they overlapped on narrow piers and hung past a half-pier end - with a note saying so, and a line is still fitted exactly; a half-pier end is closed with its end wall again; 1.41: from Don's feedback - builds along a joined line of straights and curves (turning at the piers, no jagged join); each end an abutment or a half pier (to fit a line that leaves out the abutments, or to join two sections); Start here: set the height by the deck top instead of the clearance, a warning when the arch itself is taller than the height asked for, the gap to cross after the spans and piers, no Key letters, the preset only once (the bottom preset bar is hidden on Start here), the arch lining tick shown (it's the flat piece laid beside the bridge); 1.40: Print it in whole sections (Place & print page) - for a resin printer: the whole bridge is cut through the middle of the piers into sections of one or more arches, each short enough for your print bed, and every piece of a section is marked so Scale Studio prints the section as ONE piece (faces, rings, deck, parapets and all); 1.39: curved bridges (Spans & piers page) - give the radius and which way, and the bridge follows the curve, turning at each pier (or in more straight sections per arch); every long piece is cut where it turns, so each part prints flat and takes its walling; 1.38: a Concrete viaduct preset (open spandrels and pilasters, like the big American concrete viaducts), with its picture on Start here; 1.37: the Spans & piers page split up - the open spandrels and pilasters have their own page (Spandrels & pilasters), and the steel piers theirs (Steel piers, only shown for steel bridges with piers); 1.36: pilasters (Spans & piers page) - tall flat columns up the faces over each pier and at the ends, from the ground up past the parapet, with caps; 1.35: open spandrels (Spans & piers page) - a row of small arches over each arch, right through the bridge, like the big concrete viaducts; 1.34: the other plugins can find this one when it was installed from IngeTrazo's Extensions window (it registers itself under its usual name); 1.33: on a gradient the face walls, parapets, end walls, pier sides and infill can be bricked again - moving them up the gradient had lost the mark that tells Brick & Block Studio they are walls (only the wing walls were found); 1.32: the face walls are cut back to the outside of the arch ring (and round the keystone), with the ring filling that space through the wall, so Brick & Block Studio's walling stops at the ring instead of going over the voussoirs; 1.31: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; shown in the window title, so you can tell which file is loaded

BENDS_KEY = "ed3d_bends"            # read by 3D Scale Studio (1.35): how a bent piece goes, so it can be printed flat
PRINT_PIECE_KEY = "ed3d_print_piece"  # read by 3D Scale Studio: groups with the same name print as one piece
OUTSIDE_KEY = "ed3d_outside"        # read by 3D Brick & Block Studio (7.3): the way a piece's outside looks
NOT_WALL_KEY = "ed3d_not_wall"      # ... and pieces that get no walling at all
SCALE = 0.001             # IngeTrazo stores metres; the bridge is worked out in real-world mm
PRESET_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Bridges & Arches")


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
SHAPES = [("Semicircular", 'semi'), ("Segmental (part of a circle)", 'segmental'),
          ("Elliptical", 'elliptical'), ("Pointed (Gothic)", 'pointed'), ("Tudor (four-centred)", 'tudor'),
          ("Horseshoe", 'horseshoe'), ("Flat (jack arch)", 'flat')]
RING_STYLES = [("Brick rings", 'brick'), ("Stone voussoirs", 'stone'), ("Plain band", 'plain'),
               ("No ring", 'none')]
FILL_SIDES = [("Front", 'front'), ("Back", 'back'), ("Both sides", 'both')]
DOOR_POS = [("In the middle", 'centre'), ("To the left", 'left'), ("To the right", 'right')]
WINGS = [("None", 'none'), ("Straight on (in line with the faces)", 'straight'),
         ("Splayed out", 'splayed')]
COPE_STYLES = [("Saddleback (ridged)", 'saddle'), ("Half-round", 'round'), ("Chamfered", 'chamfer'),
               ("Flat", 'flat')]
LINE_AT = [("Ground level (the bottom of the piers)", 'ground'), ("Deck level (the top of the deck)", 'deck')]

DEFAULTS = dict(
    shape='semi', arches=3, span=9000.0, rise=0.0, height=6000.0, pier_w=1800.0, abut_len=3000.0,
    skew=0.0, cutwaters=False, cut_out=0.0, cut_h=0.0,
    spandrel=False, sp_n=8.0, sp_col=0.0, sp_top=0.0, sp_gap=300.0,
    pilasters=False, pila_ends=True, pila_w=0.0, pila_out=300.0, pila_up=450.0,
    curve=False, curve_r=0.0, curve_dir='left', curve_per=1.0, curve_style='smooth',
    refuge=False, ref_every=1.0, ref_side='both', ref_shape='square', ref_sup='corbel', ref_w=1200.0, ref_d=600.0, end_start='abut', end_finish='abut', line_rev=False, print_sections=False, sec_arches=0.0,
    ring_style='brick', rings=3, ring_depth=225.0, vous_w=75.0, joint=10.0, ring_proud=40.0,
    keystone=False, key_w=0.0, key_up=0.0,
    width=8500.0, cover=600.0, deck_t=300.0, par_h=1100.0, par_t=450.0, cope_t=150.0, cope_over=75.0,
    string=True, str_h=300.0, str_out=75.0, pillars=False, pil_w=900.0, pil_up=300.0,
    end_walls=True, wing_halves=True, rings_in_walls=True, par_halves=True, wing_cope=True, cope_style='saddle', cope_len=900.0,
    pil_caps=True, lining=True, lin_t=40.0, wing='none', wing_len=6000.0, wing_ang=30.0, wing_end=600.0,
    fill='', fill_side='front', fill_back=0.0, fill_t=225.0,
    door_w=1500.0, door_h=2400.0, door_pos='centre', door_side=600.0,
    win_n=1, win_w=1200.0, win_h=1500.0, win_sill=900.0,
    fanlight=True, fan_border=225.0, fan_bottom=0.0,
    wall_t=300.0, barrel_t=300.0, side_t=300.0, end_t=300.0, split_barrel=False,
    line_at='ground', fit_line=True, paint=True,
    kind='arch', steel='through', gird_ends='rounded', gird_halves=True, rivets=True,
    gird_d=1800.0, gird_bf=450.0, gird_tf=50.0, gird_tw=150.0, stiff_sp=1200.0, stiff_out=150.0,
    stiff_t=40.0, end_r=0.0, seat=600.0, bear_h=200.0, floor_d=700.0, xg_sp=1500.0, plate_t=60.0,
    rivet_d=30.0, rivet_sp=150.0, gird_in=1200.0, rail_h=1100.0, rail_post=1800.0, box_lip=60.0,
    bracing=True, brace_w=150.0,
    model_scale=80.0, custom_scale=80.0, units='real',
    grad=False, h_start=600.0, grad_end='arches', low_fill='fill',
    pier_frames='full', brace_t=120.0, split_long=True, bed_len=250.0, tr_panel=0.0, tr_chord=450.0, tr_web=250.0, bow_end=0.0,
    pier_kind='stone', leg_w=400.0, batter=800.0, cap_d=600.0, tr_bay=0.0, foot_h=300.0, pier_brace=True)

# the keys that shape the bridge itself (kept with the last bridge, for 'Add infill only')
INFILL_KEYS = ('fill', 'fill_side', 'fill_back', 'fill_t', 'door_w', 'door_h', 'door_pos', 'door_side',
               'win_n', 'win_w', 'win_h', 'win_sill', 'fanlight', 'fan_border', 'fan_bottom', 'paint')

BUILTIN_PRESETS = {
    "Concrete viaduct - open spandrels": dict(
        kind='arch', shape='elliptical', arches=2, span=18000.0, rise=0.0, height=5000.0, pier_w=3000.0,
        abut_len=3000.0, skew=0.0, cutwaters=False, ring_style='plain', rings=1, ring_depth=600.0,
        keystone=False, rings_in_walls=True, spandrel=True, sp_n=8.0, sp_col=0.0, sp_top=0.0, sp_gap=250.0,
        pilasters=True, pila_ends=True, pila_w=0.0, pila_out=300.0, pila_up=450.0, width=8500.0,
        cover=2200.0, deck_t=400.0, par_h=1100.0, par_t=300.0, cope_t=150.0, cope_over=75.0,
        cope_style='flat', string=True, str_h=400.0, str_out=100.0, pillars=False, lining=False,
        wing='none', end_walls=True, fill=''),
    "Brick viaduct - double track, 9 m arches": dict(
        kind='arch', shape='semi', arches=5, span=9000.0, rise=0.0, height=9000.0, pier_w=1800.0, abut_len=3000.0, skew=0.0,
        cutwaters=False, ring_style='brick', rings=3, ring_depth=225.0, vous_w=75.0, joint=10.0, keystone=False,
        width=8500.0, cover=600.0, par_h=1100.0, par_t=450.0, string=True, pillars=True, end_walls=True,
        wing='splayed', fill=''),
    "Stone viaduct - tall, with cutwaters": dict(
        kind='arch', shape='semi', arches=4, span=12000.0, rise=0.0, height=18000.0, pier_w=2700.0, abut_len=4000.0,
        skew=0.0, cutwaters=True, ring_style='stone', rings=1, ring_depth=900.0, vous_w=500.0, joint=12.0,
        keystone=True, width=8000.0, cover=900.0, par_h=1100.0, par_t=500.0, string=True, pillars=False,
        end_walls=True, wing='straight', fill=''),
    "Brick overbridge - skew segmental arch": dict(
        kind='arch', shape='segmental', arches=1, span=10000.0, rise=2500.0, height=4500.0, pier_w=1800.0,
        abut_len=4500.0, skew=30.0, cutwaters=False, ring_style='brick', rings=4, ring_depth=225.0,
        vous_w=75.0, joint=10.0, keystone=False, width=9000.0, cover=500.0, par_h=1200.0, par_t=450.0,
        string=True, pillars=True, end_walls=True, wing='splayed', wing_len=7000.0, wing_ang=30.0, fill=''),
    "Railway arches - town viaduct with workshops": dict(
        kind='arch', shape='semi', arches=6, span=7500.0, rise=0.0, height=3000.0, pier_w=1350.0, abut_len=2500.0,
        skew=0.0, cutwaters=False, ring_style='brick', rings=3, ring_depth=225.0, vous_w=75.0, joint=10.0,
        keystone=False, width=8500.0, cover=450.0, par_h=1200.0, par_t=450.0, string=True, pillars=False,
        end_walls=True, wing='none', fill='all', fill_side='front', fill_back=225.0, door_w=1500.0,
        door_h=2400.0, door_pos='left', door_side=600.0, win_n=1, win_w=2000.0, win_h=1500.0,
        win_sill=900.0, fanlight=True, fan_border=225.0),
    "River bridge - stone, elliptical arches": dict(
        kind='arch', shape='elliptical', arches=3, span=15000.0, rise=4500.0, height=2500.0, pier_w=3000.0,
        abut_len=5000.0, skew=0.0, cutwaters=True, ring_style='stone', rings=1, ring_depth=900.0,
        vous_w=600.0, joint=12.0, keystone=True, width=10000.0, cover=750.0, par_h=1000.0, par_t=500.0,
        string=True, pillars=True, end_walls=True, wing='splayed', wing_len=8000.0, wing_ang=35.0, fill=''),
    "Gothic arcade - pointed arches": dict(
        kind='arch', shape='pointed', arches=5, span=4000.0, rise=0.0, height=2500.0, pier_w=900.0, abut_len=1200.0,
        skew=0.0, cutwaters=False, ring_style='stone', rings=1, ring_depth=450.0, vous_w=350.0, joint=10.0,
        keystone=False, width=3000.0, cover=450.0, par_h=900.0, par_t=300.0, string=True, pillars=False,
        end_walls=True, wing='none', fill=''),
    "Steel - through plate girder, single track": dict(
        kind='steel', steel='through', arches=1, span=12000.0, height=4800.0, abut_len=3500.0, skew=0.0,
        width=5000.0, gird_d=1800.0, gird_bf=450.0, gird_ends='rounded', end_r=0.0, stiff_sp=1200.0,
        floor_d=700.0, seat=600.0, bear_h=200.0, rivets=True, end_walls=True, wing='splayed', wing_len=5000.0,
        wing_ang=30.0, fill=''),
    "Steel - riveted through girder, double track, skew": dict(
        kind='steel', steel='through', arches=1, span=18000.0, height=5000.0, abut_len=4000.0, skew=25.0,
        width=9500.0, gird_d=2600.0, gird_bf=600.0, gird_ends='rounded', end_r=0.0, stiff_sp=1500.0,
        floor_d=900.0, seat=900.0, bear_h=250.0, rivets=True, end_walls=True, wing='splayed',
        wing_len=6000.0, wing_ang=30.0, fill=''),
    "Steel - trough bridge over a road": dict(
        kind='steel', steel='trough', arches=1, span=10000.0, height=5000.0, abut_len=3000.0, skew=0.0,
        width=9000.0, gird_d=1500.0, gird_bf=450.0, gird_ends='sloped', end_r=600.0, stiff_sp=1000.0,
        floor_d=800.0, xg_sp=700.0, seat=600.0, bear_h=150.0, rivets=True, end_walls=True, wing='straight',
        wing_len=4000.0, fill=''),
    "Steel - deck girder bridge, 3 spans over a river": dict(
        kind='steel', steel='deck', arches=3, span=15000.0, height=6000.0, pier_w=2500.0, abut_len=4000.0,
        skew=0.0, cutwaters=True, width=5000.0, gird_d=1500.0, gird_bf=450.0, gird_in=1200.0,
        gird_ends='square', stiff_sp=1500.0, xg_sp=3000.0, seat=800.0, bear_h=250.0, rivets=True,
        rail_h=1100.0, rail_post=1800.0, end_walls=True, wing='splayed', wing_len=6000.0, wing_ang=35.0,
        fill=''),
    "Steel - trestle viaduct, 4 spans": dict(
        kind='steel', steel='deck', arches=4, span=12000.0, height=12000.0, pier_w=3000.0, abut_len=4000.0,
        skew=0.0, width=4500.0, gird_d=1500.0, gird_bf=450.0, gird_in=1100.0, gird_ends='square',
        stiff_sp=1500.0, xg_sp=3000.0, seat=700.0, bear_h=200.0, rivets=True, rail_h=1100.0,
        pier_kind='trestle', leg_w=400.0, batter=1500.0, cap_d=600.0, tr_bay=0.0, foot_h=400.0,
        pier_brace=True, bracing=True, end_walls=True, wing='splayed', wing_len=6000.0, wing_ang=30.0, fill=''),
    "Steel - overhead railway on columns, 5 spans": dict(
        kind='steel', steel='through', arches=5, span=10000.0, height=5500.0, pier_w=1500.0, abut_len=3000.0,
        skew=0.0, width=8500.0, gird_d=1800.0, gird_bf=450.0, gird_ends='rounded', end_r=0.0, stiff_sp=1200.0,
        floor_d=700.0, seat=600.0, bear_h=150.0, rivets=True, pier_kind='columns', leg_w=500.0,
        cap_d=600.0, foot_h=400.0, pier_brace=True, bracing=True, end_walls=True, wing='straight',
        wing_len=4000.0, fill=''),
    "Steel - Warren truss over a canal": dict(
        kind='steel', steel='warren_v', arches=1, span=30000.0, height=5000.0, abut_len=4000.0, skew=0.0,
        width=6000.0, gird_d=4500.0, gird_bf=450.0, tr_chord=500.0, tr_web=300.0, tr_panel=0.0, floor_d=900.0,
        seat=900.0, bear_h=250.0, end_walls=True, wing='straight', wing_len=4000.0, fill=''),
    "Steel - Pratt (N) truss over a road": dict(
        kind='steel', steel='pratt', arches=1, span=24000.0, height=5000.0, abut_len=4000.0, skew=0.0,
        width=5500.0, gird_d=3500.0, gird_bf=400.0, tr_chord=450.0, tr_web=250.0, tr_panel=0.0, floor_d=800.0,
        seat=800.0, bear_h=200.0, end_walls=True, wing='splayed', wing_len=5000.0, wing_ang=30.0, fill=''),
    "Steel - lattice girder": dict(
        kind='steel', steel='lattice', arches=1, span=20000.0, height=5000.0, abut_len=3500.0, skew=0.0,
        width=5000.0, gird_d=2400.0, gird_bf=350.0, tr_chord=350.0, tr_web=150.0, tr_panel=600.0,
        floor_d=800.0, seat=700.0, bear_h=200.0, end_walls=True, wing='straight', wing_len=4000.0, fill=''),
    "Steel - bowstring girder, single track": dict(
        kind='steel', steel='bowstring', arches=1, span=36000.0, height=5000.0, abut_len=4000.0, skew=0.0,
        width=5000.0, gird_d=4500.0, gird_bf=400.0, tr_chord=450.0, tr_web=200.0, tr_panel=0.0, bow_end=600.0,
        floor_d=800.0, seat=900.0, bear_h=250.0, end_walls=True, wing='straight', wing_len=4000.0, fill=''),
    "Steel - box girder bridge": dict(
        kind='steel', steel='box', arches=1, span=20000.0, height=5000.0, abut_len=4000.0, skew=0.0,
        width=9000.0, gird_d=2000.0, gird_bf=900.0, box_lip=60.0, gird_ends='square', floor_d=800.0,
        xg_sp=2000.0, seat=900.0, bear_h=250.0, rivets=False, end_walls=True, wing='straight',
        wing_len=5000.0, fill=''),
}


def _f(v, k):
    try:
        return float(v.get(k, DEFAULTS[k]))
    except Exception:
        return float(DEFAULTS[k])


def _i(v, k):
    try:
        return int(v.get(k, DEFAULTS[k]))
    except Exception:
        return int(DEFAULTS[k])


def parse_fill(text, n):
    """The arches to fill from what's typed: 'all', '1, 3, 5', '2-4' - numbered from the start of
    the bridge. Returns (sorted list, problem or None)."""
    t = (text or "").strip().lower()
    if not t or t in ("none", "0", "-"):
        return [], None
    if t in ("all", "every", "*"):
        return list(range(1, n + 1)), None
    out = []
    for part in t.replace(";", ",").replace(" ", ",").split(","):
        part = part.strip()
        if not part:
            continue
        try:
            if "-" in part:
                a, b = part.split("-", 1)
                a, b = int(a), int(b)
                out += list(range(min(a, b), max(a, b) + 1))
            else:
                out.append(int(part))
        except ValueError:
            return [], "'%s' isn't an arch number - type 'all', or numbers like 1, 3, 5 or 2-4." % part
    bad = [k for k in out if k < 1 or k > n]
    out = sorted(set(k for k in out if 1 <= k <= n))
    return out, ("There are only %d arches - left out %s." % (n, ", ".join(str(b) for b in sorted(set(bad))))
                 if bad else None)


# ---------------------------------------------------------------------------
# Little geometry helpers (x along the bridge, y across it, z up; 2D work is in x, z)
# ---------------------------------------------------------------------------
def v_add(a, b): return (a[0] + b[0], a[1] + b[1], a[2] + b[2])
def v_sub(a, b): return (a[0] - b[0], a[1] - b[1], a[2] - b[2])
def v_dot(a, b): return a[0] * b[0] + a[1] * b[1] + a[2] * b[2]
def v_len(a): return math.sqrt(v_dot(a, a))


def v_cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def area2(poly):
    a = 0.0
    for i in range(len(poly)):
        x0, y0 = poly[i]
        x1, y1 = poly[(i + 1) % len(poly)]
        a += x0 * y1 - x1 * y0
    return a / 2.0


def ccw(poly):
    poly = clean(poly)
    return poly if area2(poly) > 0 else list(reversed(poly))


def cw(poly):
    poly = clean(poly)
    return poly if area2(poly) < 0 else list(reversed(poly))


def clean(poly, eps=1e-6):
    out = []
    for p in poly:
        if not out or abs(p[0] - out[-1][0]) > eps or abs(p[1] - out[-1][1]) > eps:
            out.append((float(p[0]), float(p[1])))
    while len(out) > 1 and abs(out[0][0] - out[-1][0]) <= eps and abs(out[0][1] - out[-1][1]) <= eps:
        out.pop()
    return out


def pip(p, poly):
    x, y = p
    inside = False
    n = len(poly)
    for i in range(n):
        x1, y1 = poly[i]
        x2, y2 = poly[(i + 1) % n]
        if (y1 > y) != (y2 > y):
            xc = x1 + (y - y1) * (x2 - x1) / (y2 - y1)
            if xc > x:
                inside = not inside
    return inside


def rect(x0, z0, x1, z1):
    return [(x0, z0), (x1, z0), (x1, z1), (x0, z1)]


def _keep_marks(old, new):
    """Carries a piece's marks for Brick & Block Studio (is it a wall, which way is its outside) over to
    the same piece moved or cut - on a gradient every piece is moved up, and the marks went with it."""
    for a in ('outside', 'wall', 'flat_world', 'print_piece'):
        if hasattr(old, a):
            setattr(new, a, getattr(old, a))
    return new


class Solid:
    """Closed solid: faces[i] is a loop of 3D points, holes[i] loops cut out of faces[i]."""
    def __init__(self):
        self.faces = []
        self.holes = {}

    def add(self, pts, holes=()):
        if holes:
            self.holes[len(self.faces)] = [list(h) for h in holes]
        self.faces.append(list(pts))

    def loops(self):
        for i, f in enumerate(self.faces):
            yield f
            for h in self.holes.get(i, ()):
                yield h

    def volume(self):
        v = 0.0
        for pts in self.loops():
            for j in range(1, len(pts) - 1):
                v += v_dot(pts[0], v_cross(pts[j], pts[j + 1]))
        return v / 6.0

    def fix(self):
        if self.volume() < 0:
            self.faces = [list(reversed(f)) for f in self.faces]
            self.holes = {i: [list(reversed(h)) for h in hs] for i, hs in self.holes.items()}
        return self

    def mapped(self, fn):
        s = Solid()
        s.faces = [[fn(p) for p in f] for f in self.faces]
        s.holes = {i: [[fn(p) for p in h] for h in hs] for i, hs in self.holes.items()}
        _keep_marks(self, s)
        return s.fix()

    def merged(self, other):
        """Two bodies in one piece (one mesh) - a ring plate and its raised blocks, say."""
        if other is None:
            return self
        n = len(self.faces)
        self.faces += [list(f) for f in other.faces]
        for i, hs in other.holes.items():
            self.holes[n + i] = [list(h) for h in hs]
        return self


_XCLIP = [None]       # (a, b): while a long piece is cut to fit the print bed, only what's between x = a and b


def _clip_between(poly, a, b):
    out = list(poly)
    for xm, low in ((a, False), (b, True)):
        if len(out) < 3:
            return []
        res = []
        n = len(out)
        ins = (lambda p: p[0] <= xm + 1e-9) if low else (lambda p: p[0] >= xm - 1e-9)
        for i in range(n):
            p, q = out[i], out[(i + 1) % n]
            if ins(p):
                res.append(p)
            if ins(p) != ins(q):
                t = (xm - p[0]) / (q[0] - p[0])
                res.append((xm, p[1] + t * (q[1] - p[1])))
        out = res
    return out


def prism(poly, y0, y1, holes=()):
    """A flat plate: the (x, z) outline (with any holes) standing from y0 to y1."""
    if _XCLIP[0] is not None:
        a, b = _XCLIP[0]
        poly = _clip_between(poly, a, b)
        holes = [h2 for h2 in (_clip_between(h, a, b) for h in holes) if len(h2) >= 3]
        if len(clean(poly)) < 3 or (max(p[0] for p in poly) - min(p[0] for p in poly)) < 1e-6:
            return None
    poly = ccw(poly)
    holes = [cw(h) for h in holes if len(clean(h)) >= 3]
    if len(poly) < 3:
        return None
    s = Solid()
    s.add([(x, y0, z) for x, z in poly], [[(x, y0, z) for x, z in h] for h in holes])
    s.add([(x, y1, z) for x, z in reversed(poly)], [[(x, y1, z) for x, z in reversed(h)] for h in holes])
    for loop in [poly] + holes:
        n = len(loop)
        for i in range(n):
            (ax, az), (bx, bz) = loop[i], loop[(i + 1) % n]
            s.add([(ax, y0, az), (ax, y1, az), (bx, y1, bz), (bx, y0, bz)])
    return s.fix()


def box(x0, y0, z0, x1, y1, z1):
    return prism(rect(x0, z0, x1, z1), min(y0, y1), max(y0, y1))


# ---------------------------------------------------------------------------
# Arch shapes: the inside curve (intrados) from the left springing to the right, each point
# with its normal pointing out into the ring. z = 0 at the springing.
# ---------------------------------------------------------------------------
HORSESHOE_DEG = 25.0


def _norm2(x, z):
    d = math.hypot(x, z) or 1.0
    return (x / d, z / d)


def arch_curve(shape, S, R, n=48):
    """(points, normals, rise) for an arch of clear span S. R is the rise (0 = the usual for
    the shape). n (even) is how many straight pieces the curve is made of; the crown is
    point n // 2 on the symmetric shapes."""
    n = max(8, int(n) // 2 * 2)
    S = float(S)
    R = float(R or 0.0)
    pts, nrm = [], []
    if shape == 'segmental':
        R = min(max(R if R > 0 else S / 4.0, S * 0.02), S / 2.0)
        r = (S * S / 4.0 + R * R) / (2.0 * R)
        zc = R - r
        b = math.asin(min(1.0, (S / 2.0) / r))
        for k in range(n + 1):
            t = math.pi / 2.0 + b - 2.0 * b * k / n
            pts.append((S / 2.0 + r * math.cos(t), zc + r * math.sin(t)))
            nrm.append((math.cos(t), math.sin(t)))
        pts[0], pts[-1] = (0.0, 0.0), (S, 0.0)
        return pts, nrm, R
    if shape == 'elliptical':
        a, b = S / 2.0, (R if R > 0 else S / 3.0)
        for k in range(n + 1):
            t = math.pi - math.pi * k / n
            pts.append((a + a * math.cos(t), b * math.sin(t)))
            nrm.append(_norm2(math.cos(t) / a, math.sin(t) / b))
        return pts, nrm, b
    if shape == 'pointed':
        R = max(R if R > 0 else S * math.sqrt(3.0) / 2.0, S / 2.0)
        r = (R * R + S * S / 4.0) / S
        ta = math.atan2(R, S / 2.0 - r)
        h = n // 2
        for k in range(h + 1):
            t = math.pi - (math.pi - ta) * k / h
            pts.append((r + r * math.cos(t), r * math.sin(t)))
            nrm.append((math.cos(t), math.sin(t)))
        pts[h] = (S / 2.0, R)
        nrm[h] = (0.0, 1.0)
        for k in range(h - 1, -1, -1):
            x, z = pts[k]
            nx, nz = nrm[k]
            pts.append((S - x, z))
            nrm.append((-nx, nz))
        return pts, nrm, R
    if shape == 'tudor':
        R = min(max(R if R > 0 else S / 3.0, S / 6.0), S / 2.0)
        r1 = min(S / 4.0, R * 0.75)
        al = math.radians(45.0)
        E = (r1 - r1 * math.cos(al), r1 * math.sin(al))
        u = (math.cos(al), -math.sin(al))
        P = (S / 2.0, R)
        dx, dz = E[0] - P[0], E[1] - P[1]
        den = 2.0 * (u[0] * dx + u[1] * dz)
        r2 = -(dx * dx + dz * dz) / den if abs(den) > 1e-9 else -1.0
        if r2 <= r1:
            return arch_curve('segmental', S, R, n)
        C2 = (E[0] + u[0] * r2, E[1] + u[1] * r2)
        tE = math.atan2(E[1] - C2[1], E[0] - C2[0])
        tP = math.atan2(P[1] - C2[1], P[0] - C2[0])
        if not tP < tE:
            return arch_curve('segmental', S, R, n)
        h = n // 2
        k1 = max(2, h // 3)
        half_p, half_n = [], []
        for k in range(k1 + 1):
            t = math.pi - al * k / k1
            half_p.append((r1 + r1 * math.cos(t), r1 * math.sin(t)))
            half_n.append((math.cos(t), math.sin(t)))
        for k in range(1, h - k1 + 1):
            t = tE - (tE - tP) * k / (h - k1)
            half_p.append((C2[0] + r2 * math.cos(t), C2[1] + r2 * math.sin(t)))
            half_n.append((math.cos(t), math.sin(t)))
        half_p[-1] = (S / 2.0, R)
        half_n[-1] = (0.0, 1.0)
        pts, nrm = list(half_p), list(half_n)
        for k in range(h - 1, -1, -1):
            x, z = half_p[k]
            nx, nz = half_n[k]
            pts.append((S - x, z))
            nrm.append((-nx, nz))
        return pts, nrm, R
    if shape == 'horseshoe':
        a = math.radians(HORSESHOE_DEG)
        r = S / (2.0 * math.cos(a))
        zc = r * math.sin(a)
        for k in range(n + 1):
            t = math.pi + a - (math.pi + 2.0 * a) * k / n
            pts.append((S / 2.0 + r * math.cos(t), zc + r * math.sin(t)))
            nrm.append((math.cos(t), math.sin(t)))
        pts[0], pts[-1] = (0.0, 0.0), (S, 0.0)
        return pts, nrm, zc + r
    if shape == 'flat':
        F = (S / 2.0, -S * 0.866)               # the joints all point back to here (60 degree skewbacks)
        for k in range(n + 1):
            x = S * k / n
            pts.append((x, 0.0))
            nrm.append(_norm2(x - F[0], -F[1]))
        return pts, nrm, 0.0
    # semicircular
    r = S / 2.0
    for k in range(n + 1):
        t = math.pi - math.pi * k / n
        pts.append((r + r * math.cos(t), r * math.sin(t)))
        nrm.append((math.cos(t), math.sin(t)))
    pts[0], pts[-1], pts[n // 2] = (0.0, 0.0), (S, 0.0), (S / 2.0, r)
    return pts, nrm, r


def horseshoe_out(shape, S):
    """How far a horseshoe arch bulges out past its jambs, each side."""
    if shape != 'horseshoe':
        return 0.0
    a = math.radians(HORSESHOE_DEG)
    return S / (2.0 * math.cos(a)) - S / 2.0


def offset_line(pts, nrm, d):
    return [(x + d * nx, z + d * nz) for (x, z), (nx, nz) in zip(pts, nrm)]


def _at(pts, nrm, s):
    """The point and normal part-way along the curve: s is a point number, with a fraction."""
    n = len(pts) - 1
    s = min(max(s, 0.0), float(n))
    i = min(int(s), n - 1)
    f = s - i
    (x0, z0), (x1, z1) = pts[i], pts[i + 1]
    (a0, b0), (a1, b1) = nrm[i], nrm[i + 1]
    return (x0 + f * (x1 - x0), z0 + f * (z1 - z0)), (a0 + f * (a1 - a0), b0 + f * (b1 - b0))


def _lengths(line):
    out = [0.0]
    for (x0, z0), (x1, z1) in zip(line[:-1], line[1:]):
        out.append(out[-1] + math.hypot(x1 - x0, z1 - z0))
    return out


def _param_at(cum, L):
    """The point number (with a fraction) a length L along a line whose running lengths are cum."""
    if L <= 0:
        return 0.0
    if L >= cum[-1]:
        return float(len(cum) - 1)
    lo, hi = 0, len(cum) - 1
    while hi - lo > 1:
        m = (lo + hi) // 2
        if cum[m] <= L:
            lo = m
        else:
            hi = m
    seg = cum[hi] - cum[lo]
    return lo + ((L - cum[lo]) / seg if seg > 0 else 0.0)


def band(pts, nrm, s0, s1, d0, d1):
    """The piece of ring between points s0 and s1 along the curve, d0 to d1 out from the
    intrados - an outline (x, z), following the curve."""
    inner, outer = [], []
    ks = [s0] + [float(k) for k in range(int(math.floor(s0)) + 1, int(math.ceil(s1)))] + [s1]
    for s in ks:
        (x, z), (nx, nz) = _at(pts, nrm, s)
        inner.append((x + d0 * nx, z + d0 * nz))
        outer.append((x + d1 * nx, z + d1 * nz))
    return inner + list(reversed(outer))


# ---------------------------------------------------------------------------
# The bridge, worked out flat first (the front face, in x and z), then built
# ---------------------------------------------------------------------------
class Layout:
    pass


def bridge_layout(v, span=None):
    """Everything about the bridge that the build and the preview both need. Square to the
    bridge (the skew is put on when it's built). x = 0 at the start, y = 0 the front face."""
    if v.get('kind', 'arch') == 'steel':
        return steel_layout(v, span)
    L_ = Layout()
    L_.problems = []
    L_.kind = 'arch'
    shape = v.get('shape', 'semi')
    n = max(1, _i(v, 'arches'))
    S = float(span if span is not None else _f(v, 'span'))
    if S < 300.0:
        raise ValueError("The span is too small (%.0f mm) - at least 300 mm." % S)
    P = max(_f(v, 'pier_w'), 1.0)
    A = max(_f(v, 'abut_len'), 1.0)
    H = max(_f(v, 'height'), 0.0)
    W = max(_f(v, 'width'), 500.0)
    out = horseshoe_out(shape, S)
    if n > 1 and P < 2.0 * out + 50.0:
        L_.problems.append("Horseshoe arches bulge %.0f mm past their jambs - the piers were made %.0f mm "
                           "wide so they don't meet." % (out, 2.0 * out + 300.0))
        P = 2.0 * out + 300.0
    if A < out + 50.0:
        A = out + 300.0
    # version 1.42: the arch rings stand out past the springing by their depth - the piers (and a half pier
    # or abutment at the ends) are made at least wide enough for the rings of the arches each side to fit
    # on them, with a little wall between, so the rings never overlap or hang past the end of the bridge
    st_ = v.get('ring_style', 'brick')
    rt_ = 0.0 if st_ == 'none' else (1 if st_ == 'stone' else max(1, _i(v, 'rings'))) * max(_f(v, 'ring_depth'), 1.0)
    need = out + rt_ + 75.0
    if n > 1 and P < 2.0 * need:
        L_.problems.append("The piers were only %.0f mm wide - too narrow for the arch rings (%.0f mm deep) of the "
                           "arches each side, so they were made %.0f mm wide. Wider piers, or fewer rings of "
                           "bricks, to keep your own width." % (P, rt_, 2.0 * need))
        P = 2.0 * need
    if A < need:
        A = need
    # each end an abutment, or a half pier (version 1.41) - to fit a line that leaves out the abutments, or
    # to join another section on there seamlessly
    hp = max(P / 2.0, need)
    half_s = v.get('end_start', 'abut') == 'half'
    half_f = v.get('end_finish', 'abut') == 'half'
    A0 = hp if half_s else A
    Af = hp if half_f else A
    L_.end_half = (half_s, half_f)
    pts, nrm, rise = arch_curve(shape, S, _f(v, 'rise'), 48 if S < 20000 else 72)
    style = v.get('ring_style', 'brick')
    rings = 1 if style == 'stone' else max(1, _i(v, 'rings'))
    rd = max(_f(v, 'ring_depth'), 1.0)
    ring_tot = rings * rd
    wt = max(_f(v, 'wall_t'), 1.0)
    bt = max(_f(v, 'barrel_t'), 1.0)
    cover = max(_f(v, 'cover'), 0.0)
    dt = max(_f(v, 'deck_t'), 1.0)
    Zd = H + rise + ring_tot + cover
    crown_top = H + rise + bt
    if crown_top > Zd - dt + 1e-6:
        L_.problems.append("The barrel (%.0f mm thick) comes up through the deck - more cover over the "
                           "crown (P), a thinner barrel or a thinner deck." % bt)
    # on a gradient, CG is the height of the top at the start: the start end is a solid sloping wall (a
    # ramp up out of the ground), made as long as it needs to be for the first arch to clear the ground
    As = A0
    L_.top0 = None
    if v.get('grad') and H > 1.0:
        top0 = max(_f(v, 'h_start'), dt + 50.0)
        if top0 < Zd - 1.0:
            L_.top0 = top0
            ms = min(300.0, H * 0.5)                      # the first arch's springing at least this high
            T = Zd - H + ms                               # the top needed over the first arch's middle
            if top0 < T and v.get('grad_end', 'arches') == 'ramp':
                G = Zd - top0
                q = (T - top0) / G
                R = n * S + (n - 1) * P + Af
                As = max(A0, (q * R - S / 2.0) / (1.0 - q))
                L_.problems.append("The start is a solid ramp %.1f m long, up out of the ground, so the first "
                                   "arch clears the ground." % (As / 1000.0))
    L_.As = As
    A = Af
    L = As + Af + n * S + (n - 1) * P
    xs = [As + k * (S + P) for k in range(n)]
    L_.__dict__.update(dict(shape=shape, n=n, S=S, P=P, A=A, H=H, W=W, pts=pts, nrm=nrm, rise=rise,
                            style=style, rings=rings, rd=rd, ring_tot=ring_tot, wt=min(wt, W / 3.0),
                            bt=bt, cover=cover, dt=dt, Zd=Zd, L=L, xs=xs,
                            skew=0.0 if v.get('curve') else max(-60.0, min(60.0, _f(v, 'skew')))))
    # the face wall: the whole side of the bridge, with the arches cut out of the bottom
    face = [(0.0, 0.0)]
    for x0 in xs:
        face.append((x0, 0.0))
        face += [(x0 + x, H + z) for x, z in pts]
        face.append((x0 + S, 0.0))
    face += [(L, 0.0), (L, Zd), (0.0, Zd)]
    L_.face = clean(face)
    # the openings, each on its own (for the infill)
    L_.openings = [clean([(x0, 0.0)] + [(x0 + x, H + z) for x, z in pts] + [(x0 + S, 0.0)]) for x0 in xs]
    # the arch ring: a backing band, raised blocks with joints between, and a keystone
    L_.ring_band = band(pts, nrm, 0.0, float(len(pts) - 1), 0.0, ring_tot)
    blocks, key = [], None
    kpar, kup = None, 0.0
    j = max(_f(v, 'joint'), 0.0)
    if style in ('brick', 'stone'):
        kpar = None
        if v.get('keystone') and shape != 'flat':
            kw = _f(v, 'key_w') or (max(_f(v, 'vous_w') * (1.6 if style == 'stone' else 6.0), rd * 0.6))
            ku = _f(v, 'key_up') or ring_tot * 0.2
            outer = offset_line(pts, nrm, ring_tot)
            cum = _lengths(outer)
            kc = cum[-1] / 2.0
            ka, kb = _param_at(cum, kc - kw / 2.0), _param_at(cum, kc + kw / 2.0)
            kpar = (ka, kb)
            kup = ku
            key = band(pts, nrm, ka, kb, 0.0, ring_tot + ku)
        vw = max(_f(v, 'vous_w'), j + 5.0)
        for r in range(rings):
            d0 = r * rd + (j / 2.0 if r > 0 else 0.0)
            d1 = (r + 1) * rd - (j / 2.0 if r < rings - 1 else 0.0)
            mid = offset_line(pts, nrm, (d0 + d1) / 2.0)
            cum = _lengths(mid)
            if kpar:
                # the left half, from the springing to the keystone (less a joint), mirrored
                La = _length_to(cum, kpar[0]) - j / 2.0
                halves = [(0.0, La, False), (cum[-1] - La, cum[-1], True)]
            else:
                halves = [(0.0, cum[-1], None)]
            for a, b, _right in halves:
                if b - a < 1.0:
                    continue
                nb = max(1, int(round((b - a) / vw)))
                if style == 'stone' and not kpar and nb % 2 == 0:
                    nb += 1                         # a stone in the middle at the crown
                step = (b - a) / nb
                for k in range(nb):
                    la = a + k * step + (j / 2.0 if (k > 0 or a > 0) else 0.0)
                    lb = a + (k + 1) * step - (j / 2.0 if (k < nb - 1 or b < cum[-1]) else 0.0)
                    if lb - la < 0.5:
                        continue
                    blocks.append(band(pts, nrm, _param_at(cum, la), _param_at(cum, lb), d0, d1))
    L_.blocks = blocks
    L_.key = key
    L_.kup = kup if key is not None else 0.0   # how far the keystone really stands above the ring
    # the face wall's arch openings cut back to the outside of the ring (and round the keystone): the
    # ring fills that space through the wall, so Brick & Block Studio's walling stops at the ring
    L_.ring_cut = False
    if style != 'none' and ring_tot > 2.0:
        cut = ring_tot - 1.0                       # a whisker inside the ring, so the two overlap
        ks = [float(k) for k in range(len(pts))]
        if kpar:
            ks = sorted(set(ks + [kpar[0], kpar[1]]))
        ext = []
        for s_ in ks:
            (x, z), (nx, nz) = _at(pts, nrm, s_)
            if kpar and abs(s_ - kpar[0]) < 1e-9:
                ds = [cut, cut + kup]
            elif kpar and abs(s_ - kpar[1]) < 1e-9:
                ds = [cut + kup, cut]
            elif kpar and kpar[0] < s_ < kpar[1]:
                ds = [cut + kup]
            else:
                ds = [cut]
            ext += [(x + d * nx, z + d * nz) for d in ds]
        face2, prev, ok = [(0.0, 0.0)], 0.0, True
        for x0 in xs:
            a = [(x0 + x, H + z) for x, z in ext]
            if min(q[0] for q in a) < prev + 1.0 or max(q[1] for q in a) > Zd - 1.0 \
                    or min(q[1] for q in a) < 1.0:
                ok = False                          # the rings would meet each other, the ends or the top
                break
            face2 += [(x0, 0.0), (x0 + pts[0][0], H + pts[0][1])] + a + \
                     [(x0 + pts[-1][0], H + pts[-1][1]), (x0 + S, 0.0)]
            prev = max(q[0] for q in a)
        if ok and prev < L - 1.0:
            c = clean(face2 + [(L, 0.0), (L, Zd), (0.0, Zd)])
            if c:
                L_.face = c
                L_.ring_cut = True
    L_.spandrels = spandrel_openings(L_, v) if v.get('spandrel') else []
    # pilasters (version 1.36): tall flat columns up the faces over each pier (and at the ends), from the
    # ground up past the parapet, each with a cap
    L_.pilasters = []
    if v.get('pilasters'):
        pw_ = _f(v, 'pila_w') or (P * 0.7 if n > 1 else min(A, 2000.0) * 0.6)
        po = max(_f(v, 'pila_out'), 1.0)
        top = Zd + max(_f(v, 'par_h'), 0.0) + max(_f(v, 'pila_up'), 0.0)
        cx = [xs[k] + S + P / 2.0 for k in range(n - 1)]
        if v.get('pila_ends', True):
            cx = [0.0 if half_s else pw_ / 2.0] + cx + [L if half_f else L - pw_ / 2.0]
        L_.pilasters = [(max(c - pw_ / 2.0, 0.0), min(c + pw_ / 2.0, L), po, top) for c in cx]
        if v.get('refuge') and n > 1:
            L_.problems.append("Pilasters and refuges both go over the piers - the pilasters there were left out.")
            L_.pilasters = [q for q in L_.pilasters if q[0] < As or q[1] > L - Af]
    # cutwaters: on the piers between arches
    L_.cutwaters = []
    if v.get('cutwaters') and n > 1:
        co = _f(v, 'cut_out') or P / 2.0
        ch = _f(v, 'cut_h') or H
        for k in range(n - 1):
            xa, xb = xs[k] + S, xs[k + 1]
            L_.cutwaters.append((xa, xb, co, min(ch, Zd - 10.0)))
    L_.refuges = refuge_places(L_, v)
    return L_


# ---------------------------------------------------------------------------
# Refuges (version 1.47): little bays standing out from the parapets over the piers, where the track gangs
# stood clear of the trains. Each is a piece of its own with a flat back: it goes against the face of the
# bridge, over a gap left in the parapet.
# ---------------------------------------------------------------------------
REF_WALL, REF_FLOOR = 225.0, 200.0         # how thick a refuge's walls and floor are
REF_SIDES = [("Both sides", 'both'), ("Front only", 'front'), ("Back only", 'back'),
             ("Front and back in turn", 'stagger')]
REF_SHAPES = [("Square", 'square'), ("Splayed sides", 'splay'), ("Half round", 'round')]
REF_SUPS = [("Stepped-out courses (corbels)", 'corbel'), ("Corbels on a leg up from the ground", 'pier'),
            ("Iron brackets and a railing", 'bracket')]


def refuge_places(L_, v):
    """[(number, x of its middle, 'front' or 'back')]"""
    if not v.get('refuge') or getattr(L_, 'kind', 'arch') != 'arch':
        return []
    if _f(v, 'par_h') <= _f(v, 'cope_t') + 1.0:
        L_.problems.append("Refuges need a parapet to go in - give the parapet some height.")
        return []
    if L_.n < 2:
        L_.problems.append("Refuges go over the piers - this bridge has only one arch, so there aren't any.")
        return []
    ev = max(1, int(round(_f(v, 'ref_every') or 1)))
    piers = L_.n - 1
    first = ((piers - 1) % ev) // 2                     # the same left over at each end
    side = v.get('ref_side', 'both')
    out, m = [], 0
    for k in range(first, piers, ev):
        xc = L_.xs[k] + L_.S + L_.P / 2.0
        ss = {'front': ('front',), 'back': ('back',), 'stagger': (('front', 'back')[m % 2],)}.get(side, ('front', 'back'))
        m += 1
        for s_ in ss:
            out.append((m, xc, s_))
    # on a gradient: none where the deck is nearly down on the ground
    if v.get('grad') and getattr(L_, 'top0', None) is not None:
        up = lambda x: L_.top0 + (L_.Zd - L_.top0) * x / max(L_.L, 1.0)
        keep = [q for q in out if up(q[1]) > 1800.0]
        if len(keep) < len(out):
            L_.problems.append("Refuges left out at the low end, where the deck is nearly on the ground.")
        out = keep
    # and none past half the span, or they'd run into each other
    wo = refuge_width(L_, v) / 2.0 + REF_WALL
    if len(out) and 2.0 * wo > L_.S + L_.P - 200.0:
        L_.problems.append("The refuges are too wide to fit side by side - left out.")
        return []
    return out


def refuge_width(L_, v):
    return min(max(_f(v, 'ref_w'), 400.0), L_.S + L_.P)


def refuge_path(shape, h, d):
    """The outside of a refuge seen from above, from its left end on the face (y = 0) round to the right:
    h = half its width, d = how far it stands out (towards -y)."""
    if shape == 'round':
        return [(-h * math.cos(math.pi * k / 16.0), -d * math.sin(math.pi * k / 16.0)) for k in range(17)]
    if shape == 'splay':
        a = min(d * 0.6, h * 0.45)
        return [(-h, 0.0), (-h + a, -d), (h - a, -d), (h, 0.0)]
    return [(-h, 0.0), (-h, -d), (h, -d), (h, 0.0)]


def _path_normals(path):
    """The way in (towards the middle of the bay) at each point of a refuge's outline, mitred so an offset
    keeps its thickness; at the two ends it runs along the face of the bridge."""
    seg = []
    for (x0, y0), (x1, y1) in zip(path[:-1], path[1:]):
        ln = math.hypot(x1 - x0, y1 - y0) or 1.0
        seg.append((-(y1 - y0) / ln, (x1 - x0) / ln))
    out = []
    for i in range(len(path)):
        if i == 0:
            out.append((1.0 / max(seg[0][0], 0.3), 0.0))
        elif i == len(path) - 1:
            out.append((-1.0 / max(-seg[-1][0], 0.3), 0.0))
        else:
            a, b = seg[i - 1], seg[i]
            mx, my = a[0] + b[0], a[1] + b[1]
            ln = math.hypot(mx, my) or 1.0
            mx, my = mx / ln, my / ln
            k = max(mx * a[0] + my * a[1], 0.3)
            out.append((mx / k, my / k))
    return out


def _inset(path, t):
    return [(x + nx * t, y + ny * t) for (x, y), (nx, ny) in zip(path, _path_normals(path))]


def _sweep(path, prof):
    """A profile [(u across, z)] run along a path in plan; u = 0 on the path, measured inwards."""
    nrm = _path_normals(path)
    rings_ = [[(x + nx * u, y + ny * u, z) for u, z in prof] for (x, y), (nx, ny) in zip(path, nrm)]
    s = Solid()
    m = len(prof)
    for a, b in zip(rings_[:-1], rings_[1:]):
        for i in range(m):
            j = (i + 1) % m
            s.add([a[i], a[j], b[j], b[i]])
    s.add(list(reversed(rings_[0])))
    s.add(list(rings_[-1]))
    return s.fix()


def refuge_pieces(L_, v):
    """[(name, type, solid)] - each refuge's body and its coping, built on the front face; the back ones are
    the same turned round."""
    out = []
    Zd, w = L_.Zd, refuge_width(L_, v)
    ph, ct, co = _f(v, 'par_h'), max(_f(v, 'cope_t'), 0.0), max(_f(v, 'cope_over'), 0.0)
    d = max(_f(v, 'ref_d'), REF_WALL + 100.0)
    shape, sup = v.get('ref_shape', 'square'), v.get('ref_sup', 'corbel')
    h = w / 2.0 + REF_WALL
    path = refuge_path(shape, h, d)
    outer = offset_line(L_.pts, L_.nrm, L_.ring_tot + (L_.kup if L_.key else 0.0))

    def room(z):
        """How far each side of the pier's middle is clear of the arch rings, at height z and above."""
        xs_ = [x for x, zz in outer if L_.H + zz >= z - 1.0]
        return L_.P / 2.0 + (min(xs_) if xs_ else L_.S / 2.0) - 40.0

    def make():
        if sup == 'bracket':
            pt_, t = 60.0, 60.0
            so = _flat(path, Zd - pt_, Zd)
            for sx in (-1.0, 1.0):                       # the two brackets underneath
                xb = sx * (w / 2.0 - 60.0)
                dd = d * (0.8 if shape != 'square' else 1.0) - 20.0
                tri = prism([(0.0, Zd - pt_ + 1.0), (-dd, Zd - pt_ + 1.0), (-dd, Zd - pt_ - 60.0), (0.0, Zd - pt_ - dd)],
                            xb - t / 2.0, xb + t / 2.0)
                so.merged(tri.mapped(lambda p: (p[1], p[0], p[2])))
            top = Zd + ph
            inn = _inset(path, t)
            for z in (top - t, Zd + ph * 0.5 - t / 2.0):
                so.merged(_flat(list(path) + list(reversed(inn)), z, z + t))
            if shape == 'round':
                at = (0, 4, 8, 12, 16)
            else:
                at = range(len(path))
            mid = _inset(path, t / 2.0)
            posts = [mid[i] for i in at]
            posts[0], posts[-1] = (posts[0][0], -t / 2.0), (posts[-1][0], -t / 2.0)
            if shape != 'round' and w > 1500.0:
                posts.append(((posts[1][0] + posts[2][0]) / 2.0, posts[1][1]))
            for x, y in posts:
                so.merged(box(x - t / 2.0 - 2.0, y - t / 2.0 - (2.0 if y < -t else 0.0), Zd - 1.0, x + t / 2.0 + 2.0,
                              min(y + t / 2.0 + 2.0, 0.0), top))
            return so, None
        so = _flat(path, Zd - REF_FLOOR, Zd)
        so.merged(_flat(list(path) + list(reversed(_inset(path, REF_WALL))), Zd - 1.0, Zd + ph - ct))
        # the courses stepping back to the wall underneath, as far down as the arch rings leave room for
        steps, hc = 3, min(150.0, d / 4.0)
        z1, last = Zd - REF_FLOOR, (h, d)
        leg = 0.0
        if sup == 'pier' and not L_.cutwaters:
            leg = min(room(0.0) - 20.0, h * 0.8)
            if leg < 280.0:
                leg = 0.0
        if sup == 'pier' and not leg:
            L_.problems.append("No room for a leg under the refuges (%s) - they're on corbels instead." % (
                "the cutwaters are there" if L_.cutwaters else "the arch rings nearly meet on the piers"))
        for j in range(steps):
            f = 1.0 - (j + 1.0) / (steps + (1.0 if not leg else 0.0))
            dj = d * f if not leg else d - (d - max(d * 0.5, 150.0)) * (j + 1.0) / steps
            hj = h - (j + 1.0) * min(h * 0.12, 120.0) if not leg else h - (h - leg) * (j + 1.0) / steps
            if hj + 5.0 > room(z1 - hc):
                hj = room(z1 - hc) - 5.0
            if hj < 100.0 or z1 - hc < 0.0:
                break
            so.merged(_flat(refuge_path(shape, hj, dj), z1 - hc, z1 + 1.0))
            z1 -= hc
            last = (hj, dj)
        if leg and z1 > 100.0:
            so.merged(box(-last[0], -last[1] * (0.8 if shape == 'round' else 1.0) * 0.98, 0.0, last[0], 0.0, z1 + 1.0)
                      if last[0] <= room(0.0) else box(-leg, -last[1] * 0.7, 0.0, leg, 0.0, z1 + 1.0))
        cp = None
        if ct > 0:
            # the coping: the parapet's own section carried round, butting up to the parapet's
            Wc = REF_WALL + 2.0 * co
            prof = coping_profile(v.get('cope_style', 'saddle'), Wc, ct, co, False)
            q = [(x - nx * co, y - ny * co) for (x, y), (nx, ny) in zip(path, _path_normals(path))]
            y0 = -(co + 1.0)
            k = 1
            while k < len(q) and q[k][1] > y0:
                k += 1
            m = len(q) - 2
            while m > 0 and q[m][1] > y0:
                m -= 1

            def cross(a, b):
                t_ = (y0 - a[1]) / ((b[1] - a[1]) or 1.0)
                return (a[0] + t_ * (b[0] - a[0]), y0)
            line = [cross(q[k - 1], q[k])] + q[k:m + 1] + [cross(q[m + 1], q[m])]
            cp = _sweep(line, [(u, Zd + ph - ct + z) for u, z in prof])
        return so, cp
    body, cope = make()
    W = L_.W
    for num, xc, side in getattr(L_, 'refuges', []):
        for so, nm, typ in ((body, "Refuge", 'railing' if sup == 'bracket' else 'parapet'), (cope, "Refuge coping", 'coping')):
            if so is None:
                continue
            q = so.mapped(lambda p, xc=xc: (p[0] + xc, p[1], p[2]))
            if side == 'back':
                q = _back(q, W)
            out.append(("%s %d - %s" % (nm, num, side), typ, _mark(q)))
    return out


def refuge_gaps(L_, v, side, extra=0.0):
    """[(from, to)] along the bridge: where the parapet on that side is left open for the refuges."""
    w = refuge_width(L_, v) / 2.0 + extra
    return sorted((xc - w, xc + w) for _n, xc, s_ in getattr(L_, 'refuges', []) if s_ == side)


def _runs(a, b, gaps):
    """a to b with the gaps taken out."""
    out, x = [], a
    for g0, g1 in gaps:
        if g0 - x > 50.0:
            out.append((x, g0))
        x = max(x, g1)
    if b - x > 50.0:
        out.append((x, b))
    return out


def spandrel_openings(L_, v):
    """Open spandrels (version 1.35): a row of small arched openings over each arch, between the top of the
    arch ring and the deck, like a concrete viaduct. Their bottoms follow the curve of the ring."""
    m = max(2, int(round(_f(v, 'sp_n') or 8)))
    S, H, Zd = L_.S, L_.H, L_.Zd
    pitch = S / m
    col = _f(v, 'sp_col') or pitch * 0.3                    # the columns between the openings
    col = min(max(col, 50.0), pitch * 0.8)
    ow = pitch - col
    top = Zd - (_f(v, 'sp_top') or (L_.dt + max(300.0, ow * 0.35)))    # the solid band under the deck
    gap = max(_f(v, 'sp_gap'), 0.0)                         # solid wall left over the ring
    outer = offset_line(L_.pts, L_.nrm, L_.ring_tot)
    r = ow / 2.0
    out = []
    for x0 in L_.xs:
        for i in range(m):
            xa = x0 + i * pitch + col / 2.0
            xb = xa + ow
            spring = top - r
            bot = []
            steps = 8
            ok = True
            for k in range(steps + 1):
                x = xa + (xb - xa) * k / steps
                z = _line_z_at(outer, x - x0)
                if z is None:
                    z = L_.rise + L_.ring_tot          # beyond the ring (over the abutment edge)
                bot.append((x, H + z + gap))
            if max(q[1] for q in bot) > spring - 50.0:
                continue                                 # too little room here (near the crown)
            poly = list(bot)
            poly.append((xb, spring))
            for k in range(1, 16):
                a = math.pi * k / 16.0
                poly.append(((xa + xb) / 2.0 + r * math.cos(a), spring + r * math.sin(a)))
            poly.append((xa, spring))
            c = clean(ccw(poly))
            if c and ok:
                out.append(c)
    return out


def _length_to(cum, s):
    """The running length at point s (with a fraction)."""
    i = min(int(s), len(cum) - 2)
    f = s - i
    return cum[i] + f * (cum[i + 1] - cum[i])


def clip_half(poly, a, b, c):
    """Keeps the part of the outline where a*x + b*z + c >= 0."""
    out = []
    n = len(poly)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        fp, fq = a * p[0] + b * p[1] + c, a * q[0] + b * q[1] + c
        if fp >= 0:
            out.append(p)
        if (fp >= 0) != (fq >= 0):
            t = fp / (fp - fq)
            out.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
    return clean(out)


# ---------------------------------------------------------------------------
# Arch infill: a plain wall in the arch, with the door, window and fanlight holes cut
# ---------------------------------------------------------------------------
def infill_front(L_, v, k):
    """(outline, holes, notes) for the infill of arch k (0 = the first), on the front face.
    Doors are cut up from the bottom edge; windows and the fanlight are holes."""
    x0, S, H = L_.xs[k], L_.S, L_.H
    notes = []
    opening = L_.openings[k]
    dw, dh = max(_f(v, 'door_w'), 0.0), max(_f(v, 'door_h'), 0.0)
    m = 100.0                                  # the least wall left round any hole
    doors = []
    if dw > 0 and dh > 0:
        pos = v.get('door_pos', 'centre')
        side = max(_f(v, 'door_side'), m)
        if pos == 'left':
            dx0 = x0 + side
        elif pos == 'right':
            dx0 = x0 + S - side - dw
        else:
            dx0 = x0 + (S - dw) / 2.0
        dx0 = max(x0 + m, min(dx0, x0 + S - m - dw))
        ok = dw <= S - 2 * m and all(pip(q, opening) for q in ((dx0 - m, dh + m), (dx0 + dw + m, dh + m),
                                                                (dx0 + dw / 2.0, dh + m)))
        if ok:
            doors.append((dx0, dx0 + dw))
        else:
            notes.append("The door (%.0f x %.0f mm) doesn't fit in the arch - left out." % (dw, dh))
    outline = list(opening)
    for a, b in doors:                         # the bottom edge runs right to left, back to the start
        outline += [(b, 0.0), (b, dh), (a, dh), (a, 0.0)]
    outline = clean(outline)
    holes = []
    tops = [dh] if doors else []
    nw = max(0, _i(v, 'win_n'))
    ww, wh, ws = _f(v, 'win_w'), _f(v, 'win_h'), _f(v, 'win_sill')
    if nw and ww > 0 and wh > 0:
        if doors:
            regions = [(x0 + m, doors[0][0] - m), (doors[0][1] + m, x0 + S - m)]
        else:
            regions = [(x0 + m, x0 + S - m)]
        left_out = 0
        for ra, rb in regions:
            room = rb - ra
            if room < ww + 2 * m:
                continue                       # no room this side of the door (a door near the jamb)
            cnt = nw
            while cnt and cnt * ww + (cnt + 1) * m > room + 1e-6:
                cnt -= 1
            left_out += nw - cnt
            for i in range(cnt):
                cx = ra + room * (i + 0.5) / cnt
                r_ = rect(cx - ww / 2.0, ws, cx + ww / 2.0, ws + wh)
                if all(pip((qx + sx * m, qz + sz * m), outline)
                       for (qx, qz), (sx, sz) in zip(r_, ((-1, -1), (1, -1), (1, 1), (-1, 1)))):
                    holes.append(r_)
                    tops.append(ws + wh)
                else:
                    left_out += 1
        if left_out:
            notes.append("%d window%s didn't fit in arch %d - left out (narrower or lower windows, or fewer)."
                         % (left_out, "" if left_out == 1 else "s", k + 1))
    if v.get('fanlight', True):
        bd = max(_f(v, 'fan_border'), 20.0)
        # just in the curve of the arch, unless it's set lower - and always over the door and windows
        zf = _f(v, 'fan_bottom') or max(H, (max(tops) if tops else 0.0) + bd)
        if tops and max(tops) > zf - bd + 1e-6:
            notes.append("The fanlight bottom (AP) is below the top of the door or windows - no fanlight.")
        else:
            inset = [(x0 + x - bd * nx, H + z - bd * nz) for (x, z), (nx, nz) in zip(L_.pts, L_.nrm)]
            poly = [(x0 + bd, min(zf, H) - 1.0)] + inset + [(x0 + S - bd, min(zf, H) - 1.0)]
            poly = clip_half(poly, 0.0, 1.0, -zf)
            if len(poly) >= 3 and abs(area2(poly)) > (bd * bd):
                holes.append(poly)
            elif zf < H + L_.rise - 2 * bd and L_.shape != 'flat':
                notes.append("No room for a fanlight in arch %d." % (k + 1))
    return outline, holes, notes


# ---------------------------------------------------------------------------
# Building it: every piece a closed solid, in real-world mm, square to the bridge
# ---------------------------------------------------------------------------
def _shift(poly, dx, dz):
    return [(x + dx, z + dz) for x, z in poly]


def ring_piece(L_, v, x0, into=0.0):
    """The arch ring on the front face of one arch: a flat piece standing out from the wall,
    with the joints cut in (brick rings or stone voussoirs) and the keystone standing out more."""
    proud = max(_f(v, 'ring_proud'), 1.0)
    H = L_.H
    if L_.style == 'none':
        return None
    if L_.style == 'plain' or not L_.blocks:
        return prism(_shift(L_.ring_band, x0, H), -proud, max(into, -proud + 1.0))
    groove = min(max(_f(v, 'joint') * 1.5, proud * 0.3), proud * 0.6)
    back = proud - groove
    s = prism(_shift(L_.ring_band, x0, H), -back, into)        # 'into': a little way into the wall
    for b in L_.blocks:
        so = prism(_shift(b, x0, H), -proud, -back * 0.5)
        if so is not None:
            s.merged(so)
    if L_.key:
        so = prism(_shift(L_.key, x0, H), -proud * 1.5, into if getattr(L_, 'ring_cut', False) else -back * 0.5)
        if so is not None:
            s.merged(so)
    return s


def cutwater(xa, xb, out, h):
    """A pointed cutwater on the front of a pier, with a sloping cap."""
    xm = (xa + xb) / 2.0
    a, b, c = (xa, 0.0), (xm, -out), (xb, 0.0)
    cap = out
    apex = (xm, 0.0, h + cap)
    s = Solid()
    tri = [a, b, c]                                     # in plan (x, y)
    s.add([(x, y, 0.0) for x, y in tri])
    for (p, q) in ((a, b), (b, c), (c, a)):
        s.add([(p[0], p[1], 0.0), (q[0], q[1], 0.0), (q[0], q[1], h), (p[0], p[1], h)])
    for (p, q) in ((a, b), (b, c), (c, a)):
        s.add([(p[0], p[1], h), (q[0], q[1], h), apex])
    return _fix_outward(s)


def _fix_outward(s):
    """Turns each face to face out of the solid (for small convex solids)."""
    pts = [q for f in s.faces for q in f]
    c = tuple(sum(q[k] for q in pts) / len(pts) for k in range(3))
    faces = []
    for f in s.faces:
        n = (0.0, 0.0, 0.0)
        for i in range(len(f)):
            a, b = f[i], f[(i + 1) % len(f)]
            n = (n[0] + (a[1] - b[1]) * (a[2] + b[2]), n[1] + (a[2] - b[2]) * (a[0] + b[0]),
                 n[2] + (a[0] - b[0]) * (a[1] + b[1]))
        fc = tuple(sum(q[k] for q in f) / len(f) for k in range(3))
        faces.append(f if v_dot(n, v_sub(fc, c)) >= 0 else list(reversed(f)))
    s.faces = faces
    return s


def _back(so, W):
    """The same piece on the back face (mirrored across the bridge)."""
    return so.mapped(lambda p: (p[0], W - p[1], p[2])) if so is not None else None


def wing_frame(end, side, phi, L, W):
    """(start point, along, inwards) in plan for a wing wall."""
    c, s = math.cos(phi), math.sin(phi)
    if end == 'start':
        if side == 'front':
            base, d = (0.0, 0.0), (-c, -s)
            m = (d[1], -d[0])
        else:
            base, d = (0.0, W), (-c, s)
            m = (-d[1], d[0])
    else:
        if side == 'front':
            base, d = (L, 0.0), (c, -s)
            m = (-d[1], d[0])
        else:
            base, d = (L, W), (c, s)
            m = (d[1], -d[0])
    return base, d, m


def wing_poly(L_, v):
    Lw = max(_f(v, 'wing_len'), 100.0)
    he = min(max(_f(v, 'wing_end'), 0.0), L_.Zd)
    return [(0.0, 0.0), (Lw, 0.0), (Lw, he), (0.0, L_.Zd)]


def coping_profile(style, Wc, H, over, drip=True):
    """The cross-section of a coping, (u, z): u across it (0 to Wc), z up from its bottom (0 to H).
    Drip grooves under the overhangs, so rain drips off rather than running down the wall."""
    H = max(H, 1.0)
    if style == 'saddle':
        top = [(Wc, H * 0.45), (Wc / 2.0, H), (0.0, H * 0.45)]
    elif style == 'round':
        top = [(Wc / 2.0 + Wc / 2.0 * math.cos(math.pi * k / 12.0),
                H * 0.4 + H * 0.6 * math.sin(math.pi * k / 12.0)) for k in range(13)]
    elif style == 'chamfer':
        c = min(H * 0.35, Wc * 0.15)
        top = [(Wc, H - c), (Wc - c, H), (c, H), (0.0, H - c)]
    else:
        top = [(Wc, H), (0.0, H)]
    bottom = [(0.0, 0.0)]
    g = min(over * 0.4, 40.0)
    if drip and over > 30.0 and g > 5.0:
        d = min(g * 0.6, H * 0.3)
        a = over / 2.0 - g / 2.0
        bottom += [(a, 0.0), (a, d), (a + g, d), (a + g, 0.0),
                   (Wc - a - g, 0.0), (Wc - a - g, d), (Wc - a, d), (Wc - a, 0.0)]
    bottom.append((Wc, 0.0))
    return clean(bottom + top)


def coping_bar(v, length, Wc, H, over):
    """A run of coping stones, length long, as one piece: (u across, l along, z up). Each stone is the
    full shape, with a joint between them; a slimmer core runs through underneath, so the joints
    look like recessed mortar but it all stays one piece."""
    prof = coping_profile(v.get('cope_style', 'saddle'), Wc, H, over, False)
    # the joint between stones: wider than a brick joint, so it still shows once it's scaled down
    j = max(_f(v, 'joint') * 2.5, 20.0) if _f(v, 'joint') > 0 else 0.0
    sl = max(_f(v, 'cope_len'), 0.0)
    if j <= 0 or sl <= 0 or length < 2.0 * sl:
        return prism(prof, 0.0, length)
    n = max(1, int(round(length / sl)))
    step = length / n
    jd = min(max(j * 1.5, 8.0), H * 0.3, Wc * 0.2)    # how far the joint goes in
    edge = min([z for u, z in prof if (u <= 1e-6 or u >= Wc - 1e-6) and z > 0] or [H])
    core = prism(rect(jd, 0.0, Wc - jd, max(edge - jd, H * 0.25)), 0.0, length)
    for k in range(n):
        a = k * step + (j / 2.0 if k > 0 else 0.0)
        b = (k + 1) * step - (j / 2.0 if k < n - 1 else 0.0)
        core.merged(prism(prof, a, b))
    return core


def coping_along(v, x0, x1, y0, Wc, zb, H, over):
    """A straight coping from x0 to x1, across y0 to y0 + Wc, its bottom at zb - one piece."""
    so = coping_bar(v, x1 - x0, Wc, H, over)          # (u, l, z)
    return so.mapped(lambda p: (x0 + p[1], y0 + p[0], zb + p[2]))


def pillar_cap(v, x0, y0, w, zb, H, over):
    """A cap on a square pillar w across: a slab hanging 'over' past it, with a pyramid on top
    (a plain slab for flat copings)."""
    style = v.get('cope_style', 'saddle')
    a0, b0, a1, b1 = x0 - over, y0 - over, x0 + w + over, y0 + w + over
    if style == 'flat':
        return box(a0, b0, zb, a1, b1, zb + H)
    hs = H * 0.45
    s = box(a0, b0, zb, a1, b1, zb + hs)
    top = Solid()                                     # the pyramid (a frustum for chamfered)
    cx, cy = (a0 + a1) / 2.0, (b0 + b1) / 2.0
    inset = (a1 - a0) * (0.3 if style == 'chamfer' else 0.5)
    q = [(a0, b0), (a1, b0), (a1, b1), (a0, b1)]
    r = [(a0 + inset, b0 + inset), (a1 - inset, b0 + inset), (a1 - inset, b1 - inset), (a0 + inset, b1 - inset)]
    z1, z2 = zb + hs * 0.98, zb + H
    top.add([(x, y, z1) for x, y in reversed(q)])
    if inset >= (a1 - a0) / 2.0 - 1e-6:
        for i in range(4):
            top.add([(q[i][0], q[i][1], z1), (q[(i + 1) % 4][0], q[(i + 1) % 4][1], z1), (cx, cy, z2)])
    else:
        top.add([(x, y, z2) for x, y in r])
        for i in range(4):
            j = (i + 1) % 4
            top.add([(q[i][0], q[i][1], z1), (q[j][0], q[j][1], z1), (r[j][0], r[j][1], z2), (r[i][0], r[i][1], z2)])
    return s.merged(_fix_outward(top))


def _flat(poly, z0, z1):
    """A plate lying flat: the outline in (x, y), from z0 up to z1."""
    so = prism(poly, z0, z1)                          # (x, y-as-z...) then turned to lie down
    return so.mapped(lambda p: (p[0], p[2], p[1])) if so is not None else None


def lining_layout(L_, v):
    """The inside of the arch (the barrel's underside) opened out flat: (outline, bricks) in
    (s, a) - s round the arch, a along the barrel - and its size. On a skew arch the barrel runs at
    an angle, so the opened-out shape is skewed and curved at the ends, worked out from the barrel."""
    t = math.tan(math.radians(L_.skew))
    k = math.sqrt(1.0 + t * t)
    pts = L_.pts
    ss, aa = [0.0], [pts[0][0] * t / k]
    for (x0, z0), (x1, z1) in zip(pts[:-1], pts[1:]):
        dx, dz = x1 - x0, z1 - z0
        along = dx * t / k
        ss.append(ss[-1] + math.sqrt(max(dx * dx + dz * dz - along * along, 0.0)))
        aa.append(x1 * t / k)
    y0, y1 = L_.wt * k, (L_.W - L_.wt) * k
    lo = min(aa) + y0
    low = [(s_, a_ + y0 - lo) for s_, a_ in zip(ss, aa)]
    up = [(s_, a_ + y1 - lo) for s_, a_ in zip(ss, aa)]
    outline = clean(low + list(reversed(up)))

    def edge(line, s_):
        for (sa, aa_), (sb, ab) in zip(line[:-1], line[1:]):
            if sa - 1e-9 <= s_ <= sb + 1e-9:
                f = (s_ - sa) / (sb - sa) if sb > sa else 0.0
                return aa_ + f * (ab - aa_)
        return line[-1][1] if s_ > line[-1][0] else line[0][1]
    bricks = []
    rel = 0.0                                          # plain: finish it as you like
    if rel > 0:
        j = max(_f(v, 'joint'), 1.0)
        ch, bl = 65.0 + j, 215.0 + j                  # a course, a brick (stretchers along the barrel)
        r = 0
        while r * ch < ss[-1] - 1.0:
            sa, sb = r * ch + j / 2.0, min((r + 1) * ch - j / 2.0, ss[-1] - j / 2.0)
            if sb - sa > 5.0:
                la, lb, ua, ub = edge(low, sa), edge(low, sb), edge(up, sa), edge(up, sb)
                off = (bl / 2.0) * (r % 2)
                a_ = math.floor((min(la, lb) - off) / bl) * bl + off
                while a_ < max(ua, ub):
                    q = [(sa, a_ + j / 2.0), (sb, a_ + j / 2.0), (sb, a_ + bl - j / 2.0), (sa, a_ + bl - j / 2.0)]
                    # keep the part between the two ends of the barrel
                    q = clip_half(q, -(lb - la), (sb - sa), (lb - la) * sa - (sb - sa) * la)
                    if len(q) >= 3:
                        q = clip_half(q, (ub - ua), -(sb - sa), -(ub - ua) * sa + (sb - sa) * ua)
                    if len(q) >= 3 and abs(area2(q)) > 20.0:
                        bricks.append(q)
                    a_ += bl
            r += 1
    return outline, bricks, ss[-1], max(p[1] for p in outline)


def lining_piece(L_, v):
    """The arch lining, printed flat and bent into the arch: a thin backing with the bricks standing
    up on it. Lies flat in the model, out in front of the bridge."""
    outline, bricks, s_len, a_len = lining_layout(L_, v)
    th = max(_f(v, 'lin_t'), 1.0)
    rel = 0.0
    so = _flat(outline, 0.0, th)
    for b in bricks:
        bs = _flat(b, th * 0.5, th + rel)
        if bs is not None:
            so.merged(bs)
    return so, s_len, a_len


def _mark(so, outside=None):
    """Tells Brick & Block Studio about a piece: outside = the way its outside face looks (square to
    the bridge), or None for a piece that's not a wall (no walling on it)."""
    if so is not None:
        so.outside = outside
        so.wall = outside is not None
    return so


def clip_ground(so, cut=-0.5):
    """A solid with everything below the ground cut away and the cut closed over - for arches sinking into
    the ground at the low end of a gradient. The cut is a hair below z = 0, so faces lying right on the
    ground are left whole. None if nothing is left."""
    if so is None:
        return None
    if min(p[2] for f in so.faces for p in f) >= cut:
        return so
    new = Solid()
    segs = []
    for i, f in enumerate(so.faces):
        zs = [p[2] for p in f]
        if min(zs) >= cut:
            new.add([tuple(p) for p in f], [[tuple(q) for q in h] for h in so.holes.get(i, ())])
            continue
        if max(zs) < cut:
            continue
        out = []
        n = len(f)
        exit_ = None
        first_entry = None
        for k in range(n):
            p, q = f[k], f[(k + 1) % n]
            pin, qin = p[2] >= cut, q[2] >= cut
            if pin:
                out.append(tuple(p))
            if pin != qin:
                t = (p[2] - cut) / (p[2] - q[2])
                c = (p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1]), cut)
                out.append(c)
                if pin:
                    exit_ = c
                elif exit_ is not None:
                    segs.append((c, exit_))           # the cap runs the other way round
                    exit_ = None
                else:
                    first_entry = c
        if exit_ is not None and first_entry is not None:
            segs.append((first_entry, exit_))
        if len(out) >= 3:
            hs = [[tuple(q) for q in h] for h in so.holes.get(i, ()) if min(q[2] for q in h) >= cut]
            new.add(out, hs)
    key = lambda p: (round(p[0], 3), round(p[1], 3))
    nxt = {}
    for a, b in segs:
        nxt.setdefault(key(a), []).append((a, b))
    for k0 in list(nxt.keys()):
        while nxt.get(k0):
            a, b = nxt[k0].pop()
            loop = [a]
            cur = b
            ok = True
            for _ in range(100000):
                kk = key(cur)
                if kk == key(loop[0]):
                    break
                if not nxt.get(kk):
                    ok = False
                    break
                loop.append(cur)
                _a, cur = nxt[kk].pop()
            if ok and len(loop) >= 3:
                new.add(loop)
    return _keep_marks(so, new) if new.faces else None


def arch_grad(L_, v):
    """On a gradient, how an arch bridge built level is moved up: f(x, z) -> z, or None.
    Each arch stays level, raised to the gradient's height at its middle; the piers between are raised
    in a straight line from one arch to the next; below the springing everything is stretched (the
    ground stays put); the deck, parapets and string course follow the gradient in a straight line;
    the spandrels between take up the difference."""
    if not v.get('grad') or getattr(L_, 'kind', 'arch') != 'arch':
        return None
    H, L, Zd = L_.H, L_.L, L_.Zd
    top0 = getattr(L_, 'top0', None)
    if H < 1.0 or top0 is None:
        return None
    h0 = top0
    d = lambda x: (top0 + (Zd - top0) * min(max(x, 0.0), L) / L) - Zd   # how far down the top is at x
    S, xs = L_.S, L_.xs
    # each arch is moved as one, its ring too - so the level part reaches past the opening by the ring's
    # depth (and any horseshoe bulge), but no further than halfway across the pier
    ext = L_.ring_tot + horseshoe_out(L_.shape, S) + 60.0
    ext = min(ext, max(L_.P / 2.0 - 1.0, 0.0), max(getattr(L_, 'As', L_.A) - 1.0, 0.0), max(L_.A - 1.0, 0.0))
    knots = [(0.0, d(0.0))]
    for x0 in xs:
        dk = d(x0 + S / 2.0)
        knots += [(x0 - ext, dk), (x0 + S + ext, dk)]
    knots.append((L, d(L)))

    def da(x):
        if x <= knots[0][0]:
            return knots[0][1]
        for (xa, ya), (xb, yb) in zip(knots[:-1], knots[1:]):
            if xa <= x <= xb:
                return ya if xb - xa < 1e-9 else ya + (yb - ya) * (x - xa) / (xb - xa)
        return knots[-1][1]
    # 1.46: the keystone's real height (K left at 0 still gives one a fifth of the ring up) - its top was
    # above this and got tilted with the gradient
    zc = H + L_.rise + L_.ring_tot + getattr(L_, 'kup', 0.0) + 1.0
    za = Zd - max(L_.dt, _f(v, 'str_h') if v.get('string') else 0.0)
    if za <= zc:
        za = zc + 1.0

    def f(x, z):
        if z <= H:
            a = da(x)
            # where the springing is still above the ground, stretch down to it (the ground stays put);
            # where it's sunk below the ground, just move down - clip_ground cuts away what's underground
            return z * (H + a) / H if H + a >= 0.0 else z + a
        if z <= zc:
            return z + da(x)
        if z >= za:
            return z + d(x)
        t = (z - zc) / (za - zc)
        return z + da(x) + (d(x) - da(x)) * t
    f.d = d
    f.h0 = h0
    f.dk = [d(x0 + S / 2.0) for x0 in xs]          # how far each arch is lowered
    return f


def wing_pieces(L_, v):
    """The wing walls (and their copings), for arch and steel bridges alike."""
    out = []
    W, L, wt = L_.W, L_.L, L_.wt
    if v.get('wing', 'none') != 'none':
        phi = math.radians(max(0.0, min(80.0, _f(v, 'wing_ang')))) if v.get('wing') == 'splayed' else 0.0
        poly = wing_poly(L_, v)
        # the coping along the sloping top: T thick (square to the slope), hanging U over each face
        ct_w, co_w = max(_f(v, 'cope_t'), 0.0), max(_f(v, 'cope_over'), 0.0)
        if v.get('wing_halves', True):
            # two skins, each half the thickness: brick each one on its own face (the outer half on
            # the outside, the inner half on the embankment side), glue them back to back
            plates = [(" (outer half)", prism(poly, 0.0, wt / 2.0), -1.0),
                      (" (inner half)", prism(poly, wt / 2.0, wt), 1.0)]
        else:
            plates = [("", prism(poly, 0.0, wt), -1.0)]
        if v.get('wing_cope', True) and ct_w > 0:
            # one piece down the sloping top, over both halves (and the glue line between them)
            (s0, z0), (s1, z1) = poly[3], poly[2]
            ln = math.hypot(s1 - s0, z1 - z0) or 1.0
            e_ = ((s1 - s0) / ln, (z1 - z0) / ln)
            n_ = (-e_[1], e_[0])                          # square to the slope, upwards
            cs = coping_bar(v, ln, wt + 2.0 * co_w, ct_w, co_w).mapped(
                lambda p: (s0 + e_[0] * p[1] + n_[0] * p[2], -co_w + p[0], z0 + e_[1] * p[1] + n_[1] * p[2]))
            plates.append((" coping", cs, None))
        ws = []
        eh = getattr(L_, 'end_half', (False, False))
        for end in ('start', 'finish'):
            if eh[0 if end == 'start' else 1]:
                continue                                  # a half pier: another section joins on here
            for side in ('front', 'back'):
                base, d, mm = wing_frame('start' if end == 'start' else 'end', side, phi, L, W)

                def to(p, base=base, d=d, mm=mm):
                    s_, t_, z_ = p
                    return (base[0] + d[0] * s_ + mm[0] * t_, base[1] + d[1] * s_ + mm[1] * t_, z_)
                for tail, plate, way in plates:
                    ws.append(("Wing wall - %s %s%s" % (end, side, tail), 'coping' if way is None else 'wing',
                               _mark(plate.mapped(to), None if way is None else
                                     (mm[0] * way, mm[1] * way, 0.0))))
        out.append(("Bridge wing walls", ws))
    return out


def bridge_pieces(L_, v, parts=True, infill=True, fill_list=None):
    """[(kind, [(name, type, solid)])], notes. parts: the bridge itself; infill: the arch infill."""
    if getattr(L_, 'kind', 'arch') == 'steel':
        return steel_pieces(L_, v, parts)
    out, notes = [], []
    W, L, H, Zd = L_.W, L_.L, L_.H, L_.Zd
    wt, S = L_.wt, L_.S
    n = L_.n
    FRONT, BACK = (0.0, -1.0, 0.0), (0.0, 1.0, 0.0)
    if parts:
        f = prism(L_.face, 0.0, wt, getattr(L_, 'spandrels', []))
        rings = []
        in_walls = v.get('rings_in_walls', True)
        for k, x0 in enumerate(L_.xs):
            if getattr(L_, 'ring_cut', False):
                r = ring_piece(L_, v, x0, into=wt)      # fills the ring's space right through the wall
            else:
                r = ring_piece(L_, v, x0, into=min(1.0, wt * 0.25) if in_walls else 0.0)
            if r is None:
                continue
            if in_walls:
                f.merged(r)                     # built into the face wall: one piece, attached
            else:
                rings.append(("Arch %d - ring front" % (k + 1), 'ring', _mark(r)))
                rings.append(("Arch %d - ring back" % (k + 1), 'ring', _mark(_back(r, W))))
        out.append(("Face walls", [("Face wall - front", 'face', _mark(f, FRONT)),
                                   ("Face wall - back", 'face', _mark(_back(f, W), BACK))]))
        if rings:
            out.append(("Arch rings", rings))
        barrels = []
        m = (len(L_.pts) - 1) // 2
        for k, x0 in enumerate(L_.xs):
            np_ = len(L_.pts) - 1
            if v.get('split_barrel') and L_.shape != 'flat':
                for nm, (a, b) in (("left", (0.0, float(m))), ("right", (float(m), float(np_)))):
                    bb = _shift(band(L_.pts, L_.nrm, a, b, 0.0, L_.bt), x0, H)
                    barrels.append(("Arch %d - barrel %s half" % (k + 1, nm), 'barrel',
                                    _mark(prism(bb, wt, W - wt))))
            else:
                bb = _shift(band(L_.pts, L_.nrm, 0.0, float(np_), 0.0, L_.bt), x0, H)
                barrels.append(("Arch %d - barrel" % (k + 1), 'barrel', _mark(prism(bb, wt, W - wt))))
        out.append(("Barrels", barrels))
        if v.get('lining', True) and L_.shape != 'flat':
            # one lining fits every arch (they're all the same): print one for each
            lin, s_len, a_len = lining_piece(L_, v)
            gap = 3000.0 + (_f(v, 'wing_len') if v.get('wing', 'none') != 'none' else 0.0)
            lin = lin.mapped(lambda p: (L_.xs[0] + p[1], -gap - p[0], p[2]))
            lin.flat_world = True                 # laid out flat, not skewed with the bridge
            out.append(("Arch lining", [("Arch lining - print %d, bend into %s (%.0f x %.0f)" % (
                L_.n, "each arch" if L_.n > 1 else "the arch", s_len, a_len), 'lining', _mark(lin))]))
        ts = min(max(_f(v, 'side_t'), 1.0), L_.P / 2.0 - 1.0, L_.A - 1.0, getattr(L_, 'As', L_.A) - 1.0)
        sides = []
        if H > 1.0:
            for k, x0 in enumerate(L_.xs):
                # their outside faces into the arch, where you see them
                sides.append(("Arch %d - pier side left" % (k + 1), 'side',
                              _mark(box(x0 - ts, wt, 0.0, x0, W - wt, H), (1.0, 0.0, 0.0))))
                sides.append(("Arch %d - pier side right" % (k + 1), 'side',
                              _mark(box(x0 + S, wt, 0.0, x0 + S + ts, W - wt, H), (-1.0, 0.0, 0.0))))
            out.append(("Pier sides", sides))
        if getattr(L_, 'pilasters', None):
            ps_, cap = [], min(250.0, _f(v, 'cope_t') or 150.0)
            for k, (xa, xb, po, top) in enumerate(L_.pilasters):
                q = box(xa, -po, 0.0, xb, 0.0, top - cap)
                c_ = box(xa - 60.0, -po - 60.0, top - cap, xb + 60.0, 0.0, top)
                q.merged(c_)
                ps_.append(("Pilaster %d - front" % (k + 1), 'pillar', _mark(q, FRONT)))
                ps_.append(("Pilaster %d - back" % (k + 1), 'pillar', _mark(_back(q, W), BACK)))
            out.append(("Pilasters", ps_))
        if L_.cutwaters:
            cws = []
            for k, (xa, xb, co, ch) in enumerate(L_.cutwaters):
                c_ = cutwater(xa, xb, co, ch)
                cws.append(("Pier %d - cutwater front" % (k + 1), 'cutwater', c_))
                cws.append(("Pier %d - cutwater back" % (k + 1), 'cutwater', _back(c_, W)))
            out.append(("Cutwaters", cws))
        out.append(("Bridge deck", [("Deck", 'deck', box(0.0, wt, Zd - L_.dt, L, W - wt, Zd))]))
        eh = getattr(L_, 'end_half', (False, False))
        if v.get('end_walls', True):
            te = min(max(_f(v, 'end_t'), 1.0), L_.A, getattr(L_, 'As', L_.A))
            ew = []
            if True:
                ew.append(("End wall - start", 'end', _mark(box(0.0, wt, 0.0, te, W - wt, Zd - L_.dt), (-1.0, 0.0, 0.0))))
            if True:
                ew.append(("End wall - finish", 'end', _mark(box(L - te, wt, 0.0, L, W - wt, Zd - L_.dt), (1.0, 0.0, 0.0))))
            if ew:
                out.append(("End walls", ew))
        par = []
        ph, pt = max(_f(v, 'par_h'), 0.0), max(_f(v, 'par_t'), 1.0)
        ct, co = max(_f(v, 'cope_t'), 0.0), max(_f(v, 'cope_over'), 0.0)
        pw = max(_f(v, 'pil_w'), pt) if v.get('pillars') else 0.0
        # the parapet runs right to a half-pier end (no pillar there), so the next section carries on
        pa_ = 0.0 if eh[0] else pw
        pb_ = L if eh[1] else L - pw
        pil_ends = [(nm, xa) for nm, xa, h_ in (("start", 0.0, eh[0]), ("finish", L - pw, eh[1])) if not h_]

        def coping_runs():
            got = []
            for side in ('front', 'back'):
                rs = _runs(pa_, pb_, refuge_gaps(L_, v, side))
                for i, (ra, rb) in enumerate(rs):
                    c_ = coping_along(v, ra, rb, -co, pt + 2.0 * co, Zd + ph - ct, ct, co)
                    tag = side if len(rs) == 1 else "%s %d" % (side, i + 1)
                    got.append(("Coping - " + tag, 'coping', _mark(c_ if side == 'front' else _back(c_, W))))
            return got
        if ph > ct + 1.0 and v.get('par_halves', True):
            # two halves each side, like the wing walls: the outer half (the face of the bridge) and the
            # inner half (the deck side), each one piece - its wall, half of each pillar and half the
            # coping - flat on the glue face down the middle. Brick each on its own side, glue together.
            pu = max(_f(v, 'pil_up'), 0.0)
            hm = pt / 2.0                                   # the glue face
            # The coping and the pillar caps are one piece each, on top of both halves - over the glue line.
            for nm, y0, y1, py0, py1, way in (("outer half", 0.0, hm, hm - pw / 2.0, hm, FRONT),
                                              ("inner half", hm, pt, hm, hm + pw / 2.0, BACK)):
                for side in ('front', 'back'):
                    rs = _runs(pa_, pb_, refuge_gaps(L_, v, side))
                    for i, (ra, rb) in enumerate(rs):
                        half = box(ra, y0, Zd, rb, y1, Zd + ph - ct)
                        if pw:
                            for _nm, xa in pil_ends:
                                if abs(xa + pw - ra) < 1.0 or abs(xa - rb) < 1.0:
                                    half.merged(box(xa, py0, Zd, xa + pw, py1, Zd + ph + pu))
                        tag = side if len(rs) == 1 else "%s %d" % (side, i + 1)
                        par.append(("Parapet - %s (%s)" % (tag, nm), 'parapet',
                                    _mark(half, way) if side == 'front' else
                                    _mark(_back(half, W), (0.0, -way[1], 0.0))))
            if ct > 0:
                par += coping_runs()
            if pw and v.get('pil_caps', True) and ct > 0:
                for nm, xa in pil_ends:
                    q = pillar_cap(v, xa, hm - pw / 2.0, pw, Zd + ph + pu, ct, min(co, pw * 0.15))
                    par += [("Pillar cap %s - front" % nm, 'coping', _mark(q)),
                            ("Pillar cap %s - back" % nm, 'coping', _mark(_back(q, W)))]
        elif ph > ct + 1.0:
            for side in ('front', 'back'):
                rs = _runs(pa_, pb_, refuge_gaps(L_, v, side))
                for i, (ra, rb) in enumerate(rs):
                    p_ = box(ra, 0.0, Zd, rb, pt, Zd + ph - ct)
                    tag = side if len(rs) == 1 else "%s %d" % (side, i + 1)
                    par.append(("Parapet - " + tag, 'parapet', _mark(p_, FRONT) if side == 'front' else
                                _mark(_back(p_, W), BACK)))
            if ct > 0:
                par += coping_runs()
            if pw:
                pu = max(_f(v, 'pil_up'), 0.0)
                for nm, xa in pil_ends:
                    q = box(xa, pt / 2.0 - pw / 2.0, Zd, xa + pw, pt / 2.0 + pw / 2.0, Zd + ph + pu)
                    par += [("Pillar %s - front" % nm, 'pillar', q), ("Pillar %s - back" % nm, 'pillar', _back(q, W))]
                    if v.get('pil_caps', True) and ct > 0:
                        cp = pillar_cap(v, xa, pt / 2.0 - pw / 2.0, pw, Zd + ph + pu, ct, min(co, pw * 0.15))
                        par += [("Pillar cap %s - front" % nm, 'coping', cp),
                                ("Pillar cap %s - back" % nm, 'coping', _back(cp, W))]
        if v.get('string', True):
            sh, so = max(_f(v, 'str_h'), 1.0), max(_f(v, 'str_out'), 1.0)
            # 1.44: kept above the arch rings (and keystones) - a tall string course went through them
            # on a gradient each arch stays level while the string course climbs past it, so it comes
            # down nearer the ring on the downhill side of the crown: allow for the slope as well
            g_ = 0.0
            if arch_grad(L_, v) is not None and getattr(L_, 'top0', None) is not None and L > 0:
                g_ = (Zd - L_.top0) / L
            room = Zd - (H + L_.rise + L_.ring_tot + getattr(L_, 'kup', 0.0)) - 25.0
            for x_, z_ in offset_line(L_.pts, L_.nrm, L_.ring_tot):
                room = min(room, Zd + g_ * (x_ - S / 2.0) - (H + z_) - 25.0)
            z_ring = Zd - room
            if Zd - sh < z_ring:
                if room >= 50.0:
                    notes.append("The string course (V %.0f) would go through the arch rings - made %.0f tall "
                                 "to fit above them (or raise the bridge's height)." % (sh, room))
                    sh = room
                else:
                    notes.append("No room for the string course between the arch rings and the deck - left out "
                                 "(raise the bridge's height to have one).")
                    sh = 0.0
        if v.get('string', True) and sh > 0.0:
            for side in ('front', 'back'):
                rs = _runs(0.0, L, refuge_gaps(L_, v, side, REF_WALL))
                for i, (ra, rb) in enumerate(rs):
                    s_ = box(ra, -so, Zd - sh, rb, 0.0, Zd)
                    par.append(("String course - " + (side if len(rs) == 1 else "%s %d" % (side, i + 1)), 'string',
                                s_ if side == 'front' else _back(s_, W)))
        if par:
            out.append(("Bridge parapets", par))
        if getattr(L_, 'refuges', None):
            out.append(("Refuges", refuge_pieces(L_, v)))
        if arch_grad(L_, v) is None:
            out += wing_pieces(L_, v)
    if infill:
        want, why = parse_fill(v.get('fill', ''), n) if fill_list is None else (fill_list, None)
        if why:
            notes.append(why)
        fs = []
        side = v.get('fill_side', 'front')
        ti = max(_f(v, 'fill_t'), 1.0)
        yb = min(max(_f(v, 'fill_back'), 0.0), W / 2.0 - ti)
        for k in want:
            outline, holes, nts = infill_front(L_, v, k - 1)
            notes += nts
            pl = prism(outline, yb, yb + ti, holes)
            if pl is None:
                continue
            if side in ('front', 'both'):
                fs.append(("Arch %d - infill front" % k, 'infill', _mark(pl, FRONT)))
            if side in ('back', 'both'):
                fs.append(("Arch %d - infill back" % k, 'infill', _mark(_back(pl, W), BACK)))
        if fs:
            out.append(("Arch infill", fs))
    out = [(kind, [b for b in bs if b[2] is not None]) for kind, bs in out]
    g = arch_grad(L_, v)
    if g is not None:
        # the gradient: each arch level at its own height, the deck climbing (the lining is laid out flat
        # in front, so it's left as it is)
        mp = lambda p: (p[0], p[1], g(p[0], p[2]))
        # a refuge climbs with the parapet it's in, whole (anything on the ground stays on the ground)
        mr = lambda p: (p[0], p[1], p[2] + g.d(p[0]) if p[2] > 1.0 else p[2])
        out = [(kind, [(nm, t, so if nm.startswith("Arch lining") else
                        clip_ground(so.mapped(mr if nm.startswith("Refuge") else mp)))
                       for nm, t, so in bs]) for kind, bs in out if kind != "Arch infill"]
        out = [(kind, [b for b in bs if b[2] is not None]) for kind, bs in out]
        if infill:
            # each arch's infill built at that arch's own height, so the doors and windows are their real
            # size. An arch too low for the door is left open or bricked up; one sunk into the ground is
            # built at ground level and moved down, cut off at the ground
            want, _why = parse_fill(v.get('fill', ''), n) if fill_list is None else (fill_list, None)
            fs = []
            low = v.get('low_fill', 'fill')
            dw, dh = _f(v, 'door_w'), _f(v, 'door_h') or 2400.0
            nlow = 0
            for k in want:
                hk = L_.H + g.dk[k - 1]
                fits = True
                if dw > 0:
                    zi = min(_line_z_at(L_.pts, S / 2.0 - dw / 2.0) or 0.0, _line_z_at(L_.pts, S / 2.0 + dw / 2.0) or 0.0)
                    fits = hk >= 0.0 and hk + zi - 100.0 >= dh
                vk = dict(v, grad=False, height=max(hk, 0.0))
                if not fits:
                    nlow += 1
                    if low == 'open':
                        continue
                    vk.update(door_w=0.0, win_n=0, fanlight=False)        # bricked up
                try:
                    Lk = bridge_layout(vk, L_.S)
                    got, nts = bridge_pieces(Lk, vk, parts=False, infill=True, fill_list=[k])
                    if fits:
                        notes += nts
                    dx = L_.xs[k - 1] - Lk.xs[k - 1]          # along past any ramp at the start
                    dz = min(hk, 0.0)                         # sunk into the ground
                    for _kind, bs in got:
                        for nm, t, so in bs:
                            if dx or dz:
                                so = so.mapped(lambda p, dx=dx, dz=dz: (p[0] + dx, p[1], p[2] + dz))
                            so = clip_ground(so)
                            if so is not None:
                                fs.append((nm if fits else nm + (" (bricked up)" if low != 'open' else ""), t, so))
                except Exception as e:
                    notes.append("Arch %d's infill wasn't made: %s" % (k, e))
            if nlow:
                notes.append("%d arch%s too low for the door - %s." % (
                    nlow, "" if nlow == 1 else "es", "left open" if low == 'open' else "bricked up"))
            if fs:
                out.append(("Arch infill", fs))
        if parts:
            # the wing walls at each end at that end's height
            for x_, end in ((0.0, " - start"), (L_.L, " - finish")):
                Lw = copy.copy(L_)
                Lw.Zd = L_.Zd + g.d(x_)
                for kind, ws in wing_pieces(Lw, v):
                    ws = [w_ for w_ in ws if end in w_[0]]
                    if ws:
                        out.append((kind, ws))
    return [(kind, bs) for kind, bs in out if bs], notes


# ---------------------------------------------------------------------------
# Steel girder bridges (version 1.9): the girders, floor and bearings, on masonry abutments and piers
# ---------------------------------------------------------------------------
MODEL_SCALES = [("1:80", 80.0), ("OO  1:76.2", 76.2), ("HO  1:87", 87.0), ("TT  1:120", 120.0),
                ("N  1:148 (British)", 148.0), ("N  1:160", 160.0), ("O  1:43.5", 43.5), ("O  1:48 (US)", 48.0),
                ("S  1:64", 64.0), ("G  1:22.5", 22.5), ("Z  1:220", 220.0), ("1:100", 100.0),
                ("Custom (type it in)", -1.0)]
CROSSINGS = [("-- pick what it goes over --", None),
             ("A road (5.1 m headroom)", dict(headroom=5100.0, cutwaters=False)),
             ("A railway (4.8 m headroom)", dict(headroom=4800.0, cutwaters=False)),
             ("A river (4 m headroom, cutwaters on the piers)", dict(headroom=4000.0, cutwaters=True)),
             ("A canal (3 m headroom)", dict(headroom=3000.0, cutwaters=False)),
             ("A lane or footpath (3 m headroom)", dict(headroom=3000.0, cutwaters=False)),
             ("A valley or low ground (12 m up)", dict(headroom=12000.0, cutwaters=False)),
             ("Something else - I'll type the height to clear", 'custom')]
GRAD_ENDS = [("Arches all the way, sinking into the ground", 'arches'), ("A solid ramp wall", 'ramp')]
LOW_FILLS = [("Brick them up", 'fill'), ("Leave them open", 'open')]
UNIT_MODES = [("Real-world mm (full size)", 'real'), ("Model mm (at my model scale)", 'model')]
MM_MODEL = " mm (model)"
BRIDGE_KINDS = [("Brick or stone arches", 'arch'), ("Steel girders", 'steel')]
STEEL_TYPES = [("Through plate girder (girders at the sides, deck between)", 'through'),
               ("Trough floor (through girders, troughs under the deck)", 'trough'),
               ("Box girders at the sides", 'box'),
               ("Deck girder (girders under the deck, railings on top)", 'deck'),
               ("Warren truss (zig-zag sides)", 'warren'),
               ("Warren truss with verticals", 'warren_v'),
               ("Pratt / N truss (verticals, diagonals to the middle)", 'pratt'),
               ("Lattice girder (criss-cross diamond sides)", 'lattice'),
               ("Bowstring (curved top, lattice sides)", 'bowstring')]
TRUSSES = ('warren', 'warren_v', 'pratt', 'lattice', 'bowstring')
PIER_KINDS = [("Stone piers", 'stone'), ("Steel trestle towers", 'trestle'),
              ("Steel columns (a pair under each girder end)", 'columns')]
PIER_FRAMES = [("Braces full thickness (one piece, prints flat either way)", 'full'),
               ("Slim braces (each frame in two halves, glued together)", 'halves')]
GIRDER_ENDS = [("Rounded top corners", 'rounded'), ("Sloped top corners", 'sloped'), ("Square", 'square')]
STEEL_NAMES = {'through': "through plate girder", 'trough': "trough girder", 'box': "box girder",
               'deck': "deck girder", 'warren': "Warren truss", 'warren_v': "Warren truss (with verticals)",
               'pratt': "Pratt truss", 'lattice': "lattice girder", 'bowstring': "bowstring girder"}


def polyline_normals(pts):
    """Outward normals at each point of a line running left-bottom, up, over and down (the outside is
    on the left as you go along it). Corners get mitred normals, so an offset keeps its thickness."""
    n = len(pts)
    seg = []
    for i in range(n - 1):
        (x0, z0), (x1, z1) = pts[i], pts[i + 1]
        d = math.hypot(x1 - x0, z1 - z0) or 1.0
        seg.append((-(z1 - z0) / d, (x1 - x0) / d))
    out = []
    for i in range(n):
        if i == 0:
            out.append(seg[0])
        elif i == n - 1:
            out.append(seg[-1])
        else:
            a, b = seg[i - 1], seg[i]
            m = (a[0] + b[0], a[1] + b[1])
            ml = math.hypot(*m) or 1.0
            m = (m[0] / ml, m[1] / ml)
            k = max(m[0] * a[0] + m[1] * a[1], 0.3)
            out.append((m[0] / k, m[1] / k))
    return out


def girder_top(x0, x1, zb, zt, ends, r):
    """The top edge of a girder from the bottom of its left end, up, along and down the right end:
    (points, normals). zb = the top of the bottom flange, zt = the top of the girder."""
    D = zt - zb
    r = min(max(r, 0.0), D * 0.95, (x1 - x0) * 0.45)
    if ends == 'square' or r < 1.0:
        pts = [(x0, zb), (x0, zt), (x1, zt), (x1, zb)]
    elif ends == 'sloped':
        pts = [(x0, zb), (x0, zt - r), (x0 + r, zt), (x1 - r, zt), (x1, zt - r), (x1, zb)]
    else:
        pts = [(x0, zb), (x0, zt - r)]
        for k in range(1, 12):
            t = math.pi - (math.pi / 2.0) * k / 12.0
            pts.append((x0 + r + r * math.cos(t), zt - r + r * math.sin(t)))
        pts += [(x0 + r, zt), (x1 - r, zt)]
        for k in range(1, 12):
            t = math.pi / 2.0 - (math.pi / 2.0) * k / 12.0
            pts.append((x1 - r + r * math.cos(t), zt - r + r * math.sin(t)))
        pts += [(x1, zt - r), (x1, zb)]
    pts = clean(pts) if len(clean(pts)) == len(pts) else pts
    return pts, polyline_normals(pts)


def _line_z_at(line, x):
    """The highest z of a line at x (the top of the web there), or None."""
    best = None
    for (xa, za), (xb, zb) in zip(line[:-1], line[1:]):
        lo, hi = min(xa, xb), max(xa, xb)
        if lo - 1e-6 <= x <= hi + 1e-6:
            z = za if abs(xb - xa) < 1e-9 else za + (x - xa) * (zb - za) / (xb - xa)
            if abs(xb - xa) < 1e-9:
                z = max(za, zb)
            best = z if best is None else max(best, z)
    return best


def _hexagon(cx, cz, d):
    r = d / 2.0
    return [(cx + r * math.cos(math.pi / 6.0 + k * math.pi / 3.0), cz + r * math.sin(math.pi / 6.0 + k * math.pi / 3.0))
            for k in range(6)]


def steel_layout(v, span=None):
    """Like bridge_layout, for a steel girder bridge: masonry abutments (and piers between the spans)
    with the girders sitting on bearings on them. x = 0 at the start, y = 0 the front face."""
    L_ = Layout()
    L_.problems = []
    L_.kind = 'steel'
    n = max(1, _i(v, 'arches'))
    S = float(span if span is not None else _f(v, 'span'))
    if S < 1000.0:
        raise ValueError("The span is too small (%.0f mm) - at least 1000 mm for a steel girder." % S)
    P = max(_f(v, 'pier_w'), 1.0)
    A = max(_f(v, 'abut_len'), 1.0)
    H = max(_f(v, 'height'), 0.0)
    W = max(_f(v, 'width'), 1500.0)
    st = v.get('steel', 'through')
    if st not in STEEL_NAMES:
        st = 'through'
    D = max(_f(v, 'gird_d'), 200.0)
    bf = max(_f(v, 'gird_bf'), 60.0)
    tf = min(max(_f(v, 'gird_tf'), 5.0), D / 4.0)
    tw = min(max(_f(v, 'gird_tw'), 5.0), bf)
    if st == 'box':
        lip = min(max(_f(v, 'box_lip'), 0.0), bf / 3.0)
        tw = bf - 2.0 * lip
    so = min(max(_f(v, 'stiff_out'), 0.0), (bf - tw) / 2.0)
    stt = max(_f(v, 'stiff_t'), 2.0)
    seat = max(_f(v, 'seat'), 50.0)
    top_seat = A - 100.0
    if n > 1:
        top_seat = min(top_seat, P / 2.0 - 25.0)
    if seat > top_seat:
        seat = max(top_seat, 50.0)
        L_.problems.append("The girders' seat (BH) was cut to %.0f mm to fit on the abutments%s." % (
            seat, " and piers" if n > 1 else ""))
    gap = 25.0
    bh = max(_f(v, 'bear_h'), 0.0)
    pt = max(_f(v, 'plate_t'), 5.0)
    Zg = H + bh
    if st == 'deck':
        c = min(max(_f(v, 'gird_in'), bf / 2.0), W / 2.0 - bf / 2.0 - 50.0)
        Zd = Zg + D + pt
    else:
        c = bf / 2.0
        fd = max(_f(v, 'floor_d'), pt + 10.0)
        if fd > D - tf:
            L_.problems.append("The floor (BK %.0f mm) is deeper than the girders - the rails would be above "
                               "them. Deeper girders (BA) or a shallower floor." % fd)
            fd = max(D - tf, pt + 10.0)
        Zd = Zg + fd
        if W < 2.0 * bf + 1000.0:
            raise ValueError("The bridge is too narrow (%.0f mm) for girders %.0f mm wide each side." % (W, bf))
    L = 2.0 * A + n * S + (n - 1) * P
    xs = [A + k * (S + P) for k in range(n)]
    wt = min(max(_f(v, 'wall_t'), 1.0), W / 3.0)
    dt = min(max(_f(v, 'deck_t'), 1.0), max(Zd - H - 10.0, 1.0))
    L_.__dict__.update(dict(shape='flat', n=n, S=S, P=P, A=A, H=H, W=W, pts=[(0.0, 0.0), (S, 0.0)],
                            nrm=[(0.0, 1.0), (0.0, 1.0)], rise=0.0, style='none', rings=0, rd=0.0,
                            ring_tot=0.0, wt=wt, bt=0.0, cover=0.0, dt=dt, Zd=Zd, L=L, xs=xs,
                            skew=max(-60.0, min(60.0, _f(v, 'skew'))), steel=st, D=D, bf=bf, tf=tf,
                            tw=tw, so=so, stt=stt, seat=seat, gap=gap, bh=bh, pt=pt, Zg=Zg, c=c,
                            blocks=[], key=None, ring_band=[], openings=[]))
    # the masonry: the abutments (with the ballast wall behind the girder ends) and the piers
    b0 = A - seat - gap
    faces = [("start abutment", [(0.0, 0.0), (A, 0.0), (A, H), (b0, H), (b0, Zd), (0.0, Zd)]),
             ("finish abutment", [(L - A, 0.0), (L, 0.0), (L, Zd), (L - b0, Zd), (L - b0, H), (L - A, H)])]
    pk = v.get('pier_kind', 'stone') if n > 1 else 'stone'
    L_.pier_kind = pk
    if pk == 'stone':
        for k in range(n - 1):
            faces.append(("pier %d" % (k + 1), rect(xs[k] + S, 0.0, xs[k + 1], H)))
    else:
        lw = max(_f(v, 'leg_w'), 50.0)
        L_.lw = lw
        L_.cap_d = min(max(_f(v, 'cap_d'), 50.0), max(H - 500.0, 50.0))
        L_.Ztop = H - L_.cap_d
        L_.fh = min(max(_f(v, 'foot_h'), 0.0), L_.Ztop * 0.3)
        L_.batter = max(_f(v, 'batter'), 0.0) if pk == 'trestle' else 0.0
        if pk == 'trestle' and P < 2.0 * lw + 100.0:
            L_.problems.append("The piers (D %.0f mm) are too narrow for a trestle tower with %.0f mm legs - "
                               "at least %.0f mm." % (P, lw, 2.0 * lw + 100.0))
        if L_.Ztop < 500.0:
            raise ValueError("The bridge is too low (C %.0f mm) for steel piers - at least %.0f mm." % (
                H, L_.cap_d + 500.0))
    L_.faces = faces
    L_.face = faces[0][1]
    # each span's girders: from x0 - seat to x0 + S + seat
    L_.girders = [(x0 - seat, x0 + S + seat) for x0 in xs]
    # a gradient: low at the start, climbing to full height (C) at the finish
    L_.hx = None
    if v.get('grad') and H > 1.0:
        # CG is the height of the top (rail level) at the start: the bearings there are that much lower
        h0 = min(max(_f(v, 'h_start') - (Zd - H), 0.0), H)
        if H - h0 > 1.0:
            L_.h0 = h0
            L_.hx = (lambda x, h0=h0, H=H, L=L: h0 + (H - h0) * min(max(x, 0.0), L) / L)
            if pk != 'stone':
                for k in range(n - 1):
                    if L_.hx(xs[k] + S + P / 2.0) - L_.cap_d < 500.0:
                        L_.problems.append("Pier %d is too low at the start of the gradient for a steel pier - "
                                           "a higher start (CG) or fewer spans." % (k + 1))
                        break
    L_.cutwaters = []
    if v.get('cutwaters') and n > 1 and pk == 'stone':
        co = _f(v, 'cut_out') or P / 2.0
        ch = _f(v, 'cut_h') or H
        for k in range(n - 1):
            L_.cutwaters.append((xs[k] + S, xs[k + 1], co, min(ch, H - 10.0)))
    return L_


def _bar2(p, q, w):
    """A straight bar w wide from p to q, as an outline (2D)."""
    dx, dy = q[0] - p[0], q[1] - p[1]
    ln = math.hypot(dx, dy) or 1.0
    nx, ny = -dy / ln * w / 2.0, dx / ln * w / 2.0
    return [(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny), (p[0] - nx, p[1] - ny)]


def _octagon(cx, cy, d):
    r = d / 2.0 / math.cos(math.pi / 8.0)
    return [(cx + r * math.cos(math.pi / 8.0 + k * math.pi / 4.0), cy + r * math.sin(math.pi / 8.0 + k * math.pi / 4.0))
            for k in range(8)]


def _clip_x(poly, xm, keep_low):
    """The part of an outline (x, y) on one side of the line x = xm."""
    out = []
    n = len(poly)
    inside = (lambda p: p[0] <= xm + 1e-9) if keep_low else (lambda p: p[0] >= xm - 1e-9)
    for i in range(n):
        p, q = poly[i], poly[(i + 1) % n]
        pin, qin = inside(p), inside(q)
        if pin:
            out.append(p)
        if pin != qin:
            t = (xm - p[0]) / (q[0] - p[0])
            out.append((xm, p[1] + t * (q[1] - p[1])))
    return out


def _frame_halves(v, d):
    """How a steel pier frame d thick is made: [(t0, t1, brace t0, brace t1, name)] - the full frame in
    one piece, or two halves split down the middle, the slim braces on each half's glue face."""
    if v.get('pier_frames', 'full') != 'halves':
        return [(0.0, d, 0.0, d, "")]
    tb = min(max(_f(v, 'brace_t'), 4.0), d)
    m = d / 2.0
    return [(0.0, m, m - tb / 2.0, m, " - half 1"), (m, d, m, m + tb / 2.0, " - half 2")]


def _pier_legs(L_):
    """Where the legs are across the bridge: (front bottom, front top) y; the back ones mirror them."""
    c = L_.c
    return c - L_.batter, c


def _levels(L_, v, span_across):
    """The heights of the struts of a trestle: bays about as tall as the tower is wide."""
    Zt = L_.Ztop
    h = _f(v, 'tr_bay') or max(span_across, 500.0)
    m = max(1, int(round(Zt / h)))
    return [Zt * k / m for k in range(m + 1)]


def trestle_pieces(L_, v, k):
    """One trestle tower between spans k and k+1: two bents (the frames across the bridge, each flat), two
    side frames (along the bridge, each flat), a cap beam on top and the footings. [(name, type, solid)]"""
    W, lw, Zt = L_.W, L_.lw, L_.Ztop
    a, b = L_.xs[k] + L_.S, L_.xs[k + 1]
    bw = max(_f(v, 'brace_w'), 20.0)
    yb, yt = _pier_legs(L_)
    lv = _levels(L_, v, W - 2.0 * yt)
    brace = v.get('pier_brace', True)

    def leg_y(z, back=False):
        y = yb + (yt - yb) * z / Zt
        return W - y if back else y
    out = []
    # a bent: both legs, the struts across and an X in each bay - in (y, z), lw thick along the bridge
    polys = [[(yb - lw / 2.0, 0.0), (yb + lw / 2.0, 0.0), (yt + lw / 2.0, Zt), (yt - lw / 2.0, Zt)],
             [(W - yb - lw / 2.0, 0.0), (W - yb + lw / 2.0, 0.0), (W - yt + lw / 2.0, Zt), (W - yt - lw / 2.0, Zt)]]
    thin = []
    for i, z in enumerate(lv):
        if i == 0:
            continue
        zc = min(z, Zt - bw / 2.0)
        thin.append(_bar2((leg_y(zc), zc), (leg_y(zc, True), zc), bw))
        if brace:
            z0 = lv[i - 1]
            thin.append(_bar2((leg_y(z0), z0), (leg_y(z, True), z), bw * 0.8))
            thin.append(_bar2((leg_y(z0, True), z0), (leg_y(z), z), bw * 0.8))
    for nm, x0, way in (("start", a, 1.0), ("finish", b - lw, -1.0)):
        # in one piece: everything full thickness, so it prints flat either way up. In halves: each half
        # has half the legs, and the slim struts and braces on its glue face
        for t0, t1, b0, b1, hn in _frame_halves(v, lw):
            so = None
            for pl in polys:
                p_ = prism(pl, t0, t1).mapped(lambda p, x0=x0: (x0 + p[1], p[0], p[2]))
                so = p_ if so is None else so.merged(p_)
            for pl in thin:
                so.merged(prism(pl, b0, b1).mapped(lambda p, x0=x0: (x0 + p[1], p[0], p[2])))
            out.append(("Pier %d - trestle bent %s%s" % (k + 1, nm, hn), 'girder', _mark(so)))
    # the side frames, between the bents: struts and an X in each bay, in the slope of the legs
    if b - a > 2.0 * lw + 2.0 * bw:
        xa, xb = a + lw, b - lw
        side = None
        for i, z in enumerate(lv):
            if i == 0:
                continue
            zc = min(z, Zt - bw / 2.0)
            parts = [rect(xa, zc - bw / 2.0, xb, zc + bw / 2.0)]
            if brace:
                z0 = lv[i - 1]
                parts += [_bar2((xa, z0), (xb, z), bw * 0.8), _bar2((xa, z), (xb, z0), bw * 0.8)]
            for pl in parts:
                p_ = prism(pl, -lw * 0.25, lw * 0.25)
                side = p_ if side is None else side.merged(p_)
        if side is not None:
            sheared = side.mapped(lambda p: (p[0], p[1] + leg_y(max(0.0, min(p[2], Zt))), p[2]))
            out.append(("Pier %d - trestle side frame front" % (k + 1), 'girder', _mark(sheared)))
            out.append(("Pier %d - trestle side frame back" % (k + 1), 'girder', _mark(_back(sheared, W))))
    # the cap beam the girders' bearings sit on
    m_ = 100.0
    cap = box(a, min(yt, L_.c - L_.bf / 2.0) - lw / 2.0 - m_, Zt, b,
              W - min(yt, L_.c - L_.bf / 2.0) + lw / 2.0 + m_, L_.H)
    hx = getattr(L_, 'hx', None)
    if hx is not None:
        # on a gradient the cap beam's top follows the slope, so the girders sit on it at both ends
        cap = cap.mapped(lambda p, H=L_.H: (p[0], p[1], p[2] + (hx(p[0]) - H if p[2] > Zt + 1e-6 else 0.0)))
    out.append(("Pier %d - cap beam" % (k + 1), 'girder', _mark(cap)))
    if L_.fh > 1.0:
        f_ = None
        for x in (a + lw / 2.0, b - lw / 2.0):
            for y in (yb, W - yb):
                q = box(x - lw, y - lw, 0.0, x + lw, y + lw, L_.fh)
                f_ = q if f_ is None else f_.merged(q)
        out.append(("Pier %d - footings" % (k + 1), 'shelf', _mark(f_)))
    return out


def column_pieces(L_, v, k):
    """The steel columns between spans k and k+1: under each girder end a pair of columns (front and back)
    with a cross beam on top, and bracing between them - each pair one flat piece. [(name, type, solid)]"""
    W, d, Zt = L_.W, L_.lw, L_.Ztop
    a, b = L_.xs[k] + L_.S, L_.xs[k + 1]
    bw = max(_f(v, 'brace_w'), 20.0)
    c = L_.c
    seat = L_.seat
    xs_ = [a + seat / 2.0, b - seat / 2.0]
    if xs_[1] - xs_[0] < d * 1.2:
        xs_ = [(a + b) / 2.0]
    out = []
    fh = L_.fh
    H0, Zt0 = L_.H, Zt
    for j, xc in enumerate(xs_):
        nm = ("start", "finish")[j] if len(xs_) == 2 else "middle"
        x0 = xc - d / 2.0
        hx = getattr(L_, 'hx', None)
        H_ = hx(xc) if hx is not None else H0           # on a gradient, each pair at its girder end's height
        Zt = max(H_ - (H0 - Zt0), 100.0)
        for t0, t1, b0, b1, hn in _frame_halves(v, d):
            so = None
            for cy in (c, W - c):
                oc = _octagon(xc, cy, d)
                if t0 > 0.0:
                    oc = _clip_x(oc, x0 + t0, False)
                if t1 < d:
                    oc = _clip_x(oc, x0 + t1, True)
                q = _flat(oc, 0.0, Zt)
                so = q if so is None else so.merged(q)
                # a base on each column
                so.merged(box(x0 + t0, cy - d * 0.8, 0.0, x0 + t1, cy + d * 0.8, max(fh, d * 0.4)))
            y0, y1 = c - L_.bf / 2.0 - 100.0, W - c + L_.bf / 2.0 + 100.0
            so.merged(box(x0 + t0, y0, Zt, x0 + t1, y1, H_))
            if v.get('pier_brace', True):
                # an X between the columns, under the cross beam; full thickness in one piece (prints flat
                # either way), slim on the glue face in halves
                z0, z1 = max(fh, d * 0.4), Zt
                bars = [((c, z0), (W - c, z1)), ((c, z1), (W - c, z0))]
                # knee braces into the cross beam
                kb = min(d * 2.0, (W - 2.0 * c) / 4.0)
                bars += [((c, Zt - kb), (c + kb, Zt)), ((W - c, Zt - kb), (W - c - kb, Zt))]
                for p_, q_ in bars:
                    so.merged(prism(_bar2(p_, q_, bw), b0, b1).mapped(lambda p, x0=x0: (x0 + p[1], p[0], p[2])))
            out.append(("Pier %d - columns (%s)%s" % (k + 1, nm, hn), 'girder', _mark(so)))
    return out


def girder_parts(L_, v, x0, x1):
    """The outline of one girder from the side: (flange band, web outline, bottom flange, the web's top
    line, the x of each stiffener and whether it's a bearing stiffener)."""
    Zg, D, tf = L_.Zg, L_.D, L_.tf
    r = _f(v, 'end_r') or D * 0.5
    ends = v.get('gird_ends', 'rounded')
    tp, tn = girder_top(x0, x1, Zg + tf, Zg + D, ends, r)
    inner = [(x - tf * nx, z - tf * nz) for (x, z), (nx, nz) in zip(tp, tn)]
    flange = clean(tp + list(reversed(inner)))
    web = clean([(inner[0][0], Zg + tf)] + inner[1:-1] + [(inner[-1][0], Zg + tf)])
    bottom = rect(x0, Zg, x1, Zg + tf)
    stiff = []
    seat = L_.seat
    for xb in (x0 + seat / 2.0, x1 - seat / 2.0):
        stiff.append((xb, True))
    sp = _f(v, 'stiff_sp')
    if sp > 0:
        a, b = x0 + seat, x1 - seat
        m = max(1, int(round((b - a) / sp)))
        for k in range(m + 1):
            stiff.append((a + (b - a) * k / m, False))
    return flange, web, bottom, inner, stiff


def _rivet_y(cx, cz, y_face, way, d):
    """A rivet head on a face square to y (way -1: standing out towards -y)."""
    h = d * 0.45
    y0, y1 = (y_face - h, y_face + h * 0.2) if way < 0 else (y_face - h * 0.2, y_face + h)
    return prism(_hexagon(cx, cz, d), y0, y1)


def girder_half(L_, v, x0, x1, c, way, halves=True):
    """One girder (or one half of it) as a single piece, its centre line at y = c. way -1: the half
    on the -y side of the web (with the stiffeners on that face), +1 the other; halves=False: the
    whole girder, stiffeners both sides."""
    flange, web, bottom, inner, stiff = girder_parts(L_, v, x0, x1)
    bf, tw, so, stt = L_.bf, L_.tw, L_.so, L_.stt
    st = L_.steel
    if halves:
        ys = [(c - bf / 2.0, c)] if way < 0 else [(c, c + bf / 2.0)]
        wys = [(c - tw / 2.0, c)] if way < 0 else [(c, c + tw / 2.0)]
        faces = [way]
    else:
        ys, wys, faces = [(c - bf / 2.0, c + bf / 2.0)], [(c - tw / 2.0, c + tw / 2.0)], [-1, 1]
    s = None
    for (ya, yb) in ys:
        for poly in (flange, bottom):
            p_ = prism(poly, ya, yb)
            s = p_ if s is None else s.merged(p_)
    for (ya, yb) in wys:
        s.merged(prism(web, ya, yb))
    Zg, tf = L_.Zg, L_.tf
    D = L_.D
    rd = max(_f(v, 'rivet_d'), 5.0)
    if st != 'box' and so > 1.0:
        for f_ in faces:
            yw = c + f_ * tw / 2.0
            for xs_, bearing in stiff:
                zt = _line_z_at(inner, xs_)
                if zt is None or zt - (Zg + tf) < D * 0.25:
                    continue
                t_ = stt * (2.0 if bearing else 1.0)
                y0, y1 = (yw - so, yw) if f_ < 0 else (yw, yw + so)
                s.merged(prism(rect(xs_ - t_ / 2.0, Zg + tf, xs_ + t_ / 2.0, zt), y0, y1))
    if v.get('rivets', True) and rd > 0:
        rp = max(_f(v, 'rivet_sp'), rd * 1.6)
        for f_ in faces:
            yw = c + f_ * tw / 2.0
            n_ = max(1, int((x1 - x0 - 2.0 * rd) // rp))
            stx = [xs_ for xs_, _b in stiff]
            for k in range(n_ + 1):
                x = x0 + rd + (x1 - x0 - 2.0 * rd) * k / n_
                if st != 'box' and any(abs(x - q) < stt + rd for q in stx):
                    continue
                zt = _line_z_at(inner, x)
                for z in (Zg + tf + rd, (zt - rd) if zt is not None else None):
                    if z is None or z < Zg + tf + rd * 0.9:
                        continue
                    if st == 'box':
                        # on the box's side plate, the rivets of the flange angles
                        s.merged(_rivet_y(x, z, c + f_ * tw / 2.0, f_, rd))
                    else:
                        s.merged(_rivet_y(x, z, yw, f_, rd))
    return s


def truss_panel(L_, v, x0, x1):
    """How long each panel of a truss is, and how many."""
    st = L_.steel
    p = _f(v, 'tr_panel') or (L_.D * (1.0 if st in ('warren', 'warren_v') else 0.8))
    if st == 'lattice':
        return x1 - x0, 1
    n = max(2, int(round((x1 - x0) / p)))
    if st == 'pratt' and n % 2:
        n += 1
    return (x1 - x0) / n, n


def truss_chords(L_, v, x0, x1):
    """The middle lines of the top and bottom chords, for the rivets: [(x from, x to, z at x)]."""
    st = L_.steel
    Zg, D = L_.Zg, L_.D
    ch = min(max(_f(v, 'tr_chord'), 20.0), D / 4.0)
    p, n = truss_panel(L_, v, x0, x1)
    zb, zt = Zg + ch / 2.0, Zg + D - ch / 2.0
    out = [(x0, x1, lambda x: zb)]
    if st in ('warren', 'warren_v'):
        out.append((x0 + p * 0.5, x1 - p * 0.5, lambda x: zt))
    elif st == 'pratt':
        out.append((x0 + p, x1 - p, lambda x: zt))
    elif st == 'lattice':
        out.append((x0, x1, lambda x: zt))
    else:
        he = min(max(_f(v, 'bow_end') or D * 0.3, ch * 2.0), D)
        ln = x1 - x0
        out.append((x0, x1, lambda x: Zg + he + (D - he) * (1.0 - (2.0 * (x - x0) / ln - 1.0) ** 2) - ch / 2.0))
    return out


def truss_bars(L_, v, x0, x1):
    """The members of one truss side, as outlines in (x, z): chords, end posts, diagonals, verticals."""
    st = L_.steel
    Zg, D = L_.Zg, L_.D
    ch = min(max(_f(v, 'tr_chord'), 20.0), D / 4.0)
    wb = min(max(_f(v, 'tr_web'), 10.0), ch * 1.5)
    ln = x1 - x0
    p = _f(v, 'tr_panel') or (D * (1.0 if st in ('warren', 'warren_v') else 0.8))
    n = max(2, int(round(ln / p)))
    if st == 'pratt' and n % 2:
        n += 1
    p = ln / n
    zb, zt = Zg + ch / 2.0, Zg + D - ch / 2.0           # the chords' centre lines
    bars = [rect(x0, Zg, x1, Zg + ch)]                  # the bottom chord
    if st in ('warren', 'warren_v'):
        tops = [x0 + p * (i + 0.5) for i in range(n)]
        bars.append(rect(tops[0], zt - ch / 2.0, tops[-1], zt + ch / 2.0))
        for i, xt in enumerate(tops):
            w_ = ch if i in (0, n - 1) else wb
            bars.append(_bar2((x0 + p * i, zb), (xt, zt), ch if i == 0 else wb))
            bars.append(_bar2((xt, zt), (x0 + p * (i + 1), zb), ch if i == n - 1 else wb))
            if st == 'warren_v' and 0 < i < n - 1:
                bars.append(rect(xt - wb * 0.4, zb, xt + wb * 0.4, zt))
    elif st == 'pratt':
        bars.append(rect(x0 + p - ch / 2.0, zt - ch / 2.0, x1 - p + ch / 2.0, zt + ch / 2.0))
        bars.append(_bar2((x0, zb), (x0 + p, zt), ch))
        bars.append(_bar2((x1, zb), (x1 - p, zt), ch))
        for i in range(1, n):
            x = x0 + p * i
            bars.append(rect(x - wb * 0.4, zb, x + wb * 0.4, zt))
        for i in range(1, n - 1):
            x = x0 + p * i
            if i < n / 2.0:
                bars.append(_bar2((x, zt), (x + p, zb), wb))
            else:
                bars.append(_bar2((x + p, zt), (x, zb), wb))
    elif st == 'lattice':
        ep = ch * 1.2                                       # the upright end posts
        bars.append(rect(x0, zt - ch / 2.0, x1, zt + ch / 2.0))
        bars += [rect(x0, Zg, x0 + ep, Zg + D), rect(x1 - ep, Zg, x1, Zg + D)]
        h = zt - zb
        step = _f(v, 'tr_panel') or h * 0.5
        k0 = int(-h // step) - 1
        k1 = int((ln + h) // step) + 2
        for k in range(k0, k1):
            xa = x0 + k * step
            for q in ((xa, zb, xa + h, zt), (xa, zt, xa + h, zb)):
                pl = _bar2((q[0], q[1]), (q[2], q[3]), wb * 0.7)
                pl = _clip_x(pl, x0 + ep * 0.5, False)
                if len(pl) >= 3:
                    pl = _clip_x(pl, x1 - ep * 0.5, True)
                if len(pl) >= 3:
                    bars.append(pl)
    else:                                                   # bowstring: a curved top, lattice between
        he = _f(v, 'bow_end') or D * 0.3
        he = min(max(he, ch * 2.0), D)

        def ztop(x):
            u = (x - x0) / ln
            return Zg + he + (D - he) * (1.0 - (2.0 * u - 1.0) ** 2)
        m = max(24, n * 4)
        crv = [(x0 + ln * i / m, ztop(x0 + ln * i / m)) for i in range(m + 1)]
        nr = polyline_normals(crv)
        inner = [(x - ch * nx, z - ch * nz) for (x, z), (nx, nz) in zip(crv, nr)]
        bars.append(crv + list(reversed(inner)))
        ep = ch
        bars += [rect(x0, Zg, x0 + ep, ztop(x0)), rect(x1 - ep, Zg, x1, ztop(x1))]
        for i in range(1, n):
            x = x0 + p * i
            bars.append(rect(x - wb * 0.4, zb, x + wb * 0.4, ztop(x) - ch / 2.0))
        for i in range(n):
            xa, xb_ = x0 + p * i, x0 + p * (i + 1)
            za, zb2 = ztop(xa) - ch * 0.7, ztop(xb_) - ch * 0.7
            for q in (((xa, zb), (xb_, zb2)), ((xa, za), (xb_, zb))):
                pl = _bar2(q[0], q[1], wb * 0.6)
                pl = _clip_x(pl, x0 + ep * 0.5, False)
                if len(pl) >= 3:
                    pl = _clip_x(pl, x1 - ep * 0.5, True)
                if len(pl) >= 3:
                    bars.append(pl)
    return [b for b in bars if len(b) >= 3]


def truss_side(L_, v, x0, x1):
    """One truss side, at the front (y from 0 to the flange width BB) - one flat piece."""
    bf = L_.bf
    s = None
    for pl in truss_bars(L_, v, x0, x1):
        a2 = sum(pl[i][0] * pl[(i + 1) % len(pl)][1] - pl[(i + 1) % len(pl)][0] * pl[i][1] for i in range(len(pl)))
        if a2 < 0:
            pl = list(reversed(pl))                      # every outline the same way round
        q = prism(pl, 0.0, bf)
        s = q if s is None else s.merged(q)
    if s is not None and v.get('rivets', True):
        # rows of rivets along the middle of the chords, on the outside face
        rd = max(_f(v, 'rivet_d'), 5.0)
        rp = max(_f(v, 'rivet_sp'), rd * 1.6)
        for xa, xb, zf in truss_chords(L_, v, x0, x1):
            n_ = max(1, int((xb - xa - 2.0 * rd) // rp))
            for k in range(n_ + 1):
                x = xa + rd + (xb - xa - 2.0 * rd) * k / n_
                s.merged(_rivet_y(x, zf(x), 0.0, -1, rd))
    return s


def floor_piece(L_, v, x0, x1):
    """The floor of a through, trough or box girder span: the deck plate between the girders with the
    cross girders (or troughs) under it - one piece (print it upside down, the plate on the bed)."""
    c, tw, W = L_.c, L_.tw, L_.W
    yi0, yi1 = c + tw / 2.0, W - c - tw / 2.0
    if L_.steel in TRUSSES:
        yi0, yi1 = L_.bf, W - L_.bf
    Zd, pt, Zg = L_.Zd, L_.pt, L_.Zg
    s = box(x0, yi0, Zd - pt, x1, yi1, Zd)
    sp = max(_f(v, 'xg_sp'), 200.0)
    if L_.steel == 'trough':
        n = max(1, int(round((x1 - x0) / sp)))
        step = (x1 - x0) / n
        dep = max(Zd - pt - Zg, 10.0)
        for k in range(n):
            a = x0 + k * step
            # a trough: wide at the top, narrow at the bottom, open side down under the plate
            prof = [(a + step * 0.08, Zd - pt), (a + step * 0.92, Zd - pt), (a + step * 0.72, Zd - pt - dep),
                    (a + step * 0.28, Zd - pt - dep)]
            s.merged(prism(prof, yi0, yi1))
    else:
        cw = max(_f(v, 'stiff_t') * 4.0, 150.0)
        n = max(1, int(round((x1 - x0 - L_.seat * 2.0) / sp)))
        a, b = x0 + L_.seat, x1 - L_.seat
        for k in range(n + 1):
            x = a + (b - a) * k / n
            s.merged(box(x - cw / 2.0, yi0, Zg + L_.tf, x + cw / 2.0, yi1, Zd - pt))
    return s


def deck_piece(L_, v, x0, x1):
    """The deck of a deck girder span: the plate across the top, with the cross frames between the
    girders under it - one piece (print it upside down)."""
    c, tw, W, D, tf = L_.c, L_.tw, L_.W, L_.D, L_.tf
    Zd, pt, Zg = L_.Zd, L_.pt, L_.Zg
    s = box(x0, 0.0, Zd - pt, x1, W, Zd)
    sp = max(_f(v, 'xg_sp'), 200.0)
    cw = max(_f(v, 'stiff_t') * 3.0, 100.0)
    a, b = x0 + L_.seat, x1 - L_.seat
    n = max(1, int(round((b - a) / sp)))
    for k in range(n + 1):
        x = a + (b - a) * k / n
        s.merged(box(x - cw / 2.0, c + tw / 2.0, Zg + D * 0.25, x + cw / 2.0, W - c - tw / 2.0, Zd - pt))
    return s


def railing_piece(L_, v, x0, x1):
    """A steel railing along the front edge of the deck: posts and two rails, flat (one piece)."""
    h = max(_f(v, 'rail_h'), 200.0)
    sp = max(_f(v, 'rail_post'), 300.0)
    t = max(_f(v, 'stiff_t') * 1.5, 50.0)
    Zd = L_.Zd
    y0, y1 = 0.0, t
    s = box(x0, y0, Zd + h - t, x1, y1, Zd + h)
    s.merged(box(x0, y0, Zd + h * 0.5 - t / 2.0, x1, y1, Zd + h * 0.5 + t / 2.0))
    n = max(1, int(round((x1 - x0) / sp)))
    for k in range(n + 1):
        x = x0 + t / 2.0 + (x1 - x0 - t) * k / n
        s.merged(box(x - t / 2.0, y0, Zd, x + t / 2.0, y1, Zd + h))
    return s


def bracing_piece(L_, v, x0, x1):
    """The criss-cross bracing under a span, between the girders: a flat lattice (two bars along the sides,
    a bar across at each end of each bay, and an X in each bay) - one piece that prints flat, glued on
    under the girders."""
    bw = max(_f(v, 'brace_w'), 20.0)
    bt = max(bw * 0.5, 20.0)
    c, tw, W = L_.c, L_.tw, L_.W
    ya, yb = c + tw / 2.0, W - c - tw / 2.0
    if L_.steel in TRUSSES:
        ya, yb = L_.bf, W - L_.bf
    if yb - ya < 3.0 * bw:
        return None
    a, b = x0 + L_.seat, x1 - L_.seat
    m = max(1, int(round((b - a) / (yb - ya))))
    z0 = L_.Zg                      # level with the bottom of the girders, between them
    z1 = L_.Zg + bt

    def bar(p, q):
        dx, dy = q[0] - p[0], q[1] - p[1]
        ln = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / ln * bw / 2.0, dx / ln * bw / 2.0
        return _flat([(p[0] + nx, p[1] + ny), (q[0] + nx, q[1] + ny), (q[0] - nx, q[1] - ny),
                      (p[0] - nx, p[1] - ny)], z0, z1)
    h = bw / 2.0
    s = _flat(rect(a - h, ya, b + h, ya + bw), z0, z1)
    s.merged(_flat(rect(a - h, yb - bw, b + h, yb), z0, z1))
    for k in range(m + 1):
        x = a + (b - a) * k / m
        s.merged(_flat(rect(x - h, ya, x + h, yb), z0, z1))
    for k in range(m):
        xa_, xb_ = a + (b - a) * k / m, a + (b - a) * (k + 1) / m
        s.merged(bar((xa_, ya + h), (xb_, yb - h)))
        s.merged(bar((xa_, yb - h), (xb_, ya + h)))
    return s


def _bed_cuts(L_, v, x0, x1, nodes=None):
    """Where a long steel piece is cut so each part fits the print bed: [(from, to)]."""
    if not v.get('split_long', True):
        return [(x0, x1)]
    sc = _f(v, 'model_scale')
    if sc < 0:
        sc = _f(v, 'custom_scale')
    sc = max(sc, 1.0)
    mx = max(_f(v, 'bed_len'), 20.0) * sc * 0.95          # a little to spare
    ln = x1 - x0
    if ln <= mx:
        return [(x0, x1)]
    n = int(math.ceil(ln / mx))
    cuts = [x0 + ln * k / n for k in range(1, n)]
    if nodes:
        snapped = []
        for c_ in cuts:
            nb = min(nodes, key=lambda q: abs(q - c_))
            snapped.append(nb)
        pts = [x0] + snapped + [x1]
        if all(0 < b - a <= mx for a, b in zip(pts[:-1], pts[1:])):
            cuts = snapped
    pts = [x0] + cuts + [x1]
    return list(zip(pts[:-1], pts[1:]))


def _cut_up(make, cuts, name, typ):
    """Builds a piece once for each part between the cuts: [(name, type, solid)]."""
    out = []
    for k, (a, b) in enumerate(cuts):
        _XCLIP[0] = (a, b) if len(cuts) > 1 else None
        try:
            so = make()
        finally:
            _XCLIP[0] = None
        if so is not None:
            nm = name if len(cuts) == 1 else "%s (part %d of %d)" % (name, k + 1, len(cuts))
            out.append((nm, typ, _mark(so)))
    return out


def steel_pieces(L_, v, parts=True):
    """[(kind, [(name, type, solid)])], notes - for a steel girder bridge."""
    out, notes = [], []
    if not parts:
        return out, notes
    FRONT, BACK = (0.0, -1.0, 0.0), (0.0, 1.0, 0.0)
    W, L, H, Zd, wt = L_.W, L_.L, L_.H, L_.Zd, L_.wt
    n, S, A, seat, gap = L_.n, L_.S, L_.A, L_.seat, L_.gap
    st = L_.steel
    # masonry: the faces of the abutments and piers
    fs = []
    for nm, poly in L_.faces:
        f_ = prism(poly, 0.0, wt)
        fs += [("Face wall - %s front" % nm, 'face', _mark(f_, FRONT)),
               ("Face wall - %s back" % nm, 'face', _mark(_back(f_, W), BACK))]
    out.append(("Face walls", fs))
    ts = min(max(_f(v, 'side_t'), 1.0), L_.P / 2.0 - 1.0, A - 1.0)
    sides = []
    stone_piers = getattr(L_, 'pier_kind', 'stone') == 'stone'
    if H > 1.0:
        for k, x0 in enumerate(L_.xs):
            if stone_piers or k == 0:
                sides.append(("Span %d - pier side left" % (k + 1), 'side',
                              _mark(box(x0 - ts, wt, 0.0, x0, W - wt, H), (1.0, 0.0, 0.0))))
            if stone_piers or k == n - 1:
                sides.append(("Span %d - pier side right" % (k + 1), 'side',
                              _mark(box(x0 + S, wt, 0.0, x0 + S + ts, W - wt, H), (-1.0, 0.0, 0.0))))
        out.append(("Pier sides", sides))
    b0 = A - seat - gap
    tops = [("Abutment top - start", _mark(box(b0, wt, H - ts, A, W - wt, H))),
            ("Abutment top - finish", _mark(box(L - A, wt, H - ts, L - b0, W - wt, H)))]
    for k in range(n - 1):
        if stone_piers:
            tops.append(("Pier top %d" % (k + 1), _mark(box(L_.xs[k] + S, wt, H - ts, L_.xs[k + 1], W - wt, H))))
    out.append(("Abutment tops", [(nm, 'shelf', so) for nm, so in tops]))
    te = min(max(_f(v, 'end_t'), 1.0), b0 / 2.0)
    out.append(("Ballast walls", [
        ("Ballast wall - start", 'end', _mark(box(b0 - te, wt, H, b0, W - wt, Zd - L_.dt), (1.0, 0.0, 0.0))),
        ("Ballast wall - finish", 'end', _mark(box(L - b0, wt, H, L - b0 + te, W - wt, Zd - L_.dt),
                                               (-1.0, 0.0, 0.0)))]))
    out.append(("Bridge deck", [("Deck - start", 'deck', box(0.0, wt, Zd - L_.dt, b0, W - wt, Zd)),
                                ("Deck - finish", 'deck', box(L - b0, wt, Zd - L_.dt, L, W - wt, Zd))]))
    if v.get('end_walls', True):
        te2 = min(max(_f(v, 'end_t'), 1.0), b0 - te)
        out.append(("End walls", [
            ("End wall - start", 'end', _mark(box(0.0, wt, 0.0, te2, W - wt, Zd - L_.dt), (-1.0, 0.0, 0.0))),
            ("End wall - finish", 'end', _mark(box(L - te2, wt, 0.0, L, W - wt, Zd - L_.dt), (1.0, 0.0, 0.0)))]))
    if L_.cutwaters:
        cws = []
        for k, (xa, xb, co, ch) in enumerate(L_.cutwaters):
            c_ = cutwater(xa, xb, co, ch)
            cws.append(("Pier %d - cutwater front" % (k + 1), 'cutwater', c_))
            cws.append(("Pier %d - cutwater back" % (k + 1), 'cutwater', _back(c_, W)))
        out.append(("Cutwaters", cws))
    hx = getattr(L_, 'hx', None)
    keep = set()                       # pieces already built at their own height on a gradient
    if not stone_piers:
        sp_ = []
        for k in range(n - 1):
            Lk = L_
            if hx is not None:
                # each steel pier built at its own height along the gradient
                Lk = copy.copy(L_)
                Lk.H = hx((L_.xs[k] + S + L_.xs[k + 1]) / 2.0)
                Lk.Ztop = max(Lk.H - L_.cap_d, 100.0)
                Lk.fh = min(L_.fh, Lk.Ztop * 0.3)
            got = trestle_pieces(Lk, v, k) if L_.pier_kind == 'trestle' else column_pieces(Lk, v, k)
            keep.update(nm for nm, _t, _s in got)
            sp_ += got
        out.append(("Steel piers", sp_))
    # the steelwork, span by span
    halves = v.get('gird_halves', True)
    gs, fl, br, rl = [], [], [], []
    c, bf = L_.c, L_.bf
    for k, (xa, xb) in enumerate(L_.girders):
        tag = ("span %d " % (k + 1)) if n > 1 else ""
        nodes = None
        if st in TRUSSES and st != 'lattice':
            p_, n_ = truss_panel(L_, v, xa, xb)
            nodes = [xa + p_ * i for i in range(1, n_)]
        cuts = _bed_cuts(L_, v, xa, xb, nodes)
        for side, mirror in (("front", False), ("back", True)):
            bk = (lambda g_: _back(g_, W)) if mirror else (lambda g_: g_)
            if st in TRUSSES:
                gs += _cut_up(lambda: bk(truss_side(L_, v, xa, xb)),
                              cuts, "Girder - %s%s (%s side)" % (tag, side, STEEL_NAMES[st]), 'girder')
            elif halves:
                for nm, way in (("outer half", -1), ("inner half", 1)):
                    if st == 'deck':
                        nm = "front half" if way < 0 else "back half"
                    gs += _cut_up(lambda way=way: bk(girder_half(L_, v, xa, xb, c, way, True)),
                                  cuts, "Girder - %s%s (%s)" % (tag, side, nm), 'girder')
            else:
                gs += _cut_up(lambda: bk(girder_half(L_, v, xa, xb, c, -1, False)),
                              cuts, "Girder - %s%s" % (tag, side), 'girder')
        if st == 'deck':
            fl += _cut_up(lambda: deck_piece(L_, v, xa, xb), cuts,
                          "Floor - %splate and cross frames" % tag, 'floor')
            rl += _cut_up(lambda: railing_piece(L_, v, xa, xb), cuts, "Railing - %sfront" % tag, 'railing')
            rl += _cut_up(lambda: _back(railing_piece(L_, v, xa, xb), W), cuts, "Railing - %sback" % tag,
                          'railing')
        else:
            fl += _cut_up(lambda: floor_piece(L_, v, xa, xb), cuts,
                          "Floor - %splate and %s" % (tag, "troughs" if st == 'trough' else "cross girders"),
                          'floor')
        if v.get('bracing', True):
            fl += _cut_up(lambda: bracing_piece(L_, v, xa, xb), cuts,
                          "Floor - %scriss-cross bracing underneath" % tag, 'floor')
        # the bearings: a block under each end of each girder (joined to what they sit on, below)
        bh = L_.bh
        if bh > 1.0:
            m_ = min(60.0, seat * 0.1)
            for xe0, xe1 in ((xa + m_, xa + seat - m_), (xb - seat + m_, xb - m_)):
                for cy in (c, W - c):
                    br.append(((xe0 + xe1) / 2.0, (cy - bf / 2.0 - 40.0, cy + bf / 2.0 + 40.0, L_.H, L_.H + bh),
                               box(xe0, cy - bf / 2.0 - 40.0, L_.H, xe1, cy + bf / 2.0 + 40.0, L_.H + bh)))
    out.append(("Steel girders", gs))
    out.append(("Steel floor", fl))
    if rl:
        out.append(("Railings", rl))
    if hx is not None:
        # the gradient: the steelwork on top climbs in a straight line; the stone below is stretched up to
        # meet it (the ground stays where it is)
        Hf = L_.H
        up = lambda p: (p[0], p[1], p[2] + hx(p[0]) - Hf)
        stretch = lambda p: (p[0], p[1], p[2] * hx(p[0]) / Hf if p[2] <= Hf else p[2] + hx(p[0]) - Hf)
        for _k, bs in out:
            for i, (nm, t, so) in enumerate(bs):
                if nm in keep or so is None:
                    continue
                bs[i] = (nm, t, so.mapped(up if t in ('girder', 'floor', 'railing', 'bearing') else stretch))
        br = [(xc, (y0, y1, z0 + hx(xc) - Hf, z1 + hx(xc) - Hf), q.mapped(up))
              for xc, (y0, y1, z0, z1), q in br]
    if br:
        # each bearing is joined to the abutment top, pier top, cap beam or column pair it sits on, so it
        # prints with it (standing on it) rather than as loose pads
        hosts = []
        for _k, bs in out:
            for i, (nm, t, so) in enumerate(bs):
                if nm.startswith("Abutment top") or nm.startswith("Pier top") or nm.endswith("cap beam") \
                        or " - columns (" in nm:
                    xs_ = [p[0] for f in so.faces for p in f]
                    hosts.append((min(xs_) - 1.0, max(xs_) + 1.0, bs, i))
        left = []
        for xc, (by0, by1, bz0, bz1), q in br:
            hit = [h for h in hosts if h[0] <= xc <= h[1]]
            cols = [h for h in hit if " - columns (" in h[2][h[3]][0]]
            # on a column frame (or both halves of one) the bearing is exactly as thick as the frame or
            # half, so it lies flat with it; anywhere else it stands on the first thing it sits on
            for x0, x1, bs, i in (cols or hit[:1]):
                nm, t, so = bs[i]
                so.merged(box(x0 + 1.0, by0, bz0, x1 - 1.0, by1, bz1) if cols else q)
                if "+ bearings" not in nm:
                    bs[i] = (nm + " + bearings", t, so)
            if not hit:
                left.append(q)
        if left:
            b_ = left[0]
            for q in left[1:]:
                b_.merged(q)
            out.append(("Bearings", [("Bearings - %d" % len(left), 'bearing', _mark(b_))]))
    if hx is None:
        out += wing_pieces(L_, v)
    else:
        # the wing walls at each end at that end's height
        Ls = copy.copy(L_)
        Ls.H = hx(0.0)
        Ls.Zd = L_.Zd + Ls.H - L_.H
        for Lw, end in ((Ls, " - start"), (L_, " - finish")):
            for kind, ws in wing_pieces(Lw, v):
                ws = [w_ for w_ in ws if end in w_[0]]
                if ws:
                    out.append((kind, ws))
    out = [(kind, [b for b in bs if b[2] is not None]) for kind, bs in out]
    return [(kind, bs) for kind, bs in out if bs], notes


def steel_preview(L_, v):
    """(elevation, plan) for the preview of a steel bridge."""
    el, pl = [], []
    stone, steel = (221, 210, 188), (96, 110, 126)
    Zd, L, W = L_.Zd, L_.L, L_.W
    if v.get('wing', 'none') != 'none':
        phi = math.radians(_f(v, 'wing_ang')) if v.get('wing') == 'splayed' else 0.0
        lw = _f(v, 'wing_len') * math.cos(phi)
        he = min(_f(v, 'wing_end'), Zd)
        el.append(([(0.0, 0.0), (-lw, 0.0), (-lw, he), (0.0, Zd)], (205, 196, 176), []))
        el.append(([(L, 0.0), (L + lw, 0.0), (L + lw, he), (L, Zd)], (205, 196, 176), []))
    for _nm, poly in L_.faces:
        el.append((poly, stone, []))
    for xa, xb, co, ch in L_.cutwaters:
        el.append(([(xa, 0.0), (xb, 0.0), (xb, ch), ((xa + xb) / 2.0, ch + co), (xa, ch)], (232, 224, 206), []))
    pk = getattr(L_, 'pier_kind', 'stone')
    if pk != 'stone':
        lw, Zt = L_.lw, L_.Ztop
        bw = max(_f(v, 'brace_w'), 20.0)
        for k in range(L_.n - 1):
            a, b = L_.xs[k] + L_.S, L_.xs[k + 1]
            if pk == 'trestle':
                lv = _levels(L_, v, W - 2.0 * L_.c)
                for i, z in enumerate(lv):
                    if i == 0:
                        continue
                    zc = min(z, Zt - bw / 2.0)
                    el.append((rect(a, zc - bw / 2.0, b, zc + bw / 2.0), (110, 122, 136), []))
                    if v.get('pier_brace', True) and b - a > 2.0 * lw:
                        z0 = lv[i - 1]
                        el.append((_bar2((a + lw, z0), (b - lw, z), bw * 0.8), (110, 122, 136), []))
                        el.append((_bar2((a + lw, z), (b - lw, z0), bw * 0.8), (110, 122, 136), []))
                cols = [(a, a + lw), (b - lw, b)]
            else:
                xs_ = [a + L_.seat / 2.0, b - L_.seat / 2.0]
                if xs_[1] - xs_[0] < lw * 1.2:
                    xs_ = [(a + b) / 2.0]
                cols = [(x - lw / 2.0, x + lw / 2.0) for x in xs_]
            for x0, x1 in cols:
                if L_.fh > 1.0:
                    el.append((rect(x0 - lw / 2.0, 0.0, x1 + lw / 2.0, L_.fh), (200, 196, 186), []))
                el.append((rect(x0, 0.0, x1, Zt), steel, []))
            el.append((rect(a, Zt, b, L_.H), steel, []))
    for xa, xb in L_.girders:
        if L_.steel in TRUSSES:
            if L_.bh > 1.0:
                for xe0, xe1 in ((xa, xa + L_.seat), (xb - L_.seat, xb)):
                    el.append((rect(xe0 + 40, L_.H, xe1 - 40, L_.H + L_.bh), (70, 70, 70), []))
            el.append((rect(xa, Zd - L_.pt, xb, Zd), (150, 160, 172), []))
            for bar_ in truss_bars(L_, v, xa, xb):
                el.append((bar_, steel, []))
            continue
        flange, web, bottom, inner, stiff = girder_parts(L_, v, xa, xb)
        if L_.bh > 1.0:
            for xe0, xe1 in ((xa, xa + L_.seat), (xb - L_.seat, xb)):
                el.append((rect(xe0 + 40, L_.H, xe1 - 40, L_.H + L_.bh), (70, 70, 70), []))
        if L_.steel == 'deck':
            el.append((rect(xa, Zd - L_.pt, xb, Zd), (120, 132, 146), []))
            h = _f(v, 'rail_h')
            el.append((rect(xa, Zd + h - 50, xb, Zd + h), steel, []))
            el.append((rect(xa, Zd + h * 0.5 - 25, xb, Zd + h * 0.5 + 25), steel, []))
            sp = max(_f(v, 'rail_post'), 300.0)
            m = max(1, int(round((xb - xa) / sp)))
            for k in range(m + 1):
                x = xa + 25 + (xb - xa - 50) * k / m
                el.append((rect(x - 25, Zd, x + 25, Zd + h), steel, []))
        el.append((web, (128, 142, 158), []))
        el.append((flange, steel, []))
        el.append((bottom, steel, []))
        if L_.steel != 'box':
            for xs_, bearing in stiff:
                zt = _line_z_at(inner, xs_)
                if zt is None or zt - (L_.Zg + L_.tf) < L_.D * 0.25:
                    continue
                t_ = L_.stt * (2.0 if bearing else 1.0)
                el.append((rect(xs_ - t_ / 2.0, L_.Zg + L_.tf, xs_ + t_ / 2.0, zt), (80, 92, 106), []))
    hx = getattr(L_, 'hx', None)
    if hx is not None:
        Hf = L_.H
        el = [([(x, z * hx(x) / Hf if z <= Hf else z + hx(x) - Hf) for x, z in pts], c_, h_)
              for pts, c_, h_ in el]
    t = math.tan(math.radians(L_.skew))

    def sk(x, y):
        return (x + (y - W / 2.0) * t, y)
    b0 = L_.A - L_.seat - L_.gap
    pl.append(([sk(0.0, 0.0), sk(b0, 0.0), sk(b0, W), sk(0.0, W)], stone, []))
    pl.append(([sk(L - b0, 0.0), sk(L, 0.0), sk(L, W), sk(L - b0, W)], stone, []))
    for k in range(L_.n - 1):
        xa, xb = L_.xs[k] + L_.S, L_.xs[k + 1]
        if getattr(L_, 'pier_kind', 'stone') == 'stone':
            pl.append(([sk(xa, 0.0), sk(xb, 0.0), sk(xb, W), sk(xa, W)], stone, []))
        else:
            lw = L_.lw
            yb = L_.c - L_.batter
            pl.append(([sk(xa, yb - lw / 2.0), sk(xb, yb - lw / 2.0), sk(xb, W - yb + lw / 2.0),
                        sk(xa, W - yb + lw / 2.0)], (176, 186, 198), []))
    c, bf = L_.c, L_.bf
    for xa, xb in L_.girders:
        if L_.steel == 'deck' and not v.get('bracing', True):
            pl.append(([sk(xa, 0.0), sk(xb, 0.0), sk(xb, W), sk(xa, W)], (150, 160, 172), []))
        elif L_.steel == 'deck':
            # the deck left off the plan, so the bracing underneath shows
            ya, yb = c + L_.tw / 2.0, W - c - L_.tw / 2.0
            a, b = xa + L_.seat, xb - L_.seat
            m = max(1, int(round((b - a) / max(yb - ya, 1.0))))
            for k in range(m):
                x0_, x1_ = a + (b - a) * k / m, a + (b - a) * (k + 1) / m
                for p_, q_ in (((x0_, ya), (x1_, yb)), ((x0_, yb), (x1_, ya))):
                    dx, dy = q_[0] - p_[0], q_[1] - p_[1]
                    ln = math.hypot(dx, dy) or 1.0
                    nx, ny = -dy / ln * 60.0, dx / ln * 60.0
                    pl.append(([sk(p_[0] + nx, p_[1] + ny), sk(q_[0] + nx, q_[1] + ny),
                                sk(q_[0] - nx, q_[1] - ny), sk(p_[0] - nx, p_[1] - ny)], (110, 122, 136), []))
            for cy in (c, W - c):
                pl.append(([sk(xa, cy - bf / 2.0), sk(xb, cy - bf / 2.0), sk(xb, cy + bf / 2.0),
                            sk(xa, cy + bf / 2.0)], steel, []))
        else:
            pl.append(([sk(xa, bf), sk(xb, bf), sk(xb, W - bf), sk(xa, W - bf)], (150, 160, 172), []))
            for cy in (c, W - c):
                pl.append(([sk(xa, cy - bf / 2.0), sk(xb, cy - bf / 2.0), sk(xb, cy + bf / 2.0),
                            sk(xa, cy + bf / 2.0)], steel, []))
    if v.get('wing', 'none') != 'none':
        phi = math.radians(_f(v, 'wing_ang')) if v.get('wing') == 'splayed' else 0.0
        lw = _f(v, 'wing_len')
        for end in ('start', 'end'):
            for side in ('front', 'back'):
                base, d, m = wing_frame(end, side, phi, L, W)
                wt = L_.wt
                q = [base, (base[0] + d[0] * lw, base[1] + d[1] * lw),
                     (base[0] + d[0] * lw + m[0] * wt, base[1] + d[1] * lw + m[1] * wt),
                     (base[0] + m[0] * wt, base[1] + m[1] * wt)]
                pl.append(([sk(*p) for p in q], (205, 196, 176), []))
    return el, pl


# ---------------------------------------------------------------------------
# Curved bridges (version 1.39): the bridge built straight, then bent round a curve in plan. It turns
# at each pier (each span straight, the piers wedge-shaped, as real curved viaducts are), or in more
# straight sections per span for a smoother curve. Every long piece is cut where it turns, so each
# part is flat for printing and for Brick & Block Studio.
# ---------------------------------------------------------------------------
def smooth_path(path):
    """Your line with its short straight bits (an arc is drawn as a lot of them) made into a proper curve
    through the same points. Straights stay straight, and a real corner stays a corner."""
    n = len(path)
    if n < 3:
        return list(path)
    ln, dr = [], []
    for a, b in zip(path[:-1], path[1:]):
        d_ = math.hypot(b[0] - a[0], b[1] - a[1]) or 1e-9
        ln.append(d_)
        dr.append(((b[0] - a[0]) / d_, (b[1] - a[1]) / d_))

    def unit(x, y):
        m = math.hypot(x, y) or 1.0
        return (x / m, y / m)
    tin, tout = [None] * n, [None] * n
    for i in range(1, n - 1):
        a, b = dr[i - 1], dr[i]
        turn = abs(math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1])))
        if turn > 35.0:
            tin[i], tout[i] = a, b                                 # a corner you drew
        elif ln[i - 1] > 2.5 * ln[i]:
            tin[i] = tout[i] = a                                   # a straight running into a curve
        elif ln[i] > 2.5 * ln[i - 1]:
            tin[i] = tout[i] = b
        else:
            tin[i] = tout[i] = unit(a[0] * ln[i] + b[0] * ln[i - 1], a[1] * ln[i] + b[1] * ln[i - 1])

    def mirror(t, d_):
        k = 2.0 * (t[0] * d_[0] + t[1] * d_[1])
        return (k * d_[0] - t[0], k * d_[1] - t[1])
    tout[0] = mirror(tin[1], dr[0])
    tin[-1] = mirror(tout[-2], dr[-1])
    out = [tuple(path[0])]
    for i in range(n - 1):
        p, q, a, b, d_ = path[i], path[i + 1], tout[i], tin[i + 1], ln[i]
        bend = abs(a[0] * dr[i][1] - a[1] * dr[i][0]) + abs(b[0] * dr[i][1] - b[1] * dr[i][0])
        m = 1 if bend < 1e-5 else max(4, int(math.ceil(math.degrees(bend) / 0.5)))
        for k in range(1, m + 1):
            t = k / float(m)
            h0, h1 = 2 * t ** 3 - 3 * t ** 2 + 1, t ** 3 - 2 * t ** 2 + t
            h2, h3 = -2 * t ** 3 + 3 * t ** 2, t ** 3 - t ** 2
            out.append((h0 * p[0] + h1 * d_ * a[0] + h2 * q[0] + h3 * d_ * b[0],
                        h0 * p[1] + h1 * d_ * a[1] + h2 * q[1] + h3 * d_ * b[1]))
    return out


def curve_step(v):
    """How far (degrees) a smooth curve turns at each stop: finer on a gradient, where each bit twists."""
    return 1.5 if v.get('grad') else 2.5


def _tidy_stops(L_, v, xs):
    """Stops that land a hair from an edge of the bridge are moved on to it, so there are no slivers."""
    keys = [0.0, L_.L]
    for x0 in L_.xs:
        keys += [x0, x0 + L_.S]
    for g in refuge_gaps(L_, v, 'front', REF_WALL) + refuge_gaps(L_, v, 'back', REF_WALL):
        keys += list(g)
    out = []
    for x in xs:
        near = min(keys, key=lambda k: abs(k - x))
        if abs(near - x) < 60.0:
            x = near
        if not out or x > out[-1] + 30.0:
            out.append(x)
    out[0] = xs[0]
    if out[-1] < L_.L - 1e-6:
        if L_.L - out[-1] < 30.0 and len(out) > 1:
            out[-1] = L_.L
        else:
            out.append(L_.L)
    return out


def smooth_stops(L_, v, path, cum):
    """Where a smooth curve is cut across: every few degrees of turn, none on the straights."""
    step = curve_step(v)
    xs, acc = [0.0], 0.0
    prev = None
    for i in range(len(path) - 1):
        a, b = path[i], path[i + 1]
        h = math.degrees(math.atan2(b[1] - a[1], b[0] - a[0]))
        if prev is not None:
            t = abs((h - prev + 180.0) % 360.0 - 180.0)
            if t > 1e-3 and acc == 0.0 and 0.0 < cum[i] < L_.L:
                xs.append(cum[i])                         # where the curve starts
            acc += t
            if acc >= step or (t <= 1e-3 and acc > 0.0):
                if 0.0 < cum[i] < L_.L:
                    xs.append(cum[i])
                acc = 1e-9 if t > 1e-3 else 0.0
        prev = h
    return _tidy_stops(L_, v, sorted(set(xs)) + [L_.L])


def path_setup(L_, v):
    """Version 1.41: the bridge built along your own line - straights and curves joined into one (Join
    Segments) - turning at each pier (or in more straight sections per arch). v['_path']: the line in plan,
    in mm, from its start at (0, 0), heading along x. The piers sit on the line; each span is straight."""
    path = v.get('_path')
    if not path or len(path) < 2 or getattr(L_, 'kind', 'arch') == 'steel':
        return None
    if v.get('curve_style', 'smooth') == 'smooth':
        path = smooth_path([(p[0], p[1]) for p in path])
    cum = [0.0]
    for a, b in zip(path[:-1], path[1:]):
        cum.append(cum[-1] + math.hypot(b[0] - a[0], b[1] - a[1]))

    def point_at(sv):
        """The point on the line sv along it (carried on straight past either end)."""
        if sv <= 0.0:
            a, b, t = path[0], path[1], sv / ((cum[1] - cum[0]) or 1.0)
            return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
        for i in range(len(path) - 1):
            if sv <= cum[i + 1] or i == len(path) - 2:
                d_ = (cum[i + 1] - cum[i]) or 1.0
                t = (sv - cum[i]) / d_
                a, b = path[i], path[i + 1]
                return (a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t)
    per = max(1, int(round(_f(v, 'curve_per') or 1)))
    nodes = [0.0] + [L_.xs[k] + L_.S + L_.P / 2.0 for k in range(L_.n - 1)] + [L_.L]
    whole = v.get('curve_style', 'smooth') == 'smooth'
    xs = [nodes[0]]
    if whole:
        xs = smooth_stops(L_, v, path, cum)
    else:
        for a, b in zip(nodes[:-1], nodes[1:]):
            for j in range(1, per + 1):
                xs.append(a + (b - a) * j / per)
    # where the line bends sharply between two turning points, turn there too (so a straight running into
    # a curve doesn't cut the corner)
    Q = [point_at(x) for x in xs]
    dirs = []
    for a, b in zip(Q[:-1], Q[1:]):
        ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
        dirs.append(((b[0] - a[0]) / ln, (b[1] - a[1]) / ln))
    W2 = L_.W / 2.0
    # at each turning point the cut goes across on the line halfway between the two spans' directions, made
    # longer to suit, so the walls keep their thickness and the pieces meet with no gap
    def tangent(sv):
        """The way the line goes sv along it - so the ends finish square to your line, ready to meet the
        track (or the next section) there."""
        sv = min(max(sv, 0.0), cum[-1])
        for i in range(len(path) - 1):
            if sv <= cum[i + 1] + 1e-9 or i == len(path) - 2:
                a, b = path[i], path[i + 1]
                ln = math.hypot(b[0] - a[0], b[1] - a[1]) or 1.0
                return ((b[0] - a[0]) / ln, (b[1] - a[1]) / ln)
    mit = []
    for i in range(len(Q)):
        if i == 0:
            d_ = tangent(xs[0] + 1e-6)
        elif i == len(Q) - 1:
            d_ = tangent(xs[-1] - 1e-6)
        else:
            d_ = (dirs[i - 1][0] + dirs[i][0], dirs[i - 1][1] + dirs[i][1])
            ln = math.hypot(*d_) or 1.0
            d_ = (d_[0] / ln, d_[1] / ln)
        nl = (-d_[1], d_[0])                                     # to the left of the way along
        ref = dirs[min(i, len(dirs) - 1)]
        c = abs(nl[0] * -ref[1] + nl[1] * ref[0]) or 1.0
        k_ = 1.0 / max(c, 0.2)
        mit.append((nl[0] * k_, nl[1] * k_))

    def at_i(i, y):
        q, m = Q[i], mit[i]
        return (q[0] + m[0] * (y - W2), q[1] + m[1] * (y - W2) + W2)

    def seg_of(x):
        for i in range(len(xs) - 1):
            if x <= xs[i + 1] + 1e-6:
                return i
        return len(xs) - 2

    def mapper_for(i):
        a, b = xs[i], xs[i + 1]

        def fn(p):
            x, y, z = p
            t = (x - a) / ((b - a) or 1.0)
            pa, pb = at_i(i, y), at_i(i + 1, y)
            return (pa[0] + t * (pb[0] - pa[0]), pa[1] + t * (pb[1] - pa[1]), z)
        return fn

    def heading(i):
        return math.atan2(dirs[i][1], dirs[i][0])
    turn = 0.0
    tl = [tangent(xs[0] + 1e-6)] + dirs + [tangent(xs[-1] - 1e-6)]
    for a, b in zip(tl[:-1], tl[1:]):
        turn += math.degrees(math.atan2(a[0] * b[1] - a[1] * b[0], a[0] * b[0] + a[1] * b[1]))
    return dict(xs=xs, seg_of=seg_of, mapper_for=mapper_for, heading=heading, angle=turn, R=0.0,
                path=True, line_len=cum[-1], whole=whole)


def chain_lines(segs):
    """Your selected lines joined end to end into one: [(x, y, z)...] - the longest run if they don't all
    join up - starting where you started drawing."""
    if not segs:
        return []
    span = max(v_len(v_sub(b, a)) for a, b in segs) or 1.0
    tol = span * 1e-6

    def key(p):
        return (int(round(p[0] / tol)), int(round(p[1] / tol)), int(round(p[2] / tol)))
    ends = {}
    for k, (a, b) in enumerate(segs):
        ends.setdefault(key(a), []).append(k)
        ends.setdefault(key(b), []).append(k)
    used = [False] * len(segs)
    best = []
    order = sorted(range(len(segs)), key=lambda k: -(len(ends[key(segs[k][0])]) == 1 or
                                                     len(ends[key(segs[k][1])]) == 1))
    for k0 in order:
        if used[k0]:
            continue
        a, b = segs[k0]
        if len(ends[key(a)]) != 1 and len(ends[key(b)]) == 1:
            a, b = b, a
        used[k0] = True
        pts = [a, b]
        for way in (1, -1):
            while True:
                tip = pts[-1] if way == 1 else pts[0]
                cand = [j for j in ends.get(key(tip), []) if not used[j]]
                if len(ends.get(key(tip), [])) > 2 or not cand:
                    break
                j = cand[0]
                used[j] = True
                p_, q_ = segs[j]
                nxt = q_ if key(p_) == key(tip) else p_
                if way == 1:
                    pts.append(nxt)
                else:
                    pts.insert(0, nxt)
        ln = sum(v_len(v_sub(q, p)) for p, q in zip(pts[:-1], pts[1:]))
        if not best or ln > best[0]:
            best = (ln, pts)
    if not best:
        return []
    pts = best[1]
    # run the same way you drew it: each line keeps the way it was drawn (first click to second), so
    # turn the joined line round if most of it points back towards where you finished
    at = {key(p): i for i, p in enumerate(pts)}
    vote = 0.0
    for a, b in segs:
        ia, ib = at.get(key(a)), at.get(key(b))
        if ia is not None and ib is not None and ia != ib:
            vote += v_len(v_sub(b, a)) * (1.0 if ib > ia else -1.0)
    if vote < 0:
        pts = pts[::-1]
    return pts


def curve_setup(L_, v):
    """None for a straight bridge, else a dict: where it turns (x), the angle at each, and the maps."""
    if v.get('_path'):
        return path_setup(L_, v)
    if not v.get('curve') or getattr(L_, 'kind', 'arch') == 'steel':
        return None
    R = _f(v, 'curve_r')
    if R <= L_.W:
        return None
    side = 1.0 if v.get('curve_dir', 'left') == 'left' else -1.0
    per = max(1, int(round(_f(v, 'curve_per') or 1)))
    nodes = [0.0] + [L_.xs[k] + L_.S + L_.P / 2.0 for k in range(L_.n - 1)] + [L_.L]
    whole = v.get('curve_style', 'smooth') == 'smooth'
    xs = [nodes[0]]
    if whole:
        m = max(2, int(math.ceil(math.degrees(L_.L / R) / curve_step(v))))
        xs = _tidy_stops(L_, v, [L_.L * k / m for k in range(m + 1)])
    else:
        for a, b in zip(nodes[:-1], nodes[1:]):
            for j in range(1, per + 1):
                xs.append(a + (b - a) * j / per)
    th = [0.0]
    for a, b in zip(xs[:-1], xs[1:]):
        th.append(th[-1] + 2.0 * math.asin(min(1.0, (b - a) / (2.0 * R))))
    W2 = L_.W / 2.0

    def at(theta, y):
        r = R - side * (y - W2)
        return (r * math.sin(theta), W2 + side * R - side * r * math.cos(theta))

    def seg_of(x):
        for i in range(len(xs) - 1):
            if x <= xs[i + 1] + 1e-6:
                return i
        return len(xs) - 2

    def mapper_for(i):
        a, b = xs[i], xs[i + 1]
        ta, tb = th[i], th[i + 1]

        def fn(p):
            x, y, z = p
            t = (x - a) / ((b - a) or 1.0)
            pa, pb = at(ta, y), at(tb, y)
            return (pa[0] + t * (pb[0] - pa[0]), pa[1] + t * (pb[1] - pa[1]), z)
        return fn

    def heading(i):
        a, b = at(th[i], W2), at(th[i + 1], W2)
        return math.atan2(b[1] - a[1], b[0] - a[0])
    return dict(xs=xs, th=th, R=R, side=side, at=at, seg_of=seg_of, mapper_for=mapper_for, heading=heading,
                angle=math.degrees(th[-1]), whole=whole)


def _newell(pts):
    nx = ny = nz = 0.0
    n = len(pts)
    for i in range(n):
        a, b = pts[i], pts[(i + 1) % n]
        nx += (a[1] - b[1]) * (a[2] + b[2])
        ny += (a[2] - b[2]) * (a[0] + b[0])
        nz += (a[0] - b[0]) * (a[1] + b[1])
    return nx, ny, nz


def _flat2(pts, ax):
    """3D points of a flat face -> 2D (dropping the axis it mostly faces)."""
    if ax == 0:
        return [(p[1], p[2]) for p in pts]
    if ax == 1:
        return [(p[0], p[2]) for p in pts]
    return [(p[0], p[1]) for p in pts]


def _area2(q):
    return 0.5 * sum(q[i][0] * q[(i + 1) % len(q)][1] - q[(i + 1) % len(q)][0] * q[i][1] for i in range(len(q)))


def _in_tri(p, a, b, c):
    def s(p1, p2, p3):
        return (p1[0] - p3[0]) * (p2[1] - p3[1]) - (p2[0] - p3[0]) * (p1[1] - p3[1])
    d1, d2, d3 = s(p, a, b), s(p, b, c), s(p, c, a)
    neg = d1 < -1e-12 or d2 < -1e-12 or d3 < -1e-12
    pos = d1 > 1e-12 or d2 > 1e-12 or d3 > 1e-12
    return not (neg and pos)


def _segs_cross(p1, p2, p3, p4):
    def o(a, b, c):
        v_ = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        return 0 if abs(v_) < 1e-9 else (1 if v_ > 0 else -1)
    o1, o2, o3, o4 = o(p1, p2, p3), o(p1, p2, p4), o(p3, p4, p1), o(p3, p4, p2)
    return o1 != o2 and o3 != o4 and 0 not in (o1, o2, o3, o4)


def triangulate(pts, holes=()):
    """A flat face (3D, with any holes) -> triangles (3D), ear clipping with the holes bridged in."""
    nx, ny, nz = _newell(pts)
    ax = max(range(3), key=lambda i: abs((nx, ny, nz)[i]))
    sgn = (nx, ny, nz)[ax]
    # 2D with the face's front looking at us (counter-clockwise outline)
    P3 = list(pts)
    loops3 = [list(h) for h in holes if len(h) >= 3]

    def to2(lp):
        q = _flat2(lp, ax)
        if (ax == 1) == (sgn > 0):        # dropping y flips the handedness
            q = [(-a, b) for a, b in q]
        return q
    outer = list(zip(to2(P3), P3))
    if _area2([a for a, _ in outer]) < 0:
        outer.reverse()
    hl = []
    for h in loops3:
        q = list(zip(to2(h), h))
        if _area2([a for a, _ in q]) > 0:
            q.reverse()
        hl.append(q)
    # bridge each hole into the outline, rightmost hole first
    hl.sort(key=lambda q: -max(a[0] for a, _ in q))
    poly = outer
    for q in hl:
        mi = max(range(len(q)), key=lambda i: q[i][0][0])
        M = q[mi][0]
        best, bd = None, None
        for j, (Pj, _p3) in enumerate(poly):
            d = (Pj[0] - M[0]) ** 2 + (Pj[1] - M[1]) ** 2
            if bd is not None and d >= bd:
                continue
            ok = True
            for loop in [poly, q]:
                n_ = len(loop)
                for k in range(n_):
                    a, b = loop[k][0], loop[(k + 1) % n_][0]
                    if a in (Pj, M) or b in (Pj, M):
                        continue
                    if _segs_cross(M, Pj, a, b):
                        ok = False
                        break
                if not ok:
                    break
            if ok:
                best, bd = j, d
        if best is None:
            best = 0
        hq = q[mi:] + q[:mi]
        poly = poly[:best + 1] + hq + [hq[0]] + poly[best:]
    tris = []
    idx = list(range(len(poly)))
    guard = 0
    while len(idx) > 3 and guard < 100000:
        guard += 1
        found = False
        n_ = len(idx)
        for k in range(n_):
            i0, i1, i2 = idx[k - 1], idx[k], idx[(k + 1) % n_]
            a, b, c = poly[i0][0], poly[i1][0], poly[i2][0]
            cr = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
            if cr <= 1e-12:
                continue
            bad = False
            for j in idx:
                if j in (i0, i1, i2):
                    continue
                pj = poly[j][0]
                if pj in (a, b, c):
                    continue
                if _in_tri(pj, a, b, c):
                    bad = True
                    break
            if bad:
                continue
            tris.append((poly[i0][1], poly[i1][1], poly[i2][1]))
            del idx[k]
            found = True
            break
        if not found:
            # leftovers (a degenerate corner): drop the flattest point and carry on
            k = min(range(n_), key=lambda k: abs(
                (poly[idx[k]][0][0] - poly[idx[k - 1]][0][0]) * (poly[idx[(k + 1) % n_]][0][1] - poly[idx[k - 1]][0][1])
                - (poly[idx[k]][0][1] - poly[idx[k - 1]][0][1]) * (poly[idx[(k + 1) % n_]][0][0] - poly[idx[k - 1]][0][0])))
            del idx[k]
    if len(idx) == 3:
        a, b, c = (poly[i] for i in idx)
        cr = (b[0][0] - a[0][0]) * (c[0][1] - a[0][1]) - (b[0][1] - a[0][1]) * (c[0][0] - a[0][0])
        if cr > 1e-12:
            tris.append((a[1], b[1], c[1]))
    return tris


def _clip3_x(poly, a, b):
    """A flat 3D loop cut to a ≤ x ≤ b (straight cuts across)."""
    out = list(poly)
    for xm, keep_low in ((a, False), (b, True)):
        if len(out) < 3:
            return []
        res = []
        n = len(out)
        ins = (lambda p: p[0] <= xm + 1e-7) if keep_low else (lambda p: p[0] >= xm - 1e-7)
        for i in range(n):
            p, q = out[i], out[(i + 1) % n]
            if ins(p):
                res.append(p)
            if ins(p) != ins(q):
                t = (xm - p[0]) / (q[0] - p[0])
                res.append((xm, p[1] + t * (q[1] - p[1]), p[2] + t * (q[2] - p[2])))
        out = res
    return [p for i, p in enumerate(out) if (p[0] - out[i - 1][0]) ** 2 + (p[1] - out[i - 1][1]) ** 2 +
            (p[2] - out[i - 1][2]) ** 2 > 1e-10]


def _flat_enough(pts, tol=0.05):
    if len(pts) <= 3:
        return True
    nx, ny, nz = _newell(pts)
    n = math.sqrt(nx * nx + ny * ny + nz * nz)
    if n < 1e-12:
        return False
    nx, ny, nz = nx / n, ny / n, nz / n
    c = [sum(p[i] for p in pts) / len(pts) for i in range(3)]
    return all(abs((p[0] - c[0]) * nx + (p[1] - c[1]) * ny + (p[2] - c[2]) * nz) <= tol for p in pts)


def _caps(faces, xm, left):
    """Closes a part where it was cut at x = xm: the loops of cut edges lying in that plane, turned round."""
    key = lambda p: (round(p[1], 4), round(p[2], 4))
    nxt, pts_of = {}, {}
    for f in faces:
        if all(abs(p[0] - xm) < 1e-6 for p in f):
            continue                                  # a face lying right on the cut
        n = len(f)
        for i in range(n):
            p, q = f[i], f[(i + 1) % n]
            if abs(p[0] - xm) < 1e-6 and abs(q[0] - xm) < 1e-6 and key(p) != key(q):
                nxt.setdefault(key(q), []).append((key(p), p))      # the cap runs the edge the other way
                pts_of.setdefault(key(p), p)
                pts_of.setdefault(key(q), q)
    caps = []
    while nxt:
        k0 = next(iter(nxt))
        loop, k, guard = [], k0, 0
        while guard < 100000:
            guard += 1
            lst = nxt.get(k)
            if not lst:
                break
            k2, p2 = lst.pop()
            if not lst:
                del nxt[k]
            loop.append(pts_of[k])
            k = k2
            if k == k0:
                break
        if len(loop) >= 3 and abs(_area2([(p[1], p[2]) for p in loop])) > 1e-6:
            caps.append(loop)
    return caps


def curve_solid(so, C):
    """[(section index, solid)] - the piece bent round the curve, cut where it turns if it runs across."""
    xs = C['xs']
    allx = [p[0] for f in so.faces for p in f]
    lo, hi = min(allx), max(allx)
    first, last = C['seg_of'](lo + 1e-6), C['seg_of'](hi - 1e-6)
    out = []
    for i in range(first, last + 1):
        a = xs[i] if i > first else -1e12
        b = xs[i + 1] if i < last else 1e12
        if first == last:
            a, b = -1e12, 1e12
        faces = []
        for fi, f in enumerate(so.faces):
            hs = so.holes.get(fi, ())
            fx = [p[0] for p in f]
            if min(fx) >= a - 1e-7 and max(fx) <= b + 1e-7:
                faces.append((f, hs))
                continue
            if max(fx) < a or min(fx) > b:
                continue
            if any(min(p[0] for p in h) < a or max(p[0] for p in h) > b for h in hs):
                tri = triangulate(f, hs)
                for t in tri:
                    c_ = _clip3_x(list(t), a, b)
                    if len(c_) >= 3:
                        faces.append((c_, ()))
                continue
            c_ = _clip3_x(f, a, b)
            if len(c_) >= 3:
                faces.append((c_, [h for h in hs if min(p[0] for p in h) >= a and max(p[0] for p in h) <= b]))
        if not faces:
            continue
        plain = [f for f, _h in faces]
        caps = []
        if i > first:
            caps += _caps(plain, a, True)
        if i < last:
            caps += _caps(plain, b, False)
        m = C['mapper_for'](i)
        s = Solid()
        for f, hs in faces + [(c, ()) for c in caps]:
            mf = [m(p) for p in f]
            mh = [[m(p) for p in h] for h in hs]
            if _flat_enough(mf):
                s.add(mf, mh)
            else:
                for t in triangulate(f, hs):
                    s.add([m(p) for p in t])
        _keep_marks(so, s)
        out.append((i, s.fix()))
    return out


def curve_whole(so, C):
    """1.47: a piece bent round the curve in one: every face is cut across at each stop and the bits stay
    joined, so it follows the curve all the way with nothing to glue."""
    xs = C['xs']
    s = Solid()
    maps = [C['mapper_for'](i) for i in range(len(xs) - 1)]

    def put(f, hs, i):
        m = maps[i]
        mf = [m(p) for p in f]
        if _flat_enough(mf):
            s.add(mf, [[m(p) for p in h] for h in hs])
        elif len(mf) == 4 and not hs and _quad_split(mf) is not None:
            for t in _quad_split(mf):
                s.add(t)
        else:
            ts = triangulate(f, hs)
            if not hs and len(ts) != len(f) - 2:
                # a corner lying dead straight before it was bent was dropped: fan it out instead
                k_ = max(range(len(f)), key=lambda k: min(v_len(_newell([mf[k], mf[(k + j) % len(f)], mf[(k + j + 1) % len(f)]]))
                                                          for j in range(1, len(f) - 1)))
                ts = [(f[k_], f[(k_ + j) % len(f)], f[(k_ + j + 1) % len(f)]) for j in range(1, len(f) - 1)]
            for t in ts:
                s.add([m(p) for p in t])
    for fi, f in enumerate(so.faces):
        hs = so.holes.get(fi, ())
        fx = [p[0] for p in f]
        lo, hi = min(fx), max(fx)
        i0, i1 = C['seg_of'](lo + 1e-6), C['seg_of'](hi - 1e-6)
        if hi - lo < 1e-5 or i1 <= i0:
            put(f, hs, i0)
            continue
        # (a face with holes in it is cut into triangles first, so nothing is lost round the holes)
        left = [list(t) for t in triangulate(f, hs)] if hs else [list(f)]
        for i in range(i0, i1 + 1):
            if i < i1:
                here, rest = [], []
                for q in left:
                    lo_, hi_ = split_face(q, xs[i + 1])
                    here += lo_
                    rest += hi_
                left = rest
            else:
                here = left
            for c_ in here:
                put(c_, (), i)
    _keep_marks(so, s)
    return s.fix()


def _quad_split(q):
    """A four-sided bit that came out slightly twisted, as two triangles (the way that folds least)."""
    n = _newell(q)
    best = None
    for k in (0, 1):
        ts = [[q[k], q[k + 1], q[(k + 2) % 4]], [q[k], q[(k + 2) % 4], q[(k + 3) % 4]]]
        ns = [_newell(t) for t in ts]
        if all(v_dot(a, n) > 0.0 for a in ns):
            la, lb = v_len(ns[0]), v_len(ns[1])
            c = v_dot(ns[0], ns[1]) / (la * lb)
            if best is None or c > best[0]:
                best = (c, ts)
    return best[1] if best else None


def split_face(f, xm):
    """A flat face cut straight across at x = xm: (the bits with less x, the bits with more). It can come to
    several bits each side (the wall each side of an arch)."""
    n = len(f)
    side = [p[0] >= xm - 1e-7 for p in f]
    if all(side):
        return [], [f]
    if not any(side):
        return [f], []
    ring_, cr = [], []                         # the outline with the crossing points put in
    for i in range(n):
        p, q = f[i], f[(i + 1) % n]
        ring_.append((tuple(p), side[i], None))
        if side[i] != side[(i + 1) % n]:
            # worked out the same way round whichever way the edge runs, so its neighbour matches it
            u, w = (p, q) if side[i] else (q, p)
            t = (xm - u[0]) / (w[0] - u[0])
            c = (xm, u[1] + t * (w[1] - u[1]), u[2] + t * (w[2] - u[2]))
            cr.append(c)
            ring_.append((c, None, len(cr) - 1))
    ax = 1 if max(c[1] for c in cr) - min(c[1] for c in cr) > max(c[2] for c in cr) - min(c[2] for c in cr) else 2
    order = sorted(range(len(cr)), key=lambda i: cr[i][ax])
    mate = {}
    for a, b in zip(order[::2], order[1::2]):
        mate[a], mate[b] = b, a
    where = {c: i for i, (_p, _s, c) in enumerate(ring_) if c is not None}
    m = len(ring_)
    res = ([], [])
    for want in (False, True):
        seen = set()
        for i0 in range(m):
            if ring_[i0][1] is not want or i0 in seen:
                continue
            loop, i, guard = [], i0, 0
            while guard < 4 * m:
                guard += 1
                p, sd, c = ring_[i]
                if c is None:
                    if i in seen:
                        break
                    seen.add(i)
                    loop.append(p)
                    i = (i + 1) % m
                else:
                    loop.append(p)                       # out across the cut, and back in at its partner
                    j = where[mate[c]]
                    loop.append(ring_[j][0])
                    i = (j + 1) % m
            tidy = [p for k, p in enumerate(loop) if max(abs(p[e] - loop[k - 1][e]) for e in range(3)) > 1e-6]
            if len(tidy) >= 3 and max(p[0] for p in tidy) - min(p[0] for p in tidy) > 1e-6:
                nx, ny, nz = _newell(tidy)
                if nx * nx + ny * ny + nz * nz > 1e-8:
                    res[1 if want else 0].append(tidy)
    return res


# the pieces that are thin and bend: printed straight and flat, then bent round to fit
BENDS = {'face': 'wall', 'parapet': 'wall', 'coping': 'wall', 'string': 'wall', 'infill': 'wall', 'deck': 'deck'}


def section_cuts(L_, v):
    """Where the bridge is cut into whole sections for printing: [x at the middle of a pier], and a note."""
    if not v.get('print_sections') or getattr(L_, 'kind', 'arch') == 'steel' or L_.n < 2:
        return [], ""
    nodes = [0.0] + [L_.xs[k] + L_.S + L_.P / 2.0 for k in range(L_.n - 1)] + [L_.L]
    per = int(round(_f(v, 'sec_arches') or 0))
    sc = _f(v, 'model_scale')
    if sc < 0:
        sc = _f(v, 'custom_scale')
    sc = max(sc, 1.0)
    mx = max(_f(v, 'bed_len'), 20.0) * sc * 0.95          # a little to spare
    cuts = []
    if per >= 1:
        cuts = [nodes[k] for k in range(per, L_.n, per)]
    else:
        start = 0
        while True:
            end = start + 1
            while end + 1 < len(nodes) and nodes[end + 1] - nodes[start] <= mx:
                end += 1
            if end >= len(nodes) - 1:
                break
            cuts.append(nodes[end])
            start = end
    pts = [0.0] + cuts + [L_.L]
    longest = max(b - a for a, b in zip(pts[:-1], pts[1:]))
    note = ""
    if longest > mx + 1e-6:
        note = ("A section is %.0f mm long on the bed - longer than your print bed (%.0f mm): fewer arches in each "
                "section, or print it standing on its end." % (longest / sc, _f(v, 'bed_len')))
    return cuts, note


def section_parts(parts, L_, v):
    """Every piece cut through the middle of the piers into whole sections; each bit marked with its section,
    so Scale Studio prints every section as one piece."""
    cuts, note = section_cuts(L_, v)
    if not cuts:
        return parts, 0, note
    xs = [-1e12] + cuts + [1e12]

    def seg_of(x):
        for i in range(len(xs) - 1):
            if x <= xs[i + 1] + 1e-6:
                return i
        return len(xs) - 2
    C = dict(xs=xs, seg_of=seg_of, mapper_for=lambda i: (lambda p: p))
    # 1.48: the wing walls stay off the end sections when they'd make them too long for the print bed
    loose = False
    if v.get('wing', 'none') != 'none':
        sc = _f(v, 'model_scale')
        if sc < 0:
            sc = _f(v, 'custom_scale')
        reach = _f(v, 'wing_len') * (math.cos(math.radians(_f(v, 'wing_ang'))) if v.get('wing') == 'splayed' else 1.0)
        round_ = 1.2 if (v.get('_path') or v.get('curve')) else 1.0         # the outside of a curve is longer
        if (max(cuts[0], L_.L - cuts[-1]) + reach) * round_ > max(_f(v, 'bed_len'), 20.0) * max(sc, 1.0) * 0.88:
            loose = True
            note = (note + " " if note else "") + ("The wing walls are pieces of their own, as the end sections would be "
                                                   "too long for your print bed with them on. They print flat - glue "
                                                   "them on.")
    new = []
    for kind, pieces in parts:
        np_ = []
        for name, typ, so in pieces:
            if so is None or name.startswith(("Refuge", "Arch lining")) or (loose and name.startswith("Wing wall")):
                np_.append((name, typ, so))              # whole pieces of their own (a refuge is right over a cut)
                continue
            for i, s in curve_solid(so, C):
                s.print_piece = "Bridge section %d" % (i + 1)
                np_.append(("Section %d - %s" % (i + 1, name), typ, s))
        new.append((kind, np_))
    return new, len(cuts) + 1, note


def bed_parts(parts, L_, v):
    """1.47: round a true curve the roadway, walls and parapets run the whole length of the bridge: cut over the
    middle of the piers into lengths that go on the print bed."""
    C = curve_setup(L_, v)
    if C is None or not C.get('whole') or not v.get('split_long', True) or v.get('print_sections') or L_.n < 2:
        return parts, ""
    cuts, note = section_cuts(L_, dict(v, print_sections=True, sec_arches=0.0))
    if note:
        note = ("Each arch is longer than your print bed (%.0f mm), so the roadway and walls still are too - set Print "
                "bed length on Place & print, or let your slicer cut them." % _f(v, 'bed_len'))
    if not cuts:
        return parts, note
    xs = [-1e12] + cuts + [1e12]

    def seg_of(x):
        for i in range(len(xs) - 1):
            if x <= xs[i + 1] + 1e-6:
                return i
        return len(xs) - 2
    K = dict(xs=xs, seg_of=seg_of, mapper_for=lambda i: (lambda p: p))
    new = []
    for kind, pieces in parts:
        np_ = []
        for name, typ, so in pieces:
            if so is None or typ not in BENDS or name.startswith(("Refuge", "Arch lining")):
                np_.append((name, typ, so))
                continue
            bits = curve_solid(so, K)
            for k, (_i, s) in enumerate(bits):
                np_.append((name if len(bits) == 1 else "%s, part %d of %d" % (name, k + 1, len(bits)), typ, s))
        new.append((kind, np_))
    return new, note


def curve_parts(parts, L_, v):
    """Every piece of a straight-built bridge bent round the curve; long pieces cut where it turns."""
    C = curve_setup(L_, v)
    if C is None:
        return parts
    new = []
    for kind, pieces in parts:
        np_ = []
        for name, typ, so in pieces:
            if so is None or getattr(so, 'flat_world', False):
                np_.append((name, typ, so))
                continue
            if C.get('whole') or name.startswith("Refuge"):
                xm = [p[0] for f in so.faces for p in f]
                i = C['seg_of']((min(xm) + max(xm)) / 2.0)
                bits = [(i, curve_whole(so, C))]
                if C.get('whole') and not name.startswith("Refuge") and C['seg_of'](min(xm) + 1.0) < C['seg_of'](max(xm) - 1.0):
                    bits[0][1].bends, bits[0][1].straight = BENDS.get(typ), so
            else:
                bits = curve_solid(so, C)
            for i, s in bits:
                out_ = getattr(so, 'outside', None)
                if out_ is not None:
                    h = C['heading'](i)
                    ca, sa = math.cos(h), math.sin(h)
                    s.outside = (ca * out_[0] - sa * out_[1], sa * out_[0] + ca * out_[1], out_[2])
                nm = name if len(bits) == 1 else "%s (section %d)" % (name, i + 1)
                np_.append((nm, typ, s))
        new.append((kind, np_))
    return new


def curve_plan(plan, L_, v):
    """The plan drawing bent round the curve."""
    C = curve_setup(L_, v)
    if C is None:
        return plan
    xs = C['xs']
    out = []

    def dense(loop):
        res = []
        n = len(loop)
        for k in range(n):
            p, q = loop[k], loop[(k + 1) % n]
            res.append(p)
            ts = sorted((xm - p[0]) / (q[0] - p[0]) for xm in xs[1:-1] if (p[0] - xm) * (q[0] - xm) < 0)
            for t in ts:
                res.append((p[0] + t * (q[0] - p[0]), p[1] + t * (q[1] - p[1])))
        return res

    def mp(pt):
        x, y = pt
        f = C['mapper_for'](C['seg_of'](x))
        q = f((x, y, 0.0))
        return (q[0], q[1])
    for pts, rgb, holes in plan:
        d = dense(pts)
        out.append(([mp(q) for q in d], rgb, [[mp(q) for q in dense(h)] for h in holes]))
    return out


def world_mapper(L_, place, skew=True):
    """Square-to-the-bridge mm -> the model, in metres: the skew, then turned and moved onto
    the line (or the middle of the model). place = (x, y, z, angle) in mm and radians."""
    ox, oy, oz, ang = place
    t = math.tan(math.radians(L_.skew)) if skew else 0.0
    W = L_.W
    ca, sa = math.cos(ang), math.sin(ang)

    def fn(p):
        x, y, z = p
        yc = y - W / 2.0
        x = x + yc * t
        return ((ox + ca * x - sa * yc) * SCALE, (oy + sa * x + ca * yc) * SCALE, (oz + z) * SCALE)
    return fn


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



# ---------------------------------------------------------------------------
# The window
# ---------------------------------------------------------------------------
MM, DEG = " mm", " °"

# (key, label, min, max, decimals, tip, unit)
ARCH_FIELDS = [
    ('span', "A   Span", 300.0, 200000.0, 0, "The clear span of each arch - from pier to pier, along the face "
                                             "of the bridge. On a skew bridge it's measured along the face.", MM),
    ('rise', "B   Rise", 0.0, 100000.0, 0, "How high the arch rises above the springing (where the curve "
                                           "starts). Semicircular and horseshoe arches set their own. "
                                           "0 = the usual rise for the shape.", MM),
    ('ring_depth', "E   Ring depth", 1.0, 5000.0, 0, "How deep each ring of the arch is, out from the inside "
                                                    "curve - 225 for a ring of bricks laid on end (headers), "
                                                    "600 to 1000 for stone voussoirs.", MM),
    ('vous_w', "F   Brick / voussoir width", 5.0, 5000.0, 0, "How wide each brick or stone looks on the face of "
                                                            "the ring, joint included. 75 for bricks.", MM),
    ('joint', "G   Joint", 0.0, 200.0, 1, "The mortar joint between the bricks or stones (and between the "
                                         "rings). 0 = no joints showing.", MM),
    ('ring_proud', "H   Ring stands out", 1.0, 1000.0, 0, "How far the arch ring stands out from the face wall. "
                                                         "The joints are cut part way into it.", MM),
    ('key_w', "J   Keystone width", 0.0, 5000.0, 0, "How wide the keystone at the top of the arch is. "
                                                   "0 = worked out from the bricks or stones.", MM),
    ('key_up', "K   Keystone above the ring", 0.0, 5000.0, 0, "How far the keystone stands up past the top of "
                                                             "the ring. 0 = a fifth of the ring depth.", MM),
]
LINING_FIELDS = [
    ('lin_t', "Lining thickness", 1.0, 1000.0, 1, "How thick the arch lining's backing is - thin, so it can be "
                                                   "warmed and bent into the arch. 40 = about 0.5 mm in OO.", MM),
]
CURVE_DIRS = [("Left", 'left'), ("Right", 'right')]
END_KINDS = [("An abutment (a solid end)", 'abut'), ("A half pier (to fit your line, or join another section)", 'half')]
CURVE_STYLES = [("A true curve", 'smooth'), ("Straight between the piers", 'piers')]
REFUGE_FIELDS = [
    ('ref_every', "On every ... piers", 1.0, 50.0, 0, "1 = over every pier, 2 = every second one, and so on.", ""),
    ('ref_w', "Room inside (along the bridge)", 400.0, 10000.0, 0, "How wide the standing room is - 1200 is about "
                                                                    "right for two or three men.", MM),
    ('ref_d', "Stands out from the face", 325.0, 5000.0, 0, "How far the refuge sticks out past the side of the "
                                                             "bridge. The parapet's thickness adds to the room "
                                                             "inside.", MM),
]
CURVE_FIELDS = [
    ('curve_r', "Curve radius (to the middle of the deck)", 0.0, 100000000.0, 0,
     "The radius of the curve, to the middle of the deck (the middle of the track). With Model mm sizes, type "
     "your layout's radius - 117 mm, say.", MM),
    ('curve_per', "Straight sections per arch", 1.0, 20.0, 0,
     "Only for 'Straight between the piers'. 1 = each span straight, turning over the piers (like most real curved viaducts). More = a smoother curve "
     "(and more pieces to print).", ""),
]
SPANDREL_FIELDS = [
    ('sp_n', "Small arches over each arch", 2.0, 40.0, 0, "Open spandrels: how many small arches fit across each "
                                                          "arch (the ones near its top are left out if there's no "
                                                          "room).", ""),
    ('sp_col', "Column between them", 0.0, 20000.0, 0, "Open spandrels: how wide the columns between the small "
                                                       "arches are. 0 = worked out (about a third of each).", MM),
    ('sp_top', "Solid band under the deck", 0.0, 20000.0, 0, "Open spandrels: how deep the solid wall is between "
                                                             "the tops of the small arches and the top of the deck. "
                                                             "0 = worked out.", MM),
    ('sp_gap', "Wall left over the ring", 0.0, 5000.0, 0, "Open spandrels: how much solid wall is left between the "
                                                          "top of the arch ring and the bottom of each small "
                                                          "arch.", MM),
]
PILASTER_FIELDS = [
    ('pila_w', "Pilaster width", 0.0, 20000.0, 0, "How wide each pilaster is along the bridge. 0 = most of the "
                                                  "pier's width.", MM),
    ('pila_out', "Pilaster stands out", 1.0, 5000.0, 0, "How far the pilasters stand out from the faces.", MM),
    ('pila_up', "Pilaster above the parapet", 0.0, 10000.0, 0, "How far the pilasters stand up past the top "
                                                                "of the parapet.", MM),
]
PIER_FIELDS = [
    ('height', "C   Height to the springing", 0.0, 100000.0, 0, "From the ground up to where the arches start "
                                                               "to curve (the springing) - the height of the "
                                                               "piers. On a flat arch it's the height of the "
                                                               "opening.", MM),
    ('pier_w', "D   Pier width", 50.0, 50000.0, 0, "How wide each pier between the arches is, along the "
                                                   "bridge.", MM),
    ('abut_len', "L   Abutment length", 50.0, 100000.0, 0, "How much solid wall there is at each end, past "
                                                            "the end arches.", MM),
    ('skew', "AD  Skew angle", -60.0, 60.0, 1, "0 = square. Set an angle and the bridge crosses at a slant: the "
                                              "piers and barrels run at this angle, with the road, railway "
                                              "or river underneath, like a skew bridge. Minus for the other "
                                              "way.", DEG),
    ('cut_out', "M   Cutwater sticks out", 0.0, 20000.0, 0, "How far the pointed cutwaters stand out from the "
                                                            "faces of the piers. 0 = half the pier width.", MM),
    ('cut_h', "N   Cutwater height", 0.0, 100000.0, 0, "How high the cutwaters go before their sloping caps. "
                                                       "0 = up to the springing.", MM),
]
DECK_FIELDS = [
    ('width', "W   Deck width", 500.0, 100000.0, 0, "How wide the bridge is, from the outside of one parapet to "
                                                    "the outside of the other - about 4500 for single track, "
                                                    "8500 for double track.", MM),
    ('cover', "P   Cover over the crown", 0.0, 20000.0, 0, "How much there is between the top of the arch ring and "
                                                           "the top of the deck.", MM),
    ('deck_t', "Q   Deck thickness", 1.0, 5000.0, 0, "How thick the deck plate is.", MM),
    ('par_h', "R   Parapet height", 0.0, 10000.0, 0, "How high the parapet walls stand above the deck, coping "
                                                     "included. 0 = no parapets.", MM),
    ('par_t', "S   Parapet thickness", 1.0, 5000.0, 0, "How thick the parapet walls are.", MM),
    ('cope_t', "T   Coping thickness", 0.0, 2000.0, 0, "How thick the coping stones on top of the parapets are. "
                                                       "0 = no coping.", MM),
    ('cope_over', "U   Coping overhang", 0.0, 2000.0, 0, "How far the coping hangs over each side of the "
                                                         "parapet.", MM),
    ('str_h', "V   String course height", 1.0, 5000.0, 0, "How tall the string course is - the band along the "
                                                           "face at deck level.", MM),
    ('str_out', "X   String course stands out", 1.0, 2000.0, 0, "How far the string course stands out from the "
                                                                "face.", MM),
    ('pil_w', "Y   Pillar width", 1.0, 10000.0, 0, "How wide the square pillars at the ends of the parapets "
                                                    "are.", MM),
    ('pil_up', "Z   Pillar above the coping", 0.0, 10000.0, 0, "How far the pillars stand up past the top of the "
                                                               "parapet.", MM),
]
END_FIELDS = [
    ('wing_len', "AA  Wing wall length", 100.0, 100000.0, 0, "How long each wing wall is, out from the corner of "
                                                            "the bridge.", MM),
    ('wing_ang', "AB  Splay angle", 0.0, 80.0, 1, "Splayed wing walls: how far they turn out from the line of "
                                                 "the faces. 0 = straight on.", DEG),
    ('wing_end', "AC  Height at the far end", 0.0, 100000.0, 0, "The wing walls slope down from deck level to "
                                                               "this height at their far end, like the "
                                                               "embankment.", MM),
]
INFILL_FIELDS = [
    ('fill_back', "AE  Set back", 0.0, 20000.0, 0, "How far the infill wall is set back from the face. 0 = flush "
                                                  "with the face.", MM),
    ('fill_t', "AF  Infill thickness", 1.0, 5000.0, 0, "How thick the infill wall is.", MM),
    ('door_w', "AG  Door width", 0.0, 50000.0, 0, "How wide the door hole is. 0 = no door.", MM),
    ('door_h', "AH  Door height", 0.0, 50000.0, 0, "How tall the door hole is.", MM),
    ('door_side', "AJ  Door from the side", 0.0, 50000.0, 0, "With the door to the left or right: how far it is "
                                                            "from the side of the arch.", MM),
    ('win_w', "AK  Window width", 0.0, 50000.0, 0, "How wide each window hole is.", MM),
    ('win_h', "AL  Window height", 0.0, 50000.0, 0, "How tall each window hole is.", MM),
    ('win_sill', "AM  Sill height", 0.0, 50000.0, 0, "How high the bottom of the windows is, off the ground.", MM),
    ('fan_border', "AN  Fanlight border", 20.0, 5000.0, 0, "How much wall is left round the fanlight, inside the "
                                                         "arch.", MM),
    ('fan_bottom', "AP  Fanlight bottom", 0.0, 100000.0, 0, "How high the bottom of the fanlight is, off the "
                                                           "ground. 0 = at the springing (or over the door and "
                                                           "windows if they're higher). Set it low for one big "
                                                           "glazed arch.", MM),
]
PRINT_FIELDS = [
    ('wall_t', "Face wall thickness", 1.0, 5000.0, 0, "How thick the two face walls (the sides of the bridge) "
                                                     "are. 300 = 4 mm in OO.", MM),
    ('barrel_t', "Barrel thickness", 1.0, 5000.0, 0, "How thick the barrel (the curved underside of each arch) "
                                                    "is.", MM),
    ('side_t', "Pier side thickness", 1.0, 5000.0, 0, "How thick the plates down the sides of the piers, under "
                                                     "the arches, are.", MM),
    ('end_t', "End wall thickness", 1.0, 5000.0, 0, "How thick the walls closing the ends of the bridge are.", MM),
]
STEEL_FIELDS = [
    ('gird_d', "BA  Girder depth", 200.0, 20000.0, 0, "How deep the main girders are, top to bottom. On a "
                                                      "through girder bridge they stand up past the rails as "
                                                      "the sides of the bridge.", MM),
    ('gird_bf', "BB  Flange width", 60.0, 5000.0, 0, "How wide the top and bottom flanges are (the plates "
                                                    "along the top and bottom of each girder). For box "
                                                    "girders, how wide the whole box is.", MM),
    ('gird_tf', "BC  Flange thickness", 5.0, 1000.0, 0, "How thick the flanges are.", MM),
    ('gird_tw', "BD  Web thickness", 5.0, 2000.0, 0, "How thick the web (the upright plate) is - thicker "
                                                    "than the real thing so it prints: 150 = 2 mm in OO.", MM),
    ('stiff_sp', "BE  Stiffener spacing", 0.0, 20000.0, 0, "How far apart the upright stiffeners on the web "
                                                          "are. 0 = only the ones over the bearings.", MM),
    ('stiff_out', "BF  Stiffener stands out", 0.0, 2000.0, 0, "How far the stiffeners stand out from the web "
                                                             "(no further than the flanges).", MM),
    ('stiff_t', "BG  Stiffener thickness", 2.0, 500.0, 0, "How thick each stiffener is. The ones over the "
                                                         "bearings are twice as thick.", MM),
    ('end_r', "BQ  End corner size", 0.0, 20000.0, 0, "How big the rounded or sloped top corners at the ends "
                                                     "of the girders are. 0 = half the girder depth.", MM),
    ('seat', "BH  Seat on the abutment", 50.0, 10000.0, 0, "How far each end of a girder sits on the abutment "
                                                          "(or pier), on its bearing.", MM),
    ('bear_h', "BJ  Bearing height", 0.0, 2000.0, 0, "How tall the bearings under the girder ends are. "
                                                    "0 = no bearings.", MM),
    ('floor_d', "BK  Floor depth (to rail level)", 10.0, 10000.0, 0, "Through, trough and box girders: how "
                                                                    "far the top of the floor (rail level) "
                                                                    "is above the bottom of the girders.", MM),
    ('xg_sp', "BL  Cross girder / trough spacing", 200.0, 20000.0, 0, "How far apart the cross girders under "
                                                                     "the floor are - or how wide each "
                                                                     "trough is on a trough floor.", MM),
    ('plate_t', "BM  Floor plate thickness", 5.0, 1000.0, 0, "How thick the steel floor (deck) plate is.", MM),
    ('rivet_d', "BN  Rivet size", 5.0, 200.0, 0, "How big each rivet head is across. 30 = 0.4 mm in OO - "
                                                "they're best printed in resin.", MM),
    ('rivet_sp', "BP  Rivet spacing", 10.0, 2000.0, 0, "How far apart the rivets are along each row.", MM),
    ('gird_in', "BR  Girders in from the edge", 0.0, 20000.0, 0, "Deck girders: how far each girder's centre "
                                                                "is in from the side of the deck.", MM),
    ('rail_h', "BS  Railing height", 200.0, 5000.0, 0, "Deck girders: how high the railings along the "
                                                      "deck are.", MM),
    ('rail_post', "BT  Railing post spacing", 300.0, 20000.0, 0, "Deck girders: how far apart the railing "
                                                                "posts are.", MM),
    ('brace_w', "BV  Bracing bar width", 20.0, 2000.0, 0, "How wide each bar of the criss-cross bracing "
                                                         "under the girders is.", MM),
    ('leg_w', "BW  Leg / column width", 50.0, 5000.0, 0, "Steel piers: how wide each trestle leg or column "
                                                       "is.", MM),
    ('batter', "BX  Trestle legs splay out", 0.0, 20000.0, 0, "Trestle towers: how much further out each leg is "
                                                             "at the ground than at the top. 0 = straight "
                                                             "up.", MM),
    ('cap_d', "BY  Cap beam depth", 50.0, 5000.0, 0, "Steel piers: how deep the beam across the top of the "
                                                    "legs or columns is - the bearings sit on it.", MM),
    ('tr_bay', "BZ  Bracing bay height", 0.0, 50000.0, 0, "Trestle towers: how far apart the struts up the "
                                                         "legs are. 0 = about as far as the legs are "
                                                         "apart.", MM),
    ('foot_h', "CA  Footing height", 0.0, 5000.0, 0, "Steel piers: how tall the concrete footings or bases "
                                                    "under the legs and columns are. 0 = none.", MM),
    ('tr_chord', "CC  Truss chord depth", 20.0, 5000.0, 0, "Trusses: how deep the top and bottom chords (the "
                                                          "long members along the top and bottom) are.", MM),
    ('tr_web', "CD  Truss member width", 10.0, 5000.0, 0, "Trusses: how wide the diagonals and verticals "
                                                         "are.", MM),
    ('tr_panel', "CE  Truss panel length", 0.0, 50000.0, 0, "Trusses: how far apart the joints along the "
                                                           "chords are. 0 = about the truss depth. On a lattice "
                                                           "girder, the spacing of the criss-cross bars.", MM),
    ('bow_end', "CF  Bowstring end height", 0.0, 20000.0, 0, "Bowstring: how high the curved top is at the "
                                                            "ends. 0 = about a third of the depth.", MM),
    ('box_lip', "BU  Box flange lip", 0.0, 1000.0, 0, "Box girders: how far the top and bottom flanges "
                                                     "stand out past the sides of the box.", MM),
]
ALL_FIELDS = ARCH_FIELDS + PIER_FIELDS + DECK_FIELDS + END_FIELDS + INFILL_FIELDS + PRINT_FIELDS + STEEL_FIELDS

# ready-made infill fronts: they fill in the boxes on the Arch infill page
FRONTS = [
    ("Workshop - door, a window each side", dict(door_w=1500.0, door_h=2400.0, door_pos='centre', win_n=1,
                                                  win_w=1200.0, win_h=1500.0, win_sill=900.0, fanlight=True,
                                                  fan_bottom=0.0)),
    ("Garage - wide double doors", dict(door_w=3600.0, door_h=3000.0, door_pos='centre', win_n=0,
                                        fanlight=True, fan_bottom=0.0)),
    ("Shop - big window beside a door", dict(door_w=1000.0, door_h=2200.0, door_pos='right', door_side=600.0,
                                             win_n=1, win_w=3000.0, win_h=1800.0, win_sill=600.0, fanlight=True,
                                             fan_bottom=0.0)),
    ("Glazed arch - one big window", dict(door_w=0.0, win_n=0, fanlight=True, fan_bottom=300.0)),
    ("Lock-up - small door only", dict(door_w=1200.0, door_h=2200.0, door_pos='centre', win_n=0,
                                       fanlight=False)),
    ("Bricked up - no holes", dict(door_w=0.0, win_n=0, fanlight=False)),
]

EDDY_TIPS = {
    'Print it in whole sections': "For a resin printer: the whole bridge is cut through the middle of the piers into "
                                  "sections of one or more arches, each short enough for your print bed. Every piece "
                                  "of a section is marked, so Scale Studio prints the section as ONE piece - faces, "
                                  "rings, deck and parapets all together. Glue the sections end to end at the piers.",
    'Bridge type': "Masonry arches (brick or stone), or steel girders sitting on masonry abutments and piers. "
                   "The steel girders have their own page.",
    'Steel type': "Through plate girders (the girders at the sides, the floor between them - the usual "
                  "railway underbridge), a trough floor (troughs under the deck), box girders at the sides, "
                  "or deck girders (the girders under the deck, with railings on top).",
    'Girder ends': "The top corners at the ends of the girders: rounded, sloped, or square.",
    'Girders in two halves': "Each girder in two pieces, split down the middle of the web: each half is one "
                             "piece (half the flanges, half the web, its stiffeners and rivets) with a flat "
                             "glue face, so it lies flat on the bed with no supports. Glue them together.",
    'Bracing': "Criss-cross steel bars under each span, between the girders - an X in each bay, with bars "
               "along the sides and across. One flat piece per span: print it flat and glue it on underneath.",
    'Piers': "Steel bridges of 2 or more spans - what holds the girders up between the spans: stone piers, steel trestle towers (legs splayed out "
             "with criss-cross bracing, like an American trestle or a pier jetty), or steel columns - a pair "
             "under each girder end with a cross beam on top, like a town viaduct or an overhead railway. "
             "Every frame is one flat piece to print.",
    'Bracing between the legs': "Criss-cross bracing between the trestle legs (both ways) or between each pair "
                                "of columns, with knee braces under the cross beam.",
    'Rivets': "Rows of rivet heads along the webs, by the flanges. Small - best printed in resin.",
    'Start here': "Building a bridge step by step: what kind, its size, the skew and rings, any infill, "
                  "where it goes - then build it. Each step fills in the other pages.",
    'Arch shape': "The shape of the arches. The rise (B) sets how high segmental, elliptical, pointed and "
                  "Tudor arches go.",
    'Ring': "What the arch ring on the face looks like: rings of bricks, stone voussoirs, a plain band, or "
            "none.",
    'Rings of bricks': "How many rings of bricks, one outside the other (most brick arches have 2 to 5).",
    'Arch lining': "A thin plain lining for the underside of the arch, laid out flat in front of the bridge so "
                   "it prints flat: warm it and bend it into the arch. Plain, so you can finish it as you like. "
                   "On a skew arch it's the right skewed shape. One fits every arch - print one for each.",
    'Coping': "The shape of the coping stones on the parapets and wing walls - each one a single piece "
              "sitting on top of both halves, over the glue line.",
    'Coping stone length': "How long each coping stone looks. The joints between them are recessed like "
                           "mortar (2.5 x the joint G, so it still shows when scaled down), but the "
                           "coping is still one piece. 0 = no joints.",
    'Caps on the pillars': "A cap on each pillar, hanging over it, shaped to go with the coping (a pyramid "
                           "for saddleback or half-round, a plain slab for flat). One piece over both halves.",
    'Rings built into the face walls': "Ticked, each arch ring is part of its face wall - one piece, so it's "
                                       "attached and prints with the wall. Unticked, the rings are pieces of "
                                       "their own to glue on.",
    'Keystone': "A keystone at the top of each arch, standing out more than the ring.",
    'Arches': "How many arches (or spans, for a steel bridge). 1 for a single span.",
    'Cutwaters on the piers': "Pointed cutwaters on both faces of each pier, with sloping caps - for a "
                              "river bridge.",
    'String course along the faces': "A band standing out along each face at deck level, under the parapets.",
    'Parapets in two halves': "Each parapet in two pieces, like the wing walls: the outer half (the face of "
                              "the bridge) and the inner half (the deck side). Each is one piece - its wall, "
                              "half of each pillar and half the coping - with a flat glue face, so it lies "
                              "flat on the bed. Brick each on its own side, then glue them together.",
    'Pillars at the parapet ends': "Square pillars at each end of each parapet.",
    'End walls (close the ends)': "Walls across each end of the bridge, under the deck, closing it in.",
    'Coping on the wing walls': "Coping stones along the sloping top of each wing wall - the same thickness "
                                "(T) and overhang (U) as the parapet coping. In two halves, each half carries "
                                "its half of the coping, so it still lies flat on its glue face.",
    'Wing walls in two halves': "Each wing wall in two pieces, each half as thick: an outer half and an inner "
                                "half. Brick each one on its own face with Brick & Block Studio, then glue them "
                                "back to back - bricks both sides.",
    'Wing walls': "Walls out from the corners of the bridge, holding back the embankment: in line with the "
                  "faces, or splayed out.",
    'Arches to fill': "Which arches get an infill wall: 'all', or their numbers (1, 3, 5 or 2-4), counted "
                      "from the start of the bridge. Empty = none.",
    'Fill on the': "Which face the infill goes on: the front, the back, or both.",
    'Door': "Where the door is: in the middle, or to the left or right (AJ from the side).",
    'Windows each side of the door': "How many windows each side of the door (with no door, across the "
                                     "arch). Windows that don't fit are left out and you're told.",
    'Fanlight in the arch': "A window following the curve of the arch, over the door and windows.",
    'Quick front': "Fills in the door, windows and fanlight for a kind of front. Then fine-tune them.",
    'Split each barrel at the crown': "Each barrel in two halves, for big arches that won't fit the print "
                                      "bed in one.",
    'Paint the pieces': "Stone, brick and infill colours, so the pieces are easy to tell apart. Untick to "
                        "leave the colours to Layers & Colours.",
    'Line is at': "If you select a line along the middle of the bridge: is it on the ground, or at the top "
                  "of the deck (along the track)?",
    'Make it as long as the line': "Works out the span (A) so the bridge, abutments and all, is as long as "
                                   "the line you selected.",
    'Build the bridge': "Builds the bridge - along the line you selected (along the middle of the bridge), "
                        "or at the middle of the model with nothing selected.",
    'Add infill only': "Fills the arches listed on the Arch infill page of the last bridge you built, with "
                       "the front set there now - so different arches can have different fronts.",
    'Show / hide...': "Opens the Show / Hide window on its Bridges tab: hide the deck, parapets, face walls "
                      "or infill to get at the rest.",
}

INFO_TEXT = ("<b>How to use it</b><br>"
             "<b>Simple</b> (at the top) is one page: pick a bridge, how long and how high, and Make it. "
             "<b>Expert</b> has every setting, and carries on from what you set in Simple.<br><br>"
             "In Expert, pick the Bridge type first: masonry arches, or steel girders (on the Steel girders page).<br><br>"
             "Go through 'Start here', or set the pages and click 'Build the bridge'. Select a line first "
             "(drawn along the middle of the bridge, from one end to the other) and it's built along it - "
             "ticked, 'Make it as long as the line' works out the span to fit. With nothing selected it's "
             "built at the middle of the model.<br><br>"
             "<b>Skew</b><br>"
             "A skew angle (AD) slants the piers and barrels, for a bridge crossing a road, railway or "
             "river at an angle. The span (A) is measured along the face.<br><br>"
             "<b>Arch infill</b><br>"
             "List the arches to fill on the Arch infill page. Each fill is a plain wall with the door, "
             "window and fanlight holes cut - brick it with Brick & Block Studio, and put your Period Doors "
             "and Period Windows in the holes. For different fronts: build the bridge, then pick another "
             "front, list the other arches and click 'Add infill only' - it fits the last bridge you built.<br><br>"
             "<b>Printing</b><br>"
             "Every piece is its own group: in Scale Studio's Pieces page pick 'Every group with faces "
             "(smallest pieces)' and tick 'Lay each piece flat'. The arch rings print flat, joints up; the "
             "barrels print standing on their end, with no supports.<br><br>"
             "<b>Steel girders</b><br>"
             "The girders sit on bearings on masonry abutments (and piers, for more than one span), with a "
             "ballast wall behind their ends. C is the height to the bearing shelf. Each girder comes in two "
             "halves split down the web, each flat on its glue face; the floor (plate with its cross girders "
             "or troughs) is one piece - print it upside down.<br><br>"
             "Sizes are real-world mm - Scale Studio takes it down to your model scale.")

PRINT_NOTE = ("Every piece is its own group, straight in the bridge's group: in Scale Studio's Pieces page "
              "pick 'Every group with faces (smallest pieces)' or 'Groups 1 level in', and tick 'Lay each "
              "piece flat'.")

# which settings make each kind of piece - looked up by the piece's name when you click on it
PIECE_KEYS = [
    ("refuge", ('ref_w', 'ref_d', 'ref_every')),
    ("trestle", ('leg_w', 'batter', 'tr_bay', 'brace_w')),
    ("columns", ('leg_w', 'foot_h', 'brace_w')),
    ("cap beam", ('cap_d',)),
    ("footings", ('foot_h', 'leg_w')),
    ("bracing", ('brace_w',)),
    ("floor", ('floor_d', 'xg_sp', 'plate_t')),
    ("girder", ('gird_d', 'gird_bf', 'gird_tf', 'gird_tw', 'stiff_sp', 'stiff_out', 'stiff_t', 'end_r',
                'rivet_d', 'rivet_sp')),
    ("abutment top", ('side_t', 'height', 'seat')),
    ("bearing", ('bear_h', 'seat')),
    ("railing", ('rail_h', 'rail_post')),
    ("ballast", ('end_t', 'seat')),
    ("pier top", ('side_t', 'pier_w')),
    ("ring", ('ring_depth', 'vous_w', 'joint', 'ring_proud', 'key_w', 'key_up')),
    ("barrel", ('barrel_t', 'span', 'rise')),
    ("pier side", ('side_t', 'height')),
    ("cutwater", ('cut_out', 'cut_h', 'pier_w')),
    ("deck", ('deck_t', 'width', 'cover')),
    ("end wall", ('end_t',)),
    ("parapet", ('par_h', 'par_t')),
    ("coping", ('cope_t', 'cope_over')),
    ("string course", ('str_h', 'str_out')),
    ("pilaster", ('pila_w', 'pila_out', 'pila_up')),
    ("pillar", ('pil_w', 'pil_up')),
    ("wing wall", ('wing_len', 'wing_ang', 'wing_end')),
    ("infill", ('fill_back', 'fill_t', 'door_w', 'door_h', 'win_w', 'win_h', 'win_sill', 'fan_border')),
    ("face wall", ('wall_t', 'height', 'span', 'pier_w', 'abut_len')),
]
_PIECE_STARTS = ("Refuge", "Arch ", "Pier ", "Face wall", "Deck", "End wall", "Parapet", "Coping", "String course",
                 "Pillar", "Pilaster", "Wing wall", "Girder", "Floor", "Bearing", "Railing", "Ballast wall", "Span ", "Abutment top")


def piece_keys(name):
    name = str(name or '')
    if not name.startswith(_PIECE_STARTS):
        return ()
    low = name.lower()
    for word, keys in PIECE_KEYS:
        if word in low:
            return keys
    return ()


def _auto_sizes(v):
    """What the boxes left at 0 come to."""
    S = _f(v, 'span')
    shape = v.get('shape', 'semi')
    rise = {'semi': S / 2.0, 'segmental': S / 4.0, 'elliptical': S / 3.0, 'pointed': S * math.sqrt(3.0) / 2.0,
            'tudor': S / 3.0, 'horseshoe': None, 'flat': None}.get(shape)
    style = v.get('ring_style', 'brick')
    rd = _f(v, 'ring_depth')
    tot = rd * (1 if style == 'stone' else max(1, _i(v, 'rings')))
    return {'rise': rise, 'key_w': max(_f(v, 'vous_w') * (1.6 if style == 'stone' else 6.0), rd * 0.6),
            'key_up': tot * 0.2, 'cut_out': _f(v, 'pier_w') / 2.0, 'cut_h': _f(v, 'height'),
            'fan_bottom': _f(v, 'height')}


UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_bridges_arches.json")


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


# colours: what each kind of piece is painted (if 'Paint the pieces' is ticked)
PAINT = {'face': ("Stonework", (196, 178, 150)), 'side': ("Stonework", (196, 178, 150)),
         'end': ("Stonework", (196, 178, 150)), 'wing': ("Stonework", (196, 178, 150)),
         'deck': ("Deck", (120, 118, 112)), 'barrel': ("Barrel", (170, 160, 145)),
         'ring': ("Arch ring", (168, 86, 60)), 'cutwater': ("Dressed stone", (214, 204, 184)),
         'parapet': ("Stonework", (196, 178, 150)), 'coping': ("Dressed stone", (214, 204, 184)),
         'string': ("Dressed stone", (214, 204, 184)), 'pillar': ("Dressed stone", (214, 204, 184)),
         'infill': ("Arch infill", (226, 214, 192)), 'girder': ("Steelwork", (92, 104, 118)),
         'floor': ("Steelwork", (92, 104, 118)), 'railing': ("Steelwork", (92, 104, 118)),
         'bearing': ("Bearings", (60, 60, 60)), 'shelf': ("Dressed stone", (214, 204, 184))}
STONE_RING = ("Stone ring", (214, 204, 184))


# ---------------------------------------------------------------------------
# The preview: the front of the bridge, and the plan underneath
# ---------------------------------------------------------------------------
class BridgePreview(QWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(320, 260)
        self.elev, self.plan = [], []
        self.msg = ""
        self.caption = ""

    def show_bridge(self, v):
        self._show_bridge(v)
        try:
            if (v.get('curve') or v.get('_path')) and self.plan:
                L_c = bridge_layout(v)
                C_ = curve_setup(L_c, v)
                if C_ is not None:
                    self.plan = curve_plan(self.plan, L_c, v)
                    self.caption += " - curved %.0f\u00b0" % C_['angle']
                    self.update()
        except Exception as e:
            print("%s: curve preview: %s" % (PLUGIN_NAME, e))
        try:
            if v.get('kind', 'arch') != 'steel' and self.elev:
                g = arch_grad(bridge_layout(v), v)
                if g is not None:
                    self.elev = [([(x, max(g(x, z), 0.0)) for x, z in pts], c_,
                                  [[(x, max(g(x, z), 0.0)) for x, z in h] for h in hs]) for pts, c_, hs in self.elev]
                    self.caption += " - on a gradient"
                    self.update()
        except Exception as e:
            print("%s: gradient preview: %s" % (PLUGIN_NAME, e))

    def _show_bridge(self, v):
        if v.get('kind', 'arch') == 'steel':
            try:
                L_ = bridge_layout(v)
                self.elev, self.plan = steel_preview(L_, v)
                np_ = sum(len(b) for _k, b in bridge_pieces(L_, v)[0]) if L_.n <= 12 else None
                self.caption = "%d span%s, steel %s - %.1f m long, %.1f m to rail level%s" % (
                    L_.n, "" if L_.n == 1 else "s", STEEL_NAMES[L_.steel], L_.L / 1000.0, L_.Zd / 1000.0,
                    (" - %d pieces" % np_) if np_ else "")
                self.msg = ""
            except Exception as e:
                self.elev, self.plan, self.msg = [], [], str(e)
            self.update()
            return
        try:
            L_ = bridge_layout(v)
            el, pl = [], []
            stone, ring, keyc = (221, 210, 188), (176, 98, 70), (232, 196, 150)
            if v.get('ring_style') == 'stone':
                ring, keyc = (200, 188, 166), (226, 214, 190)
            Zd, L, W = L_.Zd, L_.L, L_.W
            # the wing walls, seen from the front (out past each end)
            if v.get('wing', 'none') != 'none':
                phi = math.radians(_f(v, 'wing_ang')) if v.get('wing') == 'splayed' else 0.0
                lw = _f(v, 'wing_len') * math.cos(phi)
                he = min(_f(v, 'wing_end'), Zd)
                eh_ = getattr(L_, 'end_half', (False, False))
                if not eh_[0]:
                    el.append(([(0.0, 0.0), (-lw, 0.0), (-lw, he), (0.0, Zd)], (205, 196, 176), []))
                if not eh_[1]:
                    el.append(([(L, 0.0), (L + lw, 0.0), (L + lw, he), (L, Zd)], (205, 196, 176), []))
            el.append((L_.face, stone, getattr(L_, 'spandrels', [])))
            for x0 in L_.xs:
                if L_.style != 'none':
                    el.append((_shift(L_.ring_band, x0, L_.H), ring, []))
                for b in L_.blocks:
                    el.append((_shift(b, x0, L_.H), tuple(min(255, c + 22) for c in ring), []))
                if L_.key:
                    el.append((_shift(L_.key, x0, L_.H), keyc, []))
            for xa, xb, co, ch in L_.cutwaters:
                el.append(([(xa, 0.0), (xb, 0.0), (xb, ch), ((xa + xb) / 2.0, ch + co), (xa, ch)],
                           (232, 224, 206), []))
            want, _why = parse_fill(v.get('fill', ''), L_.n)
            if v.get('fill_side', 'front') != 'back':
                for k in want:
                    o, h, _n = infill_front(L_, v, k - 1)
                    el.append((o, (238, 230, 212), h))
            ph, pt, ct = _f(v, 'par_h'), _f(v, 'par_t'), _f(v, 'cope_t')
            pw = max(_f(v, 'pil_w'), pt) if v.get('pillars') else 0.0
            if v.get('string', True):
                el.append((rect(0.0, Zd - _f(v, 'str_h'), L, Zd), (230, 222, 204), []))
            if ph > ct + 1.0:
                el.append((rect(pw, Zd, L - pw, Zd + ph - ct), stone, []))
                if ct > 0:
                    el.append((rect(pw, Zd + ph - ct, L - pw, Zd + ph),
                               (236, 230, 216), []))
                if pw:
                    top = Zd + ph + _f(v, 'pil_up')
                    eh_ = getattr(L_, 'end_half', (False, False))
                    if not eh_[0]:
                        el.append((rect(0.0, Zd, pw, top), (236, 230, 216), []))
                    if not eh_[1]:
                        el.append((rect(L - pw, Zd, L, top), (236, 230, 216), []))
            for xa, xb, po, top in getattr(L_, 'pilasters', []):
                el.append((rect(xa, 0.0, xb, top), (232, 224, 206), []))
            rw = refuge_width(L_, v) / 2.0 + REF_WALL if getattr(L_, 'refuges', None) else 0.0
            for _n, xc, side in getattr(L_, 'refuges', []):
                if side != 'front':
                    continue
                if v.get('ref_sup') == 'bracket':
                    for z_ in (Zd - 60.0, Zd + ph * 0.5 - 30.0, Zd + ph - 60.0):
                        el.append((rect(xc - rw, z_, xc + rw, z_ + 60.0), (96, 110, 126), []))
                    for x_ in (xc - rw, xc + rw - 60.0):
                        el.append((rect(x_, Zd, x_ + 60.0, Zd + ph), (96, 110, 126), []))
                else:
                    for j_ in range(3, 0, -1):
                        k_ = rw - j_ * min(rw * 0.12, 120.0)
                        el.append((rect(xc - k_, Zd - REF_FLOOR - j_ * 150.0, xc + k_, Zd - REF_FLOOR), (214, 204, 184), []))
                    el.append((rect(xc - rw, Zd - REF_FLOOR, xc + rw, Zd + ph - ct), (232, 224, 206), []))
                    el.append((rect(xc - rw, Zd + ph - ct, xc + rw, Zd + ph), (244, 238, 224), []))
            # the plan: the bridge from above, with the skew; the front face at the bottom
            t = math.tan(math.radians(L_.skew))

            def sk(x, y):
                return (x + (y - W / 2.0) * t, y)
            pl.append(([sk(0.0, 0.0), sk(L, 0.0), sk(L, W), sk(0.0, W)], stone, []))
            for x0 in L_.xs:
                lo = -horseshoe_out(L_.shape, L_.S)
                pl.append(([sk(x0 + lo, L_.wt), sk(x0 + L_.S - lo, L_.wt), sk(x0 + L_.S - lo, W - L_.wt),
                            sk(x0 + lo, W - L_.wt)], (150, 140, 128), []))
            for xa, xb, po, top in getattr(L_, 'pilasters', []):
                pl.append(([sk(xa, -po), sk(xb, -po), sk(xb, 0.0), sk(xa, 0.0)], (232, 224, 206), []))
                pl.append(([sk(xa, W), sk(xb, W), sk(xb, W + po), sk(xa, W + po)], (232, 224, 206), []))
            for _n, xc, side in getattr(L_, 'refuges', []):
                p_ = refuge_path(v.get('ref_shape', 'square'), rw, max(_f(v, 'ref_d'), REF_WALL + 100.0))
                pl.append(([sk(xc + x, y if side == 'front' else W - y) for x, y in p_], (232, 224, 206), []))
            for xa, xb, co, ch in L_.cutwaters:
                pl.append(([sk(xa, 0.0), sk((xa + xb) / 2.0, -co), sk(xb, 0.0)], (232, 224, 206), []))
                pl.append(([sk(xa, W), sk((xa + xb) / 2.0, W + co), sk(xb, W)], (232, 224, 206), []))
            if v.get('wing', 'none') != 'none':
                phi = math.radians(_f(v, 'wing_ang')) if v.get('wing') == 'splayed' else 0.0
                lw = _f(v, 'wing_len')
                for end in ('start', 'end'):
                    if getattr(L_, 'end_half', (False, False))[0 if end == 'start' else 1]:
                        continue
                    for side in ('front', 'back'):
                        base, d, m = wing_frame(end, side, phi, L, W)
                        wt = L_.wt
                        q = [base, (base[0] + d[0] * lw, base[1] + d[1] * lw),
                             (base[0] + d[0] * lw + m[0] * wt, base[1] + d[1] * lw + m[1] * wt),
                             (base[0] + m[0] * wt, base[1] + m[1] * wt)]
                        pl.append(([sk(*p) for p in q], (205, 196, 176), []))
            self.elev, self.plan = el, pl
            np_ = sum(len(b) for _k, b in bridge_pieces(L_, v, parts=True, infill=True)[0]) \
                if L_.n <= 12 else None
            self.caption = "%d arch%s - %.1f m long, %.1f m to the deck%s" % (
                L_.n, "" if L_.n == 1 else "es", L / 1000.0, Zd / 1000.0,
                (" - %d pieces" % np_) if np_ else "")
            self.msg = ""
        except Exception as e:
            self.elev, self.plan, self.msg = [], [], str(e)
        self.update()

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor
        from PySide6.QtCore import Qt
        try:
            self._paint()
        except Exception as e:
            try:
                p = QPainter(self)
                p.fillRect(self.rect(), QColor(246, 246, 242))
                p.drawText(self.rect().adjusted(8, 8, -8, -8), Qt.AlignCenter | Qt.TextWordWrap,
                           "The preview couldn't be drawn:\n%s" % e)
                p.end()
            except Exception:
                pass

    def _paint(self):
        from PySide6.QtGui import QPainter, QColor, QPolygonF, QPen, QFont, QPainterPath
        from PySide6.QtCore import QPointF, Qt
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        bg = QColor(246, 246, 242)
        p.fillRect(self.rect(), bg)
        if not self.elev:
            p.drawText(self.rect(), Qt.AlignCenter, self.msg or "No preview")
            p.end()
            return
        ex = [q[0] for it in self.elev for q in it[0]]
        ez = [q[1] for it in self.elev for q in it[0]]
        px = [q[0] for it in self.plan for q in it[0]]
        py = [q[1] for it in self.plan for q in it[0]]
        x0, x1 = min(ex + px), max(ex + px)
        eh, ph = (max(ez) - min(ez)) or 1.0, (max(py) - min(py)) or 1.0
        h_cap, gap = 18, 22
        w, h = self.width() - 20, self.height() - 20 - h_cap - gap
        sc = min(w / ((x1 - x0) or 1.0), h / (eh + ph))
        ox = 10 + (w - (x1 - x0) * sc) / 2.0 - x0 * sc
        top = 10 + h_cap

        def draw(items, oy):
            for k, (pts, rgb, holes) in enumerate(items):
                col = QColor(*rgb)
                path = QPainterPath()
                path.addPolygon(QPolygonF([QPointF(ox + x * sc, oy - y * sc) for x, y in pts]))
                path.closeSubpath()
                for hl in holes:
                    path.addPolygon(QPolygonF([QPointF(ox + x * sc, oy - y * sc) for x, y in hl]))
                    path.closeSubpath()
                path.setFillRule(Qt.OddEvenFill)
                p.setBrush(col)
                p.setPen(QPen(col.darker(165), 0.7))
                p.drawPath(path)
        draw(self.elev, top + max(ez) * sc)
        oy2 = top + eh * sc + gap + max(py) * sc
        # the plan is drawn with the front face at the bottom
        flipped = [([(x, -y) for x, y in pts], rgb, h) for pts, rgb, h in self.plan]
        draw(flipped, oy2 - (max(py) + min(py)) * sc)
        f = QFont()
        f.setBold(True)
        p.setFont(f)
        p.setPen(QColor(50, 50, 50))
        p.drawText(8, 4, self.width() - 16, h_cap, Qt.AlignLeft | Qt.AlignVCenter, self.caption)
        f.setBold(False)
        p.setFont(f)
        p.setPen(QColor(110, 110, 110))
        p.drawText(8, int(top + eh * sc + 2), 200, gap, Qt.AlignLeft | Qt.AlignVCenter, "Plan (from above)")
        p.end()


# ---------------------------------------------------------------------------
# The keys: what each lettered size is
# ---------------------------------------------------------------------------
def _key_tools(p):
    from PySide6.QtGui import QColor, QPen
    from PySide6.QtCore import QPointF, QRectF, Qt
    red = QColor(200, 40, 40)

    def dim(x1, y1, x2, y2, letter, tx, ty):
        p.setPen(QPen(red, 1.1))
        p.drawLine(QPointF(x1, y1), QPointF(x2, y2))
        ang = math.atan2(y2 - y1, x2 - x1)
        for (x, y, a) in ((x1, y1, ang), (x2, y2, ang + math.pi)):
            for s in (0.45, -0.45):
                p.drawLine(QPointF(x, y), QPointF(x + 6 * math.cos(a + s), y + 6 * math.sin(a + s)))
        p.setPen(red)
        p.drawText(QRectF(tx - 12, ty - 9, 24, 18), Qt.AlignCenter, letter)

    def label(x, y, letter):
        p.setPen(red)
        p.drawText(QRectF(x - 12, y - 9, 24, 18), Qt.AlignCenter, letter)
    return dim, label


class KeyDrawing(QWidget):
    """The bridge from the front and from above, with the lettered sizes."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 560)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPainterPath, QPolygonF
        from PySide6.QtCore import QPointF, QRectF, Qt
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 250, 246))
        k = min(self.width() / 360.0, self.height() / 560.0)
        p.scale(k, k)
        f = QFont()
        f.setBold(True)
        f.setPointSizeF(8.5)
        p.setFont(f)
        dim, label = _key_tools(p)
        stone, ring = QColor(225, 214, 192), QColor(176, 98, 70)
        p.setPen(QColor(60, 60, 60))
        p.drawText(QRectF(10, 2, 340, 16), Qt.AlignLeft, "From the front")
        # ground at y = 250, springing at 175, arch radius 45 (span 90), deck top at 95
        G, SP, R = 250.0, 175.0, 45.0
        xa = [60.0, 60.0 + 90 + 30]                      # two arches
        DK = 95.0
        path = QPainterPath()
        path.moveTo(20, G)
        for x in xa:
            path.lineTo(x, G)
            path.lineTo(x, SP)
            path.arcTo(QRectF(x, SP - R, 2 * R, 2 * R), 180, -180)
            path.lineTo(x + 2 * R, G)
        path.lineTo(320, G)
        path.lineTo(320, DK)
        path.lineTo(20, DK)
        path.closeSubpath()
        p.setPen(QPen(QColor(120, 110, 95), 0.8))
        p.setBrush(stone)
        p.drawPath(path)
        for x in xa:                                     # the rings
            rp = QPainterPath()
            rp.arcMoveTo(QRectF(x - 14, SP - R - 14, 2 * R + 28, 2 * R + 28), 180)
            rp.arcTo(QRectF(x - 14, SP - R - 14, 2 * R + 28, 2 * R + 28), 180, -180)
            rp.lineTo(x + 2 * R, SP)
            rp.arcTo(QRectF(x, SP - R, 2 * R, 2 * R), 0, 180)
            rp.closeSubpath()
            p.setBrush(ring)
            p.drawPath(rp)
        cx = xa[1] + R                                   # keystone on the second arch
        p.setBrush(QColor(232, 196, 150))
        p.drawRect(QRectF(cx - 6, SP - R - 20, 12, 22))
        # parapet, coping, string course, pillar
        p.setBrush(stone)
        p.drawRect(QRectF(44, DK - 34, 276, 34))
        p.setBrush(QColor(236, 230, 216))
        p.drawRect(QRectF(44, DK - 40, 276, 6))
        p.drawRect(QRectF(20, DK - 48, 24, 48))
        p.drawRect(QRectF(20, DK, 300, 7))
        # cutwater on the pier between
        px0, px1 = xa[0] + 2 * R, xa[1]
        p.drawPolygon(QPolygonF([QPointF(px0 + 2, G), QPointF(px1 - 2, G), QPointF(px1 - 2, SP + 22),
                                 QPointF((px0 + px1) / 2.0, SP + 8), QPointF(px0 + 2, SP + 22)]))
        p.setFont(f)
        dim(xa[0], G - 8, xa[0] + 2 * R, G - 8, "A", xa[0] + R, G - 18)
        dim(xa[0] + 2 * R + 14, SP, xa[0] + 2 * R + 14, SP - R, "", 0, 0)
        label(xa[0] + R, SP - 20, "B")
        p.setPen(QPen(QColor(200, 40, 40), 0.8, Qt.DashLine))
        p.drawLine(QPointF(xa[0], SP), QPointF(xa[0] + 2 * R, SP))
        dim(30, G, 30, SP, "C", 30, SP + 18)
        dim(px0, G + 10, px1, G + 10, "D", (px0 + px1) / 2.0, G + 20)
        dim(xa[0] - 8, SP + 1, xa[0] - 8 - 0.01, SP + 1, "", 0, 0)
        label(xa[0] - 9, SP - 7, "E")
        label(xa[0] + 26, SP - R + 10, "F")
        label(xa[0] + 10, SP - R + 2, "G")
        label(xa[0] + 2 * R + 6, SP + 8, "H")
        dim(cx - 6, SP - R - 26, cx + 6, SP - R - 26, "J", cx, SP - R - 36)
        label(cx + 16, SP - R - 14, "K")
        dim(20, G + 10, xa[0], G + 10, "L", 40, G + 20)
        label((px0 + px1) / 2.0, SP - 2, "N")
        dim(cx + 30, SP - R - 14, cx + 30, DK, "P", cx + 42, SP - R - 34)
        dim(300, DK, 300, DK + 7, "", 0, 0)
        label(310, DK + 14, "V")
        dim(330, DK, 330, DK - 40, "R", 340, DK - 20)
        label(32, DK - 54, "Z")
        label(32, DK - 24, "Y")
        label(250, DK - 46, "T")
        # ---- the plan
        p.setPen(QColor(60, 60, 60))
        p.drawText(QRectF(10, 290, 340, 16), Qt.AlignLeft, "From above (the plan)")
        Y0, Y1 = 330.0, 440.0                            # back face, front face
        t = 0.35

        def sk(x, y):
            return QPointF(x + ((Y0 + Y1) / 2.0 - y) * t, y)
        p.setPen(QPen(QColor(120, 110, 95), 0.8))
        p.setBrush(stone)
        p.drawPolygon(QPolygonF([sk(60, Y1), sk(300, Y1), sk(300, Y0), sk(60, Y0)]))
        p.setBrush(QColor(150, 140, 128))
        for x in (100.0, 210.0):
            p.drawPolygon(QPolygonF([sk(x, Y1 - 8), sk(x + 60, Y1 - 8), sk(x + 60, Y0 + 8), sk(x, Y0 + 8)]))
        p.setBrush(QColor(232, 224, 206))
        p.drawPolygon(QPolygonF([sk(160, Y1), sk(185, Y1 + 18), sk(210, Y1)]))
        p.setBrush(QColor(205, 196, 176))                # wing walls
        p.drawPolygon(QPolygonF([sk(60, Y1), sk(60 - 40, Y1 + 28), sk(60 - 45, Y1 + 22), sk(60 - 6, Y1 - 6)]))
        p.drawPolygon(QPolygonF([sk(300, Y1), sk(300 + 40, Y1 + 28), sk(300 + 45, Y1 + 22),
                                 sk(300 + 6, Y1 - 6)]))
        p.setBrush(QColor(236, 230, 216))
        p.drawRect(QRectF(sk(60, Y1).x(), Y1 - 2, 240, 6))
        q0, q1 = sk(70, Y1), sk(70, Y0)
        dim(q1.x() - 14, Y0, q0.x() - 14, Y1, "W", q0.x() - 4, (Y0 + Y1) / 2.0)
        p.setPen(QPen(QColor(200, 40, 40), 0.8, Qt.DashLine))
        p.drawLine(QPointF(sk(160, Y1).x(), Y1), QPointF(sk(160, Y1).x(), Y0))
        label(sk(160, Y1).x() + 14, Y0 + 14, "AD")
        label(186, Y1 + 26, "M")
        label(28, Y1 + 34, "AA")
        label(60 + 6, Y1 + 34, "AB")
        label(sk(300, Y1).x() - 20, Y1 + 12, "X")
        label(sk(300, Y1).x() - 46, Y1 + 12, "U")
        label(sk(300, Y1).x() - 70, Y1 + 12, "S")
        p.setPen(QColor(90, 90, 90))
        f.setBold(False)
        f.setPointSizeF(8.0)
        p.setFont(f)
        p.drawText(QRectF(10, 470, 340, 90), Qt.TextWordWrap,
                   "Q deck thickness and AC (the height at the far end of the wing walls) aren't drawn. "
                   "E is the depth of one ring, F the width of one brick or stone, G the joint. "
                   "The front face is at the bottom of the plan.")
        p.end()


class KeyDrawing2(QWidget):
    """An arch with its infill: the door, windows and fanlight."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 420)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPainterPath
        from PySide6.QtCore import QPointF, QRectF, Qt
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 250, 246))
        k = min(self.width() / 360.0, self.height() / 420.0)
        p.scale(k, k)
        f = QFont()
        f.setBold(True)
        f.setPointSizeF(8.5)
        p.setFont(f)
        dim, label = _key_tools(p)
        p.setPen(QColor(60, 60, 60))
        p.drawText(QRectF(10, 2, 340, 16), Qt.AlignLeft, "An arch with its infill, from the front")
        G, SP, R, X = 300.0, 160.0, 120.0, 60.0
        # the infill: the arch opening, with the door cut up from the bottom
        path = QPainterPath()
        path.moveTo(X, G)
        path.lineTo(X, SP)
        path.arcTo(QRectF(X, SP - R, 2 * R, 2 * R), 180, -180)
        path.lineTo(X + 2 * R, G)
        dx0, dx1, dh = X + 95, X + 145, G - 110
        path.lineTo(dx1, G)
        path.lineTo(dx1, dh)
        path.lineTo(dx0, dh)
        path.lineTo(dx0, G)
        path.closeSubpath()
        bd = 16.0
        fan = QPainterPath()
        fan.moveTo(X + bd, SP)
        fan.arcTo(QRectF(X + bd, SP - R + bd, 2 * R - 2 * bd, 2 * R - 2 * bd), 180, -180)
        fan.closeSubpath()
        w0 = (X + 25, G - 140, 50, 70)
        w1 = (X + 2 * R - 75, G - 140, 50, 70)
        for x_, y_, ww, hh in (w0, w1):
            path.addRect(QRectF(x_, y_, ww, hh))
        path.addPath(fan)
        path.setFillRule(Qt.OddEvenFill)
        p.setPen(QPen(QColor(120, 110, 95), 0.9))
        p.setBrush(QColor(238, 230, 212))
        p.drawPath(path)
        # the ring round it
        p.setBrush(QColor(176, 98, 70))
        rp = QPainterPath()
        rp.arcMoveTo(QRectF(X - 18, SP - R - 18, 2 * R + 36, 2 * R + 36), 180)
        rp.arcTo(QRectF(X - 18, SP - R - 18, 2 * R + 36, 2 * R + 36), 180, -180)
        rp.lineTo(X + 2 * R, SP)
        rp.arcTo(QRectF(X, SP - R, 2 * R, 2 * R), 0, 180)
        rp.closeSubpath()
        p.drawPath(rp)
        p.setPen(QPen(QColor(120, 110, 95), 0.8))
        p.drawLine(QPointF(10, G), QPointF(350, G))
        dim(dx0, dh - 8, dx1, dh - 8, "AG", (dx0 + dx1) / 2.0, dh - 18)
        dim(dx1 + 8, G, dx1 + 8, dh, "AH", dx1 + 22, (G + dh) / 2.0 + 20)
        dim(X, G - 10, dx0, G - 10, "AJ", (X + dx0) / 2.0, G - 20)
        dim(w0[0], w0[1] - 8, w0[0] + w0[2], w0[1] - 8, "AK", w0[0] + w0[2] / 2.0, w0[1] - 18)
        dim(w1[0] + w1[2] + 8, w1[1], w1[0] + w1[2] + 8, w1[1] + w1[3], "AL", w1[0] + w1[2] + 22, w1[1] + 30)
        dim(w0[0] - 8, G, w0[0] - 8, w0[1] + w0[3], "AM", w0[0] - 22, G - 20)
        dim(X + R, SP - R, X + R, SP - R + bd, "", 0, 0)
        label(X + R + 16, SP - R + 8, "AN")
        dim(X + 2 * R + 30, G, X + 2 * R + 30, SP, "AP", X + 2 * R + 44, (G + SP) / 2.0)
        # a section through the arch, to show the set back and the thickness
        p.setPen(QColor(60, 60, 60))
        p.drawText(QRectF(10, 318, 340, 16), Qt.AlignLeft, "Seen from the side, through the arch")
        Y0 = 350.0
        p.setPen(QPen(QColor(120, 110, 95), 0.8))
        p.setBrush(QColor(225, 214, 192))
        p.drawRect(QRectF(40, Y0, 280, 12))              # the barrel over
        p.setBrush(QColor(238, 230, 212))
        p.drawRect(QRectF(80, Y0 + 12, 14, 50))          # the infill
        p.drawLine(QPointF(40, Y0 + 62), QPointF(320, Y0 + 62))
        dim(40, Y0 + 70, 80, Y0 + 70, "AE", 60, Y0 + 80)
        dim(80, Y0 + 30, 94, Y0 + 30, "", 0, 0)
        label(108, Y0 + 30, "AF")
        p.setPen(QColor(90, 90, 90))
        f.setBold(False)
        p.setFont(f)
        p.drawText(QRectF(140, Y0 + 14, 210, 40), Qt.TextWordWrap, "The face of the bridge is on the left.")
        p.end()


class KeyDrawingSteel(QWidget):
    """A steel girder bridge: a girder from the side, and a section across a through girder."""
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setMinimumSize(360, 560)

    def paintEvent(self, _ev):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont, QPainterPath, QPolygonF
        from PySide6.QtCore import QPointF, QRectF, Qt
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 250, 246))
        k = min(self.width() / 360.0, self.height() / 560.0)
        p.scale(k, k)
        f = QFont()
        f.setBold(True)
        f.setPointSizeF(8.5)
        p.setFont(f)
        dim, label = _key_tools(p)
        stone, steel, web = QColor(225, 214, 192), QColor(96, 110, 126), QColor(150, 162, 176)
        p.setPen(QColor(60, 60, 60))
        p.drawText(QRectF(10, 2, 340, 16), Qt.AlignLeft, "A girder from the side")
        G, SH, GB, GT = 250.0, 170.0, 158.0, 80.0          # ground, shelf, girder bottom, girder top
        X0, X1 = 50.0, 310.0                               # girder ends
        R, TF = 30.0, 6.0
        # abutments with ballast walls
        p.setPen(QPen(QColor(120, 110, 95), 0.8))
        p.setBrush(stone)
        p.drawPolygon(QPolygonF([QPointF(10, G), QPointF(85, G), QPointF(85, SH), QPointF(44, SH),
                                 QPointF(44, 125), QPointF(10, 125)]))
        p.drawPolygon(QPolygonF([QPointF(275, G), QPointF(350, G), QPointF(350, 125), QPointF(316, 125),
                                 QPointF(316, SH), QPointF(275, SH)]))
        # bearings
        p.setBrush(QColor(70, 70, 70))
        p.drawRect(QRectF(X0 + 6, GB, 22, SH - GB))
        p.drawRect(QRectF(X1 - 28, GB, 22, SH - GB))
        # the girder: rounded top corners
        path = QPainterPath()
        path.moveTo(X0, GB)
        path.lineTo(X0, GT + R)
        path.arcTo(QRectF(X0, GT, 2 * R, 2 * R), 180, -90)
        path.lineTo(X1 - R, GT)
        path.arcTo(QRectF(X1 - 2 * R, GT, 2 * R, 2 * R), 90, -90)
        path.lineTo(X1, GB)
        path.closeSubpath()
        p.setBrush(web)
        p.drawPath(path)
        p.setBrush(steel)
        p.drawRect(QRectF(X0, GB - TF, X1 - X0, TF))
        top = QPainterPath()
        top.moveTo(X0, GB - TF)
        top.lineTo(X0, GT + R)
        top.arcTo(QRectF(X0, GT, 2 * R, 2 * R), 180, -90)
        top.lineTo(X1 - R, GT)
        top.arcTo(QRectF(X1 - 2 * R, GT, 2 * R, 2 * R), 90, -90)
        top.lineTo(X1, GB - TF)
        top.lineTo(X1 - TF, GB - TF)
        top.lineTo(X1 - TF, GT + R)
        top.arcTo(QRectF(X1 - 2 * R + TF, GT + TF, 2 * R - 2 * TF, 2 * R - 2 * TF), 0, 90)
        top.lineTo(X0 + R, GT + TF)
        top.arcTo(QRectF(X0 + TF, GT + TF, 2 * R - 2 * TF, 2 * R - 2 * TF), 90, 90)
        top.lineTo(X0 + TF, GB - TF)
        top.closeSubpath()
        p.drawPath(top)
        p.setBrush(QColor(80, 92, 106))
        sx = [X0 + 17, 110, 150, 190, 230, 270, X1 - 17]
        for x in sx:
            p.drawRect(QRectF(x - 2, GT + TF, 4, GB - TF - GT - TF))
        p.setBrush(QColor(60, 60, 60))
        for x in range(120, 262, 10):
            if all(abs(x - q) > 6 for q in sx):
                p.drawEllipse(QPointF(x, GT + TF + 5), 1.6, 1.6)
                p.drawEllipse(QPointF(x, GB - TF - 5), 1.6, 1.6)
        p.setPen(QPen(QColor(120, 110, 95), 0.8))
        p.drawLine(QPointF(0, G), QPointF(360, G))
        dim(85, G - 8, 275, G - 8, "A", 180, G - 18)
        dim(100, G, 100, SH, "C", 112, 215)
        dim(330, GB, 330, GT, "BA", 344, 120)
        dim(150, GB + 14, 190, GB + 14, "BE", 170, GB + 26)
        dim(X0, 60, X0 + R, 60, "BQ", X0 + R / 2.0, 50)
        dim(X0, SH + 26, 85, SH + 26, "BH", 68, SH + 38)
        dim(30, SH, 30, GB, "", 0, 0)
        label(22, GB - 8, "BJ")
        label(120, GT - 8, "BC")
        label(200, GT + 22, "BN")
        dim(210, GT + 30, 220, GT + 30, "", 0, 0)
        label(215, GT + 42, "BP")
        label(196, GB - 20, "BG")
        dim(20, 125, 20, G, "", 0, 0)
        # ---- the section across a through girder bridge
        p.setPen(QColor(60, 60, 60))
        p.drawText(QRectF(10, 285, 340, 16), Qt.AlignLeft, "Across a through girder bridge")
        B, T = 470.0, 340.0                                # bottom and top of the girders
        Yf, Yb = 60.0, 300.0                               # front and back girder centres
        bf, tw, tf = 40.0, 8.0, 6.0
        p.setPen(QPen(QColor(120, 110, 95), 0.8))
        for c in (Yf, Yb):
            p.setBrush(steel)
            p.drawRect(QRectF(c - bf / 2.0, T, bf, tf))
            p.drawRect(QRectF(c - bf / 2.0, B - tf, bf, tf))
            p.setBrush(web)
            p.drawRect(QRectF(c - tw / 2.0, T + tf, tw, B - T - 2 * tf))
            p.setBrush(QColor(80, 92, 106))
            p.drawRect(QRectF(c - bf / 2.0 + 2, T + tf, bf / 2.0 - tw / 2.0 - 2, B - T - 2 * tf))
            p.drawRect(QRectF(c + tw / 2.0, T + tf, bf / 2.0 - tw / 2.0 - 2, B - T - 2 * tf))
        FL = 430.0                                         # rail level
        p.setBrush(QColor(120, 132, 146))
        p.drawRect(QRectF(Yf + tw / 2.0, FL, Yb - Yf - tw, 6))
        p.drawRect(QRectF(Yf + tw / 2.0, FL + 6, Yb - Yf - tw, B - FL - 6 - 2))
        p.setPen(QPen(QColor(200, 40, 40), 0.8, Qt.DashLine))
        p.drawLine(QPointF(Yf, T - 10), QPointF(Yf, B + 10))
        dim(Yf - bf / 2.0, T - 14, Yf + bf / 2.0, T - 14, "BB", Yf, T - 24)
        dim(Yb + bf / 2.0 + 10, T, Yb + bf / 2.0 + 10, T + tf, "", 0, 0)
        label(Yb + bf / 2.0 + 22, T + 2, "BC")
        dim(Yf - tw / 2.0, B + 12, Yf + tw / 2.0, B + 12, "", 0, 0)
        label(Yf, B + 22, "BD")
        label(Yf - bf / 2.0 - 12, (T + B) / 2.0, "BF")
        dim(Yb - 40, B, Yb - 40, FL, "BK", Yb - 54, (B + FL) / 2.0)
        label(180, FL - 10, "BM")
        label(130, B - 10, "BL")
        dim(Yb + bf / 2.0 + 30, B, Yb + bf / 2.0 + 30, T, "BA", Yb + bf / 2.0 + 44, (T + B) / 2.0)
        p.setPen(QColor(90, 90, 90))
        f.setBold(False)
        f.setPointSizeF(8.0)
        p.setFont(f)
        p.drawText(QRectF(10, 500, 340, 60), Qt.TextWordWrap,
                   "The dashed line is the glue face: in two halves, each girder splits down the middle of its "
                   "web. BL is the spacing of the cross girders under the floor. Deck girders: BR, BS and BT "
                   "(girders in from the edge, railing height and post spacing). BU: box girders' flange lip. "
                   "BV: the width of the criss-cross bracing bars under the girders. Steel piers: BW leg or "
                   "column width, BX how far trestle legs splay out, BY cap beam depth, BZ bracing bay height, "
                   "CA footing height.")
        p.end()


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
        self.b_again.setToolTip("Back to step 1, to pick a new bridge. What you'd set stays until you pick "
                                "another picture.")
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


# The pictures on Start here: click one to set up that kind of bridge (it fills in a preset).
BRIDGE_PICTURES = [
    ("Brick arches", "Brick viaduct - double track, 9 m arches", 'arches'),
    ("Stone viaduct", "Stone viaduct - tall, with cutwaters", 'viaduct'),
    ("Railway arches", "Railway arches - town viaduct with workshops", 'infill'),
    ("Concrete viaduct", "Concrete viaduct - open spandrels", 'concrete'),
    ("Plate girder", "Steel - through plate girder, single track", 'plate'),
    ("Trough bridge", "Steel - trough bridge over a road", 'trough'),
    ("Box girder", "Steel - box girder bridge", 'box'),
    ("Deck girder", "Steel - deck girder bridge, 3 spans over a river", 'deck'),
    ("Warren truss", "Steel - Warren truss over a canal", 'warren'),
    ("Pratt truss", "Steel - Pratt (N) truss over a road", 'pratt'),
    ("Lattice girder", "Steel - lattice girder", 'lattice'),
    ("Bowstring", "Steel - bowstring girder, single track", 'bowstring'),
    ("Steel trestles", "Steel - trestle viaduct, 4 spans", 'trestle'),
    ("Steel columns", "Steel - overhead railway on columns, 5 spans", 'columns'),
]


def _bridge_icon(kind, w=110, h=64):
    """A little drawing of each kind of bridge, for the picture buttons."""
    from PySide6.QtGui import QPixmap, QPainter, QColor, QPen, QPainterPath
    from PySide6.QtCore import QPointF, QRectF, Qt
    pm = QPixmap(w, h)
    pm.fill(QColor(236, 243, 248))
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    G = h - 8.0
    brick, stone, steel = QColor(170, 86, 60), QColor(205, 192, 165), QColor(84, 98, 116)
    sky = QColor(236, 243, 248)
    p.setPen(QPen(QColor(110, 150, 90), 2))
    p.drawLine(QPointF(0, G + 1), QPointF(w, G + 1))
    p.setPen(Qt.NoPen)

    def arches(n, top, spring, col, fill=False):
        p.setBrush(col)
        p.drawRect(QRectF(4, top, w - 8, G - top))
        sp = (w - 8 - 8) / n
        for i in range(n):
            x0 = 8 + i * sp + sp * 0.12
            ww = sp * 0.76
            path = QPainterPath()
            path.moveTo(x0, G)
            path.lineTo(x0, spring)
            path.arcTo(QRectF(x0, spring - ww / 2.0, ww, ww), 180, -180)
            path.lineTo(x0 + ww, G)
            path.closeSubpath()
            p.setBrush(QColor(120, 70, 50) if fill else sky)
            p.drawPath(path)
            if fill:
                p.setBrush(QColor(60, 40, 30))
                p.drawRect(QRectF(x0 + ww * 0.38, G - 12, ww * 0.24, 12))
            p.setBrush(col)

    def abut(top):
        p.setBrush(stone)
        p.drawRect(QRectF(2, top, 16, G - top))
        p.drawRect(QRectF(w - 18, top, 16, G - top))

    def pen(c, t):
        p.setPen(QPen(c, t))
        p.setBrush(Qt.NoBrush)
    if kind == 'arches':
        arches(3, 20, 34, brick)
    elif kind == 'viaduct':
        arches(4, 6, 22, stone)
    elif kind == 'infill':
        arches(3, 18, 32, brick, True)
    elif kind == 'concrete':
        conc = QColor(222, 220, 212)
        p.setBrush(conc)
        p.drawRect(QRectF(4, 12, w - 8, G - 12))
        spring, rise_ = 40.0, 15.0
        for x0, ww in ((12, 40), (58, 40)):
            path = QPainterPath()
            path.moveTo(x0, G)
            path.lineTo(x0, spring)
            path.arcTo(QRectF(x0, spring - rise_, ww, 2 * rise_), 180, -180)
            path.lineTo(x0 + ww, G)
            path.closeSubpath()
            p.setBrush(sky)
            p.drawPath(path)
            sw = ww / 6.0
            for i in range(6):
                sx = x0 + i * sw
                lows = []
                for t in (sx, sx + sw):
                    u = max(-1.0, min(1.0, (t - (x0 + ww / 2.0)) / (ww / 2.0)))
                    lows.append(spring - rise_ * math.sqrt(1 - u * u))
                bot = min(lows) - 3
                if bot - 17 > 2:
                    p.drawRoundedRect(QRectF(sx + 1.2, 17, sw - 2.4, bot - 17), 1.5, 1.5)
        p.setBrush(QColor(238, 236, 230))
        for x in (4, 52, w - 10):
            p.drawRect(QRectF(x, 8, 6, G - 8))
    elif kind in ('plate', 'trough', 'box', 'columns'):
        abut(34)
        if kind == 'columns':
            p.setBrush(steel)
            for x in (40, 70):
                p.drawRect(QRectF(x - 2, 36, 4, G - 36))
        p.setBrush(steel)
        path = QPainterPath()
        path.addRoundedRect(QRectF(14, 20, w - 28, 16), 5, 5)
        p.drawPath(path)
        if kind in ('plate', 'columns', 'trough'):
            pen(QColor(150, 165, 182), 1)
            for x in range(24, w - 22, 9):
                p.drawLine(QPointF(x, 22), QPointF(x, 34))
        if kind == 'trough':
            pen(QColor(60, 70, 84), 1)
            for x in range(18, w - 16, 5):
                p.drawLine(QPointF(x, 36), QPointF(x + 2, 40))
    elif kind in ('deck', 'trestle'):
        abut(30 if kind == 'deck' else 16)
        p.setBrush(steel)
        top = 30 if kind == 'deck' else 16
        p.drawRect(QRectF(14, top - 2, w - 28, 8))
        pen(steel, 1)
        p.drawLine(QPointF(14, top - 9), QPointF(w - 14, top - 9))
        for x in range(16, w - 12, 8):
            p.drawLine(QPointF(x, top - 9), QPointF(x, top - 2))
        if kind == 'trestle':
            for xc in (42, 68):
                pen(steel, 2)
                p.drawLine(QPointF(xc - 3, top + 6), QPointF(xc - 8, G))
                p.drawLine(QPointF(xc + 3, top + 6), QPointF(xc + 8, G))
                pen(steel, 1)
                for yy in (top + 18, top + 30):
                    p.drawLine(QPointF(xc - 7, yy), QPointF(xc + 7, yy))
                p.drawLine(QPointF(xc - 4, top + 6), QPointF(xc + 7, G - 4))
                p.drawLine(QPointF(xc + 4, top + 6), QPointF(xc - 7, G - 4))
        else:
            pen(steel, 1)
            for x in (40, 70):
                p.setBrush(stone)
                p.setPen(Qt.NoPen)
                p.drawRect(QRectF(x - 3, top + 6, 6, G - top - 6))
    else:                                                  # trusses
        abut(38)
        x0, x1, zb, zt = 14.0, w - 14.0, 38.0, 12.0
        pen(steel, 2)
        p.drawLine(QPointF(x0, zb), QPointF(x1, zb))
        n = 6
        pp = (x1 - x0) / n
        if kind in ('warren', 'pratt'):
            if kind == 'warren':
                tops = [x0 + pp * (i + 0.5) for i in range(n)]
                p.drawLine(QPointF(tops[0], zt), QPointF(tops[-1], zt))
                pen(steel, 1.5)
                for i, xt in enumerate(tops):
                    p.drawLine(QPointF(x0 + pp * i, zb), QPointF(xt, zt))
                    p.drawLine(QPointF(xt, zt), QPointF(x0 + pp * (i + 1), zb))
            else:
                p.drawLine(QPointF(x0 + pp, zt), QPointF(x1 - pp, zt))
                p.drawLine(QPointF(x0, zb), QPointF(x0 + pp, zt))
                p.drawLine(QPointF(x1, zb), QPointF(x1 - pp, zt))
                pen(steel, 1.5)
                for i in range(1, n):
                    p.drawLine(QPointF(x0 + pp * i, zb), QPointF(x0 + pp * i, zt))
                for i in range(1, n - 1):
                    xa = x0 + pp * i
                    if i < n / 2:
                        p.drawLine(QPointF(xa, zt), QPointF(xa + pp, zb))
                    else:
                        p.drawLine(QPointF(xa + pp, zt), QPointF(xa, zb))
        elif kind == 'lattice':
            zt = 20.0
            p.drawLine(QPointF(x0, zt), QPointF(x1, zt))
            p.drawLine(QPointF(x0, zt), QPointF(x0, zb))
            p.drawLine(QPointF(x1, zt), QPointF(x1, zb))
            pen(steel, 1)
            hh = zb - zt
            k = -hh
            while k < x1 - x0:
                for a_, b_ in (((x0 + k, zb), (x0 + k + hh, zt)), ((x0 + k, zt), (x0 + k + hh, zb))):
                    ax, az = a_
                    bx, bz = b_
                    if bx < x0 or ax > x1:
                        continue
                    if ax < x0:
                        az += (bz - az) * (x0 - ax) / (bx - ax)
                        ax = x0
                    if bx > x1:
                        bz = az + (bz - az) * (x1 - ax) / (bx - ax)
                        bx = x1
                    p.drawLine(QPointF(ax, az), QPointF(bx, bz))
                k += 7.0
        else:                                              # bowstring
            path = QPainterPath()
            path.moveTo(x0, zb - 4)
            path.quadTo(QPointF((x0 + x1) / 2.0, 2.0 - 10.0), QPointF(x1, zb - 4))
            p.drawPath(path)

            def ztop(x):
                u = (x - x0) / (x1 - x0)
                return zb - 4 - (zb - 4 - 7.0) * (1.0 - (2.0 * u - 1.0) ** 2)
            pen(steel, 1)
            for i in range(1, n):
                x = x0 + pp * i
                p.drawLine(QPointF(x, zb), QPointF(x, ztop(x)))
            for i in range(n):
                xa, xb_ = x0 + pp * i, x0 + pp * (i + 1)
                p.drawLine(QPointF(xa, zb), QPointF(xb_, ztop(xb_)))
                p.drawLine(QPointF(xa, ztop(xa)), QPointF(xb_, zb))
    p.end()
    return pm


class BridgePicker(QWidget):
    """Picture buttons: click the bridge you want."""
    def __init__(self, on_pick, parent=None, size=(110, 64), across=4):
        super().__init__(parent)
        from PySide6.QtWidgets import QGridLayout, QToolButton
        from PySide6.QtCore import QSize, Qt
        from PySide6.QtGui import QIcon
        g = QGridLayout(self)
        g.setContentsMargins(0, 0, 0, 0)
        g.setSpacing(4)
        self.buttons = []
        for i, (lab, preset, kind) in enumerate(BRIDGE_PICTURES):
            b = QToolButton()
            try:
                b.setIcon(QIcon(_bridge_icon(kind)))
                b.setIconSize(QSize(*size))
            except Exception as e:
                print("Bridge picture not drawn: %s" % e)
            b.setText(lab)
            b.setToolButtonStyle(Qt.ToolButtonTextUnderIcon)
            b.setCheckable(True)
            b.setAutoExclusive(True)
            b.setToolTip("Set up a %s - you can change everything afterwards." % lab.lower())
            b.setStyleSheet("QToolButton { padding: 2px; } QToolButton:checked { background-color: #c8e6c9; "
                            "border: 2px solid #2e7d32; border-radius: 4px; }")
            b.clicked.connect(lambda *_a, pr=preset: on_pick(pr))
            b.preset = preset
            g.addWidget(b, i // across, i % across)
            self.buttons.append(b)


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


def climb_words(L_, v, u=1.0):
    """How steep a gradient is: (words, True when it's wrong)."""
    if not v.get('grad'):
        return "", False
    lo = max(_f(v, 'h_start'), 0.0)
    up = L_.Zd - lo
    f = "%.1f mm" if u > 1.0 else "%.0f mm"
    if up <= 1.0:
        return ("\u26a0 The finish has to be higher than the start. For a bridge that goes down, swap the two heights "
                "and tick 'Start from the other end of the line' (Place & print page)."), True
    return "It climbs %s over %s: 1 in %.0f.%s" % (f % (up / u), f % (L_.L / u), L_.L / up,
                                                    " That's steep for model trains - 1 in 40 or gentler is safer."
                                                    if L_.L / up < 30.0 else ""), False


class BridgeDialog(QDialog):
    def __init__(self, cur, viewport, tool):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self.user_presets = load_presets()
        self._busy = False
        lay = QVBoxLayout(self)
        # how to use it, and what the last build did - only shown when Info is pressed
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

        # Simple or Expert: the same bridge either way
        from PySide6.QtWidgets import QButtonGroup
        mrow = QHBoxLayout()
        self.b_simple, self.b_expert = QPushButton("Simple"), QPushButton("Expert")
        self.b_simple.setToolTip("One page: pick a bridge, say how long and how high, and make it.")
        self.b_expert.setToolTip("Every setting, to add and change things. The bridge you've set up in Simple carries "
                                 "over.")
        g_ = QButtonGroup(self)
        g_.setExclusive(True)
        for b_ in (self.b_simple, self.b_expert):
            b_.setCheckable(True)
            b_.setMinimumWidth(110)
            b_.setStyleSheet("QPushButton { padding: 5px 14px; } QPushButton:checked { background-color: #7a1426; "
                             "color: #f3d98b; font-weight: bold; border: 1px solid #5d0f1d; border-radius: 4px; }")
            g_.addButton(b_)
            mrow.addWidget(b_)
        self.lbl_mode = QLabel("")
        self.lbl_mode.setStyleSheet("color: gray;")
        mrow.addWidget(self.lbl_mode, 1)
        lay.addLayout(mrow)
        row = QHBoxLayout()
        lay.addLayout(row, 1)
        self.preview = BridgePreview()
        self.left = QTabWidget()
        self.left.addTab(self.preview, "Preview")
        from PySide6.QtWidgets import QScrollArea
        for w_, t_ in ((KeyDrawing(), "Key (A - AD)"), (KeyDrawing2(), "Key (infill)"),
                       (KeyDrawingSteel(), "Key (steel)")):
            sc_ = QScrollArea()
            sc_.setWidgetResizable(True)
            sc_.setWidget(w_)
            self.left.addTab(sc_, t_)
        self.left.setTabToolTip(1, "What each lettered size is.")
        self.left.setTabToolTip(2, "The lettered sizes of the arch infill.")
        self.left.setTabToolTip(3, "The lettered sizes of the steel girders (BA - BU).")
        row.addWidget(self.left, 1)
        self.tabs = TwoRowTabs(2)              # the pages' tabs on two rows, so they all show
        row.addWidget(self.tabs, 1)
        self.simple = QScrollArea()
        self.simple.setWidgetResizable(True)
        row.addWidget(self.simple, 1)
        self.sp = {}
        self.page_of = {}
        self.page_start = QWidget()
        self.tabs.addTab(self.page_start, "Start here")

        self.tab_idx = {}
        self.mm_keys = {}            # the size boxes in mm: key -> (lowest, highest, decimals) in real mm
        self._unit = 1.0             # what one mm in the boxes is in real mm (the model scale, typing model mm)

        def page(title):
            w = QWidget()
            fl = QFormLayout(w)
            self.tabs.addTab(w, title)
            self.tab_idx[title] = self.tabs.count() - 1
            return fl

        def sf(keys):
            by = {f[0]: f for f in STEEL_FIELDS}
            return [by[k] for k in keys]

        def spins(fl, fields):
            for key, label, lo, hi, dec, tip, unit in fields:
                s = AutoSpin()
                s.setDecimals(dec)
                s.setRange(lo, hi)
                s.setKeyboardTracking(True)
                s.setSuffix(unit)
                lab = QLabel(label)
                s.setToolTip(tip)
                lab.setToolTip(tip)
                fl.addRow(lab, s)
                self.sp[key] = (s, lab)
                self.page_of[key] = self.tabs.count() - 1
                if unit == MM:
                    self.mm_keys[key] = (lo, hi, dec)
                s.valueChanged.connect(self.changed)

        def combo(fl, label, items, tip):
            c = QComboBox()
            for lab, k in items:
                c.addItem(lab, k)
            c.setToolTip(tip)
            lb = QLabel(label)
            lb.setToolTip(tip)
            fl.addRow(lb, c)
            c.currentIndexChanged.connect(self.changed)
            return c

        def check(fl, text, tip):
            c = QCheckBox(text)
            c.setToolTip(tip)
            fl.addRow(c)
            c.toggled.connect(self.changed)
            return c

        def intspin(fl, label, lo, hi, tip):
            s = QSpinBox()
            s.setRange(lo, hi)
            s.setToolTip(tip)
            lb = QLabel(label)
            lb.setToolTip(tip)
            fl.addRow(lb, s)
            s.valueChanged.connect(self.changed)
            return s

        def note(fl, text):
            n_ = QLabel(text)
            n_.setWordWrap(True)
            n_.setStyleSheet("color: gray;")
            fl.addRow(n_)
            return n_

        # ---- Arch
        fa = page("Arch")
        self.cb_shape = combo(fa, "Arch shape", SHAPES, EDDY_TIPS['Arch shape'])
        self.cb_ring = combo(fa, "Ring", RING_STYLES, EDDY_TIPS['Ring'])
        self.sp_rings = intspin(fa, "Rings of bricks", 1, 8, EDDY_TIPS['Rings of bricks'])
        spins(fa, ARCH_FIELDS)
        self.ck_key = check(fa, "Keystone", EDDY_TIPS['Keystone'])
        self.ck_inwall = check(fa, "Rings built into the face walls", EDDY_TIPS['Rings built into the face walls'])
        self.ck_lining = check(fa, "Arch lining (printed flat, bent in)", EDDY_TIPS['Arch lining'])
        spins(fa, LINING_FIELDS)
        note(fa, "Sizes are real-world mm - Scale Studio takes the finished bridge down to your model scale.")
        # ---- Steel girders
        fs_ = page("Steel girders")
        self.cb_steel = combo(fs_, "Steel type", STEEL_TYPES, EDDY_TIPS['Steel type'])
        self.cb_ends = combo(fs_, "Girder ends", GIRDER_ENDS, EDDY_TIPS['Girder ends'])
        self.ck_ghalves = check(fs_, "Girders in two halves (each flat on its glue face)",
                                EDDY_TIPS['Girders in two halves'])
        spins(fs_, sf(('gird_d', 'gird_bf', 'gird_tf', 'gird_tw', 'end_r', 'box_lip')))
        spins(fs_, sf(('tr_chord', 'tr_web', 'tr_panel', 'bow_end')))
        spins(fs_, sf(('stiff_sp', 'stiff_out', 'stiff_t')))
        self.ck_rivets = check(fs_, "Rivets", EDDY_TIPS['Rivets'])
        spins(fs_, sf(('rivet_d', 'rivet_sp')))
        # ---- Floor & supports
        fs2 = page("Floor & supports")
        spins(fs2, sf(('seat', 'bear_h')))
        note(fs2, "The bearings are joined to the abutment tops (and pier tops or cap beams) they sit on, "
                  "so they print with them.")
        spins(fs2, sf(('floor_d', 'xg_sp', 'plate_t')))
        self.ck_brace = check(fs2, "Criss-cross bracing underneath", EDDY_TIPS['Bracing'])
        spins(fs2, sf(('brace_w',)))
        spins(fs2, sf(('gird_in', 'rail_h', 'rail_post')))
        self.lbl_steel = note(fs2, "")
        # ---- Spans & piers
        fp = page("Spans & piers")
        self.cb_kind = combo(fp, "Bridge type", BRIDGE_KINDS, EDDY_TIPS['Bridge type'])
        self.sp_arches = intspin(fp, "Arches", 1, 60, EDDY_TIPS['Arches'])
        self.lbl_arches = fp.labelForField(self.sp_arches)
        spins(fp, PIER_FIELDS[:4])
        self.ck_grad = check(fp, "Gradient - the deck climbs from the start to the finish",
                             "The bridge starts low at the start end and climbs in a straight line to its full "
                             "height at the finish, the piers getting taller span by span - like an approach viaduct "
                             "coming up from the ground. Arches each stay level, stepping up one by one, with the "
                             "infill and its doors and windows level too.")
        self.cb_gend = combo(fp, "At the low end", GRAD_ENDS,
                             "Arches on a gradient: carry the arches all the way down, the low ones sinking into "
                             "the ground (only their tops showing), or make the low end a solid sloping wall.")
        self.cb_lowfill = combo(fp, "Arches too low for a door", LOW_FILLS,
                                "With infill (workshops): an arch with room for the door gets the unit; one too low "
                                "is bricked up or left open.")
        spins(fp, [('h_start', "CG  Deck top at the start (low end)", 0.0, 100000.0, 0,
                    "Gradient: how high the top of the bridge (the deck, or rail level) is at the start end - "
                    "it can be right down near the ground. On arches the start end is then a solid sloping "
                    "wall, made as long as it needs to be for the first arch to clear the ground.", MM)])
        self.sp_fin = QDoubleSpinBox()
        self.sp_fin.setDecimals(0)
        self.sp_fin.setRange(0.0, 2000000.0)
        self.sp_fin.setSuffix(MM)
        self.sp_fin.setKeyboardTracking(False)
        self.sp_fin.setToolTip("Gradient: how high the top of the bridge (the deck, or rail level) is at the finish "
                               "end. It goes with C (height to the springing): change either and the other follows.")
        self.lbl_fin = QLabel("Deck top at the finish (high end)")
        self.lbl_fin.setToolTip(self.sp_fin.toolTip())
        fp.addRow(self.lbl_fin, self.sp_fin)
        self.sp_fin.valueChanged.connect(lambda val: self.deck_typed(val * self._unit))
        self.lbl_climb = note(fp, "")
        self.ck_cut = check(fp, "Cutwaters on the piers", EDDY_TIPS['Cutwaters on the piers'])
        spins(fp, PIER_FIELDS[4:])
        self.ck_curve = check(fp, "Curved - the bridge follows a curve",
                              "Bends the bridge round a curve in plan. It turns at each pier - each span straight, "
                              "the piers wedge-shaped, as real curved viaducts are - or in more straight sections "
                              "per arch for a smoother curve. Every long piece is cut where it turns, so each part "
                              "lies flat for printing and takes its walling from Brick & Block Studio. (Arch "
                              "bridges; no skew on a curve.)")
        self.cb_curve_style = combo(fp, "Round a curve it's", CURVE_STYLES,
                                    "For a curved line you've selected, or the radius here. True curve: every piece "
                                    "is bent smoothly all the way round, with no joins or folds showing. Straight "
                                    "between the piers: each span is straight and it turns at the piers, as many real "
                                    "viaducts were built - use this one to brick the walls with Brick & Block Studio.")
        self.cb_curve_dir = combo(fp, "Curves to the", CURVE_DIRS, "Which way it curves, looking along it from the "
                                                                    "start (the end at your line's first point).")
        spins(fp, CURVE_FIELDS)
        self.lbl_len = note(fp, "")
        # ---- Steel piers (only for steel bridges)
        fsp = page("Steel piers")
        self.cb_piers = combo(fsp, "Piers (steel bridges)", PIER_KINDS, EDDY_TIPS['Piers'])
        self.ck_pbrace = check(fsp, "Bracing between the legs", EDDY_TIPS['Bracing between the legs'])
        self.cb_pframes = combo(fsp, "Pier frames", PIER_FRAMES,
                                "Full thickness: each frame (a trestle end or a pair of columns) is one piece, its "
                                "braces as thick as the legs, so it prints flat whichever way up. Slim braces: "
                                "each frame in two halves split down the middle - each half flat on its glue face "
                                "with the slim braces on that face. Glue them together and the braces sit in the "
                                "middle, as thin as CB.")
        spins(fsp, [('brace_t', "CB  Slim brace thickness", 4.0, 2000.0, 0,
                    "Slim braces: how thick the braces are once the two halves are glued together.", MM)])
        spins(fsp, sf(('leg_w', 'batter', 'cap_d', 'tr_bay', 'foot_h')))
        # ---- Open spandrels & pilasters (only for arches)
        fop = page("Spandrels & pilasters")
        self.ck_spand = check(fop, "Open spandrels (a row of small arches over each arch)",
                              "Instead of solid walls over the arches, a row of small arched openings between the "
                              "arch ring and the deck, right through the bridge - like the big concrete viaducts. "
                              "Their bottoms follow the curve of the arch; there's no room for them near the top "
                              "of the arch, so they're left out there.")
        spins(fop, SPANDREL_FIELDS)
        self.ck_pila = check(fop, "Pilasters up the faces over the piers",
                             "Tall flat columns standing out from the faces over each pier, from the ground up past "
                             "the parapet, each with a cap - like the big concrete viaducts.")
        self.ck_pila_ends = check(fop, "Pilasters at the ends too", "A pilaster at each end of the bridge as well.")
        spins(fop, PILASTER_FIELDS)
        # ---- Deck & parapets
        fd = page("Deck & parapets")
        spins(fd, DECK_FIELDS[:7])
        self.ck_string = check(fd, "String course along the faces", EDDY_TIPS['String course along the faces'])
        spins(fd, DECK_FIELDS[7:9])
        self.ck_pil = check(fd, "Pillars at the parapet ends", EDDY_TIPS['Pillars at the parapet ends'])
        self.ck_parone = check(fd, "Parapets in two halves (brick both sides)",
                               EDDY_TIPS['Parapets in two halves'])
        self.cb_cope = combo(fd, "Coping", COPE_STYLES, EDDY_TIPS['Coping'])
        spins(fd, [('cope_len', "Coping stone length", 0.0, 10000.0, 0, EDDY_TIPS['Coping stone length'], MM)])
        self.ck_caps = check(fd, "Caps on the pillars", EDDY_TIPS['Caps on the pillars'])
        spins(fd, DECK_FIELDS[9:])
        # ---- Refuges
        fr = page("Refuges")
        note(fr, "Little bays standing out from the parapets over the piers, where the track gangs stood clear when "
                 "a train came past.")
        self.ck_refuge = check(fr, "Put refuges in the parapets", "Leaves a gap in the parapet over a pier and puts a "
                               "bay there to stand in. Each one is a piece of its own with a flat back, so it prints "
                               "lying on its back and glues to the face of the bridge.")
        self.cb_ref_side = combo(fr, "On", REF_SIDES, "Which side of the bridge they're on.")
        spins(fr, REFUGE_FIELDS[:1])
        self.cb_ref_shape = combo(fr, "Shape from above", REF_SHAPES, "The shape of the bay, looking down on it.")
        self.cb_ref_sup = combo(fr, "Held up by", REF_SUPS, "Corbels: courses stepping out from the wall. A leg: the "
                                "same, on a strip of wall up from the ground (where there's room between the arch "
                                "rings). Iron: a plate on two brackets with a railing round it.")
        spins(fr, REFUGE_FIELDS[1:])
        self.lbl_refuge = note(fr, "")
        # ---- Ends & wing walls
        fe = page("Ends & wing walls")
        self.cb_end_s = combo(fe, "Start end", END_KINDS,
                              "An abutment: the solid end the bridge stands on (L long). A half pier: the bridge "
                              "stops halfway across a pier - no abutment, end wall, wing walls or parapet pillar "
                              "there - so it fits a line that leaves out the abutments, or another section can be "
                              "joined on seamlessly (its other half pier).")
        self.cb_end_f = combo(fe, "Finish end", END_KINDS,
                              "The same for the finish end (the end at your line's last point).")
        self.ck_ends = check(fe, "End walls (close the ends)", EDDY_TIPS['End walls (close the ends)'])
        self.cb_wing = combo(fe, "Wing walls", WINGS, EDDY_TIPS['Wing walls'])
        self.ck_halves = check(fe, "Wing walls in two halves (brick both sides)",
                               EDDY_TIPS['Wing walls in two halves'])
        self.ck_wcope = check(fe, "Coping on the wing walls", EDDY_TIPS['Coping on the wing walls'])
        spins(fe, END_FIELDS)
        note(fe, "The wing walls slope from deck level down to AC at their far end. In two halves, each half "
                 "is a flat piece to brick on its own face - then glue the halves back to back.")
        # ---- Arch infill
        fi = page("Arch infill")
        self.ed_fill = QLineEdit()
        self.ed_fill.setPlaceholderText("e.g. all   or   1, 3, 5   or   2-4   (empty = none)")
        self.ed_fill.setToolTip(EDDY_TIPS['Arches to fill'])
        lb_ = QLabel("Arches to fill")
        lb_.setToolTip(EDDY_TIPS['Arches to fill'])
        fi.addRow(lb_, self.ed_fill)
        self.ed_fill.textChanged.connect(self.changed)
        self.cb_side = combo(fi, "Fill on the", FILL_SIDES, EDDY_TIPS['Fill on the'])
        self.cb_front = QComboBox()
        self.cb_front.addItem("-- pick one to fill in the boxes --", None)
        for lab, d in FRONTS:
            self.cb_front.addItem(lab, lab)
        self.cb_front.setToolTip(EDDY_TIPS['Quick front'])
        lq = QLabel("Quick front")
        lq.setToolTip(EDDY_TIPS['Quick front'])
        fi.addRow(lq, self.cb_front)
        self.cb_front.currentIndexChanged.connect(self.quick_front)
        spins(fi, INFILL_FIELDS[:2])
        self.cb_door = combo(fi, "Door", DOOR_POS, EDDY_TIPS['Door'])
        spins(fi, INFILL_FIELDS[2:5])
        self.sp_win = intspin(fi, "Windows each side of the door", 0, 6, EDDY_TIPS['Windows each side of the door'])
        spins(fi, INFILL_FIELDS[5:8])
        self.ck_fan = check(fi, "Fanlight in the arch", EDDY_TIPS['Fanlight in the arch'])
        spins(fi, INFILL_FIELDS[8:])
        self.lbl_fill = note(fi, "")
        # ---- Place & print
        fz = page("Place & print")
        note(fz, "Select a line along the middle of the bridge, from one end to the other, and it's built "
                 "along it. With nothing selected it's built at the middle of the model.")
        self.cb_line = combo(fz, "Line is at", LINE_AT, EDDY_TIPS['Line is at'])
        self.ck_rev = check(fz, "Start from the other end of the line",
                            "The bridge starts at one end of your line (where the gradient starts low). Tick "
                            "this if it came out the wrong way round.")
        self.cb_units = combo(fz, "Sizes typed in", UNIT_MODES,
                              "Real-world mm: every size box is the full-size bridge. Model mm: every size box is "
                              "the size in your model, at the model scale below - handy when you've measured the "
                              "gap on your layout. Either way the bridge is BUILT full size in IngeTrazo and "
                              "Scale Studio scales it down when you print.")
        self.cb_scale = combo(fz, "Model scale", MODEL_SCALES,
                              "Your model's scale - used for typing sizes in model mm and for the model sizes "
                              "shown. Use the same scale in Scale Studio when you print.")
        spins(fz, [('custom_scale', "Custom scale   1 :", 1.0, 5000.0, 1,
                    "Your own scale, as 1 : this number (e.g. 80 for 1:80).", "")])
        self.ck_splitlong = check(fz, "Cut long pieces to fit the print bed (steel, and true curves)",
                                  "Girders, truss sides, floors, bracing and railings longer than your print bed "
                                  "are cut into parts that fit (trusses at a joint where they can be). The parts "
                                  "are named 'part 1 of 3' and so on - glue them end to end. On an arch bridge made in "
                                  "a true curve, the roadway, walls and parapets are cut over the piers.")
        spins(fz, [('bed_len', "Print bed length", 20.0, 2000.0, 0,
                    "How long a piece your print bed takes, in mm on the bed (the model size). The longest way "
                    "across the bed - corner to corner works too.", " mm on the bed")])
        self.ck_sections = check(fz, "Print it in whole sections (cut through the middle of the piers)",
                                 EDDY_TIPS['Print it in whole sections'])
        spins(fz, [('sec_arches', "Arches in each section", 0.0, 50.0, 0,
                    "How many arches go in each section. 0 = as many as fit your print bed (Print bed length).",
                    "")])
        self.lbl_units = note(fz, "")
        self.lbl_units.setStyleSheet("QLabel { background-color: #fff3cd; color: #7a4a00; border: 2px solid #e0a800; border-radius: 5px; padding: 6px; font-weight: bold; }")
        for w_ in (self.cb_units, self.cb_scale):
            w_.currentIndexChanged.connect(lambda *_a: self.apply_units(True))
        self.sp['custom_scale'][0].valueChanged.connect(lambda *_a: self.apply_units(True))
        self.ck_fit = check(fz, "Make it as long as the line (works out the span)",
                            EDDY_TIPS['Make it as long as the line'])
        spins(fz, PRINT_FIELDS)
        self.ck_split = check(fz, "Split each barrel at the crown", EDDY_TIPS['Split each barrel at the crown'])
        self.ck_paint = check(fz, "Paint the pieces (stone, brick, infill)", EDDY_TIPS['Paint the pieces'])
        note(fz, PRINT_NOTE + " The arch rings print flat, joints up; the barrels standing on their end.")

        # ---- presets
        prow = QHBoxLayout()
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        prow.addWidget(self.cb_preset, 1)
        b_up = QPushButton("▲")
        b_up.setToolTip("Moves the preset you have open up the list, so you can put your presets in your own order.")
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
        prow.setContentsMargins(0, 0, 0, 0)
        lay.addWidget(self.preset_bar)
        brow = QHBoxLayout()
        self.b_build = QPushButton("Build the bridge")
        self.b_build.setDefault(True)
        self.b_infill = QPushButton("Add infill only")
        b_close = QPushButton("Close")
        self.cb_lasttab = QCheckBox("Open at the last page used")
        self.cb_lasttab.setToolTip("Ticked, the window opens at the page you had open last time.")
        st = _ui_settings()
        self.cb_lasttab.setChecked(bool(st.get('remember_tab', True)))
        if self.cb_lasttab.isChecked():
            try:
                self.tabs.setCurrentIndex(int(st.get('tab', 0)))
            except Exception:
                pass
        self.tabs.currentChanged.connect(lambda i: _ui_settings_save(tab=int(i)))
        # Start here has its own preset list (step 1), so the bar at the bottom is only on the other pages
        self.tabs.currentChanged.connect(lambda i: self.preset_bar.setVisible(int(i) != 0 and getattr(self, '_mode', '') != 'simple'))
        self.preset_bar.setVisible(self.tabs.currentIndex() != 0)
        self.cb_lasttab.toggled.connect(lambda on: _ui_settings_save(remember_tab=bool(on)))
        brow.addWidget(self.b_build)
        brow.addWidget(self.b_infill)
        self.b_showhide = QPushButton("Show / hide...")
        brow.addWidget(self.b_showhide)
        brow.addStretch(1)
        self.b_info = QPushButton("Info")
        self.b_info.setCheckable(True)
        self.b_info.setChecked(False)
        self.b_info.setToolTip("Shows how to use it, and what the last bridge you built came out like.")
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
        self.b_build.clicked.connect(lambda: self.tool.build(self))
        self.b_infill.clicked.connect(lambda: self.tool.infill_only(self))
        self.b_showhide.clicked.connect(self.open_show_hide)
        b_close.clicked.connect(self.close)
        self.refresh_presets()
        self.set_values(cur)
        self._sel_names = None
        self._lit = []
        try:
            from PySide6.QtCore import QTimer
            self._sel_timer = QTimer(self)
            self._sel_timer.timeout.connect(self.watch_selection)
            self._sel_timer.start(400)
        except Exception:
            pass
        last = _ui_settings().get('last_preset')
        if last and last in self.preset_order():
            self.refresh_presets(select=last)
        self.make_start_here()
        self.make_simple()
        mode = _ui_settings().get('mode') or 'expert'
        self.b_simple.toggled.connect(lambda on: self.set_mode('simple' if on else 'expert'))
        (self.b_simple if mode == 'simple' else self.b_expert).setChecked(True)
        self.set_mode(mode, save=False)

    # ---- Simple ----
    def make_simple(self):
        """Version 1.47: the whole bridge from one page. It fills in the same boxes as the Expert pages, so
        you can switch to them at any time and carry on."""
        from PySide6.QtWidgets import QFrame
        self._sm_busy = True
        self._sm_span = None                 # the span the picture came with, for working out how many arches
        self._sm_abut = None
        w = QWidget()
        fl = QFormLayout(w)
        fl.setVerticalSpacing(8)
        self.simple.setWidget(w)
        self.simple.setFrameShape(QFrame.NoFrame)
        self.simple.setMinimumWidth(545)

        def head(t):
            q = QLabel("<b>%s</b>" % t)
            fl.addRow(q)

        def mm(tip):
            b_ = QDoubleSpinBox()
            b_.setDecimals(1)
            b_.setRange(0.0, 100000.0)
            b_.setSuffix(" mm on your layout")
            b_.setKeyboardTracking(False)
            b_.setToolTip(tip)
            b_.valueChanged.connect(self.simple_changed)
            return b_

        def pick(items, tip):
            c = QComboBox()
            for lab, d in items:
                c.addItem(lab, d)
            c.setToolTip(tip)
            return c
        head("1  Pick a bridge")
        self.sm_picker = BridgePicker(self.simple_pick, size=(84, 49), across=5)
        fl.addRow(self.sm_picker)
        head("2  Your model")
        self.sm_scale = pick([q for q in MODEL_SCALES if q[1] > 0], "The scale of your layout.")
        fl.addRow("Your scale", self.sm_scale)
        self.sm_len = mm("The whole bridge from end to end, measured on your layout.")
        fl.addRow("How long", self.sm_len)
        self.sm_line = QLabel("")
        self.sm_line.setWordWrap(True)
        fl.addRow(self.sm_line)
        self.sm_n = QSpinBox()
        self.sm_n.setRange(0, 60)
        self.sm_n.setSpecialValueText("Work it out for me")
        self.sm_n.setToolTip("How many arches (or girder spans). Left alone, it's worked out to look right for the "
                             "length.")
        self.lbl_sm_n = QLabel("How many arches")
        fl.addRow(self.lbl_sm_n, self.sm_n)
        self.sm_w = pick([("As it comes", 0.0), ("Single track", 1.0), ("Double track", 2.0)], "How wide the bridge is.")
        fl.addRow("How wide", self.sm_w)
        head("3  How high")
        self.sm_cross = pick(CROSSINGS[:-1], "What the bridge goes over - it sets the height for you.")
        self.sm_cross.setItemText(0, "-- pick, or type the height below --")
        self.lbl_sm_cross = QLabel("It goes over")
        fl.addRow(self.lbl_sm_cross, self.sm_cross)
        self.sm_head = mm("The clear height underneath, from the ground to the underside of the arch or girders.")
        self.lbl_sm_head = QLabel("Clear height under it")
        fl.addRow(self.lbl_sm_head, self.sm_head)
        self.sm_grad = QCheckBox("It's on a slope")
        self.sm_grad.setToolTip("The track climbs from one end of the bridge to the other.")
        fl.addRow(self.sm_grad)
        self.sm_h0 = mm("From the ground up to the track at the end where your line starts (the low end).")
        self.lbl_sm_h0 = QLabel("Track height at the start")
        fl.addRow(self.lbl_sm_h0, self.sm_h0)
        self.sm_h1 = mm("From the ground up to the track at the other end (the high end).")
        self.lbl_sm_h1 = QLabel("Track height at the finish")
        fl.addRow(self.lbl_sm_h1, self.sm_h1)
        self.sm_words = QLabel("")
        self.sm_words.setWordWrap(True)
        fl.addRow(self.sm_words)
        self.sm_make = QPushButton("Make it")
        self.sm_make.setMinimumHeight(44)
        self.sm_make.setStyleSheet("QPushButton { background-color: #2e7d32; color: white; font-weight: bold; font-size: "
                                   "16px; border-radius: 5px; } QPushButton:hover { background-color: #388e3c; }")
        self.sm_make.setToolTip("Builds the bridge along your line, or at the middle of the model.")
        self.sm_make.clicked.connect(lambda: self.tool.build(self))
        fl.addRow(self.sm_make)
        self.sm_done = QLabel("")
        self.sm_done.setWordWrap(True)
        fl.addRow(self.sm_done)
        self.sm_scale.currentIndexChanged.connect(self.simple_scale)
        self.sm_n.valueChanged.connect(self.simple_changed)
        self.sm_w.currentIndexChanged.connect(self.simple_changed)
        self.sm_grad.toggled.connect(self.simple_slope)
        self.sm_cross.currentIndexChanged.connect(self.simple_cross)
        self._sm_busy = False
        self._sm_run = None
        try:
            from PySide6.QtCore import QTimer
            self._sm_timer = QTimer(self)
            self._sm_timer.timeout.connect(self.simple_line)
            self._sm_timer.start(600)
        except Exception:
            pass

    def set_mode(self, mode, save=True):
        easy = mode == 'simple'
        self._mode = mode
        if save:
            _ui_settings_save(mode=mode)
        self.simple.setVisible(easy)
        self.tabs.setVisible(not easy)
        self.preset_bar.setVisible(not easy and self.tabs.currentIndex() != 0)
        for w_ in (self.b_build, self.b_infill, self.b_showhide, self.cb_lasttab):
            w_.setVisible(not easy)
        for i in (1, 2, 3):
            try:
                self.left.setTabVisible(i, not easy)
            except Exception:
                pass
        self.lbl_mode.setText("  A few choices and it's done. Expert has everything else." if easy else
                              "  Every setting. Simple is the quick way.")
        self.b_build.setDefault(not easy)
        if easy:
            self.left.setCurrentIndex(0)
            self.simple_sync()

    def _simple_len(self):
        """The line selected in the model, along its length in real mm, and whether it bends. None: no line."""
        try:
            scene = getattr(self.viewport, 'scene', None)
            ch = chain_lines(selected_lines(scene)) if scene is not None else []
        except Exception:
            ch = []
        self._sm_path = None
        if len(ch) < 2:
            return None
        run_ = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(ch[:-1], ch[1:])) / SCALE
        if self.ck_rev.isChecked():
            ch = ch[::-1]
        a_ = -math.atan2(ch[1][1] - ch[0][1], ch[1][0] - ch[0][0])
        self._sm_path = [((math.cos(a_) * (p[0] - ch[0][0]) - math.sin(a_) * (p[1] - ch[0][1])) / SCALE,
                          (math.sin(a_) * (p[0] - ch[0][0]) + math.cos(a_) * (p[1] - ch[0][1])) / SCALE) for p in ch]
        chord = math.hypot(ch[-1][0] - ch[0][0], ch[-1][1] - ch[0][1]) / SCALE
        return (run_, run_ - chord > 1.0) if run_ > 1.0 else None

    def simple_line(self):
        """Watches for a line being picked in the model: the bridge is then as long as the line."""
        if getattr(self, '_mode', '') != 'simple' or not self.isVisible() or self._sm_busy:
            return
        now = self._simple_len()
        if now != self._sm_run:
            self._sm_run = now
            self.simple_changed()

    def simple_sync(self):
        """Fills Simple in from the bridge as it's set now."""
        v = self.values()
        sc = self._scale()
        self._sm_busy = True
        try:
            i = self.sm_scale.findData(self.cb_scale.currentData())
            if i < 0:
                self.sm_scale.addItem("Your own  1:%g" % sc, self.cb_scale.currentData())
                i = self.sm_scale.count() - 1
            self.sm_scale.setCurrentIndex(i)
            if self._sm_span is None:
                self._sm_span, self._sm_abut = float(v['span']), float(v['abut_len'])
            self._sm_run = self._simple_len()
            self.sm_n.setValue(int(v['arches']))
            try:
                L_ = bridge_layout(v)
                self.sm_len.setValue(L_.L / sc)
                self.sm_head.setValue(self._headroom_now(v) / sc)
                self.sm_h1.setValue(L_.Zd / sc)
                self.sm_h0.setValue(max(_f(v, 'h_start'), 0.0) / sc)
            except Exception:
                pass
            self.sm_grad.setChecked(bool(v.get('grad')))
            self.sm_w.setItemText(0, "As it is now (%.1f mm)" % (float(v['width']) / sc))
            self.sm_w.setCurrentIndex(0)
            self._sm_width = float(v['width'])
        finally:
            self._sm_busy = False
        self.simple_words()

    def simple_pick(self, name):
        """A picture clicked: that bridge, made to the length and height already set."""
        want = self.sm_len.value()
        run_ = self._sm_run
        self._sm_busy = True
        try:
            had = getattr(self, '_sm_picked', False)
            self._sm_picked = True
            grad, h0, h1 = self.sm_grad.isChecked(), self.sm_h0.value(), self.sm_h1.value()
            self.pick_bridge(name)
            v = self.values()
            self._sm_span, self._sm_abut = float(v['span']), float(v['abut_len'])
            self.simple_sync()
            self._sm_busy = True
            self.sm_n.setValue(0)
            self.sm_cross.setCurrentIndex(0)
            if (had or run_) and want > 0:
                self.sm_len.setValue(want)
            if grad:
                self.sm_grad.setChecked(True)
                self.sm_h0.setValue(h0)
                self.sm_h1.setValue(h1)
        finally:
            self._sm_busy = False
        self.simple_changed()

    def simple_scale(self, *_):
        """Another scale: the sizes you measured on your layout stay as you typed them."""
        if self._sm_busy:
            return
        self._sm_busy = True
        try:
            i = self.cb_scale.findData(self.sm_scale.currentData())
            if i >= 0:
                self.cb_scale.setCurrentIndex(i)
            c = self.sm_cross.currentData()
            if c and not self.sm_grad.isChecked():
                self.sm_head.setValue(c['headroom'] / self._scale())       # a real height: it scales
        finally:
            self._sm_busy = False
        self.simple_changed()

    def simple_cross(self, *_):
        c = self.sm_cross.currentData()
        if self._sm_busy or not c:
            return
        self.ck_cut.setChecked(bool(c['cutwaters']))
        self.sm_head.setValue(c['headroom'] / self._scale())
        self.simple_changed()

    def simple_slope(self, on):
        if self._sm_busy:
            return
        if on:                                             # a gentle slope to start with
            self._sm_busy = True
            self.sm_h0.setValue(max(self.sm_h1.value() - self.sm_len.value() / 50.0, 0.0))
            self._sm_busy = False
        self.simple_changed()

    def simple_changed(self, *_):
        """Works the bridge out from Simple's few answers and puts it in the Expert boxes."""
        if self._sm_busy:
            return
        self._sm_busy = True
        try:
            sc = self._scale()
            v = self.values()
            steel = v['kind'] == 'steel'
            run_ = self._sm_run[0] if self._sm_run else self.sm_len.value() * sc
            low = 1000.0 if steel else 300.0
            k = self.sm_w.currentData()
            v['width'] = {1.0: 5000.0, 2.0: 9500.0 if steel else 8500.0}.get(k, getattr(self, '_sm_width', v['width']))
            v['fit_line'] = True
            grad = self.sm_grad.isChecked()
            v['grad'] = False                              # the length first, level
            P = float(v['pier_w'])
            v['abut_len'] = min(self._sm_abut or v['abut_len'], max(run_ * 0.15, 300.0))
            S0 = max(self._sm_span or v['span'], low)
            n = int(self.sm_n.value())
            if n <= 0:
                n = max(1, min(60, int(round((run_ - 2.0 * v['abut_len'] + P) / (S0 + P)))))
            self._sm_short = False
            while True:
                v['arches'] = n
                v['span'] = max((run_ - 2.0 * v['abut_len'] - (n - 1) * P) / n, low)
                for _i in range(3):
                    v['span'] = max(v['span'] - (bridge_layout(v).L - run_) / n, low)
                if v['span'] > low + 1.0 or n == 1:
                    break
                n -= 1                                     # no room for that many
                self._sm_short = True
            if v['span'] <= low + 1.0:
                self._sm_short = True
            self._sm_low = None
            if grad:
                want = self.sm_h1.value() * sc
                h = float(v['height']) + want - bridge_layout(v).Zd
                v['h_start'] = self.sm_h0.value() * sc
                if h < -0.5:
                    self._sm_low = (want - h) / sc
            else:
                want = self.sm_head.value() * sc
                h = float(v['height']) + want - self._headroom_now(v)
                if h < -0.5:
                    self._sm_low = (want - h) / sc
            v['height'] = max(h, 0.0)
            v['grad'] = grad
            self.set_values(v)
            L_ = bridge_layout(self.values())
            if not grad:
                self.sm_h1.setValue(L_.Zd / sc)
            else:
                self.sm_head.setValue(self._headroom_now(self.values()) / sc)
            if self._sm_run:
                self.sm_len.setValue(run_ / sc)
        except Exception as e:
            self.sm_words.setText(str(e))
            return
        finally:
            self._sm_busy = False
        self.simple_words()

    def simple_words(self):
        """Says what you'll get, and shows only the boxes that matter."""
        v = self.values()
        sc = self._scale()
        steel = v['kind'] == 'steel'
        self.lbl_sm_n.setText("How many spans" if steel else "How many arches")
        grad = self.sm_grad.isChecked()
        for w_ in (self.sm_h0, self.lbl_sm_h0, self.sm_h1, self.lbl_sm_h1):
            w_.setVisible(grad)
        for w_ in (self.sm_head, self.lbl_sm_head, self.sm_cross, self.lbl_sm_cross):
            w_.setVisible(not grad)
        self.sm_len.setEnabled(not self._sm_run)
        if self._sm_run:
            self.sm_line.setText("Using the line you've picked%s." % (" - the bridge bends round it" if self._sm_run[1]
                                                                      and not steel else ""))
            self.sm_line.setStyleSheet("color: #2e7d32;")
        else:
            self.sm_line.setText("Or draw a line where the track goes, straight or curved, and pick it.")
            self.sm_line.setStyleSheet("color: gray;")
        try:
            L_ = bridge_layout(v)
            what = "span" if steel else "arch"
            n = L_.n
            t = "You'll get %d %s%s, %.1f mm across%s. %.1f mm long and %.1f mm up to the track." % (
                n, what, "" if n == 1 else ("s" if steel else "es"), L_.S / sc, "" if n == 1 else " each", L_.L / sc, L_.Zd / sc)
            bad = False
            if grad:
                c_, bad = climb_words(L_, v, sc)
                if bad:
                    c_ = "\u26a0 The finish has to be higher than the start."
                t += "\n" + c_
            if getattr(self, '_sm_low', None):
                t += "\n\u26a0 That's too low for this bridge - the lowest it goes is %.1f mm. More arches makes it lower." % self._sm_low
                bad = True
            if getattr(self, '_sm_short', False):
                t += "\n\u26a0 There isn't the length for more than that."
                bad = True
            if self._sm_run and self._sm_run[1] and steel:
                t += "\n\u26a0 Steel bridges are built straight, from one end of your line to the other."
                bad = True
            self.sm_words.setText(t)
            self.sm_words.setStyleSheet("color: #b35900;" if bad else "color: #333333;")
        except Exception as e:
            self.sm_words.setText(str(e))

    def make_start_here(self):
        """The 'Start here' page: a bridge in six steps."""
        self.lbl_picked = QLabel()
        self.lbl_picked.setWordWrap(True)

        def picked():
            try:
                scene = getattr(self.viewport, 'scene', None)
                n = len(selected_lines(scene)) if scene is not None else 0
            except Exception:
                n = 0
            if n:
                self.lbl_picked.setText("A line is selected - the bridge goes along it.")
                self.lbl_picked.setStyleSheet("color: #2e7d32;")
            else:
                self.lbl_picked.setText("No line selected - it'll go at the middle of the model.")
                self.lbl_picked.setStyleSheet("color: #b35900;")
        try:
            from PySide6.QtCore import QTimer
            self._pick_timer = QTimer(self)
            self._pick_timer.timeout.connect(picked)
            self._pick_timer.start(700)
        except Exception:
            pass
        picked()
        # the gap to cross and the overall length: worked out from the spans, piers and abutments, and
        # setting them when typed in
        def mm_box(tip):
            b_ = QDoubleSpinBox()
            b_.setDecimals(0)
            b_.setRange(0.0, 2000000.0)
            b_.setSuffix(MM)
            b_.setKeyboardTracking(False)
            b_.setToolTip(tip)
            return b_
        self.sp_gap = mm_box("How far the bridge has to reach between the abutments - the road, railway or "
                             "river it crosses. The span of each arch or girder is worked out from it (with "
                             "the piers between, if there's more than one).")
        self.sp_over = mm_box("The whole bridge from end to end, abutments included (not the wing walls). "
                              "Change it and the abutments get longer or shorter to suit.")
        self.cb_cross = QComboBox()
        for lab_, d_ in CROSSINGS:
            self.cb_cross.addItem(lab_, d_)
        self.cb_cross.setToolTip("What the bridge goes over - it sets the headroom it needs underneath (and "
                                 "cutwaters on the piers for a river). Change the headroom afterwards if yours "
                                 "is different.")
        self.cb_cross.currentIndexChanged.connect(self.crossing_picked)
        self.sp_head = mm_box("The clear height underneath, from the ground (or water) to the underside of the "
                              "arch at its top, or of the girders. The bridge is raised or lowered to give it.")
        self.sp_head.valueChanged.connect(lambda val: self.headroom_typed(val * self._unit))
        self.sp_deck = mm_box("The height of the top of the deck (rail level) from the ground - type this instead "
                              "of the height to clear when the bridge has to meet track that's already there. On a "
                              "gradient it's the high (finish) end; the low end is in step 5.")
        self.sp_deck.valueChanged.connect(lambda val: self.deck_typed(val * self._unit))
        self.lbl_high = QLabel("")
        self.lbl_high.setWordWrap(True)
        self.lbl_high.setStyleSheet("color: gray;")
        self.lbl_gap = QLabel("")
        self.lbl_gap.setWordWrap(True)
        self.lbl_gap.setStyleSheet("color: gray;")
        self.sp_gap.valueChanged.connect(lambda val: self.gap_typed(val * self._unit))
        self.sp_over.valueChanged.connect(lambda val: self.over_typed(val * self._unit))
        steel_now = lambda: self.values().get('kind') == 'steel'
        self.picker = BridgePicker(self.pick_bridge)
        steps = [
            ("What sort of bridge", "Click the bridge you want to make - it fills everything in, and the next "
                                    "steps fit it to your gap.",
             [('widget', None, self.picker), ('combo', "Bridge type", self.cb_kind), ('combo', "Steel type", self.cb_steel),
              ('combo', "Arch shape", self.cb_shape), ('combo', "Or a preset", self.cb_preset),
              ('note', "Brick or stone: you choose the look afterwards, with Brick & Block Studio."),
              ('combo', "Type sizes in", self.cb_units), ('combo', "Model scale", self.cb_scale),
              ('spin', 'custom_scale'),
              ('warn', "Whichever you pick, the bridge is BUILT FULL SIZE (real world) in IngeTrazo. Scale "
                       "Studio scales it down when you print - set the SAME scale there."),
              ('note', "Model mm is handy when you've measured the gap on your layout.")]),
            ("What it crosses", "Starting at the ground: what does the bridge go over, and does it cross "
                                "straight or at a slant?",
             [('widget', "It goes over", self.cb_cross), ('widget', "Height to clear", self.sp_head),
              ('widget', "Or: deck top height", self.sp_deck),
              ('note', "Height to clear: the clear room needed underneath, from the ground or water up to the "
                       "underside of the arch at its top (or of the girders). Pick what it goes over to fill it "
                       "in, or type your own. Or type the deck top height (rail level) instead, to meet track "
                       "that's already there - the other box follows. On a gradient these are the high "
                       "(finish) end."),
              ('spin', 'skew'),
              ('note', "Skew: 0 = straight across. An angle for a bridge crossing the road, railway or river "
                       "at a slant.")]),
            ("The gap to cross", "How far the bridge has to reach, and in how many spans.",
             [('spinint', "Spans", self.sp_arches), ('combo', "Piers", self.cb_piers), ('spin', 'pier_w'),
              ('widget', "Gap to cross", self.sp_gap),
              ('note', "Set the spans and pier width first - the gap to cross is worked out from them. Type the "
                       "gap and the span of each arch is worked out to suit."),
              ('widget', None, self.lbl_gap)]),
            ("The ends and overall length", "What each end is, and how long the bridge is altogether.",
             [('combo', "Start end", self.cb_end_s), ('combo', "Finish end", self.cb_end_f),
              ('note', "A half pier: no abutment at that end - the bridge stops halfway across a pier, so it fits "
                       "a line that leaves out the abutments, or another section can join on there."),
              ('spin', 'abut_len'), ('widget', "Overall length", self.sp_over),
              ('combo', "Wing walls", self.cb_wing), ('check', self.ck_ends)]),
            ("Up to full height", "Built up from the height to clear (step 2). How deep the arch or girders "
                                  "are, and how wide the bridge is.",
             [('spin', 'rise'), ('spin', 'gird_d'), ('spin', 'width'),
              ('note', "Deck width: the whole width of the bridge, from the outside of one parapet to the "
                       "outside of the other (not the space between them)."),
              ('check', self.ck_grad), ('spin', 'h_start'),
              ('combo', "At the low end", self.cb_gend), ('combo', "Arches too low for a door", self.cb_lowfill),
              ('note', "Gradient: the deck climbs in a straight line from the start (low) end to the finish "
                       "(high) end. The deck top at the finish is the deck top height in step 2; type the deck top at the "
                       "start here - right down near the ground if you like."),
              ('widget', None, self.lbl_high)]),
            ("Arch rings", "What the rings round the arches look like.",
             [('combo', "Arch ring", self.cb_ring), ('spinint', "Rings of bricks", self.sp_rings),
              ('check', self.ck_lining), ('check', self.ck_refuge),
              ('note', "The arch lining is a thin flat piece laid on the ground beside the bridge - print it and "
                       "bend it into the arches. Untick it if you don't want it.")]),
            ("Arch infill (if you want it)", "Fill some of the arches with a wall, the door and window holes "
                                             "already cut. Leave it empty for open arches.",
             [('line', "Arches to fill", self.ed_fill), ('combo', "Quick front", self.cb_front),
              ('combo', "Fill on the", self.cb_side),
              ('note', "Fine-tune the door, windows and fanlight on the Arch infill page.")]),
            ("Where it goes", "Select a line along the middle of the bridge (from one end to the other), or "
                              "nothing for the middle of the model.",
             [('widget', None, self.lbl_picked), ('combo', "Line is at", self.cb_line),
              ('check', self.ck_fit), ('check', self.ck_rev),
              ('note', "With 'as long as the line' ticked, the line sets the span instead of the gap above. "
                       "A line of straights and curves joined together (Join Segments) is followed all the "
                       "way, turning at the piers. With half-pier ends (step 4) the line is the deck alone, "
                       "no abutments.")]),
            ("Build it", "Build the bridge.",
             [('button', "Build the bridge", lambda: self.tool.build(self)),
              ('button', "\u21ba Start a new bridge", lambda: self.start.go(0)),
              ('note', "What it made shows under Info. Next: brick the walls with Brick & Block Studio, then "
                       "Scale Studio to print. Everything is on the pages to the right to fine-tune.")]),
        ]
        try:
            self.start = StartHere(self, self.page_start, steps, on_show={7: picked},
                                   skip={5: steel_now, 6: steel_now},
                                   intro="Go through the steps with Next - each one fills in the pages to the "
                                         "right, so you can fine-tune them there afterwards.")
            self.update_derived(self.values())
            self.steel_changed(self.values())
        except Exception as e:
            print("%s: 'Start here' page not made: %s" % (PLUGIN_NAME, e))

    def pick_bridge(self, name):
        """A picture clicked on Start here: that kind of bridge, keeping the units and scale."""
        d = BUILTIN_PRESETS.get(name)
        if not d:
            return
        cur = self.values()
        keep = {k: cur[k] for k in ('units', 'model_scale', 'custom_scale', 'line_at', 'fit_line', 'paint', 'line_rev')
                if k in cur}
        new = dict(DEFAULTS)
        new.update(d)
        new.update(keep)
        self.set_values(new)

    def _scale(self):
        """The model scale as 1 : this."""
        try:
            sc = float(self.cb_scale.currentData() or 0.0)
            if sc < 0:
                sc = float(self.sp['custom_scale'][0].value())
            return max(sc, 1.0)
        except Exception:
            return 80.0

    def apply_units(self, convert=True):
        """Real-world or model mm in the size boxes. The sizes stay the same bridge: the boxes are
        changed over (range, decimals, the 'mm (model)' after the number) and filled in again."""
        if getattr(self, '_in_units', False) or not hasattr(self, 'cb_units'):
            return
        if convert and self._busy:
            convert = False
        self._in_units = True
        try:
            real = self.values() if convert else None
            model = self.cb_units.currentData() == 'model'
            self._unit = self._scale() if model else 1.0
            u = self._unit
            for key, (lo, hi, dec) in self.mm_keys.items():
                s_ = self.sp[key][0]
                s_.blockSignals(True)
                s_.setDecimals(2 if model else dec)
                s_.setRange(lo / u if lo > 0 else 0.0, hi / u)
                s_.setSuffix(MM_MODEL if model else MM)
                s_.blockSignals(False)
            sc_custom = self.cb_scale.currentData() is not None and self.cb_scale.currentData() < 0
            self.sp['custom_scale'][0].setEnabled(sc_custom)
            if hasattr(self, 'lbl_units'):
                self.lbl_units.setText(
                    "\u26a0  " + ("You're typing MODEL sizes at 1:%g. " % self._scale() if model else
                                  "You're typing REAL-WORLD (full-size) sizes. ") +
                    "Either way the bridge is BUILT FULL SIZE in IngeTrazo. Scale Studio scales it down when "
                    "you print - set the SAME scale there.")
            for b_ in (getattr(self, 'sp_gap', None), getattr(self, 'sp_over', None),
                       getattr(self, 'sp_head', None), getattr(self, 'sp_deck', None), getattr(self, 'sp_fin', None)):
                if b_ is not None:
                    b_.setSuffix(MM_MODEL if model else MM)
                    b_.setDecimals(1 if model else 0)
            st_ = getattr(self, 'start', None)
            if st_ is not None:
                st_.sync_ranges()
            if convert:
                self.set_values(real)
        finally:
            self._in_units = False

    def _gap_now(self, v):
        n = max(1, int(v.get('arches', 1)))
        return n * float(v['span']) + (n - 1) * float(v['pier_w'])

    def update_derived(self, v):
        """Puts the gap to cross and the overall length in Start here's boxes."""
        if not hasattr(self, 'lbl_gap'):
            return
        n = max(1, int(v.get('arches', 1)))
        gap = self._gap_now(v)
        over = gap + 2.0 * float(v['abut_len'])
        try:
            over = bridge_layout(v).L                 # a ramp on a gradient makes it longer
        except Exception:
            pass
        sc = self._scale()
        u = self._unit
        for b_, val in ((self.sp_gap, gap / u), (self.sp_over, over / u)):
            if abs(b_.value() - val) > (0.05 if u > 1.0 else 0.5):
                b_.blockSignals(True)
                b_.setValue(val)
                b_.blockSignals(False)
        what = "girder" if v.get('kind') == 'steel' else "arch"
        t_ = "Real world: each %s spans %.0f mm (%.1f m)" % (what, float(v['span']), float(v['span']) / 1000.0)
        if n > 1:
            t_ += ", with %d piers %.0f mm wide between them" % (n - 1, float(v['pier_w']))
        t_ += "."
        if sc > 0:
            try:
                L_ = bridge_layout(v)
                t_ += ("\nIn the model at 1:%g: each span %.1f mm, %.1f mm long overall, %.1f mm from the ground "
                       "to the top." % (sc, float(v['span']) / sc, L_.L / sc, L_.Zd / sc))
            except Exception:
                t_ += "\nIn the model: each span %.1f mm." % (float(v['span']) / sc)
        self.lbl_gap.setText(t_)
        try:
            hd = self._headroom_now(v)
            if abs(self.sp_head.value() - hd / u) > (0.05 if u > 1.0 else 0.5):
                self.sp_head.blockSignals(True)
                self.sp_head.setValue(hd / u)
                self.sp_head.blockSignals(False)
            L_ = bridge_layout(v)
            if abs(self.sp_deck.value() - L_.Zd / u) > (0.05 if u > 1.0 else 0.5):
                self.sp_deck.blockSignals(True)
                self.sp_deck.setValue(L_.Zd / u)
                self.sp_deck.blockSignals(False)
            if abs(self.sp_fin.value() - L_.Zd / u) > (0.05 if u > 1.0 else 0.5):
                self.sp_fin.blockSignals(True)
                self.sp_fin.setValue(L_.Zd / u)
                self.sp_fin.blockSignals(False)
            txt, bad = climb_words(L_, v, u)
            self.lbl_climb.setText(txt)
            self.lbl_climb.setStyleSheet("color: #b35900; font-weight: bold;" if bad else "color: gray;")
            nr = len(getattr(L_, 'refuges', []))
            why = [q for q in L_.problems if 'efuge' in q]
            self.lbl_refuge.setText(" ".join(why) if why else ("%d refuge%s. In the model at 1:%g each is %.1f mm wide "
                                    "outside and stands out %.1f mm." % (nr, "" if nr == 1 else "s", sc,
                                    (refuge_width(L_, v) + 2 * REF_WALL) / sc, max(_f(v, 'ref_d'), REF_WALL + 100.0) / sc)
                                    if nr else ""))
            self.lbl_high.setStyleSheet("color: gray;")
            t2 = "Real world: %.0f mm headroom, %.0f mm from the ground to the top%s." % (
                hd, L_.Zd, " (rail level)" if v.get('kind') == 'steel' else "")
            if sc > 0:
                t2 += "\nIn the model at 1:%g: %.1f mm headroom, %.1f mm to the top." % (sc, hd / sc, L_.Zd / sc)
            self.lbl_high.setText(t2)
        except Exception:
            pass

    def _headroom_now(self, v):
        """The clear height under the bridge: to the top of the arch's underside, or the girders' underside."""
        L_ = bridge_layout(v)
        if getattr(L_, 'kind', 'arch') == 'steel':
            return L_.H + L_.bh
        return L_.H + L_.rise

    def headroom_typed(self, val):
        v = self.values()
        try:
            h = float(v['height']) + (val - self._headroom_now(v))
        except Exception:
            return
        self.sp['height'][0].setValue(max(h, 0.0) / self._unit)
        self._too_low(h, val, "height to clear")

    def deck_typed(self, val):
        """Version 1.41: the height set by the top of the deck (rail level on steel) - handy for meeting track
        that's already there. On a gradient it's the high (finish) end; the low end is on step 5."""
        v = self.values()
        try:
            h = float(v['height']) + (val - bridge_layout(v).Zd)
        except Exception:
            return
        self.sp['height'][0].setValue(max(h, 0.0) / self._unit)
        self._too_low(h, val, "deck top")

    def _too_low(self, h, val, what):
        """The arch (or girders) on its own is taller than the height asked for: say so, rather than quietly
        putting the number back up."""
        if h >= -0.5:
            return
        u = self._unit
        unit = MM_MODEL if u > 1.0 else MM
        fmt = "%.1f" if u > 1.0 else "%.0f"
        try:
            self.lbl_high.setText(
                ("\u26a0 The %s can't go as low as " + fmt + "%s - with these arches it can't be lower than "
                 + fmt + "%s (the piers are down to nothing). For a lower bridge: more, smaller arches (step 3), "
                 "or a flatter (segmental) arch shape.") % (what, val / u, unit, (val - h) / u, unit))
            self.lbl_high.setStyleSheet("color: #b35900; font-weight: bold;")
        except Exception:
            pass

    def crossing_picked(self, *_):
        d = self.cb_cross.currentData()
        if d == 'custom':
            try:
                self.sp_head.setFocus()
                self.sp_head.selectAll()
            except Exception:
                pass
            return
        if not d:
            return
        if 'cutwaters' in d:
            self.ck_cut.setChecked(bool(d['cutwaters']) and self.values().get('arches', 1) > 1)
        self.headroom_typed(d['headroom'])

    def gap_typed(self, val):
        v = self.values()
        n = max(1, int(v.get('arches', 1)))
        span = (val - (n - 1) * float(v['pier_w'])) / n
        lo = 1000.0 if v.get('kind') == 'steel' else 300.0
        if span < lo:
            span = lo
        self.sp['span'][0].setValue(span / self._unit)

    def _ends_now(self, v):
        """How many ends are abutments, and the length the half-pier ends take."""
        if v.get('kind') == 'steel':
            return 2, 0.0
        na = sum(1 for k in ('end_start', 'end_finish') if v.get(k, 'abut') != 'half')
        return na, (2 - na) * float(v['pier_w']) / 2.0

    def over_typed(self, val):
        v = self.values()
        na, hl = self._ends_now(v)
        if na == 0:
            return
        a = (val - self._gap_now(v) - hl) / float(na)
        self.sp['abut_len'][0].setValue(max(a, 100.0) / self._unit)

    def quick_front(self, *_):
        name = self.cb_front.currentData()
        for lab, d in FRONTS:
            if lab == name:
                cur = self.values()
                cur.update(d)
                if not (cur.get('fill') or '').strip():
                    cur['fill'] = 'all'          # a front picked with no arches listed: fill them all
                self.set_values(cur)
                break

    def open_show_hide(self):
        h = _show_hide_hub()
        if h is not None:
            try:
                h.open_show_hide(self.viewport, 'bridges')
                return
            except Exception as e:
                print("%s: Show / Hide window didn't open (%s)" % (PLUGIN_NAME, e))
        QMessageBox.information(self, PLUGIN_NAME, "3D Show / Hide isn't loaded. Edit > Hide works too, or "
                                                   "Ctrl+Z after hiding.")

    # ---- values ----
    def values(self):
        v = dict(shape=self.cb_shape.currentData() or 'semi', ring_style=self.cb_ring.currentData() or 'brick',
                 rings=int(self.sp_rings.value()), arches=int(self.sp_arches.value()),
                 keystone=self.ck_key.isChecked(), rings_in_walls=self.ck_inwall.isChecked(), cutwaters=self.ck_cut.isChecked(),
                 spandrel=self.ck_spand.isChecked(), pilasters=self.ck_pila.isChecked(),
                 curve=self.ck_curve.isChecked(), curve_dir=self.cb_curve_dir.currentData() or 'left',
                 end_start=self.cb_end_s.currentData() or 'abut', end_finish=self.cb_end_f.currentData() or 'abut',
                 line_rev=self.ck_rev.isChecked(), curve_style=self.cb_curve_style.currentData() or 'smooth',
                 refuge=self.ck_refuge.isChecked(), ref_side=self.cb_ref_side.currentData() or 'both',
                 ref_shape=self.cb_ref_shape.currentData() or 'square', ref_sup=self.cb_ref_sup.currentData() or 'corbel',
                 pila_ends=self.ck_pila_ends.isChecked(),
                 string=self.ck_string.isChecked(), pillars=self.ck_pil.isChecked(),
                 par_halves=self.ck_parone.isChecked(), cope_style=self.cb_cope.currentData() or 'saddle',
                 pil_caps=self.ck_caps.isChecked(),
                 lining=self.ck_lining.isChecked(),
                 end_walls=self.ck_ends.isChecked(), wing_halves=self.ck_halves.isChecked(),
                 wing_cope=self.ck_wcope.isChecked(), wing=self.cb_wing.currentData() or 'none',
                 fill=self.ed_fill.text().strip(), fill_side=self.cb_side.currentData() or 'front',
                 door_pos=self.cb_door.currentData() or 'centre', win_n=int(self.sp_win.value()),
                 fanlight=self.ck_fan.isChecked(), line_at=self.cb_line.currentData() or 'ground',
                 fit_line=self.ck_fit.isChecked(), split_barrel=self.ck_split.isChecked(),
                 paint=self.ck_paint.isChecked(), kind=self.cb_kind.currentData() or 'arch',
                 steel=self.cb_steel.currentData() or 'through', gird_ends=self.cb_ends.currentData() or 'rounded',
                 gird_halves=self.ck_ghalves.isChecked(), rivets=self.ck_rivets.isChecked(),
                 bracing=self.ck_brace.isChecked(), split_long=self.ck_splitlong.isChecked(),
                 print_sections=self.ck_sections.isChecked(),
                 grad=self.ck_grad.isChecked(), grad_end=self.cb_gend.currentData() or 'arches',
                 low_fill=self.cb_lowfill.currentData() or 'fill', pier_kind=self.cb_piers.currentData() or 'stone',
                 pier_brace=self.ck_pbrace.isChecked(), pier_frames=self.cb_pframes.currentData() or 'full',
                 model_scale=self.cb_scale.currentData() if self.cb_scale.currentData() is not None else 80.0,
                 units=self.cb_units.currentData() or 'real')
        u = getattr(self, '_unit', 1.0)
        for key, (s, _) in self.sp.items():
            v[key] = float(s.value()) * (u if key in self.mm_keys else 1.0)
        return v

    def set_values(self, d):
        self._busy = True
        try:
            for cb, key in ((self.cb_shape, 'shape'), (self.cb_ring, 'ring_style'), (self.cb_wing, 'wing'),
                            (self.cb_cope, 'cope_style'),
                            (self.cb_side, 'fill_side'), (self.cb_door, 'door_pos'), (self.cb_line, 'line_at'),
                            (self.cb_kind, 'kind'), (self.cb_steel, 'steel'), (self.cb_ends, 'gird_ends'),
                            (self.cb_piers, 'pier_kind'), (self.cb_scale, 'model_scale'),
                            (self.cb_units, 'units'), (self.cb_pframes, 'pier_frames'), (self.cb_curve_dir, 'curve_dir'),
                            (self.cb_curve_style, 'curve_style'), (self.cb_ref_side, 'ref_side'),
                            (self.cb_ref_shape, 'ref_shape'), (self.cb_ref_sup, 'ref_sup'),
                            (self.cb_end_s, 'end_start'), (self.cb_end_f, 'end_finish'),
                            (self.cb_gend, 'grad_end'), (self.cb_lowfill, 'low_fill')):
                i_ = cb.findData(d.get(key, DEFAULTS[key]))
                cb.setCurrentIndex(max(0, i_))
            self.sp['custom_scale'][0].setValue(float(d.get('custom_scale', DEFAULTS['custom_scale'])))
            self.apply_units(False)
            for sb, key in ((self.sp_rings, 'rings'), (self.sp_arches, 'arches'), (self.sp_win, 'win_n')):
                sb.setValue(int(d.get(key, DEFAULTS[key])))
            for c, key in ((self.ck_key, 'keystone'), (self.ck_cut, 'cutwaters'), (self.ck_spand, 'spandrel'), (self.ck_pila, 'pilasters'), (self.ck_curve, 'curve'),
                           (self.ck_pila_ends, 'pila_ends'),
                           (self.ck_string, 'string'),
                           (self.ck_pil, 'pillars'), (self.ck_ends, 'end_walls'), (self.ck_fan, 'fanlight'),
                           (self.ck_halves, 'wing_halves'), (self.ck_inwall, 'rings_in_walls'),
                           (self.ck_parone, 'par_halves'),
                           (self.ck_caps, 'pil_caps'), (self.ck_lining, 'lining'), (self.ck_wcope, 'wing_cope'),
                           (self.ck_fit, 'fit_line'), (self.ck_split, 'split_barrel'), (self.ck_paint, 'paint'),
                           (self.ck_ghalves, 'gird_halves'), (self.ck_rivets, 'rivets'),
                           (self.ck_brace, 'bracing'), (self.ck_pbrace, 'pier_brace'),
                           (self.ck_splitlong, 'split_long'), (self.ck_grad, 'grad'), (self.ck_sections, 'print_sections'),
                           (self.ck_rev, 'line_rev'), (self.ck_refuge, 'refuge')):
                c.setChecked(bool(d.get(key, DEFAULTS[key])))
            self.ed_fill.setText(str(d.get('fill', DEFAULTS['fill']) or ""))
            u = self._unit
            for key, (s, _) in self.sp.items():
                s.setValue(float(d.get(key, DEFAULTS[key])) / (u if key in self.mm_keys else 1.0))
        finally:
            self._busy = False
        self.changed()

    def changed(self, *_):
        if self._busy:
            return
        v = self.values()
        try:
            self.update_derived(v)
        except Exception:
            pass
        # boxes left at 0 show what they come to
        try:
            if not hasattr(self, '_lab_base'):
                self._lab_base = {}
            for k_, val in _auto_sizes(v).items():
                box_, lab_ = self.sp[k_]
                base_ = self._lab_base.setdefault(k_, lab_.text())
                box_._auto = (val / self._unit) if val else val
                t_ = (("auto %.1f mm" % (val / self._unit)) if self._unit > 1.0 else ("auto %.0f mm" % val)) \
                    if val else "auto"
                if k_ == 'fan_bottom':
                    t_ = "at the springing"
                want_ = base_ + ("   (0 = %s)" % t_ if box_.value() <= box_.minimum() else "")
                if lab_.text() != want_:
                    lab_.setText(want_)
        except Exception:
            pass
        _ui_settings_save(last_values={k: v[k] for k in DEFAULTS if k in v})   # opens like this next time
        style = v['ring_style']
        self.sp_rings.setEnabled(style in ('brick', 'plain'))
        for k in ('vous_w', 'joint'):
            self.sp[k][0].setEnabled(style in ('brick', 'stone'))
        self.sp['ring_proud'][0].setEnabled(style != 'none')
        self.ck_key.setEnabled(style in ('brick', 'stone') and v['shape'] != 'flat')
        for k in ('key_w', 'key_up'):
            self.sp[k][0].setEnabled(self.ck_key.isEnabled() and v['keystone'])
        self.sp['rise'][0].setEnabled(v['shape'] in ('segmental', 'elliptical', 'pointed', 'tudor'))
        for k in ('cut_out', 'cut_h'):
            self.sp[k][0].setEnabled(v['cutwaters'] and v['arches'] > 1)
        self.ck_cut.setEnabled(v['arches'] > 1)
        for k in ('sp_n', 'sp_col', 'sp_top', 'sp_gap'):
            self.sp[k][0].setEnabled(bool(v.get('spandrel')))
        self.ck_pila_ends.setEnabled(bool(v.get('pilasters')))
        for k in ('pila_w', 'pila_out', 'pila_up'):
            self.sp[k][0].setEnabled(bool(v.get('pilasters')))
        for k in ('str_h', 'str_out'):
            self.sp[k][0].setEnabled(v['string'])
        for k in ('pil_w', 'pil_up'):
            self.sp[k][0].setEnabled(v['pillars'])
        for k in ('wing_len', 'wing_end'):
            self.sp[k][0].setEnabled(v['wing'] != 'none')
        self.sp['wing_ang'][0].setEnabled(v['wing'] == 'splayed')
        self.ck_halves.setEnabled(v['wing'] != 'none')
        self.ck_wcope.setEnabled(v['wing'] != 'none')
        self.sp['end_t'][0].setEnabled(v['end_walls'])
        abut_ends = v['kind'] == 'steel' or 'abut' in (v.get('end_start'), v.get('end_finish'))
        self.sp['abut_len'][0].setEnabled(abut_ends)
        for w_ in (self.cb_end_s, self.cb_end_f):
            w_.setEnabled(v['kind'] != 'steel')
        self.sp['door_side'][0].setEnabled(v['door_pos'] != 'centre' and v['door_w'] > 0)
        self.sp['door_h'][0].setEnabled(v['door_w'] > 0)
        for k in ('win_w', 'win_h', 'win_sill'):
            self.sp[k][0].setEnabled(v['win_n'] > 0)
        for k in ('fan_border', 'fan_bottom'):
            self.sp[k][0].setEnabled(v['fanlight'])
        self.ck_split.setEnabled(v['shape'] != 'flat')
        self.ck_lining.setEnabled(v['shape'] != 'flat')
        for k in ('lin_t',):
            self.sp[k][0].setEnabled(v['lining'] and v['shape'] != 'flat')
        self.ck_caps.setEnabled(v['pillars'])
        try:
            self.steel_changed(v)
        except Exception as e:
            print("%s: %s" % (PLUGIN_NAME, e))
        if v['kind'] == 'steel':
            try:
                L_ = bridge_layout(v)
                t_ = ("The bridge is %.0f mm long (%.1f m), %.0f mm from the ground to rail level. Each girder is "
                      "%.0f mm long. A skew slants the abutments - the span is measured along the face." % (
                          L_.L, L_.L / 1000.0, L_.Zd, L_.girders[0][1] - L_.girders[0][0]))
                if getattr(L_, 'hx', None) is not None:
                    t_ += ("\nGradient: the top %.0f mm high at the start, climbing to %.0f mm at the finish - 1 in "
                           "%.0f." % (L_.h0 + L_.Zd - L_.H, L_.Zd, L_.L / max(L_.H - L_.h0, 1.0)))
                if L_.problems:
                    t_ += "\n" + "\n".join(L_.problems)
                self.lbl_len.setText(t_)
                self.lbl_steel.setText(t_)
            except Exception as e:
                self.lbl_len.setText(str(e))
                self.lbl_steel.setText(str(e))
            self.lbl_fill.setText("Arch infill is for arch bridges.")
            self.preview.show_bridge(v)
            return
        self.lbl_steel.setText("Set Bridge type to Steel girders to use this page.")
        try:
            L_ = bridge_layout(v)
            self.lbl_len.setText("The bridge is %.0f mm long (%.1f m), %.0f mm to the top of the deck. A skew "
                                 "slants the piers - the span is measured along the face." % (
                                     L_.L, L_.L / 1000.0, L_.Zd) + ("\n" + "\n".join(L_.problems)
                                                                     if L_.problems else ""))
            want, why = parse_fill(v['fill'], L_.n)
            if why:
                self.lbl_fill.setText(why)
            elif not want:
                self.lbl_fill.setText("No arches listed - they're left open.")
            else:
                notes = []
                for k in want:
                    notes += infill_front(L_, v, k - 1)[2]
                self.lbl_fill.setText("Filling arch%s %s on the %s." % (
                    "" if len(want) == 1 else "es", ", ".join(str(k) for k in want),
                    {'front': "front", 'back': "back", 'both': "front and back"}[v['fill_side']]) +
                    ("\n" + "\n".join(dict.fromkeys(notes)) if notes else ""))
        except Exception as e:
            self.lbl_len.setText(str(e))
        if getattr(self, '_mode', '') == 'simple' and getattr(self, '_sm_path', None):
            v['_path'] = self._sm_path                 # the plan drawn round the line you've picked
        self.preview.show_bridge(v)

    def steel_changed(self, v):
        """Greys out what doesn't apply to the bridge type, and names the boxes for it."""
        steel = v['kind'] == 'steel'
        st = v['steel']
        arch_only = [self.cb_shape, self.cb_ring, self.sp_rings, self.ck_key, self.ck_inwall, self.ck_lining,
                     self.ck_string, self.ck_pil, self.ck_parone, self.cb_cope, self.ck_caps, self.ed_fill,
                     self.cb_side, self.cb_front, self.cb_door, self.sp_win, self.ck_fan, self.ck_split,
                     self.b_infill]
        arch_keys = [f[0] for f in ARCH_FIELDS + LINING_FIELDS + INFILL_FIELDS if f[0] != 'span'] + [
            'cover', 'par_h', 'par_t', 'str_h', 'str_out', 'pil_w', 'pil_up', 'cope_len', 'barrel_t']
        if steel:
            for w_ in arch_only:
                w_.setEnabled(False)
            for k in arch_keys:
                if k in self.sp:
                    self.sp[k][0].setEnabled(False)
        else:
            # the ones the rest of changed() doesn't look after
            for w_ in (self.cb_shape, self.cb_ring, self.ck_inwall, self.ck_string, self.ck_pil, self.ck_parone,
                       self.cb_cope, self.ed_fill, self.cb_side, self.cb_front, self.cb_door, self.sp_win,
                       self.ck_fan, self.b_infill):
                w_.setEnabled(True)
            for k in ('ring_depth', 'cover', 'par_h', 'par_t', 'cope_len', 'barrel_t', 'fill_back', 'fill_t',
                      'door_w'):
                self.sp[k][0].setEnabled(True)
        for w_ in (self.cb_steel, self.cb_ends, self.ck_ghalves, self.ck_rivets, self.ck_brace):
            w_.setEnabled(steel)
        truss = steel and st in TRUSSES
        for w_ in (self.cb_ends, self.ck_ghalves):
            if truss:
                w_.setEnabled(False)
        multi = v['arches'] > 1
        pk = v['pier_kind'] if (steel and multi) else 'stone'
        self.sp['pier_w'][0].setEnabled(multi)
        self.cb_piers.setEnabled(steel and multi)
        self.ck_pbrace.setEnabled(pk != 'stone')
        self.cb_pframes.setEnabled(pk != 'stone')
        smooth = not steel and v.get('curve_style') == 'smooth'
        self.ck_splitlong.setEnabled(steel or smooth)
        self.sp['h_start'][0].setEnabled(v['grad'])
        self.sp_fin.setEnabled(bool(v['grad']))
        self.ck_refuge.setEnabled(not steel and multi)
        for w_ in (self.cb_ref_side, self.cb_ref_shape, self.cb_ref_sup, self.sp['ref_every'][0], self.sp['ref_w'][0],
                   self.sp['ref_d'][0]):
            w_.setEnabled(not steel and multi and bool(v.get('refuge')))
        self.cb_curve_style.setEnabled(not steel)
        self.cb_gend.setEnabled(v['grad'] and not steel)
        self.cb_lowfill.setEnabled(v['grad'] and not steel)
        self.sp['bed_len'][0].setEnabled(((steel or smooth) and v['split_long']) or (not steel and bool(v.get('print_sections'))))
        self.ck_sections.setEnabled(not steel)
        self.sp['sec_arches'][0].setEnabled(not steel and bool(v.get('print_sections')))
        self.sp['brace_t'][0].setEnabled(pk != 'stone' and v['pier_frames'] == 'halves')
        self.ck_spand.setEnabled(not steel)
        self.ck_curve.setEnabled(not steel)
        self.cb_curve_dir.setEnabled(not steel and bool(v.get('curve')))
        self.sp['curve_r'][0].setEnabled(not steel and bool(v.get('curve')))
        self.sp['curve_per'][0].setEnabled(not steel and v.get('curve_style') == 'piers')
        self.ck_pila.setEnabled(not steel)
        self.ck_pila_ends.setEnabled(not steel and bool(v.get('pilasters')))
        for k in ('pila_w', 'pila_out', 'pila_up'):
            self.sp[k][0].setEnabled(not steel and bool(v.get('pilasters')))
        for k in ('sp_n', 'sp_col', 'sp_top', 'sp_gap'):
            self.sp[k][0].setEnabled(not steel and bool(v.get('spandrel')))
        if pk != 'stone':
            self.ck_cut.setEnabled(False)
            for k in ('cut_out', 'cut_h'):
                self.sp[k][0].setEnabled(False)
        for key, *_r in STEEL_FIELDS:
            on = steel
            if key in ('rivet_d', 'rivet_sp'):
                on = steel and v['rivets']
            elif key == 'end_r':
                on = steel and v['gird_ends'] != 'square' and not truss
            elif key in ('gird_in', 'rail_h', 'rail_post'):
                on = steel and st == 'deck'
            elif key == 'floor_d':
                on = steel and st != 'deck'
            elif key == 'brace_w':
                on = steel and (v['bracing'] or (pk != 'stone' and v['pier_brace']))
            elif key in ('leg_w', 'cap_d', 'foot_h'):
                on = pk != 'stone'
            elif key in ('batter', 'tr_bay'):
                on = pk == 'trestle'
            elif key == 'box_lip':
                on = steel and st == 'box'
            elif key in ('stiff_sp', 'stiff_out', 'stiff_t', 'gird_tw', 'gird_tf'):
                on = steel and st != 'box' and not truss
            elif key in ('tr_chord', 'tr_web', 'tr_panel'):
                on = truss
            elif key == 'bow_end':
                on = steel and st == 'bowstring'
            self.sp[key][0].setEnabled(on)
        # the boxes that mean something else on a steel bridge
        names = {'height': ("C   Height to the bearing shelf", "C   Height to the springing"),
                 'span': ("A   Span", "A   Span")}
        for k_, (st_lab, arch_lab) in names.items():
            lab_ = self.sp[k_][1]
            want = st_lab if steel else arch_lab
            if not lab_.text().startswith(want):
                lab_.setText(want)
        try:
            self.lbl_arches.setText("Spans" if steel else "Arches")
        except Exception:
            pass
        try:
            for t_, on in (("Arch", not steel), ("Arch infill", not steel), ("Steel girders", steel),
                           ("Floor & supports", steel), ("Steel piers", steel and v['arches'] > 1),
                           ("Spandrels & pilasters", not steel), ("Refuges", not steel)):
                self.tabs.setTabVisible(self.tab_idx[t_], on)
        except Exception:
            pass
        st_ = getattr(self, 'start', None)
        if st_ is not None:
            st_.refresh_enabled()

    def watch_selection(self):
        """For a piece of ours selected in the model, lights up the boxes that set it."""
        try:
            if not self.isVisible():
                return
            scene = getattr(self.viewport, 'scene', None)
            sel = _items(getattr(scene, 'selection', None)) if scene is not None else []
            names = tuple(str(getattr(e, 'name', '') or '') for e in sel)
        except Exception:
            return
        if names == self._sel_names:
            return
        self._sel_names = names
        keys = []
        for nm in names:
            for k_ in piece_keys(nm):
                if k_ not in keys:
                    keys.append(k_)
        self.light_up(keys)

    def light_up(self, keys):
        for s_, lab_ in self._lit:
            try:
                s_.setStyleSheet("")
                lab_.setStyleSheet("")
            except Exception:
                pass
        self._lit = []
        for k_ in keys:
            if k_ in self.sp:
                s_, lab_ = self.sp[k_]
                s_.setStyleSheet("background-color: #fff3a0;")
                lab_.setStyleSheet("background-color: #fff3a0; font-weight: bold;")
                self._lit.append((s_, lab_))
        if keys and keys[0] in self.page_of:
            try:
                self.tabs.setCurrentIndex(self.page_of[keys[0]])
            except Exception:
                pass

    def show_report(self, text, bad=False):
        self.lbl_report.setStyleSheet("color: %s;" % ("#b35900" if bad else "#2e7d32"))
        self.lbl_report.setText(text)
        self.lbl_report.setVisible(True)
        if getattr(self, '_mode', '') == 'simple':
            self.sm_done.setText("<b>Made.</b> Not right? Ctrl+Z takes it away, then change it and make it again. "
                                 "Switch to Expert to add things such as refuges, pillars or workshops in the arches. "
                                 "When you're happy, print it with 3D Scale Studio at 1:%g." % self._scale())
            self.sm_done.setStyleSheet("color: #2e7d32;")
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

    # ---- presets ----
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
            if 'curve_style' not in d and (d.get('curve') or float(d.get('curve_per', 1) or 1) > 1.5):
                d['curve_style'] = 'piers'               # saved before there was a true curve: as it was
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
        if _ui_settings().get('last_preset') == name:
            _ui_settings_save(last_preset=None)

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


# ---------------------------------------------------------------------------
# Show / hide: the lines on the Bridges tab of the 3D Show / Hide window
# ---------------------------------------------------------------------------
SHOW_HIDE = [
    ('deck', "Deck", ("deck",)),
    ('parapets', "Parapets, copings, string courses and pillars", ("parapet", "coping", "string course", "pillar")),
    ('faces', "Face walls and arch rings", ("face wall", " - ring ")),
    ('ends', "End walls, ballast walls and wing walls", ("end wall", "wing wall", "ballast wall")),
    ('infill', "Arch infill", ("infill",)),
    ('steel', "Steel girders, floors, bearings, railings and steel piers",
     ("girder", "floor", "bearing", "railing", "trestle", "columns", "cap beam", "footings")),
]
SHOW_HIDE_TIPS = {
    'deck': "The deck plate on top, so you can see down inside the bridge.",
    'parapets': "The parapet walls, their copings, the string courses and the pillars.",
    'faces': "Both face walls with their arch rings - to see the barrels and piers inside.",
    'ends': "The walls across the ends of the bridge, and the wing walls.",
    'infill': "The walls filling the arches - with the bridge, and any added afterwards.",
    'steel': "The steel girders, the floors between or on them, the bearings, the railings, and any steel "
             "trestle towers or columns.",
}


def _items(x):
    if x is None:
        return []
    if isinstance(x, dict):
        return list(x.values())
    try:
        return list(x)
    except Exception:
        return []


def _show_hide_hub():
    """3D Show / Hide (the one small window with a tab for each kind of thing), if it's loaded."""
    import sys
    for name, mod in list(sys.modules.items()):
        if mod is not None and (name == "ed3d_show_hide" or name.endswith("_ed3d_show_hide")) \
                and hasattr(mod, 'open_show_hide'):
            return mod
    return None


def show_hide_groups(scene):
    """{key: [groups]} for each line of the Bridges tab: looks inside every bridge we built, and at the
    infill added on its own."""
    found = {k: [] for k, _l, _s in SHOW_HIDE}
    seen = set()

    def match(g):
        name = str(getattr(g, 'name', '') or '').lower()
        for k, _l, words in SHOW_HIDE:
            if any(w in name for w in words):
                found[k].append(g)
                return True
        return False

    def walk(groups, inside, depth=0):
        if depth > 12:
            return
        for g in groups:
            if g is None or id(g) in seen:
                continue
            seen.add(id(g))
            name = str(getattr(g, 'name', '') or '')
            if name.startswith("Bridge - "):
                walk(_items(getattr(g, 'children', None)), True, depth + 1)
                continue
            if inside:
                if match(g):
                    continue
            elif name.startswith("Arch infill"):
                found['infill'].append(g)
                continue
            walk(_items(getattr(g, 'children', None)), inside, depth + 1)
    walk(_items(getattr(scene, 'groups', None)), False)
    return found


# ---------------------------------------------------------------------------
# Lines picked in the model
# ---------------------------------------------------------------------------
def _pos(v):
    for get in (lambda: (v.x(), v.y(), v.z()), lambda: (v.x, v.y, v.z), lambda: (v[0], v[1], v[2])):
        try:
            x, y, z = get()
            return (float(x), float(y), float(z))
        except Exception:
            pass
    return None


def _edge_ends(e):
    for a, b in (('v1', 'v2'), ('a', 'b'), ('start', 'end')):
        pa, pb = getattr(e, a, None), getattr(e, b, None)
        if pa is not None and pb is not None:
            pa, pb = _pos(pa), _pos(pb)
            if pa is not None and pb is not None:
                return pa, pb
    vs = _items(getattr(e, 'vertices', None))
    if len(vs) == 2:
        pa, pb = _pos(vs[0]), _pos(vs[1])
        if pa is not None and pb is not None:
            return pa, pb
    return None


def selected_lines(scene):
    out = []
    for e in _items(getattr(scene, 'selection', None)):
        if getattr(e, 'mesh', None) is not None or hasattr(e, 'loop'):
            continue
        vs = getattr(e, 'vertices', None)
        if vs is not None and not callable(vs) and len(_items(vs)) >= 3:
            continue
        ends = _edge_ends(e)
        if ends and v_len(v_sub(ends[0], ends[1])) > 1e-9:
            out.append(ends)
    return out


def soften_bends(mesh, max_angle=3.2):
    """Hides the lines between faces that all but carry straight on (the bits of a smooth curve, and the slight
    folds on a gradient). Real corners, and the lines round an arch, stay."""
    lim = math.cos(math.radians(max_angle))
    nrm = {}

    def normal(f):
        k = id(f)
        if k not in nrm:
            vs = getattr(f, 'vertices', None)
            vs = vs() if callable(vs) else vs
            n = _newell([_pos(q) for q in _items(vs)])
            ln = v_len(n)
            nrm[k] = (n[0] / ln, n[1] / ln, n[2] / ln) if ln > 1e-18 else None
        return nrm[k]
    n_ = 0
    for e in _items(getattr(mesh, 'edges', None)):
        try:
            fs = _items(getattr(e, 'faces', None))
            if len(fs) == 2:
                a, b = normal(fs[0]), normal(fs[1])
                if a and b and v_dot(a, b) >= lim:
                    e.soft = True
                    n_ += 1
        except Exception:
            continue
    return n_


def bend_info(L_, v, C):
    """What add_to_scene needs to know about a smooth curve."""
    if C is None or not C.get('whole'):
        return
    xs, W = C['xs'], L_.W
    at = []
    for i, x in enumerate(xs):
        m = C['mapper_for'](min(i, len(xs) - 2))
        at.append((m((x, 0.0, 0.0)), m((x, W, 0.0))))
    v['_bend_at'], v['_bend_w'] = at, W
    v['_bend_edge'] = round(min(L_.wt, W / 3.0) / 2.0 / W, 6)


def _paint_attrs(scene, name, rgb):
    """The face paint for a kind of piece: a material of its own in the document, set to rgb."""
    colour = (rgb[0] / 255.0, rgb[1] / 255.0, rgb[2] / 255.0)
    mname = "Eddy - Bridge " + name
    mats = getattr(scene, 'materials', None)
    if mats is not None:
        try:
            mat = mats.get(mname)
            if mat is None:
                from core.materials import Material
                mat = mats[mname] = Material(mname, color=colour, opacity=1.0)
            return dict(mat.face_attrs())
        except Exception as e:
            print("%s: colour: %s" % (PLUGIN_NAME, e))
    return {"color": colour}


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))


# ---------------------------------------------------------------------------
# Tool
# ---------------------------------------------------------------------------
class BridgesArchesTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+B"
    description = "Masonry arch bridges and viaducts: arches of any shape, skew arches, piers, cutwaters, " \
                  "parapets, wing walls - and arches filled in with door and window holes, like railway arches. " \
                  "And steel girder bridges: through, trough, box and deck girders on masonry abutments."

    _dialog = None

    def on_activate(self, viewport):
        dlg = BridgesArchesTool._dialog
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
        if not _ui_settings().get('mode'):
            _ui_settings_save(mode='expert' if isinstance(last, dict) else 'simple')   # new here: start in Simple
        if isinstance(last, dict):
            cur.update({k: last[k] for k in DEFAULTS if k in last})     # the last settings used
        dlg = BridgeDialog(cur, viewport, self)
        BridgesArchesTool._dialog = dlg

        def closed(*_):
            BridgesArchesTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)  # eddy-window
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    def build(self, dlg):
        v = dlg.values()
        _ui_settings_save(last_values={k: v[k] for k in DEFAULTS if k in v})
        scene = getattr(dlg.viewport, 'scene', None)
        if scene is None:
            return
        lines = selected_lines(scene)
        span, where, fitted = None, "at the middle of the model", ""
        v.pop('_path', None)
        try:
            if lines:
                # all the lines you selected, joined end to end (a straight and a curve, say)
                chain = [(p[0] / SCALE, p[1] / SCALE, p[2] / SCALE) for p in chain_lines(lines)]
                chain = [p for i, p in enumerate(chain)
                         if i == 0 or math.hypot(p[0] - chain[i - 1][0], p[1] - chain[i - 1][1]) > 1e-3]
                if v.get('line_rev'):
                    chain.reverse()
                if len(chain) < 2:
                    QMessageBox.information(dlg, PLUGIN_NAME, "The line you selected goes straight up - draw it "
                                                              "along the middle of the bridge, from end to end.")
                    return
                a, b = chain[0], chain[-1]
                run_ = sum(math.hypot(q[0] - p[0], q[1] - p[1]) for p, q in zip(chain[:-1], chain[1:]))
                ang = math.atan2(chain[1][1] - a[1], chain[1][0] - a[0])
                ca_, sa_ = math.cos(-ang), math.sin(-ang)
                local = [(ca_ * (p[0] - a[0]) - sa_ * (p[1] - a[1]), sa_ * (p[0] - a[0]) + ca_ * (p[1] - a[1]))
                         for p in chain]
                bent = len(local) > 2 and any(abs(q[1]) > 1.0 for q in local)
                if bent:
                    if v.get('kind') == 'steel':
                        QMessageBox.information(dlg, PLUGIN_NAME, "Steel bridges are built straight - this one "
                                                                  "goes from the start of your line to its end.")
                        ang = math.atan2(b[1] - a[1], b[0] - a[0])
                        run_ = math.hypot(b[0] - a[0], b[1] - a[1])
                    else:
                        v['_path'] = local
                        v['skew'] = 0.0
                if run_ < 1.0:
                    QMessageBox.information(dlg, PLUGIN_NAME, "The line you selected goes straight up - draw it "
                                                              "along the middle of the bridge, from end to end.")
                    return
                if v.get('fit_line', True):
                    n, P, A = max(1, _i(v, 'arches')), _f(v, 'pier_w'), _f(v, 'abut_len')
                    ends_ = sum((P / 2.0 if v.get(k_, 'abut') == 'half' and v.get('kind') != 'steel' else A)
                                for k_ in ('end_start', 'end_finish'))
                    span = (run_ - ends_ - (n - 1) * P) / n
                    if span < (1000.0 if v.get('kind') == 'steel' else 300.0):
                        QMessageBox.warning(dlg, PLUGIN_NAME, "The line is %.0f mm long - too short for %d arches "
                                                              "with %.0f mm piers and %.0f mm abutments. Fewer "
                                                              "arches, narrower piers or shorter abutments - or "
                                                              "untick 'Make it as long as the line'." % (
                                                                  run_, n, P, A))
                        return
                    for _it in range(3):                    # piers widened for the rings: fit again
                        try:
                            d_ = bridge_layout(v, span).L - run_
                        except Exception:
                            break
                        if abs(d_) < 0.5:
                            break
                        span -= d_ / n
                    if span < (1000.0 if v.get('kind') == 'steel' else 300.0):
                        QMessageBox.warning(dlg, PLUGIN_NAME, "The line is too short for %d arches with piers "
                                                              "wide enough for the arch rings - fewer arches or "
                                                              "fewer rings of bricks." % n)
                        return
                    fitted = " The span was worked out to fit the line: %.0f mm." % span
                L_ = bridge_layout(v, span)
                top_ = L_.Zd
                g_ = arch_grad(L_, v)
                if g_ is not None:
                    top_ = L_.Zd + g_.d(0.0)               # on a gradient, the deck at the start (low) end
                oz = a[2] - (top_ if v.get('line_at') == 'deck' else 0.0)
                place = (a[0], a[1], oz, ang)
                where = "along your line"
            else:
                L_ = bridge_layout(v)
                place = (-L_.L / 2.0, 0.0, 0.0, 0.0)
            parts, notes = bridge_pieces(L_, v, parts=True, infill=True)
            parts, n_sec, sec_note = section_parts(parts, L_, v)
            if sec_note:
                notes = list(notes) + [sec_note]
            parts, bed_note = bed_parts(parts, L_, v)
            if bed_note:
                notes = list(notes) + [bed_note]
            parts = curve_parts(parts, L_, v)
            bend_info(L_, v, curve_setup(L_, v))
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't work out the bridge:\n%s" % e)
            return
        steel = getattr(L_, 'kind', 'arch') == 'steel'
        if steel:
            top = "Bridge - steel %s, %d span%s" % (STEEL_NAMES[L_.steel], L_.n, "" if L_.n == 1 else "s")
        else:
            top = "Bridge - %d arch%s%s" % (L_.n, "" if L_.n == 1 else "es",
                                           " (viaduct)" if L_.n > 2 else "")
        n_made = self.add_to_scene(dlg.viewport, parts, top, world_mapper(L_, place), v,
                                   world_mapper(L_, place, skew=False))
        if n_made is None:
            return
        keep = {k: v[k] for k in DEFAULTS if k in v}
        keep['_span'] = L_.S
        keep['_place'] = list(place)
        keep['_path'] = v.get('_path')
        _ui_settings_save(last_bridge=keep)
        total = sum(len(b) for _k, b in parts)
        if steel:
            msg = ("Built a steel %s bridge of %d span%s %s: %.1f m long, %.1f m to rail level - %d pieces.%s" % (
                STEEL_NAMES[L_.steel], L_.n, "" if L_.n == 1 else "s", where, L_.L / 1000.0, L_.Zd / 1000.0,
                total, fitted))
            if v.get('gird_halves', True):
                msg += ("\nEach girder is in two halves, split down the web: lay each flat on its glue face, then "
                        "glue them together. Print the floor upside down (the plate on the bed).")
        else:
            msg = ("Built a bridge of %d arch%s %s: %.1f m long, %.1f m to the top of the deck - %d pieces.%s" % (
                L_.n, "" if L_.n == 1 else "es", where, L_.L / 1000.0, L_.Zd / 1000.0, total, fitted))
        if L_.skew:
            msg += " Skew %.1f degrees." % L_.skew
        C_ = curve_setup(L_, v)
        if C_ is not None:
            msg += " It follows your line" if C_.get('path') else " Curved to the %s, %.0f mm radius" % (
                v.get('curve_dir', 'left'), C_['R'])
            msg += ", turning %.1f degrees altogether" % abs(C_['angle'])
            if C_.get('whole'):
                msg += (" in a true curve, every piece bent smoothly round it. To print the roadway, walls and "
                        "parapets flat, tick 'Flatten bent pieces' in Scale Studio (Pieces page) and bend them to "
                        "fit. To brick the walls, use 'Straight between the piers' instead (Spans & piers page).")
            else:
                msg += (" - straight between the turns, each long piece cut where it turns (so each part prints flat "
                        "and takes its walling).")
        nr = len(getattr(L_, 'refuges', []))
        if nr:
            msg += ("\n%d refuge%s, each a piece of its own: glue its flat back to the face of the bridge, over the "
                    "gap in the parapet." % (nr, "" if nr == 1 else "s"))
        nf = sum(len(b) for k, b in parts if k == "Arch infill")
        if nf:
            msg += ("\n%d infill wall%s, the door and window holes cut - brick %s with Brick & Block Studio and put "
                    "Period Doors and Period Windows in the holes." % (nf, "" if nf == 1 else "s",
                                                                        "it" if nf == 1 else "them"))
        if n_sec:
            msg += ("\nMade in %d whole sections, cut through the middle of the piers. In Scale Studio's Pieces page "
                    "each section prints as ONE piece (everything in it together) - ready for a resin printer. Glue "
                    "the sections end to end at the piers." % n_sec)
        else:
            msg += "\n" + PRINT_NOTE
        if v.get('lining', True) and not steel and L_.shape != 'flat':
            msg += ("\nThe flat piece laid on the ground beside the start is the arch lining - print it and bend it "
                    "into the arches, or delete it (untick 'Arch lining' on the Arch page to leave it out).")
        probs = list(dict.fromkeys(L_.problems + notes))
        if probs:
            msg += "\n" + "\n".join(probs)
        dlg.show_report(msg, bad=bool(probs))

    def infill_only(self, dlg):
        v = dlg.values()
        _ui_settings_save(last_values={k: v[k] for k in DEFAULTS if k in v})
        last = _ui_settings().get('last_bridge')
        if not isinstance(last, dict) or '_place' not in last:
            QMessageBox.information(dlg, PLUGIN_NAME, "Build a bridge first - the infill is fitted to the last "
                                                      "bridge you built.")
            return
        if last.get('kind') == 'steel':
            QMessageBox.information(dlg, PLUGIN_NAME, "The last bridge you built is a steel girder bridge - "
                                                      "infill is for the arches of an arch bridge.")
            return
        gv = dict(DEFAULTS)
        gv.update({k: last[k] for k in DEFAULTS if k in last})
        gv['curve_style'] = last.get('curve_style', 'piers')
        gv.update({k: v[k] for k in INFILL_KEYS if k in v})
        if last.get('_path'):
            gv['_path'] = [tuple(q) for q in last['_path']]
            gv['skew'] = 0.0
        try:
            L_ = bridge_layout(gv, last.get('_span'))
            want, why = parse_fill(gv.get('fill', ''), L_.n)
            if not want:
                QMessageBox.information(dlg, PLUGIN_NAME, why or "Type which arches to fill on the Arch infill "
                                                                 "page (for example 2, 4 or all).")
                return
            parts, notes = bridge_pieces(L_, gv, parts=False, infill=True, fill_list=want)
            parts, _n, _note = section_parts(parts, L_, gv)
            parts = curve_parts(parts, L_, gv)
            bend_info(L_, gv, curve_setup(L_, gv))
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't work out the infill:\n%s" % e)
            return
        if not parts:
            QMessageBox.warning(dlg, PLUGIN_NAME, "\n".join(notes) or "No infill could be made.")
            return
        place = tuple(last['_place'])
        top = "Arch infill - added (arch%s %s)" % ("" if len(want) == 1 else "es", ", ".join(str(k) for k in want))
        if self.add_to_scene(dlg.viewport, parts, top, world_mapper(L_, place), gv) is None:
            return
        nf = sum(len(b) for _k, b in parts)
        msg = ("Added %d infill wall%s to arch%s %s of the last bridge you built, with this front. %s" % (
            nf, "" if nf == 1 else "s", "" if len(want) == 1 else "es", ", ".join(str(k) for k in want),
            PRINT_NOTE))
        notes = list(dict.fromkeys(notes))
        if notes:
            msg += "\n" + "\n".join(notes)
        dlg.show_report(msg, bad=bool(notes))

    def add_to_scene(self, viewport, parts, top_name, mapper, v, flat_mapper=None):
        """A top group (the bridge) holding a group for each piece - so every piece is one of its own
        for Scale Studio, and lies flat on the bed by itself."""
        stats = {'faces': 0, 'errors': 0, 'err': None}
        tol2 = 1e-4                                  # IngeTrazo joins corners this close itself
        paint = bool(v.get('paint', True))
        stone_ring = v.get('ring_style') == 'stone'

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

        def holder(Group, name, kids):
            try:
                h = Group(name=name)
                if hasattr(h, 'adopt'):
                    h.adopt(kids)
                else:
                    h.children = kids
                h.component = False
                return h
            except Exception:
                return None

        def mutate(scene):
            from core.mesh import Mesh
            from core.group import Group
            attrs = {}
            kinds = []
            loose = []
            # a smooth curve: the lines across the bridge where it turns, in the model (front end, back end)
            blines = []
            for a_, b_ in v.get('_bend_at') or []:
                p_, q_ = mapper(a_), mapper(b_)
                blines.append([round(c, 6) for c in (p_[0], p_[1], q_[0], q_[1])])
            for kind, pieces in parts:
                kids = []
                for name, typ, so in pieces:
                    # which way its outside looks, in the model - for Brick & Block Studio
                    out_ = getattr(so, 'outside', None) if getattr(so, 'wall', False) else None
                    pp_ = getattr(so, 'print_piece', None)
                    bend_ = getattr(so, 'bends', None)
                    if bend_:
                        ys_ = [p[1] for f in so.straight.faces for p in f]
                        bend_ = {'kind': bend_, 'at': [0, 1][(min(ys_) + max(ys_)) / 2.0 > v['_bend_w'] / 2.0]}
                    if out_ is not None:
                        o0, o1 = mapper((0.0, 0.0, 0.0)), mapper(out_)
                        out_ = [o1[i] - o0[i] for i in range(3)]
                    so = so.mapped(flat_mapper if (flat_mapper and getattr(so, 'flat_world', False)) else mapper)
                    mesh = Mesh()
                    verts = {}

                    def vx(q):
                        # the same corner worked out two ways can differ by a whisker and round differently,
                        # so the next-door values are looked at too
                        fs_ = [c / tol2 for c in q]
                        ks_ = [round(c) for c in fs_]
                        k = tuple(ks_)
                        near = [(a, a + (1 if c > a else -1)) if c != a else (a,) for c, a in zip(fs_, ks_)]
                        for x_ in near[0]:
                            for y_ in near[1]:
                                for z_ in near[2]:
                                    w_ = verts.get((x_, y_, z_))
                                    if w_ is not None and max(abs(w_.x() - q[0]), abs(w_.y() - q[1]), abs(w_.z() - q[2])) < tol2:
                                        return w_
                        verts[k] = VertexWrapper(*q)
                        return verts[k]
                    made = 0
                    for fi, pts in enumerate(so.faces):
                        try:
                            hs = [[vx(q) for q in h] for h in so.holes.get(fi, ())]
                            pts = [vx(q) for q in pts]
                            pts = [q for k_, q in enumerate(pts) if q is not pts[k_ - 1]]
                            if len({id(q) for q in pts}) < 3:
                                continue                      # squashed to nothing where a cut met a corner
                            if hs:
                                try:
                                    mesh.add_face(pts, hs)
                                except TypeError:
                                    f_ = mesh.add_face(pts)
                                    for h in hs:
                                        mesh.add_hole(f_, h)
                            else:
                                mesh.add_face(pts)
                            made += 1
                        except Exception as e:
                            stats['errors'] += 1
                            stats['err'] = e
                    if not made:
                        continue
                    stats['faces'] += made
                    if v.get('_bend_at') and not getattr(so, 'flat_world', False):
                        soften_bends(mesh)               # no lines showing where it's bent
                    if paint:
                        pn, rgb = STONE_RING if (typ == 'ring' and stone_ring) else PAINT.get(typ, PAINT['face'])
                        if pn not in attrs:
                            attrs[pn] = _paint_attrs(scene, pn, rgb)
                        for f_ in _items(getattr(mesh, 'faces', None)):
                            try:
                                a_ = dict(getattr(f_, 'attrs', None) or {})
                                a_.update(attrs[pn])
                                f_.attrs = a_
                            except Exception:
                                pass
                    g = make_group(Group, mesh, name)
                    g.component = False
                    try:
                        if not isinstance(getattr(g, 'ext', None), dict):
                            g.ext = {}
                        if out_ is not None:
                            g.ext[OUTSIDE_KEY] = out_      # Brick & Block Studio walls this face
                        else:
                            g.ext[NOT_WALL_KEY] = True     # hidden or not a wall: no walling on it
                        if bend_:
                            g.ext[BENDS_KEY] = dict(bend_, lines=blines, edge=v['_bend_edge'])
                        if pp_:
                            g.ext[PRINT_PIECE_KEY] = pp_   # Scale Studio prints its whole section as one
                    except Exception:
                        pass
                    kids.append(g)
                # straight in the bridge's group, not grouped by kind: each piece is a piece on its own
                # for Scale Studio (four wing walls at different angles can't lie flat as one)
                loose += kids
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be created (%s)." % stats['err'])
            top = holder(Group, top_name, kinds + loose)
            for g in ([top] if top is not None else kinds + loose):
                _ed3d_organise(scene, g)
                # a group holding others goes straight in the list (as Subframe and Brick & Block do)
                if hasattr(scene, 'add_group') and top is None and g in loose:
                    scene.add_group(g)
                else:
                    scene.groups.append(g)
        try:
            viewport.history.execute(SnapshotImport(mutate))
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add the bridge:\n%s" % e)
            return None
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        if stats['errors']:
            print("%s: %d faces couldn't be made (%s)" % (PLUGIN_NAME, stats['errors'], stats['err']))
        return stats['faces']


def run(viewport=None):
    BridgesArchesTool().on_activate(viewport)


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


# Other plugins look for this one as "ed3d_bridges_arches". IngeTrazo loads a plugin installed from its
# Extensions window under its catalogue name instead, so it's also put under that name here.
try:
    import sys as _ed3d_sys
    if __name__ != "ed3d_bridges_arches" and _ed3d_sys.modules.get(__name__) is not None:
        _ed3d_sys.modules.setdefault("ed3d_bridges_arches", _ed3d_sys.modules[__name__])
except Exception:
    pass
