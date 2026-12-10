"""The Atlantean stepped tombs (P:26-28; docs/gameplay/12-estetyka.md "Piramidy"; data/building_stats.json,
data/pyramids.json `pyramid_*`; docs/STYL-BUDOWLI.md ch. 81): four sizes of one monument, built like the other
monuments by artisans from marble and orichalc (data/pyramids.json; no wood, no sculpture).

Mechanics unchanged (core sanctuary.cpp, L-128): the game shows the share of the loads built in as the model's
building phase (boot.gd `sanctuary_build`), the tiers first, then the tomb on the top. Sizes: modest 3 x 3 tiles,
the tomb 5 x 5, great 7 x 7, royal (majestic) 9 x 9; the tiers follow `levels` (2, 3, 4, 5).
Pattern (S-008, eZeus, analysis only; STYL-BUDOWLI ch. 8): the Atlantean monuments as stepped platforms of light
stone with a monument on top. Our own (common knowledge, public-domain antiquities as patterns, no shapes taken): a
stepped pyramid of terraces with one flight of steps up its south face, on its top a small tomb house of white
marble on a stepped base with orichalc doors under a stepped pyramid roof (the tomb of a king, the old
mausoleum's form), an eternal flame of orichalc on its point; bronze fire bowls with glowing coals along the way
up. The terraces, their scallops and topiary are the shrines' (bo_shrine.py, ch. 79), so the family stays one.
"""
import math
import random

import bo_atlantis_ae as A
import bo_detail as D
import bo_observatory as OB
import bo_sanctuary as SA
import bo_shrine as SH
from bo_asset import makes
from bo_detail import t

PAVE = SH.PAVE


def _ashlar(b, g, rect, z0, z1, name, stage, course=0.38):
    """A block of white marble ashlar from z0 to z1 (a wall of the tomb): its faces in courses, the joints offset
    course on course, the lowest course of black marble, a mortar core. A solid."""
    x0, y0, x1, y1 = rect
    b.solid(name, t(x0), t(y0), t(z0), t(x1), t(y1), t(z1), block="tomb")
    h = z1 - z0
    if not b.detail:
        b.box(t(x0), t(y0), t(z0), t(x1 - x0), t(y1 - y0), t(min(course, h)), "black_marble", stage=stage, tint=0.55)
        b.box(t(x0), t(y0), t(z0 + min(course, h)), t(x1 - x0), t(y1 - y0), t(h - min(course, h)), "marble", stage=stage + 0.02,
              tint=0.62)
        return
    th = min(0.25, (x1 - x0) / 2, (y1 - y0) / 2)
    if x1 - x0 - 2 * th > 0.02 and y1 - y0 - 2 * th > 0.02:
        b.box(t(x0 + th), t(y0 + th), t(z0), t(x1 - x0 - 2 * th), t(y1 - y0 - 2 * th), t(h - 0.01), "mortar", stage=stage, tint=0.4)
    rows = max(2, round(h / course))
    ch = h / rows
    for ax, ay, L, along in ((x0, y1 - th, x1 - x0, True), (x0, y0, x1 - x0, True), (x0, y0 + th, y1 - y0 - 2 * th, False),
                             (x1 - th, y0 + th, y1 - y0 - 2 * th, False)):
        if L < 0.02:
            continue
        for r in range(rows):
            s = 0.0 if r % 2 == 0 else -0.35
            z = z0 + r * ch
            part = "black_marble" if r == 0 else "marble"
            while s < L - 1e-6:
                a, ln = max(s, 0.0), min(s + g.uniform(0.6, 0.95), L) - max(s, 0.0)
                if L - (a + ln) < 0.25:
                    ln = L - a
                if along:
                    b.cbox(t(ax + a + 0.004), t(ay), t(z + 0.004), t(ln - 0.008), t(th), t(ch - 0.008), t(0.01), part,
                           stage=stage + 0.1 * r / rows, tint=g.uniform(0.5, 0.68))
                else:
                    b.cbox(t(ax), t(ay + a + 0.004), t(z + 0.004), t(th), t(ln - 0.008), t(ch - 0.008), t(0.01), part,
                           stage=stage + 0.1 * r / rows, tint=g.uniform(0.5, 0.68))
                s = a + ln


