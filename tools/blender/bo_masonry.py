"""The masonry shop (Z:52, P:22; docs/gameplay/05-przemysl-praca.md; docs/STYL-BUDOWLI.md ch. 35).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the shop 2x2 by a road,
15 workers, a risk of collapse, no fire; its stonecutters quarry marble within reach of the quarry; 12 loads a year
(a block of 8 slabs quarried in 2 months, a slab a month, a new block when 3 are left; doc 19); up to 4 loads waiting
(core/logistics.h kExtractionStock), a cart takes them to a storehouse, never straight to a building site.
Pattern (S-008, eZeus buildings/emasonryshop.cpp, analysis only): one image of the shop, the block on it shrinking
slab by slab as it is cut (8 stages by the slabs left), a work overlay, the marble waiting by count. The ancient
stone yard (common knowledge: Greek quarries and workshops): blocks dragged in on sledges and rollers, sawn with a
toothless blade in a wooden frame fed with sand and water, dressed with mallet and chisel on a banker; the work
under a lean-to, the chips everywhere.

The shop: a lean-to of brown tiles (a workshop, R-018) against a rubble wall at the back, on two posts; under it the
block on two sleepers, sawn into slabs (boot.gd masonry_slots: the slabs left 8 to 4, slot 0 loads 0-4 the slabs over
four; the presentation counts a slab a working month from the building's age [ZAŁOŻENIE L-102]); the frame saw
against the back wall, a water jar; in front a banker, a slab on it being dressed, the mallet striking the chisel
(group 1 of the work loop); west of the path dressed blocks waiting for the cart, two below one above a load (up to 4:
slot 1 loads 1-4; boot.gd crate_slots like the storehouse's marble); the story in the south-east corner; marble chips
on the ground.
"""
import math
import random

import bo_detail as D
import bo_growers as GR
import bo_sculpt as K
import bo_tools as TL
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

SHED = (0.3, 0.3, 3.7, 1.95)  # the lean-to: x0, y0 (the back wall's outer face), x1, y1 (its front edge)
BACK_H, FRONT_H = 2.5, 2.0  # the lean-to's high edge on the back wall, its low edge on the front beam (m)
POSTS = (1.35, 2.65)  # the lean-to's posts along its front
BLOCK = (1.25, 0.95, 2.45, 1.55)  # the block's footprint on its sleepers
SLAB = 0.1  # a slab's thickness (m): the block 8 of them high
SLEEPER_H = 0.14
BANKER = (2.85, 2.25)  # the banker's centre (a stone bench, the slab dressed on it)
PATH = (1.55, 2.45)  # the path from the road to the lean-to
STOCK = (0.32, 2.25)  # the dressed blocks' skids: their north-west corner
PERIOD = 4.0
STORIES = {"capital": "kapitel: niedokończony kapitel joński na kozłach, jedna woluta wykuta, druga zarysowana",
           "stele": "stela: płyta nagrobna z rozetą w szczycie, wsparta o blok, dłuto i cyrkiel obok",
           "atlas": "ołtarzyk Atlasa: ołtarz z marmurową kulą nieba na szczycie, gałązka oliwna u stóp"}


