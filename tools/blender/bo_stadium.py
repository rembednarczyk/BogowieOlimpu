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
BACK_TOP = WALL_Z + RISER * ROWS + 0.14
ROW_END = 13.8  # the rows on the straights end at an end wall here (to ROW_END + 0.2 = XE)
AISLES = (7.4, 12.6)  # on the straights (x)
RING_AISLES = (0.75 * math.pi, 1.25 * math.pi)  # on the west half circle (angles about (XW, C[1]))
AISLE_W = 0.5
STAND = (8.6, 11.4)  # the judges' stand on the north straight (x0, x1), in place of the two front rows
STAND_TOP = 1.0
GATE = (9.2, 10.8, 9.3, 9.6, 2.3)  # the gate's pillars from x 9.2 and to 10.8, y 9.3-9.6, their height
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
    n = 12 if det else 1  # the paving: slabs in a ring
    for i in range(n):
        a0, a1 = EAST[0] + (EAST[1] - EAST[0]) * i / n, EAST[0] + (EAST[1] - EAST[0]) * (i + 1) / n
        for ra, rb in (((r0, (r0 + r1) / 2), ((r0 + r1) / 2, r1)) if det else ((r0, r1),)):
            gap = 0.003 / rb if det else 0.0
            sector(b, ec, ra + (0.002 if det and ra > r0 else 0), rb, a0 + (gap if i else 0), a1 - (gap if i < n - 1 else 0),
                   WALL_Z - 0.05, WALL_Z, WALL_Z, "stone", stage=0.14, tint=g.uniform(0.45, 0.65), segs=2)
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
        for xx in (9.62, 10.02):
            b.solid("path %d" % k, t(xx), t(yy), 0, t(xx + 0.36), t(y), t(0.11), block="path")
            b.cbox(t(xx), t(yy), 0, t(0.36), t(y - yy), t(0.11), t(0.02), "stone", stage=0.1, tint=g.uniform(0.35, 0.65))
            k += 1
        y = yy - 0.02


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
    """Cypresses in three of the plot's corners (the fourth holds the stories), clipped box shrubs by them, laurels
    in pots either side of the gate."""
    import bo_palace as P
    import bo_garden as G
    P.cypress(b, rng, 0.85, 0.9, z=0.02, h=3.0)
    P.cypress(b, rng, 0.85, 9.1, z=0.02, h=2.8)
    P.cypress(b, rng, 19.15, 0.9, z=0.02, h=3.0)
    D.potted_plant(b, GATE[0] - 0.45, 9.8, scale=0.5, rng=rng, name="laurel west", bloom=None)
    D.potted_plant(b, GATE[1] + 0.45, 9.8, scale=0.5, rng=rng, name="laurel east", bloom=None)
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
    gate(b, rng)
    hysplex(b, rng)
    court(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 60)
    b.scaffold(height=t(3.4))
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