def _crepis(b, g, rect, z, steps, rise=0.15, out=0.15):
    """The tomb's stepped base: `steps` marble steps round its footprint, each `out` m wider than the one over it.
    Solids. Returns the top."""
    x0, y0, x1, y1 = rect
    for k in range(steps):
        e = out * (steps - k)
        zz = z + k * rise
        b.solid("crepis %d" % (k + 1), t(x0 - e), t(y0 - e), t(zz), t(x1 + e), t(y1 + e), t(zz + rise), block="tomb")
        if b.detail:
            b.cbox(t(x0 - e), t(y0 - e), t(zz), t(x1 - x0 + 2 * e), t(y1 - y0 + 2 * e), t(rise), t(0.012), "marble", stage=0.33 + 0.01 * k,
                   tint=g.uniform(0.55, 0.68))
        else:
            b.box(t(x0 - e), t(y0 - e), t(zz), t(x1 - x0 + 2 * e), t(y1 - y0 + 2 * e), t(rise), "marble", stage=0.33, tint=0.62)
    return z + steps * rise


def _door(b, cx, y, z, dw, dh):
    """The tomb's door on its south face (y): a marble frame, two leaves of orichalc studded in rows, an orichalc
    scallop over the lintel."""
    R = 0.3 * dw
    b.prop("tomb door", t(cx - dw / 2 - 0.16), t(y + 0.004), t(z), t(cx + dw / 2 + 0.16), t(y + 0.1), t(z + dh + 0.2 + R * 1.1))
    for sx in (-1, 1):  # the jambs
        b.cbox(t(cx + sx * (dw / 2 + 0.07) - 0.07), t(y + 0.005), t(z), t(0.14), t(0.06), t(dh), t(0.01), "marble", stage=0.6, tint=0.68)
    b.cbox(t(cx - dw / 2 - 0.15), t(y + 0.005), t(z + dh), t(dw + 0.3), t(0.07), t(0.16), t(0.01), "marble", stage=0.6, tint=0.7)
    for k, sx in enumerate((-1, 1)):  # the leaves
        x0 = cx if sx > 0 else cx - dw / 2
        b.box(t(x0 + 0.004), t(y + 0.005), t(z), t(dw / 2 - 0.008), t(0.035), t(dh), "orichalc", stage=0.965, tint=0.58)
        if b.detail:  # the studs, four rows of three
            for i in range(3):
                for j in range(4):
                    sx0 = x0 + dw / 2 * (i + 0.5) / 3 - 0.025
                    sz = z + dh * (j + 0.6) / 4.4
                    b.cbox(t(sx0), t(y + 0.038), t(sz), t(0.05), t(0.022), t(0.05), t(0.008), "orichalc", stage=0.965, tint=0.66)
    A.scallop(b, (cx, y + 0.02, z + dh + 0.17), R, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), part="orichalc", tint=0.6,
              amax=70, stage=0.965)


