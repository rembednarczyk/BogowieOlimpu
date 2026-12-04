"""The laboratory (Laboratory; P:11-12, docs/gameplay/15-atlantyda.md; docs/STYL-BUDOWLI.md ch. 63).

Mechanics unchanged (data/buildings.json, data/building_stats.json): an Atlantean building, 4x4 by a road, 9
workers, a risk of fire (B 8 to O 20), no risk of falling down, no appeal; inventors trained at the inventors'
workshop come to it and walk the streets from it (science: technology); Apollo sanctifies it. Pattern (S-008,
eZeus, analysis only): one image of the building and a work overlay. Our own (common knowledge, no shapes taken):
the engineers of Alexandria, Ctesibius and Hero: Hero's ball turned by steam from a cauldron over a fire (the
aeolipile), the water wheel turning toothed wheels (Vitruvius), the screw that lifts water (Archimedes), the water
clock with a float and a pointer (Ctesibius), the water organ (hydraulis). Atlantis (ch. 6): marble, sea turquoise
tiles, orichalc on the door and the columns' necks, waves for ornament, water by the building.

The laboratory (8 x 8 m, x east, y south, the camera from the south-east): a hall of marble ashlar along the north
under turquoise tiles, its ridge east-west, a shell of orichalc in its east gable. West of the court an open
workshop under a turquoise gable roof on six Atlantean columns: the inventors' bench of gears and instruments and
Hero's ball spinning over its fire (the work loop). In the court a paving of marble and turquoise stone; east of
it a flume of stone fed by an orichalc shell, a water wheel turning in it, its axle driving a great toothed wheel
and a pinion above (the work loop). The story in the south-east corner, a cypress in the south-west.
"""
import math
import random

import bo_detail as D
import bo_observatory as OB
import bo_palace as P
import bo_refinery as RF
import bo_university as UN
from bo_asset import makes
from bo_detail import t

BASE = 0.3  # the hall's floor
HALL = (0.4, 0.4, 7.2, 2.4)  # the hall's walls (m): x, y, w, d
THICK = 0.36
WALL_H = 3.0
TOP = BASE + WALL_H
RISE = 0.7
OVER = 0.32
DOOR_W, DOOR_H = 1.2, 2.2
HY = HALL[1] + HALL[3]  # the hall's front face (2.8)
PATH = (3.6, 4.4)
PAVE = 0.14  # the court's paving: slabs of the stones' own 14 cm (R-019)
COURT = (2.95, 6.22, 6.5)  # x0, x1, y1
# The open workshop: its floor, its two rows of columns, their beams, its roof.
SHED = (0.42, 3.4, 2.86, 6.3)
SHED_COLS = (0.62, 2.66)
SHED_YS = (3.75, 4.85, 5.95)
SHED_BEAM = (2.1, 2.34)
SHED_ROOF = (0.48, 3.52, 2.36, 2.7)  # x, y, w, d of the roof's walls
# The flume and its wheel; the gear train west of it.
FLUME = (6.3, 7.3, 3.3, 6.4)  # outer x0, x1, y0, y1
FL_WALL, FL_FLOOR, FL_TOP, FL_WATER = 0.12, 0.12, 0.55, 0.42
AXLE = (5.0, 0.84)  # the wheel's axle (y, z), along x
WHEEL_X = (6.6, 7.0)
WHEEL_R = 0.62
GEAR_X = 5.75
GEAR = (0.44, 24)  # the great wheel's pitch radius and teeth
PINION = (0.22, 12)
PINION_Z = AXLE[1] + GEAR[0] + PINION[0]
TOOTH = 0.05  # how far a tooth stands out of the pitch circle
FRAMES = (5.49, 6.01)  # the gear frame's two trestles' x (their middles)
# Hero's ball in the workshop.
AEOL = (1.95, 4.8)
AEOL_Z = 1.0  # its axis over the floor
BENCH = (0.8, 3.95, 1.4, 5.65)
PERIOD = 8.0
STORIES = {"screw": "śruba wodna: śruba Archimedesa podnosi wodę z kadzi do koryta na kozłach, korba u góry",
           "clock": "zegar wodny: woda kapie ze zbiornika do brązowego naczynia, pływak z figurką wskazuje godzinę na kolumnie",
           "organ": "organy wodne: marmurowa podstawa ze zbiornikiem, skrzynia z rzędem brązowych piszczałek, klawisze i dwie pompy"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def hall(b, rng, room):
    """The hall of the inventors: marble ashlar, a door in an orichalc frame on the court, two windows beside it,
    one in each end wall; the roof along x, an orichalc shell in the east gable; steps up to the door."""
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="marble", block=(0.5, 0.28),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)],
         windows=[("s", 1.3, 0.5, 1.0, 0.9), ("s", w - 1.3 - 0.5, 0.5, 1.0, 0.9),
                  ("e", "mid", 0.45, 1.2, 0.7), ("w", "mid", 0.45, 1.2, 0.7)], wreath=True, ornate=True)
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
    RF.shell_fan(b, x + w, y + d / 2, TOP + 0.08, 0.36, normal=(1, 0), stage=0.88, ribs=9 if b.detail else 5)
    UN.waves(b, (x + w, y + 0.2), d - 0.4, "y", (1, 0), BASE + 2.2)  # under the east gable
    UN.waves(b, (dx1 + 0.3, HY), 1.0, "x", (0, 1), BASE + 2.45)  # on the front, either side of the door
    UN.waves(b, (dx0 - 1.3, HY), 1.0, "x", (0, 1), BASE + 2.45)


