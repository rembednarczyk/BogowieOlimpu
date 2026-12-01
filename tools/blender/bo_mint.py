"""The mint (Z:53; docs/gameplay/05-przemysl-praca.md; docs/STYL-BUDOWLI.md ch. 38).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the mint 2x2 by a road,
15 workers, a risk of collapse, no fire, a poor neighbour; three miners dig silver ore at the rocks within reach,
one miner a rock, and bring 25 units a trip; the mint holds up to 300 units and strikes 200 into 100 drachmas in
24 days at full staff, straight to the treasury (core/extraction.cpp advance_extraction): no good waits for a cart;
Hades sanctifies it.
Pattern (S-008, eZeus buildings/emint.cpp and eresourcecollectbuilding.cpp, analysis only): one image of the mint,
the raw silver counted in it, a work overlay. The ancient mint (common knowledge: Athens' owls): silver melted and
cast into blank flans, each flan laid hot on the lower die set in an anvil, the upper die held over it as a punch
and struck with a hammer; the coins weighed on a balance; Athena's owl on the coin.

The mint (4 x 4 m): a small hall of blue-grey stone under brown tiles (a workshop, R-018) with a portico of four
Doric columns to the south, the camera's side, a painted key on its architrave; under the portico the striking
anvil, its punch and the hammer striking it (group 1 of the work loop), the brazier with the crucible of silver,
and the table with the flans and the struck coins while the mint holds silver enough for a striking (slot 1, 200
units); in front, west of the path, the silver ore the miners brought, a basket a 75 units (slot 0, 1-4); the story
south-east.
"""
import math
import random

import bo_detail as D
import bo_foundry as FO
import bo_growers as GR
import bo_sculpt as K
import bo_tools as TL
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

BASE = 0.3  # the hall's and the portico's floor
HALL = (0.35, 0.35, 3.3, 1.0)  # the hall's walls (m): x, y, w, d
WALL_H = 1.95
DOOR = (1.3, 0.7, 1.65)  # from its front's west end: x 1.65-2.35 m
COLS_Y = 2.1
COLS_X = (0.55, 1.45, 2.55, 3.45)  # four columns, the middle bay before the door
PORTICO = (1.35, 2.3)  # the portico's floor: from the hall's south face to its front
ANVIL = (2.75, 3.45)  # in the yard east of the path, near the camera, nothing between it and the camera
BRAZIER = (2.75, 2.85)  # behind it
TABLE = (3.0, 1.66)
ORE = ((0.6, 2.95), (1.2, 2.95), (0.6, 3.55), (1.2, 3.55))  # a basket of silver ore each, 75 units
PATH = (1.7, 2.3)
PERIOD = 4.0
STORIES = {"owl": "sowa: brązowa sowa na kamiennym słupie, znak bitych tu monet",
           "scales": "waga: stół z wagą szalkową, odważniki i stos monet do zważenia",
           "hades": "ołtarzyk Hadesa: ołtarz z dwuzębem i kluczem, cyprys w donicy"}


def hall(b, rng, room):
    """The hall, its portico of four columns and the one roof over both."""
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=0.34, part="stone_cool", block=(0.45, 0.26),
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("e", "mid", 0.3, 1.1, 0.3), ("w", "mid", 0.3, 1.1, 0.3)])
    top = BASE + WALL_H
    p0, p1 = PORTICO
    b.solid("portico floor", t(x - 0.05), t(p0), 0, t(x + w + 0.05), t(p1), t(BASE), block="portico")
    b.cbox(t(x - 0.05), t(p0), 0, t(w + 0.1), t(p1 - p0), t(BASE), t(0.02), "stone", stage=0.05, tint=0.55)
    b.solid("steps", t(PATH[0] - 0.05), t(p1), 0, t(PATH[1] + 0.05), t(p1 + 0.2), t(0.15), block="portico")
    b.cbox(t(PATH[0] - 0.05), t(p1), 0, t(PATH[1] - PATH[0] + 0.1), t(0.2), t(0.15), t(0.015), "stone", stage=0.06,
           tint=0.45)
    arch_z = top - 0.16
    for cx in COLS_X:
        D.doric_column(b, cx, COLS_Y, BASE, arch_z - BASE, radius=0.11, stage=0.45, group="portico")
    b.solid("architrave", t(x), t(COLS_Y - 0.17), t(arch_z), t(x + w), t(COLS_Y + 0.17), t(top), block="portico")
    b.cbox(t(x), t(COLS_Y - 0.17), t(arch_z), t(w), t(0.34), t(0.16), t(0.015), "stone", stage=0.5, tint=0.5)
    for rx in (x, x + w - 0.3):
        b.solid("architrave return", t(rx), t(y + d), t(arch_z), t(rx + 0.3), t(COLS_Y - 0.17), t(top), block="portico")
        b.cbox(t(rx), t(y + d), t(arch_z), t(0.3), t(COLS_Y - 0.17 - y - d), t(0.16), t(0.015), "stone", stage=0.5)
    if b.detail:  # a painted key along the architrave's south face (ch. 2 point 3)
        D.meander(b, x + 0.1, COLS_Y + 0.175, w - 0.2, arch_z + 0.02, along_x=True, outward=1, unit=0.06,
                  part="ochre", stage=0.52)
    D.tiled_roof(b, x, y, w, COLS_Y + 0.17 - y, top, 0.5 * D.ROOF_STEEP, rng, along_x=True, overhang=0.2, antefix=True,
                 tiles="roof_brown", gable="stone_cool")
    # The path from the steps to the road.
    b.solid("path", t(PATH[0]), t(p1 + 0.2), 0, t(PATH[1]), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = p1 + 0.22
    while yy < 3.75:
        for cx in (PATH[0] + g.uniform(0.02, 0.05), PATH[0] + 0.3 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.26, 0.28)), t(0.38), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.45