def _frieze(b, rect, z, eh, stage=0.55):
    """The tomb's entablature over its walls (and porch): an architrave, a frieze with a band of white waves on blue
    along its south and east faces, a cornice with an orichalc edge along them. A solid. Returns its top."""
    x0, y0, x1, y1 = rect
    b.solid("entablature", t(x0), t(y0), t(z), t(x1), t(y1), t(z + eh), block="tomb")
    ha, hf = 0.35 * eh, 0.45 * eh
    hc = eh - ha - hf
    b.cbox(t(x0), t(y0), t(z), t(x1 - x0), t(y1 - y0), t(ha), t(0.01), "marble", stage=stage, tint=0.64)
    b.cbox(t(x0 + 0.03), t(y0 + 0.03), t(z + ha), t(x1 - x0 - 0.06), t(y1 - y0 - 0.06), t(hf), t(0.008), "marble", stage=stage + 0.01,
           tint=0.6)
    wz, wh = z + ha + 0.2 * hf, 0.6 * hf
    SH._waves(b, x0 + 0.1, x1 - 0.1, y1 - 0.03, wz, wh, max(3, int((x1 - x0) / 0.5)) if b.detail else 0, True, 1)
    SH._waves(b, y0 + 0.1, y1 - 0.1, x1 - 0.03, wz, wh, max(3, int((y1 - y0) / 0.5)) if b.detail else 0, False, 1)
    zc = z + ha + hf
    b.cbox(t(x0 - 0.08), t(y0 - 0.08), t(zc), t(x1 - x0 + 0.16), t(y1 - y0 + 0.16), t(hc), t(0.012), "marble", stage=stage + 0.02, tint=0.66)
    b.prop("cornice edge s", t(x0 - 0.1), t(y1 + 0.08), t(zc), t(x1 + 0.1), t(y1 + 0.1), t(zc + hc))
    b.box(t(x0 - 0.08), t(y1 + 0.08), t(zc + 0.2 * hc), t(x1 - x0 + 0.16), t(0.012), t(0.6 * hc), "orichalc", stage=0.95, tint=0.6)
    b.prop("cornice edge e", t(x1 + 0.08), t(y0 - 0.1), t(zc), t(x1 + 0.1), t(y1 + 0.08), t(zc + hc))
    b.box(t(x1 + 0.08), t(y0 - 0.08), t(zc + 0.2 * hc), t(0.012), t(y1 - y0 + 0.16), t(0.6 * hc), "orichalc", stage=0.95, tint=0.6)
    return z + eh


def _roof(b, g, rect, z, h, n, top):
    """The stepped pyramid roof of turquoise stone over the cornice: n steps, each a slab drawn in on every side,
    up to a marble cap `top` m across. Solids. Returns the cap's top and its half width."""
    x0, y0, x1, y1 = rect
    rh = h / (n + 1)
    inset = (min(x1 - x0, y1 - y0) - top) / 2 / n
    for k in range(n + 1):
        e = inset * k
        zz = z + k * rh
        part = "marble" if k == n else "teal_stone"
        b.solid("roof step %d" % (k + 1), t(x0 + e), t(y0 + e), t(zz), t(x1 - e), t(y1 - e), t(zz + rh), block="tomb roof")
        if b.detail:
            b.cbox(t(x0 + e), t(y0 + e), t(zz), t(x1 - x0 - 2 * e), t(y1 - y0 - 2 * e), t(rh), t(0.012), part, stage=0.6 + 0.25 * k / n,
                   tint=g.uniform(0.5, 0.66))
        else:
            b.box(t(x0 + e), t(y0 + e), t(zz), t(x1 - x0 - 2 * e), t(y1 - y0 - 2 * e), t(rh), part, stage=0.6 + 0.25 * k / n, tint=0.58)
    return z + h, (min(x1 - x0, y1 - y0) / 2 - inset * n)


def finial(b, cx, cy, z, hw, h):
    """The eternal flame on the roof's point: a marble plinth, an orichalc bowl, the flame of orichalc in five
    tongues rising from it. A solid from the plinth up."""
    m = b.mark()
    pw = 0.8 * hw
    b.cbox(t(cx - pw), t(cy - pw), t(z), t(2 * pw), t(2 * pw), t(0.16 * h), t(0.01), "marble", stage=0.9, tint=0.68)
    zb = z + 0.16 * h
    r = 0.9 * pw
    sides = 32 if b.detail else 8
    b.lathe(t(cx), t(cy), t(zb), [(t(0.35 * r), 0), (t(0.25 * r), t(0.06 * h)), (t(0.4 * r), t(0.12 * h)), (t(0.95 * r), t(0.22 * h)),
                                   (t(r), t(0.25 * h)), (t(0.0), t(0.25 * h))], "orichalc", sides=sides, stage=0.92, tint=0.58)
    zf, hf = zb + 0.2 * h, 0.64 * h
    lobes = (lambda a: 1.0 + 0.28 * math.cos(5 * a)) if b.detail else None
    b.lathe(t(cx), t(cy), t(zf), [(t(0.55 * r), 0), (t(0.8 * r), t(0.18 * hf)), (t(0.72 * r), t(0.4 * hf)), (t(0.45 * r), t(0.65 * hf)),
                                   (t(0.2 * r), t(0.85 * hf)), (t(0.0), t(hf))], "orichalc", sides=sides, stage=0.93, tint=0.66,
            shape=lobes)
    b.solid_since("finial", m, block="tomb roof")


