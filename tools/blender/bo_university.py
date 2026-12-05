"""The university (House of Learning; P:10-12, docs/gameplay/15-atlantyda.md; docs/STYL-BUDOWLI.md ch. 62).

Mechanics unchanged (data/buildings.json, data/building_stats.json): an Atlantean building, 3x3 by a road, 12
workers, no risk of fire, a risk of falling down (B 6 to O 18), a poor neighbour (appeal -5, -3 a tile within 3);
it trains astronomers, who walk to an observatory joined to it by road, and curators, who walk to the museum;
Apollo sanctifies it. Pattern (S-008, eZeus, analysis only): one image of the building and a work overlay. Our own
(common knowledge, no shapes taken): the Museion of Alexandria, a hall of the learned with a covered walk (the
peripatos) round a court; Archimedes' sphere, a bronze model of the heavens whose wandering stars went round the
Earth each at its own pace (Cicero tells of it); Hipparchus sighting the stars through a dioptra; the collections
of curiosities kept in sanctuaries (shells, stones fallen from the sky); Theophrastus' garden of plants. Atlantis
(ch. 6): marble, sea turquoise tiles, orichalc, waves, water by the building.

The university (6 x 6 m, x east, y south, the camera from the south-east): a hall of marble ashlar along the north
under turquoise tiles, its ridge east-west, a shell of orichalc in its east gable; covered walks on its two sides,
each a back wall of marble and three columns under a lean-to roof falling to the court, so the three make a court
open to the road. In the court, west of the path, the model of the heavens on a round step (the work loop: Moon,
Venus, Sun and Mars go round the Earth, each at its own pace); east of the path a round basin with an orichalc shell
pouring into it. The story in the south-east corner, a cypress in the south-west.
"""
import math
import random

import bo_detail as D
import bo_observatory as OB
import bo_palace as P
import bo_refinery as RF
from bo_asset import makes
from bo_detail import t

BASE = 0.3  # the hall's floor
HALL = (0.3, 0.3, 5.4, 1.9)  # the hall's walls (m): x, y, w, d
THICK = 0.34
WALL_H = 2.8
TOP = BASE + WALL_H
RISE = 0.6
OVER = 0.32
DOOR_W, DOOR_H = 1.0, 2.0
HY = HALL[1] + HALL[3]  # the hall's front face (2.2)
WALK_Z = 0.18  # the walks' floor (a stylobate)
WING_END = 5.05  # the walks' south end
WING = {"w": (0.3, 0.58, 1.2, 1.32), "e": (5.7, 5.42, 4.8, 4.68)}  # back wall's outer face, inner face, columns' x,
# the beam's inner (court) face
EAST_OUT = 5.55  # the east walk's outer row of columns
COL_YS = (2.6, 3.4, 4.2, 4.92)
COL_R = 0.1
BEAM_Z = (1.95, 2.2)  # the walks' beams
ROOF_LOW, ROOF_HIGH = 2.2, 2.45
BACK_TOP = 2.7  # the walks' back walls rise past their roofs (the roofs lean on them)
COURT = (1.38, 4.62)
PATH = (2.7, 3.3)
PAVE = 0.14  # the court's paving: slabs of the stones' own 14 cm (R-019)
STEP = PAVE + 0.14  # the top of the round step under the model of the heavens
ORRERY = (2.0, 3.75)  # the model of the heavens
PLAT_R = 0.62
PED_TOP = 0.8
# the wandering stars: (name, arm's reach, arm's height, ball's radius, part, turns in the loop); the inner arms
# higher, so no ball meets another's arm
STARS = (("moon", 0.18, 1.24, 0.035, "silver", 4), ("venus", 0.3, 1.16, 0.045, "marble", 3),
         ("sun", 0.42, 1.08, 0.075, "orichalc", 2), ("mars", 0.53, 1.0, 0.045, "porphyry", 1))
