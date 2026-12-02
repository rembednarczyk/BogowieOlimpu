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
import bo_tools as TL
from bo_detail import t
from bo_asset import LOOP, STILL, makes  # noqa: E402  (B-036: where a material of a thing may be used)

WALL_Z, WALL_H = 0.3, 1.95
SMITHY = (2.05, 0.35, 1.7, 1.5)  # the smithy's walls (m): x, y, w, d
DOOR = (0.45, 0.8, 1.75)  # from its front's west end: x 2.5-3.3 m
PATH = (2.55, 3.25)  # the path from the door to the road
ORE = ((0.6, 0.85), (1.15, 1.0), (1.7, 0.8))  # the ore baskets, a trip each
FURNACE = (1.2, 2.3)  # the furnace's centre (its box clear of the smithy's eaves)
R0 = 0.58  # its plinth's radius (m)
PLINTH_H = 0.5  # its stone plinth, the hearth inside at this height
DOME_TOP = 1.45  # where the brick dome closes round the chimney
CHIMNEY = (0.17, 2.4)  # the chimney's radius and its top (m)
MOUTH = (0.36, 0.38)  # the fire mouth in the dome's foot, south: its width and height over the hearth
SPOUT_A = 0.35  # the tap hole's direction (radians from east towards the south)
MOULDS = ((2.08, 2.75), (2.37, 2.75))  # the two ingot moulds: the first filled now, the second cast before
# The great bellows west of the furnace, worked by a weighted beam as the olive press's (owner 2026-11-30: "użyj
# miechów z tłoczni"): boards from x BEL_X0 (the back) to BEL_X1 (the hinge and nozzle), on the furnace's line.
BEL_X0, BEL_X1, BEL_Z = 0.1, 0.6, 0.2  # the bottom board's top at BEL_Z
BEL_HALF = (0.17, 0.08)  # its half width at the back and at the hinge
BEL_OPEN, BEL_SHUT = 0.26, 0.1  # the top board's back over the bottom board, open and pressed
BEL_HINGE = 0.04  # the leather's height at the hinge
BEAM_PIVOT = (0.15, 1.5)  # the beam's pivot in its stone post (x, y); it runs south over the bellows' back
BEAM_END_Y = 2.74  # the beam's south end, the weight hung from it
STOCK = (0.25, 2.95)  # the bronze: its north-west corner (2 x 2 loads of 0.55 m)
PERIOD = 4.0
SMOKE_PUFFS = 6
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


def heap(b, cx, cy, r, h, z0, n, size, lump, seed, core=0.5, walled=False):
    """A heap of lumps as it would lie (owner 2026-11-30: "prawdziwa kupa węgla", the ore likewise): a low hidden
    core, then lumps dropped one by one all over it, each coming to rest on the highest of what lies under its foot
    (a height map in 1.5 cm cells) and kept only if it stays within the heap's slope (else it would roll off), so
    the lumps cover the heap from its crown to its foot; `lump(b, x, y, z, s, g, out)` lays one lump of size `s`
    resting at z, `out` the direction down the slope (radians)."""
    g = random.Random(b.name.replace("_lod1", "") + " heap " + seed)
    cell = 0.015
    hm = {}

    def slope(d):
        return z0 + h * max(0.0, 1.0 - d / r)

    def height(i, j):
        x, y = i * cell, j * cell
        return hm.get((i, j), z0 + core * (slope(math.hypot(x - cx, y - cy)) - z0))
    placed = tries = 0
    while placed < n and tries < n * 30:
        tries += 1
        a, d = g.uniform(0, 2 * math.pi), r * math.sqrt(g.random())
        x, y = cx + d * math.cos(a), cy + d * math.sin(a)
        s = g.uniform(*size)
        if walled and d > r - s * 0.45:
            continue  # inside a basket: no lump hangs out over its rim
        half = s * 0.35
        cells = [(i, j) for i in range(int((x - half) / cell), int((x + half) / cell) + 1)
                 for j in range(int((y - half) / cell), int((y + half) / cell) + 1)]
        foot = max(height(i, j) for i, j in cells)
        if foot > slope(d) + s * 0.3:
            continue  # it would roll off the slope
        lump(b, x, y, foot, s, g, a)
        for c in cells:
            hm[c] = max(height(*c), foot + s * 0.32)
        placed += 1
    # Then every bare spot of the core gets a lump (none of it shows between them).
    step = 0.035
    k = int(r / step)
    for i in range(-k, k + 1):
        for j in range(-k, k + 1):
            x, y = cx + i * step + g.uniform(-0.008, 0.008), cy + j * step + g.uniform(-0.008, 0.008)
            d = math.hypot(x - cx, y - cy)
            ci, cj = int(x / cell), int(y / cell)
            s = g.uniform(size[0], (size[0] + size[1]) / 2)
            if d > r * 0.97 or (ci, cj) in hm or (walled and d > r - s * 0.45):
                continue
            half = s * 0.35
            cells = [(a_, b_) for a_ in range(int((x - half) / cell), int((x + half) / cell) + 1)
                     for b_ in range(int((y - half) / cell), int((y + half) / cell) + 1)]
            foot = max(height(*c) for c in cells)
            lump(b, x, y, foot, s, g, math.atan2(y - cy, x - cx))
            for c in cells:
                hm[c] = max(height(*c), foot + s * 0.32)


