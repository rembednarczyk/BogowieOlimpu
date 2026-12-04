"""The stadium (Z:108-109; docs/gameplay/09-kultura.md; docs/STYL-BUDOWLI.md ch. 60).

Mechanics unchanged (data/buildings.json, data/building_stats.json): 10x5 by a road, one in the city, the player may
turn it (two orientations, as the palace), 45 workers, no risk of fire, a risk of falling down from the medium
level; it sends its competitors (random), takes the competitors trained in the gymnasium, holds the games; Apollo
sanctifies it. Pattern (S-008, eZeus, analysis only; the owner's screenshot of the reference, 2026-12-04: "przerób
stadion na taki"): the layout only, an arena of sand closed by stands all round, a colonnade on a half circle at one
end; shapes, colours and details our own (R-002). Our own (common knowledge): the running track (dromos) of packed
sand with a stone starting sill (balbis) at each end of its straight, grooved for the runners' toes; at the start
the hysplex, a gate of posts between the lanes with a wooden bar across each lane, all bars dropped at once by the
starter (Isthmia, Nemea); the stands of stone, the front row of marble, the judges (hellanodikai) on a raised stand
of their own; the way in through a vaulted passage (Olympia's krypte) under the stands.

The stadium (20 x 10 m, x east, y south, the camera from the south-east): the arena, a straight of 8 m between two
half circles of 2.4 m (12.8 x 4.8 m), its sand in five lanes with a marble sill at each end of the straight, the
hysplex at the west one; round it a wall 0.5 m high with a marble coping; on it the stands, four rows of blue-grey
stone (culture, ch. 2) along both straights and round the west end against a back wall of ashlar, the judges' stand
of marble with four thrones in the middle of the north straight; at the east end a paved terrace with a half circle
of seven Doric columns under a curved beam; the way in through the south stands, a passage between two walls behind
a gate of two marble pillars and a lintel with ΣΤΑΔΙΟΝ on it, facing the camera. Cypresses, box shrubs and laurels
in the plot's corners; the stories in its south-east corner (the altar, the prizes) or over the judges' stand.
"""
import math
import random

import bo_detail as D
from bo_asset import makes
from bo_detail import t
from bo_gymnasium import arc_solids, sector