EARTH_Z, EARTH_R = 1.43, 0.09
RING_R, RING_Z = 0.6, 0.9  # the fixed ring of the zodiac
POOL = (4.0, 3.75, 0.52)
PERIOD = 12.0
STORIES = {"dioptra": "dioptra: przyrząd do celowania w gwiazdy na trójnogu, z półkolem stopni i listwą z przeziernikami",
           "collection": "kolekcja: marmurowy stół z wielką muszlą, amfora i kamień, który spadł z nieba",
           "herbs": "ogród roślin: dwie podniesione grzędy z ziołami i krzewami, tabliczki z nazwami"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def waves(b, p0, length, along, out, z, part_ground="blue_paint"):
    """A band of painted waves (ch. 6) on a wall's face: from p0 (x, y) along `along` ("x" or "y") for `length`,
    the face looking along `out` ((1, 0) east, (0, 1) south, ...); a sea-blue strip 14 cm high, white waves on it
    each curling over at its crest."""
    ax = (1.0, 0.0) if along == "x" else (0.0, 1.0)
    ox, oy = out

    def pt(s, h, lift):
        return (p0[0] + ax[0] * s + ox * lift, p0[1] + ax[1] * s + oy * lift, z + h)
    c = pt(length / 2, 0.07, 0.002)
    b.obox(_T([c])[0], (t(ax[0] * length / 2), t(ax[1] * length / 2), 0.0), (t(ox * 0.002), t(oy * 0.002), 0.0),
           (0.0, 0.0, t(0.07)), part_ground, stage=0.52, tint=0.55)
    if not b.detail:
        return
    span = 0.16
    n = int((length - 0.04) / span)
    s0 = (length - n * span) / 2
    for k in range(n):
        sa = s0 + k * span
        cs, ch, r = sa + span * 0.62, 0.075, 0.04
        pts = [pt(sa, 0.03, 0.006), pt(sa + span * 0.3, 0.045, 0.006), pt(cs - r * 0.2, ch + r, 0.006)]
        for j in range(1, 10):
            a = math.pi / 2 - j * (1.6 * math.pi / 9)
            rr = r * (1.0 - 0.55 * j / 9)
            pts.append(pt(cs + rr * math.cos(a), ch + rr * math.sin(a), 0.006))
        b.tube_path(_T(pts), t(0.006), "white_paint", sides=4, stage=0.53, caps=False)


def hall(b, rng, room):
    """The hall of the learned: marble ashlar, a door in an orichalc frame on the court, two windows beside it, one
    in each end wall; the roof along x, an orichalc shell in the east gable; steps up to the door."""
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="marble", block=(0.5, 0.28),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)],
         windows=[("s", 1.45, 0.4, 1.0, 0.8), ("s", w - 1.45 - 0.4, 0.4, 1.0, 0.8),
                  ("e", "mid", 0.4, 1.2, 0.6), ("w", "mid", 0.4, 1.2, 0.6)], wreath=True, ornate=True)
    dx0 = x + (w - DOOR_W) / 2
    dx1 = dx0 + DOOR_W
    for jx in (dx0 - 0.06, dx1):  # the door's orichalc frame (ch. 6)
        b.cbox(t(jx), t(HY), t(BASE), t(0.06), t(0.03), t(DOOR_H), t(0.006), "orichalc", stage=0.85, tint=0.55)
    b.cbox(t(dx0 - 0.09), t(HY), t(BASE + DOOR_H), t(DOOR_W + 0.18), t(0.035), t(0.07), t(0.006), "orichalc", stage=0.85,
           tint=0.6)
    for top, dy in ((BASE - 0.1, 0.36), (BASE, 0.18)):  # two marble steps from the court up to the door
        b.solid("door steps", t(PATH[0] - 0.3), t(HY), 0, t(PATH[1] + 0.3), t(HY + dy), t(top), block="steps")
        b.cbox(t(PATH[0] - 0.3), t(HY), 0, t(PATH[1] - PATH[0] + 0.6), t(dy), t(top), t(0.012), "marble", stage=0.08,
               tint=0.5 if dy > 0.2 else 0.62)
    D.tiled_roof(b, x, y, w, d, TOP, RISE, rng, along_x=True, overhang=OVER, antefix=True, tiles="roof_turquoise",
                 gable="marble")
    RF.shell_fan(b, x + w, y + d / 2, TOP + 0.08, 0.32, normal=(1, 0), stage=0.88, ribs=9 if b.detail else 5)
    waves(b, (x + w, y + 0.2), d - 0.4, "y", (1, 0), BASE + 2.05)  # under the east gable, round the corner of the window