def workshop(b, rng):
    """West of the court the open workshop: a floor of flags, two rows of three Atlantean columns under marble
    beams, tie beams under the gables, a ceiling of dark boards and a gable roof of turquoise tiles along y."""
    D.workshop_floor(b, *SHED, rng)
    group = "workshop"
    y0, y1 = SHED_ROOF[1] - 0.02, SHED_ROOF[1] + SHED_ROOF[3] + 0.02
    with b.raised(t(D.FLOOR)):
        for cx in SHED_COLS:
            for cy in SHED_YS:
                OB.column(b, cx, cy, 0.0, SHED_BEAM[0] - D.FLOOR, 0.1, rng)
    for cx in SHED_COLS:
        b.solid("workshop beam", t(cx - 0.12), t(y0), t(SHED_BEAM[0]), t(cx + 0.12), t(y1), t(SHED_BEAM[1]), block=group)
        b.cbox(t(cx - 0.12), t(y0), t(SHED_BEAM[0]), t(0.24), t(y1 - y0), t(SHED_BEAM[1] - SHED_BEAM[0]), t(0.01), "marble",
               stage=0.5, tint=0.6)
    wx0, wx1 = SHED_COLS[0] + 0.12, SHED_COLS[1] - 0.12
    for ty in (y0 + 0.2, y1 - 0.4):  # tie beams across at both ends, under the gables
        b.solid("workshop tie", t(wx0), t(ty), t(SHED_BEAM[0]), t(wx1), t(ty + 0.2), t(SHED_BEAM[1]), block=group)
        b.box(t(wx0), t(ty), t(SHED_BEAM[0]), t(wx1 - wx0), t(0.2), t(SHED_BEAM[1] - SHED_BEAM[0]), "marble", stage=0.5, tint=0.55)
    b.solid("workshop ceiling", t(wx0), t(y0), t(SHED_BEAM[1] - 0.06), t(wx1), t(y1), t(SHED_BEAM[1]), block=group)
    b.box(t(wx0), t(y0), t(SHED_BEAM[1] - 0.06), t(wx1 - wx0), t(y1 - y0), t(0.06), "dark_wood", stage=0.55, tint=0.45)
    UN.waves(b, (SHED_COLS[1] + 0.12, y0 + 0.3), y1 - y0 - 0.6, "y", (1, 0), SHED_BEAM[0] + 0.05)
    x, y, w, d = SHED_ROOF
    D.tiled_roof(b, x, y, w, d, SHED_BEAM[1], 0.42, rng, along_x=False, overhang=0.2, tiles="roof_turquoise", gable="marble",
                 group=group)


def court(b, rng):
    """The court's paving: marble slabs in rows, every third a turquoise stone; the path of slabs to the road."""
    x0, x1, cy1 = COURT
    g = random.Random(b.name.replace("_lod1", "") + " court")
    b.solid("court paving", t(x0), t(HY + 0.36), 0, t(x1), t(cy1), t(PAVE), block="court")
    if b.detail:
        nx = 9
        sx = (x1 - x0) / nx
        yy, row = HY + 0.36, 0
        while yy < cy1 - 0.01:
            dy = min(0.42, cy1 - yy)
            for i in range(nx):
                part = "teal_stone" if (i + row) % 3 == 0 else "marble"
                b.cbox(t(x0 + i * sx + 0.004), t(yy + 0.004), 0, t(sx - 0.008), t(dy - 0.008), t(PAVE), t(0.008), part,
                       stage=0.07, tint=g.uniform(0.4, 0.7))
            yy += 0.42
            row += 1
    else:
        b.box(t(x0), t(HY + 0.36), 0, t(x1 - x0), t(cy1 - HY - 0.36), t(PAVE), "marble", stage=0.07, tint=0.55)
    for a0, a1 in ((x0, PATH[0] - 0.3), (PATH[1] + 0.3, x1)):  # beside the steps
        b.solid("court paving", t(a0), t(HY), 0, t(a1), t(HY + 0.36), t(PAVE), block="court")
        b.cbox(t(a0 + 0.004), t(HY + 0.004), 0, t(a1 - a0 - 0.008), t(0.352), t(PAVE), t(0.008), "marble", stage=0.07, tint=0.5)
    b.solid("path", t(PATH[0]), t(cy1), 0, t(PATH[1]), t(7.98), t(PAVE), block="path")
    yy = cy1 + 0.02
    while yy < 7.9:
        for k, cx in enumerate((PATH[0] + 0.02 + g.uniform(0.0, 0.02), PATH[0] + 0.41 + g.uniform(0.0, 0.01))):
            b.cbox(t(cx), t(yy), 0, t(0.36), t(min(0.3, 7.97 - yy)), t(PAVE), t(0.015), "teal_stone" if k == 1 else "stone_cool",
                   stage=0.1, tint=g.uniform(0.35, 0.65))
        yy += 0.33


