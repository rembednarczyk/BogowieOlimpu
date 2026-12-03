"""The water crossing (Z:101-102, docs/gameplay/08-administracja-finanse.md "Water Crossing"; docs/STYL-BUDOWLI.md
ch. 51): a way over a strip of water one tile wide and 1 to 8 tiles long (core placement.cpp place_crossing,
kMaxCrossingSpan; L-097). One model per length, `water_crossing_<n>`, built along y (north to south) on a 1 x n plot;
the game turns it a quarter when the crossing runs east-west (boot.gd crossing_turn).

The reference picks the kind by itself: narrow water gets the small crossing, which ships cannot pass, wide water the
large one [ZAŁOŻENIE, L-097: small up to SMALL_MAX tiles]. Small: a timber footbridge on piles, its deck at the
ground's height. Large: a stone bridge of arches, its deck rising in a hump over the middle (deck_z) so a ship's
hull goes under; the game lifts the walkers on it by the same curve (boot.gd crossing_lift).

Both ends meet the landing's road at the ground (z 0); the piles and piers stand in the water down to its bed
(WATER, 0.3 m under the ground, as the fishery; check_models.py WATER_SIDE). No workers, no risks (data/
building_stats.json): no work loop, no ruin, no stories (its length is its variety).
"""
import math

from bo_detail import t

WATER = -0.3  # the water's face under the ground (boot.gd: water tiles 0.15 tiles down)
BED = WATER - 0.15  # where the piles and piers stand
SMALL_MAX = 3  # [ZAŁOŻENIE, L-097] the longest small crossing (tiles); 4 and more: the large, ships pass under
WIDTH = 2.0  # the plot's width (m, one tile)
HUMP = 0.75  # the deck's curve (deck_z); boot.gd crossing_lift the same


def rise(n):
    """The large crossing's hump at its middle (m): a sixth of its length, at most 2 m; the small lies flat."""
    return 0.0 if n <= SMALL_MAX else min(0.32 * n, 2.0)


def deck_z(n, y):
    """The deck's top at y (m from its north end) on a crossing n tiles long: a hump, 0 at both ends, its
    shoulders full (a sine to the power HUMP) so the outer arches have room under it."""
    length = 2.0 * n
    return rise(n) * math.sin(math.pi * min(max(y / length, 0.0), 1.0)) ** HUMP


def _hexa(b, x0, x1, y0, y1, z00, z01, z10, z11, part, stage, tint):
    """A block from x0 to x1 and y0 to y1 (m): its bottom at z00 (y0) and z10 (y1), its top at z01 (y0) and z11
    (y1)."""
    c = []
    for zb in ((z00, z10), (z01, z11)):
        for y, z in ((y0, zb[0]), (y1, zb[1])):
            for x in (x0, x1):
                c.append((t(x), t(y), t(z)))
    b.hexa(c, part, stage=stage, tint=tint)


# --- the small crossing: a timber footbridge on piles --------------------------------------------------------

DECK = 0.07  # the planks' top over the ground: the landing's road steps on at once
CAP = (-0.15, -0.07)  # the cap beams across the piles (bottom, top)
STRINGERS = (0.32, 1.0, 1.68)  # the beams along it under the planks (x)
PILES = (0.32, 1.68)
ABUT = 0.35  # the stone sill at each end (m along it)
RAIL_H = 0.95