def walk(b, rng, side):
    """A covered walk on the court's side. The west one: a footing and a back wall of marble ashlar (higher than its
    lean-to roof, which leans on it), a floor of slabs, four columns under a marble beam, the roof falling to the
    court; waves on the beam's court face (it looks to the camera). The east one is open on both sides (a wall
    there would hide the court from the camera): two rows of four columns under two beams and a gable roof along
    y; waves on the outer beam's east face."""
    outer, inner, cx, beam_in = WING[side]
    group = "walk " + side
    if side == "w":
        D.footing(b, outer - 0.03, HY, inner - outer + 0.06, WING_END - HY, h=WALK_Z, rng=rng)
        D.brick_wall(b, D.Wall(outer, HY, WING_END - HY, "y", WALK_Z, BACK_TOP - WALK_Z, inner - outer), rng, part="marble",
                     stage=(0.08, 0.5), block=(0.5, 0.28), group=group)
        b.cbox(t(outer - 0.02), t(HY), t(BACK_TOP), t(inner - outer + 0.04), t(WING_END - HY + 0.02), t(0.06), t(0.01),
               "marble", stage=0.5, tint=0.7)  # the coping
        fx0, fx1 = inner, beam_in + 0.06
        rows = (cx,)
        wx0, wx1 = inner, cx - 0.12
    else:
        fx0, fx1 = beam_in - 0.06, outer
        rows = (cx, EAST_OUT)
        wx0, wx1 = cx + 0.12, EAST_OUT - 0.12
    # The floor: slabs of blue-grey stone under the whole walk.
    b.solid("walk floor", t(fx0), t(HY), 0, t(fx1), t(WING_END + 0.05), t(WALK_Z), block=group)
    if b.detail:
        g = random.Random(b.name.replace("_lod1", "") + " walk " + side)
        yy = HY
        while yy < WING_END + 0.04:
            dy = min(0.42, WING_END + 0.05 - yy)
            b.cbox(t(fx0 + 0.005), t(yy + 0.004), 0, t(fx1 - fx0 - 0.01), t(dy - 0.008), t(WALK_Z), t(0.01), "stone_cool",
                   stage=0.06, tint=g.uniform(0.4, 0.6))
            yy += 0.42
    else:
        b.box(t(fx0), t(HY), 0, t(fx1 - fx0), t(WING_END + 0.05 - HY), t(WALK_Z), "stone_cool", stage=0.06, tint=0.5)
    for rx in rows:
        for cy in COL_YS:
            OB.column(b, rx, cy, WALK_Z, BEAM_Z[0] - WALK_Z, COL_R, rng)
        b.solid("walk beam", t(rx - 0.12), t(HY), t(BEAM_Z[0]), t(rx + 0.12), t(WING_END + 0.05), t(BEAM_Z[1]), block=group)
        b.cbox(t(rx - 0.12), t(HY), t(BEAM_Z[0]), t(0.24), t(WING_END + 0.05 - HY), t(BEAM_Z[1] - BEAM_Z[0]), t(0.01), "marble",
               stage=0.5, tint=0.6)
    for ty in (HY + 0.26, WING_END - 0.25):  # tie beams across the walk at both ends, under the roof's gables
        b.solid("walk tie", t(wx0), t(ty), t(BEAM_Z[0]), t(wx1), t(ty + 0.2), t(BEAM_Z[1]), block=group)
        b.box(t(wx0), t(ty), t(BEAM_Z[0]), t(wx1 - wx0), t(0.2), t(BEAM_Z[1] - BEAM_Z[0]), "marble", stage=0.5, tint=0.55)
    b.solid("walk ceiling", t(wx0), t(HY), t(BEAM_Z[1] - 0.06), t(wx1), t(WING_END + 0.05), t(BEAM_Z[1]), block=group)
    b.box(t(wx0), t(HY), t(BEAM_Z[1] - 0.06), t(wx1 - wx0), t(WING_END + 0.05 - HY), t(0.06), "dark_wood", stage=0.55, tint=0.45)
    if side == "w":
        waves(b, (beam_in, HY + 0.3), WING_END - HY - 0.4, "y", (1, 0), BEAM_Z[0] + 0.05)
        D.shed_roof(b, inner, HY + 0.36, beam_in - inner, WING_END - 0.51 - HY, ROOF_LOW, ROOF_HIGH, rng, falls="e",
                    overhang=0.2, tiles="roof_turquoise", gable="marble", group=group)
    else:
        waves(b, (EAST_OUT + 0.12, HY + 0.3), WING_END - HY - 0.4, "y", (1, 0), BEAM_Z[0] + 0.05)
        D.tiled_roof(b, beam_in, HY + 0.36, EAST_OUT + 0.12 - beam_in, WING_END - 0.51 - HY, ROOF_LOW, 0.32, rng, along_x=False,
                     overhang=0.2, tiles="roof_turquoise", gable="marble", group=group)