@makes("fire")
def striking(b, rng):
    """In the yard east of the path: the anvil (a stone block, the lower die of bronze set in its top, a flan on it), the punch
    held upright on the flan, the hammer over it striking (group 1); west of it the brazier with the crucible of
    melted silver on its embers east of it; under the portico the table with the flans and the struck coins while
    there is silver enough for a striking (slot 1)."""
    ax, ay = ANVIL
    z0 = 0.0
    b.prop("anvil", t(ax - 0.2), t(ay - 0.18), t(z0), t(ax + 0.2), t(ay + 0.18), t(z0 + 0.62))
    b.cbox(t(ax - 0.16), t(ay - 0.14), t(z0), t(0.32), t(0.28), t(0.5), t(0.02), "stone", stage=0.5, tint=0.45)
    b.lathe(t(ax), t(ay), t(z0 + 0.5), [(t(0.05), 0), (t(0.05), t(0.04)), (t(0.0), t(0.04))], "bronze", sides=12 if b.detail else 5,
            stage=0.9, tint=0.45)  # the lower die
    b.lathe(t(ax), t(ay), t(z0 + 0.54), [(t(0.022), 0), (t(0.022), t(0.006)), (t(0.0), t(0.006))], "silver",
            sides=10 if b.detail else 4, stage=0.95, tint=0.6)  # a flan on it
    b.lathe(t(ax), t(ay), t(z0 + 0.546), [(t(0.018), 0), (t(0.02), t(0.06)), (t(0.012), t(0.075)), (t(0.0), t(0.075))],
            "iron", sides=8 if b.detail else 4, stage=0.95, tint=0.5)  # the punch, the upper die
    b.loop = 1 if b.detail else None  # the hammer: a heavy head on a haft, raised over the punch
    hz = z0 + 0.7
    TL.smith_hammer(b, (ax + 0.02, ay, hz - 0.05), (0, 0, -1), (1, 0, 0), haft_len=0.34)  # its end at the loop's axis
    b.loop = None
    # The brazier: a clay bowl on three stones, embers in it, the crucible of silver on them.
    bx, by = BRAZIER
    b.prop("brazier", t(bx - 0.17), t(by - 0.17), t(z0), t(bx + 0.17), t(by + 0.17), t(z0 + 0.42))
    b.lathe(t(bx), t(by), t(z0), [(t(0.1), 0), (t(0.15), t(0.18)), (t(0.16), t(0.24)), (t(0.14), t(0.24)), (t(0.1), t(0.06))],
            "roof_tile", sides=14 if b.detail else 6, stage=0.6, tint=0.4)
    b.lathe(t(bx), t(by), t(z0 + 0.06), [(t(0.13), 0), (t(0.1), t(0.14)), (t(0.0), t(0.16))], "embers",
            sides=12 if b.detail else 6, stage=0.95, tint=0.7)
    b.lathe(t(bx), t(by), t(z0 + 0.2), [(t(0.04), 0), (t(0.065), t(0.07)), (t(0.07), t(0.12)), (t(0.055), t(0.12)),
                                        (t(0.055), t(0.11))], "roof_tile", sides=12 if b.detail else 5, stage=0.9,
            tint=0.25, top="molten_bronze")  # the crucible, the melt glowing in it (shown at work)
    # The table, the flans and coins on it while the mint holds silver enough to strike (slot 1).
    tx, ty = TABLE
    z0 = BASE
    b.prop("coin table", t(tx - 0.3), t(ty - 0.2), t(z0), t(tx + 0.3), t(ty + 0.2), t(z0 + 0.68))
    for lx in (tx - 0.25, tx + 0.25):
        for ly in (ty - 0.15, ty + 0.15):
            b.box(t(lx - 0.025), t(ly - 0.025), t(z0), t(0.05), t(0.05), t(0.58), "wood", stage=0.6, tint=0.45)
    b.cbox(t(tx - 0.3), t(ty - 0.2), t(z0 + 0.58), t(0.6), t(0.4), t(0.05), t(0.008), "wood", stage=0.62, tint=0.55)
    b.store = (1, __import__("bo_goods").code("bronze"), 1)  # (the slot's code only marks it held: silver has none)
    g = random.Random(b.name.replace("_lod1", "") + " coins")
    for k in range(5):  # stacks of coins
        cx, cy = tx - 0.18 + k * 0.08, ty + g.uniform(-0.1, 0.1)
        n = g.randint(2, 6)
        b.lathe(t(cx), t(cy), t(z0 + 0.63), [(t(0.022), 0), (t(0.022), t(0.004 * n)), (t(0.0), t(0.004 * n))], "silver",
                sides=10 if b.detail else 4, stage=0.97, tint=g.uniform(0.5, 0.8))
    b.lathe(t(tx + 0.17), t(ty + 0.05), t(z0 + 0.63), [(t(0.07), 0), (t(0.09), t(0.03)), (t(0.0), t(0.035))], "silver",
            sides=12 if b.detail else 5, stage=0.97, tint=0.45)  # a heap of blank flans
    b.store = None