def small(b, rng, n):
    length = 2.0 * n
    nb = max(1, round(length / 1.8))
    bents = [(k + 0.5) * length / nb for k in range(nb)]
    b.solid("deck", t(0.04), 0, t(CAP[0]), t(1.96), t(length), t(DECK), block="deck")
    for y0, y1 in ((0.0, ABUT), (length - ABUT, length)):  # the sills, laid on the bed
        b.solid("sill", t(0.04), t(y0), t(BED), t(1.96), t(y1), t(CAP[1]), block="deck")
        k = 4 if b.detail else 1
        for i in range(k):
            w = 1.92 / k
            b.cbox(t(0.04 + i * w + 0.005), t(y0), t(BED), t(w - 0.01), t(y1 - y0), t(CAP[1] - BED), t(0.02), "stone",
                   stage=0.05, tint=rng.uniform(0.35, 0.6))
    for i, y in enumerate(bents):
        b.solid("bent", t(0.2), t(y - 0.09), t(BED), t(1.8), t(y + 0.09), t(CAP[0]), block="deck")
        for x in PILES:
            if b.detail:
                b.log((t(x), t(y), t(BED)), (t(x), t(y), t(CAP[0])), t(0.07), sides=8, stage=0.12 + 0.02 * i, tint=0.4)
            else:
                b.box(t(x - 0.07), t(y - 0.07), t(BED), t(0.14), t(0.14), t(CAP[0] - BED), "dark_wood", stage=0.12)
        if b.detail:  # a brace across, nailed on the piles' south side
            b.obox((t(1.0), t(y + 0.11), t((BED + CAP[0]) / 2 + 0.05)), (t(0.62), 0, t(0.1)), (0, t(0.02), 0),
                   (t(-0.016), 0, t(0.1)), "dark_wood", stage=0.2)
        b.box(t(0.04), t(y - 0.08), t(CAP[0]), t(1.92), t(0.16), t(CAP[1] - CAP[0]), "dark_wood", stage=0.25)
    for x in STRINGERS:  # on the sills and the caps
        b.box(t(x - 0.05), 0, t(CAP[1]), t(0.1), t(length), t(-CAP[1]), "dark_wood", stage=0.32)
    if b.detail:
        k = int(length / 0.25)
        for i in range(k):  # the planks across, each its own length and shade
            w = length / k
            x0 = 0.15 + rng.uniform(-0.03, 0.02)
            b.box(t(x0), t(i * w + 0.005), 0, t(1.85 - rng.uniform(-0.02, 0.03) - x0), t(w - 0.01), t(DECK), "wood",
                  stage=0.4 + 0.3 * i / k, tint=rng.uniform(0.3, 0.75))
    else:
        b.box(t(0.15), 0, 0, t(1.7), t(length), t(DECK), "wood", stage=0.5)
    # the rail: posts on both sides on the caps and on the sills, a pole along their tops
    posts = [0.12] + bents + [length - 0.12]
    for side, x in (("w", 0.06), ("e", 1.86)):
        b.solid("rail_" + side, t(x - 0.02), 0, t(CAP[1]), t(x + 0.1), t(length), t(RAIL_H + 0.05), block="rail")
        for i, y in enumerate(posts):
            b.box(t(x), t(y - 0.04), t(CAP[1]), t(0.08), t(0.08), t(RAIL_H - CAP[1]), "wood", stage=0.8,
                  tint=rng.uniform(0.35, 0.6))
            if i and b.detail:
                b.log((t(x + 0.04), t(posts[i - 1]), t(RAIL_H - 0.02)), (t(x + 0.04), t(y), t(RAIL_H - 0.02)), t(0.035),
                      sides=8, stage=0.86, tint=0.5)
        if not b.detail:
            b.box(t(x), 0, t(RAIL_H - 0.06), t(0.08), t(length), t(0.07), "wood", stage=0.86)


# --- the large crossing: a stone bridge of arches -----------------------------------------------------------

BODY = (0.15, 1.85)  # the bridge's sides (x)
PARAPET = 0.2  # the parapets' thickness, inside the sides
PARAPET_H = 0.55  # over the deck
SPRING = -0.15  # where the arches spring, over the water
RING = 0.3  # the arch stones' depth
END = 0.9  # the abutment at each end (m along it)
PIER = 0.7  # between two arches
PAVE = 0.1  # the paving's thickness on the deck
COURSE = 0.32  # the courses of the spandrels


def arches(n):
    """The arches' clear openings (y0, y1) along a crossing of n tiles: one to each two tiles, the wider the
    higher the deck over them (the middle ones the widest, as an old bridge's)."""
    length = 2.0 * n
    m = n // 2
    open_ = length - 2 * END - (m - 1) * PIER
    a = open_ / m
    weights = [deck_z(n, END + k * (a + PIER) + a / 2) + 0.3 for k in range(m)]
    out, y = [], END
    for w in weights:
        span = open_ * w / sum(weights)
        out.append((y, y + span))
        y += span + PIER
    return out