@makes("fire")
@D.finishing
def brazier(b, x, y, z, h=1.1, r=0.3):
    """An eternal fire bowl: a bronze stand on a round foot, its bowl heaped with glowing coals and a flame over them
    (the game keeps the tombs working, `boot.gd` ALWAYS_WORKING, so the flame always burns)."""
    import bo_foundry as FO
    b.solid("brazier %.1f %.1f" % (x, y), t(x - r), t(y - r), t(z), t(x + r), t(y + r), t(z + h + 0.5))
    sides = 20 if b.detail else 8
    b.lathe(t(x), t(y), t(z), [(t(0.75 * r), 0), (t(0.72 * r), t(0.06)), (t(0.25 * r), t(0.16)), (t(0.14 * r), t(0.3)),
                               (t(0.12 * r), t(h - 0.32)), (t(0.25 * r), t(h - 0.26)), (t(0.9 * r), t(h - 0.06)), (t(r), t(h)),
                               (t(0.85 * r), t(h))], "bronze", sides=sides, stage=0.6, tint=0.45, smooth=2 if b.detail else 0)
    b.lathe(t(x), t(y), t(z + h - 0.12), [(t(0.86 * r), 0), (t(0.6 * r), t(0.12)), (t(0.25 * r), t(0.17)), (t(0.0), t(0.18))], "embers",
            sides=sides, stage=0.95, tint=0.7)
    FO.flames(b, x, y, z + h - 0.02, 0.6 * r, 0.6 * r, (0.22, 0.4), 6, (None, None), "brazier %.1f %.1f" % (x, y))


def tomb(b, g, rng, cx, yn, w, d, z, crepis, wall_h, eh, roof_h, roof_n, fin_h, porch=0.0, col_r=0.18):
    """The tomb house on the top tier: its stepped base, walls of marble ashlar (with a porch of two columns between
    the side walls' ends when `porch`), the door south, the entablature with the band of waves, the stepped roof
    and the flame on its point. Returns its top."""
    x0, x1, ys = cx - w / 2, cx + w / 2, yn + d
    zb = _crepis(b, g, (x0, yn, x1, ys), z, crepis)
    zw = zb + wall_h
    yc = ys - porch
    _ashlar(b, g, (x0, yn, x1, yc), zb, zw, "tomb walls", 0.38)
    if porch:
        ta = 0.42  # the side walls run on as piers (antae), two columns between them
        _ashlar(b, g, (x0, yc, x0 + ta, ys), zb, zw, "anta w", 0.4)
        _ashlar(b, g, (x1 - ta, yc, x1, ys), zb, zw, "anta e", 0.4)
        L = w - 2 * ta
        for f in (0.2, 0.8):
            OB.column(b, x0 + ta + L * f, ys - 0.35, zb, wall_h, col_r, rng)
    dw = min(1.6, 0.42 * (w - (0.84 if porch else 0.0)))
    _door(b, cx, yc, zb, dw, min(0.62 * wall_h, 2.5))
    zr = _frieze(b, (x0, yn, x1, ys), zw, eh)
    top, hw = _roof(b, g, (x0 - 0.08, yn - 0.08, x1 + 0.08, ys + 0.08), zr, roof_h, roof_n, max(0.45, 0.14 * w))
    finial(b, cx, (yn + ys) / 2, top, hw, fin_h)
    return top + fin_h