def court(b, rng):
    """The court's paving: marble slabs in rows, every third a turquoise stone; a border of turquoise stone; the path
    of slabs from the court to the road."""
    x0, x1 = COURT
    b.solid("court paving", t(x0), t(HY + 0.36), 0, t(x1), t(WING_END + 0.05), t(PAVE), block="court")
    g = random.Random(b.name.replace("_lod1", "") + " court")
    if b.detail:
        nx = 8
        sx = (x1 - x0) / nx
        yy, row = HY + 0.36, 0
        while yy < WING_END + 0.04:
            dy = min(0.42, WING_END + 0.05 - yy)
            for i in range(nx):
                part = "teal_stone" if (i + row) % 3 == 0 else "marble"
                b.cbox(t(x0 + i * sx + 0.004), t(yy + 0.004), 0, t(sx - 0.008), t(dy - 0.008), t(PAVE), t(0.008), part,
                       stage=0.07, tint=g.uniform(0.4, 0.7))
            yy += 0.42
            row += 1
    else:
        b.box(t(x0), t(HY + 0.36), 0, t(x1 - x0), t(WING_END + 0.05 - HY - 0.36), t(PAVE), "marble", stage=0.07, tint=0.55)
    b.solid("court paving", t(x0), t(HY), 0, t(PATH[0] - 0.3), t(HY + 0.36), t(PAVE), block="court")
    b.solid("court paving", t(PATH[1] + 0.3), t(HY), 0, t(x1), t(HY + 0.36), t(PAVE), block="court")
    for a0, a1 in ((x0, PATH[0] - 0.3), (PATH[1] + 0.3, x1)):
        b.cbox(t(a0 + 0.004), t(HY + 0.004), 0, t(a1 - a0 - 0.008), t(0.352), t(PAVE), t(0.008), "marble", stage=0.07, tint=0.5)
    # The path from the court to the road.
    b.solid("path", t(PATH[0]), t(WING_END + 0.05), 0, t(PATH[1]), t(5.98), t(PAVE), block="path")
    yy = WING_END + 0.07
    while yy < 5.9:
        for k, cx in enumerate((PATH[0] + g.uniform(0.0, 0.02), PATH[0] + 0.3 + g.uniform(0.0, 0.01))):
            b.cbox(t(cx), t(yy), 0, t(0.28), t(min(0.3, 5.97 - yy)), t(PAVE), t(0.015), "teal_stone" if k == 1 else "stone_cool",
                   stage=0.1, tint=g.uniform(0.35, 0.65))
        yy += 0.33


def _ring(b, cx, cy, z, r, tube, part, sides, stage, tint=0.5):
    pts = [(cx + r * math.cos(2 * math.pi * i / sides), cy + r * math.sin(2 * math.pi * i / sides), z) for i in range(sides + 1)]
    b.tube_path(_T(pts), t(tube), part, sides=6 if b.detail else 4, stage=stage, tint=tint, caps=False)