def _ring_points(n, y0, y1, segs):
    """The arch over (y0, y1): its intrados and extrados points (y, z) from the north springing to the south,
    a half ellipse as high as the hump lets its stones lie under the paving."""
    yc, half = (y0 + y1) / 2, (y1 - y0) / 2

    def points(r):
        ins, outs = [], []
        for k in range(segs + 1):
            th = math.pi * (1 - k / segs)
            p = (yc + half * math.cos(th), SPRING + r * math.sin(th))
            nx, nz = math.cos(th) / half, math.sin(th) / r
            ln = math.hypot(nx, nz)
            ins.append(p)
            outs.append((p[0] + RING * nx / ln, p[1] + RING * nz / ln))
        return ins, outs

    lo, hi = 0.15, half
    for _ in range(30):  # the highest rise whose stones stay 0.25 m under the deck
        r = (lo + hi) / 2
        if all(z + PAVE + 0.15 <= deck_z(n, y) for y, z in points(r)[1]):
            lo = r
        else:
            hi = r
    return points(lo)


def _bottom(rings, y):
    """The spandrel's bottom at y: on an arch's extrados where one is, else on the springing over the piers."""
    for _ins, outs in rings:
        if outs[0][0] <= y <= outs[-1][0]:
            for (ya, za), (yb, zb) in zip(outs, outs[1:]):
                if ya <= y <= yb:
                    return za + (zb - za) * ((y - ya) / (yb - ya) if yb > ya else 0.0)
    return SPRING


def _cuts(y0, y1, step):
    k = max(1, math.ceil((y1 - y0) / step - 1e-6))
    return [y0 + (y1 - y0) * i / k for i in range(k + 1)]


