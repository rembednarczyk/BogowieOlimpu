"""The armory (Z:147; docs/gameplay/05-przemysl-praca.md; docs/STYL-BUDOWLI.md ch. 40).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the armory 2x2 by a road,
18 workers, a risk of fire, no collapse, a poor neighbour; it takes bronze (from a foundry, a storehouse or an
import), holds up to 3 loads (L-102), makes one set of armour of each, 6 a year at full staffing (core/husbandry.cpp);
a cart takes the armour to a storehouse; Hephaestus sanctifies it.
Pattern (S-008, eZeus buildings/earmory.cpp, eprocessingbuilding.cpp; analysis only): one image with a work overlay,
the raw count up to its maximum. The ancient smithy (common knowledge: the vase paintings of smiths at work): an open
workshop, the hearth at its back blown by a bellows, the anvil on a block in the middle, the smith holding the hot
blade with tongs and striking it, a trough of water at hand to quench it.

The armory (4 x 4 m; owner 2026-12-01: "budynek po całej szerokości działki, otwarty - kowadło, żar i woda jest w
środku"): an open smithy the whole width of the plot, a rubble wall at its back and short returns at its sides, its
roof of brown tiles falling south on a beam and two posts, open to the road. Inside: in the west the hearth, a heap
of glowing lumps of charcoal on a stone block, the bellows by it; in the middle the anvil on its block, a red-hot
sword on it held in tongs, the hammer striking it, sparks flying at every blow (owner: "uderzanie rozgrzanego
miecza o kowadło"; the work loop); in the east a stone trough of water. In the yard before it: the bronze brought
in, three ox-hide ingots a load (slot 0, 1-3, low in the middle), the story in the west, the finished armour waiting for the
cart, a Corinthian helmet and a shield a load (slot 1, 1-4, east).
"""
import math
import random

import bo_detail as D
import bo_foundry as FO
import bo_garden as G
import bo_growers as GR
import bo_market as M
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

HALL = (0.15, 0.2, 3.85, 2.75)  # x0, y0 (the back wall's outer face), x1, y1 (the front beam's face)
BACK_H, FRONT_H = 2.9, 2.35
WALL_T = 0.36
RETURN = 0.9  # the side walls' length from the back wall's inner face
POSTS = (1.2, 2.25, 3.77)  # off the camera's lines to the hearth and the anvil; the last at the open east corner
HEARTH = (0.51, 1.3, 1.15, 2.2)  # x0, y0, x1, y1: against the west wall, toward the open front
FLOOR = 0.12  # the paving's top (owner 2026-12-01: "brakuje jeszcze posadzki"; a slab 75 % of a stone's 14 cm, R-019)
HEARTH_H = FLOOR + 0.72
ANVIL = (2.05, 2.0)  # the anvil's face's middle
FACE_Z = FLOOR + 0.76  # the anvil's face
BLADE = (1.7, 2.4)  # the sword's tang end and its point, along x on the anvil's face
TROUGH = (3.05, 1.2, 3.6, 1.75)
STOCK = ((1.4, 3.1), (1.85, 3.1), (1.4, 3.55))  # a stack of ingots a load, low before the anvil
OUT = ((2.55, 3.15), (3.25, 3.15), (2.55, 3.7), (3.25, 3.7))  # a helmet and a shield a load
STORY = (0.75, 3.45)  # the story's middle (x 0.3-1.2), west of the anvil's view
PERIOD = 4.0
BLOW = 0.5  # a blow every half second, eight a loop
SPARKS = 6
STORIES = {"panoply": "zbroja na stojaku: pancerz z hełmem na manekinie",
           "hephaestus": "ołtarzyk Hefajstosa: ołtarz z brązowym młotem i szczypcami",
           "spears": "włócznie: stojak z włóczniami o brązowych grotach i kosz grotów"}