def _pyramid(b, rng, key, W, hs, side, north, south, ys0, stair_w, shells):
    """The stepped pyramid: len(hs) tiers (the shrines' tiers: three stones, orichalc edges, waves) drawn in by
    `side`, `north` and `south` m each, one flight of steps on the south axis from tier to tier. Returns the tiers'
    rectangles, their tops and the flight's x span."""
    g = random.Random(key)
    SH.ground(b, rng, W)
    cx = W / 2
    sx = (cx - stair_w / 2, cx + stair_w / 2)
    rects, zs = [], []
    z = PAVE
    for k, h in enumerate(hs):
        rect = (0.5 + k * side, 0.4 + k * north, W - 0.5 - k * side, ys0 - k * south)
        SH.tier(b, g, rect, z, z + h if k else h, "tier %d" % (k + 1), stage=0.05 + 0.05 * k, stair=sx)
        z = z + h if k else h
        rects.append(rect)
        zs.append(z)
    SA._stair(b, g, sx[0], sx[1], rects[0][3], W - 0.35, PAVE, zs[0], "stairs 1")
    for k in range(1, len(hs)):
        SA._stair(b, g, sx[0], sx[1], rects[k][3], rects[k - 1][3] - 0.3, zs[k - 1], zs[k], "stairs %d" % (k + 1))
    for k, R in enumerate(shells):
        SH.corner_shells(b, rects[k], zs[k], R=R)
    return rects, zs, sx


def build_modest(b, rng):
    """The small stepped tomb (3 x 3 tiles, 6 x 6 m; two levels): two tiers (1.15 and 1.05 m) with one flight of
    steps up the south face; on the top the tomb house: one marble step, walls of marble ashlar 1.5 m, the orichalc
    door with a scallop over it, the frieze of waves, a stepped turquoise roof and the orichalc flame on it."""
    b.wonk = 0.6
    rects, zs, sx = _pyramid(b, rng, "pyramid modest", 6.0, (1.15, 1.05), 0.85, 0.7, 1.25, 4.55, 1.4, (0.26, 0.28))
    top = tomb(b, random.Random("pyramid modest tomb"), rng, 3.0, 1.62, 1.7, 1.3, zs[-1], 1, 1.5, 0.32, 0.85, 4, 0.6)
    SH.topiary_pots(b, rng, ((1.25, 5.3), (4.75, 5.3)), h=1.2, r=0.3)
    b.scaffold(height=t(top + 0.3), area=(t(1.9), t(1.35), t(4.1), t(3.15)), base=t(zs[-1]))
    D.grass(b, rng, n=22)


def build_standard(b, rng):
    """The stepped tomb (5 x 5 tiles, 10 x 10 m; three levels): three tiers (1.15 m each), the flight up the south
    face; on the top the tomb house on two marble steps, walls 2.1 m, the orichalc door, the frieze of waves, the
    stepped roof and the flame; two bronze fire bowls with glowing coals either side of its door."""
    b.wonk = 0.4
    rects, zs, sx = _pyramid(b, rng, "pyramid standard", 10.0, (1.15, 1.15, 1.15), 0.9, 0.7, 1.45, 8.3, 1.8, (0.3, 0.32, 0.34))
    top = tomb(b, random.Random("pyramid standard tomb"), rng, 5.0, 2.55, 2.4, 1.9, zs[-1], 2, 2.1, 0.36, 1.3, 6, 0.8)
    for x in (3.05, 6.95):
        brazier(b, x, 4.5, zs[-1], h=1.0, r=0.25)
    SH.topiary_pots(b, rng, ((1.9, 7.7), (8.1, 7.7)), z=zs[0], h=1.3, r=0.33)
    SH.topiary_pots(b, rng, ((2.9, 9.3), (7.1, 9.3)), h=1.3, r=0.33)
    b.scaffold(height=t(top + 0.4), area=(t(3.3), t(1.9), t(6.7), t(4.95)), base=t(zs[-1]))
    D.grass(b, rng, n=36)


