"""The winery (Z:57; docs/gameplay/05-przemysl-praca.md; docs/STYL-BUDOWLI.md ch. 31).

Mechanics unchanged (data/production.json, data/building_stats.json): 2x2 by a road, 12 workers, damage risk (it can
collapse; no fire), takes grapes (from a growers' lodge, a storehouse or an import) and holds up to 3 loads of them,
makes 6 loads of wine a year at full staffing, one grape load to one wine load; its cart takes the wine away;
Dionysus sanctifies it. Pattern (S-008, eZeus buildings/ewinery.cpp, eprocessingbuilding.cpp; analysis only): one
image with a work overlay, the raw count up to its maximum. The ancient winery (common knowledge of Greek wine
making): the grapes trodden by foot in a raised basin (the lenos), the treaders holding ropes from a bar over it,
the must running out by a spout into a sunken vat, then left to ferment in big open jars, stirred.

Here: the same workshop and lean-to as the olive press (bo_press.hall, lean_to); under the lean-to the treading
basin full of grapes with its bar and ropes, the spout and the must vat; in front an open jar of fermenting must
with a paddle. The work loop (8 s): the paddle goes once round the jar (group 1), two treaders' footprints sink
into the grapes in turn (groups 2 and 3), the ropes sway (group 4). West of the path the grapes waiting (a basket
a load, up to 3: slot 0) and the wine (a purple amphora a load, up to 4: slot 1; boot.gd press_slots, the same
slots as the olive press); the story in the south-east corner.
"""
import math
import random

import bo_detail as D
import bo_goods as GD
import bo_growers as GR
import bo_press as PR
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

VAT = (2.55, 0.5, 3.65, 1.4)  # the treading basin's outside (m)
VAT_H, VAT_WALL = 0.5, 0.14  # its rim's height, its walls (stone: at least 3/4 of 14 cm, R-019)
MASH_Z = 0.4  # the trodden grapes' top inside it
BAR = (2.36, 3.7, 0.95, 1.38)  # the treaders' bar: from the workshop's wall to a post, at y, at z (m)
SUMP = (3.1, 1.8, 0.2)  # the must vat sunk in the floor: middle, radius (m)
JAR = (2.35, 3.05, 0.38, 0.72)  # the fermenting jar in front: middle, radius, height (m)
FEET = ((2.85, 0.82), (3.3, 1.08))  # where the two treaders' feet press in
PERIOD = 8.0