def hall(b, rng):
    """The open smithy: the rubble wall at the back and the west, the roof on a beam and three posts, open to the
    south and the east (the camera's sides) on to the work; a floor of stone flags."""
    x0, y0, x1, y1 = HALL
    T = WALL_T
    back = D.Wall(x0, y0, x1 - x0, "x", 0.0, BACK_H, T)
    D.brick_wall(b, back, rng, part="stone", block=(0.45, 0.28), stage=(0.08, 0.5))
    west = D.Wall(x0, y0 + T, y1 - y0 - T, "y", 0.0, FRONT_H, T, outward=1)
    D.brick_wall(b, west, rng, part="stone", block=(0.45, 0.28), stage=(0.08, 0.5))
    # The floor: irregular stone flags on a bed of mortar between the walls, out to the front beam and the open east
    # side; everything in the smithy stands on it.
    G.irregular_paving(b, x0 + T, y0 + T, x1, y1, FLOOR, random.Random(b.name.replace("_lod1", "") + " floor"),
                       parts=("stone",))
    ex = x1 - 0.085
    for px in POSTS:
        b.prop("post %.2f" % px, t(px - 0.08), t(y1 - 0.16), t(FLOOR), t(px + 0.08), t(y1 - 0.01), t(FRONT_H - 0.12))
        b.log((t(px), t(y1 - 0.085), t(FLOOR)), (t(px), t(y1 - 0.085), t(FRONT_H - 0.11)), t(0.07), sides=8 if b.detail else 4,
              stage=0.5, tint=0.4)
        b.cbox(t(px - 0.13), t(y1 - 0.215), t(FLOOR), t(0.26), t(0.26), t(0.08), t(0.015), "stone", stage=0.45, tint=0.5)
    b.prop("front beam", t(x0 + T), t(y1 - 0.16), t(FRONT_H - 0.12), t(x1), t(y1 - 0.01), t(FRONT_H))
    b.log((t(x0 + T), t(y1 - 0.085), t(FRONT_H - 0.06)), (t(x1), t(y1 - 0.085), t(FRONT_H - 0.06)), t(0.065),
          sides=8 if b.detail else 4, stage=0.55, tint=0.45)
    b.prop("east beam", t(x1 - 0.16), t(y0 + T), t(FRONT_H - 0.12), t(x1), t(y1 - 0.16), t(FRONT_H))
    b.log((t(ex), t(y0 + T), t(FRONT_H - 0.06)), (t(ex), t(y1 - 0.16), t(FRONT_H - 0.06)), t(0.06),
          sides=8 if b.detail else 4, stage=0.55, tint=0.45)
    D.shed_roof(b, x0, y0 + T, x1 - x0, y1 - y0 - T, FRONT_H, BACK_H, rng, falls="s", overhang=0.22, tiles="roof_brown",
                gable="mortar")


def ember_lump(b, x, y, z, s, g, out):
    """A lump on the hearth: charcoal burning through, most of it glowing (embers), some still black."""
    yaw, tilt = g.uniform(0, math.pi), g.uniform(-0.4, 0.4)
    L, W, H = s * g.uniform(0.3, 0.5), s * g.uniform(0.16, 0.24), s * g.uniform(0.14, 0.2)
    ax = (L * math.cos(yaw) * math.cos(tilt), L * math.sin(yaw) * math.cos(tilt), L * math.sin(tilt))
    ay = (-W * math.sin(yaw), W * math.cos(yaw), 0.0)
    az = (-H * math.cos(yaw) * math.sin(tilt), -H * math.sin(yaw) * math.sin(tilt), H * math.cos(tilt))
    zc = z + abs(ax[2]) + H * math.cos(tilt)
    b.obox((t(x), t(y), t(zc)), tuple(t(c) for c in ax), tuple(t(c) for c in ay), tuple(t(c) for c in az),
           "embers" if g.random() < 0.7 else "charcoal", stage=0.96, tint=g.uniform(0.3, 0.95))


