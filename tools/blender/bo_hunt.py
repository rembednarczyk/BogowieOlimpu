"""The boar hunters' lodge (Boar Hunter's Lodge; Z:46, docs/gameplay/04-zywnosc.md: 2 x 2 by a road, 8 workers;
its hunters walk far to the herd of boars, the boars can kill them; a boar brought in becomes pork once a full
portion is ready, for the granary or for export; data/building_stats.json: fire and collapse risk). STYL-BUDOWLI
ch. 24.

Reference (S-008, eZeus buildings/ehuntinglodge.cpp, spriteData/huntingLodge30.h, analysed, not copied): one
sprite 118 x 95 px on a 30 px tile (a low house, as the works office's 93 px) and an overlay looping 16 frames of
54 x 52 px, the lodge at work; another overlay shows the meat waiting to be carried off.

Ours (4 x 4 m): at the back a lodge of boards on a stone socle under thatch (food from the countryside, the
farms' roof, ch. 2), its door in the east half of the front, before it a path of stepping stones to the road,
free (ch. 3 point 13b). West of the path the butchery in the open: a gallows of two posts and a beam with a boar
hanging head down from it by its hind legs, two hams at the beam's ends, a boar's skull with its tusks nailed to
a post; a chopping block with a cleaver. The work loop (R-020, ch. 15): the cleaver rises and chops into the
block, the boar sways a little on its rope. East of the lodge the story's big thing (ch. 5): "trophies" a board
of boars' skulls and crossed spears; "kennel" a kennel for the hounds, their bowl and leashes; "hides" a hide
laced in a stretching frame and a tanning tub. In metres."""
import math
import random

import bo_detail as D
from bo_detail import t

LODGE = (0.3, 0.3, 2.5, 1.9)  # x, y, w, d of the lodge's walls
WALL_Z, WALL_H = 0.25, 1.9
DOOR = (1.32, 0.8, 1.6)  # along the front from its west end: x 1.62-2.42 m, clear of the east wall (34 cm)
GALLOWS = (0.45, 1.45, 2.72, 2.0)  # the posts' x, x, their y, the beam's height
BLOCK = (0.72, 3.45, 0.42)  # the chopping block: x, y, its top
PERIOD = 3.0  # a chop (s)


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]


def _skull(b, x, y, z, rng, facing_y=True):
    """A boar's skull with its tusks, nailed facing south (or east): the brain case, two dark eye sockets, the long
    snout, two curved tusks; bone pale, a little grey (z the middle of the brain case)."""
    def p(a, o, zz):  # along the snout (a) and across it (o) from the brain case's middle
        return (x + o, y + a, zz) if facing_y else (x + a, y + o, zz)
    def boxat(a0, o0, z0, la, lo, lz, part, tint):
        (x0, y0, _), (x1, y1, _) = p(a0, o0, 0), p(a0 + la, o0 + lo, 0)
        b.cbox(t(min(x0, x1)), t(min(y0, y1)), t(z0), t(abs(x1 - x0)), t(abs(y1 - y0)), t(lz), t(0.012), part,
               stage=0.95, tint=tint)
    boxat(-0.06, -0.07, z - 0.06, 0.11, 0.14, 0.12, "marble", 0.3)  # the brain case
    for side in (-1, 1):
        boxat(0.045, side * 0.045 - 0.015, z, 0.012, 0.03, 0.03, "dark_wood", 0.2)  # an eye socket
    b.log(_T([p(0.04, 0, z - 0.02)])[0], _T([p(0.22, 0, z - 0.05)])[0], t(0.035), sides=8, stage=0.95, tint=0.35)
    for side in (-1, 1):
        b.tube_path(_T([p(0.16, side * 0.03, z - 0.07), p(0.2, side * 0.07, z - 0.05), p(0.22, side * 0.06, z + 0.0)]),
                    t(0.008), "marble", sides=4, stage=0.95, tint=0.7)