def shed(b, rng):
    """The rubble wall at the back and its two short returns, the lean-to of brown tiles on them and on two posts."""
    x0, y0, x1, y1 = SHED
    T = 0.36
    back = D.Wall(x0, y0, x1 - x0, "x", 0.0, BACK_H, T)
    D.brick_wall(b, back, rng, part="stone", block=(0.45, 0.28), stage=(0.08, 0.5))
    for xx, out in ((x0, 1), (x1, -1)):  # the returns, as high as the lean-to's low edge: the gable over them
        # follows the bowed slope (owner 2026-11-30: their tops came out through the tiles at 2.15 m)
        w = D.Wall(xx, y0 + T, 0.9, "y", 0.0, FRONT_H, T, outward=out)
        D.brick_wall(b, w, rng, part="stone", block=(0.45, 0.28), stage=(0.08, 0.5))
    # The floor under the lean-to (owner 2026-12-01: every open workshop has one): between the returns and out to
    # the posts' line; the posts stand on it.
    D.workshop_floor(b, x0, y0 + T, x1, y1, rng, skip=lambda x, y: y < y0 + T + 0.9 and (x < x0 + T or x > x1 - T))
    F = D.FLOOR
    for px in POSTS:
        b.prop("lean-to post %.2f" % px, t(px - 0.07), t(y1 - 0.15), t(F), t(px + 0.07), t(y1 - 0.01), t(FRONT_H - 0.12))
        b.log((t(px), t(y1 - 0.08), t(F)), (t(px), t(y1 - 0.08), t(FRONT_H - 0.11)), t(0.065), sides=8 if b.detail else 4,
              stage=0.5, tint=0.4)
        b.cbox(t(px - 0.12), t(y1 - 0.2), t(F), t(0.24), t(0.24), t(0.08), t(0.015), "stone", stage=0.45, tint=0.5)  # its base
    b.prop("lean-to beam", t(x0 + T), t(y1 - 0.15), t(FRONT_H - 0.12), t(x1 - T), t(y1 - 0.01), t(FRONT_H))
    b.log((t(x0 + T), t(y1 - 0.08), t(FRONT_H - 0.06)), (t(x1 - T), t(y1 - 0.08), t(FRONT_H - 0.06)), t(0.06),
          sides=8 if b.detail else 4, stage=0.55, tint=0.45)
    D.shed_roof(b, x0, y0 + T, x1 - x0, y1 - y0 - T, FRONT_H, BACK_H, rng, falls="s", overhang=0.25, tiles="roof_brown",
                gable="mortar")  # the gables over the rubble returns pointed with mortar, not white plaster


@makes("marble", "water")
def block(b, rng):
    """The block under the lean-to on two sleepers, sawn into slabs: four always, the other four by the slabs left
    (slot 0, loads 1-4: a slab more for each); the frame saw against the back wall, a jar of water by the block."""
    bx0, by0, bx1, by1 = BLOCK
    for k, sy in enumerate((by0 + 0.1, by1 - 0.1)):  # the sleepers
        b.prop("sleeper %d" % k, t(bx0 - 0.12), t(sy - 0.08), 0, t(bx1 + 0.12), t(sy + 0.08), t(SLEEPER_H))
        b.cbox(t(bx0 - 0.1), t(sy - 0.07), 0, t(bx1 - bx0 + 0.2), t(0.14), t(SLEEPER_H), t(0.02), "wood", stage=0.5,
               tint=rng.uniform(0.35, 0.55))
    b.prop("block", t(bx0), t(by0), t(SLEEPER_H), t(bx1), t(by1), t(SLEEPER_H + 8 * SLAB))
    code = __import__("bo_goods").code("marble")
    g = random.Random(b.name.replace("_lod1", "") + " block")
    for k in range(8):
        z = SLEEPER_H + k * SLAB
        b.store = (0, code, k - 3) if k >= 4 else None  # the slabs over four, while they are left
        inset = 0.004 * (k % 2)  # each sawn slab a hair off the next: the cuts show
        b.cbox(t(bx0 + inset), t(by0 + inset), t(z), t(bx1 - bx0 - 2 * inset), t(by1 - by0 - 2 * inset), t(SLAB - 0.004),
               t(0.01), "marble", stage=0.9, tint=g.uniform(0.55, 0.75))
    b.store = None
    # The frame saw stood against the back wall: two uprights, a cross bar, the blade low, the twisted cord on top.
    sx0, sx1, sy = 2.55, 3.2, SHED[1] + 0.36 + 0.08
    b.prop("frame saw", t(sx0 - 0.04), t(sy - 0.04), 0, t(sx1 + 0.04), t(sy + 0.05), t(1.08))
    for xx in (sx0, sx1):
        b.box(t(xx - 0.025), t(sy - 0.02), 0, t(0.05), t(0.04), t(1.05), "wood", stage=0.6, tint=0.45)
    b.box(t(sx0), t(sy - 0.015), t(0.5), t(sx1 - sx0), t(0.03), t(0.04), "wood", stage=0.6, tint=0.5)
    b.box(t(sx0), t(sy - 0.004), t(0.08), t(sx1 - sx0), t(0.008), t(0.08), "iron", stage=0.62, tint=0.45)
    if b.detail:
        b.tube_path([(t(sx0), t(sy), t(0.98)), (t((sx0 + sx1) / 2), t(sy), t(0.96)), (t(sx1), t(sy), t(0.98))],
                    t(0.012), "rope", sides=5, stage=0.62)
    with b.making("water"):  # the jar of water for the saw, the sand by it
        D.amphora(b, 3.05, 1.4, scale=0.8, stage=0.9, rng=rng, name="water jar")