def orrery(b, rng):
    """The model of the heavens: a round step of blue-grey stone with a marble top, a marble pedestal, a fixed
    bronze ring of the zodiac on three legs; the Earth a turquoise stone globe at the top of the bronze axis; four
    bronze arms turning round the axis at their own heights, each with its wandering star on a short stem (the
    Moon silver, Venus white marble, the Sun orichalc, Mars porphyry). Groups 1-4 in the loop."""
    cx, cy = ORRERY
    sides = 32 if b.detail else 12
    b.solid("orrery step", t(cx - PLAT_R), t(cy - PLAT_R), t(PAVE), t(cx + PLAT_R), t(cy + PLAT_R), t(STEP))
    b.lathe(t(cx), t(cy), t(PAVE), [(t(PLAT_R), 0), (t(PLAT_R), t(0.1)), (t(0.0), t(0.1))], "stone_cool", sides=sides, stage=0.3,
            tint=0.5)
    b.lathe(t(cx), t(cy), t(PAVE + 0.1), [(t(PLAT_R - 0.03), 0), (t(PLAT_R - 0.03), t(0.04)), (t(0.0), t(0.04))], "marble",
            sides=sides, stage=0.32, tint=0.65)
    b.prop("orrery", t(cx - PLAT_R + 0.02), t(cy - PLAT_R + 0.02), t(STEP), t(cx + PLAT_R - 0.02), t(cy + PLAT_R - 0.02),
           t(EARTH_Z + EARTH_R + 0.01))
    b.lathe(t(cx), t(cy), t(STEP), [(t(0.17), 0), (t(0.17), t(0.06)), (t(0.11), t(0.1)), (t(0.09), t(0.5)), (t(0.15), t(0.56)),
                                   (t(0.15), t(PED_TOP - STEP)), (t(0.0), t(PED_TOP - STEP))], "marble",
            sides=20 if b.detail else 8, stage=0.9, tint=0.6)
    for k in range(3):  # the zodiac ring's legs from the step's edge
        a = 2 * math.pi * k / 3 + math.pi / 6
        b.tube_path(_T([(cx + 0.56 * math.cos(a), cy + 0.56 * math.sin(a), STEP), (cx + RING_R * math.cos(a),
                                                                                  cy + RING_R * math.sin(a), RING_Z)]),
                    t(0.012), "bronze", sides=6 if b.detail else 4, stage=0.92, tint=0.45)
    _ring(b, cx, cy, RING_Z, RING_R, 0.014, "bronze", 40 if b.detail else 14, 0.92, tint=0.5)
    if b.detail:  # the twelve signs: small orichalc studs round the ring
        for k in range(12):
            a = 2 * math.pi * (k + 0.5) / 12
            p = (cx + RING_R * math.cos(a), cy + RING_R * math.sin(a), RING_Z + 0.018)
            b.obox(_T([p])[0], (t(0.012), 0, 0), (0, t(0.012), 0), (0, 0, t(0.008)), "orichalc", stage=0.93)
    b.tube_path(_T([(cx, cy, PED_TOP - 0.01), (cx, cy, EARTH_Z - EARTH_R + 0.01)]), t(0.014), "bronze", sides=8 if b.detail else 4,
                stage=0.92)  # the axis
    import bo_sculpt as K
    K.blob(b, (cx, cy, EARTH_Z), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: EARTH_R, "teal_stone",
           rings=10 if b.detail else 5, segs=14 if b.detail else 8, stage=0.93, tint=0.55)
    for k, (name, reach, z, r, part, _turns) in enumerate(STARS):
        b.loop = k + 1 if b.detail else None
        a = 2 * math.pi * k / len(STARS) + 0.4  # where each arm points at rest
        ux, uy = math.cos(a), math.sin(a)
        b.lathe(t(cx), t(cy), t(z - 0.02), [(t(0.024), 0), (t(0.024), t(0.04)), (t(0.0), t(0.04))], "bronze",
                sides=10 if b.detail else 5, stage=0.93, tint=0.5)  # its collar on the axis
        b.tube_path(_T([(cx + 0.02 * ux, cy + 0.02 * uy, z), (cx + reach * ux, cy + reach * uy, z),
                        (cx + reach * ux, cy + reach * uy, z + 0.05 - r * 0.5)]), t(0.01), "bronze",
                    sides=6 if b.detail else 4, stage=0.93, tint=0.5)
        K.blob(b, (cx + reach * ux, cy + reach * uy, z + 0.05 + r * 0.4), (1, 0, 0), (0, 1, 0), (0, 0, 1),
               lambda u, v, w, r=r: r, part, rings=8 if b.detail else 4, segs=12 if b.detail else 6, stage=0.94, tint=0.55)
    b.loop = None