def silver_lump(b, x, y, z, s, g, out):
    """A lump of silver ore: dark lead-grey rock, angular and flattish, a bright facet of metal on it."""
    k1, k2, k3 = g.uniform(0, 6.3), g.uniform(0, 6.3), g.uniform(0.15, 0.3)
    flat = g.uniform(0.55, 0.75)
    hz = s * 0.5 * flat
    cz = z + hz * (1.0 + k3) + 0.002 if z <= 0.001 else z + hz * 0.9

    def rfn(u, v, w):
        return s * 0.5 * (1.0 + k3 * math.sin(3 * u + k1) * math.cos(2 * w + k2)) / math.sqrt(u * u + (v / flat) ** 2 + w * w)
    K.blob(b, (x, y, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0), rfn, "silver_ore", rings=3, segs=5, tint=g.uniform(0.25, 0.85))
    if b.detail and g.random() < 0.6:  # a glint of metal on its top
        a = g.uniform(0, math.pi)
        b.obox((t(x), t(y), t(cz + hz * 0.85)), (t(s * 0.12 * math.cos(a)), t(s * 0.12 * math.sin(a)), 0),
               (t(-s * 0.08 * math.sin(a)), t(s * 0.08 * math.cos(a)), 0), (0, 0, t(0.003)), "silver", stage=0.96,
               tint=0.8)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("reed")