@makes("water")
def flume(b, rng):
    """East of the court a flume of blue-grey stone (walls 12 cm, 55 cm high) running south from the hall, water in
    it; at its north end an orichalc spout bent over the flume's end on a marble post pours a strong stream into it
    (running while the laboratory works, spray where it falls, ripples spreading); the water ripples and sprays at
    the wheel too; bearing blocks on its walls carry the wheel's axle."""
    x0, x1, y0, y1 = FLUME
    k = FL_WALL
    for name, box in (("flume floor", (x0, y0, 0, x1, y1, FL_FLOOR)), ("flume wall w", (x0, y0, FL_FLOOR, x0 + k, y1, FL_TOP)),
                      ("flume wall e", (x1 - k, y0, FL_FLOOR, x1, y1, FL_TOP)),
                      ("flume end n", (x0 + k, y0, FL_FLOOR, x1 - k, y0 + k, FL_TOP)),
                      ("flume end s", (x0 + k, y1 - k, FL_FLOOR, x1 - k, y1, FL_TOP))):
        b.solid(name, *(t(v) for v in box), block="flume")
        b.cbox(t(box[0]), t(box[1]), t(box[2]), t(box[3] - box[0]), t(box[4] - box[1]), t(box[5] - box[2]), t(0.012),
               "stone_cool", stage=0.2, tint=0.5 if "wall" in name else 0.42)
    b.box(t(x0 + k), t(y0 + k), t(FL_FLOOR), t(x1 - x0 - 2 * k), t(y1 - y0 - 2 * k), t(FL_WATER - FL_FLOOR - 0.004), "water",
          stage=0.95)
    for wx in (x0, x1 - k):  # the bearings: a marble block on each wall, the axle in a bronze collar
        b.prop("wheel bearing %.1f" % wx, t(wx), t(AXLE[0] - 0.09), t(FL_TOP), t(wx + k), t(AXLE[0] + 0.09), t(AXLE[1] + 0.06))
        b.cbox(t(wx), t(AXLE[0] - 0.09), t(FL_TOP), t(k), t(0.18), t(AXLE[1] - FL_TOP - 0.04), t(0.01), "marble", stage=0.6, tint=0.6)
        b.cbox(t(wx + 0.01), t(AXLE[0] - 0.06), t(AXLE[1] - 0.05), t(k - 0.02), t(0.12), t(0.11), t(0.01), "bronze", stage=0.62)
    sx, sy = (x0 + x1) / 2, y0 - 0.16  # the spout: a marble post, an orichalc pipe bent over the flume's end
    b.prop("spout post", t(sx - 0.1), t(sy - 0.1), 0, t(sx + 0.1), t(y0), t(0.84))
    b.lathe(t(sx), t(sy), 0, [(t(0.09), 0), (t(0.09), t(0.08)), (t(0.06), t(0.12)), (t(0.06), t(0.8)), (t(0.08), t(0.84)),
                              (t(0.0), t(0.84))], "marble", sides=12 if b.detail else 5, stage=0.6, tint=0.6)
    mouth = (sx, y0 + 0.24, 0.95)
    b.prop("spout pipe", t(sx - 0.08), t(sy - 0.08), t(0.84), t(sx + 0.08), t(mouth[1] + 0.06), t(1.26))
    b.lathe(t(sx), t(sy), t(0.84), [(t(0.06), 0), (t(0.06), t(0.03)), (t(0.045), t(0.06)), (t(0.0), t(0.06))], "orichalc",
            sides=12 if b.detail else 6, stage=0.9, tint=0.55)  # its collar on the post
    arc = [(sx, sy, 0.88), (sx, sy, 1.05)]
    for i_ in range(1, 9):  # the gooseneck: up, over and down towards the water
        a_ = math.pi * i_ / 8
        arc.append((sx, sy + 0.2 - 0.2 * math.cos(a_), 1.05 + 0.15 * math.sin(a_)))
    arc.append((sx, mouth[1] - 0.005, mouth[2] + 0.03))
    b.tube_path(_T(arc), t(0.03), "orichalc", sides=10 if b.detail else 5, stage=0.92, tint=0.6)
    import bo_sculpt as K
    K.revolve(b, (sx, mouth[1] - 0.01, mouth[2] + 0.04), (0.0, 0.25, -0.97), [(0.03, 0.0), (0.04, 0.03), (0.055, 0.06), (0.05, 0.065)],
              "orichalc", sides=12 if b.detail else 6, stage=0.93, tint=0.65)  # its flared mouth
    if b.detail:  # a little shell over the bend (ch. 6)
        RF.shell_fan(b, sx, sy + 0.2, 1.17, 0.09, normal=(1, 0), stage=0.94, ribs=7)
    land = _pour(b, (sx, mouth[1] + 0.005, mouth[2] - 0.03), (0.0, 0.55, -0.15), FL_WATER, 0.04, spray=20)
    # The water's face: rippling where the spout falls in, and at the wheel where its paddles strike it.
    ay = AXLE[0]
    wx = (WHEEL_X[0] + WHEEL_X[1]) / 2
    _sheet(b, x0 + k, y0 + k, x1 - k, ay - 0.7, FL_WATER, ((land[0], land[1]), 1, 0.0, 0.0))
    _sheet(b, x0 + k, ay - 0.7, x1 - k, y1 - k, FL_WATER, ((wx, ay), 2, 0.3, math.pi / 2))
    if b.detail:  # spray thrown up where the paddles dip in and come out
        for dy in (-0.32, 0.32):
            b.spray((t(wx), t(ay + dy), t(FL_WATER + 0.004)), random.Random(b.name + " wheel %.2f" % dy), n=16, size=0.012,
                    up=(0.6, 1.2), out=(0.1, 0.3))


def _x_ring(b, x, cy, cz, r, tube, part, n, stage, tint=0.5):
    pts = [(x, cy + r * math.cos(2 * math.pi * i / n), cz + r * math.sin(2 * math.pi * i / n)) for i in range(n + 1)]
    b.tube_path(_T(pts), t(tube), part, sides=6 if b.detail else 4, stage=stage, tint=tint, caps=False)


def _x_disc(b, x0, x1, cy, cz, r, part, sides, stage, tint=0.5):
    import bo_sculpt as K
    K.revolve(b, (x0, cy, cz), (1.0, 0.0, 0.0), [(0.0, 0.0), (r, 0.0), (r, x1 - x0), (0.0, x1 - x0)], part, sides=sides,
              stage=stage, tint=tint)


def gear(b, x, cy, cz, r, n, width, phase, part="bronze", stage=0.9):
    """A toothed wheel on an axle along x: a bronze disc with a hub, `n` square teeth round it (the pitch circle `r`),
    the first at `phase` (radians, in the y-z plane)."""
    _x_disc(b, x - width / 2, x + width / 2, cy, cz, r - TOOTH * 0.6, part, 32 if b.detail else 10, stage)
    _x_disc(b, x - width, x + width, cy, cz, 0.07, part, 12 if b.detail else 6, stage)
    if not b.detail:
        _x_disc(b, x - width / 2 + 0.005, x + width / 2 - 0.005, cy, cz, r + TOOTH * 0.4, part, 12, stage)
        return
    for k in range(n):
        a = phase + 2 * math.pi * k / n
        ca, sa = math.cos(a), math.sin(a)
        c = (x, cy + ca * r, cz + sa * r)
        hw = math.pi * r / n * 0.48
        b.obox(_T([c])[0], (t(width / 2), 0.0, 0.0), (0.0, t(ca * TOOTH), t(sa * TOOTH)), (0.0, t(-sa * hw), t(ca * hw)), part,
               stage=stage, tint=0.55)


