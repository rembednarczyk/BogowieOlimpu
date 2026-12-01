"""The armory (Z:147; docs/gameplay/05-przemysl-praca.md; docs/STYL-BUDOWLI.md ch. 40).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the armory 2x2 by a road,
18 workers, a risk of fire, no collapse, a poor neighbour; it takes bronze (from a foundry, a storehouse or an
import), holds up to 3 loads (L-102), makes one set of armour of each, 6 a year at full staffing (core/husbandry.cpp);
a cart takes the armour to a storehouse; Hephaestus sanctifies it.
Pattern (S-008, eZeus buildings/earmory.cpp, eprocessingbuilding.cpp; analysis only): one image with a work overlay,
the raw count up to its maximum. The ancient armourer (common knowledge: the vase paintings of smiths): a helmet
beaten out of a bronze sheet over a stake anvil, cold, with small hammers, annealed in the hearth between rounds;
the shield's facing hammered over its wooden core; the finished panoply shown on a stand.

The armory (4 x 4 m): the smithy of rubble stone under brown tiles in the north-east (bo_foundry.smithy), its door
to the road; in the north-west the hearth, embers glowing on it, a goatskin bellows by it; in the middle the stake
anvil on its block, a helmet being beaten over it, the hammer striking (group 1 of the work loop); west of it the
bronze brought in, three ox-hide ingots a load (slot 0, 1-3); south-west the finished armour waiting for the cart, a
Corinthian helmet and a shield a load (slot 1, 1-4); east of the path a stone trough of water to quench in; the
story west of the path.
"""
import math
import random

import bo_detail as D
import bo_foundry as FO
import bo_growers as GR
import bo_market as M
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

HEARTH = (0.35, 0.45, 1.3, 1.15)  # x0, y0, x1, y1
HEARTH_H = 0.7
ANVIL = (1.9, 2.3)
STOCK = ((0.45, 2.5), (0.85, 2.5), (1.25, 2.5))  # a stack of ingots a load
OUT = ((0.6, 3.15), (1.25, 3.15), (0.6, 3.7), (1.25, 3.7))  # a helmet and a shield a load
TROUGH = (3.35, 2.4, 3.9, 2.85)
PERIOD = 4.0
STORIES = {"panoply": "zbroja na stojaku: pancerz z hełmem na manekinie, tarcza oparta o nogę stojaka",
           "hephaestus": "ołtarzyk Hefajstosa: ołtarz z brązowym młotem i szczypcami",
           "spears": "włócznie: stojak z włóczniami o brązowych grotach i kosz grotów"}


@makes("fire", "hide")
def hearth(b, rng):
    """The hearth: a block of stone at working height, a bed of embers on it, a goatskin bellows by it."""
    x0, y0, x1, y1 = HEARTH
    b.solid("hearth", t(x0), t(y0), 0, t(x1), t(y1), t(HEARTH_H))
    b.cbox(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(HEARTH_H), t(0.02), "stone", stage=0.4, tint=0.45)
    b.cbox(t(x0 + 0.04), t(y0 + 0.04), t(HEARTH_H), t(x1 - x0 - 0.08), t(0.06), t(0.08), t(0.01), "stone", stage=0.42,
           tint=0.5)  # its back's low wall
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2 + 0.05
    b.lathe(t(cx), t(cy), t(HEARTH_H), [(t(0.28), 0), (t(0.22), t(0.05)), (t(0.0), t(0.08))], "embers",
            sides=16 if b.detail else 6, stage=0.95, tint=0.7, shape=lambda a: 1.0 + 0.06 * math.sin(5 * a))
    M._helmet(b, cx + 0.1, cy - 0.02, HEARTH_H + 0.03, 0.75, axis=(0.9, 0.0, 0.45))  # a shell annealed in the embers
    b.prop("bellows", t(x1 + 0.02), t(cy - 0.18), 0, t(x1 + 0.38), t(cy + 0.18), t(0.34))
    b.lathe(t(x1 + 0.2), t(cy), 0, [(t(0.15), 0), (t(0.17), t(0.08)), (t(0.15), t(0.2)), (t(0.12), t(0.24))], "hide",
            sides=14 if b.detail else 6, stage=0.9, tint=0.45, shape=lambda a: 1.0 + 0.05 * math.sin(4 * a))
    b.lathe(t(x1 + 0.2), t(cy), t(0.24), [(t(0.1), 0), (t(0.1), t(0.03)), (t(0.0), t(0.03))], "wood",
            sides=12 if b.detail else 5, stage=0.92, tint=0.5)