@makes("fire", "hide")
def hearth(b, rng):
    """The hearth against the back wall: a block of stone at working height with a low kerb round its top, on it a heap
    of lumps of charcoal glowing through (the shader makes them shimmer); the goatskin bellows east of it."""
    x0, y0, x1, y1 = HEARTH
    b.solid("hearth", t(x0), t(y0), t(FLOOR), t(x1), t(y1), t(HEARTH_H))
    b.cbox(t(x0), t(y0), t(FLOOR), t(x1 - x0), t(y1 - y0), t(HEARTH_H - FLOOR), t(0.02), "stone", stage=0.4, tint=0.45)
    k = 0.05
    for sx, sy, sw, sd in ((x0, y0, x1 - x0, k), (x0, y1 - k, x1 - x0, k), (x0, y0 + k, k, y1 - y0 - 2 * k),
                           (x1 - k, y0 + k, k, y1 - y0 - 2 * k)):  # the kerb that keeps the coals on the hearth
        b.cbox(t(sx), t(sy), t(HEARTH_H), t(sw), t(sd), t(0.07), t(0.01), "stone", stage=0.42, tint=0.5)
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    b.prop("coals", t(x0 + k), t(y0 + k), t(HEARTH_H), t(x1 - k), t(y1 - k), t(HEARTH_H + 0.16))
    b.box(t(x0 + k), t(y0 + k), t(HEARTH_H), t(x1 - x0 - 2 * k), t(y1 - y0 - 2 * k), t(0.02), "embers", stage=0.95,
          tint=0.5)  # the bed of ash and coals under the lumps
    if b.detail:
        FO.heap(b, cx, cy, 0.3, 0.09, HEARTH_H + 0.02, 140, (0.035, 0.07), ember_lump, "hearth", core=0.0)
    else:
        b.lathe(t(cx), t(cy), t(HEARTH_H + 0.02), [(t(0.32), 0), (t(0.0), t(0.09))], "embers", sides=6, stage=0.95)
    bx, by = (x0 + x1) / 2, y0 - 0.24  # north of the hearth, its nozzle into the coals
    b.prop("bellows", t(bx - 0.19), t(by - 0.19), t(FLOOR), t(bx + 0.19), t(by + 0.19), t(FLOOR + 0.3))
    b.lathe(t(bx), t(by), t(FLOOR), [(t(0.15), 0), (t(0.17), t(0.08)), (t(0.15), t(0.2)), (t(0.12), t(0.24))], "hide",
            sides=14 if b.detail else 6, stage=0.9, tint=0.45, shape=lambda a: 1.0 + 0.05 * math.sin(4 * a))
    b.lathe(t(bx), t(by), t(FLOOR + 0.24), [(t(0.1), 0), (t(0.1), t(0.03)), (t(0.0), t(0.03))], "wood",
            sides=12 if b.detail else 5, stage=0.92, tint=0.5)
    b.log((t(bx), t(by + 0.12), t(FLOOR + 0.1)), (t(bx), t(y0 + 0.005), t(FLOOR + 0.18)), t(0.025), sides=6, stage=0.92, tint=0.4)