def wheel_works(b, rng):
    """The water wheel in the flume (eight spokes, two rims, twelve paddles dipping into the water) on an oak axle
    running west over the flume's wall to the gear frame; on it the great toothed wheel (24 teeth), above it the
    pinion (12 teeth) on its own axle: the wheel turns once, the pinion twice the other way. Two trestles of oak
    with bronze bearings carry both axles. Groups 1 (the wheel, its axle, the great wheel) and 2 (the pinion)."""
    ay, az = AXLE
    py0, py1 = ay - 0.6, ay + 0.6
    b.prop("water wheel", t(WHEEL_X[0] - 0.05), t(ay - WHEEL_R - 0.04), t(FL_FLOOR), t(WHEEL_X[1] + 0.05),
           t(ay + WHEEL_R + 0.04), t(az + WHEEL_R + 0.04))
    b.prop("gear train", t(FRAMES[0] - 0.08), t(py0), t(PAVE), t(FRAMES[1] + 0.08), t(py1), t(PINION_Z + PINION[0] + TOOTH + 0.12))
    # The trestles: two posts each side of the axles, a bearing block for each axle between them, a cap.
    for fx in FRAMES:
        for sy in (-1, 1):
            b.box(t(fx - 0.04), t(ay + sy * 0.18 - 0.04), t(PAVE), t(0.08), t(0.08), t(PINION_Z + 0.2 - PAVE), "wood", stage=0.5,
                  tint=0.45)
        for z in (az, PINION_Z):
            b.box(t(fx - 0.05), t(ay - 0.14), t(z - 0.06), t(0.1), t(0.28), t(0.12), "wood", stage=0.52, tint=0.55)
        b.box(t(fx - 0.06), t(ay - 0.24), t(PINION_Z + 0.2), t(0.12), t(0.48), t(0.06), "wood", stage=0.54, tint=0.5)
        for sy in (-1, 1):  # a brace from each post's foot outward, so the trestle stands
            b.tube_path(_T([(fx, ay + sy * 0.5, PAVE + 0.02), (fx, ay + sy * 0.2, PAVE + 0.9)]), t(0.025), "wood",
                        sides=6 if b.detail else 4, stage=0.5, tint=0.4)
    b.loop = 1 if b.detail else None
    _x_disc(b, FRAMES[0] - 0.1, FLUME[1] - 0.02, ay, az, 0.04, "wood", 10 if b.detail else 5, 0.8)  # the wheel's axle
    n_sp = 8
    for x in WHEEL_X:  # two rims and their spokes
        _x_ring(b, x, ay, az, WHEEL_R - 0.08, 0.025, "dark_wood", 32 if b.detail else 12, 0.8, tint=0.45)
        for k in range(n_sp):
            a = 2 * math.pi * k / n_sp
            b.tube_path(_T([(x, ay + 0.05 * math.cos(a), az + 0.05 * math.sin(a)),
                            (x, ay + (WHEEL_R - 0.09) * math.cos(a), az + (WHEEL_R - 0.09) * math.sin(a))]), t(0.02), "wood",
                        sides=6 if b.detail else 4, stage=0.8, tint=0.5)
        _x_disc(b, x - 0.04, x + 0.04, ay, az, 0.08, "dark_wood", 12 if b.detail else 6, 0.8, tint=0.4)  # the hub
    for k in range(12 if b.detail else 8):  # the paddles across both rims
        a = 2 * math.pi * (k + 0.5) / (12 if b.detail else 8)
        ca, sa = math.cos(a), math.sin(a)
        rm = WHEEL_R - 0.1
        c = ((WHEEL_X[0] + WHEEL_X[1]) / 2, ay + ca * rm, az + sa * rm)
        b.obox(_T([c])[0], (t((WHEEL_X[1] - WHEEL_X[0]) / 2 + 0.02), 0.0, 0.0), (0.0, t(ca * 0.1), t(sa * 0.1)),
               (0.0, t(-sa * 0.035), t(ca * 0.035)), "wood", stage=0.82, tint=0.55)
    half = math.pi / GEAR[1]
    gear(b, GEAR_X, ay, az, GEAR[0], GEAR[1], 0.07, math.pi / 2 + half)  # a gap at its top
    b.loop = 2 if b.detail else None
    _x_disc(b, FRAMES[0] - 0.1, FRAMES[1] + 0.1, ay, PINION_Z, 0.03, "wood", 10 if b.detail else 5, 0.8)
    gear(b, GEAR_X, ay, PINION_Z, PINION[0], PINION[1], 0.07, -math.pi / 2)  # a tooth at its foot, in the gap
    b.loop = None


@makes("fire")
def aeolipile(b, rng):
    """In the workshop Hero's ball: a round stone hearth with a fire of charcoal, a bronze cauldron over it on three
    legs, two bronze pipes from its lid up to the ball's pivots; the ball spins on them, steam driving it out of two
    bent nozzles. Group 3."""
    cx, cy = AEOL
    with b.raised(t(D.FLOOR)):
        b.prop("aeolipile", t(cx - 0.32), t(cy - 0.32), 0, t(cx + 0.32), t(cy + 0.32), t(AEOL_Z + 0.2))
        sides = 24 if b.detail else 8
        b.lathe(t(cx), t(cy), 0, [(t(0.3), 0), (t(0.3), t(0.3)), (t(0.22), t(0.3)), (t(0.22), t(0.12)), (t(0.0), t(0.12))],
                "stone", sides=sides, stage=0.4, tint=0.45)
        b.lathe(t(cx), t(cy), t(0.12), [(t(0.22), 0), (t(0.22), t(0.03)), (t(0.0), t(0.03))], "embers", sides=sides, stage=0.95)
        if b.detail:
            import bo_foundry as FO
            FO.flames(b, cx, cy, 0.15, 0.13, 0.1, (0.12, 0.22), 6, (None, None), "aeolipile")
        for k in range(3):  # the cauldron's legs from the hearth's rim
            a = 2 * math.pi * k / 3 + 0.3
            b.tube_path(_T([(cx + 0.26 * math.cos(a), cy + 0.26 * math.sin(a), 0.3), (cx + 0.17 * math.cos(a), cy + 0.17 * math.sin(a),
                                                                                     0.46)]),
                        t(0.012), "bronze", sides=6 if b.detail else 4, stage=0.9, tint=0.45)
        b.lathe(t(cx), t(cy), t(0.4), [(t(0.0), 0), (t(0.12), 0), (t(0.18), t(0.08)), (t(0.19), t(0.18)), (t(0.16), t(0.25)),
                                       (t(0.05), t(0.27)), (t(0.0), t(0.27))], "bronze", sides=20 if b.detail else 8, stage=0.9,
                tint=0.5)
        for s in (-1, 1):  # the pipes up to the pivots
            px = cx + s * 0.15
            b.tube_path(_T([(px, cy, 0.62), (px, cy, AEOL_Z + 0.03)]), t(0.014), "bronze", sides=6 if b.detail else 4, stage=0.9)
            b.tube_path(_T([(px, cy, AEOL_Z + 0.03), (px, cy, AEOL_Z + 0.06)]), t(0.022), "bronze", sides=6 if b.detail else 4,
                        stage=0.9)
        b.loop = 3 if b.detail else None
        import bo_sculpt as K
        K.blob(b, (cx, cy, AEOL_Z + 0.03), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.1, "bronze",
               rings=10 if b.detail else 5, segs=14 if b.detail else 8, stage=0.92, tint=0.6)
        _x_disc(b, cx - 0.15, cx + 0.15, cy, AEOL_Z + 0.03, 0.012, "bronze", 6, 0.92)  # its pivots in the pipes
        for s in (-1, 1):  # the nozzles, out of the ball and bent opposite ways
            b.tube_path(_T([(cx, cy + s * 0.09, AEOL_Z + 0.03), (cx, cy + s * 0.17, AEOL_Z + 0.03),
                            (cx, cy + s * 0.18, AEOL_Z + 0.03 + s * 0.07)]), t(0.011), "orichalc",
                        sides=6 if b.detail else 4, stage=0.93)
        b.loop = None


