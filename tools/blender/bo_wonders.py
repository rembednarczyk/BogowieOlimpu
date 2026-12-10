"""The last two Atlantean monuments (P:26-28; docs/gameplay/12-estetyka.md "Piramidy"; data/building_stats.json,
data/pyramids.json, data/monuments.json `observatory_kosmika`, `museum_atlantika`; docs/STYL-BUDOWLI.md ch. 85, 86):
the tower of the heavens (9 x 9 tiles) and the hall of wonders (8 x 8), built like the other monuments by artisans
from marble, orichalc and a little wood.

Mechanics unchanged (core sanctuary.cpp, L-128): the game shows the share of the loads built in as the model's
building phase (boot.gd `sanctuary_build`). Both have two levels (data/monuments.json `marble_by_level`).
Pattern (S-008, eZeus, analysis only; STYL-BUDOWLI ch. 8): the Atlantean monuments as stepped platforms of light
stone with a monument on top. Our own (common knowledge, public-domain antiquities as patterns, no shapes taken):
the octagonal marble tower of the winds of Athens (a clock and weather tower: eight faces, a conical roof, a vane on
its point) for the tower; for the hall, a treasury hall with a portico and a dome, the marvels shown before it. The
tiers, their stairs, scallops and topiary are the shrines' (bo_shrine.py, ch. 79), so the family stays one; they
differ from the Atlantean observatory (a round rotunda, ch. 41) by their eight faces and from the shrines' domed
tholos by the hall's square body.
"""
import math
import random

import bo_atlantis_ae as A
import bo_detail as D
import bo_garden as G
import bo_monuments as MO
import bo_observatory as OB
import bo_palace as P
import bo_pyramid as PY
import bo_sanctuary as SA
import bo_shrine as SH
from bo_detail import t

PAVE = SH.PAVE
OCT = math.cos(math.pi / 8)  # an octagon's inner radius over its outer


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _flat8(a):
    """The radius factor of an octagon with its faces square to the axes (south, east ...), as a lathe's `shape`."""
    return OCT / math.cos(((a + math.pi / 8) % (math.pi / 4)) - math.pi / 8)


def octagon(b, cx, cy, z, r_in, h, part, stage, tint=0.6, name=None, r_top=None, block="main"):
    """An eight-faced prism (a frustum with `r_top`) of inner radius r_in, its faces square to the axes; with a name,
    the square of its inner radius as a solid (the octagon lies inside it)."""
    R0 = r_in / OCT
    R1 = (r_top if r_top is not None else r_in) / OCT
    b.lathe(t(cx), t(cy), t(z), [(t(R0), 0), (t(R1), t(h)), (t(0.0), t(h))], part, sides=32 if b.detail else 16,
            stage=stage, tint=tint, shape=_flat8)  # 16 sides: the corners and the faces' middles, an exact octagon
    if name:
        b.solid(name, t(cx - r_in), t(cy - r_in), t(z), t(cx + r_in), t(cy + r_in), t(z + h), block=block)
    return z + h


def _platform(b, key, W, rects, hs, stair, shells):
    """The plot's paving and the shrines' tiers with one flight on the south axis. Returns the tiers' tops."""
    g = random.Random(key)
    G.irregular_paving(b, 0.0, 0.0, W, W, PAVE, random.Random(key + " paving"), parts=A.PARTS)
    zs = []
    z = PAVE
    for k, (rect, h) in enumerate(zip(rects, hs)):
        top = h if k == 0 else z + h
        SH.tier(b, g, rect, z, top, "tier %d" % (k + 1), stage=0.05 + 0.05 * k, stair=stair)
        z = top
        zs.append(z)
    SA._stair(b, g, stair[0], stair[1], rects[0][3], W - 0.35, PAVE, zs[0], "stairs 1")
    for k in range(1, len(rects)):
        SA._stair(b, g, stair[0], stair[1], rects[k][3], rects[k - 1][3] - 0.3, zs[k - 1], zs[k], "stairs %d" % (k + 1))
    for k, R in enumerate(shells):
        SH.corner_shells(b, rects[k], zs[k], R=R)
    return zs