@makes("fire")
def anvil(b, rng):
    """The anvil on a block of oak: a waisted iron body, a flat face and a horn to the east; on it a sword red-hot
    from the hearth (hot_metal, only at work), its tang in the tongs reaching west; the hammer over it (group 1),
    sparks (groups 2-7) flying at each blow."""
    ax, ay = ANVIL
    x_lo = 1.38
    f = FLOOR
    b.prop("anvil", t(x_lo), t(ay - 0.22), t(f), t(ax + 0.36), t(ay + 0.22), t(FACE_Z + 0.012))
    b.log((t(ax), t(ay), t(f)), (t(ax), t(ay), t(f + 0.48)), t(0.2), sides=16 if b.detail else 6, stage=0.6, tint=0.45)
    b.cbox(t(ax - 0.15), t(ay - 0.09), t(f + 0.48), t(0.3), t(0.18), t(0.06), t(0.01), "iron", stage=0.9, tint=0.35)  # the foot
    b.cbox(t(ax - 0.1), t(ay - 0.06), t(f + 0.54), t(0.2), t(0.12), t(0.12), t(0.01), "iron", stage=0.9, tint=0.35)  # the waist
    b.cbox(t(ax - 0.18), t(ay - 0.075), t(f + 0.66), t(0.36), t(0.15), t(FACE_Z - f - 0.66), t(0.012), "iron", stage=0.9,
           tint=0.45)  # the face
    K.revolve(b, (ax + 0.18, ay, f + 0.71), (1.0, 0.0, 0.0), [(0.05, 0.0), (0.035, 0.08), (0.012, 0.16), (0.0, 0.17)], "iron",
              sides=10 if b.detail else 4, stage=0.9, tint=0.45)  # the horn
    # The sword, a leaf-shaped blade lying flat on the face, its point over the horn.
    t0, t1 = BLADE
    n = 14 if b.detail else 4
    zb = FACE_Z + 0.005
    spine = [(t0 + (t1 - t0) * k / (n - 1), ay, zb) for k in range(n)]

    def width(f):  # the tang, the shoulders, the leaf swelling two thirds down, the point
        if f < 0.12:
            return 0.008
        u = (f - 0.12) / 0.88
        return 0.005 + 0.026 * math.sin(math.pi * min(1.0, u * 1.05)) ** 0.6 + 0.005 * math.sin(math.pi * u * 0.66)
    K.loft(b, spine, (0.0, 1.0, 0.0), width, lambda f: 0.004 if f > 0.12 else 0.005, lambda f: 0.0, "hot_metal",
           sides=8 if b.detail else 4, stage=0.95, tint=0.6)
    # The tongs: two jaws round the tang, the reins out west resting on the block's edge.
    for side in (-1, 1):
        b.log((t(t0 + 0.04), t(ay + side * 0.006), t(zb + 0.006)), (t(x_lo + 0.02), t(ay + side * 0.03), t(FACE_Z - 0.02)),
              t(0.007), sides=6 if b.detail else 3, stage=0.95, tint=0.3)
    if b.detail:  # the hammer: its handle toward the road, its head over the blade
        b.prop("hammer", t(ax - 0.05), t(ay - 0.04), t(FACE_Z + 0.012), t(ax + 0.05), t(ay + 0.44), t(FACE_Z + 0.16))
        b.loop = 1
        hz = FACE_Z + 0.012
        b.lathe(t(ax), t(ay), t(hz), [(t(0.0), 0), (t(0.03), t(0.0)), (t(0.034), t(0.04)), (t(0.03), t(0.1)),
                                      (t(0.024), t(0.12)), (t(0.0), t(0.125))], "iron", sides=10, stage=0.95, tint=0.4)
        b.log((t(ax), t(ay + 0.03), t(hz + 0.07)), (t(ax), t(ay + 0.42), t(hz + 0.1)), t(0.014), sides=6, stage=0.95)
        g = random.Random(b.name.replace("_lod1", "") + " sparks")
        for k in range(SPARKS):  # bits of hot scale knocked off the blade
            b.loop = 2 + k
            s = g.uniform(0.008, 0.013)
            b.obox((t(ax), t(ay), t(zb + 0.01)), (t(s), 0, 0), (0, t(s), 0), (0, 0, t(s)), "flame", stage=0.97, tint=0.9)
        b.loop = None
    else:
        b.box(t(ax - 0.03), t(ay - 0.03), t(FACE_Z + 0.012), t(0.06), t(0.06), t(0.1), "iron", stage=0.95)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def stock(b, rng):
    """The bronze brought for the work: three ox-hide ingots stacked crosswise a load (slot 0, 1-3)."""
    code = __import__("bo_goods").code("bronze")
    g = random.Random(b.name.replace("_lod1", "") + " stock")
    for k, (cx, cy) in enumerate(STOCK):
        b.store = (0, code, k + 1)
        b.prop("bronze load %d" % k, t(cx - 0.2), t(cy - 0.2), 0, t(cx + 0.2), t(cy + 0.2), t(0.15))
        for layer in range(3):
            FO.ingot(b, cx, cy, layer * 0.05, layer % 2 == 0, g.uniform(0.25, 0.5))
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth", "hide")
def armour(b, rng):
    """The finished armour waiting for the cart: a load a Corinthian helmet with its crest on a low post and a
    shield leaning on the post's foot (slot 1, 1-4)."""
    code = __import__("bo_goods").code("armor")
    g = random.Random(b.name.replace("_lod1", "") + " armour")
    crests = ("cloth", "sky_cloth", "saffron_cloth", "purple_cloth")
    for k, (cx, cy) in enumerate(OUT):
        b.store = (1, code, k + 1)
        b.prop("armour load %d" % k, t(cx - 0.3), t(cy - 0.24), 0, t(cx + 0.3), t(cy + 0.24), t(1.05))
        b.box(t(cx - 0.03), t(cy - 0.12), 0, t(0.06), t(0.06), t(0.55), "dark_wood", stage=0.95, tint=0.45)  # the post
        M._helmet(b, cx, cy - 0.09, 0.55, g.uniform(0.35, 0.6), crest=crests[k % 4])
        M._shield(b, (cx + 0.02, cy + 0.04, 0.33), (0.0, 1.0, 0.3), g.uniform(0.4, 0.6), deco=b.detail)
    b.store = None