def butchery(b, rng):
    """The gallows with the boar, the hams and the skull; the chopping block with its cleaver and cuts. Groups 1
    (the cleaver) and 2 (the boar and its rope) of the work loop."""
    from mathutils import Matrix, Vector
    x0, x1, gy, bz = GALLOWS
    b.prop("gallows", t(x0 - 0.1), t(gy - 0.12), 0, t(x1 + 0.1), t(gy + 0.28), t(bz + 0.12))  # the skull's tusks in front
    for px in (x0, x1):
        b.log((t(px), t(gy), 0), (t(px), t(gy), t(bz + 0.06)), t(0.05), sides=8, stage=0.9, tint=0.5)
    b.log((t(x0 - 0.08), t(gy), t(bz)), (t(x1 + 0.08), t(gy), t(bz)), t(0.045), sides=8, stage=0.9, tint=0.45)
    _skull(b, x0, gy + 0.05, bz - 0.3, rng)  # nailed to the west post, facing the road
    for hx in (x0 + 0.13, x1 - 0.13):  # two hams hung from the beam's ends
        b.tube_path(_T([(hx, gy, bz - 0.04), (hx, gy, bz - 0.22)]), t(0.006), "rope", sides=4, stage=0.95)
        b.lathe(t(hx), t(gy), t(bz - 0.6), [(t(0.0), 0), (t(0.08), t(0.08)), (t(0.1), t(0.22)), (t(0.06), t(0.34)),
                                            (t(0.025), t(0.38))], "pork", sides=12 if b.detail else 6, stage=0.95,
                tint=rng.uniform(0.35, 0.6))
    cx = (x0 + x1) / 2
    anim = b.detail
    # 2: the boar head down, its hind legs tied to the beam.
    b.loop = 2 if anim else None
    b.tube_path(_T([(cx, gy, bz - 0.04), (cx, gy, bz - 0.24)]), t(0.008), "rope", sides=4, stage=0.95)
    for side in (-1, 1):
        b.log((t(cx), t(gy), t(bz - 0.24)), (t(cx + side * 0.1), t(gy), t(bz - 0.5)), t(0.03), sides=6, stage=0.95)
    b.lathe(t(cx), t(gy), t(bz - 1.25), [(t(0.0), 0), (t(0.05), t(0.05)), (t(0.08), t(0.14)), (t(0.12), t(0.24)),
                                          (t(0.17), t(0.36)), (t(0.2), t(0.5)), (t(0.19), t(0.66)), (t(0.13), t(0.78)),
                                          (t(0.0), t(0.82))], "hide", sides=14 if b.detail else 6, stage=0.95, tint=0.35)
    if b.detail:  # its ears, flat and pointed, hanging down beside the head
        for side in (-1, 1):
            ex, ez = cx + side * 0.09, bz - 0.98
            tri = [(ex, gy + 0.02, ez), (ex + side * 0.07, gy + 0.03, ez - 0.02), (ex + side * 0.03, gy + 0.05, ez - 0.13)]
            b.poly(_T(tri), "hide", stage=0.95, tint=0.25)
            b.poly(_T(list(reversed(tri))), "hide", stage=0.95, tint=0.25)
    for side in (-1, 1):  # the forelegs hanging down, the tusks at the snout
        b.log((t(cx + side * 0.09), t(gy + 0.04), t(bz - 0.8)), (t(cx + side * 0.13), t(gy + 0.1), t(bz - 1.05)),
              t(0.025), sides=5, stage=0.95)
        if b.detail:
            b.tube_path(_T([(cx + side * 0.03, gy + 0.05, bz - 1.14), (cx + side * 0.06, gy + 0.1, bz - 1.1)]),
                        t(0.007), "marble", sides=4, stage=0.95)
    b.loop = None
    # The chopping block, cuts of pork on it, the cleaver stuck in it.
    kx, ky, kz = BLOCK
    b.prop("chopping block", t(kx - 0.25), t(ky - 0.25), 0, t(kx + 0.6), t(ky + 0.25), t(kz + 0.15))
    b.log((t(kx), t(ky), 0), (t(kx), t(ky), t(kz)), t(0.22), sides=16 if b.detail else 8, stage=0.9, tint=0.5)
    for k in range(2):
        b.cbox(t(kx - 0.16 + k * 0.14), t(ky - 0.12 + k * 0.08), t(kz), t(0.12), t(0.09), t(0.05), t(0.012), "pork",
               stage=0.95, tint=rng.uniform(0.4, 0.6))
    b.loop = 1 if anim else None
    hx0, hz = kx + 0.1, kz + 0.06
    b.box(t(kx - 0.04), t(ky - 0.008), t(kz - 0.02), t(0.15), t(0.016), t(0.1), "iron", stage=0.95)  # the blade
    b.log((t(hx0), t(ky), t(hz)), (t(hx0 + 0.3), t(ky), t(hz + 0.05)), t(0.016), sides=6, stage=0.95)  # its haft
    b.loop = None
    if not anim:
        return
    pivot = Vector((t(hx0 + 0.32), -t(ky), t(hz + 0.05)))
    swing = Vector((0.0, -t(gy), t(bz - 0.04)))

    def pose(time):
        tt = time % PERIOD
        if tt < 1.6:  # the cleaver rises slowly
            a = math.radians(55) * (lambda f: f * f * (3 - 2 * f))(tt / 1.6)
        elif tt < 1.85:  # and falls
            a = math.radians(55) * (1.0 - (tt - 1.6) / 0.25) ** 2
        else:
            a = 0.0
        chop = Matrix.Translation(pivot) @ Matrix.Rotation(-a, 4, "Y") @ Matrix.Translation(-pivot)
        sway = math.radians(4) * math.sin(2 * math.pi * time / PERIOD)
        hang = Matrix.Translation(swing) @ Matrix.Rotation(sway, 4, "X") @ Matrix.Translation(-swing)
        return {1: chop, 2: hang}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("gallows", "chopping block")  # the boar on its own gallows, the cleaver in its own block


