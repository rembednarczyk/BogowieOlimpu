"""The Atlantean sky pillars (P:26-28; docs/gameplay/12-estetyka.md "Piramidy"; data/building_stats.json,
data/monuments.json `monument_to_the_sky`, data/pyramids.json; docs/STYL-BUDOWLI.md ch. 80): three sizes of one
monument, built like the other monuments by artisans from marble and orichalc (data/pyramids.json; no sculpture).

Mechanics unchanged (core sanctuary.cpp, L-128): the game shows the share of the loads built in as the model's
building phase (boot.gd `sanctuary_build`), the tiers first, then the pillar and the sky on it. Sizes: small 5 x 5
tiles (two levels), the pillar 6 x 6 (two levels), great 8 x 8 (three levels); the tiers follow `levels`.
Pattern (S-008, eZeus, analysis only; STYL-BUDOWLI ch. 8): the Atlantean monuments as stepped platforms of light
stone with a monument on top. Our own (common knowledge, no shapes taken): the pillars that hold the sky up at the
edge of the world (Atlas' charge), the starry globe of the sky and the armillary sphere of the astronomers on a
tall column ringed in orichalc; dolphins diving round its pedestal into a basin (Atlantis, the sea). The tiers,
their stairs, scallops and topiary are the shrines' (bo_shrine.py, ch. 79).
"""
import math
import random

import bo_atlantis_ae as A
import bo_baths as BA
import bo_detail as D
import bo_monuments as MO
import bo_observatory as OB
import bo_sanctuary as SA
import bo_sculpt as K
import bo_shrine as SH
from bo_detail import t

PAVE = SH.PAVE


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _shaft_r(r, f):
    """The shaft's radius at f of its height: a little swelling (entasis), narrowing to the top."""
    return r * (1.0 - 0.12 * f + 0.04 * math.sin(math.pi * f))


