"""The orichalc refinery (P:9; data/buildings.json, data/production.json; docs/STYL-BUDOWLI.md ch. 45).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the refinery 2x2 by a road,
Atlantis only, 16 workers, a risk of fire and of collapse; three metallurgists dig orichalc ore at the rocks within
reach (P:9: rock with red nuggets) and bring 25 units a trip (core/extraction.cpp: a load every 100 units); up to 4
loads wait for the cart (kExtractionStock), which takes them to a tower or a frigate wharf in need, a trade post
exporting it, or a storehouse, never straight to a building site. Pattern (S-008, eZeus buildings/erefinery.cpp,
analysis only): a resource-gathering building like the foundry, the raw ore counted in it, a work overlay. The
ancient ore works (common knowledge, Laurion and the gold mines): ore crushed by pestles in a stone mortar, washed in
water so the heavy metal sinks, melted in a crucible over charcoal.

The refinery (4 x 4 m), in the look of Atlantis (ch. 6): its hall of whitewashed brick under brown tiles (a
workshop, R-018) in the north-west, a sea-blue dado at its walls' foot, its door framed in orichalc, an orichalc
shell on its east gable; east of it the stamp mill: a cam shaft turned by a crank on two posts lifts two pestles, which fall
into a stone mortar full of ore (the work loop); south of it a crucible furnace with embers and a round basin of
water where the crushed ore is washed; west of the path the ore the metallurgists brought, a basket a trip (slot 0,
1-3); east of it the orichalc ingots waiting for the cart (slot 1, 1-4); the story in the south-east corner.
"""
import math
import random

import bo_detail as D
import bo_foundry as FO
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

HALL = (0.3, 0.3, 2.1, 1.5)  # x, y, w, d of the hall's walls (m)
WALL_Z, WALL_H = 0.3, 2.0
DOOR = (0.6, 0.8, 1.75)  # from the south wall's west end: x 0.9-1.7
PATH = (0.95, 1.65)
ORE = ((0.55, 2.3), (0.55, 2.85), (0.55, 3.4))  # the ore baskets, a trip each
STOCK = (1.85, 3.0)  # the ingots: the north-west corner of their two by two
POSTS_X = (2.78, 3.78)  # the stamp mill's posts
MILL_Y = 0.95  # the posts' line, the pestles in it
SHAFT = (0.78, 1.22)  # the cam shaft's y and z, north of the pestles
PESTLES = (3.1, 3.46)
MORTAR = (2.92, 0.75, 3.64, 1.15, 0.36)  # x0, y0, x1, y1, its top
REST = MORTAR[4] + 0.02  # a pestle's foot at rest on the ore
LIFT = 0.2
KILN = (2.68, 2.2, 0.28)  # the crucible furnace: centre, radius
BASIN = (3.45, 2.2, 0.33)
STORY = (3.42, 3.42)
PERIOD = 4.0
STORIES = {"trident": "trójząb: trójząb z orichalku na marmurowym słupku, wotum dla Posejdona",
           "scales": "waga: stół z wagą szalkową, samorodki orichalku na szalce i w misce",
           "shell": "muszla: wielka muszla z orichalku na słupie, znak warsztatu"}


def shell_fan(b, cx, cy, z, size, normal=(0, 1), part="orichalc", stage=0.9, ribs=7, tint=0.6):
    """A scallop shell standing upright on a wall: its hinge at (cx, cy, z), its face out along `normal` (plot x, y:
    (0, 1) south, (1, 0) east), ribs fanned up from the hinge, `size` the longest rib (m)."""
    nx, ny = normal
    sx_, sy_ = ny, -nx  # along the wall
    for k in range(ribs):
        g = math.radians(-75 + 150 * k / (ribs - 1))
        us, uz = math.sin(g), math.cos(g)
        ln = size * (0.78 + 0.22 * (1.0 - abs(k - (ribs - 1) / 2) / ((ribs - 1) / 2)))
        cen = (cx + sx_ * us * ln / 2 + nx * 0.01, cy + sy_ * us * ln / 2 + ny * 0.01, z + uz * ln / 2)
        b.obox(tuple(t(v) for v in cen), (t(sx_ * us * ln / 2), t(sy_ * us * ln / 2), t(uz * ln / 2)),
               (t(sx_ * uz * size * 0.11), t(sy_ * uz * size * 0.11), t(-us * size * 0.11)), (t(nx * 0.01), t(ny * 0.01), 0),
               part, stage=stage, tint=tint + 0.08 * (k % 2))


