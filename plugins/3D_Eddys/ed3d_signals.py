# SPDX-License-Identifier: GPL-3.0-or-later
# 3D Railway Signals for IngeTrazo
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
3D Railway Signals - UK, USA and German semaphore and colour light signals for IngeTrazo, ready to light.

Select a flat face (the ground, the ballast, a platform) and click Build: the signal stands on
it, facing along the face's long side (Turn swings it round). Nothing selected: it goes at the
origin, facing you in the front view.

  * Semaphores: upper quadrant or lower quadrant (GWR), home (square end, red with a white
    stripe) or distant (fishtail, yellow with a black chevron), on or off. Wood, concrete,
    tubular steel or lattice posts with a ball and spike, pointed or flat finial. A distant arm
    below the home, and bracket signals with 2 or 3 dolls.
  * Colour lights: 2, 3 or 4 aspect heads with hoods, a backplate and its white border,
    junction indicators (feathers), a route (theatre) indicator and a position light.
  * Ground signals: position light and disc.
  * USA: semaphores with 3 positions (absolute, permissive and distant arms), target and
    searchlight colour lights with 1 to 3 heads, and dwarf signals.
  * Germany: Hp semaphores with the round-ended arm (and a second arm for Hp 2), the round Vr
    distant disc that folds flat, Ks light signals (main, multi-section and distant) with Zs 3,
    Zs 3v and the Mastschild, and the Sh 0 shunting disc.
  * Gantries straddling up to 6 tracks on two legs, and cantilevers reaching out over them from
    one leg: lattice girder, walkway and handrails on top, a ladder, and a colour light head
    (UK, USA or German) hanging over each track on a hollow hanger for the wires.
  * Semaphore gantries with a doll and its arms over each track; girders as a lattice box, a
    single modern truss or a plate girder; heads hanging below or standing on the front.
  * Banner repeaters, and lineside signs: round speed signs, speed boards, whistle and stop
    boards, or your own words, with raised lettering.
  * Ladders, platforms with handrails, balance weight levers, number plates, bases.
  * Ready to light: every lamp has a pocket for an LED (sized for your scale - 0402 or 0603
    SMD, 1.8 mm or 3 mm), and the posts are hollow with an opening behind each lamp, so the
    wires go straight into the post and down through the base.
  * Each part a piece of its own, so each can be coloured and printed on its own.
    Ctrl+Alt+Shift+Q.

