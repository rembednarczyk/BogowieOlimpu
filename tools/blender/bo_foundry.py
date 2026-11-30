"""The foundry (Z:53-54; docs/gameplay/05-przemysl-praca.md; docs/STYL-BUDOWLI.md ch. 37).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the foundry 2x2 by a road,
15 workers, a risk of collapse, no fire; three miners dig copper ore at the rocks within reach, one miner a rock,
and bring 25 units a trip (core/extraction.cpp: a load at every 100 units); the copper is smelted with the tin the
foundry keeps (tin is no good of its own); up to 4 loads of bronze wait (core/logistics.h kExtractionStock) for
the cart, which takes them to an armory or a sculpture studio, a trading post exporting it or a storehouse; Hades
sanctifies it.
Pattern (S-008, eZeus buildings/efoundry.cpp and eresourcecollectbuilding.cpp, analysis only): one image of the
foundry, the raw ore the miners bring counted in it (collected again at 4 or fewer), a work overlay while it has ore,
the bronze waiting by count. The ancient bronze foundry (common knowledge: the Berlin foundry cup, the shaft furnaces
of Greek sanctuaries): a shaft furnace of clay, fed with charcoal and ore from the top, blown through clay nozzles
by bag bellows of goatskin worked by hand or foot; the metal cast in stone moulds; bronze traded as ingots in the
shape of an ox's hide; the smiths under Hephaestus.

The foundry (4 x 4 m): a smithy of rubble stone under brown tiles (a workshop, R-018) in the north-east, its door
south to a path to the road; in the north-west the ore the miners brought, a reed basket of malachite-green lumps a
trip (slot 0, trips 1-3: the units under a load, 25 a trip; gdext fruit_units["bronze"]); in the middle the shaft
furnace, embers glowing in its mouth, two goatskin bellows west of it blowing into it by turns (groups 1 and 2 of
the work loop); south-west the bronze waiting for the cart, ox-hide ingots two and two crosswise a load (slot 1,
loads 1-4; gdext output_loads); east of the path the charcoal heap; the story south of the furnace.
"""
import math
import random

import bo_detail as D
import bo_growers as GR
import bo_sculpt as K
from bo_detail import t
from bo_asset import STILL, makes  # noqa: E402  (B-036: where a material of a thing may be used)

WALL_Z, WALL_H = 0.3, 1.95
SMITHY = (2.05, 0.35, 1.7, 1.5)  # the smithy's walls (m): x, y, w, d
DOOR = (0.45, 0.8, 1.75)  # from its front's west end: x 2.5-3.3 m
PATH = (2.55, 3.25)  # the path from the door to the road
ORE = ((0.6, 0.85), (1.15, 1.0), (1.7, 0.8))  # the ore baskets, a trip each
FURNACE = (1.7, 2.35)  # the shaft furnace's centre
FURNACE_H = 1.15
BELLOWS = ((0.85, 2.12), (0.85, 2.6))  # the two bellows' centres
BAG_R, BAG_H = 0.17, 0.24
STOCK = (0.3, 2.95)  # the bronze: its north-west corner (2 x 2 loads of 0.55 m)
PERIOD = 4.0
STORIES = {"tripod": "trójnóg: brązowy trójnóg z kotłem na kamiennym cokole, wotum na pokaz",
           "moulds": "formy: kamienne formy na sztaby i siekiery na ławie, tygiel i szczypce",
           "hephaestus": "ołtarzyk Hefajstosa: ołtarz z brązowym młotem i szczypcami, kowadełko u stóp"}


def smithy(b, rng, wall):
    """The smithy in the north-east: rubble stone under brown tiles, its door south to the path."""
    x, y, w, d = SMITHY
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="stone", block=(0.42, 0.26),
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("e", "mid", 0.4, 1.1, 0.35)])
    D.tiled_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.7 * D.ROOF_STEEP, rng, along_x=True, overhang=0.25,
                 tiles="roof_brown", gable="mortar")
    dx0, dx1 = PATH
    b.solid("path", t(dx0), t(y + d + 0.05), 0, t(dx1), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.75:
        for cx in (dx0 + g.uniform(0.02, 0.06), dx0 + 0.36 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.3, 0.33)), t(0.38), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.45