def large(b, rng, n):
    length = 2.0 * n
    x0, x1 = BODY
    segs = 13 if b.detail else 7
    openings = arches(n)
    rings = [_ring_points(n, y0, y1, segs) for y0, y1 in openings]
    b.solid("bridge", t(x0 - 0.05), 0, t(BED), t(x1 + 0.05), t(length), t(rise(n) + PARAPET_H + 0.1), block="bridge")
    # the piers and the abutments: from the bed to the springing, a plinth at the water
    solid_spans = [(0.0, openings[0][0])] + [(a[1], c[0]) for a, c in zip(openings, openings[1:])] + \
                  [(openings[-1][1], length)]
    for i, (ya, yb) in enumerate(solid_spans):
        pa, pb = max(0.0, ya - 0.08), min(length, yb + 0.08)  # the plinth, in the far view too (its outline)
        b.cbox(t(x0 - 0.07), t(pa), t(BED), t(x1 - x0 + 0.14), t(pb - pa), t(WATER + 0.1 - BED), t(0.02), "stone",
               stage=0.05, tint=rng.uniform(0.3, 0.5))
        if b.detail:
            for yy0, yy1 in zip(_cuts(ya, yb, 0.4), _cuts(ya, yb, 0.4)[1:]):  # one course up to the springing
                b.cbox(t(x0), t(yy0 + 0.004), t(WATER + 0.1), t(x1 - x0), t(yy1 - yy0 - 0.008), t(SPRING - WATER - 0.1),
                       t(0.01), "stone", stage=0.1 + 0.1 * i / len(solid_spans), tint=rng.uniform(0.35, 0.65))
        else:
            b.box(t(x0), t(ya), t(WATER + 0.1), t(x1 - x0), t(yb - ya), t(SPRING - WATER - 0.1), "stone", stage=0.1)
    # the arch stones: the ring between the intrados and the extrados, the keystone a shade lighter
    for k, (ins, outs) in enumerate(rings):
        for j in range(segs):
            key = j == segs // 2
            corners = [(t(x), t(y), t(z)) for row in ((ins[j], ins[j + 1]), (outs[j], outs[j + 1]))
                       for y, z in row for x in (x0 - 0.02, x1 + 0.02)]
            b.hexa(corners, "stone", stage=0.3 + 0.1 * j / segs, tint=0.78 if key else rng.uniform(0.6, 0.72))
    # the spandrels over the piers and the arches, up to under the paving; cut along the extrados' points
    cuts = {0.0, length}
    for ya, yb in solid_spans:
        cuts.update(_cuts(ya, yb, 0.3 if b.detail else 1.0))
    for _ins, outs in rings:
        cuts.update(y for y, _ in outs)
    cuts = sorted(cuts)
    step = COURSE if b.detail else 9.0
    for i, (ya, yb) in enumerate(zip(cuts, cuts[1:])):
        if yb - ya < 1e-4:
            continue
        ba, bb = _bottom(rings, ya + 1e-6), _bottom(rings, yb - 1e-6)
        ta, tb = deck_z(n, ya) - PAVE, deck_z(n, yb) - PAVE
        stage = 0.45 + 0.15 * i / len(cuts)
        level = SPRING
        while level < max(ta, tb) - 1e-4:  # course by course: horizontal joints, each end clamped to the stone
            za0, zb0 = max(ba, level), max(bb, level)
            za1, zb1 = min(ta, level + step), min(tb, level + step)
            if za1 > za0 + 0.01 or zb1 > zb0 + 0.01:
                za1, zb1 = max(za1, za0 + 0.002), max(zb1, zb0 + 0.002)
                _hexa(b, x0, x1, ya, yb, za0, za1, zb0, zb1, "stone", stage, rng.uniform(0.38, 0.62))
            level += step
    # the paving and the parapets with their coping, following the hump
    pave = _cuts(0.0, length, 0.45 if b.detail else 1.0)
    for i, (ya, yb) in enumerate(zip(pave, pave[1:])):
        ta, tb = deck_z(n, ya), deck_z(n, yb)
        stage = 0.65 + 0.1 * i / len(pave)
        _hexa(b, x0 + PARAPET, x1 - PARAPET, ya + 0.004, yb - 0.004, ta - PAVE, ta, tb - PAVE, tb, "stone", stage,
              rng.uniform(0.45, 0.7))
        for px0, px1 in ((x0, x0 + PARAPET), (x1 - PARAPET, x1)):
            _hexa(b, px0, px1, ya + 0.003, yb - 0.003, ta - PAVE, ta + PARAPET_H, tb - PAVE, tb + PARAPET_H, "stone",
                  stage + 0.12, rng.uniform(0.4, 0.6))
            _hexa(b, px0 - 0.03, px1 + 0.03, ya, yb, ta + PARAPET_H, ta + PARAPET_H + 0.08, tb + PARAPET_H,
                  tb + PARAPET_H + 0.08, "stone", stage + 0.2, 0.75)  # the coping, in the far view too
    for y in (0.0, length - 0.32):  # the end posts, where the parapets meet the landing
        for px in (x0 - 0.03, x1 - PARAPET - 0.03):
            b.cbox(t(px), t(y), t(-PAVE), t(PARAPET + 0.06), t(0.32), t(PARAPET_H + 0.3 + PAVE), t(0.02), "stone",
                   stage=0.9, tint=0.7)
    paint(b, n, rings, solid_spans)


# --- the painted sides (owner 2026-12-03: "dodać zdobienia do przeprawy kamiennej zgodne z naszym przewodnikiem
# budowli, pomalować boki"; STYL-BUDOWLI ch. 2 point 3, ch. 51 point 6) ----------------------------------------

BAND = (0.14, 0.42)  # the frieze on the parapets' outer faces, over the deck (m)
KEY = 0.1  # the meander's unit
KEY_AT = 0.2  # its foot over the deck
ARCHIVOLT = 0.07  # the red band along each arch's outer edge
LAYER = 0.006  # a coat's thickness
LIFT = 0.008  # off the stone, over its hand-made swell
# the meander's strokes in its unit (along, up), as bo_detail.meander
STROKES = [(0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0.33, 1), (0.33, 1, 0.33, 0.33), (0.33, 0.33, 0.66, 0.33),
           (0.66, 0.33, 0.66, 0.66), (1, 0, 2, 0)]


def _on_face(b, n, side, out0, out1, y0, y1, v00, v01, v10, v11, part, stage):
    """A coat on a side face of the bridge, `out0`-`out1` m out from it, following the deck: its bottom and top
    `v` m over the deck at y0 and y1."""
    x0, x1 = BODY
    xs = sorted((x0 - out0, x0 - out1)) if side < 0 else sorted((x1 + out0, x1 + out1))
    za, zb = deck_z(n, y0), deck_z(n, y1)
    _hexa(b, xs[0], xs[1], y0, y1, za + v00, za + v01, zb + v10, zb + v11, part, stage, 0.5)