@makes("marble")
def banker(b, rng):
    """The banker in front of the lean-to: a stone bench, a slab on it being dressed; the chisel set to it, the
    mallet over it (group 1: it strikes)."""
    kx, ky = BANKER
    b.prop("banker", t(kx - 0.4), t(ky - 0.28), 0, t(kx + 0.4), t(ky + 0.28), t(0.6))
    b.cbox(t(kx - 0.35), t(ky - 0.25), 0, t(0.7), t(0.5), t(0.5), t(0.03), "stone", stage=0.5, tint=0.45)
    b.cbox(t(kx - 0.3), t(ky - 0.2), t(0.5), t(0.6), t(0.4), t(0.1), t(0.01), "marble", stage=0.9, tint=0.7)
    b.prop("mallet and chisel", t(kx - 0.05), t(ky - 0.05), t(0.6), t(kx + 0.42), t(ky + 0.05), t(0.95))
    b.box(t(kx + 0.06), t(ky - 0.01), t(0.6), t(0.02), t(0.02), t(0.16), "iron", stage=0.95)  # the chisel, upright
    b.loop = 1 if b.detail else None
    hz = 0.86  # the mallet: a round wooden head on a short haft, raised over the chisel's top
    b.lathe(t(kx + 0.07), t(ky), t(hz - 0.07), [(t(0.0), 0), (t(0.05), t(0.01)), (t(0.055), t(0.07)), (t(0.05), t(0.13)),
                                                 (t(0.0), t(0.14))], "wood", sides=10 if b.detail else 5, stage=0.95,
            tint=0.4)
    b.log((t(kx + 0.12), t(ky), t(hz)), (t(kx + 0.38), t(ky), t(hz + 0.04)), t(0.014), sides=6, stage=0.95)
    b.loop = None
    with b.making("marble"):  # chips of marble at its foot, on the side of the road
        b.prop("marble chips", t(PATH[1] + 0.05), t(ky + 0.3), 0, t(3.92), t(2.95), t(0.03))
        for k in range(14 if b.detail else 0):
            cx, cy = rng.uniform(PATH[1] + 0.1, 3.85), rng.uniform(ky + 0.33, 2.9)
            s = rng.uniform(0.02, 0.045)
            b.cbox(t(cx), t(cy), 0, t(s), t(s * 0.8), t(s * 0.5), t(0.004), "marble", stage=0.95, tint=rng.uniform(0.5, 0.8))