# --- the tower of the heavens -------------------------------------------------------------------------------------

TW_W = 18.0
TW_RECTS = ((0.5, 0.4, 17.5, 15.9), (2.4, 1.6, 15.6, 12.4))
TW_HS = (1.3, 1.3)
TW_STAIR = (7.6, 10.4)
TW_C = (9.0, 7.0)


def star(b, x, y, z, r):
    """The orichalc star of the heavens on the roof's point: a rod, a ball, eight tapering rays in the south-facing
    plane, the four long ones up, down and across. A solid of its own vertices."""
    m = b.mark()
    sides = 8 if b.detail else 4
    b.tube_path(_T([(x, y, z), (x, y, z + 0.5 * r)]), t(0.04 * r), "orichalc", sides=sides, stage=0.93, tint=0.6)
    zc = z + 1.1 * r
    b.lathe(t(x), t(y), t(zc - 0.16 * r), [(t(0.001), 0), (t(0.12 * r), t(0.05 * r)), (t(0.16 * r), t(0.16 * r)),
                                            (t(0.12 * r), t(0.27 * r)), (t(0.0), t(0.32 * r))], "orichalc", sides=12 if b.detail else 6,
            stage=0.93, tint=0.62)
    for k in range(8):
        a = math.pi / 2 * (k // 2) + (math.pi / 4 if k % 2 else 0.0)
        L = (0.62 if k % 2 == 0 else 0.4) * r
        dx, dz = math.cos(a), math.sin(a)
        p0 = (x + 0.12 * r * dx, y, zc + 0.12 * r * dz)
        p1 = (x + L * dx, y, zc + L * dz)
        n = 3
        for j in range(n):  # a ray tapering in three steps
            f0, f1 = j / n, (j + 1) / n
            q0 = tuple(p0[i] + (p1[i] - p0[i]) * f0 for i in range(3))
            q1 = tuple(p0[i] + (p1[i] - p0[i]) * f1 for i in range(3))
            b.tube_path(_T([q0, q1]), t((0.07 - 0.02 * j) * r), "orichalc", sides=sides, stage=0.93, tint=0.6)
    b.solid_since("star", m)
    return zc + 0.62 * r


def _dial(b, cx, y, z, r):
    """A sundial cut on the tower's south face: its lines fanned down from a bronze gnomon."""
    if not b.detail:
        return
    b.prop("sundial", t(cx - r), t(y), t(z - r), t(cx + r), t(y + 0.2), t(z + 0.08))
    for k in range(9):
        a = math.pi * (0.1 + 0.8 * k / 8)
        x1, z1 = cx - r * math.cos(a), z - r * math.sin(a)
        b.tube_path(_T([(cx, y + 0.004, z), (x1, y + 0.004, z1)]), t(0.012), "black_paint", sides=4, stage=0.9, tint=0.5)
    b.tube_path(_T([(cx, y, z), (cx, y + 0.18, z - 0.06)]), t(0.02), "bronze", sides=6, stage=0.92, tint=0.5)


def build_tower(b, rng):
    """The tower of the heavens (9 x 9 tiles, 18 x 18 m; two levels): two tiers with one flight south; on the upper
    an eight-faced marble tower on an eight-faced step: the lower storey 5.0 m with its black marble foot, the
    orichalc door south and a band of waves over it, a cornice with an orichalc edge; the upper storey 4.0 m drawn in,
    a sundial on each of its south and east faces; the conical roof of turquoise stone in eight faces, the orichalc
    star of the heavens on its point; gilt tripods either side of the door; scallops, topiary."""
    b.wonk = 0.2
    zs = _platform(b, "heavens tower", TW_W, TW_RECTS, TW_HS, TW_STAIR, (0.36, 0.4))
    cx, cy = TW_C
    zstep = octagon(b, cx, cy, zs[1], 3.6, 0.3, "marble", 0.3, name="tower step", block="tower")
    z = octagon(b, cx, cy, zstep, 2.94, 0.45, "black_marble", 0.38, tint=0.45, name="tower foot", block="tower")
    z1 = octagon(b, cx, cy, z, 2.94, 4.55, "marble", 0.4, tint=0.64, name="tower storey 1", block="tower")
    y1 = cy + 2.94
    PY._door(b, cx, y1, zstep, 1.5, 2.6)
    hw1 = 2.94 * math.tan(math.pi / 8) - 0.05
    SH._waves(b, cx - hw1, cx + hw1, y1 + 0.003, z1 - 0.62, 0.3, 4 if b.detail else 0, True, 1)
    SH._waves(b, cy - hw1, cy + hw1, cx + 2.94 + 0.003, z1 - 0.62, 0.3, 4 if b.detail else 0, False, 1)
    zc = octagon(b, cx, cy, z1, 3.22, 0.32, "marble", 0.55, tint=0.68, name="cornice 1", block="tower")
    b.prop("cornice 1 edge", t(cx - 1.4), t(cy + 3.22), t(z1 + 0.06), t(cx + 1.4), t(cy + 3.25), t(z1 + 0.26))
    b.box(t(cx - 1.33), t(cy + 3.222), t(z1 + 0.08), t(2.66), t(0.012), t(0.16), "orichalc", stage=0.95, tint=0.6)
    z2 = octagon(b, cx, cy, zc, 2.3, 4.0, "marble", 0.6, tint=0.62, name="tower storey 2", block="tower")
    _dial(b, cx, cy + 2.3, z2 - 0.9, 0.9)
    zc2 = octagon(b, cx, cy, z2, 2.55, 0.3, "marble", 0.62, tint=0.68, name="cornice 2", block="tower")
    zr = octagon(b, cx, cy, zc2, 2.6, 2.6, "teal_stone", 0.75, tint=0.55, r_top=0.25, name=None)
    b.solid("roof", t(cx - 1.3), t(cy - 1.3), t(zc2), t(cx + 1.3), t(cy + 1.3), t(zc2 + 1.3), block="tower")
    b.solid("roof top", t(cx - 0.25), t(cy - 0.25), t(zc2 + 1.3), t(cx + 0.25), t(cy + 0.25), t(zr), block="tower")
    top = star(b, cx, cy, zr, 1.3)
    for k, x in enumerate((cx - 1.9, cx + 1.9)):
        zd = MO.die(b, x, cy + 4.3, zs[1], 0.34, 0.4, meander=False, body="teal_stone")
        m = b.mark()
        P.tripod(b, x, cy + 4.3, zd)
        b.solid_since("tripod %d" % (k + 1), m)
    SH.topiary_pots(b, rng, ((4.6, 17.0), (13.4, 17.0)), h=1.5, r=0.38)
    SH.topiary_pots(b, rng, ((3.2, 14.2), (14.8, 14.2)), z=zs[0], h=1.4, r=0.36)
    b.scaffold(height=t(top + 0.3), area=(t(cx - 4.0), t(cy - 4.0), t(cx + 4.0), t(cy + 4.0)), base=t(zs[1]))
    D.grass(b, rng, n=50)


# --- the hall of wonders ------------------------------------------------------------------------------------------

HA_W = 16.0
HA_RECTS = ((0.5, 0.4, 15.5, 13.9), (2.0, 1.2, 14.0, 11.6))
HA_HS = (1.2, 1.0)
HA_STAIR = (6.6, 9.4)
HA_HALL = (3.4, 2.0, 12.6, 8.6)  # the hall's walls
HA_PORCH = 1.8


def amphora(b, x, y, z, h):
    """A great amphora of red clay with a black band, on a turquoise pedestal's top."""
    s = h
    b.prop("amphora %.1f" % x, t(x - 0.3 * s), t(y - 0.3 * s), t(z), t(x + 0.3 * s), t(y + 0.3 * s), t(z + s))
    prof = [(0.05, 0.0), (0.09, 0.04), (0.06, 0.12), (0.2, 0.32), (0.26, 0.5), (0.22, 0.68), (0.1, 0.8), (0.08, 0.92),
            (0.12, 0.97), (0.11, 1.0), (0.0, 1.0)]
    b.lathe(t(x), t(y), t(z), [(t(r * s), t(hh * s)) for r, hh in prof], "orange_clay", sides=20 if b.detail else 8, stage=0.92,
            tint=0.5, smooth=2 if b.detail else 0)
    b.lathe(t(x), t(y), t(z + 0.45 * s), [(t(0.262 * s), 0), (t(0.262 * s), t(0.1 * s)), (t(0.0), t(0.1 * s))], "black_glaze",
            sides=20 if b.detail else 8, stage=0.93, tint=0.5)
    for sx in (-1, 1):  # the handles
        b.tube_path(_T([(x + sx * 0.08 * s, y, z + 0.9 * s), (x + sx * 0.2 * s, y, z + 0.88 * s), (x + sx * 0.2 * s, y, z + 0.66 * s)]),
                    t(0.025 * s), "orange_clay", sides=6, stage=0.92, tint=0.5)


def hall(b, rng, z):
    """The hall: its walls of marble ashlar (the lowest course black) on two marble steps, a portico of four
    Atlantean columns south, the entablature with the band of waves over walls and portico, a flat marble roof with
    an orichalc edge, on it a drum and a dome of turquoise stone with eight orichalc ribs and an orichalc finial.
    Returns its top."""
    g = random.Random("wonders hall")
    x0, y0, x1, y1 = HA_HALL
    ys = y1 + HA_PORCH
    zb = PY._crepis(b, g, (x0, y0, x1, ys), z, 2)
    wall_h = 4.0
    zw = zb + wall_h
    PY._ashlar(b, g, HA_HALL, zb, zw, "hall walls", 0.4)
    for f in (0.12, 0.37, 0.63, 0.88):
        OB.column(b, x0 + (x1 - x0) * f, ys - 0.35, zb, wall_h, 0.24, rng)
    PY._door(b, (x0 + x1) / 2, y1, zb, 1.7, 2.7)
    zr = PY._frieze(b, (x0, y0, x1, ys), zw, 0.7)
    b.solid("cornice", t(x0 - 0.08), t(y0 - 0.08), t(zw + 0.56), t(x1 + 0.08), t(ys + 0.08), t(zr), block="hall")
    b.solid("roof", t(x0 - 0.1), t(y0 - 0.1), t(zr), t(x1 + 0.1), t(ys + 0.1), t(zr + 0.25), block="hall")
    b.cbox(t(x0 - 0.1), t(y0 - 0.1), t(zr), t(x1 - x0 + 0.2), t(ys - y0 + 0.2), t(0.25), t(0.012), "marble", stage=0.62, tint=0.66)
    zt = zr + 0.25
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    R = 2.6
    b.lathe(t(cx), t(cy), t(zt), [(t(R), 0), (t(R), t(0.9)), (t(R + 0.15), t(0.95)), (t(R + 0.15), t(1.1)), (t(0.0), t(1.1))],
            "marble", sides=32 if b.detail else 10, stage=0.7, tint=0.64)
    b.solid("drum", t(cx - 0.72 * R), t(cy - 0.72 * R), t(zt), t(cx + 0.72 * R), t(cy + 0.72 * R), t(zt + 1.1), block="hall")
    zd = zt + 1.1
    n = 9
    prof = [(t(R * math.cos(math.pi / 2 * k / n)), t(0.85 * R * math.sin(math.pi / 2 * k / n))) for k in range(n + 1)]
    b.lathe(t(cx), t(cy), t(zd), prof, "teal_stone", sides=32 if b.detail else 10, stage=0.8, tint=0.55)
    b.solid("dome", t(cx - 0.6 * R), t(cy - 0.6 * R), t(zd), t(cx + 0.6 * R), t(cy + 0.6 * R), t(zd + 0.7 * R), block="hall")
    ztop = zd + 0.85 * R
    b.solid("dome top", t(cx - 0.25), t(cy - 0.25), t(zd + 0.7 * R), t(cx + 0.25), t(cy + 0.25), t(ztop - 0.05), block="hall")
    if b.detail:
        mr = b.mark()
        for k in range(8):  # the orichalc ribs
            a = math.pi / 4 * k
            pts = [(cx + (R + 0.02) * math.cos(math.pi / 2 * j / 8) * math.cos(a), cy + (R + 0.02) * math.cos(math.pi / 2 * j / 8) * math.sin(a),
                    zd + (0.85 * R + 0.02) * math.sin(math.pi / 2 * j / 8)) for j in range(8)]
            b.tube_path(_T(pts), t(0.05), "orichalc", sides=6, stage=0.9, tint=0.6)
        b.solid_since("dome ribs", mr)
    m = b.mark()
    b.lathe(t(cx), t(cy), t(ztop - 0.05), [(t(0.3), 0), (t(0.12), t(0.25)), (t(0.2), t(0.45)), (t(0.0), t(0.85))], "orichalc",
            sides=12 if b.detail else 6, stage=0.93, tint=0.62)
    b.solid_since("finial", m)
    return ztop + 0.8


def build_hall(b, rng):
    """The hall of wonders (8 x 8 tiles, 16 x 16 m; two levels): two tiers with one flight south; on the upper the hall
    with its portico of four columns, the orichalc door, the frieze of waves, a flat roof and a turquoise dome with
    orichalc ribs; before it on turquoise pedestals the marvels shown to the city: the great orichalc scallop, the
    starry globe of the sky (bo_sky.sky_globe), two great amphorae; scallops, topiary."""
    import bo_sky as SK
    b.wonk = 0.2
    zs = _platform(b, "wonders hall", HA_W, HA_RECTS, HA_HS, HA_STAIR, (0.36, 0.38))
    top = hall(b, rng, zs[1])
    y = 12.75  # the marvels on the lower tier's front, either side of the steps
    zd = MO.die(b, 3.4, y, zs[0], 0.5, 0.8, meander=False, body="teal_stone")
    b.prop("great scallop", t(3.4 - 1.15), t(y - 0.5), t(zd), t(3.4 + 1.15), t(y + 0.5), t(zd + 1.3))
    A.scallop(b, (3.4, y, zd + 0.02), 1.1, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), part="orichalc", tint=0.62, amax=78)
    zd = MO.die(b, 12.6, y, zs[0], 0.5, 0.8, meander=False, body="teal_stone")
    m = b.mark()
    zc = SK.cup(b, 12.6, y, zd, 0.6)
    SK.sky_globe(b, 12.6, y, zc, 0.55)
    b.solid_since("sky globe", m)
    for x in (2.6, 13.4):  # the amphorae either side of the hall's steps
        zd = MO.die(b, x, 10.2, zs[1], 0.32, 0.4, meander=False, body="teal_stone")
        amphora(b, x, 10.2, zd, 1.1)
    SH.topiary_pots(b, rng, ((4.6, 15.0), (11.4, 15.0)), h=1.5, r=0.38)
    x0, y0, x1, y1 = HA_HALL
    b.scaffold(height=t(top + 0.3), area=(t(x0 - 0.6), t(y0 - 0.6), t(x1 + 0.6), t(y1 + HA_PORCH + 0.6)), base=t(zs[1]))
    D.grass(b, rng, n=50)


BUILD = {"observatory_kosmika": build_tower, "museum_atlantika": build_hall}