def story(b, rng, name):
    """The story's big thing east of the lodge (x 2.95-3.95, y 0.35-2.3), the east window (y 1.1-1.5 m, from 1.25 m
    up) clear."""
    if name == "trophies":  # a board of skulls north of the window, spears crossed on it; a boar net south of it
        b.prop("trophy board", t(2.95), t(0.4), 0, t(3.35), t(1.05), t(1.95))
        for y in (0.45, 0.95):
            b.box(t(3.0), t(y), 0, t(0.06), t(0.06), t(1.9), "dark_wood", stage=0.9, tint=0.45)
        b.cbox(t(3.06), t(0.42), t(0.9), t(0.04), t(0.6), t(0.95), t(0.01), "wood", stage=0.9, tint=0.4)
        for k, (sy, sz) in enumerate(((0.55, 1.6), (0.85, 1.6), (0.7, 1.22))):
            _skull(b, 3.1, sy, sz, rng, facing_y=False)
        for a, c in ((0.44, 1.02), (1.02, 0.44)):  # two spears crossed over the board
            b.log((t(3.13), t(a), t(0.95)), (t(3.13), t(c), t(1.85)), t(0.012), sides=5, stage=0.95)
        b.prop("boar net", t(2.95), t(1.65), 0, t(3.9), t(2.3), t(1.25))
        for y in (1.7, 2.25):
            b.log((t(3.4), t(y), 0), (t(3.4), t(y), t(1.2)), t(0.03), sides=6, stage=0.9, tint=0.5)
        if b.detail:  # the net's cords between the poles, sagging
            for k in range(6):
                z = 0.25 + k * 0.17
                b.tube_path(_T([(3.42, 1.7, z), (3.44, 1.97, z - 0.05), (3.42, 2.25, z)]), t(0.005), "rope", sides=4,
                            stage=0.95, caps=False)
            for k in range(5):
                y = 1.75 + k * 0.11
                b.tube_path(_T([(3.43, y, 0.2), (3.44, y, 1.12)]), t(0.005), "rope", sides=4, stage=0.95)
    elif name == "kennel":  # a kennel for the hounds south of the window, their bowl; leashes on a peg board north
        b.prop("kennel", t(2.95), t(1.65), 0, t(3.85), t(2.3), t(0.85))
        b.cbox(t(3.0), t(1.7), 0, t(0.8), t(0.55), t(0.55), t(0.012), "wood", stage=0.9, tint=0.45)
        b.prism(t(2.97), t(1.67), t(0.55), t(0.86), t(0.61), t(0.28), "dark_wood", along_x=True, stage=0.92)
        b.box(t(3.25), t(2.248), t(0.06), t(0.3), t(0.01), t(0.34), "dark_wood", stage=0.93, tint=0.15)  # its doorway
        b.prop("dog bowl", t(3.45), t(2.4), 0, t(3.75), t(2.7), t(0.12))
        b.lathe(t(3.6), t(2.55), 0, [(t(0.1), 0), (t(0.13), t(0.08)), (t(0.11), t(0.08)), (t(0.09), t(0.02))],
                "roof_tile", sides=12, stage=0.95)
        b.lathe(t(3.6), t(2.55), t(0.06), [(t(0.1), 0), (t(0.0), t(0.004))], "water", sides=12, stage=0.96)
        b.prop("leash board", t(2.95), t(0.45), 0, t(3.3), t(1.0), t(1.5))
        for y in (0.5, 0.92):
            b.box(t(3.0), t(y), 0, t(0.05), t(0.05), t(1.45), "dark_wood", stage=0.9, tint=0.45)
        b.box(t(3.05), t(0.47), t(1.2), t(0.04), t(0.52), t(0.1), "wood", stage=0.9)
        for k in range(3):  # leather leashes and collars hanging from its pegs
            y = 0.58 + k * 0.15
            b.box(t(3.09), t(y), t(1.24), t(0.06), t(0.02), t(0.02), "dark_wood", stage=0.93)
            b.tube_path(_T([(3.13, y, 1.25), (3.15, y + 0.03, 0.9), (3.14, y - 0.02, 0.75)]), t(0.008), "hide", sides=4,
                        stage=0.95)
        b.prop("bone", t(3.55), t(2.85), 0, t(3.85), t(2.95), t(0.06))
        b.log((t(3.58), t(2.9), t(0.025)), (t(3.82), t(2.9), t(0.025)), t(0.018), sides=6, stage=0.96)
    else:  # a hide laced in a stretching frame north of the window, a tanning tub south of it
        b.prop("stretching frame", t(2.95), t(0.38), 0, t(3.35), t(1.05), t(1.75))
        for y in (0.42, 1.0):
            b.log((t(3.1), t(y), 0), (t(3.1), t(y), t(1.7)), t(0.025), sides=6, stage=0.9)
        for z in (0.35, 1.6):
            b.log((t(3.1), t(0.4), t(z)), (t(3.1), t(1.02), t(z)), t(0.02), sides=6, stage=0.9)
        b.box(t(3.13), t(0.5), t(0.45), t(0.01), t(0.42), t(1.05), "hide", stage=0.95, tint=0.6)
        if b.detail:  # the lacing from the hide's edge to the frame
            for k in range(6):
                z = 0.5 + k * 0.19
                for y0, y1 in ((0.5, 0.42), (0.92, 1.0)):
                    b.tube_path(_T([(3.13, y0, z), (3.11, y1, z)]), t(0.004), "rope", sides=3, stage=0.96, caps=False)
        b.prop("tanning tub", t(3.0), t(1.7), 0, t(3.7), t(2.3), t(0.62))
        b.lathe(t(3.35), t(2.0), 0, [(t(0.26), 0), (t(0.29), t(0.25)), (t(0.28), t(0.5)), (t(0.25), t(0.5)),
                                     (t(0.24), t(0.1))], "wood", sides=16 if b.detail else 6, stage=0.9, tint=0.4)
        b.lathe(t(3.35), t(2.0), t(0.42), [(t(0.25), 0), (t(0.0), t(0.004))], "oil", sides=16, stage=0.95)
        b.box(t(3.1), t(1.72), t(0.42), t(0.5), t(0.02), t(0.14), "hide", stage=0.95, tint=0.45)  # a hide over the rim
        b.log((t(3.55), t(2.15), t(0.48)), (t(3.62), t(2.25), t(0.6)), t(0.012), sides=5, stage=0.96)  # a scraper's haft