def pillar(b, rng, cx, cy, z, h, r, rings, stage=0.4):
    """The sky pillar: a round marble base of two tori, a tall smooth shaft with a little swelling, `rings` orichalc
    rings round it at even heights, an orichalc neck ring, a flared capital and its square abacus. A solid. Returns
    the abacus' top."""
    b.solid("pillar", t(cx - r * 1.5), t(cy - r * 1.5), t(z), t(cx + r * 1.5), t(cy + r * 1.5), t(z + h))
    zb, zs = z + 0.36, z + h * 0.86  # the shaft from the base's top to the neck
    hs = zs - zb
    ring_at = [zb + hs * (k + 1) / (rings + 1) for k in range(rings)]
    if not b.detail:
        b.lathe(t(cx), t(cy), t(z), [(t(r * 1.45), 0), (t(r * 1.45), t(0.36)), (t(0.0), t(0.36))], "marble", sides=10, stage=stage,
                tint=0.6)
        b.lathe(t(cx), t(cy), t(zb), [(t(r), 0), (t(_shaft_r(r, 1.0)), t(hs)), (t(0.0), t(hs))], "marble", sides=10, stage=stage + 0.02,
                tint=0.6)
        for zr in ring_at:
            rr = _shaft_r(r, (zr - zb) / hs) + 0.03
            b.lathe(t(cx), t(cy), t(zr - 0.08), [(t(rr), 0), (t(rr), t(0.16)), (t(0.0), t(0.16))], "orichalc", sides=10, stage=stage + 0.1,
                    tint=0.6)
        b.lathe(t(cx), t(cy), t(zs), [(t(r * 0.9), 0), (t(r * 1.4), t(h * 0.14 - 0.1)), (t(0.0), t(h * 0.14 - 0.1))], "marble", sides=10,
                stage=stage + 0.12, tint=0.62)
        b.box(t(cx - r * 1.5), t(cy - r * 1.5), t(z + h - 0.12), t(r * 3.0), t(r * 3.0), t(0.12), "marble", stage=stage + 0.14, tint=0.62)
        return z + h
    b.lathe(t(cx), t(cy), t(z), [(t(r * 1.45), 0), (t(r * 1.45), t(0.06)), (t(r * 1.5), t(0.1)), (t(r * 1.42), t(0.17)),
                                 (t(r * 1.2), t(0.2)), (t(r * 1.28), t(0.25)), (t(r * 1.22), t(0.31)), (t(r * 1.02), t(0.34)),
                                 (t(r), t(0.36)), (t(0.0), t(0.36))], "marble", sides=32, stage=stage, tint=0.58)
    shaft = [(t(_shaft_r(r, f)), t(hs * f)) for f in [i / 12 for i in range(13)]]
    b.lathe(t(cx), t(cy), t(zb), shaft + [(t(0.0), t(hs))], "marble", sides=32, stage=stage + 0.02, tint=rng.uniform(0.55, 0.68))
    for k, zr in enumerate(ring_at):  # the orichalc rings: a round moulding proud of the shaft
        rr = _shaft_r(r, (zr - zb) / hs)
        b.lathe(t(cx), t(cy), t(zr - 0.09), [(t(rr - 0.01), 0), (t(rr + 0.025), t(0.02)), (t(rr + 0.035), t(0.09)), (t(rr + 0.025), t(0.16)),
                                             (t(rr - 0.01), t(0.18))], "orichalc", sides=32, stage=stage + 0.1 + 0.01 * k, tint=0.6)
    rn = _shaft_r(r, 1.0)
    b.lathe(t(cx), t(cy), t(zs - 0.02), [(t(rn - 0.01), 0), (t(rn + 0.03), t(0.03)), (t(rn + 0.03), t(0.1)), (t(rn - 0.01), t(0.12))],
            "orichalc", sides=32, stage=stage + 0.12, tint=0.58)  # the neck ring
    hc = h * 0.14 - 0.12
    b.lathe(t(cx), t(cy), t(zs + 0.1), [(t(rn), 0), (t(r * 1.0), t(hc * 0.3)), (t(r * 1.3), t(hc * 0.75)), (t(r * 1.42), t(hc)),
                                        (t(0.0), t(hc))], "marble", sides=32, stage=stage + 0.13, tint=0.62)
    b.cbox(t(cx - r * 1.5), t(cy - r * 1.5), t(z + h - 0.12), t(r * 3.0), t(r * 3.0), t(0.12), t(0.012), "marble", stage=stage + 0.14,
           tint=0.64)
    return z + h


def cup(b, cx, cy, z, r):
    """The orichalc cup on the abacus the sky rests in. Returns its rim's height."""
    b.lathe(t(cx), t(cy), t(z), [(t(r * 0.55), 0), (t(r * 0.4), t(0.06)), (t(r * 0.42), t(0.12)), (t(r * 0.75), t(0.2)),
                                 (t(r * 0.8), t(0.24)), (t(0.0), t(0.24))], "orichalc", sides=24 if b.detail else 8, stage=0.9, tint=0.6)
    return z + 0.24


def sky_globe(b, cx, cy, z, r):
    """The starry globe of the sky (bo_sanctuary._sky_globe: deep blue, gilt stars, the equator in orichalc, the
    zodiac and the colures in gilt bronze) resting in its cup on the pillar. A solid from the cup up."""
    m = b.mark()
    zc = cup(b, cx, cy, z, r)
    SA._sky_globe(b, cx, cy, zc + r - 0.12, r)
    b.solid_since("sky globe", m)


def _ring(b, c, n, R, w, part, stage, tint=0.6):
    """A closed ring of radius R round c (m) in the plane square to the unit vector n."""
    ax = (0.0, 0.0, 1.0) if abs(n[2]) < 0.9 else (1.0, 0.0, 0.0)
    u = (n[1] * ax[2] - n[2] * ax[1], n[2] * ax[0] - n[0] * ax[2], n[0] * ax[1] - n[1] * ax[0])
    lu = math.sqrt(sum(x * x for x in u))
    u = tuple(x / lu for x in u)
    v = (n[1] * u[2] - n[2] * u[1], n[2] * u[0] - n[0] * u[2], n[0] * u[1] - n[1] * u[0])
    k = 48 if b.detail else 12
    pts = [tuple(c[i] + R * (math.cos(2 * math.pi * j / k) * u[i] + math.sin(2 * math.pi * j / k) * v[i]) for i in range(3))
           for j in range(k)]
    pts.append(pts[0])
    b.tube_path(_T(pts), t(w), part, sides=8 if b.detail else 4, stage=stage, tint=tint, caps=False)