def anvil(b, rng):
    """The stake anvil: a block of oak, an iron stake out of it, a helmet's shell upside down over the stake being
    beaten; the hammer over it (group 1)."""
    ax, ay = ANVIL
    b.prop("anvil", t(ax - 0.2), t(ay - 0.2), 0, t(ax + 0.2), t(ay + 0.2), t(0.86))
    b.log((t(ax), t(ay), 0), (t(ax), t(ay), t(0.5)), t(0.17), sides=16 if b.detail else 6, stage=0.6, tint=0.45)
    b.lathe(t(ax), t(ay), t(0.5), [(t(0.025), 0), (t(0.02), t(0.12)), (t(0.045), t(0.16)), (t(0.0), t(0.18))], "iron",
            sides=10 if b.detail else 4, stage=0.9, tint=0.4)  # the stake, a mushroom head
    K.revolve(b, (ax, ay, 0.86), (0.0, 0.0, -1.0), [(0.11, 0.0), (0.12, 0.08), (0.08, 0.16), (0.01, 0.2)], "bronze",
              sides=16 if b.detail else 6, stage=0.95, tint=0.55)  # the helmet's shell, crown down on the stake
    b.prop("hammer", t(ax - 0.06), t(ay - 0.05), t(0.86), t(ax + 0.42), t(ay + 0.05), t(1.02))
    b.loop = 1 if b.detail else None
    hz = 0.9
    b.lathe(t(ax + 0.08), t(ay), t(hz - 0.04), [(t(0.0), 0), (t(0.03), t(0.01)), (t(0.032), t(0.05)), (t(0.03), t(0.07)),
                                               (t(0.0), t(0.08))], "iron", sides=10 if b.detail else 5, stage=0.95,
            tint=0.45)
    b.log((t(ax + 0.11), t(ay), t(hz)), (t(ax + 0.38), t(ay), t(hz + 0.04)), t(0.012), sides=6, stage=0.95)
    b.loop = None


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
    """East of the path: a stone trough of water to quench the hot metal in."""
    x0, y0, x1, y1 = TROUGH
    b.solid("trough", t(x0), t(y0), 0, t(x1), t(y1), t(0.42))
    w = 0.07  # a hollowed block: a floor, four sides, the water a hand under the rim
    b.cbox(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(0.14), t(0.015), "stone", stage=0.4, tint=0.5)
    for sx, sy, sw, sd in ((x0, y0, x1 - x0, w), (x0, y1 - w, x1 - x0, w), (x0, y0 + w, w, y1 - y0 - 2 * w),
                           (x1 - w, y0 + w, w, y1 - y0 - 2 * w)):
        b.cbox(t(sx), t(sy), t(0.14), t(sw), t(sd), t(0.28), t(0.012), "stone", stage=0.42, tint=0.5)
    b.box(t(x0 + w), t(y0 + w), t(0.14), t(x1 - x0 - 2 * w), t(y1 - y0 - 2 * w), t(0.2), "water", stage=0.95)