def bench(b, rng):
    """The inventors' bench along the west columns: a top of oak on four legs, on it three bronze toothed wheels
    lying flat, a pair of compasses, a pump of a bronze cylinder and piston, a sheet of papyrus with a drawing."""
    x0, y0, x1, y1 = BENCH
    zt = 0.85
    with b.raised(t(D.FLOOR)):
        b.solid("bench", t(x0), t(y0), 0, t(x1), t(y1), t(zt))
        for lx in (x0 + 0.04, x1 - 0.1):
            for ly in (y0 + 0.05, y1 - 0.11):
                b.box(t(lx), t(ly), 0, t(0.06), t(0.06), t(zt - 0.07), "wood", stage=0.88, tint=0.45)
        b.box(t(x0 + 0.06), t(y0 + 0.08), t(0.18), t(x1 - x0 - 0.12), t(y1 - y0 - 0.16), t(0.04), "wood", stage=0.88, tint=0.4)
        b.box(t(x0), t(y0), t(zt - 0.07), t(x1 - x0), t(y1 - y0), t(0.07), "wood", stage=0.88, tint=0.55)
        b.prop("bench things", t(x0 + 0.02), t(y0 + 0.02), t(zt), t(x1 - 0.02), t(y1 - 0.02), t(zt + 0.32))
        for gx, gy, r, n in ((x0 + 0.22, y0 + 0.3, 0.13, 16), (x0 + 0.4, y0 + 0.5, 0.08, 10), (x0 + 0.2, y0 + 0.62, 0.06, 8)):
            b.lathe(t(gx), t(gy), t(zt), [(t(r - 0.015), 0), (t(r - 0.015), t(0.025)), (t(0.0), t(0.025))], "bronze",
                    sides=20 if b.detail else 8, stage=0.95, tint=0.55)
            if b.detail:
                for k in range(n):
                    a = 2 * math.pi * k / n
                    b.obox((t(gx + math.cos(a) * r), t(gy + math.sin(a) * r), t(zt + 0.0125)),
                           (t(math.cos(a) * 0.015), t(math.sin(a) * 0.015), 0.0), (t(-math.sin(a) * 0.012), t(math.cos(a) * 0.012), 0.0),
                           (0.0, 0.0, t(0.0125)), "bronze", stage=0.95, tint=0.5)
        b.box(t(x0 + 0.08), t(y0 + 0.85), t(zt), t(0.42), t(0.34), t(0.004), "papyrus", stage=0.95, tint=0.7)  # the drawing
        if b.detail:
            px, py = x0 + 0.29, y0 + 1.02
            pts = [(px + 0.1 * math.cos(2 * math.pi * i / 16), py + 0.1 * math.sin(2 * math.pi * i / 16), zt + 0.006)
                   for i in range(17)]
            b.tube_path(_T(pts), t(0.002), "black_paint", sides=3, stage=0.96, caps=False)
            b.tube_path(_T([(px - 0.17, py, zt + 0.006), (px + 0.17, py, zt + 0.006)]), t(0.002), "black_paint", sides=3,
                        stage=0.96)
            for s in (-1, 1):  # the compasses, open, lying on it
                b.tube_path(_T([(px + 0.02, py - 0.12, zt + 0.012), (px + s * 0.07, py + 0.08, zt + 0.012)]), t(0.005), "bronze",
                            sides=4, stage=0.97)
        cx, cy = x0 + 0.3, y1 - 0.3  # the pump: a bronze cylinder on a block, its piston rod and a lever
        b.box(t(cx - 0.09), t(cy - 0.09), t(zt), t(0.18), t(0.18), t(0.04), "wood", stage=0.95, tint=0.5)
        b.lathe(t(cx), t(cy), t(zt + 0.04), [(t(0.05), 0), (t(0.05), t(0.16)), (t(0.058), t(0.17)), (t(0.0), t(0.17))], "bronze",
                sides=14 if b.detail else 6, stage=0.95, tint=0.6)
        b.tube_path(_T([(cx, cy, zt + 0.21), (cx, cy, zt + 0.28)]), t(0.008), "bronze", sides=5, stage=0.96)
        b.tube_path(_T([(cx - 0.12, cy, zt + 0.3), (cx + 0.14, cy, zt + 0.26)]), t(0.01), "wood", sides=5, stage=0.96)


@makes("plant")
def green(b, rng):
    """A cypress in the south-west corner, laurels in pots either side of the path, flowers either side of the
    door, ivy on the hall's west end."""
    P.cypress(b, rng, 0.75, 7.25, z=0.02, h=2.8)
    for px in (3.1, 4.75):
        D.potted_plant(b, px, 7.2, scale=0.55, rng=rng, z=0.0, name="laurel %.1f" % px, bloom=None)
    for px, bloom in ((3.06, "flower_red"), (4.94, "flower_yellow")):
        D.potted_plant(b, px, HY + 0.18, scale=0.45, rng=rng, z=PAVE, name="door flowers %.1f" % px, bloom=bloom)
    if b.detail:
        D.ivy(b, HALL[0], 0.7, 0.5, BASE, BASE + 2.2, rng, along_x=False, out=-1)


@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("water")
def story(b, rng, name):
    """In the south-east corner (x 5.0-7.9, y 6.75-7.9), in sight of the camera."""
    if name == "screw":
        screw(b, rng)
    elif name == "clock":
        clock(b, rng)
    else:
        organ(b, rng)


