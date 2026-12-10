"""The infirmary (Infirmary; docs/gameplay/07-higiena-bezpieczenstwo.md, Z:84-85: 4 x 4 by a road, 11 workers; its
healers walk the streets and keep the houses' hygiene, which, with food, keeps the plague away; people want to be
in a healer's reach but not live next door; data/building_stats.json: fire and collapse risk). STYL-BUDOWLI ch. 23.

Reference (S-008, eZeus buildings/ehospital.cpp, spriteData/hospital30.h, analysed, not copied): one sprite
238 x 137 px on a 30 px tile, only about 18 px over its diamond: a low, spread-out compound round a yard; an
overlay looping 12 frames of 79 x 62 px set at one side: a small thing at work.

Ours (8 x 8 m): at the back a low hall for the sick of blue-grey dressed stone (public buildings, ch. 2) with a
portico of six Doric columns along its south front under one slate-blue roof, a painted key on the architrave, a
laurel wreath over the door, antefixes and acroteria. Before it a green yard in a low stone wall with a gate to the
road (south) and a paved path from the gate to the portico's steps, free (ch. 3 point 13b). In the yard, west, a
bronze cauldron over a fire on three hearth stones, a paddle stirring it (the work loop, R-020, ch. 15); east, a
spring: water from a bronze spout in a stone stele into a round basin, running while the infirmary works (FLOW);
by the gate the staff with a snake round it, the healers' sign, on a stone pillar; a bench for the sick along the
west wall. In the yard's south-east corner the story's big thing (ch. 5): "herbs" raised beds of healing herbs
and a rack of drying bundles; "baths" a stone tub of water and towels on a line; "votives" shelves of clay
offerings from the healed and a marble stele. In metres."""
import math
import random

import bo_detail as D
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

HALL = (0.5, 0.4, 7.0, 2.2)  # x, y, w, d of the hall's walls
BASE = 0.3  # the socle and the portico's floor
WALL_H = 2.3  # the walls on it: their top 2.6 m, the roof's eaves
DOOR = (3.05, 0.9, 1.75)  # along the south wall from its west end: the middle at x 4.0
PORTICO = (2.6, 3.6)  # the portico's floor from the hall's south face to its front
COLS_Y = 3.3
COLS_X = (0.85, 2.2, 3.35, 4.65, 5.8, 7.15)  # six columns, the middle bay (1.3 m) before the door
YARD = 3.6  # the yard from the portico's front to the south wall
GATE = (3.4, 4.6)  # the gate in the south wall
CAULDRON = (1.8, 4.75)
SPRING = (6.25, 4.15)  # the stele's middle; the basin south of it
PERIOD = 4.0  # a stir round the cauldron (s)


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]