@makes("cloth", "hide")
def story(b, rng, name):
    """West of the path, south of the anvil (x 1.6-2.5, y 2.7-3.95)."""
    if name == "panoply":  # the panoply on a stand: a cuirass and a helmet on a dummy, a shield at its foot
        dx, dy = 2.05, 3.35
        b.prop("dummy", t(dx - 0.42), t(dy - 0.2), 0, t(dx + 0.42), t(dy + 0.2), t(2.1))
        b.box(t(dx - 0.25), t(dy - 0.04), 0, t(0.5), t(0.08), t(0.06), "dark_wood", stage=0.95)
        b.box(t(dx - 0.04), t(dy - 0.2), 0, t(0.08), t(0.4), t(0.06), "dark_wood", stage=0.95)
        b.box(t(dx - 0.03), t(dy - 0.03), 0, t(0.06), t(0.06), t(1.55), "dark_wood", stage=0.95)
        b.box(t(dx - 0.13), t(dy - 0.025), t(1.28), t(0.26), t(0.05), t(0.05), "dark_wood", stage=0.95)
        M._cuirass(b, dx, dy, 0.84, 0.55)
        M._helmet(b, dx, dy, 1.38, 0.5, crest="scarlet_cloth")
    elif name == "hephaestus":  # an altar, a bronze hammer and tongs laid on it
        GR._altar(b, 1.85, 3.2)
        b.prop("hammer and tongs", t(1.87), t(3.22), t(0.78), t(2.33), t(3.54), t(0.84))
        b.lathe(t(1.97), t(3.3), t(0.78), [(t(0.0), 0), (t(0.035), t(0.0)), (t(0.035), t(0.05)), (t(0.0), t(0.05))],
                "bronze", sides=10 if b.detail else 5, stage=0.94, tint=0.55)
        b.box(t(2.0), t(3.29), t(0.79), t(0.3), t(0.02), t(0.02), "wood", stage=0.94, tint=0.5)
        for oy in (3.44, 3.47):
            b.box(t(1.93), t(oy), t(0.78), t(0.36), t(0.012), t(0.014), "bronze", stage=0.95, tint=0.45)
    else:  # spears: a rack of spears with bronze heads, a basket of spearheads by it
        b.prop("spear rack", t(1.7), t(3.15), 0, t(2.45), t(3.45), t(2.3))
        for xx in (1.75, 2.4):
            b.box(t(xx - 0.03), t(3.27), 0, t(0.06), t(0.06), t(1.2), "dark_wood", stage=0.9, tint=0.45)
        b.box(t(1.72), t(3.27), t(1.1), t(0.71), t(0.06), t(0.05), "dark_wood", stage=0.9, tint=0.5)
        for k in range(6):
            sx = 1.82 + k * 0.1
            b.log((t(sx), t(3.25), 0), (t(sx + 0.02), t(3.33), t(2.05)), t(0.014), sides=6 if b.detail else 3, stage=0.92,
                  tint=0.55)
            b.lathe(t(sx + 0.02), t(3.33), t(2.05), [(t(0.016), 0), (t(0.026), t(0.07)), (t(0.0), t(0.2))], "bronze",
                    sides=8 if b.detail else 3, stage=0.93, tint=0.5)
        with b.making("reed"):
            b.prop("spearhead basket", t(1.75), t(3.55), 0, t(2.15), t(3.95), t(0.3))
            b.lathe(t(1.95), t(3.75), 0, [(t(0.14), 0), (t(0.18), t(0.22)), (t(0.16), t(0.22)), (t(0.14), t(0.04))],
                    "thatch", sides=14 if b.detail else 6, stage=0.95, tint=0.45)
            b.lathe(t(1.95), t(3.75), t(0.04), [(t(0.14), 0), (t(0.15), t(0.17)), (t(0.0), t(0.2))], "bronze",
                    sides=12 if b.detail else 5, stage=0.96, tint=0.4)


def build(b, rng, story_name, wall):
    FO.smithy(b, rng, wall)
    hearth(b, rng)
    anvil(b, rng)
    stock(b, rng)
    armour(b, rng)
    trough(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 10)
    b.scaffold(height=t(3.0))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    ax, ay = ANVIL
    pivot = Vector((t(ax + 0.38), -t(ay), t(0.92)))

    def pose(time):
        tt = time % 0.5  # eight light blows a loop, beating the bronze out
        a = math.radians(32) * ((tt / 0.38) if tt < 0.38 else (1.0 - (tt - 0.38) / 0.06) if tt < 0.44 else 0.0)
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(max(0.0, a), 4, "Y") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("anvil", "hammer")