def _sheet(b, x0, y0, x1, y1, z, pool):
    """A flat face of water (x, y plot metres) rippling from `pool` (building.gdshader: centre in metres, the number of
    points the ripples start from round it, their radius, the first one's angle): a flume's or a trough's face."""
    (cx, cy), n, r, a = pool
    pts = [(t(x1), t(y0), t(z)), (t(x1), t(y1), t(z)), (t(x0), t(y1), t(z)), (t(x0), t(y0), t(z))]
    faces = b.poly(list(reversed(pts)), "water", stage=0.99)
    b.two_sided.update(faces)
    b.water(faces, pool=((t(cx), t(cy)), n, r, a))
    return faces


def _round_sheet(b, cx, cy, r, z, pool, sides):
    pts = [(t(cx + r * math.cos(2 * math.pi * i / sides)), t(cy + r * math.sin(2 * math.pi * i / sides)), t(z)) for i in range(sides)]
    faces = b.poly(list(reversed(pts)), "water", stage=0.99)
    b.two_sided.update(faces)
    (px, py), n, rr, a = pool
    b.water(faces, pool=((t(px), t(py)), n, rr, a))


def _pour(b, p0, v0, z_end, r, spray=0):
    """Running water from p0 (m) at v0 (m/s) falling free to z_end (FLOW: it runs while the building works,
    bo_fountain.flight); light spray where it falls in. Returns where it lands."""
    import bo_fountain as F
    pts, times, speeds, T = F.flight(p0, v0, z_end, 8)
    if b.detail:
        v_0 = max(speeds[0], 0.05)
        radii = [r * min(1.5, max(0.5, math.sqrt(v_0 / max(v, 1e-3)))) for v in speeds]
        faces = []
        for k in range(len(pts) - 1):  # thinner as it speeds up (the same water through a smaller section)
            faces += b.tube_path(_T([pts[k], pts[k + 1]]), t((radii[k] + radii[k + 1]) / 2), "water", sides=8, stage=0.99,
                                 caps=False)
        b.water(faces, along=F._along_time(pts, times), total=T)
        b.smooth.update(faces)
        if spray:
            b.spray((t(pts[-1][0]), t(pts[-1][1]), t(z_end + 0.004)), random.Random(b.name + " spray %.2f" % p0[0]), n=spray,
                    size=0.012)
    return pts[-1]


# Archimedes' screw (the story "screw"): a wide shallow tub, the screw's foot on a block in it under the water, the
# screw over the tub's rim at 28 degrees up to a trestle, its mouth over a trough.
TUB = (5.5, 7.3, 0.45, 0.32, 0.27)  # x, y, radius, rim, water's face
SCREW_ANG = math.radians(28)
SCREW_P0 = (TUB[0] - 0.15, TUB[1], 0.17)
SCREW_LEN = 1.65
SCREW_U = (math.cos(SCREW_ANG), 0.0, math.sin(SCREW_ANG))
SCREW_E2 = (-math.sin(SCREW_ANG), 0.0, math.cos(SCREW_ANG))  # up, square to the shaft
SCREW_R = 0.13
TROUGH = (6.76, 7.85, 0.22, 0.42, 0.66)  # x0, x1, half width, floor, rim