def mallet_pivot():
    kx, ky = BANKER
    return kx + 0.4, ky, 0.9


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("marble")
def stock(b, rng):
    """West of the path: dressed blocks on two skids waiting for the cart, two below one above a load (up to 4:
    slot 1 loads 1-4)."""
    x0, y0 = STOCK
    code = __import__("bo_goods").code("marble")
    for k, sy in enumerate((y0 + 0.1, y0 + 1.3)):
        b.prop("skid %d" % k, t(x0), t(sy - 0.05), 0, t(x0 + 1.15), t(sy + 0.05), t(0.08))
        b.box(t(x0), t(sy - 0.04), 0, t(1.15), t(0.08), t(0.08), "wood", stage=0.5, tint=0.4)
    g = random.Random(b.name.replace("_lod1", "") + " stock")
    for k in range(4):
        cx, cy = x0 + 0.3 + (k % 2) * 0.55, y0 + 0.4 + (k // 2) * 0.68
        b.store = (1, code, k + 1)
        b.prop("marble load %d" % k, t(cx - 0.26), t(cy - 0.3), t(0.08), t(cx + 0.26), t(cy + 0.3), t(0.62))
        for dx, dz in ((-0.13, 0.0), (0.13, 0.0), (0.0, 0.27)):
            b.cbox(t(cx + dx - 0.12), t(cy - 0.28), t(0.08 + dz), t(0.24), t(0.56), t(0.26), t(0.012), "marble",
                   stage=0.96, tint=g.uniform(0.5, 0.75))
    b.store = None


def path(b, rng):
    """Flags from the road to the lean-to."""
    px0, px1 = PATH
    b.solid("path", t(px0), t(SHED[3] + 0.05), 0, t(px1), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = SHED[3] + 0.1
    while yy < 3.8:
        for cx in (px0 + g.uniform(0.03, 0.08), px0 + 0.47 + g.uniform(0.0, 0.04)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.36, 0.4)), t(0.36), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.45


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("marble", "plant")
def story(b, rng, name):
    """The south-east corner (x 2.7-3.95, y 2.7-3.95)."""
    if name == "capital":  # an Ionic capital roughed out on a low trestle, one volute cut, the other drawn
        b.prop("trestle", t(2.8), t(3.05), 0, t(3.85), t(3.75), t(0.4))
        for xx in (2.88, 3.77):
            b.box(t(xx - 0.04), t(3.1), 0, t(0.08), t(0.6), t(0.36), "wood", stage=0.5, tint=0.45)
        b.box(t(2.82), t(3.08), t(0.36), t(1.01), t(0.64), t(0.04), "wood", stage=0.52, tint=0.5)
        b.prop("capital", t(2.95), t(3.15), t(0.4), t(3.7), t(3.65), t(0.75))
        b.cbox(t(3.0), t(3.2), t(0.4), t(0.65), t(0.4), t(0.1), t(0.01), "marble", stage=0.9, tint=0.65)  # the abacus
        b.lathe(t(3.33), t(3.4), t(0.5), [(t(0.2), 0), (t(0.22), t(0.08)), (t(0.17), t(0.15)), (t(0.0), t(0.15))],
                "marble", sides=16 if b.detail else 6, stage=0.9, tint=0.7)  # the echinus
        for k, cut in ((-1, True), (1, False)):  # the volutes on the front
            cx = 3.33 + k * 0.27
            if cut and b.detail:
                pts = [(cx + 0.09 * (1 - f) * math.cos(6.0 * f), 3.17, 0.6 + 0.09 * (1 - f) * math.sin(6.0 * f))
                       for f in [i / 16 for i in range(17)]]
                b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in pts], t(0.018), "marble", sides=6, stage=0.92,
                            tint=0.75)
            else:
                b.lathe(t(cx), t(3.22), t(0.51), [(t(0.09), 0), (t(0.09), t(0.17)), (t(0.0), t(0.17))], "marble",
                        sides=12 if b.detail else 5, stage=0.9, tint=0.6)
    elif name == "stele":  # a grave stele with a rosette in its pediment, leant on a block; a chisel and dividers
        b.prop("stele block", t(2.85), t(3.55), 0, t(3.75), t(3.9), t(0.5))
        b.cbox(t(2.88), t(3.58), 0, t(0.84), t(0.3), t(0.45), t(0.02), "marble", stage=0.9, tint=0.55)
        b.prop("stele", t(3.0), t(3.2), 0, t(3.6), t(3.55), t(1.45))
        lean = 0.18  # the stele's top back against the block
        b.obox((t(3.3 - 0.0), t(3.4 - 0.66 * math.sin(lean)), t(0.66 * math.cos(lean) + 0.012)), (t(0.28), 0, 0),
               (0, t(0.05) * math.cos(lean), t(0.05) * math.sin(lean)), (0, -t(0.66) * math.sin(lean), t(0.66) * math.cos(lean)),
               "marble", stage=0.9, tint=0.7)
        if b.detail:  # the rosette near its top, on its south face
            ry, rz = 3.4 - 1.12 * math.sin(lean) + 0.05 * math.cos(lean) + 0.005, 1.12 * math.cos(lean)
            for k in range(8):
                a = 2 * math.pi * k / 8
                K.blob(b, (3.3 + 0.07 * math.cos(a), ry, rz + 0.07 * math.sin(a)), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                       lambda a_, e, f: 0.02, "marble", rings=3, segs=6, tint=0.85)
        b.prop("tools", t(2.8), t(3.0), 0, t(3.0), t(3.15), t(0.03))
        b.box(t(2.82), t(3.05), 0, t(0.16), t(0.02), t(0.02), "iron", stage=0.95)
        b.box(t(2.82), t(3.1), 0, t(0.14), t(0.015), t(0.015), "iron", stage=0.95)
    else:  # atlas: an altar with a marble globe of the sky on it, an olive sprig at its foot
        GR._altar(b, 3.05, 3.2)
        b.prop("globe", t(3.17), t(3.25), t(0.78), t(3.43), t(3.51), t(1.06))
        K.blob(b, (3.3, 3.38, 0.92), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda a, e, f: 0.13, "marble",
               rings=10 if b.detail else 4, segs=14 if b.detail else 6, tint=0.8)
        if b.detail:  # the bands of the heavens round it
            for k, tilt in enumerate((0.0, 0.6)):
                pts = [(3.3 + 0.135 * math.cos(a), 3.38 + 0.135 * math.sin(a) * math.cos(tilt),
                        0.92 + 0.135 * math.sin(a) * math.sin(tilt)) for a in [2 * math.pi * i / 20 for i in range(21)]]
                b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in pts], t(0.008), "bronze", sides=4, stage=0.93)
        with b.making("plant"):
            b.prop("olive sprig", t(3.1), t(3.62), 0, t(3.5), t(3.75), t(0.04))
            for k in range(6):
                lx = 3.14 + k * 0.06
                b.obox((t(lx), t(3.68), t(0.012)), (t(0.025), 0, 0), (0, -t(0.012), 0), (0, 0, t(0.004)), "leaves",
                       stage=0.95, tint=0.4)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def rack(b, rng):
    """The mason's irons and his square on a rack against the back wall (ch. 43); the mallet is at work on the block."""
    TL.tool_rack(b, 0.9, 0.7, D.FLOOR, "x", 1, "mason", width=0.4, kinds=("point", "claw", "chisel", "square"))



def build(b, rng, story_name):
    shed(b, rng)
    with b.raised(t(D.FLOOR)):  # the block, the saw and the jar on the lean-to's floor
        block(b, rng)
    banker(b, rng)
    stock(b, rng)
    rack(b, rng)
    path(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 14)
    b.scaffold(height=t(2.8))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    px, py, pz = mallet_pivot()
    pivot = Vector((t(px), -t(py), t(pz)))

    def pose(time):
        tt = time % 1.0  # four blows a loop: the mallet rises, then falls on the chisel
        a = math.radians(40) * ((tt / 0.75) if tt < 0.75 else (1.0 - (tt - 0.75) / 0.1) if tt < 0.85 else 0.0)
        a = max(0.0, a)
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("banker", "mallet and chisel")