@makes("food", "wine")
def treading(b, rng):
    """Under the lean-to: the stone basin of grapes being trodden, the bar over it and the ropes hanging for the
    treaders to hold, the spout and the sunk vat the must runs into."""
    x0, y0, x1, y1 = VAT
    w = VAT_WALL
    b.solid("treading basin", t(x0), t(y0), 0, t(x1), t(y1), t(MASH_Z))
    b.cbox(t(x0 + w), t(y0 + w), 0, t(x1 - x0 - 2 * w), t(y1 - y0 - 2 * w), t(MASH_Z - 0.04), t(0.01), "stone", stage=0.3,
           tint=0.4)  # its floor, built up
    for (a, c, wd, dp) in ((x0, y0, x1 - x0, w), (x0, y1 - w, x1 - x0, w), (x0, y0 + w, w, y1 - y0 - 2 * w),
                           (x1 - w, y0 + w, w, y1 - y0 - 2 * w)):  # its walls, plastered inside
        b.cbox(t(a), t(c), 0, t(wd), t(dp), t(VAT_H), t(0.015), "stone", stage=0.32, tint=0.5)
    b.prop("grapes in the basin", t(x0 + w), t(y0 + w), t(MASH_Z), t(x1 - w), t(y1 - w), t(MASH_Z + 0.12))
    with b.making("food"):  # the grapes, a crushed mass with bunches still on it
        b.box(t(x0 + w), t(y0 + w), t(MASH_Z - 0.04), t(x1 - x0 - 2 * w), t(y1 - y0 - 2 * w), t(0.05), "grape", stage=0.95,
              tint=0.25)
        g = random.Random(b.name.replace("_lod1", "") + " mash")
        for k in range(7 if b.detail else 0):
            bx, by = g.uniform(x0 + w + 0.1, x1 - w - 0.1), g.uniform(y0 + w + 0.1, y1 - w - 0.1)
            if any(math.hypot(bx - fx, by - fy) < 0.18 for fx, fy in FEET):
                continue
            GR.bunch(b, bx, by, MASH_Z + 0.07, 0.11, "grape", g)
    for k, (fx, fy) in enumerate(FEET):  # the treaders' footprints, sinking in turn (groups 2 and 3)
        b.loop = 2 + k if b.detail else None
        with b.making("wine"):  # the must welling up where the foot presses
            b.lathe(t(fx), t(fy), t(MASH_Z + 0.008), [(t(0.0), 0), (t(0.09), t(0.0)), (t(0.08), t(0.004)), (t(0.0), t(0.004))],
                    "wine", sides=12 if b.detail else 6, stage=0.96)
    b.loop = None
    # The spout through the south wall, the must running into the sunk vat.
    sx, sy, sr = SUMP
    b.prop("spout", t(sx - 0.05), t(y1), t(0.22), t(sx + 0.05), t(sy - sr + 0.02), t(0.32))
    b.box(t(sx - 0.04), t(y1 - 0.02), t(0.24), t(0.08), t(sy - sr + 0.02 - y1 + 0.02), t(0.05), "stone", stage=0.33, tint=0.45)
    with b.making("wine"):
        b.box(t(sx - 0.02), t(y1 - 0.02), t(0.29), t(0.04), t(sy - sr + 0.02 - y1 + 0.02), t(0.004), "wine", stage=0.96)
    b.solid("must vat", t(sx - sr), t(sy - sr), 0, t(sx + sr), t(sy + sr), t(0.14))
    b.lathe(t(sx), t(sy), 0, [(t(sr), 0), (t(sr), t(0.14)), (t(sr - 0.04), t(0.14)), (t(sr - 0.04), t(0.1))], "stone",
            sides=18 if b.detail else 6, stage=0.33, tint=0.42, top="wine")
    # The bar from the workshop's east wall to a post, and the ropes the treaders hold (group 4: they sway).
    bx0, bx1, by, bz = BAR
    b.prop("bar post", t(bx1 - 0.05), t(by - 0.05), 0, t(bx1 + 0.05), t(by + 0.05), t(bz + 0.04))
    b.log((t(bx1), t(by), 0), (t(bx1), t(by), t(bz + 0.04)), t(0.04), sides=8, stage=0.5, tint=0.45)
    b.prop("bar", t(bx0), t(by - 0.035), t(bz - 0.035), t(bx1 - 0.05), t(by + 0.035), t(bz + 0.035))  # to the post
    b.log((t(bx0), t(by), t(bz)), (t(bx1 + 0.04), t(by), t(bz)), t(0.03), sides=8, stage=0.55, tint=0.5)
    b.loop = 4 if b.detail else None
    for rx in (2.85, 3.3):
        b.tube_path([(t(rx), t(by), t(bz - 0.03)), (t(rx), t(by), t(0.95))], t(0.012), "rope", sides=5, stage=0.6)
        b.lathe(t(rx), t(by), t(0.92), [(t(0.0), 0), (t(0.025), t(0.01)), (t(0.025), t(0.04)), (t(0.0), t(0.05))], "rope",
                sides=6, stage=0.6)  # a knot to grip
    b.loop = None