Sizes are real-world mm: Scale Studio takes it down to your model scale. The model scale picked
here only sizes the LED pockets, the wire hole and the thinnest parts, so they come out right
once Scale Studio has scaled it.
"""

import math
import os
import json
from tools.base import Tool
from core.history import SnapshotImport
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QVector3D
from PySide6.QtWidgets import (QDialog, QVBoxLayout, QHBoxLayout, QFormLayout, QComboBox, QCheckBox,
                               QDoubleSpinBox, QSpinBox, QPushButton, QLabel, QMessageBox, QWidget,
                               QInputDialog, QTabWidget, QLineEdit)

PLUGIN_NAME = "3D Railway Signals"
VERSION = "3.6"  # 3.6: a note on the Lineside page for lever frames - the levers pivot on a metal pin (brass, nickel silver or steel wire) that you push through, and how to fit it; 3.5: the lever frame is built without any faces that have holes in them (the bed is made of strips between the slots, the pivot holes are square and made from solid pieces round them), so slicers no longer show errors in the frame; 3.4: lever frames always have the pivot hole through every lever's boss and the frame ends (the levers print on their own, so they go on a pin), and the pin size can always be set; 3.3: lever frames - the catch handle is joined to the back of the lever handle with its catch rod running down the lever (it no longer floats), each lever has a round boss at its foot on a pivot shaft through the frame, and "Working levers" puts a hole through the bosses and frame ends for a pivot pin, with a tail below each lever holed for a wire to a servo; 3.2: windows fit small (laptop) screens - if a window is too tall it scrolls, so the buttons can always be reached; 3.1: the steel bearers under troughing on spaced-out posts are one solid bearer from post to post, not a bit under each section; 3.0: the troughing is left empty for real cable (no modelled cables); 2.9: the cables in the troughing are round, a mix of sizes with a few lying on top, instead of square bars that looked like a block; 2.8: troughing sections butt up tight, each section, lid and post is its own piece (so it lies flat to print), posts go right down to the ground, and "a post every" so many sections with steel bearers to span gaps; 2.7: troughing along a line meets on a proper mitre at gentle bends and where it goes up or down (a junction box only at sharp bends, over 30 degrees), with a post under every joint; 2.6: cable troughing can follow a line you draw - up and over things in the way, round any bends (a junction box at each one); 2.5: concrete cable troughing - sections with lids in a rebate, straight, round a corner or at a T junction box, on the ground, sunk in it or on posts, with cables inside and lids left off; 2.4: a Signals tab in 3D Show / Hide; each coloured piece stays whole in 3D Scale Studio; letters R to X on the Key for the Gantry and Sign sizes; 2.3: working ground discs, banners and Sh discs (pin through the case, crank and wire behind); shunting signals beside each head on gantries; signal box lever frames and point rodding; 2.2: working arms - a hole through the arm and bracket for a pivot pin and one in the spectacle for the wire to a servo, with a Working arm page showing how; 2.1: bracket signals get a lever and down rod for each doll's arm (up the post, along under the bracket, up the doll and across to the arm); ladder and handrail thickness on the Extras page, for thinner resin prints; 2.0: LED pockets fit far better: they are checked by their real shape, and pockets too close together become one pocket behind both lamps, so 0402s fit N scale position lights; 1.9: USA and German presets for gantries, cantilevers, semaphore gantries and lineside signs, and the German Lf 6 speed triangle; 1.8: an LED too big for a lamp at your scale no longer breaks it - a red warning on the LEDs page as soon as you pick it, a question before building, and the pocket made as big as fits, saying which LEDs suit; picking a preset starts afresh (keeping the railway, scale and LEDs), so nothing is left over from the last one; 1.7: the preview paints letters, lenses, rings and stripes after the face they stand on, so none go missing when the sign is turned; 1.6: the down rod now runs up the side of the post to a crank on the arm's spectacle (one lever and rod for each arm); the presets list only shows the picked railway's; 1.5: route indicators and Zs 3 show a letter or number in lit dots; signal number plates with the number on (white on black); UK position lights in their proper slanted case, with the current two-red, yellow (shunt ahead) and limit of shunt kinds; square banner repeaters with a full bar, and a green one; differential, diverging (arrow board) and yellow enhanced speed signs; OFF indicators; 1.4: semaphore gantries (dolls on the girder), heads standing on the front of the girder, truss and plate girders, banner repeaters and lineside signs (round speed signs, speed boards, whistle and stop boards, your own words); 1.3: gantries that straddle the tracks (2 legs) and cantilevers that reach out over them (1 leg), with a colour light head hanging over each track; 1.2: USA and German signals as well as UK - pick the railway at the top; 1.1: 1:80 at the top of the scales and picked to start with; the ladder comes up through a hatch in the platform, with its sides carried on up as handholds; 1.0: UK signals - semaphores (upper and lower quadrant, home and distant, on or off, bracket signals with 2 or 3 dolls), colour lights (2, 3 and 4 aspect, feathers, route indicator, position light) and ground signals (position light and disc); LED pockets sized for your scale and hollow posts for the wires

SCALE = 0.001            # sizes are in mm; IngeTrazo stores geometry in metres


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
MAKES = [("sema", "Semaphore signal"), ("bracket", "Semaphore bracket signal (2 or 3 arms)"),
         ("colour", "Colour light signal"), ("ground", "Ground signal"),
         ("gantry", "Gantry over the tracks (2 legs)"), ("cantilever", "Cantilever over the tracks (1 leg)"),
         ("sema_gantry", "Semaphore gantry (dolls on a girder)"), ("sign", "Lineside sign (speed, whistle, stop...)"),
         ("frame", "Signal box lever frame"), ("rodding", "Point rodding (rods on stools)"),
         ("trough", "Cable troughing (concrete)")]
TR_SHAPES = [("line", "Follow a line I've drawn (select it first)"), ("straight", "Straight run"), ("bend", "Corner (L): a junction box with two runs"),
             ("tee", "Junction (T): a junction box with three runs")]
TR_SUPPORTS = [("ground", "Laid on the ground"), ("buried", "Sunk in the ground (lids just showing)"),
               ("posts", "Raised on concrete posts")]
HEAD_MOUNTS = [("hang", "Hanging below the girder"), ("front", "Standing on the front of the girder")]
GIRDERS = [("box", "Lattice box girder"), ("truss", "Single truss (modern)"), ("plate", "Plate girder")]
SIGN_ARROWS = [("left", "Arrow points left"), ("right", "Arrow points right")]
SIGN_KINDS = [("speed_round", "Round speed sign (red ring)"), ("speed_diff", "Differential speed sign (40 over 70)"),
              ("speed_div", "Diverging speed sign (arrow board above)"),
              ("speed_board", "Speed board (white numbers on black)"), ("off_ind", "OFF indicator (lit box)"),
              ("triangle", "Speed announcement triangle (yellow, point down)"),
              ("whistle", "Whistle board (W)"), ("stop", "Stop board"), ("custom_round", "Round, my own words"),
              ("custom_rect", "Oblong, my own words")]
CANT_SIDE = [("right", "The tracks are to the right of the leg"), ("left", "The tracks are to the left of the leg")]
COUNTRIES = [("uk", "UK"), ("us", "USA"), ("de", "Germany")]
CNAME = {'uk': "UK", 'us': "USA", 'de': "German"}
QUADRANTS = [("upper", "Upper quadrant (arm goes up)"), ("lower", "Lower quadrant (arm drops - GWR)")]
ARMS = [("home", "Home (square end, red, white stripe)"), ("distant", "Distant (fishtail, yellow, black chevron)")]
STATES = [("on", "On (danger / caution)"), ("off", "Off (clear)")]
POSTS = [("wood", "Wooden post (tapered)"), ("concrete", "Concrete post (tapered)"),
         ("steel", "Tubular steel post"), ("lattice", "Lattice post")]
FINIALS = [("ball", "Ball and spike"), ("pointed", "Pointed cap"), ("flat", "Flat cap")]
MAIN_DOLL = [("left", "Left"), ("middle", "Middle"), ("right", "Right")]
ASPECTS = [(2, "2 aspect"), (3, "3 aspect"), (4, "4 aspect")]
TWO_KIND = [("home", "Red and green (stop signal)"), ("distant", "Yellow and green (distant)")]
FEATHERS = [("none", "None"), ("45", "At 45 degrees"), ("level", "Level")]
GROUNDS = [("pl", "Position light (red and white, pre-1996)"), ("pl_modern", "Position light (two red, current)"),
           ("pl_yellow", "Yellow position light (shunt ahead)"), ("los", "Limit of shunt (two red)"),
           ("disc", "Disc (shunt signal)"), ("banner", "Banner repeater (on a post)"),
           ("banner_green", "Banner repeater, green (off)")]

# the same settings for the USA and Germany
US_QUADRANTS = [("upper", "Upper quadrant (3 positions)")]
US_ARMS = [("home", "Absolute (square end, red, white stripe)"), ("permissive", "Permissive (pointed end, red, white stripe)"),
           ("distant", "Distant (pointed end, yellow, black stripe)")]
US_STATES = [("on", "Stop (level)"), ("caution", "Approach (45 degrees up)"), ("off", "Clear (straight up)")]
US_ASPECTS = [(1, "Searchlight (one light)"), (2, "2 light target"), (3, "3 light target (green, yellow, red)")]
US_GROUNDS = [("dwarf2", "Dwarf, 2 lights"), ("dwarf3", "Dwarf, 3 lights")]
DE_QUADRANTS = [("upper", "The arm goes up")]
DE_ARMS = [("home", "Hp main signal (red and white arm, round end)"), ("distant", "Vr distant signal (round yellow disc)")]
DE_STATES = [("on", "Hp 0 - Halt (arm level, disc upright)"), ("off", "Hp 1 - Fahrt (arm up, disc folded flat)"),
             ("slow", "Hp 2 - Langsamfahrt (both arms up)")]
DE_ASPECTS = [(2, "Ks main signal (red over green)"), (3, "Ks multi-section signal (red, green, yellow)"),
              (5, "Ks distant signal (green and yellow side by side)")]
DE_GROUNDS = [("sh", "Sh 0 shunting disc (black bar on white)")]
COUNTRY_OPTS = {
    'quadrant': {'uk': QUADRANTS, 'us': US_QUADRANTS, 'de': DE_QUADRANTS},
    'arm': {'uk': ARMS, 'us': US_ARMS, 'de': DE_ARMS},
    'state': {'uk': STATES, 'us': US_STATES, 'de': DE_STATES},
    'aspects': {'uk': ASPECTS, 'us': US_ASPECTS, 'de': DE_ASPECTS},
    'ground': {'uk': GROUNDS, 'us': US_GROUNDS, 'de': DE_GROUNDS},
}


def fit_country(v):
    """A copy of the settings with anything that doesn't belong to the picked railway swapped for
    its first choice (a UK preset's arm when the USA is picked, say)."""
    v = dict(v)
    c = v.get('country', 'uk')
    if c not in CNAME:
        c = v['country'] = 'uk'
    for key, per in COUNTRY_OPTS.items():
        opts = [o[0] for o in per[c]]
        if v.get(key) not in opts:
            v[key] = opts[0]
    return v

# (key, label, real mm per model mm, LED that suits it, wire hole in model mm)
SCALES = [("80", "1:80 (my scale)", 80.0, "0603", 1.0), ("N", "N (1:148)", 148.0, "0402", 0.8), ("N160", "N (1:160)", 160.0, "0402", 0.8),
          ("TT", "TT (1:120)", 120.0, "0402", 0.8), ("OO", "OO (1:76.2)", 76.2, "0603", 1.0),
          ("HO", "HO (1:87)", 87.0, "0603", 1.0), ("S", "S (1:64)", 64.0, "0603", 1.0),
          ("O", "O (1:43.5)", 43.5, "1.8", 1.5), ("O48", "O (1:48)", 48.0, "1.8", 1.5),
          ("G1", "Gauge 1 (1:32)", 32.0, "3", 2.0), ("G", "G (1:22.5)", 22.5, "3", 2.0)]
LEDS = [("auto", "The usual one for my scale"), ("0402", "0402 SMD (1.0 x 0.5 mm)"),
        ("0603", "0603 SMD (1.6 x 0.8 mm)"), ("0805", "0805 SMD (2.0 x 1.25 mm)"),
        ("1.8", "1.8 mm round"), ("3", "3 mm round"), ("5", "5 mm round")]
# (shape, length, width, how deep it goes) in model mm
LED_DIM = {"0402": ("rect", 1.0, 0.5, 0.4), "0603": ("rect", 1.6, 0.8, 0.6), "0805": ("rect", 2.0, 1.25, 0.8),
           "1.8": ("round", 1.8, 1.8, 2.6), "3": ("round", 3.0, 3.0, 4.5), "5": ("round", 5.0, 5.0, 7.0)}
CLEAR = 0.1              # model mm of room round each LED

DEFAULTS = dict(kind='sema', country='uk', quadrant='upper', arm='home', state='on', off_angle=45.0,
                distant_below=False, post='wood', finial='ball', base=True,
                post_h=7600.0, arm_down=900.0, post_wb=300.0, post_wt=200.0, steel_dia=220.0,
                arm_len=1500.0, arm_w=300.0, arm_t=25.0, lamp_drop=380.0, dist_gap=1800.0, glass=False,
                dolls=2, main_doll='left', bracket_h=5000.0, doll_h=2600.0, doll_short=1800.0, doll_sp=1400.0,
                aspects=3, two_kind='home', low=False, head_h=3800.0, lens=200.0, pitch=330.0, hood=250.0,
                backplate=True, border=True, feather_l='none', feather_r='none', theatre=False, pos_light=False,
                ground='pl', ground_h=300.0,
                ladder=True, platform=True, handrail=True, lever=True, number_plate=True, turn=0.0,
                leds=True, model_scale='80', led='auto', bore=0.0, minp=0.5, heads=1, zs3v=False,
                tracks=3, track_sp=4000.0, gantry_h=6000.0, leg_off=2500.0, girder_d=900.0, cant_side='right',
                head_mount='hang', girder='box', sign_kind='speed_round', sign_text='70', sign_size=600.0,
                sign_up=1500.0, route_text='', plate_text='', sign_arrow='left', sign_yellow=False, ladder_pc=100.0, working=False, pin_d=0.5, wire_d=0.4, gan_shunt=False,
                frame_text='RRYBBUBRRYW', frame_work=False, frame_pin=0.5, rods=4, rod_len=10000.0,
                tr_w=300.0, tr_h=220.0, tr_t=45.0, tr_lid=40.0, tr_len=1000.0, tr_n=6, tr_open=1, tr_up=500.0,
                tr_shape='line', tr_support='ground', tr_cables=False, tr_every=1)

PRESETS = [
    ("Upper quadrant home, wooden post", dict(kind='sema', quadrant='upper', arm='home', post='wood', finial='ball',
                                              distant_below=False, post_h=7600.0)),
    ("Upper quadrant home with a distant below", dict(kind='sema', quadrant='upper', arm='home', post='steel',
                                                      finial='flat', distant_below=True, post_h=9000.0)),
    ("GWR lower quadrant home", dict(kind='sema', quadrant='lower', arm='home', post='wood', finial='ball',
                                     arm_len=1500.0, post_h=7600.0)),
    ("Lattice post distant", dict(kind='sema', quadrant='upper', arm='distant', post='lattice', finial='pointed')),
    ("Bracket signal, 2 dolls", dict(kind='bracket', dolls=2, main_doll='left', quadrant='upper')),
    ("Bracket signal, 3 dolls", dict(kind='bracket', dolls=3, main_doll='middle', quadrant='upper')),
    ("4 aspect colour light", dict(kind='colour', aspects=4, feather_l='none', feather_r='none', theatre=False)),
    ("3 aspect with a left feather", dict(kind='colour', aspects=3, feather_l='45', feather_r='none')),
    ("3 aspect with route indicator and position light", dict(kind='colour', aspects=3, theatre=True,
                                                               pos_light=True)),
    ("2 aspect distant", dict(kind='colour', aspects=2, two_kind='distant')),
    ("Ground position light", dict(kind='ground', ground='pl')),
    ("Ground disc", dict(kind='ground', ground='disc')),
    ("Gantry over 3 tracks, 4 aspect heads", dict(kind='gantry', tracks=3, aspects=4, post='lattice')),
    ("Cantilever over 2 tracks", dict(kind='cantilever', tracks=2, aspects=3, post='steel')),
    ("USA: signal bridge over 3 tracks", dict(country='us', kind='gantry', tracks=3, aspects=1, heads=2,
                                              post='lattice')),
    ("Germany: Ks gantry over 2 tracks", dict(country='de', kind='gantry', tracks=2, aspects=2, theatre=True,
                                              post='lattice', track_sp=4500.0)),
    ("Semaphore gantry over 3 tracks", dict(kind='sema_gantry', tracks=3, arm='home', distant_below=True,
                                            post='lattice', girder='plate', doll_h=4500.0, gantry_h=5500.0)),
    ("Modern gantry, heads on the front", dict(kind='gantry', tracks=2, aspects=4, feather_l='45', girder='truss',
                                               head_mount='front', post='steel', steel_dia=300.0)),
    ("Modern cantilever, head on top", dict(kind='cantilever', tracks=1, aspects=3, girder='plate', head_mount='front',
                                            post='steel', steel_dia=300.0)),
    ("Banner repeater", dict(kind='ground', ground='banner', ground_h=2400.0)),
    ("Working ground disc (pin and wire)", dict(kind='ground', ground='disc', working=True)),
    ("Working upper quadrant home (pin and wire)", dict(kind='sema', quadrant='upper', arm='home', post='wood',
                                                        working=True)),
    ("Gantry with shunting signals", dict(kind='gantry', tracks=2, aspects=4, gan_shunt=True, post='lattice')),
    ("Lever frame, 12 levers", dict(kind='frame', frame_text="RRYBBUbRrYWK")),
    ("Point rodding, 4 rods", dict(kind='rodding', rods=4, rod_len=10000.0)),
    ("Cable troughing along a line I've drawn", dict(kind='trough', tr_shape='line')),
    ("Cable troughing, small, on the ground", dict(kind='trough', tr_w=250.0, tr_h=160.0, tr_t=35.0, tr_lid=35.0,
                                                   tr_shape='straight')),
    ("Cable troughing, large, with a T junction", dict(kind='trough', tr_w=500.0, tr_h=300.0, tr_t=60.0, tr_lid=50.0,
                                                       tr_shape='tee', tr_n=4)),
    ("Cable troughing on posts, round a corner", dict(kind='trough', tr_shape='bend', tr_support='posts', tr_n=4)),
    ("Cable troughing across a gap (steel bearers)", dict(kind='trough', tr_shape='line', tr_support='posts',
                                                          tr_every=4)),
    ("Cable troughing sunk in the ground", dict(kind='trough', tr_support='buried', tr_open=0, tr_cables=False,
                                                tr_shape='straight')),
    ("Limit of shunt", dict(kind='ground', ground='los')),
    ("Yellow position light (shunt ahead)", dict(kind='ground', ground='pl_yellow')),
    ("Modern 2 aspect with its number (ES 692)", dict(kind='colour', aspects=2, backplate=False, hood=450.0,
                                                      number_plate=True, plate_text="ES\n692", platform=False,
                                                      head_h=3200.0)),
    ("3 aspect, route indicator A, position light", dict(kind='colour', aspects=3, theatre=True, route_text="A",
                                                         pos_light=True, number_plate=True, plate_text="HE\n2")),
    ("Differential speed sign 40 / 70", dict(kind='sign', sign_kind='speed_diff', sign_text="40\n70")),
    ("Diverging speed sign 40, arrow left", dict(kind='sign', sign_kind='speed_div', sign_text="40", sign_arrow='left')),
    ("Enhanced speed sign 125 (yellow)", dict(kind='sign', sign_kind='speed_round', sign_text="125", sign_yellow=True)),
    ("OFF indicator", dict(kind='sign', sign_kind='off_ind', sign_size=700.0, sign_up=2500.0)),
    ("Round speed sign 70", dict(kind='sign', sign_kind='speed_round', sign_text='70')),
    ("Speed board 40", dict(kind='sign', sign_kind='speed_board', sign_text='40')),
    ("Whistle board", dict(kind='sign', sign_kind='whistle')),
    ("Stop board", dict(kind='sign', sign_kind='stop', sign_size=900.0)),
    ("USA: cantilever over 2 tracks", dict(country='us', kind='cantilever', tracks=2, aspects=3, post='steel',
                                           steel_dia=350.0, girder='box', track_sp=4300.0)),
    ("USA: semaphore bridge over 2 tracks", dict(country='us', kind='sema_gantry', tracks=2, arm='home', state='caution',
                                                 post='lattice', girder='plate', track_sp=4300.0, doll_h=4000.0)),
    ("USA: speed sign 40", dict(country='us', kind='sign', sign_kind='custom_rect', sign_text="40", sign_size=600.0)),
    ("USA: whistle post", dict(country='us', kind='sign', sign_kind='whistle', sign_size=450.0, sign_up=1800.0)),
    ("USA: yard limit sign", dict(country='us', kind='sign', sign_kind='custom_rect', sign_text="YARD\nLIMIT",
                                  sign_size=900.0)),
    ("USA: absolute semaphore at approach", dict(country='us', kind='sema', arm='home', state='caution', post='steel',
                                                 finial='pointed', steel_dia=220.0, post_h=8000.0)),
    ("USA: permissive semaphore", dict(country='us', kind='sema', arm='permissive', state='on', post='steel',
                                       finial='pointed')),
    ("USA: 3 light target signal", dict(country='us', kind='colour', aspects=3, heads=1, backplate=True, hood=250.0)),
    ("USA: 2 head searchlight signal", dict(country='us', kind='colour', aspects=1, heads=2, backplate=True)),
    ("USA: dwarf signal", dict(country='us', kind='ground', ground='dwarf3')),
    ("USA: lever frame", dict(country='us', kind='frame', frame_text="RRBBRRBB")),
    ("USA: point rodding", dict(country='us', kind='rodding', rods=3)),
    ("USA: signal bridge with dwarfs", dict(country='us', kind='gantry', tracks=2, aspects=3, gan_shunt=True,
                                            post='lattice', track_sp=4300.0)),
    ("Germany: Hp main signal with a second arm", dict(country='de', kind='sema', arm='home', distant_below=True,
                                                       state='slow', post='lattice', finial='flat', post_h=9000.0)),
    ("Germany: Vr distant disc", dict(country='de', kind='sema', arm='distant', state='on', post='lattice',
                                      finial='flat', post_h=4500.0, arm_down=600.0, lever=False)),
    ("Germany: Ks main signal with Zs 3", dict(country='de', kind='colour', aspects=2, theatre=True,
                                               number_plate=True)),
    ("Germany: Ks multi-section signal", dict(country='de', kind='colour', aspects=3, number_plate=True)),
    ("Germany: Ks distant signal", dict(country='de', kind='colour', aspects=5)),
    ("Germany: Sh 0 shunting disc", dict(country='de', kind='ground', ground='sh')),
    ("Germany: working Sh disc (pin and wire)", dict(country='de', kind='ground', ground='sh', working=True)),
    ("Germany: lever frame", dict(country='de', kind='frame', frame_text="RRBBRRBBU")),
    ("Germany: point rodding (Drahtzug)", dict(country='de', kind='rodding', rods=4)),
    ("Germany: cable trough (Kabelkanal)", dict(country='de', kind='trough', tr_w=400.0, tr_h=250.0, tr_t=50.0,
                                                                 tr_shape='line')),
    ("Germany: Ks cantilever over 2 tracks", dict(country='de', kind='cantilever', tracks=2, aspects=3, theatre=True,
                                                  post='steel', steel_dia=350.0, track_sp=4500.0)),
    ("Germany: semaphore gantry (Hp) over 2 tracks", dict(country='de', kind='sema_gantry', tracks=2, arm='home',
                                                          state='off', post='lattice', girder='box', track_sp=4500.0,
                                                          doll_h=4500.0)),
    ("Germany: Lf 6 speed announcement (8)", dict(country='de', kind='sign', sign_kind='triangle', sign_text="8",
                                                  sign_size=900.0, sign_up=1800.0)),
    ("Germany: Lf 7 speed sign (8)", dict(country='de', kind='sign', sign_kind='custom_rect', sign_text="8",
                                          sign_size=600.0, sign_up=1800.0)),
    ("Germany: whistle board (P)", dict(country='de', kind='sign', sign_kind='custom_rect', sign_text="P",
                                        sign_size=500.0, sign_up=1800.0)),
    ("Germany: stopping board (H)", dict(country='de', kind='sign', sign_kind='speed_board', sign_text="H",
                                         sign_size=500.0, sign_up=1800.0)),
]
for _n, _d in PRESETS:
    _d.setdefault('country', 'uk')

UI_FILE = os.path.join(os.path.expanduser("~"), ".ingetrazo_signals.json")
PRESETS_DIR = os.path.join(os.path.expanduser("~"), "Documents", "IngeTrazo Presets", "Signals")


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


def scale_info(v):
    """(real mm per model mm, LED key, wire hole in model mm) for the picked model scale."""
    row = next((s for s in SCALES if s[0] == v.get('model_scale')), SCALES[0])
    led = v.get('led', 'auto')
    if led not in LED_DIM:
        led = row[3]
    bore = float(v.get('bore', 0.0) or 0.0)
    if bore <= 0:
        bore = row[4]
    return row[2], led, bore, row[1]


# ---------------------------------------------------------------------------
# Solids, in the signal's own mm: x across (to the driver's right), y up, z towards the
# driver. A solid is a list of faces (outer points, [holes]).
# ---------------------------------------------------------------------------
def circle(cx, cy, r, n=24, a0=0.0):
    return [(cx + r * math.cos(a0 + 2 * math.pi * k / n), cy + r * math.sin(a0 + 2 * math.pi * k / n))
            for k in range(n)]


def rect(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def rrect(x0, x1, y0, y1, r, n=6):
    r = min(r, (x1 - x0) / 2 - 1e-6, (y1 - y0) / 2 - 1e-6)
    if r <= 1e-6:
        return rect(x0, x1, y0, y1)
    pts = []
    for cx, cy, a in ((x1 - r, y0 + r, -90.0), (x1 - r, y1 - r, 0.0), (x0 + r, y1 - r, 90.0), (x0 + r, y0 + r, 180.0)):
        for k in range(n + 1):
            ang = math.radians(a + 90.0 * k / n)
            pts.append((cx + r * math.cos(ang), cy + r * math.sin(ang)))
    return pts


def hull2(pts):
    """The convex hull of 2D points, anticlockwise."""
    P = sorted(set((round(p[0], 6), round(p[1], 6)) for p in pts))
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


def rot2(p, a, c=(0.0, 0.0)):
    ca, sa = math.cos(a), math.sin(a)
    x, y = p[0] - c[0], p[1] - c[1]
    return (c[0] + x * ca - y * sa, c[1] + x * sa + y * ca)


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


def vprism(outer_xz, holes_xz, y0, y1):
    """A solid standing up: a plan outline (x, z) between heights y0 and y1."""
    s = prism([(x, -z) for x, z in outer_xz], [[(x, -z) for x, z in h] for h in (holes_xz or [])], y0, y1)
    if s is None:
        return None
    return xform(s, lambda p: (p[0], p[2], -p[1]))


def box(x0, x1, y0, y1, z0, z1):
    return prism(rect(x0, x1, y0, y1), [], z0, z1)


def xform(solid, f):
    if solid is None:
        return None
    return [([f(p) for p in o], [[f(p) for p in h] for h in hs]) for o, hs in solid]


def move(solid, dx, dy, dz):
    return xform(solid, lambda p: (p[0] + dx, p[1] + dy, p[2] + dz))


def rot_z(solid, a, cx, cy):
    """Turned by a (radians, anticlockwise seen from the front) about an axis through (cx, cy)."""
    ca, sa = math.cos(a), math.sin(a)
    return xform(solid, lambda p: (cx + (p[0] - cx) * ca - (p[1] - cy) * sa,
                                   cy + (p[0] - cx) * sa + (p[1] - cy) * ca, p[2]))


def _orient(outer, holes, want):
    n = _newell(outer)
    if v_dot(n, want) < 0:
        outer = list(reversed(outer))
        n = v_mul(n, -1.0)
    hs = []
    for h in holes:
        if v_dot(_newell(h), n) > 0:
            h = list(reversed(h))
        hs.append(h)
    return (outer, hs)


def convex_solid(faces):
    """Faces of a convex solid, each turned to face away from its middle."""
    pts = [p for o, _h in faces for p in o]
    c = v_mul((sum(p[0] for p in pts), sum(p[1] for p in pts), sum(p[2] for p in pts)), 1.0 / len(pts))
    out = []
    for o, hs in faces:
        fc = v_mul((sum(p[0] for p in o), sum(p[1] for p in o), sum(p[2] for p in o)), 1.0 / len(o))
        out.append(_orient(o, hs, v_sub(fc, c)))
    return out


def hexa(b, t):
    """A six-sided solid from its bottom four corners and top four (in the same order)."""
    faces = [(list(b), []), (list(t), [])]
    for i in range(4):
        faces.append(([b[i], b[(i + 1) % 4], t[(i + 1) % 4], t[i]], []))
    return convex_solid(faces)


def bar(p0, p1, w, h, ref=(0.0, 1.0, 0.0)):
    """A square bar from p0 to p1, w across and h deep."""
    a = v_norm(v_sub(p1, p0))
    if v_len(a) < 1e-9:
        return None
    if abs(v_dot(a, v_norm(ref))) > 0.95:
        ref = (1.0, 0.0, 0.0) if abs(a[0]) < 0.9 else (0.0, 0.0, 1.0)
    u = v_norm(v_sub(ref, v_mul(a, v_dot(ref, a))))
    vv = v_cross(a, u)

    def ring(p):
        return [v_add(p, v_add(v_mul(u, su * w / 2), v_mul(vv, sv * h / 2)))
                for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]
    return hexa(ring(p0), ring(p1))


def lathe(profile, cx, cy, cz, nseg=20):
    """A turned solid about an upright axis at (cx, cz), y up: profile [(radius, y)] from the bottom
    up. A ring of radius 0 closes it to a point."""
    rings = []
    for r, y in profile:
        if r <= 1e-6:
            rings.append([(cx, cy + y, cz)])
        else:
            rings.append([(cx + r * math.cos(2 * math.pi * k / nseg), cy + y,
                           cz - r * math.sin(2 * math.pi * k / nseg)) for k in range(nseg)])
    faces = []
    if len(rings[0]) > 1:
        faces.append((list(reversed(rings[0])), []))
    for a, b in zip(rings, rings[1:]):
        if len(a) == 1 and len(b) == 1:
            continue
        if len(a) == 1:
            for k in range(nseg):
                faces.append(([a[0], b[k], b[(k + 1) % nseg]], []))
        elif len(b) == 1:
            for k in range(nseg):
                faces.append(([a[k], a[(k + 1) % nseg], b[0]], []))
        else:
            for k in range(nseg):
                faces.append(([a[k], a[(k + 1) % nseg], b[(k + 1) % nseg], b[k]], []))
    if len(rings[-1]) > 1:
        faces.append((list(rings[-1]), []))
    return _outward(faces)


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


# ---------------------------------------------------------------------------
# Hollow posts: square (tapered) or round tubes, made of wall pieces, with an opening in a wall
# wherever a lamp's LED wires go in
# ---------------------------------------------------------------------------
def _bands(y0, y1, cuts):
    """[y0, y1] less the cut-out ranges."""
    out, y = [], y0
    for a, b in sorted((max(y0, a), min(y1, b)) for a, b in cuts if b > y0 and a < y1):
        if a > y + 1e-6:
            out.append((y, a))
        y = max(y, b)
    if y1 > y + 1e-6:
        out.append((y, y1))
    return out


def square_tube(ho0, ho1, hi, y0, y1, slots=(), cx=0.0, cz=0.0):
    """A square post, ho0 across at the bottom (half-width) to ho1 at the top, with a square hole hi
    (half-width) up the middle; slots [(side, y from, y to)] are openings in the walls."""
    H = max(1e-6, y1 - y0)

    def ho(y):
        return ho0 + (ho1 - ho0) * (y - y0) / H

    def piece(ya, yb, f):
        def ring(y):
            x0, x1, z0, z1 = f(y)
            return [(cx + x0, y, cz + z0), (cx + x1, y, cz + z0), (cx + x1, y, cz + z1), (cx + x0, y, cz + z1)]
        return hexa(ring(ya), ring(yb))
    if hi <= 1e-6:
        return [piece(y0, y1, lambda y: (-ho(y), ho(y), -ho(y), ho(y)))]
    walls = {'left': lambda y: (-ho(y), -hi, -ho(y), ho(y)),
             'right': lambda y: (hi, ho(y), -ho(y), ho(y)),
             'front': lambda y: (-hi, hi, hi, ho(y)),
             'back': lambda y: (-hi, hi, -ho(y), -hi)}
    out = []
    for side, f in walls.items():
        for ya, yb in _bands(y0, y1, [(a, b) for s, a, b in slots if s == side]):
            out.append(piece(ya, yb, f))
    return out


def round_tube(ro0, ro1, ri, y0, y1, slots=(), cx=0.0, cz=0.0, n=16):
    """A round post (ro0 radius at the bottom to ro1 at the top) with a round hole ri up the middle,
    made of n wall pieces; slots [(side, y from, y to)] leave out the pieces on that side."""
    if ri <= 1e-6:
        return [lathe([(ro0, 0.0), (ro1, y1 - y0)], cx, y0, cz, n)]
    H = max(1e-6, y1 - y0)
    side_ang = {'front': math.pi / 2, 'back': -math.pi / 2, 'right': 0.0, 'left': math.pi}
    out = []
    for k in range(n):
        a0 = 2 * math.pi * k / n - math.pi / n
        a1 = a0 + 2 * math.pi / n
        mid = (a0 + a1) / 2
        cuts = []
        for s, ya, yb in slots:
            d = abs((mid - side_ang[s] + math.pi) % (2 * math.pi) - math.pi)
            if d < 0.5:
                cuts.append((ya, yb))
        for ya, yb in _bands(y0, y1, cuts):
            def ring(y):
                ro = ro0 + (ro1 - ro0) * (y - y0) / H
                return [(cx + ri * math.cos(a0), y, cz + ri * math.sin(a0)),
                        (cx + ri * math.cos(a1), y, cz + ri * math.sin(a1)),
                        (cx + ro * math.cos(a1), y, cz + ro * math.sin(a1)),
                        (cx + ro * math.cos(a0), y, cz + ro * math.sin(a0))]
            out.append(hexa(ring(ya), ring(yb)))
    return out


def lattice_post(ho0, ho1, y0, y1, bw, step=700.0):
    """A lattice post: four corner angles, ties across each side and a diagonal between each."""
    H = max(1e-6, y1 - y0)

    def ho(y):
        return ho0 + (ho1 - ho0) * (y - y0) / H

    def corner(y, sx, sz):
        h = ho(y) - bw / 2
        return (sx * h, y, sz * h)
    out = []
    cs = ((-1, -1), (1, -1), (1, 1), (-1, 1))
    for sx, sz in cs:
        out.append(bar(corner(y0, sx, sz), corner(y1, sx, sz), bw, bw, (0.0, 0.0, 1.0)))
    nb = max(1, int(round(H / step)))
    ys = [y0 + H * i / nb for i in range(nb + 1)]
    tw = bw * 0.6
    for i, y in enumerate(ys):
        for k in range(4):
            a, b = cs[k], cs[(k + 1) % 4]
            p, q = corner(y, *a), corner(y, *b)
            out.append(bar(p, q, tw, tw))
            if i < nb:
                yn = ys[i + 1]
                if (i + k) % 2 == 0:
                    out.append(bar(corner(y, *a), corner(yn, *b), tw, tw * 0.6, (0.0, 1.0, 0.0)))
                else:
                    out.append(bar(corner(y, *b), corner(yn, *a), tw, tw * 0.6, (0.0, 1.0, 0.0)))
    return [s for s in out if s]


def make_post(kind, ho0, ho1, hi, y0, y1, slots, bw):
    if kind == 'steel':
        return round_tube(ho0, ho1, hi, y0, y1, slots)
    if kind == 'lattice':
        return lattice_post(ho0, ho1, y0, y1, bw)
    return square_tube(ho0, ho1, hi, y0, y1, slots)


def finial(kind, y, wt, square=True):
    """What goes on top of a post (wt across its top)."""
    if kind == 'ball':
        r = wt * 0.5
        return [lathe([(r * 1.15, 0.0), (r * 1.15, r * 0.35), (r * 0.45, r * 0.45), (r * 0.4, r * 0.8),
                       (r * 0.75, r * 1.05), (r * 0.95, r * 1.45), (r * 0.75, r * 1.85), (r * 0.25, r * 2.05),
                       (r * 0.12, r * 2.3), (0.0, r * 3.0)], 0.0, y, 0.0, 16)]
    if kind == 'pointed' and square:
        h = wt * 0.5 + 10.0
        c = h * 0.2
        base = [(-h, y, -h), (h, y, -h), (h, y, h), (-h, y, h)]
        mid = [(-h, y + c, -h), (h, y + c, -h), (h, y + c, h), (-h, y + c, h)]
        top = (0.0, y + c + wt * 0.9, 0.0)
        faces = [(list(base), [])]
        for i in range(4):
            faces.append(([base[i], base[(i + 1) % 4], mid[(i + 1) % 4], mid[i]], []))
            faces.append(([mid[i], mid[(i + 1) % 4], top], []))
        return [convex_solid(faces)]
    if kind == 'pointed':
        r = wt * 0.55
        return [lathe([(r, 0.0), (r, r * 0.3), (0.0, r * 1.8)], 0.0, y, 0.0, 16)]
    h = wt * 0.5 + 25.0
    if square:
        return [box(-h, h, y, y + 40.0, -h, h), box(-h * 0.7, h * 0.7, y + 40.0, y + 70.0, -h * 0.7, h * 0.7)]
    return [lathe([(h, 0.0), (h, 40.0), (h * 0.6, 70.0), (0.0, 90.0)], 0.0, y, 0.0, 20)]


# ---------------------------------------------------------------------------
# Lamps: a block with a lens opening in front and, behind it, a pocket right through for the
# LED - its wires come out of the back, into the post behind
# ---------------------------------------------------------------------------
def pocket(cx, cy, L):
    """The outline of an LED's pocket (real mm), or None."""
    if L is None:
        return None
    shape, w, h = L
    if shape == 'round':
        return circle(cx, cy, w / 2, 20)
    return rect(cx - w / 2, cx + w / 2, cy - h / 2, cy + h / 2)


def lamp_block(outline, lenses, z0, z1, front_t, L, raise_by=10.0, lens_shape=None):
    """{'body': [solids], colour: [lens solids]}: a block from z0 (back) to z1 (front). lenses
    [(x, y, r, colour)]. L = the LED pocket (shape, w, h) in real mm, or None for no LEDs (then the
    lenses stand out from the front instead)."""
    res = {'body': []}
    pockets = pocket_shapes(L, outline, [(x, y) for x, y, _r, _c in lenses])
    if L is not None:
        holes = [circle(x, y, r, 20) for x, y, r, _c in lenses]
        res['body'].append(prism(outline, holes, z1 - front_t, z1))
        res['body'].append(prism(outline, pockets, z0, z1 - front_t + 0.5))
    else:
        res['body'].append(prism(outline, [], z0, z1))
        for x, y, r, col in lenses:
            res.setdefault(col, []).append(prism(circle(x, y, r, 20), [], z1 - 0.5, z1 + raise_by))
    return res


def hood(x, y, r_in, thick, z0, length):
    """A hood over a lens: a curved band over the top, sticking out in front."""
    a0, a1 = math.radians(-25.0), math.radians(205.0)
    n = 14
    outer = [(x + (r_in + thick) * math.cos(a0 + (a1 - a0) * k / n), y + (r_in + thick) * math.sin(a0 + (a1 - a0) * k / n))
             for k in range(n + 1)]
    inner = [(x + r_in * math.cos(a1 - (a1 - a0) * k / n), y + r_in * math.sin(a1 - (a1 - a0) * k / n))
             for k in range(n + 1)]
    return prism(outer + inner, [], z0, z0 + length)


# ---------------------------------------------------------------------------
# Letters (for the lineside signs), from a font on this computer - the same way 3D Signs & Boards
# does it
# ---------------------------------------------------------------------------
FONT_FAMILIES = {'sans': ["Arial", "Helvetica", "DejaVu Sans", "Liberation Sans", "sans-serif"]}


def _inside_pt(p, poly):
    inside = False
    n = len(poly)
    for i in range(n):
        (ax, ay), (bx, by) = poly[i], poly[(i + 1) % n]
        if (ay > p[1]) != (by > p[1]):
            if p[0] < ax + (p[1] - ay) * (bx - ax) / (by - ay):
                inside = not inside
    return inside

def text_loops(text, font='sans', bold=True):
    """The outlines of the letters of one line of text (y up, font units)."""
    from PySide6.QtGui import QPainterPath, QFont
    fams = FONT_FAMILIES.get(font, FONT_FAMILIES['sans'])
    f = QFont(fams[0])
    try:
        f.setFamilies(fams)
    except Exception:
        pass
    f.setPixelSize(200)
    f.setBold(bool(bold))
    path = QPainterPath()
    path.addText(0.0, 0.0, f, text)
    try:
        path = path.simplified()
    except Exception:
        pass
    loops = []
    for poly in path.toSubpathPolygons():
        pts = [(float(p.x()), -float(p.y())) for p in poly]
        if len(pts) > 1 and abs(pts[0][0] - pts[-1][0]) < 1e-6 and abs(pts[0][1] - pts[-1][1]) < 1e-6:
            pts.pop()
        q = clean(pts, 1e-3)
        if q and abs(area2(q)) > 1e-3:
            loops.append(q)
    return loops


def group_loops(loops):
    """[(outline, [holes])]: a loop inside an odd number of others is a hole in the smallest one."""
    info = []
    for i, lp in enumerate(loops):
        a = abs(area2(lp))
        inside = [j for j, other in enumerate(loops) if j != i and abs(area2(other)) > a
                  and _inside_pt(lp[0], other)]
        info.append((i, inside))
    outers = {i: [] for i, inside in info if len(inside) % 2 == 0}
    for i, inside in info:
        if len(inside) % 2 == 1:
            parents = [j for j in inside if j in outers]
            if parents:
                outers[min(parents, key=lambda j: abs(area2(loops[j])))].append(loops[i])
    return [(loops[i], hs) for i, hs in outers.items()]


def thin(pts, tol):
    """Fewer points on a curved outline (far finer than any print still)."""
    if len(pts) < 8:
        return pts
    out = [pts[0]]
    for p in pts[1:]:
        if math.hypot(p[0] - out[-1][0], p[1] - out[-1][1]) >= tol:
            out.append(p)
    return out if len(out) >= 3 and abs(area2(out)) > 0.5 * abs(area2(pts)) else pts


def lines_of(text):
    return [ln.strip() for ln in (text or "").replace("\r", "").split("\n") if ln.strip()]


def text_size(lines, font, bold):
    """(widest line, line height) of the text in font units, and the loops of each line."""
    per = []
    for ln in lines:
        lp = text_loops(ln, font, bold)
        if lp:
            xs = [p[0] for l_ in lp for p in l_]
            per.append((lp, min(xs), max(xs)))
        else:
            per.append(([], 0.0, 0.0))
    widest = max([b - a for _lp, a, b in per] or [0.0])
    return per, widest, 145.0           # 200 px font: capitals about 145 high


def fit_text(per, widest, line_h, region, want):
    """The scale for the words to fill region (x0, x1, y0, y1), or to be want mm tall."""
    n = len(per)
    rw, rh = region[1] - region[0], region[3] - region[2]
    if want > 0:
        s = want / line_h
    else:
        s = 0.62 * rh / (n + 0.35 * (n - 1)) / line_h
    if rw <= 0 or rh <= 0:
        return 1e-9
    if widest * s > rw:
        s = rw / widest
    return max(1e-9, s)


def text_solids(per, s, line_h, region, z0, z1):
    n = len(per)
    lh = line_h * s
    gap = 0.35 * lh
    total = n * lh + (n - 1) * gap
    cx = (region[0] + region[1]) / 2
    ytop = (region[2] + region[3]) / 2 + total / 2
    tol = max(0.5, 0.02 * lh)      # curves in steps of 2% of the letter: still smooth in print, far fewer faces
    out = []
    for k, (lp, a, b) in enumerate(per):
        if not lp:
            continue
        ybase = ytop - (k + 1) * lh - k * gap          # this line's base (capitals sit on it)
        mx = (a + b) / 2
        for outer, holes in group_loops(lp):
            o = thin([(cx + (p[0] - mx) * s, ybase + p[1] * s) for p in outer], tol)
            hs = [thin([(cx + (p[0] - mx) * s, ybase + p[1] * s) for p in h], tol) for h in holes]
            so = prism(o, hs, z0, z1)
            if so:
                out.append(so)
    return out


# ---------------------------------------------------------------------------
# The signals. Each builder gives {piece name: [solids] or {part name: [solids]}} (a dict is a
# piece made of differently coloured parts, printed as one) in mm, and a report.
# ---------------------------------------------------------------------------
class LedPocket(tuple):
    """(shape, w, h) of an LED's pocket in real mm, knowing the scale and the LED (so a lamp too
    small for it can say so)."""
    def __new__(cls, shape, w, h, f, led, scale, notes):
        o = tuple.__new__(cls, (shape, w, h))
        o.f, o.led, o.scale, o.notes = f, led, scale, notes
        return o


def _seg_dist(p, a, b):
    ax, ay = a
    dx, dy = b[0] - ax, b[1] - ay
    L2 = dx * dx + dy * dy
    t = 0.0 if L2 < 1e-12 else max(0.0, min(1.0, ((p[0] - ax) * dx + (p[1] - ay) * dy) / L2))
    return math.hypot(p[0] - ax - t * dx, p[1] - ay - t * dy)


def _pocket_layout(shape, w, h, f, outline, centres, k=1.0):
    """The pocket outlines for LEDs w x h (real mm) behind lamps at centres, or None if they won't
    fit in outline. Pockets too close to each other become one pocket behind them all (the lenses
    in front still keep the lights apart)."""
    wall, gap = 0.15 * f, 0.1 * f
    polys = [pocket(c[0], c[1], (shape, w * k, h * k)) for c in centres]

    def bb(p):
        return min(q[0] for q in p), max(q[0] for q in p), min(q[1] for q in p), max(q[1] for q in p)
    boxes = [bb(p) for p in polys]
    clash = any(a[0] < b_[1] + gap and b_[0] < a[1] + gap and a[2] < b_[3] + gap and b_[2] < a[3] + gap
                for i, a in enumerate(boxes) for b_ in boxes[i + 1:])
    if clash:
        polys = [hull2([q for p in polys for q in p])]
    n = len(outline)
    for p in polys:
        for q in p:
            if not _inside_pt(q, outline):
                return None
            if min(_seg_dist(q, outline[i], outline[(i + 1) % n]) for i in range(n)) < wall:
                return None
    return polys


def pocket_shapes(L, outline, centres):
    """The LED pockets behind the lamps at centres: full size if they fit, else as big as fits,
    with a note saying which LEDs would suit."""
    if L is None or not centres:
        return []
    shape, w, h = L[0], L[1], L[2]
    f = getattr(L, 'f', 80.0)
    k = 1.0
    polys = _pocket_layout(shape, w, h, f, outline, centres)
    if polys is None and shape != 'round':                # try the LED turned on its side
        polys = _pocket_layout(shape, h, w, f, outline, centres)
        if polys is not None:
            w, h = h, w
    while polys is None and k > 0.2:
        k -= 0.05
        polys = _pocket_layout(shape, w, h, f, outline, centres, k)
    if polys is None:
        polys = [pocket(c[0], c[1], (shape, w * 0.2, h * 0.2)) for c in centres]
    notes = getattr(L, 'notes', None)
    if k < 1.0 and notes is not None:
        led = getattr(L, 'led', "")
        names = {"0402": "0402", "0603": "0603", "0805": "0805", "1.8": "1.8 mm", "3": "3 mm", "5": "5 mm"}
        fits = [names[key] for key in names
                if any(_pocket_layout(LED_DIM[key][0], (LED_DIM[key][a_] + CLEAR) * f, (LED_DIM[key][b_] + CLEAR) * f, f,
                                      outline, centres) is not None for a_, b_ in ((1, 2), (2, 1)))]
        size = ("%.1f mm" % (w * k / f)) if shape == 'round' else ("%.1f x %.1f mm" % (w * k / f, h * k / f))
        note = ("a %s LED is too big for these lamps at %s: the pockets are only %s (all that fits). %s" %
                (names.get(led, led), getattr(L, 'scale', '').split(' ')[0], size,
                 ("Try %s." % " or ".join(fits[-2:])) if fits else "Untick LEDs, or use a bigger scale."))
        if note not in notes:
            notes.append(note)
    return polys


def _setup(v):
    f, ledk, bore, sname = scale_info(v)
    L = None
    notes = []
    if v.get('leds', True):
        shape, w, h, _d = LED_DIM[ledk]
        L = LedPocket(shape, (w + CLEAR) * f, (h + CLEAR) * f, f, ledk, sname, notes)
    hi = bore * f / 2.0 if L is not None else 0.0
    minp = max(0.1, float(v.get('minp', 0.5)))
    return dict(f=f, led=ledk, bore=bore, scale=sname, L=L, hi=hi, lad=max(0.2, float(v.get('ladder_pc', 100.0))) / 100.0,
                T=lambda x: max(x, minp * f), raise_=max(3.0, 0.1 * f), notes=notes)


def _fit_bore(ctx, half_out, what):
    """The wire hole's half-width, made smaller (or left out) if the post walls would be too thin."""
    hi = ctx['hi']
    if hi <= 0:
        return 0.0
    f = ctx['f']
    wall = 0.3 * f
    if half_out - hi >= wall:
        return hi
    hi2 = half_out - wall
    if hi2 < 0.2 * f:
        note = "the %s is too thin for a wire hole at this scale, so it's solid (run the wires down the back)" % what
        if note not in ctx['notes']:
            ctx['notes'].append(note)
        return 0.0
    note = "the wire hole in the %s is %.2f mm (smaller, to keep its walls strong)" % (what, 2 * hi2 / f)
    if note not in ctx['notes']:
        ctx['notes'].append(note)
    return hi2


def mirror_x(solid):
    """The solid flipped left to right (its faces turned back round so they still face out)."""
    if solid is None:
        return None
    return [([(-p[0], p[1], p[2]) for p in reversed(o)], [[(-p[0], p[1], p[2]) for p in reversed(h)] for h in hs])
            for o, hs in solid]


def mirror_parts(parts):
    out = {}
    for k, val in parts.items():
        out[k] = mirror_parts(val) if isinstance(val, dict) else [mirror_x(s) for s in val if s]
    return out


def move_parts(parts, dx, dy, dz):
    out = {}
    for k, val in parts.items():
        if isinstance(val, dict):
            out[k] = move_parts(val, dx, dy, dz)
        else:
            out[k] = [move(s, dx, dy, dz) for s in val if s]
    return out


def _add(parts, name, solids):
    solids = [s for s in (solids or []) if s]
    if solids:
        parts.setdefault(name, []).extend(solids)


def ladder(ctx, y0, y1, zl, ho_at, x=0.0, hand=0.0):
    """A ladder up the back of a post: two stiles, rungs every 300 mm and stays to the post. hand:
    how far the stiles carry on above the top (handholds, where it comes up through a platform)."""
    T = ctx['T']
    m = ctx.get('lad', 1.0)
    sw, st, rw = T(60.0 * m), T(20.0 * m), T(28.0 * m)
    out = []
    for sx in (-1, 1):
        out.append(box(x + sx * 200 - sw / 2, x + sx * 200 + sw / 2, y0, y1 + hand, zl - st / 2, zl + st / 2))
        if hand > 0:                                      # the handholds bend over at the top
            out.append(box(x + sx * 200 - sw / 2, x + sx * 200 + sw / 2, y1 + hand - sw, y1 + hand,
                           zl - 250.0, zl + st / 2))
    y = y0 + 250.0
    while y < y1 - 80:
        out.append(bar((x - 200, y, zl), (x + 200, y, zl), rw, rw, (0.0, 1.0, 0.0)))
        y += 300.0
    y = y0 + 1200.0
    while y < y1 - 200:
        for sx in (-1, 1):
            out.append(bar((x + sx * 200, y, zl), (x + sx * 70, y, -ho_at(y) + 10), rw, rw, (0.0, 1.0, 0.0)))
        y += 2000.0
    return out


def platform(ctx, y, ho, x0, x1, depth, rails, hatch=None):
    """A platform behind a post (plate y high), with a handrail round its back and sides. hatch
    (x, z): where the ladder comes up through it."""
    T = ctx['T']
    holes = []
    if hatch is not None:
        hx, hz = hatch
        holes.append(rect(max(x0 + 40.0, hx - 280.0), min(x1 - 40.0, hx + 280.0),
                          max(-ho - depth + 60.0, hz - 330.0), min(-ho + 20.0, hz + 170.0)))
    plate = [vprism(rect(x0, x1, -ho - depth, -ho + 40.0), holes, y - T(50.0), y)]
    rail = []
    if rails:
        rw = T(35.0 * ctx.get('lad', 1.0))
        zb = -ho - depth + 30
        for x in (x0 + 30, (x0 + x1) / 2, x1 - 30):
            rail.append(box(x - rw / 2, x + rw / 2, y, y + 1000.0, zb - rw / 2, zb + rw / 2))
        for x in (x0 + 30, x1 - 30):
            rail.append(box(x - rw / 2, x + rw / 2, y, y + 1000.0, -ho - 60 - rw / 2, -ho - 60 + rw / 2))
        for yy in (y + 1000.0, y + 550.0):
            rail.append(bar((x0 + 30, yy, zb), (x1 - 30, yy, zb), rw, rw))
            for x in (x0 + 30, x1 - 30):
                rail.append(bar((x, yy, zb), (x, yy, -ho - 60), rw, rw))
    return plate, rail


def base_block(ctx, half, h, hi):
    holes = [circle(0.0, 0.0, hi, 16)] if hi > 0 else []
    return vprism(rect(-half, half, -half, half), holes, 0.0, h)


def _arc(cx, R, a, n=24):
    """Round the far (left) end of a circle centred (cx, 0): from the top at angle a to the bottom."""
    return [(cx + R * math.cos(a + (2 * math.pi - 2 * a) * k / n), R * math.sin(a + (2 * math.pi - 2 * a) * k / n))
            for k in range(n + 1)]


def _blade(kind, country, Lb, W, hub):
    """The arm's outline (pivot at 0, 0, pointing to -x), and its mark: (outline, mark, mark name)."""
    nd = W * 0.6
    c0, cw = 0.15 * Lb, 0.1 * Lb
    x0 = -hub * 0.6
    if country == 'de':                     # red, with a white middle and a round end
        R = W * 0.75
        cx = -Lb + R
        outline = [(x0, W / 2)] + _arc(cx, R, math.asin(min(0.99, W / 2 / R))) + [(x0, -W / 2)]
        b = W * 0.14
        h, Rb = W / 2 - b, R - b
        mark = [(x0 - b, h)] + _arc(cx, Rb, math.asin(min(0.99, h / Rb))) + [(x0 - b, -h)]
        return outline, mark, "Arm stripe"
    if kind == 'home':
        return rect(-Lb, x0, -W / 2, W / 2), rect(-Lb + c0, -Lb + c0 + cw, -W / 2, W / 2), "Arm stripe"
    if country == 'us':                     # a pointed end, with a stripe pointing the same way
        outline = [(x0, -W / 2), (x0, W / 2), (-Lb + nd, W / 2), (-Lb, 0.0), (-Lb + nd, -W / 2)]
        mark = [(-Lb + c0 + nd, W / 2), (-Lb + c0 + nd + cw, W / 2), (-Lb + c0 + cw, 0.0),
                (-Lb + c0 + nd + cw, -W / 2), (-Lb + c0 + nd, -W / 2), (-Lb + c0, 0.0)]
        return outline, mark, ("Arm chevron" if kind == 'distant' else "Arm stripe")
    outline = [(x0, -W / 2), (x0, W / 2), (-Lb, W / 2), (-Lb + nd, 0.0), (-Lb, -W / 2)]
    mark = [(-Lb + c0, W / 2), (-Lb + c0 + cw, W / 2), (-Lb + c0 + cw + nd, 0.0), (-Lb + c0 + cw, -W / 2),
            (-Lb + c0, -W / 2), (-Lb + c0 + nd, 0.0)]
    return outline, mark, "Arm chevron"


def _arm_angles(v, kind):
    """(the angles the arm can stand at, with the colour of the glass for each, and the angle it
    stands at now). Turned anticlockwise seen from the front; the arm points left, so minus = up."""
    c = v.get('country', 'uk')
    off = math.radians(max(5.0, min(80.0, v['off_angle'])))
    st = v['state']
    if c == 'us':
        if kind == 'distant':
            return [0.0, -off], ["Yellow", "Green"], (0.0 if st == 'on' else -off)
        return ([0.0, -off, -math.pi / 2], ["Red", "Yellow", "Green"],
                {'on': 0.0, 'caution': -off}.get(st, -math.pi / 2))
    if c == 'de':
        if kind == 'home2':                 # the second arm hangs down the post until Hp 2
            return [-off], ["Yellow"], (-off if st == 'slow' else math.pi / 2)
        return [0.0, -off], ["Red", "Green"], (0.0 if st == 'on' else -off)
    th_off = -off if v['quadrant'] == 'upper' else off
    cols = ["Red", "Green"] if kind == 'home' else ["Yellow", "Green"]
    return [0.0, th_off], cols, (0.0 if st == 'on' else th_off)


def vr_disc(v, ctx, xp, ya, zp0):
    """The German Vr distant signal: a round yellow disc with a black ring and a white edge, beside
    the post. Off (Hp 1 expected), it folds back flat."""
    T = ctx['T']
    t = T(v['arm_t'])
    R = max(250.0, min(700.0, v['arm_len'] * 0.33))
    cx = -(R + 60.0)
    zr0, zr1 = zp0 + t - 0.5, zp0 + t + ctx['raise_']
    sub = {"Distant arm disc": [prism(circle(cx, 0.0, R, 32), [], zp0, zp0 + t),
                                prism(circle(0.0, 0.0, 70.0, 16), [], zp0 - 10, zp0 + t + 30),
                                box(cx + R - 20.0, 0.0, -40.0, 40.0, zp0, zp0 + t)],
           "Arm chevron ring": [prism(circle(cx, 0.0, 0.64 * R, 32), [circle(cx, 0.0, 0.52 * R, 32)], zr0, zr1)],
           "Arm stripe edge": [prism(circle(cx, 0.0, R, 32), [circle(cx, 0.0, 0.9 * R, 32)], zr0, zr1)]}
    fold = v['state'] != 'on'
    out = {}
    for k, sols in sub.items():
        res = []
        for s in sols:
            if not s:
                continue
            if fold:                        # turned about a level line along its top, to lie flat
                s = xform(s, lambda p: (p[0], R + (p[2] - zp0), zp0 - (p[1] - R)))
            res.append(move(s, xp, ya, 0.0))
        out[k] = res
    return "Distant disc", out


def arm_parts(v, ctx, kind, xp, ya, zp0, lamp_xy):
    """One semaphore arm with its spectacle, pivoting at (xp, ya), its front at zp0 + thickness."""
    country = v.get('country', 'uk')
    if country == 'de' and kind == 'distant':
        return vr_disc(v, ctx, xp, ya, zp0)
    T = ctx['T']
    t = T(v['arm_t'])
    Lb, W = max(300.0, v['arm_len']), max(80.0, v['arm_w'])
    if kind == 'home2':
        Lb *= 0.9
    hub = 70.0
    work = bool(v.get('working'))
    f = ctx['f']
    if work:                                     # a hole for a pivot pin, and one for the wire that works it
        rpin = (max(0.2, v.get('pin_d', 0.5)) + 0.1) * f / 2
        rwire = (max(0.2, v.get('wire_d', 0.4)) + 0.1) * f / 2
        hub = max(70.0, rpin + 0.35 * f)
    blade, mark, mark_name = _blade(kind, country, Lb, W, hub)
    angs, cols, th = _arm_angles(v, kind)
    g1 = (lamp_xy[0] - xp, lamp_xy[1] - ya)
    gs = [rot2(g1, -a) for a in angs]
    if len(gs) > 1:
        d = min(math.hypot(gs[i][0] - gs[i + 1][0], gs[i][1] - gs[i + 1][1]) for i in range(len(gs) - 1))
        rg = max(25.0, min(90.0, 0.45 * d))
    else:
        rg = 80.0
    pts = circle(0.0, 0.0, hub + 30, 16)
    for g in gs:
        pts += circle(g[0], g[1], rg + 45, 16)
    plate = hull2(pts)
    name = {'home': "Home arm", 'permissive': "Permissive home arm", 'distant': "Distant arm",
            'home2': "Second home arm"}.get(kind, "Home arm")
    sub = {}
    pin = [circle(0.0, 0.0, rpin, 16)] if work else []
    sub[name + " blade"] = [prism(blade, [], zp0, zp0 + t), prism(circle(0.0, 0.0, hub, 16), pin, zp0 - 10, zp0 + t + 30)]
    holes = [circle(g[0], g[1], rg, 20) for g in gs] + pin
    if work:
        op = (0.4 * g1[0], 0.4 * g1[1])
        if math.hypot(*op) < hub + rwire + 0.2 * f:
            op = v_mul((op[0], op[1], 0.0), (hub + rwire + 0.2 * f) / max(1e-6, math.hypot(*op)))[:2]
        holes.append(circle(op[0], op[1], rwire, 12))
    sub["Arm spectacle"] = [prism(plate, holes, zp0, zp0 + t)]
    zr0, zr1 = zp0 + t - 0.5, zp0 + t + ctx['raise_']
    sub[mark_name] = [prism(mark, [], zr0, zr1)]
    if v.get('glass'):
        for g, c in zip(gs, cols):
            sub.setdefault(c + " lens", []).append(prism(circle(g[0], g[1], rg, 20), [], zp0 + t * 0.3, zp0 + t * 0.7))
    out = {}
    for k, sols in sub.items():
        out[k] = [move(rot_z(s, th, 0.0, 0.0), xp, ya, 0.0) for s in sols if s]
    return name, out


def sema_mast(v, ctx, y_base, H, wb, wt, arms, prefix="", lever=False, number=False, fin=True, what="post"):
    """A post with its arms and lamps (centred on x = 0). arms: [(kind, pivot height)]."""
    T = ctx['T']
    kind = v['post']
    parts = {}
    if kind == 'steel':
        r = max(60.0, v['steel_dia'] / 2)
        ho0 = ho1 = r
    else:
        ho0, ho1 = max(40.0, wb / 2), max(30.0, wt / 2)
    top = y_base + H

    def ho(y):
        return ho0 + (ho1 - ho0) * (y - y_base) / max(1e-6, H)
    hi = _fit_bore(ctx, min(ho0, ho1), what) if kind != 'lattice' else 0.0
    slots = []
    arm_info = []
    for k, (akind, ya) in enumerate(arms):
        ly = ya - max(250.0, v['lamp_drop'])
        z0 = ho(ly) - 3.0
        lamp = lamp_block(rect(-110.0, 110.0, ly - 150.0, ly + 150.0), [(0.0, ly, 55.0, "White lens")],
                          z0, z0 + 220.0, T(40.0), ctx['L'], ctx['raise_'])
        body = lamp.pop('body')
        body.append(box(-45.0, 45.0, ly + 148.0, ly + 240.0, z0 + 50.0, z0 + 170.0))
        body.append(box(-70.0, 70.0, ly + 238.0, ly + 270.0, z0 + 40.0, z0 + 180.0))
        lp = {"Signal lamp": body}
        lp.update(lamp)
        parts[prefix + ("Signal lamp" if k == 0 else "Signal lamp %d" % (k + 1))] = lp
        if hi > 0:
            slots.append(('front', ly - 120.0, ly + 120.0))
        xp = -(ho(ya) + 80.0)
        zp0 = z0 + 220.0 + 30.0
        nm, ap = arm_parts(v, ctx, akind, xp, ya, zp0, (0.0, ly))
        arm_info.append((akind, ya, xp, zp0))
        ctx.setdefault('arm_info', []).append((akind, ya, xp, zp0))
        if v.get('working') and not (v.get('country') == 'de' and akind == 'distant'):
            f_ = ctx['f']
            rpin = (max(0.2, v.get('pin_d', 0.5)) + 0.1) * f_ / 2
            hh = max(45.0, rpin + 0.3 * f_)
            ap[prefix + ("Arm pivot bracket" if k == 0 else "Arm pivot bracket %d" % (k + 1))] = \
                [prism(rect(min(xp - 50.0, xp - hh), 20.0, ya - hh, ya + hh), [circle(xp, ya, rpin, 16)],
                       ho(ya) - 3.0, zp0)]
        else:
            ap[prefix + ("Arm pivot bracket" if k == 0 else "Arm pivot bracket %d" % (k + 1))] = \
                [box(xp - 50.0, 20.0, ya - 45.0, ya + 45.0, ho(ya) - 3.0, zp0)]
        if v.get('country', 'uk') != 'uk':      # they drive on the right: the arm is on the right of the post
            ap = mirror_parts(ap)
        bk = prefix + ("Arm pivot bracket" if k == 0 else "Arm pivot bracket %d" % (k + 1))
        _add(parts, bk, ap.pop(bk))
        parts[prefix + nm + ("" if k == 0 else " %d" % (k + 1))] = ap
    bw = T(70.0)
    _add(parts, prefix + "Signal post", make_post(kind, ho0, ho1, hi, y_base, top, slots, bw))
    if fin:
        _add(parts, prefix + "Signal post finial", finial(v['finial'], top, 2 * ho1, kind != 'steel'))
    if lever and v.get('working'):
        note = ("working arms: push a %.1f mm pin through each arm into its bracket, and run a %.1f mm wire from "
                "the hole in the spectacle down to a servo (see the Working arm page)" % (v.get('pin_d', 0.5),
                                                                                         v.get('wire_d', 0.4)))
        if note not in ctx['notes']:
            ctx['notes'].append(note)
    elif lever:
        # a balance weight lever at the foot for each arm, and its down rod up the side of the post
        # to a crank across to the arm's spectacle, just beside the pivot (it follows the arm round)
        c = v.get('country', 'uk')
        rw = T(22.0)
        t = T(v['arm_t'])
        lev = {}
        for k, (akind, ya, xp, zp0) in enumerate(arm_info):
            yl = y_base + 1300.0 + 450.0 * k
            h = ho(yl)
            xs = max(ho0, ho1) + 260.0                    # the rod, up the right of the post
            zs = -70.0 * k
            if c == 'de' and akind == 'distant':
                th, off_ = 0.0, (-120.0, 0.0)
            else:
                th, off_ = _arm_angles(v, akind)[2], (110.0, -110.0)
            ax, ay = rot2(off_, th)
            xr, yr = xp + ax, ya + ay
            zr = zp0 - 15.0
            nm_ = "" if k == 0 else " %d" % (k + 1)
            lev[prefix + "Balance weight lever" + nm_] = [
                box(h - 5.0, h + 120.0, yl - 60.0, yl + 60.0, zs - 50.0, zs + 50.0),
                bar((h + 60.0, yl, zs), (h + 900.0, yl - 120.0, zs), T(50.0), T(40.0)),
                box(h + 700.0, h + 880.0, yl - 300.0, yl - 60.0, zs - 70.0, zs + 70.0)]
            yb_ = yl - 30.0 + (xs - h - 60.0) * (-120.0 / 840.0)
            lev[prefix + "Down rod" + nm_] = [
                bar((xs, yb_, zs), (xs, yr, zs), rw, rw),                       # up the side of the post
                bar((xs, yr, zs), (xr, yr, zr), rw, rw, (0.0, 1.0, 0.0)),       # the crank across to the arm
                box(xr - 25.0, xr + 25.0, yr - 25.0, yr + 25.0, zr - 12.0, zp0 + t * 0.5)]   # the pin into it
        if c != 'uk':                                     # the arm's on the right: so's all this
            lev = mirror_parts(lev)
        for k_, sols in lev.items():
            _add(parts, k_, sols)
    if number and v.get('country') == 'de':
        mast_plate(parts, ctx, 'de', y_base + 2200.0, top, ho(y_base + 2200.0))
    elif number and lines_of(v.get('plate_text')):
        yn = y_base + 2200.0
        id_plate(parts, ctx, v['plate_text'], yn, top, ho(yn), prefix)
    elif number:
        yn = y_base + 2200.0
        if yn + 120 < top:
            _add(parts, prefix + "Number plate", [box(-150.0, 150.0, yn - 100.0, yn + 100.0, ho(yn) - 3.0, ho(yn) + T(15.0))])
    return parts, ho, hi


def dot_matrix(text, region, rows=7):
    """The dots that light up a letter or number in a route indicator, like the real ones: [(x, y, r)]
    on a grid of rows dots high, fitted in region (x0, x1, y0, y1). Empty if there's no text."""
    text = (text or "").strip().replace("\n", " ")
    if not text:
        return []
    loops = text_loops(text, 'sans', True)
    if not loops:
        return []
    xs = [p[0] for lp in loops for p in lp]
    ys = [p[1] for lp in loops for p in lp]
    gx0, gx1, gy0, gy1 = min(xs), max(xs), min(ys), max(ys)
    gh = max(1e-6, gy1 - gy0)
    step = gh / (rows - 1)
    cols = max(1, int(round((gx1 - gx0) / step)) + 1)
    x0, x1, y0, y1 = region
    cell = min((x1 - x0) / max(1, cols), (y1 - y0) / rows)
    ox = (x0 + x1) / 2 - cell * (cols - 1) / 2
    oy = (y0 + y1) / 2 - cell * (rows - 1) / 2
    out = []
    for r in range(rows):
        for c in range(cols):
            px, py = gx0 + c * step, gy0 + r * step
            # a little search round the grid point, so thin strokes still get their dot
            hit = False
            for dx, dy in ((0, 0), (0.3, 0), (-0.3, 0), (0, 0.3), (0, -0.3)):
                q = (px + dx * step, py + dy * step)
                if sum(1 for lp in loops if _inside_pt(q, lp)) % 2 == 1:
                    hit = True
                    break
            if hit:
                out.append((ox + c * cell, oy + r * cell, cell * 0.36))
    return out


def lit_window(ctx, outline, win, z0, z1, text, colour, notes_what):
    """The front of an indicator box from z0 (back) to z1 (front): with LEDs, a window (or, with
    text, a dot for each lit dot) through the front and an LED pocket behind; without, the box
    solid with the window (or dots) standing out. Returns {name: solids}."""
    T, L = ctx['T'], ctx['L']
    dots = []
    if text:
        try:
            x0 = min(p[0] for p in win)
            x1 = max(p[0] for p in win)
            y0 = min(p[1] for p in win)
            y1 = max(p[1] for p in win)
            dots = dot_matrix(text, (x0, x1, y0, y1))
        except Exception as e:
            ctx['notes'].append("the %s letters couldn't be made here (%s)" % (notes_what, e))
    yc = (min(p[1] for p in outline) + max(p[1] for p in outline)) / 2
    xc = (min(p[0] for p in outline) + max(p[0] for p in outline)) / 2
    if L is not None:
        holes = [circle(x, y, r, 10) for x, y, r in dots] if dots else [win]
        return {'body': [prism(outline, holes, z1 - T(30.0), z1),
                         prism(outline, [rect(min(p[0] for p in win), max(p[0] for p in win),
                                              min(p[1] for p in win), max(p[1] for p in win))]
                               if dots else pocket_shapes(L, outline, [(xc, yc)]),
                               z0, z1 - T(30.0) + 0.5)]}
    lit = [prism(circle(x, y, r, 10), [], z1 - 0.5, z1 + ctx['raise_']) for x, y, r in dots] if dots else \
        [prism(win, [], z1 - 0.5, z1 + ctx['raise_'])]
    return {'body': [prism(outline, [], z0, z1)], colour: lit}


def pl_case(x0, x1, y0, y1):
    """A UK position light's case: oblong, with its top right corner cut off at a slant."""
    c = 0.5 * (x1 - x0)
    return [(x0, y0), (x1, y0), (x1, y1 - c * 0.8), (x1 - c, y1), (x0, y1)]


def id_plate(parts, ctx, text, yn, below, front, prefix=""):
    """The signal's number on a black plate with white letters (as Network Rail's). False if it
    doesn't fit below 'below'."""
    T = ctx['T']
    lines = lines_of(text)
    if not lines:
        return False
    H = 260.0 * len(lines) + 120.0
    W = 520.0
    if yn + H / 2 + 20 > below:
        return False
    y0, y1 = yn - H / 2, yn + H / 2
    zf = front + T(20.0)
    pp = {"Signal ID plate": [box(-W / 2, W / 2, y0, y1, front - 3.0, zf)]}
    try:
        per, widest, lh = text_size(lines, 'sans', True)
        region = (-W / 2 + 50.0, W / 2 - 50.0, y0 + 50.0, y1 - 50.0)
        sc = fit_text(per, widest, lh, region, 0.0)
        pp["Sign white letters"] = text_solids(per, sc, lh, region, zf - 0.5, zf + max(ctx['raise_'], 6.0))
    except Exception as e:
        ctx['notes'].append("the plate's letters couldn't be made here (%s)" % e)
    parts[prefix + "Signal ID plate"] = pp
    return True


def sema_parts(v):
    ctx = _setup(v)
    parts = {}
    bh = 200.0 if v['base'] else 0.0
    H = max(2000.0, v['post_h']) - bh
    ya = bh + H - max(300.0, v['arm_down'])
    arms = [(v['arm'], ya)]
    c = v.get('country', 'uk')
    if v['arm'] in ('home', 'permissive') and v['distant_below']:
        y2 = ya - max(900.0, v['dist_gap'])
        if y2 > bh + 1500:
            arms.append(('home2' if c == 'de' else 'distant', y2))
    mast, ho, hi = sema_mast(v, ctx, bh, H, v['post_wb'], v['post_wt'], arms, lever=v['lever'], number=v['number_plate'])
    parts.update(mast)
    ylow = min(a[1] for a in arms)
    if v['platform']:
        yp = ylow - max(250.0, v['lamp_drop']) - 900.0
        pl, rail = platform(ctx, yp, ho(yp), -450.0, 450.0, 750.0, v['handrail'],
                            (0.0, -(ho(bh) + 220.0)) if v['ladder'] else None)
        _add(parts, "Lamp platform", pl)
        _add(parts, "Handrail", rail)
        ytop, hand = yp, 1000.0
    else:
        ytop, hand = ylow - 600.0, 0.0
    if v['ladder']:
        _add(parts, "Ladder", ladder(ctx, 0.0, ytop, -(ho(bh) + 220.0), ho, hand=hand))
    if v['base']:
        _add(parts, "Signal base", [base_block(ctx, max(300.0, ho(0.0) + 150.0), bh, hi)])
    if c == 'uk':
        what = "UK %s quadrant %s signal" % (v['quadrant'], v['arm'])
    elif c == 'us':
        what = "USA %s semaphore" % v['arm']
    else:
        what = "German %s" % ("Hp main signal" if v['arm'] == 'home' else "Vr distant disc")
    if len(arms) > 1:
        what += " with a second arm below (Hp 2)" if c == 'de' else " with a distant below"
    return parts, dict(what=what, height=bh + H, notes=ctx['notes'], ctx=ctx)


def bracket_parts(v):
    ctx = _setup(v)
    T = ctx['T']
    parts = {}
    bh = 200.0 if v['base'] else 0.0
    n = max(2, min(3, int(v['dolls'])))
    sp = max(600.0, v['doll_sp'])
    xs = [(i - (n - 1) / 2.0) * sp for i in range(n)]
    main = {'left': 0, 'middle': n // 2, 'right': n - 1}.get(v['main_doll'], 0)
    yb = max(2500.0, v['bracket_h'])
    # the main post, up to the bracket
    kind = v['post']
    if kind == 'steel':
        ho0 = ho1 = max(80.0, v['steel_dia'] / 2 + 20)
    else:
        ho0, ho1 = max(60.0, v['post_wb'] / 2 + 20), max(50.0, v['post_wb'] / 2)
    hi = _fit_bore(ctx, min(ho0, ho1), "post") if kind != 'lattice' else 0.0
    _add(parts, "Signal post", make_post(kind, ho0, ho1, hi, bh, yb, [], T(80.0)))

    def ho_main(y):
        return ho0 + (ho1 - ho0) * (y - bh) / max(1e-6, yb - bh)
    # the bracket: a hollow beam the dolls stand on - the wires run along inside it
    hb = 150.0
    xa, xb = xs[0] - 250.0, xs[-1] + 250.0
    hib = max(0.0, hb - T(40.0)) if ctx['L'] is not None else 0.0
    slots = [('right', -max(hi, 60.0), max(hi, 60.0))] if hib > 0 else []
    dw0, dw1 = max(80.0, v['post_wb'] * 0.75), max(60.0, v['post_wt'] * 0.8)
    if kind == 'steel':
        dw0 = dw1 = max(100.0, v['steel_dia'] * 0.8)
    hid = _fit_bore(ctx, min(dw0, dw1) / 2, "dolls") if kind != 'lattice' else 0.0
    if hib > 0:
        for x in xs:
            slots.append(('left', x - max(hid, 50.0), x + max(hid, 50.0)))
    yc = yb + hb
    beam = [xform(s, lambda p: (p[1], yc - p[0], p[2])) for s in square_tube(hb, hb, hib, xa, xb, slots)]
    beam.append(box(xa - T(20.0), xa, yc - hb, yc + hb, -hb, hb))
    beam.append(box(xb, xb + T(20.0), yc - hb, yc + hb, -hb, hb))
    _add(parts, "Bracket beam", beam)
    # the dolls, each with its arm and lamp
    doll_arms = []
    for i, x in enumerate(xs):
        Hd = max(1200.0, v['doll_h'] if i == main else v['doll_short'])
        ya = yb + 2 * hb + Hd - max(300.0, v['arm_down'] * 0.8)
        word = (["Left", "Right"] if n == 2 else ["Left", "Middle", "Right"])[i] + " "
        ctx['arm_info'] = []
        mast, _ho, _hi = sema_mast(v, ctx, yb + 2 * hb, Hd, dw0, dw1, [(v['arm'], ya)], prefix=word, what="dolls")
        doll_arms.append((x, ctx['arm_info'][0]))
        parts.update(move_parts(mast, x, 0.0, 0.0))
    if v['platform']:
        pl, rail = platform(ctx, yc + hb, hb, xa, xb, 700.0, v['handrail'],
                            (0.0, -(ho0 + 220.0)) if v['ladder'] else None)
        _add(parts, "Bracket walkway", pl)
        _add(parts, "Handrail", rail)
    if v['ladder']:
        _add(parts, "Ladder", ladder(ctx, 0.0, yc + hb, -(ho0 + 220.0), ho_main, hand=1000.0 if v['platform'] else 0.0))
    if v['lever'] and v.get('working'):
        ctx['notes'].append("working arms: push a %.1f mm pin through each arm into its bracket, and run a %.1f mm "
                            "wire from each spectacle's hole down to a servo (see the Working arm page)"
                            % (v.get('pin_d', 0.5), v.get('wire_d', 0.4)))
    elif v['lever']:
        # a lever for each doll's arm at the foot of the main post; its rod goes up the post, along
        # under the bracket, up beside the doll and across on a crank to the arm's spectacle
        sg = 1.0 if v.get('country', 'uk') == 'uk' else -1.0
        rw = T(22.0)
        t = T(v['arm_t'])

        def sbox(x0, x1, y0, y1, z0, z1):
            return box(min(sg * x0, sg * x1), max(sg * x0, sg * x1), y0, y1, z0, z1)
        for i, (x, info) in enumerate(doll_arms):
            akind, ya, xp, zp0 = info
            yl = bh + 1300.0 + 450.0 * i
            h = ho_main(yl)
            zs = 150.0 + 70.0 * i                          # in front of the bracket
            nm_ = "" if i == 0 else " %d" % (i + 1)
            _add(parts, "Balance weight lever" + nm_, [
                sbox(h - 5.0, h + 120.0, yl - 60.0, yl + 60.0, zs - 50.0, zs + 50.0),
                bar((sg * (h + 60.0), yl, zs), (sg * (h + 900.0), yl - 120.0, zs), T(50.0), T(40.0)),
                sbox(h + 700.0, h + 880.0, yl - 300.0, yl - 60.0, zs - 70.0, zs + 70.0)])
            xm = sg * (max(ho0, ho1) + 260.0)
            ylow = yl - 30.0 - (260.0 - 60.0) * 120.0 / 840.0
            yx = yb - 150.0 - 90.0 * i
            xd = x + sg * (dw0 / 2 + 160.0)
            if v.get('country', 'uk') == 'de' and akind == 'distant':
                th, off_ = 0.0, (-120.0, 0.0)
            else:
                th, off_ = _arm_angles(v, akind)[2], (110.0, -110.0)
            ax, ay = rot2(off_, th)
            xr, yr, zr = x + sg * (xp + ax), ya + ay, zp0 - 15.0
            _add(parts, "Down rod" + nm_, [
                bar((xm, ylow, zs), (xm, yx, zs), rw, rw),
                bar((xm, yx, zs), (xd, yx, zs), rw, rw),
                bar((xd, yx, zs), (xd, yr, zs), rw, rw),
                bar((xd, yr, zs), (xr, yr, zr), rw, rw, (0.0, 1.0, 0.0)),
                box(xr - 25.0, xr + 25.0, yr - 25.0, yr + 25.0, zr - 12.0, zp0 + t * 0.5)])
    if v['number_plate'] and lines_of(v.get('plate_text')):
        id_plate(parts, ctx, v['plate_text'], bh + 2200.0, yb, ho_main(bh + 2200.0))
    elif v['number_plate']:
        yn = bh + 2200.0
        _add(parts, "Number plate", [box(-150.0, 150.0, yn - 100.0, yn + 100.0, ho_main(yn) - 3.0, ho_main(yn) + T(15.0))])
    if v['base']:
        _add(parts, "Signal base", [base_block(ctx, max(300.0, ho0 + 150.0), bh, hi)])
    top = yb + 2 * hb + max(v['doll_h'], v['doll_short'])
    return parts, dict(what="%s bracket signal, %d dolls" % (CNAME.get(v.get('country', 'uk'), "UK"), n), height=top,
                       notes=ctx['notes'], ctx=ctx)


LENS_ORDER = {2: {'home': ["Green", "Red"], 'distant': ["Green", "Yellow"]},
              3: ["Green", "Yellow", "Red"], 4: ["Yellow", "Green", "Yellow", "Red"]}


def colour_parts(v):
    ctx = _setup(v)
    T, L = ctx['T'], ctx['L']
    parts = {}
    bh = 200.0 if v['base'] else 0.0
    n = int(v['aspects'])
    order = LENS_ORDER[n][v['two_kind']] if n == 2 else list(LENS_ORDER[n])
    if v['low']:
        order = list(reversed(order))
    pitch = max(150.0, v['pitch'])
    r = max(40.0, min(pitch * 0.48, v['lens'] / 2))
    rp = max(60.0, v['steel_dia'] / 2)
    yb = max(bh + 300.0, v['head_h'])
    W = max(2 * r + 140.0, 340.0)
    Hb = n * pitch + 80.0
    D = 280.0
    z0 = rp - 3.0
    z1 = z0 + D
    lenses = [(0.0, yb + 40.0 + pitch * (n - 1 - i) + pitch / 2, r, order[i] + " lens") for i in range(n)]
    head = lamp_block(rect(-W / 2, W / 2, yb, yb + Hb), lenses, z0, z1, T(30.0), L, ctx['raise_'])
    zf = z1
    hp = {"Head body": head.pop('body')}
    if v['backplate']:
        pt = T(20.0)
        bw = W + 260.0
        ol = rrect(-bw / 2, bw / 2, yb - 110.0, yb + Hb + 110.0, bw * 0.35, 8)
        hp["Backplate"] = [prism(ol, [circle(x, y, rr, 20) for x, y, rr, _c in lenses] if L is not None else [],
                                 z1 - 1.0, z1 + pt)]
        zf = z1 + pt
        if v['border']:
            il = rrect(-bw / 2 + 45, bw / 2 - 45, yb - 65.0, yb + Hb + 65.0, bw * 0.35 - 45, 8)
            hp["Backplate border"] = [prism(ol, [il], zf - 0.5, zf + ctx['raise_'])]
    for col, sols in head.items():                       # lenses standing out (no LEDs)
        hp[col] = [move(s, 0.0, 0.0, zf - z1) for s in sols]
    if v['hood'] > 0:
        hp["Hoods"] = [hood(x, y, rr + 15.0, T(12.0), zf - 1.0, v['hood']) for x, y, rr, _c in lenses]
    parts["Signal head"] = hp
    slots = [('front', yb + 30.0, yb + Hb - 30.0)]
    if v['pos_light']:
        yc = yb - 260.0
        pl = lamp_block(pl_case(-225.0, 225.0, yc - 225.0, yc + 225.0),
                        [(-110.0, yc + 105.0, 50.0, "White lens"), (110.0, yc - 105.0, 50.0, "White lens")],
                        z0, z0 + 200.0, T(30.0), L, ctx['raise_'])
        pp = {"Position light case": pl.pop('body')}
        pp.update(pl)
        parts["Position light"] = pp
        slots.append(('front', yc - 160.0, yc + 160.0))
    # route indicator and feathers above the head (their wires come out of the back, down into
    # the top of the post)
    ytop = yb + Hb
    if v['theatre']:
        th = 420.0
        y0, y1 = ytop + 20.0, ytop + 20.0 + th
        win = rect(-200.0, 200.0, y0 + 60.0, y1 - 60.0)
        lw = lit_window(ctx, rect(-280.0, 280.0, y0, y1), win, z0, z0 + 300.0, v.get('route_text', ''), "White lens",
                        "route indicator")
        tp = {"Route indicator": lw.pop('body')}
        tp.update(lw)
        tp["Route indicator"].append(box(-300.0, 300.0, y1 - 10.0, y1 + 70.0, z0, z0 + 400.0))     # its hood
        parts["Route indicator"] = tp
        ytop = y1 + 70.0
    fl, fr = v['feather_l'], v['feather_r']
    if fl != 'none' or fr != 'none':
        py = ytop + 120.0
        _add(parts, "Indicator mounting", [box(-160.0, 160.0, ytop - 5.0, py + 100.0, z0, z0 + 200.0)])
        for side, val in (("left", fl), ("right", fr)):
            if val == 'none':
                continue
            ang = {('left', '45'): 135.0, ('left', 'level'): 180.0, ('right', '45'): 45.0, ('right', 'level'): 0.0}[(side, val)]
            a0, nl, ps = 180.0, 5, 150.0
            Lf = nl * ps + 100.0
            fb = lamp_block(rect(a0, a0 + Lf, -110.0, 110.0), [(a0 + 50.0 + ps * (i + 0.5), 0.0, 45.0, "White lens")
                                                            for i in range(nl)], z0, z0 + 200.0, T(30.0), L, ctx['raise_'])
            fp = {"Junction indicator body": fb.pop('body')}
            fp.update(fb)
            parts["Junction indicator %s" % side] = {k: [move(rot_z(s, math.radians(ang), 0.0, 0.0), 0.0, py, 0.0)
                                                         for s in sols if s] for k, sols in fp.items()}
    # the post, hollow, open behind the head (and the position light)
    hi = _fit_bore(ctx, rp, "post")
    post_top = yb + Hb
    _add(parts, "Colour light post", round_tube(rp, rp, hi, bh, post_top, slots if hi > 0 else []))
    if not (v['theatre'] or fl != 'none' or fr != 'none'):
        _add(parts, "Colour light post cap", [lathe([(rp + 15.0, 0.0), (rp + 15.0, 30.0), (rp * 0.6, 70.0), (0.0, 90.0)],
                                                    0.0, post_top, 0.0, 20)])
    yp = (yb - 900.0) if not v['pos_light'] else (yb - 1100.0)

    def ho(_y):
        return rp
    if v['platform'] and yp > bh + 1500:
        pl, rail = platform(ctx, yp, rp, -500.0, 500.0, 800.0, v['handrail'],
                            (0.0, -(rp + 220.0)) if v['ladder'] else None)
        _add(parts, "Signal platform", pl)
        _add(parts, "Handrail", rail)
        ytopl, hand = yp, 1000.0
    else:
        ytopl, hand = yb - 300.0, 0.0
    if v['ladder']:
        _add(parts, "Ladder", ladder(ctx, 0.0, ytopl, -(rp + 220.0), ho, hand=hand))
    if v['number_plate'] and lines_of(v.get('plate_text')):
        id_plate(parts, ctx, v['plate_text'], bh + 2200.0, yb - 300.0 if v['pos_light'] else yb, rp)
    elif v['number_plate']:
        yn = bh + 2200.0
        if yn + 150 < yb:
            _add(parts, "Number plate", [box(-150.0, 150.0, yn - 100.0, yn + 100.0, rp - 3.0, rp + T(15.0))])
    if v['base']:
        _add(parts, "Signal base", [base_block(ctx, 350.0, bh, hi)])
    what = "UK %d aspect colour light signal" % n
    return parts, dict(what=what, height=max(post_top, ytop), notes=ctx['notes'], ctx=ctx)


def _indicator_box(ctx, y0, z0, colour, name, text=""):
    """A box with a lit window in front (Zs 3 above a German signal, Zs 3v below), or the number
    in lit dots."""
    th = 420.0
    y1 = y0 + th
    win = rect(-170.0, 170.0, y0 + 60.0, y1 - 60.0)
    lw = lit_window(ctx, rect(-250.0, 250.0, y0, y1), win, z0, z0 + 300.0, text, colour, name)
    out = {name: lw.pop('body')}
    out.update(lw)
    return out, y1


def colour_parts_world(v):
    """USA (target and searchlight heads, 1 to 3 of them) and German (Ks) colour light signals."""
    ctx = _setup(v)
    T, L = ctx['T'], ctx['L']
    c = v['country']
    parts = {}
    bh = 200.0 if v['base'] else 0.0
    pitch = max(150.0, v['pitch'])
    r = max(40.0, min(pitch * 0.48, v['lens'] / 2))
    rp = max(60.0, v['steel_dia'] / 2)
    yb = max(bh + 300.0, v['head_h'])
    z0 = rp - 3.0
    D = 280.0
    z1 = z0 + D
    slots = []
    if c == 'us':
        n = int(v['aspects'])
        order = {1: ["Red"], 2: ["Green", "Red"], 3: ["Green", "Yellow", "Red"]}.get(n, ["Green", "Yellow", "Red"])
        nh = max(1, min(3, int(v.get('heads', 1))))
        W = 2 * r + 140.0
        Hb = n * pitch + 80.0
        y = yb
        for h in range(nh):
            lenses = [(0.0, y + 40.0 + pitch * (n - 1 - i) + pitch / 2, r, order[i] + " lens") for i in range(n)]
            head = lamp_block(rrect(-W / 2, W / 2, y, y + Hb, W / 2 - 1.0, 8), lenses, z0, z1, T(30.0), L, ctx['raise_'])
            hp = {"Head body": head.pop('body')}
            zf = z1
            if v['backplate']:                  # the round (or racetrack) black target round the lights
                pt = T(20.0)
                bw = W + 300.0
                ol = (circle(0.0, y + Hb / 2, bw / 2, 32) if n == 1 else
                      rrect(-bw / 2, bw / 2, y - 130.0, y + Hb + 130.0, bw / 2 - 1.0, 10))
                hp["Backplate"] = [prism(ol, [circle(x, yy, rr, 20) for x, yy, rr, _c in lenses] if L is not None else [],
                                         z1 - 1.0, z1 + pt)]
                zf = z1 + pt
            for col, sols in head.items():
                hp[col] = [move(s, 0.0, 0.0, zf - z1) for s in sols]
            if v['hood'] > 0:
                hp["Hoods"] = [hood(x, yy, rr + 15.0, T(12.0), zf - 1.0, v['hood']) for x, yy, rr, _c in lenses]
            parts["Signal head" if h == 0 else "Signal head %d" % (h + 1)] = hp
            slots.append(('front', y + 30.0, y + Hb - 30.0))
            y += Hb + (420.0 if v['backplate'] else 250.0)
        post_top = y - (420.0 if v['backplate'] else 250.0)
        ytop = post_top
        names = {1: "searchlight", 2: "2 light", 3: "3 light target"}
        what = "USA %s signal%s" % (names.get(n, ""), (", %d heads" % nh) if nh > 1 else "")
    else:
        n = int(v['aspects'])
        p = pitch
        if n == 2:                               # Ks main signal: red over green
            lenses = [(0.0, p / 2, r, "Red lens"), (0.0, -p / 2, r, "Green lens")]
        elif n == 3:                             # multi-section: red on top, green and yellow under it
            lenses = [(0.0, p / 2, r, "Red lens"), (-p * 0.55, -p / 2, r, "Green lens"),
                      (p * 0.55, -p / 2, r, "Yellow lens")]
        else:                                    # distant: green and yellow side by side
            lenses = [(-p * 0.55, 0.0, r, "Green lens"), (p * 0.55, 0.0, r, "Yellow lens")]
        if v['pos_light']:                       # Kennlicht up top on the left, Zs 1 at the bottom
            rs = max(30.0, r * 0.45)
            top = max(yy for _x, yy, _r, _c in lenses)
            bot = min(yy for _x, yy, _r, _c in lenses)
            lenses += [(-p * 0.55, top + r + rs + 40.0, rs, "White lens"),
                       (0.0, bot - r - rs - 40.0, rs, "White lens")]
        xs = [x for x, _y, _r, _c in lenses]
        ys = [yy for _x, yy, _r, _c in lenses]
        rad = [rr for _x, _y, rr, _c in lenses]
        m = 120.0
        sx0 = min(x - rr for x, rr in zip(xs, rad)) - m
        sx1 = max(x + rr for x, rr in zip(xs, rad)) + m
        sy0 = min(yy - rr for yy, rr in zip(ys, rad)) - m
        sy1 = max(yy + rr for yy, rr in zip(ys, rad)) + m
        lenses = [(x, yy - sy0 + yb, rr, col) for x, yy, rr, col in lenses]
        H = sy1 - sy0
        head = lamp_block(rrect(sx0, sx1, yb, yb + H, 60.0, 4), lenses, z0, z1, T(30.0), L, ctx['raise_'])
        hp = {"Ks screen": head.pop('body')}
        for col, sols in head.items():
            hp[col] = sols
        if v['hood'] > 0:
            hp["Hoods"] = [hood(x, yy, rr + 15.0, T(12.0), z1 - 1.0, v['hood'] * 0.6) for x, yy, rr, _c in lenses]
        parts["Signal head"] = hp
        slots.append(('front', yb + 30.0, yb + H - 30.0))
        ytop = yb + H
        post_top = ytop
        if v['theatre']:
            bx, ytop = _indicator_box(ctx, ytop + 20.0, z0, "White lens", "Zs 3 speed indicator",
                                      v.get('route_text', ''))
            parts["Zs 3 speed indicator"] = bx
            post_top = ytop
        if v.get('zs3v'):
            yz = yb - 460.0
            bx, _y1 = _indicator_box(ctx, yz, z0, "Yellow lens", "Zs 3v speed indicator", v.get('route_text', ''))
            parts["Zs 3v speed indicator"] = bx
            slots.append(('front', yz + 30.0, yz + 390.0))
        what = "German %s" % {2: "Ks main signal", 3: "Ks multi-section signal"}.get(n, "Ks distant signal")
        if v['theatre']:
            what += " with Zs 3"
    hi = _fit_bore(ctx, rp, "post")
    _add(parts, "Colour light post", round_tube(rp, rp, hi, bh, post_top, slots if hi > 0 else []))
    _add(parts, "Colour light post cap", [lathe([(rp + 15.0, 0.0), (rp + 15.0, 30.0), (rp * 0.6, 70.0), (0.0, 90.0)],
                                                0.0, post_top, 0.0, 20)])
    low = yb - (500.0 if v.get('zs3v') and c == 'de' else 0.0)
    yp = low - 900.0

    def ho(_y):
        return rp
    if v['platform'] and yp > bh + 1500:
        pl, rail = platform(ctx, yp, rp, -500.0, 500.0, 800.0, v['handrail'],
                            (0.0, -(rp + 220.0)) if v['ladder'] else None)
        _add(parts, "Signal platform", pl)
        _add(parts, "Handrail", rail)
        ytopl, hand = yp, 1000.0
    else:
        ytopl, hand = low - 300.0, 0.0
    if v['ladder']:
        _add(parts, "Ladder", ladder(ctx, 0.0, ytopl, -(rp + 220.0), ho, hand=hand))
    if v['number_plate'] and c != 'de' and lines_of(v.get('plate_text')):
        id_plate(parts, ctx, v['plate_text'], bh + 2200.0, low, rp)
    elif v['number_plate']:
        mast_plate(parts, ctx, c, bh + 2200.0, low, rp)
    if v['base']:
        _add(parts, "Signal base", [base_block(ctx, 350.0, bh, hi)])
    return parts, dict(what=what, height=max(post_top, ytop), notes=ctx['notes'], ctx=ctx)


def mast_plate(parts, ctx, country, yn, below, front):
    """The number plate on the front of the post - or in Germany the Mastschild, white-red-white."""
    T = ctx['T']
    if country == 'de':
        if yn + 320 < below:
            _add(parts, "Number plate", [box(-150.0, 150.0, yn - 300.0, yn + 300.0, front - 3.0, front + T(15.0))])
            _add(parts, "Mastschild red band", [box(-150.0, 150.0, yn - 100.0, yn + 100.0, front + T(15.0) - 0.5,
                                                    front + T(15.0) + ctx['raise_'])])
        return
    if yn + 150 < below:
        _add(parts, "Number plate", [box(-150.0, 150.0, yn - 100.0, yn + 100.0, front - 3.0, front + T(15.0))])


def _walk_box(parts):
    """(x0, x1, y0, y1, z0, z1) round every solid in parts."""
    xs, ys, zs = [], [], []
    for val in parts.values():
        for sols in (val.values() if isinstance(val, dict) else [val]):
            for s in sols:
                for o, _h in s or []:
                    for p in o:
                        xs.append(p[0])
                        ys.append(p[1])
                        zs.append(p[2])
    return min(xs), max(xs), min(ys), max(ys), min(zs), max(zs)


def head_only(v):
    """A colour light head with its extras (feathers, route indicator, Zs 3...) without its post."""
    w = dict(v, kind='colour', platform=False, ladder=False, base=False, number_plate=False, head_h=2000.0)
    w = fit_country(w)
    parts, rep = (colour_parts(w) if w['country'] == 'uk' else colour_parts_world(w))
    for k in ("Colour light post", "Colour light post cap"):
        parts.pop(k, None)
    return parts, rep


def gantry_shunts(parts, ctx, v, tx, n, yg, front, gtop):
    """A shunting signal beside each head on a gantry: a position light (UK and Germany) or a
    2 light dwarf (USA), hanging below the girder or standing on its front like the heads."""
    c = v.get('country', 'uk')
    w = dict(v, kind='ground', base=False, ground_h=0.0, working=False,
             ground='dwarf2' if c == 'us' else 'pl_modern', country='us' if c == 'us' else 'uk')
    sp, _r = ground_parts(w)
    sp.pop("Ground signal stand", None)
    sp.pop("Signal base", None)
    if not sp:
        return
    x0, x1, y0, y1, z0, z1 = _walk_box(sp)
    off = 700.0
    if v.get('head_mount') == 'front':
        dz = (front + 150.0) - z0
        dy = (yg - 150.0) - y0
    else:
        dz = -70.0 + 70.0 - z0
        dy = (yg - 300.0) - y1
    hr = 50.0
    hhi = _fit_bore(ctx, hr, "hanger")
    for i, x in enumerate(tx):
        word = " (track %d)" % (i + 1) if n > 1 else ""
        xs = x + off
        for k, val in move_parts(sp, xs, dy, dz).items():
            parts["Shunt " + k[0].lower() + k[1:] + word] = val
        if v.get('head_mount') == 'front':
            ym = (yg + gtop) / 2
            _add(parts, "Head bracket" + word, [box(xs - 100.0, xs + 100.0, ym - 120.0, ym + 120.0, front - 5.0,
                                                     front + 152.0)])
        else:
            hy0 = y0 + dy + 80.0
            hang = round_tube(hr, hr, hhi, hy0, yg + 20.0, [('front', hy0 + 40.0, hy0 + 200.0)] if hhi > 0 else [],
                              cx=xs, cz=-70.0)
            hang.append(box(xs - 70.0, xs + 70.0, hy0 + 20.0, hy0 + 220.0, -70.0 + hr - 20.0, 2.0))
            hang.append(box(xs - 160.0, xs + 160.0, yg - 20.0, yg + 10.0, -front, front))
            _add(parts, "Shunt hanger" + word, hang)


def gantry_parts(v):
    """A gantry (signal bridge) straddling the tracks on two legs, or a cantilever on one leg
    reaching out over them, with a colour light head hanging over each track."""
    ctx = _setup(v)
    T = ctx['T']
    cant = v['kind'] == 'cantilever'
    parts = {}
    bh = 200.0 if v['base'] else 0.0
    n = max(1, min(6, int(v['tracks'])))
    s = max(2500.0, v['track_sp'])
    off = max(1500.0, v['leg_off'])
    yg = max(3500.0, v['gantry_h'])                # the underside of the girder, above the rails
    gh = max(400.0, v['girder_d']) / 2             # half the girder's depth (it's square)
    sgn = -1.0 if (cant and v.get('cant_side') == 'left') else 1.0
    if cant:
        legs = [0.0]
        tx = [sgn * (off + i * s) for i in range(n)]
        ends = sorted([-sgn * 500.0, tx[-1] + sgn * 900.0])
    else:
        tx = [(i - (n - 1) / 2.0) * s for i in range(n)]
        legs = [tx[0] - off, tx[-1] + off]
        ends = [legs[0] - 400.0, legs[1] + 400.0]
    xa, xb = ends
    yc = yg + gh
    # the girder, laid along the tracks' width: a lattice box, a single truss or a plate girder
    bw = T(80.0)
    style = v.get('girder', 'box')
    if style == 'truss':                          # modern: two chords with a zigzag between, in one plane
        cw, ch = 110.0, T(150.0)
        girder = [box(xa, xb, yg, yg + ch, -cw, cw), box(xa, xb, yc + gh - ch, yc + gh, -cw, cw)]
        npan = max(1, int(round((xb - xa) / (2 * gh))))
        for i in range(npan + 1):
            x = xa + (xb - xa) * i / npan
            if i in (0, npan):
                girder.append(box(x - ch / 2, x + ch / 2, yg, yc + gh, -cw, cw))
            if i < npan:
                xn = xa + (xb - xa) * (i + 1) / npan
                ya_, yb_ = (yg + ch / 2, yc + gh - ch / 2) if i % 2 == 0 else (yc + gh - ch / 2, yg + ch / 2)
                girder.append(bar((x, ya_, 0.0), (xn, yb_, 0.0), T(90.0), 2 * cw * 0.8, (0.0, 0.0, 1.0)))
        front = cw
    elif style == 'plate':                        # a plate girder: a web, flanges top and bottom, stiffeners
        fw, ft, wt = 180.0, T(40.0), T(25.0)
        girder = [box(xa, xb, yg + ft, yc + gh - ft, -wt / 2, wt / 2), box(xa, xb, yg, yg + ft, -fw, fw),
                  box(xa, xb, yc + gh - ft, yc + gh, -fw, fw)]
        nst = max(1, int(round((xb - xa) / 1200.0)))
        for i in range(nst + 1):
            x = xa + (xb - xa) * i / nst
            girder.append(box(x - T(20.0), x + T(20.0), yg + ft, yc + gh - ft, -fw + 10.0, fw - 10.0))
        front = fw
    else:
        girder = [xform(so, lambda p: (p[1], yc - p[0], p[2])) for so in lattice_post(gh, gh, xa, xb, bw, step=2 * gh)]
        front = gh
    _add(parts, "Gantry girder", girder)
    # the legs
    kind = v['post'] if v['post'] in ('steel', 'lattice', 'concrete') else 'lattice'
    lo0, lo1 = (300.0, 220.0) if kind != 'steel' else (max(100.0, v['steel_dia'] / 2 + 40.0),) * 2
    hi = _fit_bore(ctx, min(lo0, lo1), "gantry leg") if kind != 'lattice' else 0.0
    yt = yc + gh
    for j, lx in enumerate(legs):
        nm = "Gantry leg" if len(legs) == 1 else ("Gantry leg %s" % ("left" if j == 0 else "right"))
        _add(parts, nm, [move(so, lx, 0.0, 0.0) for so in make_post(kind, lo0, lo1, hi, bh, yt, [], T(80.0))])
        if v['base']:
            _add(parts, "Signal base", [move(base_block(ctx, max(300.0, lo0 + 150.0), bh, hi), lx, 0.0, 0.0)])
    if cant:                                       # a brace from the leg up under the girder
        _add(parts, "Gantry brace", [bar((sgn * lo0, yg - 2200.0, 0.0), (sgn * 2200.0, yg, 0.0), T(120.0), T(120.0))])

    def ho_leg(y):
        return lo0 + (lo1 - lo0) * (y - bh) / max(1e-6, yt - bh)
    # the walkway: on top, with a handrail both sides - or, on a truss, along the back at the bottom
    sema_g = v['kind'] == 'sema_gantry'
    if v['platform'] or sema_g:
        if style == 'truss' and not sema_g:
            yw, z0w, z1w = yg - T(50.0), -front - 900.0, -front
            edges = (z0w + 30.0,)
        else:
            yw, z0w, z1w = yt, -front - 250.0, front + 250.0
            edges = (z0w + 30.0, z1w - 30.0)
        _add(parts, "Gantry walkway", [box(xa, xb, yw, yw + T(50.0), z0w, z1w)])
        if v['handrail']:
            rw = T(35.0 * ctx.get('lad', 1.0))
            rail = []
            yt_ = yt
            yt = yw
            for zz in edges:
                nposts = max(1, int(round((xb - xa) / 1500.0)))
                for i in range(nposts + 1):
                    x = xa + 30.0 + (xb - xa - 60.0) * i / nposts
                    rail.append(box(x - rw / 2, x + rw / 2, yt, yt + 1000.0, zz - rw / 2, zz + rw / 2))
                for yy in (yt + 550.0, yt + 1000.0):
                    rail.append(bar((xa + 30.0, yy, zz), (xb - 30.0, yy, zz), rw, rw))
            yt = yt_
            _add(parts, "Handrail", rail)
    if v['ladder']:
        lx = legs[0]
        _add(parts, "Ladder", [move(so, lx, 0.0, 0.0) for so in
                               ladder(ctx, 0.0, yt, -(ho_leg(bh) + 220.0), ho_leg,
                                      hand=1000.0 if v['platform'] else 0.0) if so])
    if sema_g:                                    # a doll with its arm over each track
        dw0, dw1 = max(80.0, v['post_wb'] * 0.75), max(60.0, v['post_wt'] * 0.8)
        if v['post'] == 'steel':
            dw0 = dw1 = max(100.0, v['steel_dia'] * 0.8)
        Hd = max(1500.0, v['doll_h'])
        top = yt + Hd
        for i, x in enumerate(tx):
            word = "Track %d " % (i + 1) if n > 1 else ""
            ya = top - max(300.0, v['arm_down'])
            arms = [(v['arm'], ya)]
            if v['arm'] in ('home', 'permissive') and v['distant_below']:
                y2 = ya - max(900.0, v['dist_gap'])
                if y2 > yt + 900.0:
                    arms.append(('home2' if v['country'] == 'de' else 'distant', y2))
            mast, _ho, _hi = sema_mast(v, ctx, yt, Hd, dw0, dw1, arms, prefix=word, what="dolls")
            parts.update(move_parts(mast, x, 0.0, 0.0))
        what = "%s semaphore gantry over %d track%s" % (CNAME.get(v['country'], "UK"), n, "s" if n > 1 else "")
        return parts, dict(what=what, height=top + 100.0, notes=ctx['notes'], ctx=ctx)
    head, rep = head_only(v)
    x0, x1, y0, y1, z0, z1 = _walk_box(head)
    rp = max(60.0, v['steel_dia'] / 2)
    if v.get('head_mount') == 'front':            # standing on a bracket on the front of the girder
        dz = (front + 150.0) - (rp - 3.0)
        dy = (yg - 200.0) - y0
        for i, x in enumerate(tx):
            word = " (track %d)" % (i + 1) if n > 1 else ""
            for k, val in move_parts(head, x, dy, dz).items():
                parts[k + word] = val
            ym = (yg + yc + gh) / 2
            _add(parts, "Head bracket" + word, [box(x - 120.0, x + 120.0, ym - 150.0, ym + 150.0, front - 5.0,
                                                     front + 152.0)])
        if v.get('gan_shunt'):
            gantry_shunts(parts, ctx, v, tx, n, yg, front, yc + gh)
        what = "%s %s over %d track%s" % (CNAME.get(v['country'], "UK"), "cantilever" if cant else "gantry", n,
                                          "s" if n > 1 else "")
        return parts, dict(what=what, height=max(y1 + dy, yt + (1000.0 if v['platform'] and v['handrail'] else 0.0)),
                           notes=ctx['notes'], ctx=ctx)
    # a head hanging over each track, on a hollow hanger with the wires going up into the girder
    hz = -70.0                                    # the hanger is a little behind the head
    dy = (yg - 300.0) - y1
    dz = hz + 70.0 - (rp - 3.0)
    hr = 60.0
    hhi = _fit_bore(ctx, hr, "hanger")
    for i, x in enumerate(tx):
        word = " (track %d)" % (i + 1) if n > 1 else ""
        for k, val in move_parts(head, x, dy, dz).items():
            parts[k + word] = val
        hy0 = y0 + dy + 100.0
        hang = round_tube(hr, hr, hhi, hy0, yg + 20.0, [('front', hy0 + 50.0, hy0 + 300.0)] if hhi > 0 else [],
                          cx=x, cz=hz)
        hang.append(box(x - 80.0, x + 80.0, hy0 + 20.0, hy0 + 320.0, hz + hr - 20.0, hz + 70.0 + 2.0))
        hang.append(box(x - 200.0, x + 200.0, yg - 20.0, yg + 10.0, -front, front))      # its clamp plate
        _add(parts, "Head hanger" + word, hang)
    if v.get('gan_shunt'):
        gantry_shunts(parts, ctx, v, tx, n, yg, front, yc + gh)
    what = "%s %s over %d track%s" % (CNAME.get(v['country'], "UK"), "cantilever" if cant else "gantry", n,
                                      "s" if n > 1 else "")
    return parts, dict(what=what, height=yt + (1000.0 if v['platform'] and v['handrail'] else 0.0),
                       notes=ctx['notes'], ctx=ctx)


SIGN_TEXT = {'whistle': "W", 'stop': "STOP", 'off_ind': "OFF"}


def _letters(ctx, sp, name, text, region, z0, up):
    try:
        lines = lines_of(text)
        if not lines:
            return
        per, widest, lh = text_size(lines, 'sans', True)
        sc = fit_text(per, widest, lh, region, 0.0)
        sp.setdefault(name, []).extend(text_solids(per, sc, lh, region, z0 - 0.5, z0 + up))
    except Exception as e:
        note = "the lettering couldn't be made here (%s)" % e
        if note not in ctx['notes']:
            ctx['notes'].append(note)


def sign_parts(v):
    """A lineside sign on a post: a round speed sign (red ring), a differential or diverging speed
    sign, a UK speed board, a whistle board, a stop board, an OFF indicator, or your own words."""
    ctx = _setup(v)
    T = ctx['T']
    parts = {}
    bh = 150.0 if v['base'] else 0.0
    S = max(150.0, v['sign_size'])
    yb = max(bh + 300.0, v['sign_up'])
    kind = v.get('sign_kind', 'speed_round')
    text = SIGN_TEXT.get(kind) or (v.get('sign_text') or "").strip() or "70"
    rnd = kind in ('speed_round', 'custom_round', 'speed_diff', 'speed_div')
    rp = 45.0
    z0 = rp - 3.0
    t = T(30.0)
    zf = z0 + t
    up = max(ctx['raise_'], 6.0)
    yellow = bool(v.get('sign_yellow')) and rnd
    if kind == 'off_ind':                            # a lit box: OFF in yellow on black
        W, H, D = S, S * 0.6, 300.0
        sp = {"OFF indicator box": [box(-W / 2, W / 2, yb, yb + H, z0, z0 + D),
                                    box(-W / 2 - 30, W / 2 + 30, yb + H - 10, yb + H + 40, z0, z0 + D + 120)]}
        _letters(ctx, sp, "Yellow lens", text, (-W / 2 + 80, W / 2 - 80, yb + 80, yb + H - 80), z0 + D, up)
        parts["OFF indicator"] = sp
        top = yb + H + 40
    else:
        if rnd:
            R = S / 2
            cy = yb + R
            outline = circle(0.0, cy, R, 40)
            region = (-0.55 * R, 0.55 * R, cy - 0.45 * R, cy + 0.45 * R)
            top = yb + S
        elif kind == 'triangle':                       # Germany's Lf 6: a yellow triangle, point down
            Ht = S * 0.87
            top = yb + Ht
            outline = [(-S / 2, top), (0.0, yb), (S / 2, top)]
            region = (-S * 0.2, S * 0.2, yb + Ht * 0.42, top - Ht * 0.12)
        else:
            H = S * (0.75 if kind in ('whistle', 'stop') else 0.6)
            outline = rrect(-S / 2, S / 2, yb, yb + H, S * 0.04, 3)
            b = S * 0.08
            region = (-S / 2 + b, S / 2 - b, yb + b, yb + H - b)
            top = yb + H
        face, letters = {'speed_board': ("Sign board black", "Sign white letters"),
                         'stop': ("Sign red face", "Sign white letters")}.get(kind, ("Sign face", "Sign letters"))
        if yellow or kind == 'triangle':
            face = "Sign yellow face"
        sp = {face: [prism(outline, [], z0, zf)]}
        if rnd:
            sp["Sign red ring"] = [prism(outline, [circle(0.0, cy, 0.8 * R, 40)], zf - 0.5, zf + up)]
        elif kind == 'triangle':                       # its white edge
            e = S * 0.06
            inner = [(-S / 2 + e * 1.73, top - e), (0.0, yb + e * 2.0), (S / 2 - e * 1.73, top - e)]
            sp["Sign white edge"] = [prism(outline, [inner], zf - 0.5, zf + up)]
        elif kind in ('whistle', 'custom_rect'):
            sp["Sign black border"] = [prism(outline, [rrect(-S / 2 + S * 0.04, S / 2 - S * 0.04, yb + S * 0.04,
                                                               top - S * 0.04, S * 0.02, 3)], zf - 0.5, zf + up)]
        if kind == 'speed_diff':                       # two speeds with a line between
            ln = lines_of(text)
            a_, b_ = (ln[0], ln[1]) if len(ln) > 1 else (ln[0] if ln else "40", ln[0] if ln else "70")
            _letters(ctx, sp, letters, a_, (-0.5 * R, 0.5 * R, cy + 0.08 * R, cy + 0.6 * R), zf, up)
            _letters(ctx, sp, letters, b_, (-0.5 * R, 0.5 * R, cy - 0.6 * R, cy - 0.08 * R), zf, up)
            sp.setdefault(letters, []).append(box(-0.55 * R, 0.55 * R, cy - 0.035 * R, cy + 0.035 * R, zf - 0.5, zf + up))
        else:
            _letters(ctx, sp, letters, text, region, zf, up)
        parts["Lineside sign"] = sp
        if kind == 'speed_div':                        # an arrow board above, pointing the way
            ab0, ab1 = top + 60.0, top + 60.0 + S * 0.36
            aw = S * 0.5
            ol = rect(-aw, aw, ab0, ab1)
            ap = {"Sign face": [prism(ol, [], z0, zf)],
                  "Sign red ring": [prism(ol, [rect(-aw + S * 0.04, aw - S * 0.04, ab0 + S * 0.04, ab1 - S * 0.04)],
                                          zf - 0.5, zf + up)]}
            yc_, bh_ = (ab0 + ab1) / 2, (ab1 - ab0)
            L_ = aw * 0.7
            hd, hs, hl = 0.34 * bh_, 0.11 * bh_, 0.55 * bh_     # head half-height, shaft half-height, head length
            arrow = [(-L_, yc_), (-L_ + hl, yc_ + hd), (-L_ + hl, yc_ + hs), (L_, yc_ + hs), (L_, yc_ - hs),
                     (-L_ + hl, yc_ - hs), (-L_ + hl, yc_ - hd)]
            if v.get('sign_arrow') == 'right':
                arrow = [(-x, y) for x, y in arrow]
            ap["Sign letters"] = [prism(arrow, [], zf - 0.5, zf + up)]
            parts["Arrow board"] = ap
            top = ab1
    parts["Sign post"] = round_tube(rp, rp, 0.0, bh, top - 60.0, [])
    if v['base']:
        _add(parts, "Signal base", [base_block(ctx, 200.0, bh, 0.0)])
    what = {'speed_round': "round speed sign", 'speed_board': "speed board", 'whistle': "whistle board",
            'stop': "stop board", 'triangle': "speed announcement triangle", 'speed_diff': "differential speed sign", 'speed_div': "diverging speed sign",
            'off_ind': "OFF indicator"}.get(kind, "lineside sign")
    return parts, dict(what="%s %s (%s)" % (CNAME.get(v['country'], "UK"), what, text.replace("\n", " / ")),
                       height=top, notes=ctx['notes'], ctx=ctx)


def drill_z(solid, cx, cy, r, n=16):
    """A round hole straight through a solid made by prism() (flat top and bottom, square to z) at
    (cx, cy), if the point is inside it. Returns the solid (unchanged if the point isn't in it)."""
    if not solid:
        return solid
    caps = []
    for i, (o, hs) in enumerate(solid):
        zs = [p[2] for p in o]
        if max(zs) - min(zs) > 1e-6:
            continue
        o2 = [(p[0], p[1]) for p in o]
        if not _inside_pt((cx, cy), o2):
            continue
        if any(_inside_pt((cx, cy), [(p[0], p[1]) for p in h]) for h in hs):
            continue
        caps.append(i)
    if len(caps) != 2:
        return solid
    out = list(solid)
    zc = []
    ring = circle(cx, cy, r, n)
    for i in caps:
        o, hs = out[i]
        z = o[0][2]
        zc.append(z)
        a = area2([(p[0], p[1]) for p in o])
        loop = list(reversed(ring)) if a > 0 else list(ring)      # the hole turns the other way to its face
        out[i] = (o, list(hs) + [[(x, y, z) for x, y in loop]])
    z0, z1 = min(zc), max(zc)
    cw = list(reversed(ring))                                      # walls facing in, as prism() makes them
    for k in range(n):
        (ax, ay), (bx, by) = cw[k], cw[(k + 1) % n]
        out.append(([(ax, ay, z0), (bx, by, z0), (bx, by, z1), (ax, ay, z1)], []))
    return out


def drill_parts(val, cx, cy, r):
    """drill_z through every solid of a piece (a list, or a dict of coloured parts)."""
    if isinstance(val, dict):
        return {k: drill_parts(s, cx, cy, r) for k, s in val.items()}
    return [drill_z(s, cx, cy, r) for s in val]


def working_ground(parts, ctx, v, yc, case_keys, moving_keys, th):
    """Makes a ground disc, banner or Sh disc work: a pin hole straight through the case and the
    part that turns, and a crank behind the case (glued on the pin) with a hole for the wire."""
    f = ctx['f']
    T = ctx['T']
    rpin = (max(0.2, v.get('pin_d', 0.5)) + 0.1) * f / 2
    rwire = (max(0.2, v.get('wire_d', 0.4)) + 0.1) * f / 2
    for k in case_keys + moving_keys:
        if k in parts:
            parts[k] = drill_parts(parts[k], 0.0, yc, rpin)
    zb = 1e18
    for k in case_keys:
        for sols in (parts[k].values() if isinstance(parts[k], dict) else [parts[k]]):
            for so in sols:
                for o, _h in so or []:
                    zb = min(zb, min(p[2] for p in o))
    rb = rpin + 0.4 * f
    L_ = max(200.0, 6 * rb)
    end = rot2((L_, 0.0), th)
    plate = hull2(circle(0.0, 0.0, rb, 16) + circle(end[0], end[1], rwire + 0.4 * f, 16))
    crank = prism(plate, [circle(0.0, 0.0, rpin, 16), circle(end[0], end[1], rwire, 12)], zb - 2.0 - T(25.0), zb - 2.0)
    parts["Working crank"] = [move(crank, 0.0, yc, 0.0)]
    note = ("working: push a %.1f mm pin through the case and glue it into the part that turns, glue the crank on its "
            "back end, and hook a %.1f mm wire through the crank down to a servo" % (v.get('pin_d', 0.5),
                                                                                       v.get('wire_d', 0.4)))
    if note not in ctx['notes']:
        ctx['notes'].append(note)


LEVER_COLOURS = {'R': "red", 'Y': "yellow", 'B': "black", 'U': "blue", 'W': "white", 'K': "brown", 'G': "green"}


def frame_parts(v):
    """A signal box lever frame: a lever for each letter typed (R red signal, Y yellow distant, B black
    points, U blue facing point lock, K brown gate or crossing, G green, W white spare, - a gap).
    A small letter means the lever is pulled over."""
    ctx = _setup(v)
    T = ctx['T']
    text = "".join(ch for ch in (v.get('frame_text') or "RRYBB") if ch.upper() in LEVER_COLOURS or ch == '-')[:60]
    if not text:
        text = "RRYBB"
    n = len(text)
    pitch = 102.0                                  # 4 inches apart, as the real ones
    xs = [(i - (n - 1) / 2.0) * pitch for i in range(n)]
    xa, xb = xs[0] - 160.0, xs[-1] + 160.0
    parts = {}
    # the frame: a cast iron bed at floor level with a slot for each lever, and the end standards
    # the bed: strips along the front and back, and a bar between each pair of slots (no faces with holes)
    sw = T(18.0)
    frame = [box(xa, xb, 0.0, T(60.0), -330.0, -260.0), box(xa, xb, 0.0, T(60.0), 260.0, 330.0)]
    edges = [xa] + [e for x in xs for e in (x - sw, x + sw)] + [xb]
    for k in range(0, len(edges), 2):
        if edges[k + 1] - edges[k] > 1e-6:
            frame.append(box(edges[k], edges[k + 1], 0.0, T(60.0), -260.0, 260.0))
    frame += [box(xa, xb, -300.0, -T(60.0), -330.0, -280.0),
             box(xa, xb, -300.0, -T(60.0), 280.0, 330.0)]
    pivot_y, L = -280.0, 1650.0
    work = bool(v.get('frame_work'))
    f = ctx['f']
    rpin = (max(0.2, v.get('frame_pin', 0.5)) + 0.1) * f / 2
    rboss = max(T(45.0), rpin + 0.5 * f)

    def along_x(outline_yz, x0, x1):
        """A solid from an outline in (y, z), running along x from x0 to x1."""
        sol = prism(outline_yz, [], x0, x1)
        return xform(sol, lambda p: (p[2], p[0], p[1])) if sol else None

    def ring_x(cy, cz, r_out, r_in, x0, x1, n=16):
        """A round boss along x with a round hole through it, made of n solid wedges (no faces with holes)."""
        out = []
        for k in range(n):
            t0, t1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            q = [(cy + r_in * math.cos(t0), cz + r_in * math.sin(t0)), (cy + r_out * math.cos(t0), cz + r_out * math.sin(t0)),
                 (cy + r_out * math.cos(t1), cz + r_out * math.sin(t1)), (cy + r_in * math.cos(t1), cz + r_in * math.sin(t1))]
            out.append(along_x(q, x0, x1))
        return out

    def plate_x(y0, y1, z0, z1, cy, cz, r, x0, x1):
        """A plate across x with a square hole r each side of (cy, cz), made of four solid pieces."""
        return [along_x(rect(y0, cy - r, z0, z1), x0, x1), along_x(rect(cy + r, y1, z0, z1), x0, x1),
                along_x(rect(cy - r, cy + r, z0, cz - r), x0, x1), along_x(rect(cy - r, cy + r, cz + r, z1), x0, x1)]

    # the end standards, holed for the pivot pin (the levers print on their own: they go on a pin)
    for x in (xa, xb):
        frame += plate_x(pivot_y - rboss - 20.0, 250.0, -330.0, 330.0, pivot_y, 0.0, rpin, x - 30.0, x + 30.0)
    frame = [s_ for s_ in frame if s_]
    parts["Lever frame"] = frame
    pulled = 0
    for i, (x, ch) in enumerate(zip(xs, text)):
        if ch == '-':
            continue
        col = LEVER_COLOURS[ch.upper()]
        rev = ch.islower()
        pulled += rev
        a = math.radians(28.0 if rev else -9.0)      # back in the frame (normal) or pulled over
        nrm = (0.0, -math.sin(a), math.cos(a))        # square to the lever, towards its back

        def at(d, off=0.0):
            return (x, pivot_y + d * math.cos(a) + off * nrm[1], d * math.sin(a) + off * nrm[2])
        hw = T(25.0) / 2
        # the lever: its foot is a round boss on the pivot (holed for the pin when it works)
        lever = [bar(at(rboss * 0.6), at(L * 0.8), T(25.0), T(60.0), (1.0, 0.0, 0.0)),
                 ] + ring_x(pivot_y, 0.0, rboss, rpin, x - hw, x + hw, 20)
        if work:                                     # a tail below the pivot, holed for the wire to a servo
            rw = (max(0.2, v.get('wire_d', 0.4)) + 0.1) * f / 2
            tl = max(rboss * 3.0, 150.0)
            ty, tz = pivot_y - tl * math.cos(a), -tl * math.sin(a)
            re = rw + 0.5 * f
            ux, uz = math.cos(a), math.sin(a)                      # along the lever, upwards
            wide = min(rboss * 0.8, re)
            py_, pz_ = -uz, ux                                     # square to it
            b0 = (pivot_y - rboss * 0.9 * ux, -rboss * 0.9 * uz)
            b1 = (ty + re * 0.9 * ux, tz + re * 0.9 * uz)
            arm = [(b0[0] + wide * py_, b0[1] + wide * pz_), (b0[0] - wide * py_, b0[1] - wide * pz_),
                   (b1[0] - wide * py_, b1[1] - wide * pz_), (b1[0] + wide * py_, b1[1] + wide * pz_)]
            lever.append(along_x(hull2(arm), x - hw, x + hw))
            lever += ring_x(ty, tz, re, rw, x - hw, x + hw, 12)
        handle = [bar(at(L * 0.8), at(L), T(22.0), T(40.0), (1.0, 0.0, 0.0))]
        # the catch handle tight against the back of the handle, and its rod down the back of the lever
        ch_h = T(18.0)
        cz = -(T(40.0) / 2 + ch_h / 2 - min(T(40.0), ch_h) * 0.1)
        handle.append(bar(at(L * 0.78, cz), at(L * 0.95, cz), ch_h, ch_h, (1.0, 0.0, 0.0)))
        rod = T(12.0)
        rz = -(T(60.0) / 2 + rod / 2 - rod * 0.1)
        handle.append(bar(at(L * 0.25, rz), at(L * 0.8, rz), rod, rod, (1.0, 0.0, 0.0)))
        handle.append(bar(at(L * 0.78, rz), at(L * 0.78, cz), rod, rod, (1.0, 0.0, 0.0)) if abs(rz - cz) > 1e-6 else None)
        handle = [h for h in handle if h]
        parts["Frame lever %d" % (i + 1)] = {"Lever " + col: [s_ for s_ in lever if s_], "Lever handle": handle}
    note = ("lever frame: push a %.1f mm pin (brass or steel wire) through one frame end, every lever's boss and "
            "the other end" % v.get('frame_pin', 0.5))
    if work:
        note += (", and hook a %.1f mm wire through the hole in a lever's tail down to a servo" % v.get('wire_d', 0.4))
    if note not in ctx['notes']:
        ctx['notes'].append(note)
    what = "signal box lever frame, %d levers" % sum(1 for ch in text if ch != '-')
    if pulled:
        what += " (%d pulled)" % pulled
    return parts, dict(what=what, height=L, notes=ctx['notes'], ctx=ctx)


def rodding_parts(v):
    """A run of point rodding: rods side by side on roller stools, for the ground between the signal
    box and the points."""
    ctx = _setup(v)
    T = ctx['T']
    n = max(1, min(12, int(v.get('rods', 4))))
    Lr = max(1000.0, v.get('rod_len', 10000.0))
    sp = 150.0
    zs = [(i - (n - 1) / 2.0) * sp for i in range(n)]
    parts = {}
    y = 180.0
    rods = [bar((0.0, y, z), (Lr, y, z), T(32.0), T(32.0), (0.0, 1.0, 0.0)) for z in zs]
    parts["Point rods"] = rods
    stools = []
    k = max(1, int(round(Lr / 1800.0)))
    for i in range(k + 1):
        x = Lr * i / k
        stools.append(box(x - 60.0, x + 60.0, 0.0, 90.0, zs[0] - 110.0, zs[-1] + 110.0))     # the stool's base
        for z in zs:
            stools.append(box(x - 25.0, x + 25.0, 90.0, y - T(16.0), z - 50.0, z - 30.0))     # its cheeks
            stools.append(box(x - 25.0, x + 25.0, 90.0, y - T(16.0), z + 30.0, z + 50.0))
            stools.append(box(x - 40.0, x + 40.0, 90.0, y - T(32.0) / 2, z - 30.0, z + 30.0))         # the roller
    parts["Rodding stools"] = [s_ for s_ in stools if s_]
    return parts, dict(what="point rodding, %d rods, %.1f m long" % (n, Lr / 1000.0), height=y + 40.0,
                       notes=ctx['notes'], ctx=ctx)


def edge_ends(e):
    """A line's two ends as (x, y, z), or None if it isn't a line."""
    for a, b in (('a', 'b'), ('v0', 'v1'), ('v1', 'v2'), ('start', 'end')):
        try:
            p, q = _pos(getattr(e, a, None)), _pos(getattr(e, b, None))
        except Exception:
            continue
        if p is not None and q is not None:
            return p, q
    return None


def chain_segments(segs, tol=1e-7):
    """Joins line segments end to end into the longest open chain of points."""
    def key(p):
        return (int(round(p[0] / tol)), int(round(p[1] / tol)), int(round(p[2] / tol)))
    segs = [(a, b) for a, b in segs if key(a) != key(b)]
    if not segs:
        return []
    ends = {}
    for k, (a, b) in enumerate(segs):
        ends.setdefault(key(a), []).append(k)
        ends.setdefault(key(b), []).append(k)
    best = []
    for k0 in range(len(segs)):
        for flip in (False, True):
            a, b = segs[k0]
            if flip:
                a, b = b, a
            if len(ends[key(a)]) == 2:
                continue
            used = {k0}
            out = [a, b]
            kp = key(b)
            while True:
                cand = [j for j in ends.get(kp, []) if j not in used]
                if len(ends.get(kp, [])) != 2 or not cand:
                    break
                j = cand[0]
                used.add(j)
                p, q = segs[j]
                nxt = q if key(p) == kp else p
                out.append(nxt)
                kp = key(nxt)
            if len(out) > len(best):
                best = out
    if not best:
        a, b = segs[0]
        best = [a, b]
        used = {0}
        kp = key(b)
        while True:
            cand = [j for j in ends.get(kp, []) if j not in used]
            if not cand:
                break
            j = cand[0]
            used.add(j)
            p, q = segs[j]
            nxt = q if key(p) == kp else p
            best.append(nxt)
            kp = key(nxt)
    return best


def selected_line(scene):
    """The selected line (one or more joined lines, not face edges) as world points, or []."""
    segs = []
    for e in _items(getattr(scene, 'selection', None)):
        if getattr(e, 'mesh', None) is not None or hasattr(e, 'children'):
            continue
        vs = getattr(e, 'vertices', None)
        if vs is not None and not callable(vs) and len(_items(vs)) >= 3:
            continue                                  # a face
        ends = edge_ends(e)
        if ends:
            segs.append(ends)
    if not segs:
        return []
    span = max(v_len(v_sub(b, a)) for a, b in segs) or 1.0
    return chain_segments(segs, tol=max(1e-9, span * 1e-7))


def line_to_local(pts):
    """World points (metres, z up) to this plugin's own mm (x, y up, z towards you) - see place()."""
    return [(p[0] / SCALE, p[2] / SCALE, -p[1] / SCALE) for p in pts]


# an example line for the preview, until you've picked your own: along, up over something, round a corner
EXAMPLE_LINE = [(0.0, 0.0, 0.0), (5000.0, 0.0, 0.0), (6200.0, 900.0, 0.0), (7800.0, 900.0, 0.0), (9000.0, 0.0, 0.0),
                (9000.0, 0.0, -5000.0)]
WORLD_FRAME = ((0.0, 0.0, 0.0), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, -1.0, 0.0))


def _tip_turn(p, th, psi, at):
    """p (built along +x, y up) tipped up by th, swung round by psi, moved to at."""
    x, y, z = p
    x, y = x * math.cos(th) - y * math.sin(th), x * math.sin(th) + y * math.cos(th)
    x, z = x * math.cos(psi) + z * math.sin(psi), -x * math.sin(psi) + z * math.cos(psi)
    return (x + at[0], y + at[1], z + at[2])


def cable_run(x0, x1, inner, floor, T):
    """Round cables lying in the bottom of a trough, from x0 to x1: a mix of sizes, side by side and a
    few lying on top, as they're laid in real troughing. inner is the width inside, floor its top."""
    big = max(T(16.0), min(45.0, inner / 5))
    sizes = [1.0, 0.7, 0.85, 0.6, 0.95, 0.75]
    out = []
    u, i = -inner / 2 + 4.0, 0
    row = []
    while True:
        d = max(T(14.0), big * sizes[i % len(sizes)])
        if u + d > inner / 2 - 4.0:
            break
        row.append((u + d / 2, d))
        u += d + 2.0
        i += 1
    for k, (uc, d) in enumerate(row):
        out.append((uc, floor + d / 2, d))
    for k in range(0, len(row) - 1, 2):              # a few more lying in the dips on top
        (u1, d1), (u2, d2) = row[k], row[k + 1]
        d = max(T(14.0), min(d1, d2) * 0.8)
        out.append(((u1 + u2) / 2, floor + max(d1, d2) * 0.75 + d / 2, d))
    sols = []
    for uc, yc, d in out:
        cyl = prism(circle(0.0, 0.0, d / 2, 10), [], x0, x1)
        sols.append(xform(cyl, lambda p, uc=uc, yc=yc: (p[2], p[1] + yc, -(p[0] + uc))))
    return sols


def trough_along(v, ctx, path, U, lid_rect, y0, dims):
    """Cable troughing following a line: sections along each straight bit (tipped up or down to
    follow it over things), a junction box at each bend, posts and cables as asked."""
    w, h, t, lt, L, gap = dims
    hw = w / 2
    T = ctx['T']
    pts = [path[0]]
    for p in path[1:]:
        if v_len(v_sub(p, pts[-1])) > 1.0:
            pts.append(p)
    parts = {}
    if len(pts) < 2:
        return parts
    open_n = max(0, int(v.get('tr_open', 1)))
    cables = False                                     # left empty: put real cable in
    posts = v.get('tr_support') == 'posts'
    nseg = len(pts) - 1
    secs, lids, loose, cab, pst, boxes, blids, piece_cab = [], [], [], [], [], [], [], []
    spans = []
    angles = []
    for j in range(nseg):
        A, B = pts[j], pts[j + 1]
        d = v_sub(B, A)
        hl = math.hypot(d[0], d[2])
        th = math.atan2(d[1], max(1e-9, hl))
        psi = math.atan2(-d[2], d[0]) if hl > 1e-6 else (angles[-1][1] if angles else 0.0)
        angles.append((th, psi))
    lens = [v_len(v_sub(pts[j + 1], pts[j])) for j in range(nseg)]

    def turned(j):                                     # does the line bend sideways at point j?
        a_ = angles[j][1] - angles[j - 1][1]
        return abs(math.atan2(math.sin(a_), math.cos(a_))) > math.radians(30.0) or \
            abs(angles[j][0]) > math.radians(80.0) or abs(angles[j - 1][0]) > math.radians(80.0)
    bend = [False] + [turned(j) for j in range(1, nseg)] + [False]
    # where there's no junction box, the two sections meet on a mitre (cut to half the turn each)
    mit = [None] * (nseg + 1)
    for j in range(1, nseg):
        if not bend[j]:
            dy_ = angles[j][1] - angles[j - 1][1]
            dy_ = math.atan2(math.sin(dy_), math.cos(dy_))
            mit[j] = (math.tan(dy_ / 2), math.tan((angles[j][0] - angles[j - 1][0]) / 2))
    total = 0
    every = max(1, int(v.get('tr_every', 1)))
    bd = max(T(40.0), min(250.0, w * 0.5)) if (posts and every > 1) else 0.0     # steel bearers under the long spans
    jn = 0

    def post_at(at, psi):
        """A concrete post from the ground straight up to the troughing (or its bearer) at a joint."""
        pst.append(xform(box(-70.0, 70.0, -at[1], y0 - bd, -hw * 0.8, hw * 0.8),
                         lambda p, psi=psi, at=at: _tip_turn(p, 0.0, psi, at)))
    for j in range(nseg):
        th, psi = angles[j]
        s0 = hw if bend[j] else 0.0                    # leave room for the junction box at a bend
        s1 = lens[j] - (hw if bend[j + 1] else 0.0)
        if s1 - s0 < 50.0:
            continue
        k = max(1, int(math.ceil((s1 - s0) / L - 1e-6)))
        step = (s1 - s0) / k
        A = pts[j]
        for i in range(k):
            x0, x1 = s0 + i * step, s0 + (i + 1) * step       # the sections butt up tight
            m0 = mit[j] if i == 0 else None
            m1 = mit[j + 1] if i == k - 1 else None

            def cut(p, e0=x0, e1=x1, m0=m0, m1=m1):
                """The end of a section at a mitre: slanted by half the turn (sideways and up or down)."""
                x, y, z = p
                if m0 is not None and abs(x - e0) < 1e-6:
                    x += -z * m0[0] + y * m0[1]
                if m1 is not None and abs(x - e1) < 1e-6:
                    x += z * m1[0] - y * m1[1]
                return (x, y, z)
            tf = (lambda p, th=th, psi=psi, A=A: _tip_turn(p, th, psi, (A[0], A[1] + y0, A[2])))  # raised straight up
            piece = {"Concrete trough": [xform(xform(xform(prism(U, [], x0, x1), lambda p: (p[2], p[1], -p[0])), cut),
                                               tf)]}
            secs.append(piece)
            last = (j == nseg - 1 and i >= k - open_n)
            if last:
                lying = box(x0, x1, 0.0, lt, hw + 120.0, hw + 120.0 + (w - t - gap))
                loose.append(xform(lying, lambda p, psi=psi, A=A: _tip_turn(p, 0.0, psi, A)))
            else:
                lids.append(xform(xform(xform(prism(lid_rect, [], x0, x1), lambda p: (p[2], p[1], -p[0])), cut), tf))
            if cables:
                for c_ in cable_run(x0, x1, w - 2 * t, t, T):
                    cab.append(xform(xform(c_, cut), tf))
            if cab:                                    # the cables in this section: a piece of their own
                piece_cab.append(cab)
                cab = []
            new_span = (i == 0 and bend[j]) or j == 0 and i == 0
            if posts and (i > 0 or j == 0 or not bend[j]):    # a post under the joints (every so many)
                if jn % every == 0:
                    post_at(_tip_turn((x0, 0.0, 0.0), th, psi, A), psi)
                    new_span = True
                jn += 1
            spans.append((new_span, j, x0, x1, m0, m1, tf))
            total += 1
        if posts and j == nseg - 1:
            post_at(_tip_turn((s1, 0.0, 0.0), th, psi, A), psi)
        if posts and j < nseg - 1 and bend[j + 1]:
            jn = 0                                     # start counting again after a junction box
    # a junction box at each bend, square to the run coming in, open where the runs meet it
    for j in range(1, nseg):
        if not bend[j]:
            continue                                   # just going up or down: the sections meet
        V = pts[j]
        psi_in, psi_out = angles[j - 1][1], angles[j][1]
        dlt = math.atan2(math.sin(psi_out - psi_in), math.cos(psi_out - psi_in))
        c_, s_ = math.cos(dlt), -math.sin(dlt)         # the way out, in the box's own x and z
        out_side = ('+x' if c_ > 0 else '-x') if abs(c_) >= abs(s_) else ('+z' if s_ > 0 else '-z')
        open_sides = {'-x', out_side}
        jb = [box(-hw, hw, y0, y0 + t, -hw, hw)]
        for side in ('+x', '-x', '+z', '-z'):
            if side in open_sides:
                continue
            if side == '+x':
                jb += [box(hw - t / 2, hw, y0, y0 + h, -hw, hw), box(hw - t, hw - t / 2, y0, y0 + h - lt, -hw, hw)]
            elif side == '-x':
                jb += [box(-hw, -hw + t / 2, y0, y0 + h, -hw, hw), box(-hw + t / 2, -hw + t, y0, y0 + h - lt, -hw, hw)]
            elif side == '+z':
                jb += [box(-hw, hw, y0, y0 + h, hw - t / 2, hw), box(-hw, hw, y0, y0 + h - lt, hw - t, hw - t / 2)]
            else:
                jb += [box(-hw, hw, y0, y0 + h, -hw, -hw + t / 2), box(-hw, hw, y0, y0 + h - lt, -hw + t / 2, -hw + t)]
        for cx in (-1, 1):
            for cz in (-1, 1):
                jb.append(box(cx * hw - (t if cx > 0 else 0), cx * hw + (0 if cx > 0 else t), y0, y0 + h,
                              cz * hw - (t if cz > 0 else 0), cz * hw + (0 if cz > 0 else t)))
        tfb = (lambda p, psi=psi_in, V=V: _tip_turn(p, 0.0, psi, V))
        boxes.append([xform(s_x, tfb) for s_x in jb])
        blids.append(xform(box(-hw + t / 2 + gap, hw - t / 2 - gap, y0 + h - lt, y0 + h, -hw + t / 2 + gap,
                               hw - t / 2 - gap), tfb))
        if posts:
            pst.append(xform(box(-70.0, 70.0, -V[1], y0, -hw * 0.8, hw * 0.8), tfb))
    # the steel bearers: one solid bearer from post to post (straight where the run is straight,
    # mitred where it bends or goes up or down), each a piece of its own
    bearers = []
    if bd > 0:
        cur = []
        for sp in spans:
            if sp[0] and cur:
                bearers.append(cur)
                cur = []
            cur.append(sp)
        if cur:
            bearers.append(cur)
    bearer_pieces = []
    for grp in bearers:
        sols = []
        k0 = 0
        while k0 < len(grp):                          # one box for each straight stretch
            k1 = k0
            while k1 + 1 < len(grp) and grp[k1 + 1][1] == grp[k0][1]:
                k1 += 1
            _n, j_, xa, _x, ma, _m, tf_ = grp[k0]
            _n, _j, _x, xb, _m, mb, _t = grp[k1]

            def cut_b(p, e0=xa, e1=xb, m0=ma, m1=mb):
                x, y, z = p
                if m0 is not None and abs(x - e0) < 1e-6:
                    x += -z * m0[0] + y * m0[1]
                if m1 is not None and abs(x - e1) < 1e-6:
                    x += z * m1[0] - y * m1[1]
                return (x, y, z)
            sols.append(xform(xform(box(xa, xb, -bd, 0.0, -w * 0.3, w * 0.3), cut_b), tf_))
            k0 = k1 + 1
        bearer_pieces.append(sols)
    for i, bp in enumerate(bearer_pieces):
        parts["Steel bearer %d" % (i + 1)] = bp
    # every section, lid and post is a piece of its own, so each one lies flat for printing
    for i, pc in enumerate(secs):
        parts["Trough section %d" % (i + 1)] = pc
    for i, cb_ in enumerate(piece_cab):
        parts["Signal cables %d" % (i + 1)] = cb_
    for i, ld in enumerate(lids):
        parts["Trough lid %d" % (i + 1)] = [ld]
    for i, ld in enumerate(loose):
        parts["Trough lid %d (off)" % (len(lids) + i + 1)] = [ld]
    for i, bx in enumerate(boxes):
        parts["Trough junction box %d" % (i + 1)] = bx
        parts["Trough junction lid %d" % (i + 1)] = [blids[i]]
    for i, p_ in enumerate(pst):
        parts["Trough post %d" % (i + 1)] = [p_]
    return parts, total


def trough_parts(v):
    """Concrete cable troughing: U-shaped sections with lids sitting in a rebate, in a straight run,
    round a corner or at a T junction (with a junction box), laid on the ground, sunk in it or
    raised on concrete posts - with the cables inside if you like and a lid or two left off."""
    ctx = _setup(v)
    T = ctx['T']
    w = max(120.0, v.get('tr_w', 300.0))
    h = max(80.0, v.get('tr_h', 220.0))
    t = max(T(25.0), min(w / 3, v.get('tr_t', 45.0)))
    lt = max(T(20.0), min(h / 3, v.get('tr_lid', 40.0)))
    L = max(300.0, v.get('tr_len', 1000.0))
    n = max(1, min(40, int(v.get('tr_n', 6))))
    shape = v.get('tr_shape', 'straight')
    sup = v.get('tr_support', 'ground')
    gap = max(4.0, 0.15 * ctx['f'])                 # the joint between sections (and round the lids)
    y0 = {'buried': -(h - 60.0), 'posts': max(200.0, v.get('tr_up', 500.0))}.get(sup, 0.0)
    hw = w / 2
    # the U, seen end on (u across, y up), with a rebate along each top edge for the lid
    U = [(-hw, 0.0), (hw, 0.0), (hw, h), (hw - t / 2, h), (hw - t / 2, h - lt), (hw - t, h - lt), (hw - t, t),
         (-hw + t, t), (-hw + t, h - lt), (-hw + t / 2, h - lt), (-hw + t / 2, h), (-hw, h)]

    if shape in ('line', 'straight', 'bend'):          # follow a line (yours, or a straight one or a corner)
        if shape == 'straight':
            path = [(0.0, 0.0, 0.0), (n * L, 0.0, 0.0)]
        elif shape == 'bend':
            path = [(n * L + hw, 0.0, 0.0), (0.0, 0.0, 0.0), (0.0, 0.0, n * L + hw)]
        else:
            path = v.get('_path') or EXAMPLE_LINE
            if not v.get('_path'):
                ctx['notes'].append("the preview shows an example line - select your own line before building")
        lid_r = rect(-hw + t / 2 + gap / 2, hw - t / 2 - gap / 2, h - lt, h)
        parts, total = trough_along(v, ctx, path, U, lid_r, y0, (w, h, t, lt, L, gap))
        ys = [p[1] for p in path]
        return parts, dict(what="concrete cable troughing %s, %d sections" % (
                               {'straight': "in a straight run", 'bend': "round a corner"}.get(shape, "along a line"), total),
                           height=max(ys) + y0 + h, notes=ctx['notes'], ctx=ctx)

    def along(poly, x0, x1):
        """poly (u, y) run along x from x0 to x1 (u is across, to -z)."""
        return xform(prism(poly, [], x0, x1), lambda p: (p[2], p[1] + y0, -p[0]))
    runs = {'straight': [0], 'bend': [0, 1], 'tee': [0, 1, 2]}.get(shape, [0])
    start = 0.0 if shape == 'straight' else hw
    turn = {0: lambda p: p, 1: lambda p: (-p[2], p[1], p[0]), 2: lambda p: (-p[0], p[1], -p[2])}
    parts = {}
    open_n = max(0, min(n, int(v.get('tr_open', 1))))
    cables = False                                     # left empty: put real cable in
    for r in runs:
        rot = turn[r]
        word = "" if len(runs) == 1 else " (run %d)" % (r + 1)
        secs, lids, loose = [], [], []
        for i in range(n):
            x0 = start + i * L                       # the sections butt up tight
            x1 = start + (i + 1) * L
            secs.append(xform(along(U, x0, x1), rot))
            lid = rect(-hw + t / 2 + gap / 2, hw - t / 2 - gap / 2, h - lt, h)
            if i >= n - open_n:                      # this lid's off: it's lying beside the trough
                lying = box(x0, x1, 0.0, lt, hw + 120.0, hw + 120.0 + (w - t - gap))     # flat on the ground
                loose.append(xform(lying, rot))
            else:
                lids.append(xform(along(lid, x0, x1), rot))
        parts["Concrete trough" + word] = secs
        if lids:
            parts["Trough lids" + word] = lids
        if loose:
            parts["Trough lids off" + word] = loose
        if cables:
            cab = []
            for i in range(n):                       # a length in each section (so the preview draws them right)
                cab += [xform(move(c_, 0.0, y0, 0.0), rot) for c_ in cable_run(start + i * L, start + (i + 1) * L,
                                                                              w - 2 * t, t, T)]
            parts["Signal cables" + word] = cab
        if sup == 'posts':                           # a concrete post under every joint
            posts = []
            for i in range(n + 1):
                x = start + i * L
                if shape != 'straight' and i == 0:
                    continue
                posts.append(xform(box(x - 70.0, x + 70.0, 0.0, y0, -hw * 0.8, hw * 0.8), rot))
            parts["Trough posts" + word] = posts
    if shape != 'straight':                          # the junction box the runs meet at
        jb = [box(-hw, hw, y0, y0 + t, -hw, hw)]
        sides = {'+x': 0 in runs, '+z': 1 in runs, '-x': 2 in runs, '-z': False}
        for side, open_ in sides.items():
            if open_:
                continue
            if side == '+x':
                jb += [box(hw - t / 2, hw, y0, y0 + h, -hw, hw), box(hw - t, hw - t / 2, y0, y0 + h - lt, -hw, hw)]
            elif side == '-x':
                jb += [box(-hw, -hw + t / 2, y0, y0 + h, -hw, hw), box(-hw + t / 2, -hw + t, y0, y0 + h - lt, -hw, hw)]
            elif side == '+z':
                jb += [box(-hw, hw, y0, y0 + h, hw - t / 2, hw), box(-hw, hw, y0, y0 + h - lt, hw - t, hw - t / 2)]
            else:
                jb += [box(-hw, hw, y0, y0 + h, -hw, -hw + t / 2), box(-hw, hw, y0, y0 + h - lt, -hw + t / 2, -hw + t)]
        for cx in (-1, 1):                            # corner posts
            for cz in (-1, 1):
                jb.append(box(cx * hw - (t if cx > 0 else 0), cx * hw + (0 if cx > 0 else t), y0, y0 + h,
                              cz * hw - (t if cz > 0 else 0), cz * hw + (0 if cz > 0 else t)))
        parts["Trough junction box"] = jb
        parts["Trough lids (junction)"] = [box(-hw + t / 2 + gap, hw - t / 2 - gap, y0 + h - lt, y0 + h,
                                               -hw + t / 2 + gap, hw - t / 2 - gap)]
        if sup == 'posts':
            parts["Trough posts (junction)"] = [box(-70.0, 70.0, 0.0, y0, -hw * 0.8, hw * 0.8)]
    # every section, lid, cable and post a piece of its own, so each lies flat for printing
    for key in list(parts.keys()):
        val = parts[key]
        if isinstance(val, list) and len(val) > 1:
            del parts[key]
            for i, so in enumerate(val):
                parts["%s %d" % (key, i + 1)] = [so]
    what = "concrete cable troughing, %s, %d sections%s" % (
        {'straight': "straight run", 'bend': "a corner", 'tee': "a T junction"}.get(shape, "run"), n,
        " in each run" if len(runs) > 1 else "")
    return parts, dict(what=what, height=y0 + h, notes=ctx['notes'], ctx=ctx)


def ground_parts(v):
    ctx = _setup(v)
    T, L = ctx['T'], ctx['L']
    parts = {}
    bh = 80.0 if v['base'] else 0.0
    gh = max(bh + 100.0, v['ground_h'])
    work = None
    rp = 80.0
    z0 = rp - 3.0
    if v['ground'] in ('pl', 'pl_modern', 'pl_yellow', 'los'):
        g = v['ground']
        y0, y1 = gh, gh + 450.0
        bl, br = {'pl': ("Red", "White"), 'pl_modern': ("Red", "Red"), 'pl_yellow': ("Yellow", "Yellow"),
                  'los': ("Red", "Red")}[g]
        lenses = [(-110.0, y0 + 120.0, 55.0, bl + " lens"), (110.0, y0 + 120.0, 55.0, br + " lens")]
        if g != 'los':                                   # limit of shunt: the top light is blanked off
            lenses.append((-110.0, y0 + 330.0, 55.0, "White lens"))
        blk = lamp_block(pl_case(-225.0, 225.0, y0, y1), lenses, z0, z0 + 250.0, T(30.0), L, ctx['raise_'])
        gp = {"Position light case": blk.pop('body')}
        gp.update(blk)
        if g == 'los':
            gp["Position light case"].append(prism(circle(-110.0, y0 + 330.0, 60.0, 20), [], z0 + 249.0, z0 + 262.0))
        gp["Hoods"] = [hood(x, y, 70.0, T(12.0), z0 + 249.0, 90.0) for x, y, _r, _c in lenses]
        parts["Ground position light"] = gp
        what = {'pl': "UK ground position light (red and white)", 'pl_modern': "UK ground position light (two red)",
                'pl_yellow': "UK yellow position light (shunt ahead)", 'los': "UK limit of shunt signal"}[g]
    elif v['ground'] in ('dwarf2', 'dwarf3'):           # USA: a squat head close to the ground
        n = 2 if v['ground'] == 'dwarf2' else 3
        cols = ["Yellow", "Red"] if n == 2 else ["Green", "Yellow", "Red"]
        rr, pt = 75.0, 200.0
        y0 = gh
        y1 = y0 + n * pt + 60.0
        lenses = [(0.0, y0 + 30.0 + pt * (n - 1 - i) + pt / 2, rr, cols[i] + " lens") for i in range(n)]
        blk = lamp_block(rrect(-160.0, 160.0, y0, y1, 150.0, 6), lenses, z0, z0 + 260.0, T(30.0), L, ctx['raise_'])
        gp = {"Dwarf signal case": blk.pop('body')}
        for col, sols in blk.items():
            gp[col] = sols
        gp["Hoods"] = [hood(x, y, r_ + 12.0, T(12.0), z0 + 259.0, 150.0) for x, y, r_, _c in lenses]
        parts["Dwarf signal"] = gp
        what = "USA %d light dwarf signal" % n
    elif v['ground'] in ('banner', 'banner_green'):     # UK banner repeater: a black bar across a disc
        R = 380.0
        yc = gh + R + 80.0
        zd = z0 + 200.0
        t = T(15.0)
        sq = rrect(-R - 70.0, R + 70.0, yc - R - 70.0, yc + R + 70.0, 90.0, 5)
        cp = {"Disc case": [prism(sq, [], z0, zd),
                            prism(sq, [rrect(-R - 20.0, R + 20.0, yc - R - 20.0, yc + R + 20.0, 60.0, 5)], zd, zd + 60.0)]}
        parts["Banner case"] = cp
        bar_ = prism(rect(-R * 0.98, R * 0.98, -R * 0.13, R * 0.13), [], zd + t - 0.5, zd + t + ctx['raise_'])
        green = v['ground'] == 'banner_green'
        th = -math.radians(45.0) if (v['state'] != 'on' or green) else 0.0
        parts["Banner"] = {("Green lens" if green else "Disc face"):
                           [move(prism(circle(0.0, 0.0, R, 40), [], zd - 0.5, zd + t), 0.0, yc, 0.0)],
                           "Banner black bar": [move(rot_z(bar_, th, 0.0, 0.0), 0.0, yc, 0.0)]}
        what = "UK banner repeater (%s)" % ("green" if green else ("off" if th else "on"))
        if v.get('working'):                       # the bar turns: its own piece, on a pin
            parts["Banner arm"] = {"Banner black bar": parts["Banner"].pop("Banner black bar")}
            work = (yc, ["Banner case", "Banner"], ["Banner arm"], th)
    elif v['ground'] == 'sh':                            # Germany: Sh 0 - a black bar on a white disc
        R = 300.0
        yc = gh + 340.0
        zd = z0 + 120.0
        t = T(15.0)
        case = lamp_block(rect(-190.0, 190.0, gh, gh + 200.0), [(0.0, gh + 100.0, 45.0, "White lens")],
                          z0, z0 + 220.0, T(30.0), L, ctx['raise_'])
        cp = {"Disc case": case.pop('body')}
        cp["Disc case"].append(box(-R - 30.0, R + 30.0, yc - R - 30.0, yc + R + 30.0, z0, zd))     # the black plate
        cp.update(case)
        parts["Sh disc case"] = cp
        bar_ = prism(rrect(-R * 0.8, R * 0.8, -R * 0.14, R * 0.14, R * 0.05, 3), [], zd + t - 0.5, zd + t + ctx['raise_'])
        th = math.radians(45.0) if v['state'] != 'on' else 0.0
        parts["Sh disc"] = {"Disc face": [move(prism(circle(0.0, 0.0, R, 32), [], zd, zd + t), 0.0, yc, 0.0)],
                            "Sh 0 black bar": [move(rot_z(bar_, th, 0.0, 0.0), 0.0, yc, 0.0)]}
        what = "German Sh %d shunting disc" % (1 if th else 0)
        if v.get('working'):
            parts["Sh disc bar"] = {"Sh 0 black bar": parts["Sh disc"].pop("Sh 0 black bar")}
            work = (yc, ["Sh disc case", "Sh disc"], ["Sh disc bar"], th)
    else:
        R = 240.0
        yc = gh + 300.0
        ly = yc - 0.62 * R
        y0, y1 = gh, yc + R * 0.6
        blk = lamp_block(rect(-190.0, 190.0, y0, y1), [(0.0, ly, 45.0, "White lens")], z0, z0 + 250.0, T(30.0), L, ctx['raise_'])
        cp = {"Disc case": blk.pop('body')}
        cp.update(blk)
        parts["Disc case"] = cp
        zd = z0 + 250.0 + 40.0
        t = T(15.0)
        g1 = (0.0, ly - yc)
        off = math.radians(45.0)
        g2 = rot2(g1, off)
        band_h = 0.28 * 2 * R
        bandpts = []
        a = math.asin(min(1.0, band_h / 2 / R))
        for k in range(9):
            ang = -a + 2 * a * k / 8
            bandpts.append((R * math.cos(ang), R * math.sin(ang)))
        for k in range(9):
            ang = math.pi - a + 2 * a * k / 8
            bandpts.append((R * math.cos(ang), R * math.sin(ang)))
        disc = {"Disc face": [prism(circle(0.0, 0.0, R, 28), [circle(g1[0], g1[1], 50.0, 16), circle(g2[0], g2[1], 50.0, 16)], zd, zd + t),
                              prism(circle(0.0, 0.0, 45.0, 12), [], zd - 45.0, zd)],
                "Disc red band": [prism(bandpts, [], zd + t - 0.5, zd + t + ctx['raise_'])]}
        th = -off if v['state'] == 'off' else 0.0
        parts["Ground disc"] = {k: [move(rot_z(s, th, 0.0, 0.0), 0.0, yc, 0.0) for s in sols if s] for k, sols in disc.items()}
        what = "UK ground disc signal"
        if v.get('working'):
            work = (yc, ["Disc case"], ["Ground disc"], th)
    hi = _fit_bore(ctx, rp, "stand")
    stand_top = gh + 300.0
    if work is not None:
        working_ground(parts, ctx, v, *work)
        stand_top = gh + 120.0                     # clear of the crank
    top = max(p[1] for sols in [parts[k] for k in parts] for val in (sols.values() if isinstance(sols, dict) else [sols])
              for s in val if s for o, _h in s for p in o)
    _add(parts, "Ground signal stand", round_tube(rp, rp, hi, bh, stand_top,
                                                  [('front', gh + 20.0, stand_top - 20.0)] if hi > 0 else []))
    if v['base']:
        _add(parts, "Signal base", [base_block(ctx, 250.0, bh, hi)])
    return parts, dict(what=what, height=top, notes=ctx['notes'], ctx=ctx)


def signal_parts(v):
    v = fit_country(v)
    k = v.get('kind', 'sema')
    if k in ('gantry', 'cantilever', 'sema_gantry'):
        return gantry_parts(v)
    if k == 'sign':
        return sign_parts(v)
    if k == 'frame':
        return frame_parts(v)
    if k == 'rodding':
        return rodding_parts(v)
    if k == 'trough':
        return trough_parts(v)
    if k == 'colour' and v['country'] != 'uk':
        return colour_parts_world(v)
    if k == 'bracket':
        return bracket_parts(v)
    if k == 'colour':
        return colour_parts(v)
    if k == 'ground':
        return ground_parts(v)
    return sema_parts(v)


def frame_for(polys, v):
    """(origin, across, up, out) in world metres: on the picked face, facing along its long side
    (Turn swings it round), or at the origin facing you in the front view."""
    up = (0.0, 0.0, 1.0)
    if not polys:
        O, out = (0.0, 0.0, 0.0), (0.0, -1.0, 0.0)
    else:
        pts = polys[0]
        n = _newell(pts)
        best = max(range(len(pts)), key=lambda i: v_len(v_sub(pts[(i + 1) % len(pts)], pts[i])))
        e = v_sub(pts[(best + 1) % len(pts)], pts[best])
        out = v_norm((e[0], e[1], 0.0))
        if v_len(out) < 1e-9:
            out = (0.0, -1.0, 0.0)
        zs = [p[2] for p in pts]
        cz = max(zs) if abs(n[2]) > 0.7 else min(zs)
        O = (sum(p[0] for p in pts) / len(pts), sum(p[1] for p in pts) / len(pts), cz)
    a = math.radians(v.get('turn', 0.0))
    ca, sa = math.cos(a), math.sin(a)
    out = (out[0] * ca - out[1] * sa, out[0] * sa + out[1] * ca, 0.0)
    across = v_cross(up, out)
    return O, across, up, out


def place(parts, frame):
    """The parts in world metres."""
    O, across, up, out = frame
    S = SCALE

    def P(p):
        return (O[0] + (across[0] * p[0] + out[0] * p[2]) * S,
                O[1] + (across[1] * p[0] + out[1] * p[2]) * S,
                O[2] + p[1] * S)

    def go(d):
        res = {}
        for nm, val in d.items():
            if isinstance(val, dict):
                res[nm] = go(val)
            else:
                res[nm] = [[([P(p) for p in outer], [[P(p) for p in h] for h in hs]) for outer, hs in so] for so in val if so]
        return res
    return go(parts)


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
    safe = "".join(ch for ch in name if ch not in '\\/:*?"<>|').strip() or "My signal"
    with open(os.path.join(PRESETS_DIR, safe + ".json"), "w", encoding="utf-8") as f:
        json.dump(values, f, indent=1)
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

EDDY_TIPS = {}


# ---------------------------------------------------------------------------
# Show / hide: the lines on the Signals tab of the 3D Show / Hide window
# ---------------------------------------------------------------------------
SHOW_HIDE = [
    ('frame', "Lever frames, point rodding and cable troughing", ("frame lever", "lever frame", "point rods", "rodding",
                                                                   "trough", "cables")),
    ('access', "Ladders, platforms, walkways and handrails", ("ladder", "platform", "walkway", "handrail")),
    ('arms', "Arms, discs and banners", ("arm", "disc", "banner", "crank")),
    ('gantry', "Gantry girders, legs and hangers", ("gantry", "hanger", "head bracket")),
    ('heads', "Heads, position lights, indicators and dwarfs", ("head", "position light", "indicator", "dwarf",
                                                                 "zs 3", "shunt")),
    ('signs', "Lineside signs", ("lineside sign", "arrow board", "off indicator", "sign post")),
    ('posts', "Posts, bases, levers and rods", ("post", "doll", "finial", "base", "stand", "plate", "bracket",
                                               "lever", "rod", "beam", "cap", "mounting")),
]
SHOW_HIDE_TIPS = {
    'frame': "The signal box lever frames and the point rodding.",
    'access': "The ladders, lamp platforms, gantry walkways and handrails - out of the way to see the signal.",
    'arms': "The semaphore arms and their spectacles, ground discs, banners and Sh discs.",
    'heads': "Colour light heads, position lights, route indicators, Zs 3 boxes and dwarf signals.",
    'gantry': "The gantry girders and legs, and what the heads hang from.",
    'signs': "Speed signs, whistle and stop boards, OFF indicators and their posts.",
    'posts': "Posts, dolls, bases, number plates, brackets, and the levers and down rods.",
}


def show_hide_groups(scene):
    """{key: [groups]} for each line of the Signals tab, looking inside every signal built."""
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
            if name.startswith("Signal - "):
                for c in _items(getattr(g, 'children', None)):
                    if id(c) not in seen:
                        seen.add(id(c))
                        match(c)
                continue
            walk(_items(getattr(g, 'children', None)), inside, depth + 1)
    walk(_items(getattr(scene, 'groups', None)), False)
    return found


# ---------------------------------------------------------------------------
# The window - laid out like the other 3D plugins: preview and key on the left, the settings
# pages on the right, presets and Build along the bottom
# ---------------------------------------------------------------------------
TABS = ("Post", "Arm", "Head", "Gantry", "Sign", "Lineside", "Extras", "LEDs")

# (tab, key, label, options, tip)
COMBOS = [
    ("Post", 'post', "Post", POSTS, "What the post is made of. Wood and concrete posts taper; lattice posts are open, "
                                    "so the wires just run up inside."),
    ("Post", 'finial', "Finial (top of the post)", FINIALS, "What sits on top of the post."),
    ("Post", 'main_doll', "Tallest doll", MAIN_DOLL, "Bracket signals: which doll is the tall one (the main line)."),
    ("Arm", 'quadrant', "Quadrant", QUADRANTS, "Upper quadrant: the arm goes up to clear. Lower quadrant (GWR): it drops."),
    ("Arm", 'arm', "Arm", ARMS, "Home: square end, red with a white stripe. Distant: fishtail end, yellow with a black "
                               "chevron."),
    ("Arm", 'state', "Arm (or disc) shows", STATES, "On: horizontal (danger, or caution for a distant). Off: raised "
                                                   "(or dropped) to clear. Ground discs turn too."),
    ("Head", 'aspects', "Aspects", ASPECTS, "How many lights: 2 (red and green, or yellow and green), 3 (green, yellow, "
                                           "red) or 4 (yellow, green, yellow, red - top to bottom)."),
    ("Head", 'two_kind', "2 aspect is", TWO_KIND, "A 2 aspect head: a stop signal (red and green) or a distant "
                                                  "(yellow and green)."),
    ("Head", 'feather_l', "Feather (junction) to the left", FEATHERS, "A row of 5 white lights pointing the way a "
                                                                    "train is routed, above the head."),
    ("Head", 'feather_r', "Feather (junction) to the right", FEATHERS, "A row of 5 white lights pointing the way a "
                                                                     "train is routed, above the head."),
    ("Gantry", 'girder', "Girder", GIRDERS, "A lattice box (walkway on top), a single modern truss (walkway along "
                                            "the back) or a plate girder."),
    ("Gantry", 'head_mount', "Heads", HEAD_MOUNTS, "Hanging below the girder, or standing on a bracket on its front "
                                                   "(the modern way)."),
    ("Lineside", 'tr_shape', "Troughing", TR_SHAPES, "A straight run, a corner or a T junction (with a junction box)."),
    ("Lineside", 'tr_support', "Troughing sits", TR_SUPPORTS, "On the ground, sunk in it with the lids just "
                                                               "showing, or up on concrete posts."),
    ("Sign", 'sign_arrow', "Arrow", SIGN_ARROWS, "Diverging speed sign: which way the arrow points."),
    ("Sign", 'sign_kind', "Sign", SIGN_KINDS, "What the sign is. For the speed signs and your own words, type the "
                                              "words below."),
    ("Gantry", 'cant_side', "Cantilever reaches", CANT_SIDE, "Cantilevers: which way it reaches out over the "
                                                                "tracks from its leg."),
    ("Head", 'ground', "Ground signal", GROUNDS, "A modern position light (red and white lights) or an old disc "
                                                 "(shunt) signal."),
    ("LEDs", 'model_scale', "Your model scale", [(s[0], s[1]) for s in SCALES],
     "The scale you'll print at. It only sizes the LED pockets, the wire hole and the thinnest parts, so they come "
     "out right after Scale Studio has scaled the signal down."),
    ("LEDs", 'led', "LEDs", LEDS, "The LEDs you'll use. The usual: 0402 for N and TT, 0603 for OO and HO, 1.8 mm for O, "
                                  "3 mm for gauge 1 and G."),
]

# (tab, key, label, low, high, decimals, suffix, tip)
FIELDS = [
    ("Post", 'post_h', "A   Post height (ground to top)", 2000.0, 20000.0, 0, " mm",
     "From the ground to the top of the post (the finial goes on top)."),
    ("Post", 'post_wb', "F   Post width at the bottom", 80.0, 1000.0, 0, " mm", "How wide the post is at the bottom."),
    ("Post", 'post_wt', "G   Post width at the top", 60.0, 1000.0, 0, " mm", "How wide the post is at the top."),
    ("Post", 'steel_dia', "Tubular post across", 100.0, 800.0, 0, " mm",
     "Tubular steel posts and colour light posts: how thick the post is."),
    ("Post", 'bracket_h', "M   Bracket height", 2500.0, 15000.0, 0, " mm", "Bracket signals: from the ground to the bracket."),
    ("Post", 'dolls', "Dolls on the bracket", 2, 3, None, "", "Bracket signals: 2 or 3 dolls (small posts), each with its arm."),
    ("Post", 'doll_h', "N   Tall doll", 1200.0, 6000.0, 0, " mm", "Bracket signals: the height of the tall doll."),
    ("Post", 'doll_short', "P   Short dolls", 1200.0, 6000.0, 0, " mm", "Bracket signals: the height of the other dolls."),
    ("Post", 'doll_sp', "Q   Doll spacing", 600.0, 4000.0, 0, " mm", "Bracket signals: how far apart the dolls are."),
    ("Arm", 'arm_down', "B   Arm below the top", 300.0, 3000.0, 0, " mm", "How far below the top of the post the arm pivots."),
    ("Arm", 'arm_len', "C   Arm length", 500.0, 3000.0, 0, " mm", "From the post to the end of the arm."),
    ("Arm", 'arm_w', "D   Arm width", 100.0, 800.0, 0, " mm", "How deep the arm is, top to bottom."),
    ("Arm", 'arm_t', "Arm thickness", 5.0, 100.0, 0, " mm",
     "How thick the arm is (never thinner than the thinnest part on the LEDs page, so it prints)."),
    ("Arm", 'lamp_drop', "E   Lamp below the arm", 250.0, 1000.0, 0, " mm",
     "The lamp sits on the post this far below the arm's pivot; the arm's coloured glasses pass in front of it."),
    ("Arm", 'off_angle', "Off angle", 10.0, 80.0, 0, " deg", "How far the arm turns when it's off (45 is usual)."),
    ("Arm", 'pin_d', "Pivot pin (model mm)", 0.2, 1.5, 1, " mm",
     "The wire you'll pivot the arm on (brass or steel). The hole is made 0.1 mm bigger so the arm turns freely."),
    ("Lineside", 'frame_pin', "Lever pivot pin (model mm)", 0.2, 1.5, 1, " mm",
     "Lever frames: the wire the levers pivot on, through the frame ends and every lever. The hole is made 0.1 mm bigger so they turn freely."),
    ("Arm", 'wire_d', "Operating wire (model mm)", 0.2, 1.0, 1, " mm",
     "The wire from the spectacle down to the servo. The hole is made 0.1 mm bigger."),
    ("Arm", 'dist_gap', "Distant below the home", 900.0, 4000.0, 0, " mm",
     "With a distant below: how far below the home arm it is."),
    ("Head", 'head_h', "H   Head height (ground to its foot)", 500.0, 12000.0, 0, " mm",
     "Colour lights: from the ground to the bottom of the head."),
    ("Head", 'lens', "J   Lens size", 80.0, 400.0, 0, " mm", "Colour lights: across each lens."),
    ("Head", 'pitch', "K   Lens spacing", 150.0, 600.0, 0, " mm", "Colour lights: from one lens to the next."),
    ("Head", 'hood', "L   Hood length", 0.0, 800.0, 0, " mm", "How far the hood over each lens sticks out. 0 = no hoods."),
    ("Head", 'heads', "Heads (one above the other)", 1, 3, None, "",
     "USA: how many heads on the mast, one above the other, each with its own lights."),
    ("Head", 'ground_h', "Ground signal: up from the ground", 100.0, 2000.0, 0, " mm",
     "Ground signals: how high the bottom of the case is."),
    ("Gantry", 'tracks', "R   Tracks under it", 1, 6, None, "", "How many tracks it spans: a head hangs over each one."),
    ("Gantry", 'track_sp', "S   Track spacing (centre to centre)", 2500.0, 8000.0, 0, " mm",
     "From the middle of one track to the next. About 3400 in the UK, 4000 to 4300 in the USA, 4500 in Germany."),
    ("Gantry", 'gantry_h', "T   Height to the underside of the girder", 3500.0, 12000.0, 0, " mm",
     "From the rails up to the bottom of the girder. The heads hang just below it."),
    ("Gantry", 'leg_off', "U   Leg out from the outer track", 1500.0, 6000.0, 0, " mm",
     "How far each leg stands from the middle of the nearest track (keep it clear of the trains)."),
    ("Gantry", 'girder_d', "V   Girder depth", 400.0, 2000.0, 0, " mm", "How deep (and wide) the lattice girder is."),
    ("Lineside", 'tr_w', "Trough width (outside)", 120.0, 1000.0, 0, " mm",
     "Cable troughing: how wide each section is, outside. Small ones are about 250, big ones 500 or more."),
    ("Lineside", 'tr_h', "Trough depth (outside)", 80.0, 800.0, 0, " mm", "Cable troughing: how deep, lid included."),
    ("Lineside", 'tr_t', "Wall thickness", 25.0, 120.0, 0, " mm", "Cable troughing: the concrete walls and floor."),
    ("Lineside", 'tr_lid', "Lid thickness", 20.0, 100.0, 0, " mm", "Cable troughing: the lids, which sit down in a "
                                                                    "rebate along the top of the walls."),
    ("Lineside", 'tr_len', "Section length", 300.0, 2000.0, 0, " mm", "Cable troughing: each section (and its lid)."),
    ("Lineside", 'tr_n', "Sections in a run", 1, 40, None, "", "Cable troughing: how many sections in each run."),
    ("Lineside", 'tr_open', "Lids left off", 0, 10, None, "", "Cable troughing: lids taken off the end of each run "
                                                             "and laid beside it - so you can see the real cable "
                                                             "you've laid in."),
    ("Lineside", 'tr_up', "Post height", 200.0, 2000.0, 0, " mm", "Cable troughing raised on posts: how high."),
    ("Lineside", 'tr_every', "A post every", 1, 12, None, " sections",
     "Cable troughing on posts: 1 puts a post under every joint. More than 1 spans the gaps the real way - the "
     "troughing sits on a steel bearer under each section, so it can cross a ditch or a culvert between posts."),
    ("Lineside", 'rods', "Rods side by side", 1, 12, None, "", "Point rodding: how many rods run together."),
    ("Lineside", 'rod_len', "Length of the run", 1000.0, 50000.0, 0, " mm", "Point rodding: how long the run is."),
    ("Sign", 'sign_size', "W   Sign size (across)", 150.0, 3000.0, 0, " mm", "How wide the sign is."),
    ("Sign", 'sign_up', "X   Up from the ground", 300.0, 6000.0, 0, " mm", "From the ground to the bottom of the sign."),
    ("Extras", 'ladder_pc', "Ladder and handrail thickness", 30.0, 150.0, 0, " %",
     "How chunky the ladders and handrails are: 100% is full size. Thinner for resin printing - but never thinner "
     "than the thinnest part on the LEDs page, so lower that too (about 0.3 mm for resin)."),
    ("Extras", 'turn', "Turn", -180.0, 180.0, 0, " deg",
     "Swings the signal round. It faces along the long side of the face you pick; turn it to face the other way, "
     "or across."),
    ("LEDs", 'bore', "Wire hole (0 = the usual)", 0.0, 5.0, 1, " mm",
     "Model mm across the hole up the post for the LED wires. 0 = the usual for your scale (0.8 mm for N, 1 mm for OO)."),
    ("LEDs", 'minp', "Thinnest part", 0.2, 3.0, 1, " mm",
     "Model mm: no part (arm, ladder, handrail) is made thinner than this, so it prints. About 0.5 for resin, 0.8 "
     "or more for FDM."),
]

# (tab, key, label, tip)
CHECKS = [
    ("Post", 'base', "Concrete base", "A base for the post to stand on (with a hole for the wires)."),
    ("Arm", 'distant_below', "A distant arm below the home", "A home arm with a distant arm lower down the same post."),
    ("Arm", 'working', "Working arm (holes for a pivot pin and a wire)",
     "Makes the arm move: a hole through the arm and its bracket for a pin to pivot on, and a hole in the spectacle "
     "for a wire down to a servo. The modelled down rod is left off - your wire takes its place. See the Working "
     "arm page."),
    ("Lineside", 'frame_work', "Working levers (a tail with a hole for a wire)",
     "Lever frames: a tail below each lever's pivot with a hole for a wire down to a servo, so the levers can be "
     "worked. The levers always have a hole for their pivot pin."),
    ("Arm", 'glass', "Glass in the spectacle", "Coloured glass filling the spectacle (leave it off to fit coloured "
                                               "film or just paint it)."),
    ("Head", 'low', "Low signal (red at the top)", "For a signal below the driver's eye level, the order is turned over."),
    ("Head", 'backplate', "Backplate", "The black plate round the lights."),
    ("Head", 'border', "White border on the backplate", "The white border round the edge of the backplate."),
    ("Head", 'theatre', "Route indicator (theatre box) above", "A box above the head that shows a letter or number "
                                                              "for the route."),
    ("Head", 'pos_light', "Position light below the head", "Two small white lights below the main head, for "
                                                          "shunting moves."),
    ("Gantry", 'gan_shunt', "A shunting signal beside each head", "A position light (or in the USA a dwarf) "
                                                                  "beside each head, for shunting moves."),
    ("Head", 'zs3v', "Zs 3v speed pre-indicator below", "Germany: a box below the screen that shows the speed "
                                                         "to expect at the next signal, in yellow."),
    ("Sign", 'sign_yellow', "Yellow disc (enhanced speed)", "Round speed signs: a yellow disc instead of white - "
                                                             "the enhanced speed for tilting trains."),
    ("Extras", 'ladder', "Ladder", "A ladder up the back of the post."),
    ("Extras", 'platform', "Platform", "A platform at the lamps (or the bracket) for the lamp man."),
    ("Extras", 'handrail', "Handrail round the platform", "A handrail round the back and sides of the platform."),
    ("Extras", 'lever', "Balance weight lever", "Semaphores: the balance weight lever at the foot of the post, and the "
                                                "rod up to the arm."),
    ("Extras", 'number_plate', "Number plate", "A plate on the front of the post for the signal's number."),
    ("LEDs", 'leds', "Make it ready for LEDs", "A pocket behind every lens for an LED, and a hole up the post with "
                                              "an opening behind each lamp for the wires. Untick for solid parts "
                                              "with the lenses standing out."),
]

# the wording that changes with the railway: (combo labels, check box labels)
COUNTRY_WORDS = {
    'uk': ({'aspects': "Aspects", 'arm': "Arm", 'ground': "Ground signal"},
           {'theatre': "Route indicator (theatre box) above", 'pos_light': "Position light below the head",
            'distant_below': "A distant arm below the home", 'number_plate': "Number plate"}),
    'us': ({'aspects': "Lights", 'arm': "Arm", 'ground': "Dwarf signal"},
           {'theatre': "Route indicator (theatre box) above", 'pos_light': "Position light below the head",
            'distant_below': "A distant arm below", 'number_plate': "Number plate"}),
    'de': ({'aspects': "Ks signal", 'arm': "Signal", 'ground': "Shunting signal"},
           {'theatre': "Zs 3 speed indicator above", 'pos_light': "Kennlicht and Zs 1 (small white lights)",
            'distant_below': "A second arm below (for Hp 2, slow)", 'number_plate': "Mastschild (white-red-white)"}),
}

# (tab, key, label, tip): words typed in. | starts a new line.
TEXTS = [
    ("Lineside", 'frame_text', "Levers", "One letter for each lever, left to right: R red (signal), Y yellow (distant), "
                                      "B black (points), U blue (facing point lock), K brown (gate), G green, W white "
                                      "(spare), - a gap. A small letter is a lever pulled over."),
    ("Sign", 'sign_text', "Words / number", "The number or words on the sign. Put | between two numbers for a "
                                            "differential sign (40|70), or between words for a second line."),
    ("Head", 'route_text', "Route indicator shows", "The letter or number lit up in the route indicator (or Zs 3), "
                                                    "made of dots. Leave it empty for a plain window."),
    ("Extras", 'plate_text', "Signal number on the plate", "The signal's number on its plate, e.g. ES|692 (| for a "
                                                          "second line). White on black. Empty: a plain plate."),
]

# what each part looks like in the preview (the same colours 3D Layers & Colours gives them)
PREVIEW_COLS = [("lever red", (180, 30, 34)), ("lever yellow", (232, 178, 20)), ("lever black", (30, 30, 30)),
                ("lever blue", (30, 70, 170)), ("lever white", (240, 240, 235)), ("lever brown", (120, 75, 40)),
                ("lever green", (30, 130, 60)), ("lever handle", (200, 200, 205)), ("point rods", (150, 150, 155)),
                ("lever frame", (60, 60, 64)), ("trough lid", (192, 190, 182)), ("concrete trough", (168, 166, 158)),
                ("trough", (160, 158, 150)), ("signal cables", (35, 35, 35)), ("steel bearer", (70, 75, 80)), ("sign black border", (25, 25, 25)), ("rodding stools", (70, 70, 74)),
                ("sign white edge", (245, 245, 240)), ("sign yellow", (240, 200, 30)), ("id plate", (30, 30, 30)), ("sign white letters", (245, 245, 240)), ("sign letters", (25, 25, 25)), ("sign red", (180, 30, 34)),
                ("sign face", (242, 242, 236)), ("sign board black", (30, 30, 30)), ("red lens", (200, 30, 30)), ("yellow lens", (235, 175, 20)), ("green lens", (30, 160, 80)),
                ("white lens", (245, 245, 235)), ("stripe", (242, 242, 236)), ("disc face", (242, 242, 236)),
                ("border", (242, 242, 236)), ("number plate", (242, 242, 236)), ("chevron", (25, 25, 25)),
                ("home arm", (180, 30, 34)), ("red band", (180, 30, 34)), ("distant arm", (232, 178, 20)),
                ("colour light post", (110, 112, 116)), ("signal post", (236, 236, 230)), ("finial", (236, 236, 230)),
                ("signal base", (172, 170, 162)), ("stripe edge", (242, 242, 236)), ("chevron ring", (25, 25, 25)),
                ("distant disc", (232, 178, 20)), ("disc case", (40, 40, 42)), ("black bar", (25, 25, 25))]


def preview_colour(name):
    low = (name or "").lower()
    for w, c in PREVIEW_COLS:
        if w in low:
            return c
    return (52, 52, 56)


def preview_faces(parts):
    """[(outline, holes, colour, piece, layer)] for the preview. A piece made of several coloured
    parts (a sign and its letters, a head and its lenses) has its parts in layers: the first is the
    body, the rest sit on it."""
    faces = []
    for pi, (nm, val) in enumerate(parts.items()):
        subs = list(val.items()) if isinstance(val, dict) else [(nm, val)]
        for li, (snm, sols) in enumerate(subs):
            col = preview_colour(snm if preview_colour(snm) != (52, 52, 56) else nm)
            for so in sols:
                if so:
                    faces.extend((o, hs, col, pi, li) for o, hs in so)
    return faces


def paint_order(faces, tr):
    """The faces facing us, turned by tr, in the order to paint them (far first). A big flat face's
    middle can be further away than the letters standing on its near edge, so painting by depth
    alone hides them: each layer of a piece is painted after every layer below it."""
    items = []
    for o, hs, col, pi, li in faces:
        to = [tr(q) for q in o]
        n = _newell(to)
        if n[2] < -1e-6:
            continue
        th = [[tr(q) for q in h] for h in hs]
        depth = sum(q[2] for q in to) / len(to)
        items.append([depth, to, th, col, n, pi, li])
    top = {}
    for it in items:
        k = (it[5], it[6])
        top[k] = max(top.get(k, -1e18), it[0])
    for it in items:
        if it[6] > 0:
            below = max([d for (pi, li), d in top.items() if pi == it[5] and li < it[6]] or [-1e18])
            it[0] = max(it[0], below + 1e-3 * it[6])
    items.sort(key=lambda t: t[0])
    return [tuple(it[:5]) for it in items]


class SignalPreview(QWidget):
    """The signal as it will be built, turned a little so you see it in 3D."""

    def __init__(self):
        super().__init__()
        self.v = dict(DEFAULTS)
        self.view = '3d'
        self.setMinimumSize(360, 420)
        self._key = None
        self._faces = []
        self._rep = None

    def set_values(self, v):
        self.v = dict(v)
        self.update()

    def _build(self):
        key = json.dumps(self.v, sort_keys=True, default=str)
        if key == self._key:
            return
        self._key = key
        faces = []
        parts, rep = signal_parts(self.v)

        self._faces = preview_faces(parts)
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
        yaw, pitch = {'3d': (-35.0, 15.0), 'front': (0.0, 0.0), 'side': (-90.0, 0.0)}.get(self.view, (-35.0, 15.0))
        cy, sy = math.cos(math.radians(yaw)), math.sin(math.radians(yaw))
        cp, sp = math.cos(math.radians(pitch)), math.sin(math.radians(pitch))

        def tr(q):
            x, y, z = q
            x1, z1 = x * cy + z * sy, -x * sy + z * cy
            y2, z2 = y * cp - z1 * sp, y * sp + z1 * cp
            return (x1, y2, z2)
        light = v_norm((0.4, 0.6, 0.7))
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
            p.setPen(QPen(c.darker(130), 0.5))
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
        ctx = rep.get('ctx') or {}
        txt = "%.1f m tall" % (rep.get('height', 0.0) / 1000.0)
        if ctx.get('f'):
            txt += "  -  %.0f mm in %s" % (rep.get('height', 0.0) / ctx['f'], ctx.get('scale', '').split(' ')[0])
        p.drawText(8, self.height() - 6, txt)


class WorkingKey(QWidget):
    """How a working arm goes together: the pin, the wire and the servo."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(360, 420)

    def paintEvent(self, _e):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont
        from PySide6.QtCore import QRectF, QPointF
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 250, 247))
        W, H = self.width(), self.height()
        g = H * 0.44                                   # the baseboard
        px = W * 0.55                                  # the post
        ay = H * 0.10                                  # the arm's pivot
        # baseboard and post
        p.setPen(QPen(QColor(90, 70, 50), 1))
        p.setBrush(QColor(196, 168, 120))
        p.drawRect(QRectF(10, g, W - 20, 14))
        p.setPen(QPen(QColor(60, 60, 60), 1))
        p.setBrush(QColor(236, 236, 230))
        p.drawRect(QRectF(px - 6, H * 0.03, 12, g - H * 0.03))
        # bracket, arm and spectacle
        bx = px - 26
        p.setBrush(QColor(40, 40, 40))
        p.drawRect(QRectF(bx - 8, ay - 8, 28, 16))
        p.setBrush(QColor(180, 30, 34))
        p.drawRect(QRectF(bx - 110, ay - 7, 104, 14))
        p.setBrush(QColor(242, 242, 236))
        p.drawRect(QRectF(bx - 95, ay - 7, 10, 14))
        p.setBrush(QColor(40, 40, 40))
        p.drawEllipse(QPointF(bx + 14, ay + 26), 20, 20)     # the spectacle, down by the lamp
        p.drawLine(QPointF(bx, ay), QPointF(bx + 14, ay + 26))
        hx, hy = bx + 7, ay + 13                              # the wire's hole
        p.setBrush(QColor(250, 250, 247))
        p.drawEllipse(QPointF(hx, hy), 3, 3)
        # the pin
        p.setPen(QPen(QColor(150, 110, 30), 1))
        p.setBrush(QColor(212, 170, 60))
        p.drawEllipse(QPointF(bx, ay), 4, 4)
        # the wire down to the servo under the board
        p.setPen(QPen(QColor(150, 110, 30), 2))
        sx, sy = hx, g + 52
        p.drawLine(QPointF(hx, hy + 3), QPointF(sx, sy - 12))
        p.setPen(QPen(QColor(40, 40, 120), 1))
        p.setBrush(QColor(60, 90, 170))
        p.drawRect(QRectF(sx - 28, sy - 12, 56, 26))
        p.setBrush(QColor(240, 240, 240))
        p.drawRect(QRectF(sx - 4, sy - 22, 26, 6))           # the servo horn
        # the arm's movement
        p.setPen(QPen(QColor(180, 30, 34), 1, Qt.PenStyle.DashLine))
        p.setBrush(Qt.BrushStyle.NoBrush)
        p.drawLine(QPointF(bx, ay), QPointF(bx - 80, ay - 80))
        f = QFont()
        f.setBold(True)
        f.setPointSize(9)
        p.setFont(f)
        p.setPen(QColor(30, 60, 160))
        p.drawText(QPointF(bx - 20, ay - 14), "1")
        p.drawText(QPointF(hx + 8, hy + 24), "2")
        p.drawText(QPointF(sx + 32, sy + 6), "3")
        p.drawText(QPointF(bx - 70, ay - 64), "off")
        f.setBold(False)
        f.setPointSize(8)
        p.setFont(f)
        p.setPen(QColor(50, 50, 50))
        notes = ["1  Pivot pin: push it through the arm into the bracket.",
                 "    Glue it in the bracket only, so the arm turns freely.",
                 "2  Operating wire: hook it through the hole in the",
                 "    spectacle and take it down beside the post, through",
                 "    a hole drilled in the baseboard.",
                 "3  A servo (or a lever) under the board moves the wire:",
                 "    down to clear an upper quadrant arm, up to clear a",
                 "    lower quadrant one, and back again for on.",
                 "Pin and wire sizes are on the Arm page."]
        for i, t in enumerate(notes):
            p.drawText(QPointF(12, g + 92 + i * 15), t)


class SignalKey(QWidget):
    """What each lettered size is."""

    def __init__(self):
        super().__init__()
        self.setMinimumSize(360, 420)

    def paintEvent(self, _e):
        from PySide6.QtGui import QPainter, QColor, QPen, QFont
        from PySide6.QtCore import QRectF, QPointF
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        p.fillRect(self.rect(), QColor(250, 250, 247))
        W, H = self.width(), self.height()
        g = H * 0.60                      # the ground
        # a semaphore on the left
        px = W * 0.30
        p.setPen(QPen(QColor(60, 60, 60), 1))
        p.setBrush(QColor(236, 236, 230))
        p.drawPolygon([QPointF(px - 7, g), QPointF(px + 7, g), QPointF(px + 4, H * 0.10), QPointF(px - 4, H * 0.10)])
        p.setBrush(QColor(180, 30, 34))
        ay = H * 0.18
        p.drawRect(QRectF(px - 70, ay - 6, 64, 12))
        p.setBrush(QColor(242, 242, 236))
        p.drawRect(QRectF(px - 60, ay - 6, 8, 12))
        p.setBrush(QColor(40, 40, 40))
        p.drawRect(QRectF(px - 6, ay + 22, 12, 16))
        # a colour light on the right
        cx = W * 0.72
        p.setBrush(QColor(110, 112, 116))
        p.drawRect(QRectF(cx - 4, H * 0.30, 8, g - H * 0.30))
        p.setBrush(QColor(30, 30, 30))
        p.drawRoundedRect(QRectF(cx - 18, H * 0.16, 36, 70), 14, 14)
        for i, c in enumerate(((30, 160, 80), (235, 175, 20), (200, 30, 30))):
            p.setBrush(QColor(*c))
            p.drawEllipse(QRectF(cx - 7, H * 0.16 + 8 + i * 20, 14, 14))
        p.setPen(QPen(QColor(120, 120, 120), 1))
        p.drawLine(QPointF(10, g), QPointF(W - 10, g))
        p.setPen(QPen(QColor(30, 60, 160), 1))
        f = QFont()
        f.setBold(True)
        f.setPointSize(9)
        p.setFont(f)

        def lab(x, y, t):
            p.drawText(QPointF(x, y), t)
        p.drawLine(QPointF(px + 22, H * 0.10), QPointF(px + 22, g))
        lab(px + 26, (H * 0.10 + g) / 2, "A")
        p.drawLine(QPointF(px + 14, H * 0.10), QPointF(px + 14, ay))
        lab(px + 16, (H * 0.10 + ay) / 2 + 4, "B")
        p.drawLine(QPointF(px - 70, ay - 14), QPointF(px - 6, ay - 14))
        lab(px - 42, ay - 18, "C")
        lab(px - 84, ay + 5, "D")
        lab(px - 22, ay + 34, "E")
        lab(px - 22, g - 8, "F")
        lab(px - 18, H * 0.12, "G")
        p.drawLine(QPointF(cx + 30, H * 0.16 + 70), QPointF(cx + 30, g))
        lab(cx + 34, (H * 0.16 + 70 + g) / 2, "H")
        lab(cx + 24, H * 0.16 + 16, "J")
        lab(cx - 34, H * 0.16 + 30, "K")
        lab(cx - 30, H * 0.16 + 10, "L")
        notes = ["A  post height,  B  arm below the top,  C  arm length,  D  arm width",
                 "E  lamp below the arm,  F, G  post width at the bottom and top",
                 "H  colour light head height,  J  lens size,  K  lens spacing,  L  hoods",
                 "M  bracket height,  N, P  tall and short dolls,  Q  doll spacing",
                 "Gantries: R tracks, S track spacing, T height to the girder,",
                 "U leg out from the outer track, V girder depth",
                 "Signs: W sign size, X up from the ground",
                 "Sizes are real mm - Scale Studio scales it to your model."]
        p.setPen(QColor(50, 50, 50))
        f.setBold(False)
        f.setPointSize(8)
        p.setFont(f)
        for i, t in enumerate(notes):
            p.drawText(QPointF(12, H * 0.65 + i * 14), t)


class SignalDialog(QDialog):
    def __init__(self, viewport, tool, cur):
        super().__init__(viewport)
        self.setWindowTitle("%s  (version %s)" % (PLUGIN_NAME, VERSION))
        self.setModal(False)
        self.viewport = viewport
        self.tool = tool
        self._path = None
        try:                                              # a line selected now: the troughing preview follows it
            ln = selected_line(getattr(viewport, 'scene', None))
            if len(ln) >= 2:
                self._path = line_to_local(ln)
        except Exception:
            self._path = None
        lay = QVBoxLayout(self)
        self.info_box = QLabel(
            "Select a flat face (the ground, ballast or a platform), then Build: the signal stands on it, facing along "
            "the face's long side (Turn on the Extras page swings it round). Nothing selected: it goes at the "
            "origin.\n\nSizes are real-world mm: Scale Studio takes it down to your model scale. Pick your model scale "
            "on the LEDs page - it sizes the LED pockets, the wire hole and the thinnest parts so they come out right "
            "once it's scaled.\n\nTo light it: push an LED into the pocket behind each lens from the back; its wires go "
            "straight into the hollow post through the opening behind the lamp, down the post and out through the "
            "hole in the base. On a bracket signal they run along inside the bracket. Feathers and the route "
            "indicator: run the wires down the back into the open top of the post.\n\nEvery part is a piece of its "
            "own, for colouring and printing. The letters by the sizes are on the Key page.")
        self.info_box.setWordWrap(True)
        self.info_box.setVisible(False)
        lay.addWidget(self.info_box)
        self.lbl_report = QLabel()
        self.lbl_report.setWordWrap(True)
        lay.addWidget(self.lbl_report)
        top = QHBoxLayout()
        top.addWidget(QLabel("Make"))
        self.cb_kind = QComboBox()
        for k, t in MAKES:
            self.cb_kind.addItem(t, k)
        _narrow(self.cb_kind, 18)
        self.cb_kind.setToolTip("A semaphore on its post, a bracket signal (2 or 3 arms side by side), a colour light "
                                "or a ground signal.")
        top.addWidget(self.cb_kind, 1)
        top.addWidget(QLabel("Railway"))
        self.cb_country = QComboBox()
        for k, t in COUNTRIES:
            self.cb_country.addItem(t, k)
        self.cb_country.setToolTip("Whose signals: UK, USA or Germany. The choices on the pages change to suit.")
        top.addWidget(self.cb_country)
        lay.addLayout(top)

        self.preview = SignalPreview()
        self.preview.setToolTip("The signal as it will be built. It changes as you change the settings.")
        left = QWidget()
        ll = QVBoxLayout(left)
        ll.setContentsMargins(0, 0, 0, 0)
        vrow = QHBoxLayout()
        vrow.addWidget(QLabel("View"))
        self.cb_view = QComboBox()
        for k, t in (('3d', "3D"), ('front', "Front"), ('side', "Side")):
            self.cb_view.addItem(t, k)
        self.cb_view.setToolTip("Look at it in 3D, straight from the front (as the driver sees it) or from the side.")
        vrow.addWidget(self.cb_view)
        vrow.addStretch(1)
        ll.addLayout(vrow)
        ll.addWidget(self.preview, 1)
        self.views = QTabWidget()
        self.views.addTab(left, "3D view")
        self.views.addTab(SignalKey(), "Key (A, B, C...)")
        self.views.addTab(WorkingKey(), "Working arm")
        row = QHBoxLayout()
        lay.addLayout(row)
        row.addWidget(self.views, 1)
        self.tabs = QTabWidget()
        pages = {}
        for title in TABS:
            pg = QWidget()
            pages[title] = _form(pg)
            self.tabs.addTab(pg, title)
        for tw_ in (self.views, self.tabs):
            tw_.setUsesScrollButtons(False)
            tw_.setElideMode(Qt.TextElideMode.ElideNone)
            tw_.tabBar().setExpanding(False)
        row.addWidget(self.tabs, 1)
        self.cb = {}
        self.cblab = {}
        self._country = 'uk'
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
            self.cblab[key] = lab
        self.w = {}
        self.lab = {}
        for tab, key, label, lo, hi, dec, suf, tip in FIELDS:
            if dec is None:
                sp = QSpinBox()
                sp.setRange(int(lo), int(hi))
            else:
                sp = QDoubleSpinBox()
                sp.setDecimals(dec)
                sp.setRange(lo, hi)
                sp.setSuffix(suf)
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
        self.ed = {}
        for tab, key, label, tip in TEXTS:
            ed = QLineEdit()
            ed.setToolTip(tip)
            lab = QLabel(label)
            lab.setToolTip(tip)
            pages[tab].addRow(lab, ed)
            self.ed[key] = ed
            self.lab[key] = lab
        self.lbl_led = QLabel()
        self.lbl_led.setWordWrap(True)
        pages["LEDs"].addRow(self.lbl_led)
        self.lbl_frame = QLabel()
        self.lbl_frame.setWordWrap(True)
        self.lbl_frame.setStyleSheet("background: #fff4d6; border: 1px solid #d9b44a; padding: 6px;")
        pages["Lineside"].addRow(self.lbl_frame)

        prow = QHBoxLayout()
        prow.addWidget(QLabel("Preset:"))
        self.cb_preset = QComboBox()
        _narrow(self.cb_preset, 14)
        self.cb_preset.setToolTip("Ready-made signals. Pick one and the window is filled in; your own presets are "
                                  "in the list too.")
        prow.addWidget(self.cb_preset, 1)
        b_up = QPushButton("▲")
        b_dn = QPushButton("▼")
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
        b_go = QPushButton("Build signal")
        b_go.setDefault(True)
        b_go.setToolTip("Builds the signal on the selected face (or at the origin if nothing is selected): one group, "
                        "with every part a piece of its own.")
        b_close = QPushButton("Close")
        self.cb_lasttab = QCheckBox("Open at the last page used")
        brow.addWidget(b_go)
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
        b_close.clicked.connect(self.close)
        self.set_values(cur)
        self.fill_presets()
        for sp in self.w.values():
            sp.valueChanged.connect(self.redraw)
        for cb in [self.cb_kind, self.cb_country] + list(self.cb.values()):
            cb.currentIndexChanged.connect(self.changed)
        for ck in self.ck.values():
            ck.toggled.connect(self.changed)
        for ed in self.ed.values():
            ed.textChanged.connect(self.redraw)
        self.cb_view.currentIndexChanged.connect(self.set_view)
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

    def set_view(self, *_):
        self.preview.view = self.cb_view.currentData()
        self.preview.update()

    def toggle_info(self, on):
        self.info_box.setVisible(bool(on))
        try:
            self.adjustSize()
        except Exception:
            pass

    def refill_country(self, c):
        """Puts the picked railway's choices in the lists, keeping what was picked where it can."""
        if c not in CNAME:
            c = 'uk'
        self._country = c
        for key, per in COUNTRY_OPTS.items():
            cb = self.cb[key]
            keep = cb.currentData()
            cb.blockSignals(True)
            cb.clear()
            for k_, t in per[c]:
                cb.addItem(t, k_)
            i = cb.findData(keep)
            cb.setCurrentIndex(i if i >= 0 else 0)
            cb.blockSignals(False)
        cw, kw = COUNTRY_WORDS[c]
        for key, t in cw.items():
            if key in self.cblab:
                self.cblab[key].setText(t)
        for key, t in kw.items():
            if key in self.ck:
                self.ck[key].setText(t)

    def changed(self, *_):
        c = self.cb_country.currentData() or 'uk'
        if c != self._country:
            self.refill_country(c)
            self.fill_presets()
        uk, us, de = c == 'uk', c == 'us', c == 'de'
        k = self.cb_kind.currentData()
        sg = k == 'sema_gantry'
        sema = k in ('sema', 'bracket') or sg
        gan = k in ('gantry', 'cantilever')
        anyg = gan or sg
        col = k == 'colour' or gan
        gnd = k == 'ground'
        sign = k == 'sign'
        frm, rod, trg = k == 'frame', k == 'rodding', k == 'trough'
        self._frame_note()
        flat = sign or frm or rod or trg
        disc = gnd and self.cb['ground'].currentData() in ('disc', 'sh', 'banner', 'banner_green')
        steel = self.cb['post'].currentData() == 'steel'
        homeish = self.cb['arm'].currentData() in ('home', 'permissive')
        self.tabs.setTabEnabled(0, not gnd and not flat)
        self.tabs.setTabEnabled(1, sema or disc)
        self.tabs.setTabEnabled(2, col or gnd)
        self.tabs.setTabEnabled(3, anyg)
        self.tabs.setTabEnabled(4, sign)
        self.tabs.setTabEnabled(5, frm or rod or trg)
        on = {
            'post': sema or anyg, 'finial': sema, 'main_doll': k == 'bracket', 'post_h': k == 'sema',
            'post_wb': sema and not steel, 'post_wt': k in ('sema', 'sema_gantry') and not steel,
            'steel_dia': (sema and steel) or (col and not gan) or (anyg and steel),
            'bracket_h': k == 'bracket', 'dolls': k == 'bracket', 'doll_h': k == 'bracket' or sg,
            'doll_short': k == 'bracket', 'doll_sp': k == 'bracket',
            'quadrant': sema and uk, 'arm': sema, 'state': sema or disc, 'arm_down': sema, 'arm_len': sema, 'arm_w': sema,
            'arm_t': sema, 'lamp_drop': sema, 'off_angle': sema,
            'dist_gap': k in ('sema', 'sema_gantry') and homeish,
            'distant_below': k in ('sema', 'sema_gantry') and homeish,
            'glass': sema, 'working': sema or disc,
            'pin_d': (sema or disc) and self.ck['working'].isChecked(),
            'wire_d': ((sema or disc) and self.ck['working'].isChecked()) or (frm and self.ck['frame_work'].isChecked()),
            'aspects': col, 'two_kind': col and uk and self.cb['aspects'].currentData() == 2, 'feather_l': col and uk,
            'feather_r': col and uk, 'head_h': col and not gan, 'tracks': anyg, 'track_sp': anyg, 'gantry_h': anyg,
            'leg_off': anyg, 'girder_d': anyg, 'girder': anyg, 'head_mount': gan, 'cant_side': k == 'cantilever',
            'lens': col, 'pitch': col, 'hood': col, 'low': col and uk,
            'backplate': col and not de, 'border': col and uk and self.ck['backplate'].isChecked(),
            'theatre': col and not us, 'pos_light': col and not us, 'zs3v': col and de, 'heads': col and us,
            'ground': gnd, 'ground_h': gnd,
            'ladder': not gnd and not flat, 'ladder_pc': not gnd and not flat, 'platform': not gnd and not flat and not sg,
            'handrail': not gnd and not flat and (self.ck['platform'].isChecked() or sg),
            'lever': k in ('sema', 'bracket'), 'number_plate': not gnd and not anyg and not flat,
            'rods': rod, 'rod_len': rod, 'frame_text': frm, 'frame_work': frm,
            'frame_pin': frm,
            'tr_w': trg, 'tr_h': trg, 'tr_t': trg, 'tr_lid': trg, 'tr_len': trg, 'tr_n': trg, 'tr_open': trg,
            'tr_shape': trg, 'tr_support': trg,
            'tr_up': trg and self.cb['tr_support'].currentData() == 'posts',
            'tr_every': trg and self.cb['tr_support'].currentData() == 'posts' and self.cb['tr_shape'].currentData() != 'tee', 'gan_shunt': gan,
            'sign_kind': sign, 'sign_size': sign, 'sign_up': sign,
            'sign_arrow': sign and self.cb['sign_kind'].currentData() == 'speed_div',
            'sign_yellow': sign and self.cb['sign_kind'].currentData() in ('speed_round', 'speed_diff', 'speed_div',
                                                                            'custom_round'),
            'route_text': col and not us and self.ck['theatre'].isChecked() or (col and de and self.ck['zs3v'].isChecked()),
            'plate_text': self.ck['number_plate'].isChecked() and not gnd and not anyg and not flat,
            'sign_text': sign and self.cb['sign_kind'].currentData() not in SIGN_TEXT,
            'led': self.ck['leds'].isChecked(), 'bore': self.ck['leds'].isChecked(),
        }
        for key, ed in self.ed.items():
            ed.setEnabled(bool(on.pop(key, True)))
            self.lab[key].setEnabled(ed.isEnabled())
        for key, en in on.items():
            for d in (self.cb, self.w, self.ck):
                if key in d:
                    d[key].setEnabled(bool(en))
            if key in self.lab:
                self.lab[key].setEnabled(bool(en))
        self.redraw()

    def _frame_note(self):
        """The note on the Lineside page about the pin the levers swing on (lever frames only)."""
        frm = self.cb_kind.currentData() == 'frame'
        self.lbl_frame.setVisible(frm)
        if frm:
            pin = self.w['frame_pin'].value()
            self.lbl_frame.setText(
                "\U0001F4CC The levers swing on a metal pin, not a printed one (a printed pin this thin would snap "
                "and soon wear loose). Use %.1f mm brass, nickel silver or steel wire from a model shop.\n\n"
                "Push it through one end of the frame, through the round foot of every lever in turn, then out "
                "through the other end. Trim it and put a dab of glue on the two ends only, so the levers still "
                "swing.\n\nThe holes are made 0.1 mm bigger than the pin. Using a different wire? Set Lever pivot "
                "pin above to match." % pin)

    def redraw(self, *_):
        self._frame_note()
        try:
            v = self.values()
            self.preview.set_values(v)
            f, led, bore, sname = scale_info(v)
            if v['leds']:
                shape, w, h, _d = LED_DIM[led]
                size = ("%.1f mm round" % (w + CLEAR)) if shape == 'round' else ("%.1f x %.1f mm" % (w + CLEAR, h + CLEAR))
                self.lbl_led.setText("At %s: pockets for %s LEDs (%s), and a %.1f mm wire hole up the post. Parts are no "
                                     "thinner than %.1f mm." % (sname, led if shape != 'round' else led + " mm", size,
                                                                 bore, v['minp']))
            else:
                self.lbl_led.setText("No LEDs: the parts are solid and the lenses stand out (paint them). Parts are no "
                                     "thinner than %.1f mm at %s." % (v['minp'], sname))
            # warn straight away if the LEDs won't fit the lamps
            warn = []
            if v['leds']:
                try:
                    self.preview._build()
                    warn = [n_ for n_ in (self.preview._rep or {}).get('notes', []) if "too big" in n_]
                except Exception:
                    warn = []
            if warn:
                self.lbl_led.setText(self.lbl_led.text() + "\n\n\u26a0 Won't fit: " + warn[0][0].upper() + warn[0][1:])
                self.lbl_led.setStyleSheet("color: #b00020;")
                self.lbl_report.setText("\u26a0 The LEDs won't fit - see the LEDs page.")
                self.lbl_report.setStyleSheet("color: #b00020;")
            else:
                self.lbl_led.setStyleSheet("")
                if self.lbl_report.text().startswith("\u26a0 The LEDs"):
                    self.lbl_report.setText("")
                    self.lbl_report.setStyleSheet("")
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
        c = self.cb_country.currentData() or 'uk'
        shown = [n for n in order if (self._presets.get(n) or {}).get('country', 'uk') == c]
        i = shown.index(name)
        j = max(0, min(len(shown) - 1, i + step))
        if i == j:
            return
        a_, b_ = order.index(shown[i]), order.index(shown[j])
        order[a_], order[b_] = order[b_], order[a_]
        _ui_settings_save(order=order)
        self.fill_presets()
        for k in range(self.cb_preset.count()):
            if self.cb_preset.itemData(k) == name:
                self.cb_preset.blockSignals(True)
                self.cb_preset.setCurrentIndex(k)
                self.cb_preset.blockSignals(False)

    def fill_presets(self):
        """The presets for the railway picked at the top (yours too, by the railway they were saved for)."""
        c = self.cb_country.currentData() or 'uk'
        self._presets = dict(load_presets())
        self.cb_preset.blockSignals(True)
        self.cb_preset.clear()
        self.cb_preset.addItem("(pick a preset)", None)
        for name in self.preset_order():
            if (self._presets.get(name) or {}).get('country', 'uk') == c:
                self.cb_preset.addItem(name, name)
        self.cb_preset.blockSignals(False)

    def preset_picked(self, *_):
        name = self.cb_preset.currentData()
        if not name:
            return
        cur = self.values()                         # start afresh, keeping the railway, scale and LEDs
        vals = dict(DEFAULTS)
        for k in ('country', 'model_scale', 'led', 'leds', 'bore', 'minp', 'turn'):
            vals[k] = cur[k]
        vals.update(self._presets.get(name, {}))
        self.set_values(vals)
        self.changed()

    def save_as(self, *_):
        name, ok = QInputDialog.getText(self, PLUGIN_NAME, "Name for this preset:")
        if not ok or not str(name).strip():
            return
        safe = save_preset(str(name), self.values())
        self.fill_presets()
        for i in range(self.cb_preset.count()):
            if self.cb_preset.itemData(i) == safe:
                self.cb_preset.setCurrentIndex(i)

    def set_values(self, cur):
        widgets = [self.cb_kind, self.cb_country] + list(self.cb.values()) + list(self.w.values()) + list(self.ck.values())
        for wd in widgets:
            wd.blockSignals(True)
        i_ = self.cb_country.findData(cur.get('country', 'uk'))
        self.cb_country.setCurrentIndex(i_ if i_ >= 0 else 0)
        self.refill_country(self.cb_country.currentData())
        for wd in widgets:
            wd.blockSignals(True)
        for cb, key in [(self.cb_kind, 'kind'), (self.cb_country, 'country')] + [(c, k) for k, c in self.cb.items()]:
            for i in range(cb.count()):
                if cb.itemData(i) == cur.get(key):
                    cb.setCurrentIndex(i)
        for k, ck in self.ck.items():
            ck.setChecked(bool(cur.get(k, DEFAULTS.get(k, False))))
        for k, sp in self.w.items():
            if k in cur:
                sp.setValue(int(cur[k]) if isinstance(sp, QSpinBox) else float(cur[k]))
        for k, ed in self.ed.items():
            ed.blockSignals(True)
            ed.setText(str(cur.get(k, DEFAULTS.get(k, ""))).replace("\n", "|"))
            ed.blockSignals(False)
        for wd in widgets:
            wd.blockSignals(False)

    def values(self):
        v = dict(DEFAULTS)
        v.update({k: (int(sp.value()) if isinstance(sp, QSpinBox) else float(sp.value())) for k, sp in self.w.items()})
        v.update({k: cb.currentData() for k, cb in self.cb.items()})
        v.update({k: ck.isChecked() for k, ck in self.ck.items()})
        v.update(kind=self.cb_kind.currentData(), country=self.cb_country.currentData())
        if getattr(self, '_path', None):
            v['_path'] = self._path
        for k, ed in self.ed.items():
            v[k] = ed.text().replace("|", "\n")
        return v


class VertexWrapper(QVector3D):
    def __init__(self, x, y, z):
        super().__init__(float(x), float(y), float(z))


class SignalsTool(Tool):
    name = PLUGIN_NAME
    shortcut = "Ctrl+Alt+Shift+Q"
    description = ("UK, USA and German semaphore, colour light and ground signals, ready to light - LED pockets sized for your scale "
                   "and hollow posts for the wires.")
    _dialog = None

    def on_activate(self, viewport):
        dlg = SignalsTool._dialog
        if dlg is not None:
            try:
                if dlg.isVisible():
                    dlg.raise_()
                    dlg.activateWindow()
                    return
            except Exception:
                pass
        cur = dict(DEFAULTS, **last_used())
        if not _ui_settings().get('my_scale_80'):        # 1.1: start on 1:80 (Eddy's own scale)
            cur['model_scale'] = '80'
            _ui_settings_save(my_scale_80=True)
        dlg = SignalDialog(viewport, self, cur)
        SignalsTool._dialog = dlg

        def closed(*_):
            try:
                remember_last(dlg.values())
            except Exception:
                pass
            SignalsTool._dialog = None
        dlg.finished.connect(closed)
        eddy_window(dlg, PLUGIN_NAME, EDDY_TIPS, place=True)
        dlg.show()

    def on_deactivate(self, viewport):
        pass

    def build(self, dlg):
        v = dlg.values()
        remember_last(v)
        scene = getattr(dlg.viewport, 'scene', None)
        polys = selected_faces(scene) if scene is not None else []
        along_line = v.get('kind') == 'trough' and v.get('tr_shape') == 'line'
        if along_line:
            line = selected_line(scene) if scene is not None else []
            if len(line) < 2:
                QMessageBox.information(dlg, PLUGIN_NAME, "Draw the line the troughing should follow (with the "
                                        "Line tool - up and over anything in the way), select it, then click "
                                        "Build again.\n\nOr pick a straight run, a corner or a T junction.")
                return
            v['_path'] = line_to_local(line)
            dlg._path = v['_path']
        try:
            parts, rep = signal_parts(v)
        except Exception as e:
            QMessageBox.warning(dlg, PLUGIN_NAME, "Couldn't make the signal: %s" % e)
            return
        big = [n_ for n_ in rep['notes'] if "too big" in n_]
        if big and QMessageBox.question(
                dlg, PLUGIN_NAME, "The LEDs won't fit:\n\n%s%s\n\nBuild it anyway, with the smaller pockets?"
                % (big[0][0].upper(), big[0][1:])) != QMessageBox.Yes:
            return
        parts = place(parts, WORLD_FRAME if along_line else frame_for(polys, v))
        name = "Signal - %s" % rep['what']
        nf = self.add_to_scene(dlg.viewport, name, parts)
        if nf is None:
            return
        ctx = rep['ctx']
        where = ("along the line you picked" if along_line else
                 "on the face you picked" if polys else "at the origin (nothing was selected)")
        msg = "Built a %s %s, %.1f m tall (%.0f mm in %s), in %d pieces." % (
            rep['what'], where, rep['height'] / 1000.0, rep['height'] / ctx['f'], ctx['scale'].split(' ')[0], len(parts))
        if ctx['L'] is not None:
            msg += " Pockets for %s LEDs." % ctx['led']
        if rep['notes']:
            msg += " Note: " + "; ".join(rep['notes']) + "."
        dlg.lbl_report.setStyleSheet("color: #b00020;" if big else "color: #2e7d32;")
        dlg.lbl_report.setText(msg + " %d faces." % nf)

    def add_to_scene(self, viewport, name, parts):
        stats = {'faces': 0, 'errors': 0, 'err': None}
        tol = 1e-4 * 0.001

        def mesh_of(solids):
            from core.mesh import Mesh
            mesh = Mesh()
            verts = {}

            def vx(p):
                k = (round(p[0] / tol), round(p[1] / tol), round(p[2] / tol))
                if k not in verts:
                    verts[k] = VertexWrapper(*p)
                return verts[k]
            for so in solids:
                for outer, holes in so:
                    try:
                        if holes:
                            hs = [[vx(p) for p in h] for h in holes]
                            try:
                                mesh.add_face([vx(p) for p in outer], hs)
                            except TypeError:
                                f_ = mesh.add_face([vx(p) for p in outer])
                                for h in hs:
                                    mesh.add_hole(f_, h)
                        else:
                            mesh.add_face([vx(p) for p in outer])
                        stats['faces'] += 1
                    except Exception as e:
                        stats['errors'] += 1
                        stats['err'] = e
            return mesh

        def make_group(Group, mesh, nm):
            try:
                g = Group(mesh, name=nm)
            except TypeError:
                g = Group(nm)
                g.mesh = mesh
            try:
                g.name = nm
            except Exception:
                pass
            g.component = False
            return g

        import random as _rnd
        tag0 = "%s #%06x" % (name, _rnd.randrange(16 ** 6))

        def holder(Group, nm, kids, tag=True):
            g = Group(name=nm)
            if tag:                                       # 3D Scale Studio prints it as one piece
                try:
                    if not isinstance(getattr(g, 'ext', None), dict):
                        g.ext = {}
                    g.ext["ed3d_print_piece"] = "%s: %s" % (tag0, nm)
                except Exception:
                    pass
            if hasattr(g, 'adopt'):
                g.adopt(kids)
            else:
                g.children = kids
            g.component = False
            return g

        def mutate(scene):
            from core.group import Group
            kids = []
            for nm, val in parts.items():
                if isinstance(val, dict):
                    sub = [make_group(Group, mesh_of(sol), snm) for snm, sol in val.items() if sol]
                    if sub:
                        kids.append(holder(Group, nm, sub))
                elif val:
                    kids.append(make_group(Group, mesh_of(val), nm))
            if stats['faces'] == 0:
                raise RuntimeError("No faces could be made (%s)." % stats['err'])
            top = None
            try:
                top = holder(Group, name, kids, tag=False)
            except Exception:
                top = None
            for g in ([top] if top is not None else kids):
                _ed3d_organise(scene, g)
                scene.groups.append(g)
        try:
            viewport.history.execute(SnapshotImport(mutate))
        except Exception as e:
            QMessageBox.warning(viewport, PLUGIN_NAME, "Could not add it:\n%s" % e)
            return None
        try:
            viewport.notify_scene_changed()
        except Exception:
            pass
        return stats['faces']


def run(viewport=None):
    SignalsTool().on_activate(viewport)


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