def paint(b, n, rings, solid_spans):
    import bo_asset as A
    for part in ("blue_paint", "ochre", "red_paint"):
        A.paint_only(b, part, "crossing frieze")
    length = 2.0 * n
    y0, y1 = 0.36, length - 0.36  # between the end posts
    for side in (-1, 1):
        # the blue frieze under the coping, segment by segment along the hump
        cuts = _cuts(y0, y1, 0.3 if b.detail else 1.0)
        for ya, yb in zip(cuts, cuts[1:]):
            _on_face(b, n, side, 0, LIFT, ya, yb, BAND[0], BAND[1], BAND[0], BAND[1], "blue_paint", 0.92)
        if b.detail:  # the ochre meander on it: each stroke's corners on the hump, so it bends with the deck
            k = int((y1 - y0) / (2 * KEY))
            start = (y0 + y1) / 2 - k * KEY
            for i in range(k):
                o = start + 2 * i * KEY
                for a0, v0, a1, v1 in STROKES:
                    la, lb = sorted((a0, a1))
                    va, vb = sorted((v0, v1))
                    ya = o + la * KEY
                    yb = ya + max((lb - la) * KEY, 0.018)
                    lo = KEY_AT + va * KEY
                    hi = lo + max((vb - va) * KEY, 0.018)
                    _on_face(b, n, side, LIFT, LIFT + LAYER, ya, yb, lo, hi, lo, hi, "ochre", 0.94)
            for v in (BAND[0] + 0.025, BAND[1] - 0.04):  # two ochre lines along its edges
                for ya, yb in zip(cuts, cuts[1:]):
                    _on_face(b, n, side, LIFT, LIFT + LAYER, ya, yb, v, v + 0.015, v, v + 0.015, "ochre", 0.94)
        # the archivolt: a red band along the arch stones' outer edge (their face 2 cm out of the side)
        x0, x1 = BODY
        xf = (x0 - 0.02 - LIFT - LAYER, x0 - 0.02 - LIFT) if side < 0 else (x1 + 0.02 + LIFT, x1 + 0.02 + LIFT + LAYER)
        for ins, outs in rings:
            for j in range(len(outs) - 1):
                inner = []
                for (yi, zi), (yo, zo) in ((ins[j], outs[j]), (ins[j + 1], outs[j + 1])):
                    f = ARCHIVOLT / RING
                    inner.append((yo + (yi - yo) * f, zo + (zi - zo) * f))
                corners = [(t(x), t(y), t(z)) for row in ((inner[0], inner[1]), (outs[j], outs[j + 1]))
                           for y, z in row for x in xf]
                b.hexa(corners, "red_paint", stage=0.93)
        if not b.detail:
            continue
        # a painted roundel over each pier between two arches: a blue disc, an ochre rosette, a red boss
        for ya, yb in solid_spans[1:-1]:
            yp = (ya + yb) / 2
            top = deck_z(n, yp) - PAVE - 0.06
            for r in (0.22, 0.2, 0.18, 0.16, 0.14, 0.12):
                zc = top - r
                if all(zc - r >= _bottom(rings, yp + d * r) + 0.04 for d in (-1, -0.5, 0, 0.5, 1)):
                    break
            else:
                continue
            xc = (x0 - LIFT) if side < 0 else (x1 + LIFT)
            for rad, part, out, turns in ((r, "blue_paint", 0, (0, 15, 30, 45, 60, 75)), (0.55 * r, "ochre", 1, (15, 45, 75)),
                                          (0.18 * r, "red_paint", 2, (0, 45))):
                for deg in turns:  # rotated squares: a round disc, a twelve-pointed rosette, a boss
                    a = math.radians(deg)
                    c = (t(xc + side * (out + 0.5) * LAYER), t(yp), t(zc))
                    h = rad * 0.86
                    b.obox(c, (t(LAYER / 2), 0, 0), (0, t(h * math.cos(a)), t(h * math.sin(a))),
                           (0, t(-h * math.sin(a)), t(h * math.cos(a))), part, stage=0.95)


def build(b, rng, n):
    b.water_north = 0.0
    (small if n <= SMALL_MAX else large)(b, rng, n)