@makes("wine")
def ferment(b, rng):
    """In front: a big open jar of must fermenting, its lip at waist height, a paddle in it (group 1: it goes once
    round the jar in the loop, stirring)."""
    cx, cy, r, h = JAR
    b.prop("fermenting jar", t(cx - r - 0.02), t(cy - r - 0.02), 0, t(cx + r + 0.02), t(cy + r + 0.02), t(h + 0.5))
    b.lathe(t(cx), t(cy), 0, [(t(r * 0.55), 0), (t(r * 0.9), t(h * 0.25)), (t(r), t(h * 0.55)), (t(r * 0.85), t(h * 0.9)),
                              (t(r * 0.88), t(h)), (t(r * 0.8), t(h)), (t(r * 0.75), t(h * 0.92))], "roof_tile",
            sides=24 if b.detail else 8, stage=0.4, tint=0.5, top="wine")
    if b.detail:  # three bands round its belly
        for k, f in enumerate((0.35, 0.55, 0.75)):
            rr = r * (0.97 if f == 0.55 else 0.93)
            b.lathe(t(cx), t(cy), t(h * f), [(t(rr + 0.005), 0), (t(rr + 0.012), t(0.015)), (t(rr + 0.005), t(0.03))],
                    "roof_tile", sides=24, stage=0.42, tint=0.35)
    b.loop = 1 if b.detail else None
    px, py = cx + r * 0.4, cy
    b.log((t(px), t(py), t(h * 0.45)), (t(px + 0.22), t(py), t(h + 0.45)), t(0.022), sides=6, stage=0.6, tint=0.5)  # the paddle
    b.box(t(px - 0.04), t(py - 0.06), t(h * 0.45 - 0.1), t(0.08), t(0.12), t(0.12), "wood", stage=0.6, tint=0.45)  # its blade
    b.loop = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def stock(b, rng):
    """West of the path: a basket of grapes for each load waiting to be trodden (up to 3, data/production.json
    input_capacity: slot 0) and a purple-slipped amphora of wine for each load waiting for the cart (up to 4: slot 1)."""
    grapes, wine = GD.code("grapes"), GD.code("wine")
    for k, (cx, cy) in enumerate(((0.28, 2.44), (0.64, 2.46), (0.34, 2.8))):
        b.store = (0, grapes, k + 1)
        GR.basket(b, cx, cy, rng, "grape basket %d" % k, "grapes")
    for k, (cx, cy) in enumerate(((0.29, 3.2), (0.66, 3.22), (0.3, 3.6), (0.65, 3.62))):
        b.store = (1, wine, k + 1)
        b.prop("wine amphora %d" % k, t(cx - 0.15), t(cy - 0.15), 0, t(cx + 0.15), t(cy + 0.15), t(0.62))
        GD._amphora(b, cx, cy, 0.0, 0.6, "wine", "purple_clay", rng)
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """The south-east corner (x 2.95-3.85, y 2.5-3.9): "dolia" the wine laid down in jars sunk to their shoulders in
    the ground, their lids sealed; "raisins" bunches drying on reed mats on a trestle; "dionysus" a small altar of the
    god with his cup, a bunch and ivy."""
    if name == "dolia":
        for k, (cx, cy) in enumerate(((3.2, 2.8), (3.6, 2.8), (3.2, 3.3), (3.6, 3.3))):
            b.solid("dolium %d" % k, t(cx - 0.18), t(cy - 0.18), 0, t(cx + 0.18), t(cy + 0.18), t(0.16))
            b.lathe(t(cx), t(cy), 0, [(t(0.18), 0), (t(0.16), t(0.1)), (t(0.11), t(0.14)), (t(0.12), t(0.16))], "roof_tile",
                    sides=16 if b.detail else 6, stage=0.4, tint=0.4 + 0.05 * k)  # its shoulder above the ground
            b.lathe(t(cx), t(cy), t(0.16), [(t(0.0), 0), (t(0.13), t(0.0)), (t(0.13), t(0.025)), (t(0.0), t(0.04))], "roof_tile",
                    sides=14 if b.detail else 6, stage=0.42, tint=0.6)  # its lid
        b.prop("dipper", t(3.0), t(3.6), 0, t(3.35), t(3.75), t(0.1))
        b.log((t(3.02), t(3.68), t(0.03)), (t(3.25), t(3.68), t(0.03)), t(0.012), sides=5, stage=0.95)
        b.lathe(t(3.29), t(3.68), 0, [(t(0.0), 0), (t(0.05), t(0.01)), (t(0.055), t(0.06))], "roof_tile", sides=10, stage=0.95)
    elif name == "raisins":
        b.prop("drying trestle", t(3.0), t(2.6), 0, t(3.8), t(3.4), t(0.6))
        for x in (3.05, 3.75):
            for y in (2.65, 3.35):
                b.log((t(x), t(y), 0), (t(x), t(y), t(0.55)), t(0.02), sides=5, stage=0.6, tint=0.45)
        with b.making("reed"):
            b.box(t(3.0), t(2.6), t(0.55), t(0.8), t(0.8), t(0.03), "thatch", stage=0.9, tint=0.5)  # the reed mat
        g = random.Random(b.name.replace("_lod1", "") + " raisins")
        with b.making("food"):
            for i in range(4):
                for j in range(3):
                    cx, cy = 3.13 + i * 0.18, 2.72 + j * 0.24 + g.uniform(-0.03, 0.03)
                    b.lathe(t(cx), t(cy), t(0.58), [(t(0.0), 0), (t(0.06), t(0.01)), (t(0.05), t(0.035)), (t(0.0), t(0.04))],
                            "grape", sides=8 if b.detail else 5, stage=0.96, tint=0.1 + 0.1 * (i % 2))  # drying bunches
    else:  # dionysus
        GR._altar(b, 3.1, 2.75)
        b.prop("cup and bunch", t(3.12), t(2.78), t(0.78), t(3.58), t(3.08), t(1.0))
        with b.making("wine"):
            GR.kantharos(b, 3.24, 2.92, 0.78)
        with b.making("food"):
            GR.bunch(b, 3.45, 2.93, 0.86, 0.1, "grape", random.Random(b.name + " altar"))
        with b.making("plant"):  # ivy round the altar's foot
            pts = [(t(3.06 + 0.58 * f), t(3.13), t(0.12 + 0.03 * math.sin(math.pi * f * 6))) for f in [i / 14 for i in range(15)]]
            b.tube_path(pts, t(0.025), "leaves", sides=5, stage=0.95, tint=0.45)
        D.amphora(b, 3.45, 3.55, scale=0.7, rng=rng, name="wine jar")