def hall(b, rng, wall):
    """The hall: whitewashed brick on its footing under brown tiles, its door south, a window east; a sea-blue dado
    at the wall's foot, the door framed in orichalc, an orichalc shell on the east gable."""
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="brick", plaster="plaster",
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("e", "mid", 0.5, 1.0, 0.4)])
    D.tiled_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.7 * D.ROOF_STEEP, rng, along_x=True, overhang=0.25,
                 tiles="roof_brown", gable="plaster")
    face = y + d + 0.035  # the plaster's face on the south wall
    east = x + w + 0.035
    dx0, dx1 = x + DOOR[0], x + DOOR[0] + DOOR[1]
    # Set in the wall, covered by its box (ch. 3 point 6a): a sea-blue dado along the wall's foot on the faces the
    # camera sees (under the eaves it was in their shadow), the door's orichalc frame, a shell on the east gable.
    for bx0, bx1 in ((x - 0.035, dx0 - 0.06), (dx1 + 0.06, x + w + 0.035)):
        b.box(t(bx0), t(face), t(WALL_Z), t(bx1 - bx0), t(0.012), t(0.2), "blue_paint", stage=0.6)
    b.box(t(east), t(y - 0.035), t(WALL_Z), t(0.012), t(d + 0.07), t(0.2), "blue_paint", stage=0.6)
    dtop = WALL_Z + DOOR[2]
    for jx in (dx0 - 0.06, dx1):  # the orichalc frame: two jambs and a lintel
        b.cbox(t(jx), t(face), t(WALL_Z), t(0.06), t(0.03), t(DOOR[2]), t(0.006), "orichalc", stage=0.85, tint=0.55)
    b.cbox(t(dx0 - 0.09), t(face), t(dtop), t(dx1 - dx0 + 0.18), t(0.035), t(0.07), t(0.006), "orichalc", stage=0.85,
           tint=0.6)
    shell_fan(b, east, y + d / 2, WALL_Z + WALL_H + 0.1, 0.28, normal=(1, 0), stage=0.88, ribs=7 if b.detail else 3)
    px0, px1 = PATH
    b.solid("path", t(px0), t(y + d + 0.05), 0, t(px1), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.75:
        for cx in (px0 + g.uniform(0.02, 0.05), px0 + 0.36 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.28, 0.31)), t(0.38), t(0.11), t(0.03), "stone_cool", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.45