@makes("water")
def trough(b, rng):
    """In the east of the smithy: a stone trough of water to quench the hot metal in."""
    x0, y0, x1, y1 = TROUGH
    f = FLOOR
    b.solid("trough", t(x0), t(y0), t(f), t(x1), t(y1), t(f + 0.5))
    w = 0.07  # a hollowed block: a floor, four sides, the water a hand under the rim
    b.cbox(t(x0), t(y0), t(f), t(x1 - x0), t(y1 - y0), t(0.14), t(0.015), "stone", stage=0.4, tint=0.5)
    for sx, sy, sw, sd in ((x0, y0, x1 - x0, w), (x0, y1 - w, x1 - x0, w), (x0, y0 + w, w, y1 - y0 - 2 * w),
                           (x1 - w, y0 + w, w, y1 - y0 - 2 * w)):
        b.cbox(t(sx), t(sy), t(f + 0.14), t(sw), t(sd), t(0.36), t(0.012), "stone", stage=0.42, tint=0.5)
    b.box(t(x0 + w), t(y0 + w), t(f + 0.14), t(x1 - x0 - 2 * w), t(y1 - y0 - 2 * w), t(0.28), "water", stage=0.95)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth", "hide")
def story(b, rng, name):
    """In the west of the yard (x 0.3-1.2, y 2.95-3.95), out of the way of the anvil seen from the road."""
    sx, sy = STORY
    if name == "panoply":  # the panoply on a stand: a cuirass and a helmet on a dummy
        b.prop("dummy", t(sx - 0.42), t(sy - 0.2), 0, t(sx + 0.42), t(sy + 0.2), t(2.1))
        b.box(t(sx - 0.25), t(sy - 0.04), 0, t(0.5), t(0.08), t(0.06), "dark_wood", stage=0.95)
        b.box(t(sx - 0.04), t(sy - 0.2), 0, t(0.08), t(0.4), t(0.06), "dark_wood", stage=0.95)
        b.box(t(sx - 0.03), t(sy - 0.03), 0, t(0.06), t(0.06), t(1.55), "dark_wood", stage=0.95)
        b.box(t(sx - 0.13), t(sy - 0.025), t(1.28), t(0.26), t(0.05), t(0.05), "dark_wood", stage=0.95)
        M._cuirass(b, sx, sy, 0.84, 0.55)
        M._helmet(b, sx, sy, 1.38, 0.5, crest="scarlet_cloth")
    elif name == "hephaestus":  # an altar, a bronze hammer and tongs laid on it
        x, y = sx - 0.25, sy - 0.18
        GR._altar(b, x, y)
        b.lathe(t(x + 0.12), t(y + 0.1), t(0.78), [(t(0.0), 0), (t(0.035), t(0.0)), (t(0.035), t(0.05)), (t(0.0), t(0.05))],
                "bronze", sides=10 if b.detail else 5, stage=0.94, tint=0.55)
        b.box(t(x + 0.15), t(y + 0.09), t(0.79), t(0.3), t(0.02), t(0.02), "wood", stage=0.94, tint=0.5)
        for oy in (0.24, 0.27):
            b.box(t(x + 0.08), t(y + oy), t(0.78), t(0.36), t(0.012), t(0.014), "bronze", stage=0.95, tint=0.45)
    else:  # spears: a rack of spears with bronze heads, a basket of spearheads by it
        x0 = sx - 0.4
        b.prop("spear rack", t(x0), t(sy - 0.3), 0, t(x0 + 0.75), t(sy), t(2.3))
        for xx in (x0 + 0.05, x0 + 0.7):
            b.box(t(xx - 0.03), t(sy - 0.18), 0, t(0.06), t(0.06), t(1.2), "dark_wood", stage=0.9, tint=0.45)
        b.box(t(x0 + 0.02), t(sy - 0.18), t(1.1), t(0.71), t(0.06), t(0.05), "dark_wood", stage=0.9, tint=0.5)
        for k in range(6):
            px = x0 + 0.12 + k * 0.1
            b.log((t(px), t(sy - 0.2), 0), (t(px + 0.02), t(sy - 0.12), t(2.05)), t(0.014), sides=6 if b.detail else 3,
                  stage=0.92, tint=0.55)
            b.lathe(t(px + 0.02), t(sy - 0.12), t(2.05), [(t(0.016), 0), (t(0.026), t(0.07)), (t(0.0), t(0.2))], "bronze",
                    sides=8 if b.detail else 3, stage=0.93, tint=0.5)
        with b.making("reed"):
            b.prop("spearhead basket", t(x0 + 0.05), t(sy + 0.1), 0, t(x0 + 0.45), t(sy + 0.5), t(0.3))
            b.lathe(t(x0 + 0.25), t(sy + 0.3), 0, [(t(0.14), 0), (t(0.18), t(0.22)), (t(0.16), t(0.22)), (t(0.14), t(0.04))],
                    "thatch", sides=14 if b.detail else 6, stage=0.95, tint=0.45)
            b.lathe(t(x0 + 0.25), t(sy + 0.3), t(0.04), [(t(0.14), 0), (t(0.15), t(0.17)), (t(0.0), t(0.2))], "bronze",
                    sides=12 if b.detail else 5, stage=0.96, tint=0.4)