W, H = 20.0, 10.0
C = (10.0, 5.0)  # the arena's middle
XW, XE = 6.0, 14.0  # the straight's ends: the half circles' centres (x)
ARENA_R = 2.4  # the sand's half width, the half circles' radius
SAND = 0.03
SILLS = ((6.0, 6.32), (13.68, 14.0))  # the starting sills across the straight (x0, x1)
SILL_TOP = 0.036
LANES = 5
LANE = 2 * ARENA_R / LANES
WALL_R, WALL_Z = 2.6, 0.5  # the arena's wall from ARENA_R to WALL_R, its top
ROW_D, RISER, ROWS = 0.42, 0.22, 4  # the stands: depth, rise, rows (the first from WALL_R)
BACK = (WALL_R + ROWS * ROW_D, 4.6)  # the back wall's radii
BACK_TOP = 2.43  # the back wall rises over the top row (1.38 m) as a parapet, to the facade's cornice (FAC)
ROW_END = 13.8  # the rows on the straights end at an end wall here (to ROW_END + 0.2 = XE)
AISLES = (7.4, 12.6)  # on the straights (x)
RING_AISLES = (0.75 * math.pi, 1.25 * math.pi)  # on the west half circle (angles about (XW, C[1]))
AISLE_W = 0.5
STAND = (8.6, 11.4)  # the judges' stand on the north straight (x0, x1), in place of the two front rows
STAND_TOP = 1.0
GATE = (9.2, 10.8, 9.3, 9.6, 2.75)  # the gate's pillars from x 9.2 and to 10.8, y 9.3-9.6, their height
PASSAGE = (9.35, 10.65)  # the passage between its side walls (x)
COL_R, COL_N, COL_RAD = 3.9, 7, 0.13  # the east colonnade's circle, its columns, their radius
BEAM = (3.7, 4.1, 2.75, 3.03)  # its beam: radii, bottom, top
POST_X = (6.125, 6.195)  # the hysplex's posts on the west sill
ARM_X = (6.2, 6.25)  # its bars, on the posts' east faces (to the camera)
ARM_Z = 1.0  # their pivots: a bar of 0.86 m hangs clear of the sill
POST_TOP = 1.1
PERIOD = 8.0
STORIES = {"apollo": "ołtarzyk Apolla w południowo-wschodnim narożniku: ołtarz z lirą i wieńcem laurowym",
           "prizes": "stół nagród w południowo-wschodnim narożniku: marmurowy stół z wieńcami oliwnymi i gałązkami palmy, obok dwie amfory z oliwą dla zwycięzców",
           "judges": "trybuna sędziów pod purpurowym baldachimem na czterech słupach z frędzlami"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _row(i):
    """The i-th row of the stands from the arena: its radii and its seat's top."""
    r0 = WALL_R + ROW_D * i
    return r0, r0 + ROW_D, WALL_Z + RISER * (i + 1)


def _ys(side, r0, r1):
    """The band r0-r1 on a straight (side -1 north, +1 south) as y0, y1."""
    return (C[1] - r1, C[1] - r0) if side < 0 else (C[1] + r0, C[1] + r1)


def _cuts(lo, hi, gaps):
    """The pieces of lo-hi outside the gaps (each (a, b))."""
    out, x = [], lo
    for a, c in sorted(gaps):
        if c <= lo or a >= hi:
            continue
        if a > x:
            out.append((x, a))
        x = max(x, c)
    if x < hi:
        out.append((x, hi))
    return out


def _band(b, g, side, xa, xb, r0, r1, zt, part, seat=True, piece=0.6, stage=0.1):
    """Stone along a straight between xa and xb, r0-r1 from the arena's axis, up to zt: in blocks about `piece` long,
    each blue-grey stone with a slab of `part` on top (a seat reaching 3 cm toward the arena, or flush)."""
    y0, y1 = _ys(side, r0, r1)
    if not b.detail:
        b.box(t(xa), t(y0), 0, t(xb - xa), t(y1 - y0), t(zt), "stone", stage=stage, tint=0.5)
        return
    m = max(1, round((xb - xa) / piece))
    over = 0.03 if seat else 0.0
    sy0, sy1 = (y0, y1 + over) if side < 0 else (y0 - over, y1)
    for j in range(m):
        s0 = xa + (xb - xa) * j / m + (0.003 if j else 0.0)
        s1 = xa + (xb - xa) * (j + 1) / m - (0.003 if j < m - 1 else 0.0)
        b.box(t(s0), t(y0), 0, t(s1 - s0), t(y1 - y0), t(zt - 0.05), "stone_cool", stage=stage, tint=g.uniform(0.4, 0.6))
        b.cbox(t(s0), t(sy0), t(zt - 0.05), t(s1 - s0), t(sy1 - sy0), t(0.05), t(0.006), part, stage=stage + 0.04,
               tint=g.uniform(0.45, 0.7))


def _arc(b, g, c, r0, r1, a0, a1, zt, part, seat=True, piece=0.55, stage=0.1):
    """The same on a half circle about c, between angles a0 and a1 (the theatre's wedges, ch. 59)."""
    rm = (r0 + r1) / 2
    if not b.detail:
        sector(b, c, r0, r1, a0, a1, 0.0, zt, zt, "stone", stage=stage, tint=0.5, segs=max(2, math.ceil((a1 - a0) * r1 / 0.35)))
        return
    m = max(1, round((a1 - a0) * rm / piece))
    for j in range(m):
        s0, s1 = a0 + (a1 - a0) * j / m, a0 + (a1 - a0) * (j + 1) / m
        gap = 0.003 / rm
        s0, s1 = s0 + (gap if j else 0.0), s1 - (gap if j < m - 1 else 0.0)
        sector(b, c, r0, r1, s0, s1, 0.0, zt - 0.05, zt - 0.05, "stone_cool", stage=stage, tint=g.uniform(0.4, 0.6), segs=2)
        sector(b, c, r0 - (0.03 if seat else 0.0), r1, s0, s1, zt - 0.05, zt, zt, part, stage=stage + 0.04,
               tint=g.uniform(0.45, 0.7), segs=2)


WEST = (0.5 * math.pi, 1.5 * math.pi)  # the west half circle's angles about (XW, C[1]): south, west, north
EAST = (-0.5 * math.pi, 0.5 * math.pi)


def arena(b, rng):
    """The sand: the straight between the two sills and the two half circles, five lanes scratched along the
    straight; the two sills of marble across it, three strips each with two grooves between them."""
    g = random.Random(b.name.replace("_lod1", "") + " arena")
    det = b.detail
    y0, y1 = C[1] - ARENA_R, C[1] + ARENA_R
    b.solid("arena", t(XW), t(y0), 0, t(XE), t(y1), t(SAND), block="arena")
    for cx, (a0, a1) in ((XW, WEST), (XE, EAST)):
        arc_solids(b, "arena", (cx, C[1]), 0.0, ARENA_R, a0, a1, 0.0, SAND, 8, block="arena")
        sector(b, (cx, C[1]), 0.05, ARENA_R, a0, a1, 0.0, SAND, SAND, "sand", stage=0.3, tint=0.55, segs=24 if det else 12)
    b.box(t(SILLS[0][1]), t(y0), 0, t(SILLS[1][0] - SILLS[0][1]), t(y1 - y0), t(SAND), "sand", stage=0.3, tint=0.55)
    if det:  # the lanes' lines scratched in the sand, a little darker
        for k in range(1, LANES):
            yy = y0 + LANE * k
            b.box(t(SILLS[0][1] + 0.05), t(yy - 0.006), t(SAND), t(SILLS[1][0] - SILLS[0][1] - 0.1), t(0.012), t(0.004),
                  "sand", stage=0.31, tint=0.25)
    for s0, s1 in SILLS:
        b.solid("sill", t(s0), t(y0), 0, t(s1), t(y1), t(SILL_TOP), block="arena")
        w = s1 - s0
        strips = [(0.0, 0.3), (0.36, 0.64), (0.7, 1.0)]  # three strips, a groove of 6 % between each
        if not det:  # without their chamfers (one slab 32 cm wide, 3.6 cm thin, would grow to 12 cm)
            for a, c in strips + [(0.3, 0.7)]:
                b.box(t(s0 + w * a), t(y0), 0, t(w * (c - a)), t(y1 - y0), t(SILL_TOP if c - a < 0.4 else 0.018),
                      "marble", stage=0.25, tint=0.6)
            continue
        for a, c in strips:
            b.cbox(t(s0 + w * a), t(y0), 0, t(w * (c - a)), t(y1 - y0), t(SILL_TOP), t(0.006), "marble", stage=0.25,
                   tint=g.uniform(0.5, 0.65))
        for a, c in ((0.3, 0.36), (0.64, 0.7)):  # the grooves' floors
            b.box(t(s0 + w * a), t(y0), 0, t(w * (c - a)), t(y1 - y0), t(0.018), "marble", stage=0.25, tint=0.4)


def arena_wall(b, rng):
    """The wall round the arena, 0.5 m, of blue-grey blocks under a marble coping, open at the passage."""
    g = random.Random(b.name.replace("_lod1", "") + " wall")
    for side in (-1, 1):
        for xa, xb in _cuts(XW, XE, [PASSAGE] if side > 0 else []):
            y0, y1 = _ys(side, ARENA_R, WALL_R)
            b.solid("arena wall", t(xa), t(y0), 0, t(xb), t(y1), t(WALL_Z), block="wall")
            _band(b, g, side, xa, xb, ARENA_R, WALL_R, WALL_Z, "marble", seat=False, piece=0.7, stage=0.08)
    for cx, (a0, a1) in ((XW, WEST), (XE, EAST)):
        arc_solids(b, "arena wall", (cx, C[1]), ARENA_R, WALL_R, a0, a1, 0.0, WALL_Z, 10, block="wall")
        _arc(b, g, (cx, C[1]), ARENA_R, WALL_R, a0, a1, WALL_Z, "marble", seat=False, piece=0.65, stage=0.08)
    wall_paint(b)


PAINT = (0.18, 0.4)  # the painted band on the arena wall's face to the sand (m above the sand's foot)


def wall_paint(b):
    """A band of blue paint along the wall's face to the sand, an ochre meander on it on the straights between the
    sills, two ochre lines on it round the half circles (STYL-BUDOWLI ch. 2: painted bands and meanders)."""
    det = b.detail
    z0, z1 = PAINT
    xa, xb = SILLS[0][1] + 0.03, SILLS[1][0] - 0.03
    for side in (-1, 1):
        face = C[1] + side * ARENA_R
        for sa, sb in _cuts(xa, xb, [PASSAGE] if side > 0 else []):
            y0, y1 = sorted((face, face - side * 0.006))
            b.box(t(sa), t(y0), t(z0), t(sb - sa), t(y1 - y0), t(z1 - z0), "blue_paint", stage=0.1, tint=0.5)
            if det:  # the key's strokes 1.2 cm proud of the band; D.meander's offset: outward +1 from y0, -1 from y0 + 2.4 cm
                n = int((sb - sa - 0.04) / 0.2)
                x0 = sa + (sb - sa - n * 0.2) / 2
                D.meander(b, x0, face - side * 0.006 + (0.024 if side > 0 else 0.0), n * 0.2, z0 + 0.045, along_x=True,
                          outward=-side, unit=0.1, part="ochre", stage=0.11)
    for cx, (a0, a1) in ((XW, WEST), (XE, EAST)):
        sector(b, (cx, C[1]), ARENA_R - 0.006, ARENA_R, a0, a1, z0, z1, z1, "blue_paint", stage=0.1, tint=0.5,
               segs=24 if det else 10)
        if det:
            for zl in (z0 + 0.03, z0 + 0.03 + 0.115 + 0.1):
                sector(b, (cx, C[1]), ARENA_R - 0.018, ARENA_R - 0.006, a0, a1, zl, zl + 0.018, zl + 0.018, "ochre",
                       stage=0.11, tint=0.5, segs=24)


def _steps(b, side_or_c, r0, r1, zt, at):
    """Two half steps of an aisle through a row: on a straight at x `at` (side_or_c -1 or 1), or on a half circle
    about side_or_c at the angle `at`."""
    rm = (r0 + r1) / 2
    if isinstance(side_or_c, tuple):
        hw = AISLE_W / 2 / rm
        sector(b, side_or_c, r0, rm, at - hw, at + hw, 0.0, zt - RISER / 2, zt - RISER / 2, "stone", stage=0.12, tint=0.62, segs=1)
        sector(b, side_or_c, rm, r1, at - hw, at + hw, 0.0, zt, zt, "stone", stage=0.12, tint=0.62, segs=1)
        return
    for (ra, rb), z in (((r0, rm), zt - RISER / 2), ((rm, r1), zt)):
        y0, y1 = _ys(side_or_c, ra, rb)
        b.box(t(at - AISLE_W / 2), t(y0), 0, t(AISLE_W), t(y1 - y0), t(z), "stone", stage=0.12, tint=0.62)


def _ashlar_straight(b, g, side, xa, xb, r0, r1, top):
    y0, y1 = _ys(side, r0, r1)
    if not b.detail:
        b.box(t(xa), t(y0), 0, t(xb - xa), t(y1 - y0), t(top), "stone_cool", stage=0.1, tint=0.5)
        return
    z, row = 0.0, 0
    while z < top - 0.01:
        z1 = min(z + 0.31, top)
        xs = [xa] + [xa + 0.62 * (k + 0.5 * (row % 2)) for k in range(1, 40) if xa + 0.62 * (k + 0.5 * (row % 2)) < xb - 0.1] + [xb]
        for s0, s1 in zip(xs, xs[1:]):
            b.box(t(s0 + 0.002), t(y0), t(z), t(s1 - s0 - 0.004), t(y1 - y0), t(z1 - z - 0.004), "stone_cool", stage=0.1,
                  tint=g.uniform(0.4, 0.6))
        z, row = z1, row + 1


def _ashlar_arc(b, g, c, r0, r1, a0, a1, top):
    if not b.detail:
        sector(b, c, r0, r1, a0, a1, 0.0, top, top, "stone_cool", stage=0.1, tint=0.5, segs=24)
        return
    z, row = 0.0, 0
    n = 22
    while z < top - 0.01:
        z1 = min(z + 0.31, top)
        for i in range(n + 1):
            a = a0 + max(0.0, (i - 0.5 * (row % 2)) / n) * (a1 - a0)
            c1 = a0 + min(1.0, (i + 1 - 0.5 * (row % 2)) / n) * (a1 - a0)
            if c1 - a < 1e-3:
                continue
            gap = 0.002 / r1
            sector(b, c, r0, r1, a + (gap if a > a0 else 0), c1 - (gap if c1 < a1 else 0), z, z1 - 0.004, z1 - 0.004,
                   "stone_cool", stage=0.1, tint=g.uniform(0.4, 0.6), segs=3)
        z, row = z1, row + 1


def _sloped_wall(b, name, xa, xb, ya, yb, z_low_at_ya, z_low, z_high):
    """A wall from ya to yb whose top falls from z_high to z_low toward the arena (z_low at ya if z_low_at_ya)."""
    b.solid(name, t(xa), t(min(ya, yb)), 0, t(xb), t(max(ya, yb)), t(z_high), block="stands")
    b.hexa(_T([(xx, yy, ((z_low if (yy == ya) == z_low_at_ya else z_high) if up else 0.0)) for up in (False, True)
               for yy in (min(ya, yb), max(ya, yb)) for xx in (xa, xb)]), "stone_cool", stage=0.1, tint=0.55)


def stands(b, rng):
    """The stands: four rows along both straights and round the west half circle, the front row of marble (the
    seats of honour), aisles of half steps, the judges' stand of marble with four thrones in place of the two front
    rows in the middle of the north straight; a back wall of ashlar with a coping; an end wall where the rows stop
    at the east terrace; the passage's two side walls through the south rows."""
    g = random.Random(b.name.replace("_lod1", "") + " stands")
    det = b.detail
    wc = (XW, C[1])
    for i in range(ROWS):
        r0, r1, zt = _row(i)
        part = "marble" if i == 0 else "stone"
        for side in (-1, 1):
            gaps = [(a - AISLE_W / 2, a + AISLE_W / 2) for a in AISLES]
            if side > 0:
                gaps.append((GATE[0], GATE[1]))
            elif i < 2:
                gaps.append(STAND)
            y0, y1 = _ys(side, r0, r1)
            for xa, xb in _cuts(XW, ROW_END, gaps):
                b.solid("seat row", t(xa), t(y0), 0, t(xb), t(y1), t(zt), block="stands")
                _band(b, g, side, xa, xb, r0, r1, zt, part)
            for a in AISLES:
                _steps(b, side, r0, r1, zt, a)
        arc_solids(b, "seat row", wc, r0, r1, WEST[0], WEST[1], 0.0, zt, 10 + 2 * i, block="stands")
        hw = AISLE_W / 2 / ((r0 + r1) / 2)
        cuts = [WEST[0]] + [a + s * hw for a in RING_AISLES for s in (-1, 1)] + [WEST[1]]
        for k in range(0, len(cuts), 2):
            _arc(b, g, wc, r0, r1, cuts[k], cuts[k + 1], zt, part)
        for a in RING_AISLES:
            _steps(b, wc, r0, r1, zt, a)
    # The judges' stand: a marble block over the two front rows, four thrones with backs on it, facing the arena.
    sy0, sy1 = _ys(-1, WALL_R, _row(1)[1])
    b.solid("judges' stand", t(STAND[0]), t(sy0), 0, t(STAND[1]), t(sy1), t(STAND_TOP), block="stands")
    b.cbox(t(STAND[0]), t(sy0), 0, t(STAND[1] - STAND[0]), t(sy1 - sy0), t(STAND_TOP), t(0.015), "marble", stage=0.15, tint=0.6)
    for k in range(4):
        cx = STAND[0] + 0.45 + (STAND[1] - STAND[0] - 0.9) * k / 3
        cy = sy1 - 0.4
        b.solid("throne", t(cx - 0.27), t(cy - 0.25), t(STAND_TOP), t(cx + 0.27), t(cy + 0.25), t(STAND_TOP + 0.95), block="stands")
        b.cbox(t(cx - 0.26), t(cy - 0.22), t(STAND_TOP), t(0.52), t(0.46), t(0.42), t(0.012), "marble", stage=0.16, tint=0.65)
        b.cbox(t(cx - 0.27), t(cy - 0.25), t(STAND_TOP + 0.42), t(0.54), t(0.12), t(0.53), t(0.012), "marble", stage=0.17, tint=0.6)
        if det:
            for s in (-1, 1):  # its arms
                b.cbox(t(cx + s * 0.22 - 0.04), t(cy - 0.13), t(STAND_TOP + 0.42), t(0.08), t(0.33), t(0.2), t(0.01), "marble",
                       stage=0.17, tint=0.66)
    # The back wall, in courses of ashlar, a coping on it: along both straights to the terrace, round the west end.
    w0, w1 = BACK
    for side in (-1, 1):
        for xa, xb in _cuts(XW, XE, [(GATE[0], GATE[1])] if side > 0 else []):
            y0, y1 = _ys(side, w0, w1)
            b.solid("back wall", t(xa), t(y0), 0, t(xb), t(y1), t(BACK_TOP + 0.04), block="stands")
            _ashlar_straight(b, g, side, xa, xb, w0, w1, BACK_TOP)
            cy0, cy1 = _ys(side, w0 - 0.02, w1 + 0.02)
            b.cbox(t(xa), t(cy0), t(BACK_TOP), t(xb - xa), t(cy1 - cy0), t(0.04), t(0.008), "stone_cool", stage=0.16, tint=0.7)
    arc_solids(b, "back wall", wc, w0, w1, WEST[0], WEST[1], 0.0, BACK_TOP + 0.04, 24, block="stands")
    _ashlar_arc(b, g, wc, w0, w1, WEST[0], WEST[1], BACK_TOP)
    sector(b, wc, w0 - 0.02, w1 + 0.02, WEST[0], WEST[1], BACK_TOP, BACK_TOP + 0.04, BACK_TOP + 0.04, "stone_cool", stage=0.16,
           tint=0.7, segs=32)
    # A red band painted along the back wall's face to the arena under its coping, seen across the sand.
    pz = (BACK_TOP - 0.3, BACK_TOP - 0.1)
    for side in (-1, 1):
        for xa, xb in _cuts(XW, ROW_END, [(GATE[0], GATE[1])] if side > 0 else []):
            y0, y1 = sorted((C[1] + side * w0, C[1] + side * (w0 - 0.006)))
            b.box(t(xa), t(y0), t(pz[0]), t(xb - xa), t(y1 - y0), t(pz[1] - pz[0]), "red_paint", stage=0.16, tint=0.5)
    sector(b, wc, w0 - 0.006, w0, WEST[0], WEST[1], pz[0], pz[1], pz[1], "red_paint", stage=0.16, tint=0.5, segs=32 if det else 12)
    # The end walls at the east terrace, their top falling with the rows; the passage's side walls.
    for side in (-1, 1):
        y_in, y_out = C[1] + side * WALL_R, C[1] + side * w0
        _sloped_wall(b, "stand end wall", ROW_END, XE, y_in, y_out, True, _row(0)[2] + 0.08, BACK_TOP)
    for xa, xb in ((GATE[0], PASSAGE[0]), (PASSAGE[1], GATE[1])):
        _sloped_wall(b, "passage wall", xa, xb, C[1] + WALL_R, C[1] + w0, True, _row(0)[2] + 0.08, BACK_TOP)


def terrace(b, rng):
    """The east end: a paved terrace on the half circle at the wall's height, a half circle of seven Doric columns on
    it under a curved beam of blue-grey stone with a marble moulding."""
    g = random.Random(b.name.replace("_lod1", "") + " terrace")
    det = b.detail
    ec = (XE, C[1])
    r0, r1 = WALL_R, BACK[1]
    arc_solids(b, "terrace", ec, r0, r1, EAST[0], EAST[1], 0.0, WALL_Z, 14, block="terrace")
    sector(b, ec, r0, r1, EAST[0], EAST[1], 0.0, WALL_Z - 0.05, WALL_Z - 0.05, "stone_cool", stage=0.1, tint=0.5, segs=24)
    n = 12  # the paving: slabs in two rings, a teal and a rose slab by turns in a light stone (STYL-BUDOWLI ch. 2)
    for i in range(n):
        a0, a1 = EAST[0] + (EAST[1] - EAST[0]) * i / n, EAST[0] + (EAST[1] - EAST[0]) * (i + 1) / n
        for j, (ra, rb) in enumerate(((r0, (r0 + r1) / 2), ((r0 + r1) / 2, r1))):
            gap = 0.003 / rb if det else 0.0
            part = "stone" if (i + j) % 2 else ("teal_stone" if j == 0 else "rose_stone")
            sector(b, ec, ra + (0.002 if det and ra > r0 else 0), rb, a0 + (gap if i else 0), a1 - (gap if i < n - 1 else 0),
                   WALL_Z - 0.05, WALL_Z, WALL_Z, part, stage=0.14, tint=g.uniform(0.45, 0.65), segs=2)
    span = math.pi / COL_N
    for k in range(COL_N):
        a = EAST[0] + span * (k + 0.5)
        D.doric_column(b, ec[0] + COL_R * math.cos(a), ec[1] + COL_R * math.sin(a), WALL_Z, BEAM[2] - WALL_Z, radius=COL_RAD,
                       stage=0.45, group="colonnade")
    lo, hi = EAST[0] + span * 0.5 - 0.3 / COL_R, EAST[1] - span * 0.5 + 0.3 / COL_R  # the beam: 0.3 m past the end columns
    b0, b1, z0, z1 = BEAM
    arc_solids(b, "colonnade beam", ec, b0, b1, lo, hi, z0, z1 + 0.05, 16, block="colonnade")
    m = 14 if det else 6
    for i in range(m):
        a0, a1 = lo + (hi - lo) * i / m, lo + (hi - lo) * (i + 1) / m
        gap = 0.003 / b1 if det else 0.0
        sector(b, ec, b0, b1, a0 + (gap if i else 0), a1 - (gap if i < m - 1 else 0), z0, z1, z1, "stone_cool", stage=0.5,
               tint=g.uniform(0.45, 0.6), segs=3)
    sector(b, ec, b0 - 0.03, b1 + 0.03, lo - 0.01, hi + 0.01, z1, z1 + 0.05, z1 + 0.05, "marble", stage=0.52, tint=0.7,
           segs=28 if det else 10)
    if det:  # a band of marble discs along the beam's face to the arena
        for i in range(10):
            a = lo + (hi - lo) * (i + 0.5) / 10
            da = 0.06 / b0
            sector(b, ec, b0 - 0.012, b0 + 0.001, a - da, a + da, z0 + 0.08, z0 + 0.2, z0 + 0.2, "marble", stage=0.52, segs=2,
                   tint=0.75)


@makes("cloth")
def cushions(b, rng):
    """A purple cushion with a saffron edge on each of the judges' thrones."""
    sy0, sy1 = _ys(-1, WALL_R, _row(1)[1])
    for k in range(4):
        cx = STAND[0] + 0.45 + (STAND[1] - STAND[0] - 0.9) * k / 3
        cy = sy1 - 0.4
        b.cbox(t(cx - 0.17), t(cy - 0.12), t(STAND_TOP + 0.42), t(0.34), t(0.31), t(0.05), t(0.015), "purple_cloth", stage=0.6,
               tint=0.5)  # before the throne's back (from cy - 0.13), between its arms
        if b.detail:  # the edge along its front, to the arena
            b.box(t(cx - 0.175), t(cy + 0.19), t(STAND_TOP + 0.42), t(0.35), t(0.012), t(0.03), "saffron_cloth", stage=0.6, tint=0.5)


@makes("cloth")
def banners(b, rng):
    """Six banners hung under the colonnade's beam between its columns, to the sand: purple and saffron by turns,
    each cut to a point at its foot, on a bronze rod."""
    det = b.detail
    ec = (XE, C[1])
    span = math.pi / COL_N
    r, top, w, L = BEAM[0] - 0.02, BEAM[2] - 0.01, 0.34, 0.62  # under the beam's inner edge, on its rod
    for k in range(COL_N - 1):
        a = EAST[0] + span * (k + 1)
        da = w / 2 / r
        xs = [ec[0] + rr * math.cos(a + s_ * da) for rr in (r - 0.06, r) for s_ in (-1, 1)]
        ys = [ec[1] + rr * math.sin(a + s_ * da) for rr in (r - 0.06, r) for s_ in (-1, 1)]
        b.prop("banner %d" % (k + 1), t(min(xs)), t(min(ys)), t(top - L * 1.18), t(max(xs)), t(max(ys)), t(top + 0.005))

        def cloth(u, v, a=a, da=da):
            aa = a + (u - 0.5) * 2 * da
            rr = r - 0.012 - 0.025 * math.sin(math.pi * v) * (math.sin(3 * math.pi * u) if det else 0.0)
            z = top - L * v * (1.0 + 0.16 * (1.0 - abs(2 * u - 1)))
            return t(ec[0] + rr * math.cos(aa)), t(ec[1] + rr * math.sin(aa)), t(z)
        b.surface(cloth, 6 if det else 2, 6 if det else 1, "purple_cloth" if k % 2 == 0 else "saffron_cloth", stage=0.6,
                  tint=0.5)
        if det:
            p0 = (ec[0] + (r - 0.012) * math.cos(a - da * 1.1), ec[1] + (r - 0.012) * math.sin(a - da * 1.1), top)
            p1 = (ec[0] + (r - 0.012) * math.cos(a + da * 1.1), ec[1] + (r - 0.012) * math.sin(a + da * 1.1), top)
            b.tube_path(_T([p0, p1]), t(0.008), "bronze", sides=6, stage=0.6)


def gate(b, rng):
    """The way in from the south: two marble pillars at the stands' back, a lintel over them with ΣΤΑΔΙΟΝ cut and
    painted in it; a path of slabs from the plot's edge through the passage to the sand."""
    import bo_watch as WT
    xa, xb, y0, y1, h = GATE
    det = b.detail
    for px in (xa, xb - 0.3):
        b.solid("gate pillar", t(px), t(y0), 0, t(px + 0.3), t(y1), t(h), block="gate")
        b.cbox(t(px), t(y0), 0, t(0.3), t(y1 - y0), t(h), t(0.015), "marble", stage=0.3, tint=0.6)
        if det:  # a capital: a wider slab
            b.cbox(t(px - 0.03), t(y0 - 0.03), t(h - 0.1), t(0.36), t(y1 - y0 + 0.06), t(0.1), t(0.012), "marble", stage=0.32,
                   tint=0.68)
    b.solid("gate lintel", t(xa - 0.1), t(y0 - 0.03), t(h), t(xb + 0.1), t(y1 + 0.03), t(h + 0.34), block="gate")
    b.cbox(t(xa - 0.1), t(y0 - 0.03), t(h), t(xb - xa + 0.2), t(y1 - y0 + 0.06), t(0.3), t(0.015), "marble", stage=0.4, tint=0.62)
    b.cbox(t(xa - 0.13), t(y0 - 0.05), t(h + 0.3), t(xb - xa + 0.26), t(y1 - y0 + 0.1), t(0.05), t(0.01), "marble", stage=0.42,
           tint=0.7)
    if det:
        WT.inscription(b, xa, xb, y1 + 0.03, h + 0.24, ["ΣΤΑΔΙΟΝ"], height=0.13, stroke=0.009)
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    k, y = 0, H - 0.02
    while y > C[1] + ARENA_R + 0.1:
        sw = g.uniform(0.36, 0.42)
        yy = max(C[1] + ARENA_R + 0.02, y - sw)
        for c_, xx in enumerate((9.62, 10.02)):  # a chequer of porphyry and light stone
            b.solid("path %d" % k, t(xx), t(yy), 0, t(xx + 0.36), t(y), t(0.11), block="path")
            b.cbox(t(xx), t(yy), 0, t(0.36), t(y - yy), t(0.11), t(0.02), "porphyry" if (k // 2 + c_) % 2 else "stone",
                   stage=0.1, tint=g.uniform(0.35, 0.65))
            k += 1
        y = yy - 0.02


# The facade outside the back wall (owner 2026-12-04, with the reference's screenshot: "dodaj efektowne zdobienia na
# brzegach stadionu ... tam jedną z fasady podtrzymywały wyżłobione rzeźby - możesz dodać siłaczy, filozofów,
# rydwany, kolumny"): on the south straight and round the west half circle (the faces the camera sees in both
# orientations) a plinth, telamons (strongmen, arms up) carrying the architrave turn about with engaged Doric
# columns, a frieze of blue-grey stone with a chariot race carved in marble, a cornice, philosophers in marble
# standing on it over the telamons; the north straight (never toward the camera) with the plinth, the columns and
# the entablature only. Radii from the arena's axis (m) and heights:
FAC = dict(face=BACK[1], plinth=(0.15, 0.3), arch=(0.26, 1.75, 1.85), frieze=(0.2, 1.85, 2.37), cornice=(0.32, 2.37, 2.47),
           step=0.8, relief=1.1)
RELIEF_S = 0.26  # the chariots carved at 0.26 of life: a horse 0.43 m, the charioteer's head 0.49 m over the frieze's foot
TEL_H = 1.27  # a telamon from the plinth's top: its palms (1.92 h / 1.7) under the architrave at 1.75 m
SAGE_H = 0.95


def _m(v):
    return v / t(1.0)


def _place(b, build, at, normal, scale=(1.0, 1.0, 1.0), name=None, retag=None, stage=0.55, tint=0.6, detail=None):
    """Build `build(b)` about the origin (m: x along the facade, y out of it, z up), then scale it, turn its +y to
    `normal` (a unit vector in the plan, x east, y south) and move its origin to `at` (x, y, z in m); what it
    registered goes (it was at the origin), a solid `name` round it instead. `retag`: every face of it in that
    material (a carving). `detail`: built as that view (a relief small enough to carve plainly)."""
    import bo_asset as A
    b.bm.verts.ensure_lookup_table()
    b.bm.faces.ensure_lookup_table()
    nv, nf, ns, npr = len(b.bm.verts), len(b.bm.faces), len(b.solids), len(b.props)
    keep = b.detail
    b.detail = keep if detail is None else detail
    build(b)
    b.detail = keep
    b.bm.verts.ensure_lookup_table()
    b.bm.faces.ensure_lookup_table()
    del b.solids[ns:]
    del b.props[npr:]
    nx, ny = normal
    tx, ty = ny, -nx
    sx, sy, sz = scale
    lo, hi = [1e9] * 3, [-1e9] * 3
    for v in b.bm.verts[nv:]:
        lx, ly, lz = _m(v.co.x) * sx, -_m(v.co.y) * sy, _m(v.co.z) * sz
        p = (at[0] + lx * tx + ly * nx, at[1] + lx * ty + ly * ny, at[2] + lz)
        v.co = (t(p[0]), -t(p[1]), t(p[2]))
        for i in range(3):
            lo[i], hi[i] = min(lo[i], p[i]), max(hi[i], p[i])
    if retag:
        b._tag(list(b.bm.faces[nf:]), retag, stage, False, False, A.STILL, (0, 0), tint)
    if name:
        b.solid(name, t(lo[0]), t(lo[1]), t(lo[2]), t(hi[0]), t(hi[1]), t(hi[2]), block="facade")


def _telamon(b):
    import bo_sculptor as SC
    SC.figure(b, 0.0, 0.0, 0.0, TEL_H, part="marble", tint=0.62, lift=True)


def _sage(b, k):
    """A philosopher in a long robe on a small plinth, a beard, a scroll in his right hand (or a staff, by k)."""
    import bo_sculptor as SC
    import bo_sculpt as K
    b.cbox(t(-0.14), t(-0.14), 0, t(0.28), t(0.28), t(0.1), t(0.01), "marble", stage=0.6, tint=0.7)
    SC.figure(b, 0.0, 0.0, 0.1, SAGE_H, part="marble", robed=True, tint=0.6)
    s = SAGE_H / 1.7
    K.blob(b, (0.0, 0.075 * s, 0.1 + 1.55 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
           lambda u, v, w: 0.06 * s / math.sqrt(u * u + (v / 1.4) ** 2 + (w / 0.8) ** 2), "marble",
           rings=5 if b.detail else 3, segs=8 if b.detail else 4, tint=0.5)  # the beard
    hx, hy, hz = 0.245 * s, 0.05 * s, 0.1 + 0.9 * s
    if k % 2:  # a staff from the ground to over the shoulder
        b.tube_path([(t(hx + 0.02), t(hy), t(0.1)), (t(hx + 0.02), t(hy), t(0.1 + 1.6 * s))], t(0.012), "marble",
                    sides=6 if b.detail else 3, stage=0.6, tint=0.6)
    else:  # a scroll held across
        b.tube_path([(t(hx - 0.07), t(hy + 0.02), t(hz)), (t(hx + 0.07), t(hy + 0.02), t(hz))], t(0.02), "marble",
                    sides=8 if b.detail else 4, stage=0.6, tint=0.7)


@makes("hide")  # the chariot's floor of thongs: carved in marble with the rest (`retag`)
def _race(b):
    """A two-horse chariot racing east with its charioteer, life size about the origin (carved small by _place)."""
    import bo_ranch as RA
    import bo_sculptor as SC
    RA.chariot(b, 0.0, 0.0, trestle=False, props=False)
    SC.figure(b, 0.05, 0.0, 0.57, 1.3, part="marble", robed=True, tint=0.6)  # the charioteer on the car's floor
    for k, hy in enumerate((-0.36, 0.36)):
        RA._horse(b, 2.0, hy, 0.0, 0.0, 1.0, "marble", "marble", 0.0, None, None, None)


def _straight_facade(b, g, side, xa, xb, figures=True):
    """The facade on a straight from xa to xb (side -1 north, 1 south)."""
    f = FAC
    face = C[1] + side * f["face"]

    def band(d, z0, z1, part, tint, pieces=1):
        y0, y1 = sorted((face, face + side * d))
        for j in range(pieces):
            s0, s1 = xa + (xb - xa) * j / pieces, xa + (xb - xa) * (j + 1) / pieces
            gap = 0.002 if (b.detail and pieces > 1) else 0.0
            b.box(t(s0 + (gap if j else 0)), t(y0), t(z0), t(s1 - s0 - (gap if j else 0) - (gap if j < pieces - 1 else 0)),
                  t(y1 - y0), t(z1 - z0), part, stage=0.5, tint=g.uniform(0.5, 0.65) if pieces > 1 else tint)
        b.solid("facade band", t(xa), t(y0), t(z0), t(xb), t(y1), t(z1), block="facade")
    n = max(1, round((xb - xa) / 0.8))
    band(f["plinth"][0], 0.0, f["plinth"][1], "stone", 0.5, n if b.detail else 1)
    band(f["arch"][0], f["arch"][1], f["arch"][2], "marble", 0.62, n if b.detail else 1)
    band(f["frieze"][0], f["frieze"][1], f["frieze"][2], "stone_cool", 0.55, n if b.detail else 1)
    band(f["cornice"][0], f["cornice"][1], f["cornice"][2], "marble", 0.7)
    for d, z0, z1, part in _coats():  # the paint on the frieze's ground and the architrave's fillet
        y0, y1 = sorted((face + side * f[d][0], face + side * (f[d][0] + 0.006)))
        b.box(t(xa), t(y0), t(z0), t(xb - xa), t(y1 - y0), t(z1 - z0), part, stage=0.52, tint=0.5)
    sup = [xa + f["step"] * (k + 0.5) for k in range(int((xb - xa) / f["step"] + 1e-6))]
    _supports(b, [((x, face), (0.0, side)) for x in sup], figures)
    if figures:
        rel = [xa + f["relief"] * (k + 0.5) + ((xb - xa) % f["relief"]) / 2 for k in range(int((xb - xa) / f["relief"] + 1e-6))]
        _reliefs(b, [((x, face), (0.0, side)) for x in rel])


def _arc_facade(b, g, c, a0, a1):
    """The facade round a half circle about c from angle a0 to a1."""
    f = FAC
    r0 = f["face"]
    det = b.detail
    for key, part, tint, z in (("plinth", "stone", 0.5, (0.0, f["plinth"][1])), ("arch", "marble", 0.62, f["arch"][1:]),
                               ("frieze", "stone_cool", 0.55, f["frieze"][1:]), ("cornice", "marble", 0.7, f["cornice"][1:])):
        d = f[key][0]
        arc_solids(b, "facade band", c, r0, r0 + d, a0, a1, z[0], z[1], 14, block="facade")
        n = 18 if (det and key != "cornice") else 1
        for i in range(n):
            s0, s1 = a0 + (a1 - a0) * i / n, a0 + (a1 - a0) * (i + 1) / n
            gap = 0.002 / r0 if n > 1 else 0.0
            sector(b, c, r0, r0 + d, s0 + (gap if i else 0), s1 - (gap if i < n - 1 else 0), z[0], z[1], z[1], part, stage=0.5,
                   tint=g.uniform(0.5, 0.65) if n > 1 else tint, segs=3 if n > 1 else 36)
    for d, z0, z1, part in _coats():
        sector(b, c, r0 + f[d][0], r0 + f[d][0] + 0.006, a0, a1, z0, z1, z1, part, stage=0.52, tint=0.5, segs=36 if det else 18)
    rm = r0 + 0.14
    ns = int((a1 - a0) * rm / f["step"])
    da = (a1 - a0) / ns
    pts = [a0 + da * (k + 0.5) for k in range(ns)]
    _supports(b, [((c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a)), (math.cos(a), math.sin(a))) for a in pts], True)
    nr = int((a1 - a0) * (r0 + 0.23) / f["relief"])
    dr = (a1 - a0) / nr
    _reliefs(b, [((c[0] + r0 * math.cos(a), c[1] + r0 * math.sin(a)), (math.cos(a), math.sin(a)))
                 for a in (a0 + dr * (k + 0.5) for k in range(nr))])


def _coats():
    """The facade's paint: the frieze's ground blue behind the marble chariots (carvings on a painted ground, as the
    Greeks painted theirs), a red fillet along the architrave's top."""
    f = FAC
    return (("frieze", f["frieze"][1], f["frieze"][2], "blue_paint"), ("arch", f["arch"][2] - 0.035, f["arch"][2], "red_paint"))


def _supports(b, spots, figures):
    """Along the facade, at each spot ((x, y) on the wall's face, its outward normal): telamons and engaged Doric
    columns by turns (columns only without figures), a philosopher on the cornice over each telamon."""
    f = FAC
    z0, z1 = f["plinth"][1], f["arch"][1]
    for k, ((x, y), n) in enumerate(spots):
        at = (x + n[0] * 0.14, y + n[1] * 0.14, z0)
        if figures and k % 2 == 0:
            _place(b, _telamon, at, n, scale=(1.18, 1.1, 1.0), name="telamon")
            _place(b, lambda bb, k=k: _sage(bb, k // 2), (x + n[0] * 0.0, y + n[1] * 0.0, f["cornice"][2]), n, name="philosopher")
        else:
            _place(b, lambda bb: D.doric_column(bb, 0.0, 0.0, 0.0, z1 - z0, radius=0.1, stage=0.45, group="facade"), at, n,
                   name="facade column")


def _reliefs(b, spots):
    """The chariot race on the frieze: each chariot carved at RELIEF_S of life, 6 cm deep, before the frieze's face,
    in the plain forms of the far view (the horses' full anatomy would triple the stadium's triangles for a carving
    0.43 m high); the far view a plain marble panel in its place."""
    f = FAC
    S = RELIEF_S
    d = f["frieze"][0] + 0.035
    for k, ((x, y), n) in enumerate(spots):
        tx, ty = n[1], -n[0]
        if not b.detail:  # the panel: 0.92 x 0.4 m, 3 cm before the frieze
            cx, cy = x + n[0] * (f["frieze"][0] + 0.015), y + n[1] * (f["frieze"][0] + 0.015)
            xs = [cx + tx * u + n[0] * v for u in (-0.46, 0.46) for v in (-0.015, 0.015)]
            ys = [cy + ty * u + n[1] * v for u in (-0.46, 0.46) for v in (-0.015, 0.015)]
            z0, z1 = f["frieze"][1], f["frieze"][1] + 0.46  # on the architrave
            b.hexa(_T([(xs[i], ys[i], z) for z in (z0, z1) for i in (0, 2, 1, 3)]), "marble", stage=0.55, tint=0.72)
            b.solid("chariot relief", t(min(xs)), t(min(ys)), t(z0), t(max(xs)), t(max(ys)), t(z1), block="facade")
            continue
        # the unit runs from about -0.6 to 3.1 m along its heading: its middle onto the spot
        at = (x + n[0] * d - tx * 1.25 * S, y + n[1] * d - ty * 1.25 * S, f["frieze"][1] + 0.025)
        _place(b, _race, at, n, scale=(S, 0.06 / 1.5, S), name="chariot relief", retag="marble", tint=0.72, detail=False)


def facade(b, rng):
    g = random.Random(b.name.replace("_lod1", "") + " facade")
    for xa, xb in ((XW, GATE[0]), (GATE[1], XE)):
        _straight_facade(b, g, 1, xa, xb)
    _straight_facade(b, g, -1, XW, XE, figures=False)
    _arc_facade(b, g, (XW, C[1]), WEST[0], WEST[1])
    for k, px in enumerate((GATE[0] + 0.15, GATE[1] - 0.15)):  # two philosophers on the gate's lintel
        _place(b, lambda bb, k=k: _sage(bb, k + 1), (px, (GATE[2] + GATE[3]) / 2, GATE[4] + 0.35), (0.0, 1.0), name="gate philosopher")


def drop_angle(time):
    """The hysplex's bars (radians down from level) at `time`: shut until 2.5 s; let go, each falls about its pivot
    in 0.45 s (gravity: the angle grows with the time squared), checks at the post's foot and settles with a small
    swing; hanging until 5.5 s; the starter raises them again by 7.0 s, eased; shut to the loop's end."""
    tt = time % PERIOD
    full = math.pi / 2
    if tt < 2.5:
        return 0.0
    if tt < 2.95:
        f = (tt - 2.5) / 0.45
        return full * f * f
    if tt < 5.5:
        s = tt - 2.95
        return full - math.radians(7) * math.exp(-3.0 * s) * abs(math.sin(6.0 * s))
    if tt < 7.0:
        f = (tt - 5.5) / 1.5
        return full * (1 - f * f * (3 - 2 * f))
    return 0.0


def hysplex(b, rng):
    """The starting gate on the west sill: six posts at the lanes' edges, socketed in the sill, a bar across each
    lane pivoted on a bronze pin in the post on its north, on the posts' east faces (to the camera); a cord from each
    bar's pin along the posts' tops to the starter's peg on the arena's wall. The bars are the work loop's groups
    1-5."""
    det = b.detail
    y_lo, y_hi = C[1] - ARENA_R, C[1] + ARENA_R
    py = [y_lo + LANE * k for k in range(LANES + 1)]
    for k, y in enumerate(py):
        ya, yb = max(y_lo, y - 0.035), min(y_hi, y + 0.035)
        b.solid("hysplex post %d" % k, t(POST_X[0]), t(ya), 0, t(POST_X[1]), t(yb), t(POST_TOP))
        b.box(t(POST_X[0]), t(ya), t(SILL_TOP - 0.02), t(POST_X[1] - POST_X[0]), t(yb - ya), t(POST_TOP - SILL_TOP + 0.02), "wood",
              stage=0.6, tint=0.5)
        if det:  # a bronze cap
            b.cbox(t(POST_X[0] - 0.005), t(ya - 0.005), t(POST_TOP - 0.02), t(POST_X[1] - POST_X[0] + 0.01), t(yb - ya + 0.01),
                   t(0.03), t(0.004), "bronze", stage=0.62, tint=0.5)
    peg = (C[1] + ARENA_R + 0.04, C[1] + ARENA_R + 0.16)  # on the wall's coping
    if det:  # the cord over the posts' tops to the peg
        b.prop("hysplex cord", t(POST_X[0]), t(y_lo), t(POST_TOP + 0.012), t(POST_X[1]), t(peg[1]), t(POST_TOP + 0.032))
        b.tube_path(_T([(sum(POST_X) / 2, y, POST_TOP + 0.02) for y in py] + [(sum(POST_X) / 2, sum(peg) / 2, POST_TOP + 0.02)]),
                    t(0.006), "rope", sides=4, stage=0.7)
    b.solid("starter's peg", t(POST_X[0] - 0.02), t(peg[0]), t(WALL_Z), t(POST_X[1] + 0.02), t(peg[1]), t(POST_TOP + 0.01))
    b.box(t(POST_X[0] - 0.005), t(peg[0] + 0.02), t(WALL_Z), t(0.08), t(0.08), t(POST_TOP + 0.01 - WALL_Z), "wood", stage=0.6,
          tint=0.45)
    for k in range(LANES):  # the bars
        y0, y1 = py[k] + 0.035, py[k + 1] - 0.045
        b.loop = k + 1 if det else None
        b.box(t(ARM_X[0]), t(y0), t(ARM_Z - 0.025), t(ARM_X[1] - ARM_X[0]), t(y1 - y0), t(0.05), "wood", stage=0.65, tint=0.55)
        if det:
            b.log((t(ARM_X[1] - 0.01), t(y0 + 0.025), t(ARM_Z)), (t(POST_X[1] - 0.03), t(y0 + 0.025), t(ARM_Z)), t(0.01), sides=6,
                  stage=0.66, tint=0.5)
        b.loop = None
    b.loop_allow = tuple("hysplex post %d" % k for k in range(LANES + 1))


@makes("plant")
def court(b, rng):
    """Cypresses in three of the plot's corners (the fourth holds the stories), clipped box shrubs by them."""
    import bo_palace as P
    import bo_garden as G
    P.cypress(b, rng, 0.85, 0.9, z=0.02, h=3.0)
    P.cypress(b, rng, 0.85, 9.1, z=0.02, h=2.8)
    P.cypress(b, rng, 19.15, 0.9, z=0.02, h=3.0)
    # flowers in pots (STYL-BUDOWLI ch. 2): on the terrace behind the colonnade between its columns, and along the
    # plot's west edge
    colours = ("flower_red", "flower_yellow", "flower_white")
    span = math.pi / COL_N
    for k in range(COL_N - 1):
        a = EAST[0] + span * (k + 1)
        D.potted_plant(b, XE + 4.3 * math.cos(a), C[1] + 4.3 * math.sin(a), scale=0.6, rng=rng, name="terrace pot %d" % (k + 1),
                       z=WALL_Z, bloom=colours[k % 3])
    for k in range(5):
        D.potted_plant(b, 0.5, 3.4 + 0.8 * k, scale=0.6, rng=rng, name="west pot %d" % (k + 1), bloom=colours[(k + 1) % 3])
    # box shrubs: one ball each, the same in both views (the far view of a myrtle or an oleander has fewer balls)
    for k, (x, y, size) in enumerate(((2.2, 9.35, 0.7), (2.2, 0.65, 0.7), (17.8, 0.65, 0.7), (1.0, 7.6, 0.6), (1.0, 2.4, 0.6))):
        name = "corner shrub %d" % (k + 1)
        G.shrub(b, x, y, 0.0, size, "box", random.Random(b.name.replace("_lod1", "") + name), name=name)


def _apollo(b, rng, sx, sy):
    """An altar of Apollo with a lyre and a laurel wreath laid on it (the observatory's, ch. 41)."""
    import bo_growers as GR
    GR._altar(b, sx - 0.25, sy - 0.18)
    b.prop("lyre", t(sx - 0.2), t(sy - 0.1), t(0.78), t(sx + 0.2), t(sy + 0.08), t(1.2))
    for s in (-1, 1):  # its arms curving up from the sound box, the cross bar, the strings
        b.tube_path([(t(sx + s * 0.06), t(sy - 0.02), t(0.84)), (t(sx + s * 0.13), t(sy - 0.02), t(1.0)),
                     (t(sx + s * 0.1), t(sy - 0.02), t(1.16))], t(0.012), "bronze", sides=6, stage=0.95)
    b.lathe(t(sx), t(sy - 0.02), t(0.78), [(t(0.09), 0), (t(0.1), t(0.04)), (t(0.08), t(0.07)), (t(0.0), t(0.07))],
            "dark_wood", sides=10 if b.detail else 6, stage=0.95, tint=0.5)
    b.box(t(sx - 0.11), t(sy - 0.03), t(1.12), t(0.22), t(0.02), t(0.02), "dark_wood", stage=0.95)
    if b.detail:
        for k in range(5):
            b.box(t(sx - 0.045 + k * 0.022), t(sy - 0.022), t(0.85), t(0.003), t(0.003), t(0.28), "rope", stage=0.96)
    pts = [(t(sx + 0.12 * math.cos(2 * math.pi * i / 16)), t(sy + 0.1 + 0.06 * math.sin(2 * math.pi * i / 16)), t(0.8))
           for i in range(17)]
    b.tube_path(pts, t(0.02), "leaves", sides=6 if b.detail else 4, stage=0.97, caps=False)
    D.potted_plant(b, sx + 0.65, sy + 0.05, scale=0.55, rng=rng, name="altar laurel", bloom=None)


def _prizes(b, rng, sx, sy):
    """The prize table: a marble table on four legs, three olive wreaths and two palm fronds on it; two amphorae of
    oil beside it, a victor's prize."""
    tx0, ty0, tw, td, th = sx - 0.8, sy - 0.3, 1.6, 0.6, 0.8
    b.solid("prize table", t(tx0), t(ty0), 0, t(tx0 + tw), t(ty0 + td), t(th))
    for lx in (tx0 + 0.08, tx0 + tw - 0.16):
        for ly in (ty0 + 0.08, ty0 + td - 0.16):
            b.cbox(t(lx), t(ly), 0, t(0.08), t(0.08), t(th - 0.06), t(0.01), "marble", stage=0.9, tint=0.6)
    b.cbox(t(tx0), t(ty0), t(th - 0.06), t(tw), t(td), t(0.06), t(0.01), "marble", stage=0.9, tint=0.68)
    b.prop("wreaths", t(tx0 + 0.1), t(ty0 + 0.05), t(th), t(tx0 + tw - 0.1), t(ty0 + td - 0.05), t(th + 0.06))
    for k in range(3):
        cx = tx0 + 0.3 + 0.5 * k
        pts = [(t(cx + 0.13 * math.cos(2 * math.pi * i / 18)), t(sy + 0.1 * math.sin(2 * math.pi * i / 18)), t(th + 0.02))
               for i in range(19)]
        b.tube_path(pts, t(0.022), "olive_leaves", sides=6 if b.detail else 4, stage=0.96, caps=False)
    if b.detail:
        for k, cx in enumerate((tx0 + 0.55, tx0 + 1.05)):  # palm fronds between the wreaths
            for j in range(7):
                f = j / 6
                px, py = cx - 0.12 + 0.24 * f, sy - 0.06 + 0.02 * k
                b.strand((t(px), t(py), t(th + 0.004)), (t(px + 0.03), t(py + 0.12 - 0.04 * abs(f - 0.5)), t(th + 0.01)), t(0.02),
                         "leaves", stage=0.97, tint=0.3)
    D.amphora(b, sx + 1.15, sy - 0.05, scale=0.85, rng=rng, name="prize amphora 1")
    D.amphora(b, sx + 1.15, sy + 0.55, scale=0.8, rng=rng, name="prize amphora 2")


def _canopy(b, rng):
    """The judges' canopy: four posts on the stand's corners, a purple cloth over them sagging between them, a
    valance along its front and sides with a saffron fringe. The cloth is the stand's roof (STYL-BUDOWLI 3.4a)."""
    det = b.detail
    sy0, sy1 = _ys(-1, WALL_R, _row(1)[1])
    xa, xb, ya, yb = STAND[0] + 0.08, STAND[1] - 0.08, sy0 + 0.08, sy1 - 0.08
    top = STAND_TOP + 2.05
    for px in (xa, xb):
        for py in (ya, yb):
            b.solid("canopy post", t(px - 0.045), t(py - 0.045), t(STAND_TOP), t(px + 0.045), t(py + 0.045), t(top + 0.035))
            b.log((t(px), t(py), t(STAND_TOP)), (t(px), t(py), t(top)), t(0.04), sides=8 if det else 5, stage=0.92, tint=0.45)
            if det:
                b.lathe(t(px), t(py), t(top), [(t(0.045), 0), (t(0.045), t(0.015)), (t(0.0), t(0.035))], "bronze", sides=8,
                        stage=0.93)
    sag = 0.12
    cx0, cx1, cy0, cy1 = xa - 0.06, xb + 0.06, ya - 0.06, yb + 0.06

    def z_at(u, v):
        return top + 0.05 - sag * math.sin(math.pi * u) * math.sin(math.pi * v)
    first, before = b.mark(), len(b.roofs)
    b.surface(lambda u, v: (t(cx0 + (cx1 - cx0) * u), t(cy0 + (cy1 - cy0) * v), t(z_at(u, v))), 14 if det else 4,
              6 if det else 2, "purple_cloth", stage=0.94, tint=0.5)
    for side in range(3):  # the valance: hanging from the cloth's front and side edges
        n = 18 if (det and side == 0) else (8 if det else 2)

        def val(u, v, side=side):
            if side == 0:
                x, y = cx0 + (cx1 - cx0) * u, cy1
            else:
                x, y = (cx0 if side == 1 else cx1), cy0 + (cy1 - cy0) * u
            return t(x), t(y), t(top + 0.05 - 0.22 * v - (0.02 * math.sin(u * 9) * v if det else 0.0))
        b.surface(val, n, 2 if det else 1, "purple_cloth", stage=0.94, tint=0.35)
    if det:
        for j in range(20):
            fx = cx0 + 0.02 + (cx1 - cx0 - 0.04) * j / 19
            b.strand((t(fx), t(cy1 + 0.005), t(top - 0.16)), (t(fx), t(cy1 + 0.01), t(top - 0.26)), t(0.012), "saffron_cloth",
                     stage=0.95, tint=0.5)
    b.roof_points("canopy", [(t(cx0 + (cx1 - cx0) * i / 14), t(cy0 + (cy1 - cy0) * j / 6), t(z_at(i / 14, j / 6) + 0.03))
                             for i in range(15) for j in range(7)])
    b.roof_span(first, before)


@makes("plant", "cloth")
@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """The altar or the prize table in the plot's south-east corner, or the judges' canopy over their stand."""
    if name == "apollo":
        _apollo(b, rng, 18.5, 9.0)
    elif name == "prizes":
        _prizes(b, rng, 17.95, 9.2)
    else:
        _canopy(b, rng)


def build(b, rng, story_name):
    b.wonk = 0.25  # the hand-made swell grows with the distance from the middle (bo_asset._wonk): 10 tiles long,
    # as the palace
    arena(b, rng)
    arena_wall(b, rng)
    stands(b, rng)
    terrace(b, rng)
    banners(b, rng)
    cushions(b, rng)
    gate(b, rng)
    facade(b, rng)
    hysplex(b, rng)
    court(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 60)
    b.scaffold(height=t(4.2))
    if not b.detail:
        return
    from mathutils import Matrix, Vector

    def pose(time):  # every bar about its pin, along x (a tile's south is Blender's -y: a bar along +y swings down
        # for a positive turn about x)
        a = drop_angle(time)
        out = {}
        for k in range(LANES):
            pivot = Vector((t(ARM_X[0]), -t(C[1] - ARENA_R + LANE * k + 0.035 + 0.025), t(ARM_Z)))
            out[k + 1] = Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation(-pivot)
        return out
    b.loop_anim = (PERIOD, pose)