def ore_lump(b, x, y, z, s, g, out):
    """A lump of orichalc ore: broken grey rock (ore_rock), angular and flattish, red-gold nuggets of orichalc in its
    upper faces (P:9: rock with red nuggets)."""
    k1, k2, k3 = g.uniform(0, 6.3), g.uniform(0, 6.3), g.uniform(0.15, 0.3)
    flat = g.uniform(0.55, 0.75)
    hz = s * 0.5 * flat
    cz = z + hz * (1.0 + k3) + 0.002 if z <= 0.001 else z + hz * 0.9

    def rfn(u, v, w):
        return s * 0.5 * (1.0 + k3 * math.sin(3 * u + k1) * math.cos(2 * w + k2)) / math.sqrt(u * u + (v / flat) ** 2 + w * w)
    K.blob(b, (x, y, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0), rfn, "ore_rock", rings=3, segs=5, tint=g.uniform(0.1, 0.5))
    for k in range(g.choice((1, 2, 2, 3)) if b.detail else 0):  # the nuggets, small and round, half sunk in the rock
        a = g.uniform(0, 2 * math.pi)
        off = s * g.uniform(0.0, 0.25)
        pr = s * g.uniform(0.12, 0.2)
        K.blob(b, (x + off * math.cos(a), y + off * math.sin(a), cz + hz * 0.85 - off * 0.3), (1, 0, 0), (0, 0, 1),
               (0, 1, 0), lambda u, v, w, pr=pr: pr, "orichalc", rings=3, segs=5, tint=g.uniform(0.4, 0.8))


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("reed")
def ore(b, rng):
    """The ore the metallurgists brought: a reed basket heaped with lumps of ore, a trip (slot 0, trips 1-3)."""
    code = __import__("bo_goods").code("orichalc")
    for k, (cx, cy) in enumerate(ORE):
        b.store = (0, code, k + 1)
        b.prop("ore basket %d" % k, t(cx - 0.24), t(cy - 0.24), 0, t(cx + 0.24), t(cy + 0.24), t(0.42))
        b.lathe(t(cx), t(cy), 0, [(t(0.16), 0), (t(0.2), t(0.2)), (t(0.215), t(0.24)), (t(0.19), t(0.24)),
                                  (t(0.16), t(0.05))], "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.45)
        b.lathe(t(cx), t(cy), t(0.05), [(t(0.165), 0), (t(0.19), t(0.15)), (t(0.0), t(0.15 if b.detail else 0.27))],
                "ore_rock", sides=12 if b.detail else 6, stage=0.96, tint=0.3)
        if b.detail:
            FO.heap(b, cx, cy, 0.19, 0.13, 0.19, 34, (0.045, 0.085), ore_lump, "ore %d" % k, core=0.3, walled=True)
        else:
            b.lathe(t(cx), t(cy), t(0.2), [(t(0.19), 0), (t(0.1), t(0.06)), (t(0.0), t(0.08))], "ore_rock", sides=6,
                    stage=0.96, tint=0.5)
    b.store = None


def mill(b, rng):
    """The stamp mill east of the hall: two posts and a guide beam, the cam shaft with its crank between the posts
    (group 1: it turns), two pestles shod with iron (groups 2 and 3: lifted by the cams in turn and let fall) over a
    stone mortar full of ore."""
    x0, x1 = POSTS_X
    mx0, my0, mx1, my1, mtop = MORTAR
    b.prop("stamp mill", t(x0 - 0.08), t(SHAFT[0] - 0.12), 0, t(x1 + 0.17), t(MILL_Y + 0.1), t(1.55))
    for px in (x0, x1):
        b.box(t(px - 0.06), t(SHAFT[0] - 0.06), 0, t(0.12), t(MILL_Y + 0.06 - SHAFT[0] + 0.06), t(1.5), "dark_wood",
              stage=0.5, tint=0.4)
    b.box(t(x0 + 0.06), t(MILL_Y - 0.06), t(1.32), t(x1 - x0 - 0.12), t(0.12), t(0.1), "dark_wood", stage=0.55,
          tint=0.45)  # the guide beam the pestles run through
    b.cbox(t(mx0), t(my0), 0, t(mx1 - mx0), t(my1 - my0), t(mtop), t(0.02), "stone_cool", stage=0.5, tint=0.5)
    b.box(t(mx0 + 0.04), t(my0 + 0.04), t(mtop), t(mx1 - mx0 - 0.08), t(my1 - my0 - 0.08), t(0.015), "ore_rock",
          stage=0.9, tint=0.35)  # the crushed ore in the mortar
    sx, sz = SHAFT
    b.loop = 1 if b.detail else None
    b.log((t(x0 + 0.06), t(sx), t(sz)), (t(x1 + 0.1), t(sx), t(sz)), t(0.05), sides=10 if b.detail else 4, stage=0.6)
    for px in PESTLES:  # a cam for each pestle, reaching south under its tappet
        b.box(t(px - 0.03), t(sx), t(sz - 0.03), t(0.06), t(0.17), t(0.06), "wood", stage=0.62, tint=0.5)
    b.box(t(x1 + 0.1), t(sx - 0.025), t(sz - 0.025), t(0.03), t(0.05), t(0.24), "wood", stage=0.62, tint=0.45)  # the crank
    b.log((t(x1 + 0.1), t(sx), t(sz + 0.2)), (t(x1 + 0.17), t(sx), t(sz + 0.2)), t(0.02), sides=6 if b.detail else 4,
          stage=0.62)  # its handle
    for k, px in enumerate(PESTLES):
        b.loop = 2 + k if b.detail else None
        b.box(t(px - 0.04), t(MILL_Y - 0.04), t(REST + 0.08), t(0.08), t(0.08), t(1.15), "wood", stage=0.6, tint=0.45)
        b.box(t(px - 0.05), t(MILL_Y - 0.05), t(REST), t(0.1), t(0.1), t(0.08), "iron", stage=0.62, tint=0.4)  # its shoe
        b.box(t(px - 0.02), t(SHAFT[0] + 0.1), t(sz + 0.06), t(0.04), t(MILL_Y - SHAFT[0] - 0.14), t(0.04), "wood",
              stage=0.62, tint=0.5)  # the tappet the cam lifts
    b.loop = None


@makes("fire", "water")
def works(b, rng):
    """South of the mill: the crucible furnace, a round stone hearth with embers and a clay crucible of molten
    metal set in them; the round basin of water where the crushed ore is washed, an orichalc shell spouting into it."""
    kx, ky, kr = KILN
    b.prop("crucible furnace", t(kx - kr), t(ky - kr), 0, t(kx + kr), t(ky + kr), t(0.78))
    b.lathe(t(kx), t(ky), 0, [(t(kr), 0), (t(kr), t(0.5)), (t(kr - 0.06), t(0.52)), (t(kr - 0.06), t(0.42)),
                              (t(0.0), t(0.42))], "stone_cool", sides=20 if b.detail else 8, stage=0.5, tint=0.45)
    b.lathe(t(kx), t(ky), t(0.42), [(t(kr - 0.06), 0), (t(kr - 0.08), t(0.05)), (t(0.0), t(0.06))], "embers",
            sides=16 if b.detail else 6, stage=0.9)
    b.lathe(t(kx), t(ky), t(0.46), [(t(0.07), 0), (t(0.1), t(0.1)), (t(0.11), t(0.2)), (t(0.095), t(0.2)),
                                    (t(0.085), t(0.14)), (t(0.0), t(0.14))], "roof_tile", sides=14 if b.detail else 6,
            stage=0.92, tint=0.3)  # the crucible, its metal inside
    b.lathe(t(kx), t(ky), t(0.6), [(t(0.085), 0), (t(0.0), t(0.002))], "orichalc", sides=14 if b.detail else 6,
            stage=0.93, tint=0.8)
    bx, by, br = BASIN
    b.solid("basin", t(bx - br), t(by - br), 0, t(bx + br), t(by + br), t(0.4))
    b.lathe(t(bx), t(by), 0, [(t(br), 0), (t(br), t(0.4)), (t(br - 0.08), t(0.4)), (t(br - 0.08), t(0.1)), (t(0.0), t(0.1))],
            "stone_cool", sides=28 if b.detail else 10, stage=0.9, tint=0.55)
    b.lathe(t(bx), t(by), t(0.1), [(t(br - 0.08), 0), (t(br - 0.08), t(0.22)), (t(0.0), t(0.22))], "water",
            sides=28 if b.detail else 10, stage=0.95)
    if b.detail:  # an orichalc shell on a short post at its east side
        b.prop("shell spout", t(bx + br - 0.02), t(by - 0.1), t(0.4), t(bx + br + 0.16), t(by + 0.1), t(0.78))
        b.lathe(t(bx + br + 0.06), t(by), t(0.4), [(t(0.04), 0), (t(0.04), t(0.3)), (t(0.0), t(0.3))], "marble", sides=8,
                stage=0.95)
        K.revolve(b, (bx + br + 0.03, by, 0.7), (-1.0, 0.0, -0.5), [(0.0, 0.0), (0.08, 0.02), (0.09, 0.04), (0.0, 0.05)],
                  "orichalc", sides=12, stage=0.96, tint=0.6)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def stock(b, rng):
    """The orichalc waiting for the cart: a load three ingots stacked crosswise, two by two (slot 1, loads 1-4)."""
    x0, y0 = STOCK
    code = __import__("bo_goods").code("orichalc")
    g = random.Random(b.name.replace("_lod1", "") + " stock")
    for k in range(4):
        cx, cy = x0 + 0.27 + (k % 2) * 0.55, y0 + 0.25 + (k // 2) * 0.5
        b.store = (1, code, k + 1)
        b.prop("orichalc load %d" % k, t(cx - 0.21), t(cy - 0.21), 0, t(cx + 0.21), t(cy + 0.21), t(0.15))
        for layer in range(3):
            FO.ingot(b, cx, cy, layer * 0.05, layer % 2 == 0, g.uniform(0.45, 0.75), part="orichalc")
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """The south-east corner (x 2.95-3.95, y 2.85-3.95)."""
    sx, sy = STORY
    if name == "trident":  # an orichalc trident on a marble post, a votive for Poseidon
        b.prop("trident", t(sx - 0.2), t(sy - 0.2), 0, t(sx + 0.2), t(sy + 0.2), t(1.95))
        b.cbox(t(sx - 0.18), t(sy - 0.18), 0, t(0.36), t(0.36), t(0.14), t(0.015), "stone_cool", stage=0.9, tint=0.5)
        b.lathe(t(sx), t(sy), t(0.14), [(t(0.11), 0), (t(0.1), t(0.06)), (t(0.08), t(0.1)), (t(0.08), t(0.7)),
                                        (t(0.11), t(0.76)), (t(0.11), t(0.8)), (t(0.0), t(0.8))], "marble",
                sides=16 if b.detail else 6, stage=0.92, tint=0.65)
        b.log((t(sx), t(sy), t(0.94)), (t(sx), t(sy), t(1.66)), t(0.016), sides=8 if b.detail else 4, stage=0.95)  # the shaft
        b.box(t(sx - 0.14), t(sy - 0.015), t(1.66), t(0.28), t(0.03), t(0.03), "orichalc", stage=0.95, tint=0.6)
        for k, dx in enumerate((-0.125, 0.0, 0.125)):  # the three prongs, the middle one longer, barbed
            ln = 0.28 if k == 1 else 0.22
            b.box(t(sx + dx - 0.012), t(sy - 0.012), t(1.69), t(0.024), t(0.024), t(ln - 0.05), "orichalc", stage=0.95,
                  tint=0.65)
            K.revolve(b, (sx + dx, sy, 1.64 + ln), (0.0, 0.0, 1.0), [(0.022, 0.0), (0.0, 0.07)], "orichalc", sides=6,
                      stage=0.95, tint=0.7)
    elif name == "scales":  # a table with a balance, nuggets of orichalc on its pan and in a bowl
        b.prop("table", t(sx - 0.42), t(sy - 0.3), 0, t(sx + 0.42), t(sy + 0.3), t(0.72))
        for xx in (sx - 0.34, sx + 0.34):
            for yy in (sy - 0.22, sy + 0.22):
                b.box(t(xx - 0.025), t(yy - 0.025), 0, t(0.05), t(0.05), t(0.68), "wood", stage=0.9, tint=0.45)
        b.cbox(t(sx - 0.42), t(sy - 0.3), t(0.68), t(0.84), t(0.6), t(0.04), t(0.008), "wood", stage=0.9, tint=0.55)
        b.prop("balance", t(sx - 0.3), t(sy - 0.08), t(0.72), t(sx + 0.12), t(sy + 0.08), t(1.1))
        b.lathe(t(sx - 0.09), t(sy), t(0.72), [(t(0.05), 0), (t(0.05), t(0.02)), (t(0.012), t(0.03)), (t(0.012), t(0.34)),
                                               (t(0.0), t(0.34))], "bronze", sides=10 if b.detail else 4, stage=0.94)
        b.box(t(sx - 0.25), t(sy - 0.008), t(1.04), t(0.32), t(0.016), t(0.016), "bronze", stage=0.94)  # the beam
        for k, px in enumerate((sx - 0.24, sx + 0.06)):
            if b.detail:
                for dy in (-0.04, 0.04):
                    b.tube_path([(t(px), t(sy), t(1.04)), (t(px), t(sy + dy), t(0.86))], t(0.002), "rope", sides=3,
                                stage=0.95)
            b.lathe(t(px), t(sy), t(0.84), [(t(0.0), 0), (t(0.06), t(0.015)), (t(0.065), t(0.02)), (t(0.0), t(0.018))],
                    "bronze", sides=12 if b.detail else 4, stage=0.95)  # a pan, hung from the beam
        g = random.Random(b.name.replace("_lod1", "") + " nuggets")
        b.prop("bowl", t(sx + 0.16), t(sy - 0.12), t(0.72), t(sx + 0.38), t(sy + 0.1), t(0.8))
        b.lathe(t(sx + 0.27), t(sy - 0.01), t(0.72), [(t(0.05), 0), (t(0.1), t(0.05)), (t(0.11), t(0.07)), (t(0.095), t(0.07)),
                                                      (t(0.07), t(0.03)), (t(0.0), t(0.025))], "roof_tile",
                sides=14 if b.detail else 6, stage=0.95, tint=0.4)
        for k in range(9 if b.detail else 0):
            a, rr = g.uniform(0, 2 * math.pi), g.uniform(0.0, 0.06)
            K.blob(b, (sx + 0.27 + rr * math.cos(a), sy - 0.01 + rr * math.sin(a), 0.765), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda u, v, w: 0.014, "orichalc", rings=3, segs=5, tint=g.uniform(0.5, 0.85))
    else:  # shell: a great shell of orichalc on a post, the works' sign
        b.prop("shell sign", t(sx - 0.32), t(sy - 0.1), 0, t(sx + 0.32), t(sy + 0.12), t(1.7))
        b.cbox(t(sx - 0.15), t(sy - 0.08), 0, t(0.3), t(0.16), t(0.12), t(0.015), "stone_cool", stage=0.9, tint=0.5)
        b.box(t(sx - 0.05), t(sy - 0.05), t(0.12), t(0.1), t(0.1), t(1.1), "dark_wood", stage=0.9, tint=0.4)
        shell_fan(b, sx, sy + 0.05, 1.22, 0.42, stage=0.95, ribs=9 if b.detail else 5, tint=0.55)


def build(b, rng, story_name, wall):
    hall(b, rng, wall)
    ore(b, rng)
    mill(b, rng)
    works(b, rng)
    stock(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 14)
    b.scaffold(height=t(3.2))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    sx, sz = SHAFT
    axis = Vector((0.0, -t(sx), t(sz)))

    def drop(u):  # a pestle: lifted in 0.35 of its beat, held a moment, falls in 0.08, rests
        if u < 0.35:
            v = u / 0.35
            return LIFT * v * v * (3 - 2 * v)
        if u < 0.45:
            return LIFT
        if u < 0.53:
            return LIFT * (1.0 - ((u - 0.45) / 0.08) ** 2)
        return 0.0

    def pose(time):  # two turns a loop; each turn the first cam lifts its pestle, half a turn later the second
        u = (time % PERIOD) / PERIOD
        turn = 2 * u
        return {1: Matrix.Translation(axis) @ Matrix.Rotation(-2 * math.pi * turn, 4, "X") @ Matrix.Translation(-axis),
                2: Matrix.Translation((0.0, 0.0, t(drop(turn % 1.0)))),
                3: Matrix.Translation((0.0, 0.0, t(drop((turn + 0.5) % 1.0))))}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("stamp mill",)