def build(b, rng, story_name):
    hall(b, rng)
    hearth(b, rng)
    anvil(b, rng)
    trough(b, rng)
    stock(b, rng)
    armour(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 10)
    b.scaffold(height=t(3.2))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    ax, ay = ANVIL
    hz = FACE_Z + 0.012
    pivot = Vector((t(ax), -t(ay + 0.42), t(hz + 0.1)))
    strike = Vector((t(ax), -t(ay), t(FACE_Z + 0.015)))
    g = random.Random(b.name.replace("_lod1", "") + " spark paths")
    paths = [(g.uniform(0, 2 * math.pi), g.uniform(0.15, 0.4), g.uniform(0.15, 0.45), g.uniform(0.0, 0.05))
             for _ in range(SPARKS)]

    def pose(time):
        tt = time % BLOW  # raised slowly over 0.34 s, brought down in 0.06 s, resting on the blade 0.1 s
        if tt < 0.34:
            u = tt / 0.34
            a = math.radians(55) * u * u * (3 - 2 * u)
        elif tt < 0.4:
            a = math.radians(55) * (1.0 - ((tt - 0.34) / 0.06) ** 2)
        else:
            a = 0.0
        out = {1: Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation(-pivot)}
        since = (tt - 0.4) % BLOW  # the sparks fly from the blow, burning out in 0.22 s
        for k, (dirn, reach, rise, lag) in enumerate(paths):
            u = (since - lag) / 0.22
            if 0.0 <= u <= 1.0:
                d = Vector((t(reach * u * math.cos(dirn)), -t(reach * u * math.sin(dirn)), t(rise * u - 0.5 * u * u)))
                s = 1.0 - 0.7 * u
                out[2 + k] = Matrix.Translation(strike + d) @ Matrix.Diagonal((s, s, s, 1.0)) @ Matrix.Translation(-strike)
            else:
                out[2 + k] = Matrix.Translation(strike) @ Matrix.Diagonal((0.0, 0.0, 0.0, 1.0)) @ Matrix.Translation(-strike)
        return out
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("anvil", "hammer")