def hall(b, rng, room):
    """The hall, its portico and the one roof over both; returns the roof's ridge function."""
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=0.4, part="stone_cool", block=(0.5, 0.27),
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])],
         windows=[("s", 0.9, 0.45, 1.0, 0.5), ("s", 5.65, 0.45, 1.0, 0.5), ("e", 0.5, 0.4, 1.0, 0.45),
                  ("w", 0.5, 0.4, 1.0, 0.45), ("n", 1.6, 0.4, 1.5, 0.35), ("n", 5.0, 0.4, 1.5, 0.35)], wreath=True)
    top = BASE + WALL_H
    p0, p1 = PORTICO
    # The portico's floor (the stylobate) and its steps before the door.
    b.solid("portico floor", t(x - 0.05), t(p0), 0, t(x + w + 0.05), t(p1), t(BASE), block="portico")
    b.cbox(t(x - 0.05), t(p0), 0, t(w + 0.1), t(p1 - p0), t(BASE), t(0.02), "stone", stage=0.05, tint=0.55)
    b.solid("steps", t(GATE[0] + 0.05), t(p1), 0, t(GATE[1] - 0.05), t(p1 + 0.22), t(0.15), block="portico")
    b.cbox(t(GATE[0] + 0.05), t(p1), 0, t(GATE[1] - GATE[0] - 0.1), t(0.22), t(0.15), t(0.015), "stone", stage=0.06,
           tint=0.45)
    arch_z = top - 0.16
    for cx in COLS_X:
        D.doric_column(b, cx, COLS_Y, BASE, arch_z - BASE, radius=0.14, stage=0.45, group="portico")
    # The architrave on the columns and its returns to the hall at both ends: the gables stand on them.
    b.solid("architrave", t(x), t(COLS_Y - 0.2), t(arch_z), t(x + w), t(COLS_Y + 0.2), t(top), block="portico")
    b.cbox(t(x), t(COLS_Y - 0.2), t(arch_z), t(w), t(0.4), t(0.16), t(0.015), "stone", stage=0.5, tint=0.5)
    for rx in (x, x + w - 0.3):
        b.solid("architrave return", t(rx), t(y + d), t(arch_z), t(rx + 0.3), t(COLS_Y - 0.2), t(top), block="portico")
        b.cbox(t(rx), t(y + d), t(arch_z), t(0.3), t(COLS_Y - 0.2 - y - d), t(0.16), t(0.015), "stone", stage=0.5)
    if b.detail:  # a painted key along the architrave's south face (ch. 2 point 3)
        D.meander(b, x + 0.1, COLS_Y + 0.205, w - 0.2, arch_z + 0.02, along_x=True, outward=1, unit=0.06,
                  part="ochre", stage=0.52)
    ridge = D.tiled_roof(b, x, y, w, COLS_Y + 0.2 - y, top, 0.55, rng, along_x=True, overhang=0.25, antefix=True,
                         tiles="roof_slate", gable="stone_cool")
    if b.detail:
        ov = max(0.25, min(D.EAVE, min(x, y, 8.0 - (x + w), 8.0 - (COLS_Y + 0.2)) - 0.02))
        D.acroteria(b, x, y, w, COLS_Y + 0.2 - y, top, ridge(x) - top, ov, size=0.3)
    for px in (1.5, 6.5):  # potted laurels on the portico, between the columns, clear of the door's bay
        D.potted_plant(b, px, 3.0, scale=0.5, rng=rng, z=BASE, name="portico plant %d" % int(px * 10))
    return ridge