def screw(b, rng):
    """Archimedes' screw: in a wide shallow tub of water its foot turns on a wooden block under the water; a shaft
    rises east at 28 degrees over the tub's rim, a helix of oak round it, a crank at its upper end on a trestle.
    The screw turns (group 4) and the water it lifts pours out of its mouth into a hollow trough on legs, full of
    water, rippling where it falls in."""
    import bo_sculpt as K
    b.prop("water screw", t(5.02), t(6.95), 0, t(7.88), t(7.65), t(1.32))
    tx, ty, tr, rim, wz = TUB
    sides = 24 if b.detail else 8
    b.lathe(t(tx), t(ty), 0, [(t(tr - 0.03), 0), (t(tr), t(rim)), (t(tr - 0.04), t(rim)), (t(tr - 0.06), t(0.05)), (t(0.0), t(0.05))],
            "wood", sides=sides, stage=0.9, tint=0.5)
    if b.detail:
        for hz in (0.06, 0.24):  # its hoops
            rr = tr - 0.03 + 0.03 * hz / rim
            b.lathe(t(tx), t(ty), t(hz), [(t(rr + 0.008), 0), (t(rr + 0.01), t(0.03)), (t(0.0), t(0.03))], "iron", sides=24,
                    stage=0.91)
    p0, u, e2 = SCREW_P0, SCREW_U, SCREW_E2
    b.box(t(p0[0] - 0.09), t(ty - 0.08), t(0.05), t(0.18), t(0.16), t(p0[2] - 0.05 - 0.03), "wood", stage=0.9, tint=0.4)  # its foot
    b.lathe(t(tx), t(ty), t(0.05), [(t(tr - 0.06), 0), (t(tr - 0.05), t(wz - 0.055)), (t(0.0), t(wz - 0.055))], "water",
            sides=sides, stage=0.95)
    enter = (wz - p0[2]) / u[2]  # where the shaft meets the water's face: the ripples spread from there
    ex = p0[0] + u[0] * enter
    _round_sheet(b, tx, ty, tr - 0.05, wz - 0.004, ((tx, ty), 1, ex - tx, 0.0), sides)
    b.loop = 4 if b.detail else None
    K.revolve(b, p0, u, [(0.0, 0.0), (0.04, 0.0), (0.04, SCREW_LEN + 0.1), (0.0, SCREW_LEN + 0.1)], "wood",
              sides=10 if b.detail else 5, stage=0.92, tint=0.45)
    e1 = (0.0, 1.0, 0.0)
    if b.detail:
        turns = 7
        pts = []
        for i in range(turns * 16 + 1):
            s_ = 0.06 + (SCREW_LEN - 0.14) * i / (turns * 16)
            ph = 2 * math.pi * i / 16
            pts.append(tuple(p0[j] + u[j] * s_ + SCREW_R * (math.cos(ph) * e1[j] + math.sin(ph) * e2[j]) for j in range(3)))
        b.tube_path(_T(pts), t(0.022), "wood", sides=5, stage=0.93, tint=0.6)
    else:
        K.revolve(b, tuple(p0[j] + u[j] * 0.06 for j in range(3)), u, [(0.0, 0.0), (0.15, 0.0), (0.15, SCREW_LEN - 0.14),
                                                                    (0.0, SCREW_LEN - 0.14)], "wood", sides=8, stage=0.93, tint=0.6)
    top = tuple(p0[j] + u[j] * (SCREW_LEN + 0.1) for j in range(3))
    b.tube_path(_T([top, (top[0] + 0.03, ty, top[2] + 0.015), (top[0] + 0.03, ty + 0.18, top[2] + 0.015),
                    (top[0] + 0.03, ty + 0.18, top[2] + 0.14)]), t(0.012), "iron", sides=6 if b.detail else 4, stage=0.94)
    b.loop = None
    for sy in (-1, 1):  # the trestle under the upper end
        b.tube_path(_T([(top[0] - 0.12, ty + sy * 0.3, 0.02), (top[0] - 0.12, ty + sy * 0.05, top[2] - 0.05)]), t(0.025), "wood",
                    sides=6 if b.detail else 4, stage=0.9, tint=0.4)
    b.box(t(top[0] - 0.16), t(ty - 0.08), t(top[2] - 0.08), t(0.08), t(0.16), t(0.05), "wood", stage=0.91, tint=0.5)
    gx0, gx1, hw, fz, rz = TROUGH  # the trough: a floor and four walls of oak (7 cm), water filling it
    k = 0.07
    for x_, y_, w_, d_, z_, h_ in ((gx0, ty - hw, gx1 - gx0, 2 * hw, fz, k), (gx0, ty - hw, gx1 - gx0, k, fz + k, rz - fz - k),
                                   (gx0, ty + hw - k, gx1 - gx0, k, fz + k, rz - fz - k), (gx0, ty - hw + k, k, 2 * hw - 2 * k, fz + k, rz - fz - k),
                                   (gx1 - k, ty - hw + k, k, 2 * hw - 2 * k, fz + k, rz - fz - k)):
        b.box(t(x_), t(y_), t(z_), t(w_), t(d_), t(h_), "wood", stage=0.9, tint=0.5)
    for lx in (gx0 + 0.05, gx1 - 0.11):
        for ly in (ty - hw + 0.02, ty + hw - 0.08):
            b.box(t(lx), t(ly), 0, t(0.06), t(0.06), t(fz), "wood", stage=0.88, tint=0.42)
    water_z = rz - 0.03
    b.box(t(gx0 + k), t(ty - hw + k), t(fz + k), t(gx1 - gx0 - 2 * k), t(2 * hw - 2 * k), t(water_z - fz - k - 0.004), "water",
          stage=0.95)
    mouth = tuple(p0[j] + u[j] * (SCREW_LEN - 0.04) - e2[j] * 0.1 for j in range(3))  # out of the screw's mouth
    land = _pour(b, mouth, (0.45, 0.0, 0.24), water_z, 0.028, spray=14)
    _sheet(b, gx0 + k, ty - hw + k, gx1 - k, ty + hw - k, water_z, ((land[0], land[1]), 1, 0.0, 0.0))


def clock(b, rng):
    """Ctesibius' water clock: a marble pillar with a bronze bowl of water, a thin pipe dripping from it into a tall
    bronze vessel on a marble plinth; a float in the vessel lifts a rod with a little orichalc figure, whose pointer
    shows the hour on a marble column of twelve painted lines."""
    import bo_sculpt as K
    b.prop("water clock", t(5.2), t(6.95), 0, t(7.1), t(7.65), t(1.72))
    sx, sy = 5.5, 7.3  # the pillar of the upper bowl
    b.lathe(t(sx), t(sy), 0, [(t(0.16), 0), (t(0.16), t(0.1)), (t(0.1), t(0.14)), (t(0.09), t(1.12)), (t(0.13), t(1.18)),
                              (t(0.0), t(1.18))], "marble", sides=16 if b.detail else 6, stage=0.9, tint=0.6)
    b.lathe(t(sx), t(sy), t(1.18), [(t(0.06), 0), (t(0.16), t(0.1)), (t(0.17), t(0.14)), (t(0.0), t(0.14))], "bronze",
            sides=18 if b.detail else 6, stage=0.92, tint=0.55)
    b.lathe(t(sx), t(sy), t(1.27), [(t(0.155), 0), (t(0.155), t(0.02)), (t(0.0), t(0.02))], "water", sides=18 if b.detail else 6,
            stage=0.95)
    vx, vy = 6.15, 7.3  # the vessel on its plinth
    b.box(t(vx - 0.3), t(vy - 0.3), 0, t(0.6), t(0.6), t(0.22), "marble", stage=0.9, tint=0.5)
    b.lathe(t(vx), t(vy), t(0.22), [(t(0.18), 0), (t(0.18), t(0.04)), (t(0.16), t(0.06)), (t(0.16), t(0.9)), (t(0.19), t(0.94)),
                                    (t(0.19), t(0.97)), (t(0.15), t(0.97)), (t(0.15), t(0.3)), (t(0.0), t(0.3))], "bronze",
            sides=22 if b.detail else 8, stage=0.92, tint=0.5)
    b.lathe(t(vx), t(vy), t(0.52), [(t(0.15), 0), (t(0.15), t(0.58)), (t(0.0), t(0.58))], "water", sides=22 if b.detail else 8,
            stage=0.95)
    b.tube_path(_T([(sx + 0.14, sy, 1.31), (sx + 0.3, sy, 1.33), (vx - 0.05, vy, 1.25), (vx - 0.05, vy, 1.2)]), t(0.008), "bronze",
                sides=5 if b.detail else 4, stage=0.93)  # the drip pipe
    b.lathe(t(vx), t(vy), t(1.1), [(t(0.07), 0), (t(0.07), t(0.03)), (t(0.0), t(0.03))], "wood", sides=10 if b.detail else 5,
            stage=0.94, tint=0.6)  # the float
    b.tube_path(_T([(vx, vy, 1.13), (vx, vy, 1.38)]), t(0.008), "bronze", sides=5 if b.detail else 4, stage=0.94)
    fz = 1.38  # the figure on the rod, pointing east at the column
    K.blob(b, (vx, vy, fz + 0.09), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.06 + 0.035 * w, "orichalc",
           rings=8 if b.detail else 4, segs=10 if b.detail else 6, stage=0.95, tint=0.6)
    K.blob(b, (vx, vy, fz + 0.2), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.035, "orichalc",
           rings=6 if b.detail else 4, segs=8 if b.detail else 5, stage=0.95, tint=0.65)
    cx = 6.82
    b.tube_path(_T([(vx + 0.04, vy, fz + 0.14), (cx - 0.13, vy, fz + 0.14)]), t(0.008), "orichalc", sides=5 if b.detail else 4,
                stage=0.96)  # the pointer
    b.lathe(t(cx), t(vy), 0, [(t(0.18), 0), (t(0.18), t(0.1)), (t(0.12), t(0.14)), (t(0.11), t(1.55)), (t(0.15), t(1.6)),
                              (t(0.15), t(1.68)), (t(0.0), t(1.68))], "marble", sides=18 if b.detail else 6, stage=0.9, tint=0.6)
    if b.detail:  # the hours: twelve lines on the column's west face, every third longer
        for k in range(13):
            z = 0.35 + k * 0.095
            half = 0.05 if k % 3 == 0 else 0.03
            b.box(t(cx - 0.117), t(vy - half), t(z), t(0.006), t(2 * half), t(0.012), "black_paint", stage=0.97)