def charcoal_lump(b, x, y, z, s, g, out):
    """A lump of charcoal: split wood burned black, square-ish and two or three times longer than wide, lying any
    way round but tipped down the slope it lies on; small broken bits among the lumps."""
    yaw = g.uniform(0, math.pi)
    tilt = g.uniform(-0.35, 0.35)
    long_ = g.uniform(0.38, 0.6) if s > 0.045 else g.uniform(0.25, 0.35)
    L, W, H = s * long_, s * g.uniform(0.16, 0.24), s * g.uniform(0.14, 0.2)
    ax = (L * math.cos(yaw) * math.cos(tilt), L * math.sin(yaw) * math.cos(tilt), L * math.sin(tilt))
    ay = (-W * math.sin(yaw), W * math.cos(yaw), 0.0)
    az = (-H * math.cos(yaw) * math.sin(tilt), -H * math.sin(yaw) * math.sin(tilt), H * math.cos(tilt))
    zc = z + abs(ax[2]) + H * math.cos(tilt)
    b.obox((t(x), t(y), t(zc)), tuple(t(c) for c in ax), tuple(t(c) for c in ay), tuple(t(c) for c in az), "charcoal",
           stage=0.96, tint=g.uniform(0.2, 0.9))


def ore_lump(b, x, y, z, s, g, out):
    """A lump of copper ore: broken grey-brown rock (ore_rock), angular and flattish, its top crusted with one to
    three patches of green malachite (copper_ore)."""
    k1, k2, k3 = g.uniform(0, 6.3), g.uniform(0, 6.3), g.uniform(0.15, 0.3)
    flat = g.uniform(0.55, 0.75)
    hz = s * 0.5 * flat
    # on a heap it settles a little into the lumps under it; on the ground its lowest bump rests on the ground
    cz = z + hz * (1.0 + k3) + 0.002 if z <= 0.001 else z + hz * 0.9

    def rfn(u, v, w):
        return s * 0.5 * (1.0 + k3 * math.sin(3 * u + k1) * math.cos(2 * w + k2)) / math.sqrt(u * u + (v / flat) ** 2 + w * w)
    K.blob(b, (x, y, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0), rfn, "ore_rock", rings=3, segs=5, tint=g.uniform(0.2, 0.85))
    for k in range(g.choice((1, 2, 2, 3)) if b.detail else 0):  # the green crusts on its upper faces
        a = g.uniform(0, 2 * math.pi)
        off = s * g.uniform(0.0, 0.25)
        px, py = x + off * math.cos(a), y + off * math.sin(a)
        pr = s * g.uniform(0.25, 0.4)
        K.blob(b, (px, py, cz + hz * 0.82 - off * 0.3), (math.cos(a), math.sin(a), 0), (0, 0, 1), (-math.sin(a), math.cos(a), 0),
               lambda u, v, w, pr=pr: pr / math.sqrt(u * u + (v / 0.35) ** 2 + (w / 0.8) ** 2), "copper_ore", rings=3, segs=6,
               tint=g.uniform(0.3, 0.9))


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("reed")
def ore(b, rng, good="bronze", lump=None):
    """The ore the miners brought: a reed basket heaped with lumps of copper ore, rock crusted green, a trip (slot
    0, trips 1-3). The refinery (ch. 45) the same with its orichalc ore (`good`, `lump`)."""
    lump = lump or ore_lump
    code = __import__("bo_goods").code(good)
    for k, (cx, cy) in enumerate(ORE):
        b.store = (0, code, k + 1)
        b.prop("ore basket %d" % k, t(cx - 0.24), t(cy - 0.24), 0, t(cx + 0.24), t(cy + 0.24), t(0.42))
        b.lathe(t(cx), t(cy), 0, [(t(0.16), 0), (t(0.2), t(0.2)), (t(0.215), t(0.24)), (t(0.19), t(0.24)),
                                  (t(0.16), t(0.05))], "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.45)
        b.lathe(t(cx), t(cy), t(0.05), [(t(0.165), 0), (t(0.19), t(0.15)), (t(0.0), t(0.15 if b.detail else 0.27))],
                "ore_rock", sides=12 if b.detail else 6, stage=0.96, tint=0.3)  # the ore under the lumps
        if b.detail:
            # heaped over the rim at about the angle such broken rock rests at (some 35 degrees), none over the edge
            heap(b, cx, cy, 0.19, 0.13, 0.19, 34, (0.045, 0.085), lump, "ore %d" % k, core=0.3, walled=True)
            g = random.Random(b.name + " spilled %d" % k)
            for i in range(3):  # a few lumps spilled on the ground by it, as they were tipped in
                a = g.uniform(-0.4, 1.9)
                dd = g.uniform(0.27, 0.34)
                lump(b, cx + dd * math.cos(a), cy + dd * math.sin(a), 0.0, g.uniform(0.045, 0.07), g, a)
        else:  # far: the heap's shape in the rock's colour, as the lumps read from afar
            b.lathe(t(cx), t(cy), t(0.2), [(t(0.19), 0), (t(0.1), t(0.06)), (t(0.0), t(0.08))], "ore_rock", sides=6,
                    stage=0.96, tint=0.5)
    b.store = None


@makes("fire", "hide")
def furnace(b, rng):
    """The furnace: a round stone plinth holding the hearth, a brick dome over it closing round a brick chimney;
    the fire mouth in the dome's foot to the south framed by a stone arch, flames over the embers in it (group 3,
    pulsing); flames licking out of the chimney (group 4), sparks (groups 6-11) and smoke (groups 12-17) over it
    while it works; the two goatskin bellows west of it blowing into its foot by turns (groups 1 and 2)."""
    fx, fy = FURNACE
    b.prop("furnace", t(fx - R0 - 0.02), t(fy - R0 - 0.02), 0, t(fx + R0), t(fy + R0 + 0.08), t(CHIMNEY[1] + 0.02))
    mouth_a = math.pi / 2  # south (+y)
    half_mouth = math.asin(MOUTH[0] / 2 / R0) + 0.06
    # The plinth: two courses of stone blocks round a rubble core.
    b.lathe(t(fx), t(fy), 0, [(t(R0 - 0.14), 0), (t(R0 - 0.14), t(PLINTH_H)), (t(0.0), t(PLINTH_H))], "stone",
            sides=16 if b.detail else 8, stage=0.3, tint=0.4)
    if b.detail:
        for course in range(2):
            n = 14
            for k in range(n):
                a = 2 * math.pi * (k + 0.5 * course) / n
                ca, sa = math.cos(a), math.sin(a)
                rr = R0 - 0.08
                b.obox((t(fx + rr * ca), t(fy + rr * sa), t(0.125 + 0.25 * course)), (t(-0.125 * sa), t(0.125 * ca), 0),
                       (t(0.075 * ca), t(0.075 * sa), 0), (0, 0, t(0.118)), "stone", stage=0.32,
                       tint=rng.uniform(0.3, 0.7))
    else:
        b.lathe(t(fx), t(fy), 0, [(t(R0), 0), (t(R0), t(PLINTH_H)), (t(R0 - 0.14), t(PLINTH_H))], "stone", sides=8,
                stage=0.32, tint=0.5)

    def dome_r(z):  # the dome's outer radius at height z: a low dome from the plinth to the chimney
        f = (z - PLINTH_H) / (DOME_TOP - PLINTH_H)
        return max(CHIMNEY[0] + 0.03, (R0 - 0.04) * math.cos(f * math.pi / 2) ** 0.8)
    zs = [PLINTH_H + (DOME_TOP - PLINTH_H) * i / 10 for i in range(11)]
    b.lathe(t(fx), t(fy), t(PLINTH_H), [(t(dome_r(z) - 0.05), t(z - PLINTH_H)) for z in zs] + [(t(0.0), t(DOME_TOP - PLINTH_H))],
            "mortar", sides=20 if b.detail else 8, stage=0.5, tint=0.4)  # the bed of the bricks
    if b.detail:  # the bricks course by course, leaning in with the dome, the fire mouth left open
        z = PLINTH_H
        course = 0
        while z < DOME_TOP - 0.05:
            r = dome_r(z + 0.045)
            slope = math.atan2(dome_r(z) - dome_r(z + 0.09), 0.09)
            n = max(6, int(2 * math.pi * r / 0.25))
            for k in range(n):
                a = 2 * math.pi * (k + 0.5 * (course % 2)) / n
                if z < PLINTH_H + MOUTH[1] and abs(math.atan2(math.sin(a - mouth_a), math.cos(a - mouth_a))) < half_mouth:
                    continue
                ca, sa = math.cos(a), math.sin(a)
                half_t = math.pi * r / n - 0.006
                b.obox((t(fx + (r - 0.025) * ca), t(fy + (r - 0.025) * sa), t(z + 0.045)), (t(-half_t * sa), t(half_t * ca), 0),
                       (t(0.03 * ca * math.cos(slope)), t(0.03 * sa * math.cos(slope)), t(0.03 * math.sin(slope))),
                       (t(-0.042 * ca * math.sin(slope)), t(-0.042 * sa * math.sin(slope)), t(0.042 * math.cos(slope))),
                       "brick", stage=0.55, tint=rng.uniform(0.3, 0.75))
            z += 0.09
            course += 1
    else:
        b.lathe(t(fx), t(fy), t(PLINTH_H), [(t(dome_r(z)), t(z - PLINTH_H)) for z in zs[::2]], "brick", sides=8,
                stage=0.55, tint=0.5)
    # The chimney: a brick stack out of the dome's crown, its mouth sooted inside.
    cr, ctop = CHIMNEY
    b.lathe(t(fx), t(fy), t(DOME_TOP - 0.1), [(t(cr), 0), (t(cr), t(ctop - DOME_TOP + 0.1)), (t(cr - 0.04), t(ctop - DOME_TOP + 0.1)),
                                               (t(cr - 0.04), t(ctop - DOME_TOP))],
            "brick", sides=14 if b.detail else 6, stage=0.6, tint=0.45, top="charcoal")
    b.lathe(t(fx), t(fy), t(ctop - 0.06), [(t(cr + 0.025), 0), (t(cr + 0.025), t(0.05)), (t(cr - 0.04), t(0.05))], "stone",
            sides=14 if b.detail else 6, stage=0.62, tint=0.5)  # its capstone ring
    # The fire mouth: a stone arch round it, the sooted hearth inside, embers on it, flames over them.
    my = fy + R0 - 0.06
    mw, mh = MOUTH
    if b.detail:
        arch = [(fx - mw / 2 - 0.04 + (mw + 0.08) * (0.5 - 0.5 * math.cos(math.pi * i / 10)), my + 0.03,
                 PLINTH_H + mh - 0.08 + 0.12 * math.sin(math.pi * i / 10)) for i in range(11)]
        b.tube_path([(t(fx - mw / 2 - 0.04), t(my + 0.03), t(PLINTH_H))] + [tuple(t(c) for c in p) for p in arch]
                    + [(t(fx + mw / 2 + 0.04), t(my + 0.03), t(PLINTH_H))], t(0.045), "stone", sides=6, stage=0.58,
                    tint=0.55)
    b.obox((t(fx), t(my - 0.13), t(PLINTH_H + mh / 2)), (t(mw / 2), 0, 0), (0, t(0.01), 0), (0, 0, t(mh / 2)),
           "charcoal", stage=0.58, tint=0.2)  # the sooted back of the hearth
    b.lathe(t(fx), t(my - 0.05), t(PLINTH_H), [(t(mw / 2 - 0.02), 0), (t(mw / 2 - 0.05), t(0.04)), (t(0.0), t(0.06))],
            "embers", sides=12 if b.detail else 6, stage=0.95, tint=0.7)
    flames(b, fx, my - 0.06, PLINTH_H + 0.03, mw / 2 - 0.04, 0.04, (0.14, 0.34), 7, (3, 20), "mouth")
    flames(b, fx, fy, ctop - 0.04, 0.08, 0.08, (0.16, 0.38), 6, (4, 21), "chimney")
    b.loop = None
    if b.detail:
        g = random.Random(b.name + " sparks")
        for k in range(6):  # sparks (groups 6-11): bits of embers thrown up out of the chimney
            b.loop = 6 + k
            sx, sy = fx + g.uniform(-0.06, 0.06), fy + g.uniform(-0.06, 0.06)
            b.obox((t(sx), t(sy), t(ctop + 0.05)), (t(0.012), 0, 0), (0, t(0.012), 0), (0, 0, t(0.012)), "embers",
                   stage=0.97, tint=0.9)
        for k in range(SMOKE_PUFFS):  # puffs of smoke (groups 12-17): the shader thins them by how far they have risen
            b.loop = 12 + k
            K.blob(b, (fx, fy, ctop + 0.2), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda u, v, w, k=k: 0.16 * (1.0 + 0.15 * math.sin(4 * u + k) * math.cos(3 * w + k)), "smoke",
                   rings=5, segs=8, tint=0.5)
        b.loop = None
    bellows(b, rng)

def flames(b, x, y, z, half_w, half_d, heights, n, groups, seed):
    """Tongues of fire rising off a bed of embers (owner 2026-11-30: "popraw ogień w piecu"): each a smooth tube
    swelling from its root and tapering to a point, its path wavering and leaning as a flame licks up; the tongues
    in two groups of the work loop flickering by turns (building.gdshader makes them glow and run with colour)."""
    from bo_corral import limb
    g = random.Random(b.name.replace("_lod1", "") + " flames " + seed)
    for k in range(n if b.detail else 2):
        b.loop = groups[k % 2] if b.detail else None
        bx = x + (-half_w + 2 * half_w * (k + 0.5) / n if b.detail else (-0.4 + 0.8 * k) * half_w)
        by = y + g.uniform(-half_d, half_d)
        hgt = g.uniform(*heights) * (1.0 - 0.35 * abs(bx - x) / max(half_w, 0.01))
        lean, ph, wob = g.uniform(-0.06, 0.06), g.uniform(0, 6.3), g.uniform(0.015, 0.03)
        m = 6 if b.detail else 2
        pts = [(bx + lean * (i / m) ** 1.5 + wob * math.sin(ph + 4.5 * i / m) * (i / m), by + wob * 0.6 * math.cos(ph + 3.5 * i / m) * (i / m),
                z + hgt * i / m) for i in range(m + 1)]
        root = g.uniform(0.035, 0.05)
        radii = [root * (0.8 + 0.5 * math.sin(math.pi * min(1.0, i / m * 1.6))) * (1.0 - i / m) ** 0.8 + 0.002 for i in range(m + 1)]
        limb(b, pts, radii, "flame", tint=0.5, fine=b.detail)
    b.loop = None


def slab(b, ring, z_of, th, part, tint):
    """A board shaped by `ring` (x, y outline, counter-clockwise as ingot's): its underside at z_of(x), `th`
    thick; one closed body (shared corners) so the export turns its faces out."""
    top = [b.bm.verts.new((t(px), -t(py), t(z_of(px) + th))) for px, py in ring]
    bot = [b.bm.verts.new((t(px), -t(py), t(z_of(px)))) for px, py in ring]
    faces = [b.bm.faces.new(top), b.bm.faces.new(list(reversed(bot)))]
    for i in range(len(ring)):
        j = (i + 1) % len(ring)
        faces.append(b.bm.faces.new([bot[i], bot[j], top[j], top[i]]))
    b._tag(faces, part, 0.9, False, False, STILL, (0, 0), tint)


def bellows_ring(inset=0.0):
    """The bellows' outline: wide and round at the back, narrowing to the hinge (pear-shaped), `inset` in."""
    y0 = FURNACE[1]
    hb, hf = BEL_HALF[0] - inset, BEL_HALF[1] - inset
    pts = []
    for i in range(9):  # the round back, from its north side over the west to its south side
        a = math.pi / 2 + math.pi * i / 8
        pts.append((BEL_X0 + 0.12 + 0.12 * math.cos(a) + inset, y0 - hb * math.sin(a)))
    pts.append((BEL_X1 - inset, y0 + hf))
    pts.append((BEL_X1 - inset, y0 - hf))
    pts.reverse()
    return pts


@makes("hide")
def bellows(b, rng):
    """The great bellows: a bottom board on two stones, a top board hinged at the nozzle end, the leather between
    them pleated once round; a bronze-tipped nozzle into the furnace's foot. Over its back a beam runs south from a
    stone post where it turns (as the olive press's beam in its pier), lying on a block on the top board, a stone
    weight hung from its end: the weight brings the beam down, the beam presses the bellows shut and the air goes
    into the furnace; the smith hauls the beam up and the bellows fill again (groups 1, 2, 18 and 19)."""
    fx, fy = FURNACE
    px, py = BEAM_PIVOT
    b.prop("bellows", t(0.01), t(py - 0.12), 0, t(BEL_X1 + 0.005), t(BEAM_END_Y + 0.16), t(0.78))
    for sx in (BEL_X0 + 0.12, BEL_X1 - 0.1):  # the stones under the bottom board
        b.cbox(t(sx - 0.07), t(fy - 0.08), 0, t(0.14), t(0.16), t(BEL_Z - 0.05), t(0.01), "stone", stage=0.5, tint=0.45)
    slab(b, bellows_ring(), lambda x: BEL_Z - 0.05, 0.05, "wood", 0.45)  # the bottom board
    tan_open = (BEL_OPEN - BEL_HINGE) / (BEL_X1 - BEL_X0)
    under = lambda x: BEL_Z + BEL_HINGE + (BEL_X1 - x) * tan_open  # the top board's underside, open
    b.loop = 18 if b.detail else None  # the leather, pleated once
    ring_o, ring_i = bellows_ring(0.004), bellows_ring(0.035)
    rows = [[b.bm.verts.new((t(x_), -t(y_), t(BEL_Z + f * (under(x_) - BEL_Z)))) for x_, y_ in r]
            for f, r in ((0.0, ring_o), (0.5, ring_i), (1.0, ring_o))]
    faces = [b.bm.faces.new(list(reversed(rows[0]))), b.bm.faces.new(rows[-1])]
    for r0, r1 in zip(rows, rows[1:]):
        for i in range(len(r0)):
            j = (i + 1) % len(r0)
            faces.append(b.bm.faces.new([r0[i], r0[j], r1[j], r1[i]]))
    b._tag(faces, "hide", 0.9, False, False, LOOP if b.detail else STILL, (18.0, 0.0) if b.detail else (0, 0), 0.4)
    b.loop = 2 if b.detail else None  # the top board and the block the beam lies on
    slab(b, bellows_ring(), under, 0.04, "wood", 0.55)
    bk = BEL_X0 + 0.06
    b.box(t(bk - 0.04), t(fy - 0.06), t(under(bk) + 0.04), t(0.1), t(0.12), t(0.06), "wood", stage=0.9, tint=0.4)
    b.loop = None
    b.tube_path([(t(BEL_X1 - 0.02), t(fy), t(BEL_Z + 0.02)), (t(fx - R0 + 0.06), t(fy), t(BEL_Z + 0.02))], t(0.03),
                "roof_tile", sides=8 if b.detail else 4, stage=0.6, tint=0.45)  # the clay nozzle into the furnace
    # The post the beam turns in, the beam lying on the block, the weight on its rope.
    b.cbox(t(px - 0.1), t(py - 0.1), 0, t(0.2), t(0.2), t(0.74), t(0.02), "stone", stage=0.3, tint=0.5)
    bz = under(bk) + 0.1 + 0.06  # the beam's axis over the block
    b.loop = 1 if b.detail else None
    b.log((t(px), t(py), t(bz)), (t(px), t(BEAM_END_Y), t(bz)), t(0.06), sides=10 if b.detail else 6, stage=0.6, tint=0.35)
    b.loop = 19 if b.detail else None
    b.tube_path([(t(px), t(BEAM_END_Y - 0.04), t(bz)), (t(px), t(BEAM_END_Y - 0.04), t(0.62))], t(0.012), "rope", sides=5,
                stage=0.6)
    b.lathe(t(px), t(BEAM_END_Y - 0.04), t(0.34), [(t(0.0), 0), (t(0.12), t(0.03)), (t(0.13), t(0.15)), (t(0.1), t(0.27)),
                                                    (t(0.0), t(0.29))], "stone", sides=14 if b.detail else 6, stage=0.6, tint=0.45)
    b.loop = None


def bellows_pose(c):
    """The bellows' parts at `c`, 0 open to 1 pressed shut: the beam's turn, the top board's turn on its hinge, the
    leather's squash, the weight's drop (Blender matrices)."""
    from mathutils import Matrix, Vector
    fy = FURNACE[1]
    px, py = BEAM_PIVOT
    tan_open = (BEL_OPEN - BEL_HINGE) / (BEL_X1 - BEL_X0)
    h = BEL_OPEN + (BEL_SHUT - BEL_OPEN) * c  # the back's height over the bottom board now
    tan_now = (h - BEL_HINGE) / (BEL_X1 - BEL_X0)
    turn = math.atan(tan_open) - math.atan(tan_now)
    hinge = Vector((t(BEL_X1), 0.0, t(BEL_Z + BEL_HINGE)))
    board = Matrix.Translation(hinge) @ Matrix.Rotation(-turn, 4, "Y") @ Matrix.Translation(-hinge)
    base = Vector((0.0, 0.0, t(BEL_Z)))
    k = h / BEL_OPEN
    leather = Matrix.Translation(base) @ Matrix.Diagonal((1.0, 1.0, k, 1.0)) @ Matrix.Translation(-base)
    bk = BEL_X0 + 0.06
    drop = BEL_OPEN - h  # the block (and the beam on it) comes down as much as the back
    bz = BEL_Z + BEL_HINGE + (BEL_X1 - bk) * tan_open + 0.16
    phi = math.atan2(drop, fy - py)
    pivot = Vector((t(px), -t(py), t(bz)))
    beam = Matrix.Translation(pivot) @ Matrix.Rotation(phi, 4, "X") @ Matrix.Translation(-pivot)
    end = Vector((t(px), -t(BEAM_END_Y - 0.04), t(bz)))
    return {1: beam, 2: board, 18: leather, 19: Matrix.Translation(beam @ end - end)}


def spout_point():
    fx, fy = FURNACE
    return fx + (R0 + 0.2) * math.cos(SPOUT_A), fy + (R0 + 0.2) * math.sin(SPOUT_A), 0.3


@makes("fire")
def tapping(b, rng, metal="bronze", molten="molten_bronze"):
    """The tap hole: a clay spout out of the plinth's foot to the east, a stone channel down from it to two stone
    ingot moulds on the ground, each with an ox-hide hollow (owner 2026-11-30: "formy, do których spływa, takie jak
    już gotowy brąz"): in the second the ingot cast before, set and dull, as the bronze waiting for the cart; in the
    first the ingot setting, the fresh metal over it glowing while it works; the molten bronze running down the
    channel while the furnace is tapped (group 5); a crust of set bronze along the channel and a drip on the
    spout's lip."""
    fx, fy = FURNACE
    ca, sa = math.cos(SPOUT_A), math.sin(SPOUT_A)
    (ax_, ay_), (bx_, by_) = MOULDS
    b.prop("spout and mould", t(fx + R0 + 0.01), t(ay_ - 0.3), 0, t(bx_ + 0.16), t(ay_ + 0.27), t(0.42))
    x0, y0 = fx + (R0 - 0.05) * ca, fy + (R0 - 0.05) * sa
    x1, y1, z1 = spout_point()
    b.tube_path([(t(x0), t(y0), t(0.36)), (t(x1), t(y1), t(z1))], t(0.04), "roof_tile", sides=8 if b.detail else 4,
                stage=0.6, tint=0.35)  # the clay spout, its plug pulled
    b.obox((t(x1 + 0.03 * ca), t(y1 + 0.03 * sa), t(z1 - 0.035)), (t(0.025), 0, 0), (0, t(0.02), 0), (0, 0, t(0.012)),
           metal, stage=0.96, tint=0.35)  # set metal on its lip
    # The channel: a sloping stone gutter from under the spout to the first mould's north edge.
    ex, ey, ez = ax_, ay_ - 0.17, 0.17  # over the mould's edge (its top at 14 cm)
    dx, dy, dz = ex - x1, ey - y1, ez - (z1 - 0.06)
    L = math.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = dx / L, dy / L, dz / L
    sxv, syv = -uy / math.hypot(ux, uy), ux / math.hypot(ux, uy)
    cx, cy, cz = (x1 + ex) / 2, (y1 + ey) / 2, (z1 - 0.06 + ez) / 2
    b.obox((t(cx), t(cy), t(cz - 0.075)), (t(ux * L / 2), t(uy * L / 2), t(uz * L / 2)), (t(sxv * 0.08), t(syv * 0.08), 0),
           (0, 0, t(0.07)), "stone", stage=0.6, tint=0.45)  # a stone as thick as the table's (14 cm)
    b.obox((t(cx), t(cy), t(cz + 0.0)), (t(ux * L / 2), t(uy * L / 2), t(uz * L / 2)), (t(sxv * 0.045), t(syv * 0.045), 0),
           (0, 0, t(0.004)), metal, stage=0.96, tint=0.3)  # the crust of set metal along it
    b.cbox(t(x1 - 0.06), t(y1 - 0.06), 0, t(0.12), t(0.12), t(z1 - 0.1), t(0.01), "stone", stage=0.55, tint=0.4)  # its leg
    # The moulds: stone blocks with an ox-hide hollow, the ingot in each to the block's face.
    for k, (mx, my) in enumerate(MOULDS):
        b.cbox(t(mx - 0.145), t(my - 0.24), 0, t(0.29), t(0.48), t(0.14), t(0.01), "stone", stage=0.6, tint=0.5 + 0.1 * k)
        ingot(b, mx, my, 0.095, False, 0.45 if k else 0.6, part=metal)  # set: the first still warm, brighter
    ingot(b, MOULDS[0][0], MOULDS[0][1], 0.1455, False, 0.5, part=molten, th=0.004)  # fresh, glowing at work
    b.loop = 5 if b.detail else None  # the stream down the channel
    b.obox((t(cx), t(cy), t(cz + 0.012)), (t(ux * L / 2), t(uy * L / 2), t(uz * L / 2)), (t(sxv * 0.035), t(syv * 0.035), 0),
           (0, 0, t(0.012)), molten, stage=0.97, tint=0.5)
    b.loop = None


def ingot(b, cx, cy, z, along_x, tint, part="bronze", th=0.05):
    """An ox-hide ingot of bronze: a thick slab, its four sides drawn in so its corners stand out like the legs of
    a hide (one piece: the outline as a polygon, top, bottom and sides). The same outline as a thin layer of
    `molten_bronze` is the metal just poured into a mould."""
    hx, hy = (0.19, 0.12) if along_x else (0.12, 0.19)
    cave = 0.035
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
    b._tag(faces, part, 0.97, False, False, STILL, (0, 0), tint)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def stock(b, rng, good="bronze"):
    """The bronze waiting for the cart: a load three ingots stacked crosswise, two by two (slot 1, loads 1-4); the
    refinery's orichalc the same (`good`, its own material)."""
    x0, y0 = STOCK
    code = __import__("bo_goods").code(good)
    g = random.Random(b.name.replace("_lod1", "") + " stock")
    for k in range(4):
        cx, cy = x0 + 0.27 + (k % 2) * 0.55, y0 + 0.25 + (k // 2) * 0.5
        b.store = (1, code, k + 1)
        b.prop("%s load %d" % (good, k), t(cx - 0.21), t(cy - 0.21), 0, t(cx + 0.21), t(cy + 0.21), t(0.15))
        for layer in range(3):  # three ingots stacked crosswise
            ingot(b, cx, cy, layer * 0.05, layer % 2 == 0, g.uniform(0.25, 0.5), part=good)
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def charcoal(b, rng):
    """East of the path: the charcoal heaped for the furnace, lump on lump, a basket of it by the heap."""
    b.prop("charcoal", t(3.33), t(2.18), 0, t(3.97), t(2.82), t(0.48))
    if b.detail:
        b.lathe(t(3.65), t(2.5), 0, [(t(0.2), 0), (t(0.0), t(0.08))], "charcoal", sides=10, stage=0.95, tint=0.1)
        heap(b, 3.65, 2.5, 0.31, 0.42, 0.0, 700, (0.035, 0.1), charcoal_lump, "charcoal", core=0.0)  # lumps only
    else:
        b.lathe(t(3.65), t(2.5), 0, [(t(0.3), 0), (t(0.2), t(0.22)), (t(0.08), t(0.4)), (t(0.0), t(0.44))], "charcoal",
                sides=8, stage=0.95, tint=0.4)
    with b.making("reed"):
        b.prop("charcoal basket", t(3.42), t(3.15), 0, t(3.9), t(3.63), t(0.36))
        b.lathe(t(3.66), t(3.39), 0, [(t(0.17), 0), (t(0.21), t(0.24)), (t(0.19), t(0.24)), (t(0.16), t(0.05))],
                "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.4)
        b.lathe(t(3.66), t(3.39), t(0.05), [(t(0.165), 0), (t(0.19), t(0.15)), (t(0.0), t(0.15 if b.detail else 0.2))], "charcoal",
                sides=12 if b.detail else 6, stage=0.96, tint=0.3)
        if b.detail:
            heap(b, 3.66, 3.39, 0.19, 0.11, 0.2, 40, (0.03, 0.08), charcoal_lump, "basket", core=0.0)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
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
        TL.smith_hammer(b, (1.82, 3.25, 0.78 + 0.026 * 0.7), (0, -1, 0), (1, 0, 0), scale=0.7, haft_len=0.3,
                        part="bronze", stage=0.94, tint=0.55)
        for oy in (3.44, 3.47):
            b.box(t(1.78), t(oy), t(0.78), t(0.36), t(0.012), t(0.014), "bronze", stage=0.95, tint=0.45)
        b.prop("anvil", t(2.27), t(3.6), 0, t(2.45), t(3.9), t(0.32))
        b.cbox(t(2.29), t(3.63), 0, t(0.14), t(0.24), t(0.22), t(0.01), "stone", stage=0.6, tint=0.4)
        b.cbox(t(2.28), t(3.62), t(0.22), t(0.16), t(0.26), t(0.08), t(0.008), "bronze", stage=0.93, tint=0.5)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def rack(b, rng):
    """The smith's tongs and irons on a narrow rack on the smithy's south wall, west of the door (ch. 43)."""
    TL.tool_rack(b, 2.27, 1.94, 0.0, "x", 1, "smith", width=0.38, kinds=("tongs", "cutter", "punch", "file"))



def build(b, rng, story_name, wall):
    smithy(b, rng, wall)
    ore(b, rng)
    furnace(b, rng)
    tapping(b, rng)
    stock(b, rng)
    rack(b, rng)
    charcoal(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 10)
    b.scaffold(height=t(3.0))
    work_loop(b)


def work_loop(b):
    """The furnace at work (point 6 of ch. 37): the bellows, the flames, the pour, the sparks and the smoke; the
    refinery's furnace (ch. 45) the same."""
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    fx, fy = FURNACE
    ctop = CHIMNEY[1]

    def about(x, y, z, sx, sy, sz):  # a scale about a point (metres, plot)
        p = Vector((t(x), -t(y), t(z)))
        return Matrix.Translation(p) @ Matrix.Diagonal((sx, sy, sz, 1.0)) @ Matrix.Translation(-p)

    sx1, sy1, sz1 = spout_point()
    g = random.Random(b.name + " sparks")
    sparks = [(g.uniform(0, 1), g.uniform(-0.25, 0.25), g.uniform(-0.25, 0.25), g.uniform(0.6, 1.1)) for _ in range(6)]

    def pose(time):
        tt = time % PERIOD
        # The bellows, twice a loop: the weight brings the beam down and presses them shut in 0.6 s, the smith hauls
        # it up again in 1.4 s.
        u = (tt % (PERIOD / 2)) / (PERIOD / 2)
        c = (lambda v: v * v * (3 - 2 * v))(min(1.0, u / 0.3)) if u < 0.3 else 1.0 - (lambda v: v * v * (3 - 2 * v))((u - 0.3) / 0.7)
        out = bellows_pose(c)
        # The flames roar up with the blast and fall back as the bellows fill, the two halves flickering by turns.
        fl = lambda k: 0.08 * math.sin(2 * math.pi * k * tt / PERIOD)
        for grp, (zx, zy, zz), k in ((3, (fx, fy + R0 - 0.12, PLINTH_H + 0.03), 11), (20, (fx, fy + R0 - 0.12, PLINTH_H + 0.03), 13),
                                     (4, (fx, fy, ctop - 0.04), 9), (21, (fx, fy, ctop - 0.04), 15)):
            up = (0.75 + 0.45 * c if grp in (3, 20) else 0.6 + 0.6 * c) + fl(k) * (1 if grp in (3, 4) else -1)
            out[grp] = about(zx, zy, zz, 0.9 + 0.12 * c, 0.9 + 0.12 * c, up)
        # The bronze runs from the spout down the channel from 0.8 s, stops at 2.8 s.
        pour = min(1.0, max(0.0, (tt - 0.8) / 0.4)) * min(1.0, max(0.0, (2.8 - tt) / 0.4))
        out[5] = about(sx1, sy1, sz1 - 0.06, max(pour, 0.001), max(pour, 0.001), max(pour, 0.001))
        for k, (ph, dx, dy, rise) in enumerate(sparks):  # thrown up, drifting, burning out
            u = (tt / PERIOD * 2 + ph) % 1.0
            m = Matrix.Translation(Vector((t(dx * u), -t(dy * u), t(rise * u - 0.4 * u * u))))
            out[6 + k] = m @ about(fx, fy, ctop + 0.05, 1.0 - u, 1.0 - u, 1.0 - u) if u < 0.98 else about(fx, fy, ctop, 0.0, 0.0, 0.0)
        for k in range(SMOKE_PUFFS):  # the smoke: a puff every 2/3 s, rising 2 m, swelling and drifting east
            u = (tt / PERIOD + k / SMOKE_PUFFS) % 1.0
            grow = (0.6 + 1.9 * u) * min(1.0, (1.0 - u) / 0.12) * min(1.0, u / 0.08 + 0.3)
            out[12 + k] = Matrix.Translation(Vector((t(0.45 * u * u), 0.0, t(2.0 * u)))) @ about(fx, fy, ctop + 0.2, grow, grow, grow)
        return out
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("furnace", "spout and mould", "bellows")