STORIES = {"dolia": "dolia: cztery dzbany na wino zakopane po bark, zapieczętowane pokrywy, czerpak",
           "raisins": "rodzynki: kiście suszące się na trzcinowej macie na kozłach",
           "dionysus": "ołtarzyk Dionizosa: ołtarz z kantarosem i kiścią, bluszcz, dzban wina"}


def build(b, rng, story_name, room):
    PR.hall(b, rng, room)
    PR.lean_to(b, rng)
    with b.raised(t(D.FLOOR)):  # the basin, the must vat and the bar on the lean-to's floor
        treading(b, rng)
    ferment(b, rng)
    stock(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 18)
    b.scaffold(height=t(3.3))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    cx, cy = JAR[0], JAR[1]
    mid = (t(cx), -t(cy), 0.0)
    by, bz = BAR[2], BAR[3]

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        turn = Matrix.Translation(mid) @ Matrix.Rotation(2 * math.pi * tt, 4, "Z") @ Matrix.Translation((-mid[0], -mid[1], 0.0))
        out = {1: turn}
        for k in range(2):  # a foot comes down, presses, lifts: one after the other, twice in the loop
            ph = (2 * tt + 0.5 * k) % 1.0
            sink = 0.03 * max(0.0, math.sin(2 * math.pi * ph))
            out[2 + k] = Matrix.Translation((0.0, 0.0, -t(sink)))
        sway = 0.06 * math.sin(4 * math.pi * tt)  # the ropes swing from the bar as the treaders lean on them
        pivot = Vector((0.0, -t(by), t(bz + D.FLOOR)))
        out[4] = Matrix.Translation(pivot) @ Matrix.Rotation(sway, 4, "X") @ Matrix.Translation(-pivot)
        return out
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("fermenting jar", "treading basin", "grapes in the basin", "bar")