def build_great(b, rng):
    """The great stepped tomb (7 x 7 tiles, 14 x 14 m; four levels): four tiers (1.25 m each), the flight up the
    south face; on the top the tomb house on three marble steps with a porch of two Atlantean columns between the
    side walls' ends, walls 2.7 m, the orichalc door in the porch, the frieze of waves, the stepped roof and the
    flame; fire bowls either side of the porch and either side of the second flight."""
    b.wonk = 0.3
    rects, zs, sx = _pyramid(b, rng, "pyramid great", 14.0, (1.25,) * 4, 0.95, 0.75, 1.55, 12.1, 2.2, (0.32, 0.34, 0.36, 0.38))
    top = tomb(b, random.Random("pyramid great tomb"), rng, 7.0, 3.4, 3.6, 3.4, zs[-1], 3, 2.7, 0.45, 2.0, 8, 1.0, porch=1.15,
               col_r=0.17)
    for x in (4.3, 9.7):
        brazier(b, x, 6.6, zs[-1], h=1.1, r=0.27)
    yb = (rects[1][3] + rects[0][3] - 0.3) / 2
    for x in (sx[0] - 0.65, sx[1] + 0.65):
        brazier(b, x, yb, zs[0], h=1.1, r=0.27)
    SH.topiary_pots(b, rng, ((2.2, 11.4), (11.8, 11.4)), z=zs[0], h=1.4, r=0.35)
    SH.topiary_pots(b, rng, ((4.4, 13.2), (9.6, 13.2)), h=1.4, r=0.35)
    b.scaffold(height=t(top + 0.5), area=(t(4.6), t(2.85), t(9.4), t(7.3)), base=t(zs[-1]))
    D.grass(b, rng, n=48)


def build_majestic(b, rng):
    """The royal stepped tomb (9 x 9 tiles, 18 x 18 m; five levels), the tallest Atlantean monument: five tiers
    (1.5 m each), the flight up the south face; on the top the tomb house on three marble steps with a porch of
    two Atlantean columns, walls 3.6 m, the orichalc door, the frieze of waves, a stepped roof of twelve courses
    and the flame on its point; fire bowls either side of the porch and of the second and the fourth flight."""
    b.wonk = 0.2
    rects, zs, sx = _pyramid(b, rng, "pyramid majestic", 18.0, (1.5,) * 5, 1.0, 0.8, 1.7, 15.9, 2.6, (0.34, 0.36, 0.38, 0.4, 0.42))
    top = tomb(b, random.Random("pyramid majestic tomb"), rng, 9.0, 4.3, 4.6, 4.0, zs[-1], 3, 3.6, 0.55, 3.5, 11, 1.8, porch=1.3,
               col_r=0.21)
    for x in (5.65, 12.35):
        brazier(b, x, 8.1, zs[-1], h=1.2, r=0.3)
    for k in (0, 2):
        yb = (rects[k + 1][3] + rects[k][3] - 0.3) / 2
        for x in (sx[0] - 0.7, sx[1] + 0.7):
            brazier(b, x, yb, zs[k], h=1.2, r=0.3)
    SH.topiary_pots(b, rng, ((2.4, 15.1), (15.6, 15.1)), z=zs[0], h=1.5, r=0.38)
    SH.topiary_pots(b, rng, ((5.8, 17.2), (12.2, 17.2)), h=1.5, r=0.38)
    b.scaffold(height=t(top + 0.6), area=(t(6.1), t(3.7), t(11.9), t(8.9)), base=t(zs[-1]))
    D.grass(b, rng, n=60)


BUILD = {"pyramid_modest": build_modest, "pyramid_standard": build_standard, "pyramid_great": build_great,
         "pyramid_majestic": build_majestic}