def orrery_pose(time):
    """Each arm goes round the axis its own number of turns in the loop (the Moon fastest, Mars slowest)."""
    from mathutils import Matrix, Vector
    cx, cy = ORRERY
    pivot = Vector((t(cx), -t(cy), 0.0))
    f = (time % PERIOD) / PERIOD
    return {k + 1: Matrix.Translation(pivot) @ Matrix.Rotation(-2 * math.pi * turns * f, 4, "Z") @ Matrix.Translation(-pivot)
            for k, (_n, _r, _z, _s, _p, turns) in enumerate(STARS)}


@makes("water")
def pool(b, rng):
    """East of the path: a round basin of blue-grey stone, water in it, an orichalc shell on a marble post at its
    north rim (ch. 6: water by the building)."""
    import bo_sculpt as K
    bx, by, br = POOL
    sides = 32 if b.detail else 12
    b.solid("basin", t(bx - br), t(by - br), t(PAVE), t(bx + br), t(by + br), t(PAVE + 0.36))
    b.lathe(t(bx), t(by), t(PAVE), [(t(br), 0), (t(br), t(0.36)), (t(br - 0.09), t(0.36)), (t(br - 0.09), t(0.1)),
                                    (t(0.0), t(0.1))], "stone_cool", sides=sides, stage=0.3, tint=0.55)
    b.lathe(t(bx), t(by), t(PAVE + 0.1), [(t(br - 0.09), 0), (t(br - 0.09), t(0.2)), (t(0.0), t(0.2))], "water", sides=sides,
            stage=0.95)
    b.prop("shell spout", t(bx - 0.12), t(by - br - 0.04), t(PAVE + 0.36), t(bx + 0.12), t(by - br + 0.2), t(PAVE + 0.89))
    b.lathe(t(bx), t(by - br + 0.05), t(PAVE + 0.36), [(t(0.05), 0), (t(0.05), t(0.36)), (t(0.0), t(0.36))], "marble",
            sides=10 if b.detail else 5, stage=0.9)
    K.revolve(b, (bx, by - br + 0.09, PAVE + 0.77), (0.0, 1.0, -0.5), [(0.0, 0.0), (0.1, 0.02), (0.11, 0.05), (0.0, 0.06)],
              "orichalc", sides=12 if b.detail else 6, stage=0.92, tint=0.6)


@makes("plant")
def green(b, rng):
    """A cypress in the south-west corner, laurels in pots at the walks' south ends, ivy on the hall's west end."""
    P.cypress(b, rng, 0.55, 5.56, z=0.02, h=2.6)
    for px in (1.6, 4.4):
        D.potted_plant(b, px, 5.4, scale=0.5, rng=rng, z=0.0, name="laurel %.1f" % px, bloom=None)
    if b.detail:
        D.ivy(b, HALL[0], 0.5, 0.45, BASE, BASE + 2.0, rng, along_x=False, out=-1)


@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("plant", "soil")
def story(b, rng, name):
    """In the south-east corner (x 4.2-5.95, y 5.15-5.95), in sight of the camera."""
    if name == "dioptra":
        dioptra(b, rng)
    elif name == "collection":
        collection(b, rng)
    else:
        herbs(b, rng)