@makes("reed")
def ore(b, rng):
    """The ore the miners brought: a reed basket heaped with malachite-green lumps a trip (slot 0, trips 1-3)."""
    code = __import__("bo_goods").code("bronze")
    g = random.Random(b.name.replace("_lod1", "") + " ore")
    for k, (cx, cy) in enumerate(ORE):
        b.store = (0, code, k + 1)
        b.prop("ore basket %d" % k, t(cx - 0.24), t(cy - 0.24), 0, t(cx + 0.24), t(cy + 0.24), t(0.4))
        b.lathe(t(cx), t(cy), 0, [(t(0.16), 0), (t(0.2), t(0.2)), (t(0.215), t(0.24)), (t(0.19), t(0.24)),
                                  (t(0.16), t(0.05))], "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.45)
        b.lathe(t(cx), t(cy), t(0.2), [(t(0.19), 0), (t(0.14), t(0.07)), (t(0.0), t(0.1))], "copper_ore",
                sides=14 if b.detail else 6, stage=0.97, tint=0.4, shape=lambda a: 1.0 + 0.06 * math.sin(5 * a))
        for i in range(9 if b.detail else 0):  # lumps on the heap
            a, r = g.uniform(0, 2 * math.pi), 0.15 * math.sqrt(g.random())
            z = 0.2 + 0.1 * (1 - (r / 0.19) ** 2)
            s = g.uniform(0.03, 0.05)
            b.obox((t(cx + r * math.cos(a)), t(cy + r * math.sin(a)), t(z)), (t(s), 0, 0), (0, t(s * 0.8), 0),
                   (0, 0, t(s * 0.6)), "copper_ore", stage=0.97, tint=g.uniform(0.25, 0.75))
    b.store = None


@makes("fire", "hide")
def furnace(b, rng):
    """The shaft furnace of clay, embers glowing in its mouth; the two goatskin bellows west of it, each a bag under
    a wooden lid with a clay nozzle into the furnace's foot (groups 1 and 2: blowing by turns)."""
    fx, fy = FURNACE
    b.prop("furnace", t(0.6), t(1.9), 0, t(fx + 0.42), t(2.8), t(FURNACE_H + 0.02))
    b.lathe(t(fx), t(fy), 0, [(t(0.4), 0), (t(0.41), t(0.2)), (t(0.36), t(0.6)), (t(0.27), t(0.95)),
                              (t(0.21), t(FURNACE_H)), (t(0.15), t(FURNACE_H)), (t(0.15), t(FURNACE_H - 0.06))],
            "mudbrick", sides=20 if b.detail else 8, stage=0.5, tint=0.55,
            shape=lambda a: 1.0 + 0.02 * math.sin(3 * a))
    b.lathe(t(fx), t(fy), t(FURNACE_H - 0.06), [(t(0.15), 0), (t(0.08), t(0.025)), (t(0.0), t(0.03))], "embers",
            sides=14 if b.detail else 6, stage=0.95, tint=0.7)  # the charcoal glowing in its mouth
    for k, (bx, by) in enumerate(BELLOWS):
        # The nozzle: a clay pipe from the bag's side low into the furnace's foot.
        b.tube_path([(t(bx + BAG_R - 0.02), t(by), t(0.1)), (t(fx - 0.25), t(fy + (by - fy) * 0.35), t(0.14)),
                     (t(fx - 0.36), t(fy + (by - fy) * 0.2), t(0.16))], t(0.035), "roof_tile",
                    sides=8 if b.detail else 4, stage=0.6, tint=0.45)
        b.loop = (k + 1) if b.detail else None
        b.lathe(t(bx), t(by), 0, [(t(BAG_R * 0.9), 0), (t(BAG_R), t(BAG_H * 0.35)), (t(BAG_R * 0.92), t(BAG_H * 0.8)),
                                  (t(BAG_R * 0.75), t(BAG_H))], "hide", sides=14 if b.detail else 6, stage=0.9,
                tint=0.45, shape=lambda a: 1.0 + 0.05 * math.sin(4 * a))
        b.lathe(t(bx), t(by), t(BAG_H), [(t(BAG_R * 0.8), 0), (t(BAG_R * 0.8), t(0.03)), (t(0.0), t(0.03))], "wood",
                sides=14 if b.detail else 6, stage=0.92, tint=0.5)  # the lid the smith presses down
        b.loop = None


def ingot(b, cx, cy, z, along_x, tint):
    """An ox-hide ingot of bronze: a thick slab, its four sides drawn in so its corners stand out like the legs of
    a hide (one piece: the outline as a polygon, top, bottom and sides)."""
    hx, hy = (0.19, 0.12) if along_x else (0.12, 0.19)
    th, cave = 0.05, 0.035
    n = 5 if b.detail else 2
    corners = [(-hx, -hy), (hx, -hy), (hx, hy), (-hx, hy)]
    ring = []
    for k in range(4):
        (ax, ay), (ex, ey) = corners[k], corners[(k + 1) % 4]
        mx, my = (ax + ex) / 2, (ay + ey) / 2  # the side drawn in towards the middle
        for i in range(n):
            u = i / n
            d = cave * math.sin(math.pi * u)
            px, py = ax + (ex - ax) * u, ay + (ey - ay) * u
            ring.append((px - d * (1 if mx > 0 else -1 if mx < 0 else 0), py - d * (1 if my > 0 else -1 if my < 0 else 0)))
    # One closed body (shared corners), so the export's normal pass turns every face out (Builder.finish_mesh).
    top = [b.bm.verts.new((t(cx + px), -t(cy + py), t(z + th))) for px, py in ring]
    bot = [b.bm.verts.new((t(cx + px), -t(cy + py), t(z))) for px, py in ring]
    faces = [b.bm.faces.new(top), b.bm.faces.new(list(reversed(bot)))]
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        faces.append(b.bm.faces.new([bot[i], bot[j], top[j], top[i]]))
    b._tag(faces, "bronze", 0.97, False, False, STILL, (0, 0), tint)


def stock(b, rng):
    """The bronze waiting for the cart: a load three ingots stacked crosswise, two by two (slot 1, loads 1-4)."""
    x0, y0 = STOCK
    code = __import__("bo_goods").code("bronze")
    g = random.Random(b.name.replace("_lod1", "") + " stock")
    for k in range(4):
        cx, cy = x0 + 0.27 + (k % 2) * 0.55, y0 + 0.25 + (k // 2) * 0.5
        b.store = (1, code, k + 1)
        b.prop("bronze load %d" % k, t(cx - 0.21), t(cy - 0.21), 0, t(cx + 0.21), t(cy + 0.21), t(0.15))
        for layer in range(3):  # three ingots stacked crosswise
            ingot(b, cx, cy, layer * 0.05, layer % 2 == 0, g.uniform(0.25, 0.5))
    b.store = None


def charcoal(b, rng):
    """East of the path: the charcoal heaped for the furnace, a basket of it by the heap."""
    b.prop("charcoal", t(3.35), t(2.0), 0, t(3.95), t(3.0), t(0.45))
    b.lathe(t(3.65), t(2.5), 0, [(t(0.3), 0), (t(0.22), t(0.2)), (t(0.1), t(0.36)), (t(0.0), t(0.4))], "charcoal",
            sides=16 if b.detail else 6, stage=0.95, tint=0.5, shape=lambda a: 1.0 + 0.08 * math.sin(3 * a + 1.0))
    g = random.Random(b.name.replace("_lod1", "") + " charcoal")
    for i in range(10 if b.detail else 0):  # lumps rolled off the heap
        a = g.uniform(0, 2 * math.pi)
        r = g.uniform(0.27, 0.31)
        s = g.uniform(0.025, 0.045)
        b.obox((t(3.65 + r * math.cos(a)), t(2.5 + r * math.sin(a)), t(s * 0.5 + 0.002)), (t(s), 0, 0), (0, t(s * 0.7), 0),
               (0, 0, t(s * 0.5)), "charcoal", stage=0.96, tint=g.uniform(0.3, 0.7))
    with b.making("reed"):
        b.prop("charcoal basket", t(3.42), t(3.15), 0, t(3.9), t(3.63), t(0.34))
        b.lathe(t(3.66), t(3.39), 0, [(t(0.17), 0), (t(0.21), t(0.24)), (t(0.19), t(0.24)), (t(0.16), t(0.05))],
                "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.4)
        b.lathe(t(3.66), t(3.39), t(0.2), [(t(0.19), 0), (t(0.12), t(0.06)), (t(0.0), t(0.08))], "charcoal",
                sides=12 if b.detail else 6, stage=0.96, tint=0.45)


def story(b, rng, name):
    """South of the furnace, between the bronze and the path (x 1.45-2.45, y 2.95-3.95)."""
    if name == "tripod":  # a bronze tripod with its cauldron on a low stone plinth, a votive on show
        b.solid("plinth", t(1.6), t(3.15), 0, t(2.3), t(3.85), t(0.18))
        b.cbox(t(1.6), t(3.15), 0, t(0.7), t(0.7), t(0.18), t(0.02), "stone", stage=0.5, tint=0.5)
        cx, cy, top = 1.95, 3.5, 0.18
        b.prop("tripod", t(cx - 0.3), t(cy - 0.3), t(top), t(cx + 0.3), t(cy + 0.3), t(top + 1.0))
        for k in range(3):  # the legs, splayed, on lion's paws
            a = 2 * math.pi * k / 3 + 0.5
            fx, fy = cx + 0.27 * math.cos(a), cy + 0.27 * math.sin(a)
            hx, hy = cx + 0.2 * math.cos(a), cy + 0.2 * math.sin(a)
            b.tube_path([(t(fx), t(fy), t(top + 0.02)), (t(hx), t(hy), t(top + 0.68))], t(0.018), "bronze",
                        sides=6 if b.detail else 4, stage=0.93, tint=0.5)
            b.lathe(t(fx), t(fy), t(top), [(t(0.035), 0), (t(0.03), t(0.03)), (t(0.0), t(0.035))], "bronze",
                    sides=8 if b.detail else 4, stage=0.93, tint=0.4)
        b.lathe(t(cx), t(cy), t(top + 0.5), [(t(0.0), 0), (t(0.12), t(0.03)), (t(0.21), t(0.12)), (t(0.23), t(0.24)),
                                             (t(0.235), t(0.26))], "bronze", sides=20 if b.detail else 8, stage=0.94,
                tint=0.6)  # the cauldron
        for k in range(2 if b.detail else 0):  # the ring handles standing on its rim
            a0 = math.pi * k + 0.3
            hx, hy = cx + 0.22 * math.cos(a0), cy + 0.22 * math.sin(a0)
            pts = [(hx + 0.06 * math.cos(u) * -math.sin(a0), hy + 0.06 * math.cos(u) * math.cos(a0),
                    top + 0.82 + 0.1 * math.sin(u)) for u in [math.pi * i / 8 for i in range(9)]]
            b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in pts], t(0.012), "bronze", sides=5, stage=0.95,
                        tint=0.55)
    elif name == "moulds":  # stone moulds on a bench, a crucible and tongs
        b.solid("bench", t(1.55), t(3.15), 0, t(2.4), t(3.55), t(0.45))
        b.cbox(t(1.55), t(3.15), 0, t(0.85), t(0.4), t(0.45), t(0.02), "stone", stage=0.5, tint=0.45)
        b.prop("moulds", t(1.6), t(3.2), t(0.45), t(2.35), t(3.5), t(0.55))
        for k, mx in enumerate((1.62, 2.0)):
            b.cbox(t(mx), t(3.2), t(0.45), t(0.32), t(0.28), t(0.08), t(0.01), "stone", stage=0.9, tint=0.6)
            b.cbox(t(mx + 0.06), t(3.25), t(0.53), t(0.2), t(0.18), t(0.005), t(0.0), "bronze", stage=0.95,
                   tint=0.35 + 0.2 * k)  # the metal set in its hollow
        b.prop("crucible", t(1.6), t(3.65), 0, t(1.9), t(3.95), t(0.2))
        b.lathe(t(1.75), t(3.8), 0, [(t(0.08), 0), (t(0.12), t(0.08)), (t(0.12), t(0.16)), (t(0.1), t(0.18)),
                                     (t(0.09), t(0.16)), (t(0.09), t(0.06))], "roof_tile", sides=14 if b.detail else 6,
                stage=0.9, tint=0.3)
        b.prop("tongs", t(1.95), t(3.75), 0, t(2.4), t(3.85), t(0.03))
        for oy in (-0.015, 0.015):
            b.box(t(1.98), t(3.8 + oy - 0.006), 0, t(0.4), t(0.012), t(0.015), "iron", stage=0.95)
    else:  # hephaestus: an altar, a bronze hammer and tongs laid on it, a small anvil at its foot
        GR._altar(b, 1.7, 3.2)
        b.prop("hammer and tongs", t(1.72), t(3.22), t(0.78), t(2.18), t(3.54), t(0.84))
        b.lathe(t(1.82), t(3.3), t(0.78), [(t(0.0), 0), (t(0.035), t(0.0)), (t(0.035), t(0.05)), (t(0.0), t(0.05))],
                "bronze", sides=10 if b.detail else 5, stage=0.94, tint=0.55)
        b.box(t(1.85), t(3.29), t(0.79), t(0.3), t(0.02), t(0.02), "wood", stage=0.94, tint=0.5)  # its haft
        for oy in (3.44, 3.47):
            b.box(t(1.78), t(oy), t(0.78), t(0.36), t(0.012), t(0.014), "bronze", stage=0.95, tint=0.45)
        b.prop("anvil", t(2.27), t(3.6), 0, t(2.45), t(3.9), t(0.32))
        b.cbox(t(2.29), t(3.63), 0, t(0.14), t(0.24), t(0.22), t(0.01), "stone", stage=0.6, tint=0.4)
        b.cbox(t(2.28), t(3.62), t(0.22), t(0.16), t(0.26), t(0.08), t(0.008), "bronze", stage=0.93, tint=0.5)


def build(b, rng, story_name, wall):
    smithy(b, rng, wall)
    ore(b, rng)
    furnace(b, rng)
    stock(b, rng)
    charcoal(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 10)
    b.scaffold(height=t(3.0))
    if not b.detail:
        return
    from mathutils import Matrix, Vector

    def press(bx, by, s):  # the bag pressed down about its foot
        base = Vector((t(bx), -t(by), 0.0))
        return Matrix.Translation(base) @ Matrix.Diagonal((1.0, 1.0, s, 1.0)) @ Matrix.Translation(-base)

    def pose(time):
        f = 0.5 - 0.5 * math.cos(4 * math.pi * (time % PERIOD) / PERIOD)  # 0 to 1 and back, eased, twice a loop
        return {1: press(*BELLOWS[0], 1.0 - 0.4 * f), 2: press(*BELLOWS[1], 0.6 + 0.4 * f)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("furnace",)