def organ(b, rng):
    """The water organ: an eight-sided marble base holding the water, a wind chest of oak on it, a row of eleven
    bronze pipes rising from short to tall, a keyboard of eleven keys facing the camera; a bronze pump cylinder
    each side with a long oak lever."""
    b.prop("water organ", t(5.45), t(6.9), 0, t(7.45), t(7.7), t(1.68))
    ox, oy = 6.45, 7.3
    b.lathe(t(ox), t(oy), 0, [(t(0.4), 0), (t(0.4), t(0.1)), (t(0.33), t(0.16)), (t(0.33), t(0.62)), (t(0.38), t(0.68)),
                              (t(0.38), t(0.74)), (t(0.0), t(0.74))], "marble", sides=8, stage=0.9, tint=0.6)
    b.box(t(ox - 0.42), t(oy - 0.16), t(0.74), t(0.84), t(0.32), t(0.16), "wood", stage=0.92, tint=0.5)  # the wind chest
    n = 11
    for k in range(n):
        px = ox - 0.35 + 0.7 * k / (n - 1)
        h = 0.3 + 0.6 * (k / (n - 1)) ** 1.2
        b.lathe(t(px), t(oy - 0.02), t(0.9), [(t(0.016), 0), (t(0.024), t(0.06)), (t(0.024), t(h)), (t(0.0), t(h))], "bronze",
                sides=10 if b.detail else 4, stage=0.94, tint=0.45 + 0.02 * k)
        if b.detail:
            b.box(t(px - 0.015), t(oy + 0.005), t(0.97), t(0.03), t(0.006), t(0.012), "black_paint", stage=0.95)  # its mouth
    b.box(t(ox - 0.4), t(oy + 0.16), t(0.8), t(0.8), t(0.1), t(0.04), "wood", stage=0.93, tint=0.4)  # the key ledge
    for k in range(n if b.detail else 1):
        kx = ox - 0.38 + 0.76 * k / n if b.detail else ox - 0.38
        b.box(t(kx + 0.004), t(oy + 0.17), t(0.84), t(0.76 / n - 0.008 if b.detail else 0.76), t(0.1), t(0.02), "horn", stage=0.95,
              tint=0.7)
    for s in (-1, 1):  # the pumps and their levers
        px = ox + s * 0.62
        b.box(t(px - 0.14), t(oy - 0.14), 0, t(0.28), t(0.28), t(0.12), "marble", stage=0.9, tint=0.5)  # marble's own 12 cm
        b.lathe(t(px), t(oy), t(0.12), [(t(0.09), 0), (t(0.09), t(0.58)), (t(0.1), t(0.6)), (t(0.0), t(0.6))], "bronze",
                sides=14 if b.detail else 6, stage=0.93, tint=0.55)
        b.tube_path(_T([(px, oy, 0.7), (px, oy, 0.82)]), t(0.012), "bronze", sides=5 if b.detail else 4, stage=0.94)
        b.tube_path(_T([(px + s * 0.28, oy, 0.6), (px, oy, 0.84), (px - s * 0.18, oy, 0.98)]), t(0.018), "wood",
                    sides=6 if b.detail else 4, stage=0.94, tint=0.45)
        b.tube_path(_T([(px - s * 0.09, oy, 0.5), (ox + s * 0.42, oy, 0.8)]), t(0.014), "bronze", sides=5 if b.detail else 4,
                    stage=0.94)  # the air pipe into the chest


def pose(time):
    """The wheel turns once in the loop (its foot moving south with the water), the pinion twice the other way,
    Hero's ball four times."""
    from mathutils import Matrix, Vector
    f = (time % PERIOD) / PERIOD
    ay, az = AXLE
    a = 2 * math.pi * f
    out = {}
    for g, (y, z, turns) in {1: (ay, az, 1.0), 2: (ay, PINION_Z, -GEAR[1] / PINION[1]),
                             3: (AEOL[1], AEOL_Z + 0.03 + D.FLOOR, 4.0)}.items():
        pivot = Vector((0.0, -t(y), t(z)))
        out[g] = Matrix.Translation(pivot) @ Matrix.Rotation(a * turns, 4, "X") @ Matrix.Translation(-pivot)
    p0 = Vector((t(SCREW_P0[0]), -t(SCREW_P0[1]), t(SCREW_P0[2])))  # the screw (story "screw") twice about its shaft
    axis = Vector((SCREW_U[0], -SCREW_U[1], SCREW_U[2]))
    out[4] = Matrix.Translation(p0) @ Matrix.Rotation(-2 * a, 4, axis) @ Matrix.Translation(-p0)
    return out


def build(b, rng, story_name, room):
    hall(b, rng, room)
    workshop(b, rng)
    court(b, rng)
    flume(b, rng)
    wheel_works(b, rng)
    aeolipile(b, rng)
    bench(b, rng)
    green(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 30)
    b.scaffold(height=t(5.0))
    if not b.detail:
        return
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("water wheel", "gear train", "aeolipile", "wheel bearing 6.3", "wheel bearing 7.2", "water screw")