def dioptra(b, rng):
    """A sighting instrument on a wooden tripod: a bronze column, a half circle of degrees standing on it, a bar with
    two sights pivoted at its middle and aimed up at the sky."""
    sx, sy = 5.1, 5.55
    head = 1.05
    b.prop("dioptra", t(sx - 0.42), t(sy - 0.4), 0, t(sx + 0.42), t(sy + 0.4), t(head + 0.5))
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        b.tube_path(_T([(sx + 0.36 * math.cos(a), sy + 0.34 * math.sin(a), 0.022), (sx + 0.04 * math.cos(a), sy + 0.04 * math.sin(a),
                                                                                   head - 0.04)]),
                    t(0.02), "wood", sides=6 if b.detail else 4, stage=0.9, tint=0.5)
    b.lathe(t(sx), t(sy), t(head - 0.06), [(t(0.06), 0), (t(0.06), t(0.05)), (t(0.025), t(0.08)), (t(0.025), t(0.2)),
                                           (t(0.0), t(0.2))], "bronze", sides=12 if b.detail else 5, stage=0.92, tint=0.5)
    pz = head + 0.14 + 0.16
    arc = [(sx + 0.16 * math.cos(math.pi * i / 12), sy + 0.0, head + 0.14 + 0.16 * math.sin(math.pi * i / 12)) for i in range(13)]
    b.tube_path(_T(arc), t(0.008), "bronze", sides=6 if b.detail else 4, stage=0.93, tint=0.45, caps=True)
    b.tube_path(_T([(sx, sy, head + 0.13), (sx, sy, pz)]), t(0.008), "bronze", sides=5, stage=0.93)
    a = math.radians(40)  # the bar aimed 40 degrees up to the north-west
    d = (-math.cos(a) * 0.7, -math.cos(a) * 0.7, math.sin(a))
    dl = math.sqrt(sum(v * v for v in d))
    d = tuple(v / dl for v in d)
    p0 = (sx - d[0] * 0.24, sy - d[1] * 0.24, pz - d[2] * 0.24)
    p1 = (sx + d[0] * 0.24, sy + d[1] * 0.24, pz + d[2] * 0.24)
    b.tube_path(_T([p0, p1]), t(0.012), "bronze", sides=6 if b.detail else 4, stage=0.94, tint=0.6)
    if b.detail:
        for p in (p0, p1):  # the two sights: small plates across the bar
            b.obox(_T([p])[0], (t(0.025), t(-0.025), 0.0), (t(d[0] * 0.003), t(d[1] * 0.003), t(d[2] * 0.003)), (0.0, 0.0, t(0.03)),
                   "orichalc", stage=0.95)


def collection(b, rng):
    """A marble table of the curators' things: a great scallop shell standing on it, an amphora, a dark stone
    fallen from the sky on a bronze stand, and a little tablet of the list."""
    import bo_sculpt as K
    x0, y0, x1, y1 = 4.56, 5.3, 5.86, 5.78
    zt = 0.72
    b.solid("collection table", t(x0), t(y0), 0, t(x1), t(y1), t(zt))
    for lx in (x0 + 0.04, x1 - 0.16):
        b.cbox(t(lx), t(y0 + 0.06), 0, t(0.12), t(y1 - y0 - 0.12), t(zt - 0.06), t(0.012), "marble", stage=0.6, tint=0.55)
    b.cbox(t(x0), t(y0), t(zt - 0.06), t(x1 - x0), t(y1 - y0), t(0.06), t(0.01), "marble", stage=0.62, tint=0.7)
    sx, sy = x0 + 0.28, y0 + 0.24  # the shell, its hinge in a little marble foot
    b.prop("great shell", t(sx - 0.26), t(sy - 0.08), t(zt), t(sx + 0.26), t(sy + 0.08), t(zt + 0.34))
    b.box(t(sx - 0.06), t(sy - 0.05), t(zt), t(0.12), t(0.1), t(0.05), "marble", stage=0.94, tint=0.6)
    RF.shell_fan(b, sx, sy, zt + 0.05, 0.27, normal=(0, 1), part="marble", stage=0.95, ribs=11 if b.detail else 5, tint=0.85)
    ax, ay = x0 + 0.72, y0 + 0.22  # the amphora on a ring stand
    b.prop("amphora", t(ax - 0.14), t(ay - 0.14), t(zt), t(ax + 0.14), t(ay + 0.14), t(zt + 0.62))
    b.lathe(t(ax), t(ay), t(zt), [(t(0.07), 0), (t(0.07), t(0.04)), (t(0.0), t(0.04))], "bronze", sides=10 if b.detail else 5,
            stage=0.94, tint=0.5)
    b.lathe(t(ax), t(ay), t(zt + 0.02), [(t(0.0), 0), (t(0.03), 0), (t(0.09), t(0.12)), (t(0.13), t(0.3)), (t(0.12), t(0.42)),
                                         (t(0.06), t(0.5)), (t(0.04), t(0.6)), (t(0.05), t(0.6)), (t(0.0), t(0.6))],
            "orange_clay", sides=16 if b.detail else 6, stage=0.95, tint=0.55)
    if b.detail:
        for s in (-1, 1):  # its handles
            b.tube_path(_T([(ax + s * 0.04, ay, zt + 0.56), (ax + s * 0.1, ay, zt + 0.55), (ax + s * 0.11, ay, zt + 0.46)]),
                        t(0.012), "orange_clay", sides=5, stage=0.95)
        b.lathe(t(ax), t(ay), t(zt + 0.3), [(t(0.131), 0), (t(0.131), t(0.06)), (t(0.0), t(0.06))], "black_glaze", sides=16,
                stage=0.955)  # a black band round its belly
    mx, my = x0 + 1.08, y0 + 0.24  # the stone from the sky on a bronze tripod stand
    b.prop("sky stone", t(mx - 0.12), t(my - 0.12), t(zt), t(mx + 0.12), t(my + 0.12), t(zt + 0.3))
    b.lathe(t(mx), t(my), t(zt), [(t(0.09), 0), (t(0.09), t(0.02)), (t(0.03), t(0.04)), (t(0.03), t(0.12)), (t(0.07), t(0.14)),
                                  (t(0.0), t(0.14))], "bronze", sides=10 if b.detail else 5, stage=0.94, tint=0.45)
    g = random.Random(b.name + " stone")
    bumps = [(g.uniform(0, 6.3), g.uniform(-1, 1), g.uniform(0.75, 1.15)) for _ in range(7)]

    def rock(u, v, w):
        rr = 0.085
        for a, c, k in bumps:
            rr *= 1.0 + 0.08 * (k - 1.0) * math.cos(3 * u + a) * math.sin(2 * w + c) if b.detail else 1.0
        return rr
    K.blob(b, (mx, my, zt + 0.21), (1, 0, 0), (0, 1, 0), (0, 0, 1), rock, "iron", rings=8 if b.detail else 4,
           segs=12 if b.detail else 6, stage=0.95, tint=0.2)