STORIES = {"trophies": "trofea: tablica z czaszkami dzików i skrzyżowanymi oszczepami, sieć na dziki",
           "kennel": "psiarnia: buda dla psów myśliwskich, miska i smycze na kołkach",
           "hides": "skóry: skóra rozpięta w ramie, kadź garbarska ze skórą na krawędzi"}


def build(b, rng, story_name, room):
    """`room` lays four walls as every house's (models._room)."""
    x, y, w, d = LODGE
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    # Mudbrick under lime plaster, as the farms' houses (boards with mortar joints read as brick from the camera).
    room(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="mudbrick", plaster="plaster",
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("s", 0.45, 0.4, 0.95, 0.4), ("e", 0.5, 0.4, 1.0, 0.4)])
    D.thatch_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.9 * D.ROOF_STEEP, rng, hip=0.3, overhang=0.3)
    # Stepping stones from the door to the road (south), 11 cm (R-019), the door's way free.
    dx = x + DOOR[0]
    b.solid("path", t(dx - 0.05), t(y + d + 0.05), 0, t(dx + DOOR[1] + 0.05), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.8:
        sx = dx + g.uniform(0.05, 0.25)
        b.cbox(t(sx), t(yy), 0, t(g.uniform(0.4, 0.5)), t(0.32), t(0.11), t(0.03), "stone", stage=0.1,
               tint=g.uniform(0.35, 0.65))
        yy += 0.42
    butchery(b, rng)
    story(b, rng, story_name)
    D.potted_plant(b, 1.45, 3.8, scale=0.4, rng=rng, name="door plant")
    D.grass(b, rng, 24)
    b.scaffold(height=t(3.3))