def armillary(b, cx, cy, z, r, R):
    """The armillary sphere: the starry globe (r) inside the rings of the sky (R), all of orichalc: the meridian
    upright in the north-south plane standing in the cup, the polar axis through the globe tilted 38 degrees (the
    sky over the island), the equator and the zodiac (23.5 degrees to it) square to the axis, both held by the
    meridian. A solid from the cup up."""
    m = b.mark()
    zc = cup(b, cx, cy, z, 0.7 * r)
    c = (cx, cy, zc + R - 0.06)
    tilt = math.radians(38.0)
    axis = (0.0, -math.cos(tilt), math.sin(tilt))  # in the meridian's plane, its north pole up toward the north
    _ring(b, c, (1.0, 0.0, 0.0), R, 0.055, "orichalc", 0.93)  # the meridian
    if b.detail:  # its scale: a turquoise band inside it
        _ring(b, (c[0] + 0.04, c[1], c[2]), (1.0, 0.0, 0.0), R - 0.03, 0.03, "teal_stone", 0.93, tint=0.55)
    _ring(b, c, axis, R - 0.06, 0.045, "orichalc", 0.94)  # the equator, inside the meridian
    zt = math.radians(23.5)
    zod = (math.sin(zt), axis[1] * math.cos(zt), axis[2] * math.cos(zt))  # the axis turned about east-west
    _ring(b, c, zod, R - 0.12, 0.07, "orichalc", 0.94, tint=0.66)  # the zodiac, broad
    for s in (-1, 1):  # the axis from pole to pole, gilt knobs at its ends on the meridian
        p = tuple(c[i] + s * (R - 0.02) * axis[i] for i in range(3))
        b.tube_path(_T([c, p]), t(0.03), "orichalc", sides=8 if b.detail else 4, stage=0.94, tint=0.6)
        K.blob(b, p, (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.07, "gilt_bronze", rings=6 if b.detail else 3,
               segs=8 if b.detail else 4, stage=0.95, tint=0.6)
    SA._sky_globe(b, c[0], c[1], c[2], r)
    b.solid_since("armillary", m)


def dolphins(b, cx, cy, top, dw, zw, reach, sc):
    """Four bronze dolphins diving from the pedestal's faces (its top `top`, half width `dw`) into the water (zw)
    round it, their beaks just over it, `reach` m out (bo_atlantis_ae, the dolphin sculpture)."""
    for k in range(4):
        a = math.pi / 2 * k + math.pi / 2  # south first
        ux, uy = math.cos(a), math.sin(a)
        p0 = (cx + (dw + 0.12) * ux, cy + (dw + 0.12) * uy, top - 0.3)
        p1 = (cx + (dw + 0.5 * reach) * ux, cy + (dw + 0.5 * reach) * uy, top - 0.25)
        p2 = (cx + (dw + reach) * ux, cy + (dw + reach) * uy, zw + 0.3)
        BA.dolphin(b, p0, p1, p2, sc=sc, prop=False)


def sphere_column(b, rng, x, y, z):
    """A small column on a pedestal carrying an orichalc ball in turquoise bands (the dolphin sculpture's sphere).
    Solids."""
    zt = MO.die(b, x, y, z, 0.26, 0.45, meander=False, body="teal_stone")
    OB.column(b, x, y, zt, 1.7, 0.13, rng)
    m = b.mark()
    R, zc = 0.27, zt + 1.7 + 0.27
    K.blob(b, (x, y, zc), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: R, "orichalc", rings=12 if b.detail else 5,
           segs=16 if b.detail else 7, stage=0.9, tint=0.6)
    if b.detail:
        for dz, rr in ((0.0, R + 0.005), (0.13, R * 0.88), (-0.13, R * 0.88)):
            pts = [(x + rr * math.cos(2 * math.pi * i / 32), y + rr * math.sin(2 * math.pi * i / 32), zc + dz) for i in range(33)]
            b.tube_path(_T(pts), t(0.011), "teal_stone", sides=4, stage=0.91, caps=False)
    b.solid_since("sphere", m)


def build_small(b, rng):
    """The small sky pillar (5 x 5 tiles, 10 x 10 m; two levels): two tiers of the three stones (1.1 and 1.0 m) with
    their steps south; on the upper one a pedestal of turquoise stone, the pillar 4.6 m with two orichalc rings,
    the starry globe on it; orichalc scallops on the corners, topiary on the lower tier and by the steps."""
    b.wonk = 0.4
    g = random.Random("sky small")
    SH.ground(b, rng, 10.0)
    r1, r2 = (0.6, 0.5, 9.4, 8.3), (2.4, 2.1, 7.6, 6.5)
    z1, z2 = 1.1, 2.1
    SH.tier(b, g, r1, PAVE, z1, "tier 1", stair=(4.0, 6.0))
    SH.tier(b, g, r2, z1, z2, "tier 2", stage=0.2, stair=(4.2, 5.8))
    SA._stair(b, g, 4.0, 6.0, r1[3], 9.7, PAVE, z1, "stairs 1")
    SA._stair(b, g, 4.2, 5.8, r2[3], 7.85, z1, z2, "stairs 2")
    SH.corner_shells(b, r1, z1, R=0.3)
    SH.corner_shells(b, r2, z2, R=0.32)
    cx, cy = 5.0, 4.3
    zt = MO.die(b, cx, cy, z2, 0.5, 0.8, body="teal_stone")
    top = pillar(b, rng, cx, cy, zt, 4.6, 0.28, 2)
    sky_globe(b, cx, cy, top, 0.6)
    SH.topiary_pots(b, rng, ((1.55, 7.35), (8.45, 7.35)), z=z1, h=1.3, r=0.33)
    SH.topiary_pots(b, rng, ((3.15, 9.55), (6.85, 9.55)), h=1.3, r=0.33)
    b.scaffold(height=t(top + 0.6), area=(t(cx - 1.0), t(cy - 1.0), t(cx + 1.0), t(cy + 1.0)), base=t(z2))
    D.grass(b, rng, n=34)


def build_standard(b, rng):
    """The sky pillar (6 x 6 tiles, 12 x 12 m; two levels): two tiers (1.4 m each) with their steps south; on the upper
    one a round basin of water, in it a tall pedestal with four bronze dolphins diving from its faces, the pillar
    5.6 m with three orichalc rings, the starry globe on it; scallops, topiary on the lower tier and by the steps."""
    b.wonk = 0.35
    g = random.Random("sky standard")
    SH.ground(b, rng, 12.0)
    r1, r2 = (0.8, 0.6, 11.2, 9.8), (2.8, 2.2, 9.2, 7.9)
    z1, z2 = 1.4, 2.8
    SH.tier(b, g, r1, PAVE, z1, "tier 1", stair=(4.6, 7.4))
    SH.tier(b, g, r2, z1, z2, "tier 2", stage=0.2, stair=(5.0, 7.0))
    SA._stair(b, g, 4.6, 7.4, r1[3], 11.5, PAVE, z1, "stairs 1")
    SA._stair(b, g, 5.0, 7.0, r2[3], 9.55, z1, z2, "stairs 2")
    SH.corner_shells(b, r1, z1, R=0.34)
    SH.corner_shells(b, r2, z2, R=0.38)
    cx, cy = 6.0, 4.95
    A.basin(b, "basin", cx, cy, 2.0, z2, z2 + 0.5, wall=0.14)
    zw = z2 + 0.42
    A.pool_face(b, cx, cy, 1.87, zw, n=40 if b.detail else 12, ripples=(4, 0.8, math.pi / 2))
    m = b.mark()
    zt = MO.die(b, cx, cy, z2 + 0.06, 0.55, 1.3, body="teal_stone")
    dolphins(b, cx, cy, zt, 0.61, zw, 0.95, 0.95)
    b.solid_since("dolphins", m)
    top = pillar(b, rng, cx, cy, zt, 5.6, 0.34, 3)
    sky_globe(b, cx, cy, top, 0.72)
    SH.topiary_pots(b, rng, ((2.05, 9.05), (9.95, 9.05), (2.05, 1.35), (9.95, 1.35)), z=z1, h=1.6, r=0.38)
    SH.topiary_pots(b, rng, ((3.7, 11.2), (8.3, 11.2)), h=1.4, r=0.35)
    b.scaffold(height=t(top + 0.8), area=(t(cx - 1.2), t(cy - 1.2), t(cx + 1.2), t(cy + 1.2)), base=t(z2))
    D.grass(b, rng, n=40)


def build_grand(b, rng):
    """The great sky pillar (8 x 8 tiles, 16 x 16 m; three levels): three tiers (1.2 m each) with their steps south;
    on the top one a round basin, in it the pedestal with four diving dolphins, the pillar 7.2 m with four orichalc
    rings and the armillary sphere of orichalc round the starry globe on it; on the middle tier's corners four small
    columns with orichalc balls in turquoise bands; scallops on the lowest and the top tier, topiary."""
    b.wonk = 0.25
    g = random.Random("sky grand")
    SH.ground(b, rng, 16.0)
    r1, r2, r3 = (0.8, 0.6, 15.2, 13.8), (2.4, 2.0, 13.6, 11.9), (4.4, 3.8, 11.6, 9.8)
    z1, z2, z3 = 1.2, 2.4, 3.6
    SH.tier(b, g, r1, PAVE, z1, "tier 1", stair=(6.4, 9.6))
    SH.tier(b, g, r2, z1, z2, "tier 2", stage=0.19, stair=(6.7, 9.3))
    SH.tier(b, g, r3, z2, z3, "tier 3", stage=0.24, stair=(7.0, 9.0))
    SA._stair(b, g, 6.4, 9.6, r1[3], 15.3, PAVE, z1, "stairs 1")
    SA._stair(b, g, 6.7, 9.3, r2[3], 13.4, z1, z2, "stairs 2")
    SA._stair(b, g, 7.0, 9.0, r3[3], 11.5, z2, z3, "stairs 3")
    SH.corner_shells(b, r1, z1, R=0.36)
    SH.corner_shells(b, r3, z3, R=0.4)
    for x, y in ((3.4, 2.9), (12.6, 2.9), (3.4, 10.85), (12.6, 10.85)):
        sphere_column(b, random.Random("sky column %.1f %.1f" % (x, y)), x, y, z2)
    cx, cy = 8.0, 6.8
    A.basin(b, "basin", cx, cy, 2.4, z3, z3 + 0.5, wall=0.16)
    zw = z3 + 0.42
    A.pool_face(b, cx, cy, 2.25, zw, n=48 if b.detail else 14, ripples=(4, 0.9, math.pi / 2))
    m = b.mark()
    zt = MO.die(b, cx, cy, z3 + 0.06, 0.7, 1.5, body="teal_stone")
    dolphins(b, cx, cy, zt, 0.76, zw, 1.15, 1.15)
    b.solid_since("dolphins", m)
    top = pillar(b, rng, cx, cy, zt, 7.2, 0.45, 4)
    armillary(b, cx, cy, top, 0.62, 1.2)
    SH.topiary_pots(b, rng, ((1.85, 12.95), (14.15, 12.95)), z=z1, h=1.5, r=0.38)
    SH.topiary_pots(b, rng, ((5.3, 15.2), (10.7, 15.2)), h=1.5, r=0.38)
    b.scaffold(height=t(top + 1.0), area=(t(cx - 1.5), t(cy - 1.5), t(cx + 1.5), t(cy + 1.5)), base=t(z3))
    D.grass(b, rng, n=50)


BUILD = {"monument_to_the_sky_small": build_small, "monument_to_the_sky_standard": build_standard,
         "monument_to_the_sky_grand": build_grand}