def herbs(b, rng):
    """Two raised beds of boards filled with earth, herbs and shrubs growing in them, a wooden label at each."""
    import bo_garden as GA
    beds = ((4.58, 5.25, 5.18, 5.85), (5.26, 5.25, 5.86, 5.85))
    kinds = (("rosemary", "myrtle", "rosemary"), ("box", "rosemary", "myrtle"))
    for k, (x0, y0, x1, y1) in enumerate(beds):
        h = 0.3
        b.solid("herb bed", t(x0), t(y0), 0, t(x1), t(y1), t(h))
        b.box(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(h - 0.02), "wood", stage=0.9, tint=0.5)
        b.box(t(x0 + 0.04), t(y0 + 0.04), t(h - 0.03), t(x1 - x0 - 0.08), t(y1 - y0 - 0.08), t(0.04), "soil", stage=0.91, tint=0.5)
        for j, kind in enumerate(kinds[k]):
            px = x0 + 0.13 + j * (x1 - x0 - 0.26) / 2
            py = y0 + 0.15 + 0.23 * (j % 2)
            GA.shrub(b, px, py, h + 0.01, 0.2, kind, rng, name="herb %d %d" % (k, j))
        lx = (x0 + x1) / 2  # the label on a peg at the bed's south edge
        b.prop("herb label %d" % k, t(lx - 0.075), t(y1 - 0.07), t(h), t(lx + 0.075), t(y1 - 0.028), t(h + 0.21))
        b.box(t(lx - 0.01), t(y1 - 0.06), t(h), t(0.02), t(0.02), t(0.2), "wood", stage=0.95, tint=0.45)
        b.box(t(lx - 0.07), t(y1 - 0.065), t(h + 0.13), t(0.14), t(0.03), t(0.07), "wood", stage=0.95, tint=0.7)
        if b.detail:
            import bo_letters as LT
            word = ("ΛΙΒΑΝΩΤΙΣ", "ΠΥΞΟΣ")[k]  # rosemary, box
            LT.write(b, word, lx - LT.text_width(word, 0.016) / 2, h + 0.155, 0.016, y1 - 0.035, part="black_paint", stage=0.96)


def build(b, rng, story_name, room):
    hall(b, rng, room)
    walk(b, rng, "w")
    walk(b, rng, "e")
    court(b, rng)
    orrery(b, rng)
    pool(b, rng)
    green(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 30)
    b.scaffold(height=t(4.0))
    if not b.detail:
        return
    b.loop_anim = (PERIOD, orrery_pose)
    b.loop_allow = ("orrery",)