def ore(b, rng):
    """West of the path: the silver ore the miners brought, a reed basket of it heaped at its slope for each 75
    units the mint holds (slot 0, 1-4; core/extraction.cpp, up to 300)."""
    code = __import__("bo_goods").code("bronze")
    for k, (cx, cy) in enumerate(ORE):
        b.store = (0, code, k + 1)
        b.prop("silver basket %d" % k, t(cx - 0.24), t(cy - 0.24), 0, t(cx + 0.24), t(cy + 0.24), t(0.4))
        b.lathe(t(cx), t(cy), 0, [(t(0.16), 0), (t(0.2), t(0.2)), (t(0.215), t(0.24)), (t(0.19), t(0.24)),
                                  (t(0.16), t(0.05))], "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.45)
        b.lathe(t(cx), t(cy), t(0.05), [(t(0.165), 0), (t(0.19), t(0.15)), (t(0.0), t(0.15 if b.detail else 0.27))],
                "silver_ore", sides=12 if b.detail else 6, stage=0.96, tint=0.3)
        if b.detail:
            FO.heap(b, cx, cy, 0.19, 0.13, 0.19, 30, (0.045, 0.08), silver_lump, "silver %d" % k, core=0.3, walled=True)
        else:
            b.lathe(t(cx), t(cy), t(0.2), [(t(0.19), 0), (t(0.1), t(0.06)), (t(0.0), t(0.08))], "silver_ore", sides=6,
                    stage=0.96, tint=0.5)
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """The strip along the east edge, east of the anvil (x 3.25-3.95, y 2.55-3.95)."""
    if name == "owl":  # Athena's owl in bronze on a stone pillar: the coin's own sign
        b.solid("owl pillar", t(3.45), t(2.75), 0, t(3.8), t(3.1), t(1.0))
        b.cbox(t(3.45), t(2.75), 0, t(0.35), t(0.35), t(1.0), t(0.02), "stone_cool", stage=0.4, tint=0.5)
        b.prop("owl", t(3.47), t(2.77), t(1.0), t(3.78), t(3.08), t(1.42))
        if b.detail:
            GR.owl(b, 3.625, 2.925, 1.0, s=1.7)
        else:  # far: the owl's shape, a plinth and an upright egg
            b.lathe(t(3.625), t(2.925), t(1.0), [(t(0.12), 0), (t(0.12), t(0.04)), (t(0.1), t(0.12)), (t(0.11), t(0.26)),
                                                 (t(0.07), t(0.38)), (t(0.0), t(0.4))], "bronze", sides=6, stage=0.95, tint=0.5)
    elif name == "scales":  # a table with a balance, its weights and a coin on a pan
        b.prop("scale table", t(3.3), t(2.75), 0, t(3.85), t(3.65), t(1.15))
        for lx in (3.35, 3.8):
            for ly in (2.8, 3.6):
                b.box(t(lx - 0.025), t(ly - 0.025), 0, t(0.05), t(0.05), t(0.62), "wood", stage=0.6, tint=0.45)
        b.cbox(t(3.3), t(2.75), t(0.62), t(0.55), t(0.9), t(0.05), t(0.008), "wood", stage=0.62, tint=0.5)
        bx, by, top = 3.575, 3.2, 0.67
        b.box(t(bx - 0.015), t(by - 0.015), t(top), t(0.03), t(0.03), t(0.4), "bronze", stage=0.9, tint=0.45)  # its post
        b.box(t(bx - 0.01), t(by - 0.25), t(top + 0.38), t(0.02), t(0.5), t(0.02), "bronze", stage=0.9, tint=0.5)  # the beam
        for k, py in enumerate((by - 0.23, by + 0.23)):
            if b.detail:
                for oy in (-0.04, 0.04):  # the cords
                    b.tube_path([(t(bx), t(py), t(top + 0.38)), (t(bx), t(py + oy), t(top + 0.12))], t(0.003), "rope",
                                sides=3, stage=0.92)
            b.lathe(t(bx), t(py), t(top + 0.1), [(t(0.0), 0), (t(0.07), t(0.015)), (t(0.075), t(0.025))], "bronze",
                    sides=12 if b.detail else 5, stage=0.92, tint=0.55)  # the pans
        b.lathe(t(bx), t(by - 0.23), t(top + 0.125), [(t(0.02), 0), (t(0.02), t(0.02)), (t(0.0), t(0.02))], "silver",
                sides=8, stage=0.95)
        for k in range(3):  # weights by it
            b.lathe(t(3.42), t(2.85 + k * 0.07), t(top), [(t(0.02 + 0.006 * k), 0), (t(0.018 + 0.006 * k), t(0.03 + 0.01 * k)),
                                                        (t(0.0), t(0.03 + 0.01 * k))], "bronze", sides=8, stage=0.95)
    else:  # hades: an altar, a bident and a key laid on it, a cypress in a pot by it
        GR._altar(b, 3.35, 2.75)
        b.prop("bident and key", t(3.37), t(2.78), t(0.78), t(3.83), t(3.09), t(0.82))
        b.box(t(3.4), t(2.88), t(0.78), t(0.4), t(0.015), t(0.015), "iron", stage=0.95, tint=0.3)
        for oy in (-0.03, 0.03):
            b.box(t(3.75), t(2.885 + oy), t(0.78), t(0.08), t(0.012), t(0.012), "iron", stage=0.95, tint=0.3)
        b.box(t(3.45), t(3.0), t(0.78), t(0.16), t(0.02), t(0.012), "bronze", stage=0.95, tint=0.4)  # the key
        D.potted_plant(b, 3.65, 3.55, scale=0.5, rng=rng, name="cypress pot")


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def rack(b, rng):
    """The moneyer's tools on a rack under the portico, west of the door: spare dies, tongs, a punch, a file (ch. 43)."""
    TL.tool_rack(b, 1.05, 1.39, BASE, "x", 1, "mint")



def build(b, rng, story_name, room):
    hall(b, rng, room)
    striking(b, rng)
    ore(b, rng)
    rack(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 12)
    b.scaffold(height=t(3.0))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    ax, ay = ANVIL
    pivot = Vector((t(ax + 0.36), -t(ay), t(0.72)))

    def pose(time):
        tt = time % 1.0  # four blows a loop: the hammer rises slowly, falls fast on the punch
        a = math.radians(45) * ((tt / 0.75) if tt < 0.75 else (1.0 - (tt - 0.75) / 0.1) if tt < 0.85 else 0.0)
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(max(0.0, a), 4, "Y") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("anvil",)