def yard_wall(b, rng):
    """A low wall of dressed stone round the yard (1 m, both faces), a pier on each free end (R-022)."""
    h = 1.0
    runs = ((0.15, YARD, 7.85 - YARD, "y"), (7.6, YARD, 7.85 - YARD, "y"), (0.4, 7.6, GATE[0] - 0.4 - 0.25, "x"),
            (GATE[1] + 0.25, 7.6, 7.6 - GATE[1] - 0.25, "x"))
    for x0, y0, length, axis in runs:
        D.brick_wall(b, D.Wall(x0, y0, length, axis, 0.0, h, 0.25), rng, part="stone", block=(0.5, 0.25),
                     stage=(0.05, 0.35), both=True, group="yard")
    # Its free ends (R-022): the gate's piers and the side walls' ends at the portico's front, blue-grey piers
    # under a stone coping and a pot with a healing herb, 0.1 m past both faces, 0.3 m over the wall.
    for k, gx in enumerate((GATE[0] - 0.3, GATE[1])):
        D.wall_end(b, gx, 7.5, 0.3, 0.45, 0.0, h + 0.3, finial="pot", name="gate pier %d" % (k + 1), part="stone_cool",
                   stage=0.3, tint=0.5, cap="stone")
    for k, wx in enumerate((0.15, 7.6)):
        D.wall_end(b, wx - 0.1, YARD + 0.04, 0.45, 0.32, 0.0, h + 0.3, finial="pot", name="yard wall end %d" % (k + 1),
                   part="stone_cool", stage=0.3, tint=0.5, cap="stone")
    # The path from the gate to the portico's steps: slabs 11 cm (R-019).
    b.solid("path", t(GATE[0] + 0.05), t(PORTICO[1] + 0.22), 0, t(GATE[1] - 0.05), t(7.95), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = PORTICO[1] + 0.24
    while yy < 7.93:
        hh = min(g.uniform(0.3, 0.42), 7.94 - yy)
        b.cbox(t(GATE[0] + 0.08), t(yy), 0, t(GATE[1] - GATE[0] - 0.16), t(hh - 0.02), t(0.11), t(0.01), "stone",
               stage=0.1, tint=g.uniform(0.35, 0.65))
        yy += hh
@makes("fire", "water")


def cauldron(b, rng):
    """A bronze cauldron on three hearth stones over a fire, a paddle stirring it. Group 1 of the work loop: the
    paddle goes round the cauldron once in PERIOD while the infirmary works."""
    from mathutils import Matrix, Vector
    cx, cy = CAULDRON
    b.prop("cauldron", t(cx - 0.5), t(cy - 0.5), 0, t(cx + 0.5), t(cy + 0.5), t(0.64))
    for k in range(3):  # the hearth stones
        a = 2 * math.pi * k / 3 + 0.4
        b.cbox(t(cx + 0.3 * math.cos(a) - 0.11), t(cy + 0.3 * math.sin(a) - 0.1), 0, t(0.22), t(0.2), t(0.22), t(0.03),
               "stone", stage=0.9, tint=rng.uniform(0.3, 0.6))
    for k in range(4 if b.detail else 2):  # the fire's logs under it, their ends glowing
        a = 2 * math.pi * k / 4 + 0.2
        b.log((t(cx + 0.36 * math.cos(a)), t(cy + 0.36 * math.sin(a)), t(0.05)), (t(cx + 0.06 * math.cos(a)),
              t(cy + 0.06 * math.sin(a)), t(0.09)), t(0.035), sides=6, stage=0.9, tint=0.3)
    for k in range(5 if b.detail else 1):
        b.cbox(t(cx + rng.uniform(-0.12, 0.08)), t(cy + rng.uniform(-0.12, 0.08)), 0, t(0.06), t(0.06),
               t(rng.uniform(0.04, 0.08)), t(0.01), "embers", stage=0.95, tint=(0.3, 0.7)[k % 2])
    b.lathe(t(cx), t(cy), t(0.2), [(t(0.12), 0), (t(0.3), t(0.12)), (t(0.34), t(0.28)), (t(0.32), t(0.42)),
                                   (t(0.35), t(0.44)), (t(0.3), t(0.44)), (t(0.28), t(0.3))], "bronze", sides=24 if b.detail else 8, stage=0.92,
            tint=0.45)  # open: its rim turns in, the water inside shows
    b.lathe(t(cx), t(cy), t(0.55), [(t(0.29), 0), (t(0.0), t(0.005))], "water", sides=24 if b.detail else 8, stage=0.95)
    if not b.detail:
        b.log((t(cx + 0.12), t(cy), t(0.5)), (t(cx + 0.3), t(cy - 0.05), t(1.05)), t(0.02), sides=4, stage=0.95)
        return
    b.loop = 1
    b.log((t(cx + 0.12), t(cy), t(0.42)), (t(cx + 0.3), t(cy - 0.05), t(1.05)), t(0.018), sides=6, stage=0.95)
    b.box(t(cx + 0.09), t(cy - 0.03), t(0.4), t(0.07), t(0.06), t(0.14), "wood", stage=0.95)  # the blade
    b.loop = None
    c = Vector((t(cx), -t(cy), 0.0))

    def pose(time):
        a = 2 * math.pi * (time % PERIOD) / PERIOD
        return {1: Matrix.Translation(c) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-c)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("cauldron",)  # the paddle stirs inside its own cauldron
@makes("water")


def spring(b, rng):
    """A stele of dressed stone with a bronze spout, water falling from it into a round basin (FLOW while the
    infirmary works)."""
    import bo_fountain as F
    sx, sy = SPRING
    b.solid("spring stele", t(sx - 0.3), t(sy - 0.14), 0, t(sx + 0.3), t(sy + 0.14), t(1.25), block="spring")
    b.cbox(t(sx - 0.3), t(sy - 0.14), 0, t(0.6), t(0.28), t(1.2), t(0.02), "stone_cool", stage=0.4, tint=0.45)
    b.cbox(t(sx - 0.34), t(sy - 0.17), t(1.2), t(0.68), t(0.34), t(0.07), t(0.015), "stone", stage=0.41)
    if b.detail:  # a palmette over the spout
        D.palmette(b, (sx, sy + 0.145, 0.95), True, 1, 0.16)
    lip = (sx, sy + 0.32, 0.78)
    b.tube_path(_T([(sx, sy + 0.12, 0.78), lip]), t(0.035), "bronze", sides=8, stage=0.9)
    bx, by, br = sx, sy + 0.72, 0.42  # the basin
    b.prop("basin", t(bx - br - 0.02), t(sy + 0.16), 0, t(bx + br + 0.02), t(by + br + 0.02), t(0.45))
    b.lathe(t(bx), t(by), 0, [(t(br - 0.04), 0), (t(br), t(0.06)), (t(br), t(0.38)), (t(br + 0.03), t(0.42)),
                              (t(br - 0.08), t(0.42)), (t(br - 0.08), t(0.1))], "stone", sides=28 if b.detail else 10,
            stage=0.4, tint=0.5)
    b.lathe(t(bx), t(by), t(0.36), [(t(br - 0.08), 0), (t(0.0), t(0.005))], "water", sides=28 if b.detail else 10,
            stage=0.95)
    if b.detail:
        pts, times, speeds, T = F.flight(lip, (0.0, 0.55, 0.0), 0.37, 7)
        faces = b.tube_path(_T(pts), t(0.014), "water", sides=6, stage=0.99, caps=False)
        b.water(faces, along=F._along_time(pts, times), total=T)


def staff(b, rng):
    """The healers' sign by the gate: a staff with a snake coiled round it on a stone pillar."""
    x, y = 2.45, 6.85
    b.prop("staff", t(x - 0.2), t(y - 0.2), 0, t(x + 0.2), t(y + 0.2), t(2.15))
    b.cbox(t(x - 0.18), t(y - 0.18), 0, t(0.36), t(0.36), t(0.15), t(0.02), "stone", stage=0.4)
    b.lathe(t(x), t(y), t(0.15), [(t(0.12), 0), (t(0.1), t(0.06)), (t(0.1), t(1.0)), (t(0.14), t(1.05)),
                                  (t(0.14), t(1.12))], "marble", sides=16 if b.detail else 8, stage=0.45)
    b.log((t(x), t(y), t(1.27)), (t(x), t(y), t(2.12)), t(0.022), sides=6, stage=0.9, tint=0.4)
    helix = [(x + 0.04 * math.cos(1.1 * k), y + 0.04 * math.sin(1.1 * k), 1.32 + 0.032 * k) for k in range(22)]
    helix.append((x + 0.07, y + 0.02, 2.06))  # its head, out over the staff's top
    b.tube_path(_T(helix), t(0.014), "bronze", sides=6 if b.detail else 4, stage=0.92, caps=True)


def bench(b, rng):
    """A long stone bench for the sick along the west wall."""
    b.solid("bench", t(0.45), t(4.6), 0, t(0.85), t(6.5), t(0.45), block="bench")
    for by in (4.65, 5.45, 6.3):
        b.cbox(t(0.48), t(by), 0, t(0.34), t(0.15), t(0.37), t(0.01), "stone", stage=0.4, tint=0.4)
    b.cbox(t(0.45), t(4.6), t(0.37), t(0.4), t(1.9), t(0.08), t(0.015), "stone", stage=0.4, tint=0.55)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """The story's big thing in the yard's south-east corner (x 5.2-7.4, y 5.5-7.4)."""
    import bo_story as S
    if name == "herbs":  # three raised beds of herbs, a rack of drying bundles
        for k, (bx, by) in enumerate(((5.25, 5.6), (5.25, 6.25), (5.25, 6.9))):
            S.veg_bed(b, bx, by, True, rng, "herb bed %d" % k)
        b.prop("drying rack", t(6.7), t(5.55), 0, t(7.4), t(7.35), t(1.55))
        for y in (5.6, 7.25):
            b.box(t(7.0), t(y), 0, t(0.06), t(0.06), t(1.5), "dark_wood", stage=0.9, tint=0.45)
        b.log((t(7.03), t(5.6), t(1.45)), (t(7.03), t(7.31), t(1.45)), t(0.022), sides=6, stage=0.9)
        for k in range(8 if b.detail else 3):  # bundles hung head down
            y = 5.78 + k * (1.35 / (7 if b.detail else 2))
            b.tube_path(_T([(7.03, y, 1.43), (7.03, y, 1.28)]), t(0.005), "rope", sides=4, stage=0.95)
            with b.making("plant", "straw"):
                b.lathe(t(7.03), t(y), t(0.98), [(t(0.0), 0), (t(0.07), t(0.12)), (t(0.05), t(0.26)), (t(0.02), t(0.3))],
                        ("leaves", "hay", "flower_yellow")[k % 3], sides=8, stage=0.95, tint=rng.uniform(0.3, 0.7))
    elif name == "baths":  # a stone tub of water, towels drying on a line
        # The tub (owner 2026-11-29: the first one was a solid block): on four feet, a floor and four walls of
        # 12 cm dressed stone (R-019: 3/4 of a stone's 14 cm at least), a rim over them, water inside to 10 cm
        # under the rim; a stone step on its south side to climb in.
        x0, y0, x1, y1, wall = 5.32, 5.62, 6.72, 6.42, 0.12
        zf, zt = 0.1, 0.62  # the floor's foot, the walls' top
        b.prop("tub", t(x0 - 0.02), t(y0 - 0.02), 0, t(x1 + 0.02), t(y1 + 0.02), t(zt + 0.05))
        for fx in (x0 + 0.05, x1 - 0.17):
            for fy in (y0 + 0.05, y1 - 0.17):
                b.cbox(t(fx), t(fy), 0, t(0.12), t(0.12), t(zf), t(0.015), "stone", stage=0.4, tint=0.45)
        b.cbox(t(x0), t(y0), t(zf), t(x1 - x0), t(y1 - y0), t(0.11), t(0.015), "stone_cool", stage=0.41, tint=0.5)
        for wx0, wy0, wx1, wy1 in ((x0, y0, x1, y0 + wall), (x0, y1 - wall, x1, y1), (x0, y0 + wall, x0 + wall, y1 - wall),
                                   (x1 - wall, y0 + wall, x1, y1 - wall)):
            b.cbox(t(wx0), t(wy0), t(zf + 0.11), t(wx1 - wx0), t(wy1 - wy0), t(zt - zf - 0.11), t(0.012), "stone_cool",
                   stage=0.42, tint=0.5)
        if b.detail:  # the rim: a rounded lip standing a little out over the walls
            for wx0, wy0, wx1, wy1 in ((x0 - 0.02, y0 - 0.02, x1 + 0.02, y0 + wall), (x0 - 0.02, y1 - wall, x1 + 0.02, y1 + 0.02),
                                       (x0 - 0.02, y0 + wall, x0 + wall, y1 - wall), (x1 - wall, y0 + wall, x1 + 0.02, y1 - wall)):
                b.cbox(t(wx0), t(wy0), t(zt), t(wx1 - wx0), t(wy1 - wy0), t(0.04), t(0.015), "marble", stage=0.43)
        with b.making("water"):
            b.box(t(x0 + wall), t(y0 + wall), t(zf + 0.11), t(x1 - x0 - 2 * wall), t(y1 - y0 - 2 * wall), t(zt - 0.1 - zf - 0.11),
                  "water", stage=0.95)
        b.solid("tub step", t(5.62), t(6.47), 0, t(6.02), t(6.72), t(0.22), block="tub step")
        b.cbox(t(5.62), t(6.47), 0, t(0.4), t(0.25), t(0.22), t(0.02), "stone", stage=0.4, tint=0.55)
        D.hydria(b, 6.4, 6.95, scale=0.8, rng=rng, name="tub jar")  # east of the step
        D.laundry_line(b, (7.2, 5.6), (7.2, 7.3), 1.6, rng, name="towels")
    else:  # shelves of clay votives from the healed, a marble stele of thanks
        b.prop("votive shelves", t(5.3), t(6.85), 0, t(6.75), t(7.3), t(1.5))
        for x in (5.33, 6.66):
            b.box(t(x), t(6.9), 0, t(0.06), t(0.36), t(1.45), "dark_wood", stage=0.9, tint=0.45)
        for k, z in enumerate((0.45, 0.85, 1.25)):  # three boards, clay offerings on each
            b.box(t(5.33), t(6.9), t(z), t(1.39), t(0.36), t(0.04), "wood", stage=0.9, tint=0.55)
            for i in range(6 if b.detail else 2):
                vx = 5.48 + i * (1.1 / (5 if b.detail else 1))
                kind = (i + k) % 3
                if kind == 0:  # a little figure
                    b.lathe(t(vx), t(7.08), t(z + 0.04), [(t(0.04), 0), (t(0.03), t(0.1)), (t(0.035), t(0.13)),
                                                          (t(0.0), t(0.17))], "roof_tile", sides=8, stage=0.95,
                            tint=rng.uniform(0.3, 0.7))
                elif kind == 1:  # a plaque with a foot or an eye in relief
                    b.cbox(t(vx - 0.06), t(7.12), t(z + 0.04), t(0.12), t(0.03), t(0.14), t(0.006), "orange_clay",
                           stage=0.95)
                    b.box(t(vx - 0.03), t(7.11), t(z + 0.08), t(0.06), t(0.01), t(0.05), "roof_tile", stage=0.96)
                else:  # a small jar
                    b.lathe(t(vx), t(7.08), t(z + 0.04), [(t(0.03), 0), (t(0.05), t(0.05)), (t(0.02), t(0.11))],
                            "roof_tile", sides=8, stage=0.95, tint=0.15)  # a small dark-fired jar
        b.prop("stele", t(6.85), t(5.7), 0, t(7.35), t(6.1), t(1.45))
        b.cbox(t(6.9), t(5.75), 0, t(0.4), t(0.3), t(0.12), t(0.015), "stone", stage=0.4)
        b.cbox(t(6.95), t(5.83), t(0.12), t(0.3), t(0.14), t(1.2), t(0.01), "marble", stage=0.45)
        D.palmette(b, (7.1, 5.98, 1.32), True, 1, 0.14, part="marble")
        # Before the shelves (owner 2026-11-29: not pots again): a marble offering table with a basket of figs and
        # honey cakes on it, and a bronze incense stand with embers in its bowl.
        b.solid("offering table", t(5.3), t(5.62), 0, t(6.2), t(6.07), t(0.76), block="offering table")
        for lx in (5.36, 6.02):  # two slab legs, their feet carved out
            b.cbox(t(lx), t(5.68), 0, t(0.12), t(0.33), t(0.7), t(0.015), "marble", stage=0.45, tint=0.45)
        b.cbox(t(5.3), t(5.62), t(0.7), t(0.9), t(0.45), t(0.06), t(0.012), "marble", stage=0.46, tint=0.55)
        D.basket(b, 5.6, 5.85, "figs", scale=0.55, rng=rng, name="offering figs", z=0.76)
        b.prop("honey cakes", t(5.88), t(5.7), t(0.76), t(6.15), t(5.99), t(0.84))
        b.lathe(t(6.01), t(5.845), t(0.76), [(t(0.05), 0), (t(0.12), t(0.03)), (t(0.13), t(0.05))], "roof_tile", sides=12,
                stage=0.95)  # a clay dish
        for k in range(3 if b.detail else 1):  # the cakes on it
            with b.making("food"):
                b.lathe(t(5.97 + 0.05 * k), t(5.82 + 0.03 * (k % 2)), t(0.79), [(t(0.04), 0), (t(0.04), t(0.03)),
                                                                              (t(0.0), t(0.035))], "cheese", sides=10, stage=0.96, tint=0.7)  # honey cakes: food
        tx, ty = 6.55, 5.82  # the incense stand
        b.prop("incense stand", t(tx - 0.15), t(ty - 0.15), 0, t(tx + 0.15), t(ty + 0.15), t(1.08))
        b.lathe(t(tx), t(ty), 0, [(t(0.13), 0), (t(0.12), t(0.04)), (t(0.03), t(0.1)), (t(0.025), t(0.85)),
                                  (t(0.05), t(0.9)), (t(0.12), t(0.98)), (t(0.13), t(1.02)), (t(0.1), t(1.02)),
                                  (t(0.08), t(0.96))], "bronze", sides=16 if b.detail else 6, stage=0.92, tint=0.5)
        if b.detail:
            for k in range(4):  # embers of incense in its bowl
                a = k * math.pi / 2 + 0.3
                with b.making("fire"):
                    b.cbox(t(tx + 0.04 * math.cos(a) - 0.02), t(ty + 0.04 * math.sin(a) - 0.02), t(0.97), t(0.04), t(0.04),
                           t(0.03), t(0.006), "embers", stage=0.96, tint=(0.3, 0.7)[k % 2])


STORIES = {"herbs": "zielarski: podwyższone grządki ziół i stojak z suszącymi się pękami",
           "baths": "kąpielowy: kamienna wanna z wodą, ręczniki na sznurze i hydria",
           "votives": "wotywny: półki z glinianymi wotami uzdrowionych, marmurowa stela, stół ofiarny i kadzielnica"}


def build(b, rng, story_name, room):
    """`room` lays four walls as every house's (models._room)."""
    hall(b, rng, room)
    yard_wall(b, rng)
    cauldron(b, rng)
    spring(b, rng)
    staff(b, rng)
    bench(b, rng)
    story(b, rng, story_name)
    D.ivy(b, HALL[0] + HALL[2], 0.9, 0.6, BASE, BASE + WALL_H - 0.2, rng, along_x=False, out=1)  # the east wall
    D.grass(b, rng, 150)  # an 8 x 8 m plot, mostly yard
    b.scaffold(height=t(3.6))
