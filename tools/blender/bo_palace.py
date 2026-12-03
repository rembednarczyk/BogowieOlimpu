"""The palace (Z:95, Z:135; docs/gameplay/08-administracja-finanse.md; docs/STYL-BUDOWLI.md ch. 49).

Mechanics unchanged (data/buildings.json, data/building_stats.json): one in the city, 9 x 6 tiles by a road, may be
turned (two orientations), no workers, among the most attractive buildings (appeal 18, range 6); without it no army,
no crews for warship yards and towers, no taxes; the companies' standards stand round it; the invaders' first
target, Zeus in his wrath strikes it first.
Pattern (STYL-BUDOWLI ch. 7 and 8, analysis only): a landmark of the town's second storey, about 3.3 figures over
its plot (eZeus 110 px, the palace's stand-in 1.62 x the level 7 house); the gold of the minimap and of the main
buildings' roofs; a raised stone platform with a paved forecourt and a coloured pattern; a forest of coloured
pennants and lanterns with golden balls round it; statues on pedestals by the entrance; cypresses and flowers.
Our own (common knowledge of Greek palaces and stoas, no shapes taken): a central hall of blue-grey ashlar (public
buildings, ch. 2) on a podium of three steps, fronted by a giant Ionic portico of six columns under a pediment and
a roof of golden tiles; two lower pavilions with their own pediments either side, joined to the hall by loggias
with a terrace and balustrade on their roof; gilded acroteria; a forecourt paved with a rosette and a band of
coloured stones, four masts whose pennants fly while the city lives (the work loop: the palace has no workers, it
is always "at work"), four lanterns with gilt balls.

The plot 18 x 12 m (x east, y south; the camera from the south-east), the front south. Stories (ch. 5, administration:
founder, city, patron): "founder" a bronze statue of the founder on a marble pedestal with an inscribed stele;
"city" the city's emblem, a gilt sun in a laurel wreath, in the pediment and a tall standard with it; "patron" a
painted pediment (figures on the blue field) and a bronze tripod with a gilt cauldron on a pedestal.
"""
import math
import random

import bmesh

import bo_asset as A
import bo_detail as D
import bo_sculpt as K
import bo_watch as W
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

W_PLOT, D_PLOT = 18.0, 12.0
STEP = 0.3  # each of the podium's three steps
BASE = 3 * STEP  # the platform's top
PLAT = (1.0, 1.0, 17.0, 8.4)  # the platform (the top step): x0, y0, x1, y1
COURT_Y = 9.2  # the forecourt from here to the plot's south edge (ground level)
HALL = (6.0, 1.6, 6.0, 4.0)  # x, y, w, d of the hall's walls
PORCH_Y = 8.0  # the portico's front (its entablature's face)
HALL_TOP = 7.4  # the hall's walls' and the entablature's top
COL_Y, COL_R = 7.7, 0.28
COL_TOP = 6.8
HALL_RISE = 1.8
PAV_W, PAV_D = 2.8, 4.0
PAVS = (1.2, 14.0)  # the pavilions' west walls (owner 2026-12-03: the links widened from 1.2 m to 2 m)
PAV_Y = 2.4
PAV_TOP = 4.9
PAV_RISE = 1.0
LINK_TOP = 4.05  # the loggias' roof slab's top
LINK_W = 2.0  # a loggia's width between its pavilion and the hall
OVERHANG = 0.35
MASTS = ((2.4, 10.9, "cloth"), (5.4, 10.9, "sky_cloth"), (12.5, 10.9, "saffron_cloth"), (16.9, 10.9, "purple_cloth"))
MAST_H = 7.0
FLAG = (0.68, 4, 0.42)  # the pennant's height at the mast, its segments, a segment's length
LANTERNS = ((6.6, 9.75), (11.4, 9.75), (2.6, 9.75), (15.4, 9.75))
STORY = (15.0, 11.0)  # the story's big thing in the forecourt's south-east
PERIOD = 2.4
STORIES = {"founder": "fundator: malowany fronton z założeniem miasta, brązowy posąg fundatora na marmurowym cokole i stela z napisem",
           "city": "godło miasta: złocone słońce w wieńcu laurowym we frontonie i wysoki sztandar z godłem",
           "patron": "mecenas: malowany fronton z postaciami na błękitnym polu i złocony trójnóg z kotłem"}


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]


def fan(b, pts, part, stage=0.9, tint=0.5, two=True):
    """A flat outline (plot metres) as a fan of triangles from its first point: a concave outline shows (one n-gon
    of it would not, B: holes in the gables)."""
    faces = []
    hub = pts[0]
    for qa, qb in zip(pts[1:], pts[2:]):
        tri = _T([hub, qa, qb])
        faces += b.poly(tri, part, stage=stage, tint=tint)
        if two:
            faces += b.poly(list(reversed(tri)), part, stage=stage, tint=tint)
    if two:
        b.two_sided.update(faces)
    return faces


# --- the podium and the forecourt -------------------------------------------------------------------------------

def podium(b, rng):
    """Three steps of blue-grey dressed stone round the platform, each a course of slabs with joints; the platform
    paved in marble with a border of porphyry; nothing paved under the buildings."""
    x0, y0, x1, y1 = PLAT
    for k in range(3):
        ex = (2 - k) * 0.4
        ax0, ay0, ax1, ay1 = x0 - ex, y0 - ex, x1 + ex, y1 + ex
        z0, z1 = k * STEP, (k + 1) * STEP
        b.solid("podium", t(ax0), t(ay0), t(z0 if k == 0 else 0.0), t(ax1), t(ay1), t(z1))
        if not b.detail:
            b.box(t(ax0), t(ay0), t(z0), t(ax1 - ax0), t(ay1 - ay0), t(STEP), "stone_cool", stage=0.05 + 0.02 * k, tint=0.5)
            continue
        b.box(t(ax0 + 0.3), t(ay0 + 0.3), t(z0), t(ax1 - ax0 - 0.6), t(ay1 - ay0 - 0.6), t(STEP - 0.01), "mortar",
              stage=0.05 + 0.02 * k, tint=0.4)  # the fill behind the step's slabs
        g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " step %d" % k)
        for side in range(4):  # the slabs: south and north along x, west and east along y
            along_x = side in (0, 2)
            a0, a1 = (ax0, ax1) if along_x else (ay0 + 0.42, ay1 - 0.42)
            s = a0
            while s < a1 - 1e-6:
                ln = min(g.uniform(0.7, 1.1), a1 - s)
                if a1 - s - ln < 0.3:  # no sliver at the end (a slab shorter than its chamfers turned inside out, under
                    ln = a1 - s  # the ground: the founder's east step after the platform was widened)
                if along_x:
                    yy = ay1 - 0.42 if side == 0 else ay0
                    b.cbox(t(s + 0.004), t(yy + 0.004), t(z0), t(ln - 0.008), t(0.412), t(STEP - 0.004), t(0.012), "stone_cool",
                           stage=0.05 + 0.02 * k, tint=g.uniform(0.38, 0.62))
                else:
                    xx = ax1 - 0.42 if side == 1 else ax0
                    b.cbox(t(xx + 0.004), t(s + 0.004), t(z0), t(0.412), t(ln - 0.008), t(STEP - 0.004), t(0.012), "stone_cool",
                           stage=0.05 + 0.02 * k, tint=g.uniform(0.38, 0.62))
                s += ln
    if not b.detail:
        return
    built = [(HALL[0] + 0.1, HALL[1] + 0.1, HALL[0] + HALL[2] - 0.1, HALL[1] + HALL[3] - 0.1)] + \
            [(px + 0.1, PAV_Y + 0.1, px + PAV_W - 0.1, PAV_Y + PAV_D - 0.1) for px in PAVS]
    g = random.Random(b.name.replace("_lod1", "") + " paving")
    n, m = 18, 9
    sx, sy = (x1 - x0) / n, (y1 - y0) / m
    for i in range(n):
        for j in range(m):
            cx0, cy0 = x0 + i * sx, y0 + j * sy
            if any(bx0 <= cx0 and cx0 + sx <= bx1 and by0 <= cy0 and cy0 + sy <= by1 for bx0, by0, bx1, by1 in built):
                continue
            edge = i in (0, n - 1) or j in (0, m - 1)
            b.cbox(t(cx0 + 0.005), t(cy0 + 0.005), t(BASE - 0.004), t(sx - 0.01), t(sy - 0.01), t(0.016), t(0.006),
                   "porphyry" if edge else "marble", stage=0.12, tint=g.uniform(0.4, 0.7))


def forecourt(b, rng):
    """The forecourt at ground level, the road's side: slabs of light stone with a rosette of porphyry, rose and
    teal stones in front of the steps and a band of diamonds along it (STYL-BUDOWLI ch. 2, coloured floors)."""
    y0, y1 = COURT_Y + 0.02, D_PLOT - 0.02
    b.solid("forecourt", t(0.02), t(y0), 0, t(W_PLOT - 0.02), t(y1), t(0.11), block="court")
    if not b.detail:
        b.box(t(0.02), t(y0), 0, t(W_PLOT - 0.04), t(y1 - y0), t(0.11), "stone", stage=0.1, tint=0.6)
        return
    g = random.Random(b.name.replace("_lod1", "") + " court")
    n = 20
    sx = (W_PLOT - 0.04) / n
    rows = 3
    sy = (y1 - y0) / rows
    cx, cy, R = W_PLOT / 2, y0 + sy * 1.5, 1.15
    for i in range(n):
        for j in range(rows):
            x, y = 0.02 + i * sx, y0 + j * sy
            if math.hypot(x + sx / 2 - cx, y + sy / 2 - cy) < R + 0.3 and abs(x + sx / 2 - cx) < R + 0.2:
                continue  # the rosette's square
            b.cbox(t(x + 0.005), t(y + 0.005), 0, t(sx - 0.01), t(sy - 0.01), t(0.11), t(0.01), "stone", stage=0.1,
                   tint=g.uniform(0.45, 0.75))
    # The rosette's square bed and the rosette on it: a ring of 12 petals (rose) round a disc (porphyry), teal points.
    qx0, qx1 = cx - R - 0.2, cx + R + 0.2
    i0, i1 = int(math.floor((qx0 - 0.02) / sx)), int(math.ceil((qx1 - 0.02) / sx))
    for i in range(i0, i1):
        for j in range(rows):
            x, y = 0.02 + i * sx, y0 + j * sy
            if math.hypot(x + sx / 2 - cx, y + sy / 2 - cy) < R + 0.3 and abs(x + sx / 2 - cx) < R + 0.2:
                b.cbox(t(x + 0.005), t(y + 0.005), 0, t(sx - 0.01), t(sy - 0.01), t(0.11), t(0.01), "stone", stage=0.1, tint=0.62)  # under the rosette
    b.lathe(t(cx), t(cy), t(0.1), [(t(R + 0.05), 0), (t(R + 0.05), t(0.016)), (t(0.0), t(0.016))], "marble", sides=48,
            stage=0.12, tint=0.7)
    b.lathe(t(cx), t(cy), t(0.116), [(t(0.38), 0), (t(0.38), t(0.008)), (t(0.0), t(0.008))], "porphyry", sides=32, stage=0.13)
    for k in range(12):  # the petals: lens shapes from the disc out
        a = 2 * math.pi * k / 12
        pts = []
        for s in range(9):
            f = s / 8
            r = 0.42 + (R - 0.5) * f
            w = 0.16 * math.sin(math.pi * f)
            pts.append((cx + r * math.cos(a) - w * math.sin(a), cy + r * math.sin(a) + w * math.cos(a)))
        for s in range(8, -1, -1):
            f = s / 8
            r = 0.42 + (R - 0.5) * f
            w = 0.16 * math.sin(math.pi * f)
            pts.append((cx + r * math.cos(a) + w * math.sin(a), cy + r * math.sin(a) - w * math.cos(a)))
        outline = [(p[0], p[1], 0.12) for p in pts]
        K.plate(b, [outline[0]] + outline[1:], (0, 0, 1), 0.006, "rose_stone", stage=0.13, tint=0.55)
        a2 = a + math.pi / 12
        tip = (cx + (R - 0.02) * math.cos(a2), cy + (R - 0.02) * math.sin(a2))
        K.plate(b, [(tip[0] + 0.07 * math.cos(a2 + q), tip[1] + 0.07 * math.sin(a2 + q), 0.12) for q in (0, 2.1, 4.2)],
                (0, 0, 1), 0.006, "teal_stone", stage=0.13)
    for side in (-1, 1):  # a band of diamonds along the forecourt either side of the rosette
        for k in range(5):
            dx = cx + side * (R + 0.75 + k * 0.95)
            K.plate(b, [(dx, cy - 0.3, 0.116), (dx + 0.3, cy, 0.116), (dx, cy + 0.3, 0.116), (dx - 0.3, cy, 0.116)], (0, 0, 1),
                    0.006, "teal_stone" if k % 2 else "porphyry", stage=0.13, tint=0.5)


# --- the columns, walls and roofs ------------------------------------------------------------------------------

def ionic(b, x, y, z, h, r, rng, group="porch"):
    """An Ionic column of marble: a base of two tori, a fluted shaft with a little swelling, a gilt ring at its neck,
    the capital with its two volutes front and back joined by their bolsters, the abacus. Its mouldings scale with
    the radius (the palace's 0.28 m: k = 1; the tax office's porch, ch. 50, smaller)."""
    k = r / 0.28
    b.solid("column", t(x - r * 1.5), t(y - r * 1.5), t(z), t(x + r * 1.5), t(y + r * 1.5), t(z + h), block=group)
    cap = 0.42 * k  # the capital's height
    if not b.detail:
        b.lathe(t(x), t(y), t(z), [(t(r * 1.4), 0), (t(r * 1.4), t(0.2 * k)), (t(r), t(0.22 * k)), (t(r * 0.86), t(h - cap)),
                                   (t(r * 1.0), t(h - 0.12 * k)), (t(0.0), t(h - 0.12 * k))], "marble", sides=12, stage=0.4, tint=0.6)
        b.box(t(x - r * 1.5), t(y - r * 1.1), t(z + h - 0.3 * k), t(r * 3.0), t(r * 2.2), t(0.18 * k), "marble", stage=0.42)
        b.box(t(x - r * 1.3), t(y - r * 1.3), t(z + h - 0.12 * k), t(r * 2.6), t(r * 2.6), t(0.12 * k), "marble", stage=0.44)
        return
    b.lathe(t(x), t(y), t(z), [(t(r * 1.45), 0), (t(r * 1.45), t(0.06 * k)), (t(r * 1.32), t(0.12 * k)), (t(r * 1.2), t(0.14 * k)),
                               (t(r * 1.3), t(0.19 * k)), (t(r * 1.08), t(0.24 * k)), (t(r), t(0.26 * k))], "marble", sides=32,
            stage=0.38, tint=0.6)
    z0, z1 = z + 0.26 * k, z + h - cap
    shaft = [(t(r * (1.0 - 0.14 * f + 0.04 * math.sin(math.pi * f))), t(z1 - z0) * f) for f in [i / 10 for i in range(11)]]
    b.lathe(t(x), t(y), t(z0), shaft, "marble", sides=48, stage=0.4, tint=rng.uniform(0.55, 0.7),
            shape=lambda a: 1.0 - 0.05 * abs(math.sin(12 * a)))  # 24 flutes
    rn = r * 0.86
    b.lathe(t(x), t(y), t(z1), [(t(rn), 0), (t(rn + 0.02 * k), t(0.02 * k)), (t(rn + 0.02 * k), t(0.06 * k)), (t(rn), t(0.08 * k))],
            "gilt_bronze", sides=24, stage=0.42, tint=0.55)  # the necking ring
    b.lathe(t(x), t(y), t(z1 + 0.08 * k), [(t(rn), 0), (t(r * 1.12), t(0.06 * k)), (t(r * 1.2), t(0.12 * k)), (t(r * 1.05), t(0.16 * k))],
            "marble", sides=32, stage=0.42, tint=0.6)  # the echinus (egg moulding)
    vz = z + h - 0.24 * k  # the volutes' eyes
    for side in (-1, 1):  # the bolsters along y, each ending in a volute on the front and the back
        cxv = x + side * r * 1.08
        b.tube_path(_T([(cxv, y - r * 0.95, vz + 0.04 * k), (cxv, y + r * 0.95, vz + 0.04 * k)]), t(0.11 * k), "marble",
                    sides=14, stage=0.43, tint=0.6)  # the bolster of marble (b.log gave it bark till 2026-12-03)
        for face in (-1, 1):
            yy = y + face * r * 0.97
            pts = []
            for i in range(29):  # 2.2 turns curling in, from the abacus out and down round the eye
                u = i / 28
                a = math.pi / 2 + side * 2 * math.pi * 2.2 * u
                rr = (0.15 * (1 - u) + 0.03) * k
                pts.append((cxv + side * 0.02 * k + rr * math.cos(a) * -side, yy + face * 0.012 * k, vz + rr * math.sin(a)))
            b.tube_path(_T(pts), t(0.018 * k), "marble", sides=6, stage=0.43, caps=False)
            b.lathe(t(cxv), t(yy), t(vz - 0.025 * k), [(t(0.0), 0), (t(0.03 * k), t(0.01 * k)), (t(0.03 * k), t(0.04 * k)),
                                                       (t(0.0), t(0.05 * k))], "gilt_bronze", sides=8, stage=0.44)  # the volute's eye, gilt
    b.cbox(t(x - r * 1.3), t(y - r * 1.3), t(z + h - 0.1 * k), t(r * 2.6), t(r * 2.6), t(0.1 * k), t(0.015 * k), "marble", stage=0.44,
           tint=0.65)  # the abacus


@D._on_roof
def gilt_palmette(b, p, size, side=1):
    """A gilded acroterion: a palmette over a pair of scrolls, faced south (or north), on a roof's apex or corner."""
    D.palmette(b, p, True, side, size, part="gilt_bronze")
    for s in (-1, 1):
        pts = [(p[0] + s * size * (0.15 + 0.35 * u) + s * 0.08 * size * math.sin(math.pi * 3 * u), p[1] + side * 0.012,
                p[2] + 0.04 + size * 0.18 * math.sin(math.pi * u)) for u in [k / 10 for k in range(11)]]
        b.tube_path(_T(pts), t(size * 0.035), "gilt_bronze", sides=5, stage=0.95, caps=True)


def _gable_z(span, rise, curve, z_cov, dist):
    """The height of a gable's edge `dist` (m) from the roof's middle line, as tiled_roof builds it (the walled gable
    11 cm under the bowed slope; plot metres)."""
    f = max(0.0, min(1.0, 1.0 - dist / span))
    return z_cov + rise * f - curve * math.sin(math.pi * f) - 0.11


def roof_shape(w, rise):
    """The span, the actual rise and the bow of a tiled_roof of walls `w` wide (along y), with OVERHANG."""
    span = (w + 2 * OVERHANG) / 2
    rr = rise * D.ROOF_STEEP
    return span, rr, 0.075 * math.hypot(span, rr)


def pediment_field(b, cx, w, z_wall, rise, y_face, inset=0.32):
    """The pediment's blue field set a hair before the gable's face (y_face), following its bowed edges `inset`
    under them; returns its outline (plot metres) for what is painted or set on it."""
    span, rr, curve = roof_shape(w, rise)
    z_cov = z_wall + D.ROOF_BED
    z_b = z_wall + 0.1
    half = w / 2 - inset * 0.9
    pts = []
    for k in range(17):
        xo = -half + 2 * half * k / 16
        z_e = _gable_z(span, rr, curve, z_cov, abs(xo)) - inset
        pts.append((cx + xo, max(z_b + 0.02, z_e)))
    outline = [(cx, z_b)] + [(px, pz) for px, pz in pts]
    fan(b, [(px, y_face + 0.012, pz) for px, pz in [(cx, z_b + 0.001)] + [(cx - half, z_b)] + pts + [(cx + half, z_b)]],
        "blue_paint", stage=0.88, tint=0.5)
    return outline


def entablature(b, rng):
    """The portico's beam over its columns: the architrave of marble in three fasciae, a frieze with gilt rosettes,
    a cornice lip; the side beams back to the hall's front wall; the coffered ceiling of the portico."""
    x0, x1 = HALL[0], HALL[0] + HALL[2]
    hy = HALL[1] + HALL[3]
    zt = HALL_TOP
    b.solid("entablature", t(x0), t(PORCH_Y - 0.6), t(COL_TOP), t(x1), t(PORCH_Y), t(zt), block="porch")
    for xs in (x0, x1 - 0.4):
        b.solid("entablature", t(xs), t(hy), t(COL_TOP), t(xs + 0.4), t(PORCH_Y - 0.6), t(zt), block="porch")
    if not b.detail:
        b.box(t(x0), t(PORCH_Y - 0.6), t(COL_TOP), t(x1 - x0), t(0.6), t(zt - COL_TOP), "marble", stage=0.5)
        for xs in (x0, x1 - 0.4):
            b.box(t(xs), t(hy), t(COL_TOP), t(0.4), t(PORCH_Y - 0.6 - hy), t(zt - COL_TOP), "marble", stage=0.5)
        b.box(t(x0 + 0.4), t(hy), t(zt - 0.12), t(x1 - x0 - 0.8), t(PORCH_Y - 0.6 - hy), t(0.12), "dark_wood", stage=0.55)
        return
    for k, (zz, out) in enumerate(((COL_TOP, 0.0), (COL_TOP + 0.1, 0.02), (COL_TOP + 0.2, 0.04))):  # the fasciae
        b.box(t(x0 - out), t(PORCH_Y - 0.6), t(zz), t(x1 - x0 + 2 * out), t(0.6 + out), t(0.1), "marble", stage=0.5,
              tint=0.55 + 0.05 * k)
    fz0, fz1 = COL_TOP + 0.3, zt - 0.08
    b.box(t(x0), t(PORCH_Y - 0.6), t(fz0), t(x1 - x0), t(0.6), t(fz1 - fz0), "marble", stage=0.5, tint=0.6)  # the frieze
    b.box(t(x0 + 0.02), t(PORCH_Y), t(fz0 + 0.02), t(x1 - x0 - 0.04), t(0.006), t(fz1 - fz0 - 0.04), "blue_paint", stage=0.52)
    for k in range(13):  # gilt rosettes on the blue band
        rx = x0 + 0.25 + (x1 - x0 - 0.5) * k / 12
        K.revolve(b, (rx, PORCH_Y + 0.006, (fz0 + fz1) / 2), (0.0, 1.0, 0.0),
                  [(0.0, 0.0), (0.08, 0.0), (0.09, 0.012), (0.05, 0.025), (0.0, 0.03)], "gilt_bronze", sides=12, stage=0.53,
                  tint=0.55)
    b.box(t(x0 - 0.06), t(PORCH_Y - 0.6), t(zt - 0.08), t(x1 - x0 + 0.12), t(0.68), t(0.08), "marble", stage=0.54, tint=0.7)
    for xs in (x0, x1 - 0.4):  # the side beams
        b.box(t(xs), t(hy), t(COL_TOP), t(0.4), t(PORCH_Y - 0.6 - hy), t(zt - COL_TOP), "marble", stage=0.5, tint=0.55)
    # The coffered ceiling: dark boards with a grid of blue coffers and gilt stars, between the side beams.
    cx0, cx1, cy0, cy1 = x0 + 0.4, x1 - 0.4, hy, PORCH_Y - 0.6
    b.solid("ceiling", t(cx0), t(cy0), t(zt - 0.12), t(cx1), t(cy1), t(zt), block="porch")
    b.box(t(cx0), t(cy0), t(zt - 0.06), t(cx1 - cx0), t(cy1 - cy0), t(0.06), "dark_wood", stage=0.55, tint=0.45)
    nx, ny = 8, 2
    for i in range(nx):
        for j in range(ny):
            px = cx0 + (cx1 - cx0) * (i + 0.5) / nx
            py = cy0 + (cy1 - cy0) * (j + 0.5) / ny
            b.box(t(px - 0.24), t(py - 0.28), t(zt - 0.12), t(0.48), t(0.56), t(0.06), "dark_wood", stage=0.55, tint=0.35)
            b.box(t(px - 0.18), t(py - 0.22), t(zt - 0.124), t(0.36), t(0.44), t(0.004), "blue_paint", stage=0.56)
            b.lathe(t(px), t(py), t(zt - 0.134), [(t(0.0), 0), (t(0.05), t(0.006)), (t(0.0), t(0.01))], "gilt_bronze", sides=8,
                    stage=0.57)


def hall(b, rng, room):
    """The hall of blue-grey ashlar, two storeys high: its great door to the portico with bronze leaves under a
    laurel wreath, windows with stone surrounds and small pediments; the portico's six Ionic columns; its roof of
    golden tiles with the pediment south; gilt acroteria."""
    x, y, w, d = HALL
    room(b, rng, x, y, w, d, BASE, HALL_TOP - BASE, thick=0.42, part="stone_cool", block=(0.62, 0.31),
         doors=[("s", (w - 1.8) / 2, 1.8, 3.5), ("w", PASS_Y - y - 0.42, PASS_W, PASS_H), ("e", PASS_Y - y - 0.42, PASS_W, PASS_H)],
         windows=[("s", 0.75, 0.8, 3.9, 1.3), ("s", w - 1.55, 0.8, 3.9, 1.3), ("e", "mid", 0.8, 4.0, 1.3),
                  ("w", "mid", 0.8, 4.0, 1.3), ("n", 1.2, 0.8, 4.0, 1.3), ("n", w - 2.0, 0.8, 4.0, 1.3)],
         wreath=True, ornate=True)
    for xw, inward in ((x, 1), (x + w, -1)):  # the doorways to the loggias, their leaves standing open
        open_leaves(b, xw, PASS_Y, inward, 0.42)
    # The door's leaves: bronze in panels with gilt studs, a hair inside the opening.
    dx0 = x + (w - 1.8) / 2
    for s in range(2):
        b.box(t(dx0 + 0.9 * s + 0.01), t(y + d - 0.3), t(BASE + 0.02), t(0.88), t(0.06), t(3.46), "bronze", stage=0.85, tint=0.45)
        if b.detail:
            for zz in (0.5, 1.6, 2.6):
                b.box(t(dx0 + 0.9 * s + 0.12), t(y + d - 0.245), t(BASE + zz), t(0.64), t(0.012), t(0.7), "bronze", stage=0.86,
                      tint=0.6)
                for sx in (0.2, 0.7):
                    b.lathe(t(dx0 + 0.9 * s + sx), t(y + d - 0.235), t(BASE + zz + 0.35), [(t(0.0), 0), (t(0.025), t(0.0)),
                            (t(0.0), t(0.025))], "gilt_bronze", sides=6, stage=0.87)
    for k in range(6):
        cx = x + 0.35 + (w - 0.7) * k / 5
        ionic(b, cx, COL_Y, BASE, COL_TOP - BASE, COL_R, rng)
    entablature(b, rng)
    ridge = D.tiled_roof(b, x, y, w, PORCH_Y - y, HALL_TOP, HALL_RISE, rng, along_x=False, overhang=OVERHANG,
                         tiles="roof_gold", gable="marble")
    field = pediment_field(b, x + w / 2, w, HALL_TOP, HALL_RISE, PORCH_Y) if b.detail else None
    if b.detail:
        _raking(b, x + w / 2, w, HALL_TOP, HALL_RISE, PORCH_Y)
    if True:  # the acroteria in both views (they stand out of the roofs' outline)
        top = ridge(PORCH_Y + OVERHANG)
        gilt_palmette(b, (x + w / 2, PORCH_Y + OVERHANG + 0.02, top - 0.02), 1.1)
        gilt_palmette(b, (x + w / 2, y - OVERHANG - 0.02, ridge(y - OVERHANG) - 0.02), 0.7, side=-1)
        for cxp in (x - OVERHANG + 0.12, x + w + OVERHANG - 0.12):
            gilt_palmette(b, (cxp, PORCH_Y + OVERHANG + 0.02, HALL_TOP + D.ROOF_BED + 0.02), 0.42)
    return field


def _raking(b, cx, w, z_wall, rise, y_face):
    """The raking cornice: a marble moulding along both edges of the gable, a hair before its face."""
    span, rr, curve = roof_shape(w, rise)
    z_cov = z_wall + D.ROOF_BED
    for s in (-1, 1):
        pts = []
        for k in range(15):
            dist = (w / 2 - 0.05) * (1 - k / 14)
            pts.append((cx + s * dist, y_face + 0.04, _gable_z(span, rr, curve, z_cov, dist) - 0.15))
        b.tube_path(_T(pts), t(0.05), "marble", sides=6, stage=0.6, tint=0.7, caps=True)
    b.box(t(cx - w / 2), t(y_face), t(z_wall), t(w), t(0.08), t(0.1), "marble", stage=0.6, tint=0.7)  # the horizontal cornice


def pavilion(b, rng, room, px):
    """A pavilion: ashlar walls a storey and a half high, two tall windows south with stone surrounds, one in its
    outer side; a golden roof with its own pediment south, a blue field, gilt acroteria; a flower box under each
    window."""
    # Its side toward the hall opens into the loggia by a tall doorway (owner 2026-12-03: it must be clear one can
    # walk from the hall to the pavilions): the window stays in its outer side.
    inner, outer = ("e", "w") if px < HALL[0] else ("w", "e")
    room(b, rng, px, PAV_Y, PAV_W, PAV_D, BASE, PAV_TOP - BASE, thick=0.4, part="stone_cool", block=(0.62, 0.31),
         doors=[(inner, PASS_Y - PAV_Y - 0.4, PASS_W, PASS_H)],
         windows=[("s", 0.5, 0.65, 0.9, 2.1), ("s", PAV_W - 1.15, 0.65, 0.9, 2.1), (outer, "mid", 0.65, 0.9, 2.1)], ornate=True)
    open_leaves(b, px + (PAV_W if inner == "e" else 0.0), PASS_Y, -1 if inner == "e" else 1, 0.4)
    ridge = D.tiled_roof(b, px, PAV_Y, PAV_W, PAV_D, PAV_TOP, PAV_RISE, rng, along_x=False, overhang=OVERHANG,
                         tiles="roof_gold", gable="marble")
    cx, yf = px + PAV_W / 2, PAV_Y + PAV_D
    if not b.detail:
        gilt_palmette(b, (cx, yf + OVERHANG + 0.02, ridge(yf + OVERHANG) - 0.02), 0.55)
        for cxp in (px - OVERHANG + 0.1, px + PAV_W + OVERHANG - 0.1):
            gilt_palmette(b, (cxp, yf + OVERHANG + 0.02, PAV_TOP + D.ROOF_BED + 0.02), 0.3)
        return
    pediment_field(b, cx, PAV_W, PAV_TOP, PAV_RISE, yf, inset=0.22)
    _raking(b, cx, PAV_W, PAV_TOP, PAV_RISE, yf)
    K.revolve(b, (cx, yf + 0.012, PAV_TOP + 0.55), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.2, 0.0), (0.22, 0.02), (0.14, 0.05),
              (0.0, 0.06)], "gilt_bronze", sides=16, stage=0.9, tint=0.55)  # a gilt shield in the field
    gilt_palmette(b, (cx, yf + OVERHANG + 0.02, ridge(yf + OVERHANG) - 0.02), 0.55)
    for cxp in (px - OVERHANG + 0.1, px + PAV_W + OVERHANG - 0.1):
        gilt_palmette(b, (cxp, yf + OVERHANG + 0.02, PAV_TOP + D.ROOF_BED + 0.02), 0.3)
    for at in (0.5, PAV_W - 1.15):
        D.flower_box(b, px + at, yf, BASE + 0.82, 0.65, rng, along_x=True, out=1, name="flower box %.1f" % (px + at))


PASS_W, PASS_H = 1.1, 2.6  # the doorways from the loggias into the hall and the pavilions
PASS_Y = PAV_Y + 0.4 + (PAV_D - 0.8 - PASS_W) / 2  # where they start (y): the hall's and the pavilion's face each other


def open_leaves(b, xw, y0, inward, thick):
    """A doorway's two bronze leaves standing open against its reveals, inside the wall (xw the wall's outer face,
    `inward` the side the room is on, y0 the opening's start): the passage clear between them."""
    for ys, sgn in ((y0, 1), (y0 + PASS_W, -1)):
        yy = ys if sgn > 0 else ys - 0.05
        xx = xw + inward * (thick + 0.02)
        b.box(t(min(xx, xx + inward * 0.5)), t(yy), t(BASE + 0.02), t(0.5), t(0.05), t(PASS_H - 0.06), "bronze", stage=0.85,
              tint=0.45)


def loggia(b, rng, x0):
    """A loggia between a pavilion and the hall (owner 2026-12-03: "poszerzyć łącznik ... aby było jasne że tam da
    się przejść do bocznych budynków"): 2 m wide, its front open its whole width between two antae (flat marble
    pilasters against the pavilion's and the hall's walls) under a beam; a back wall; in the walls either side a tall
    doorway with deep reveals, its bronze leaves standing open, from the loggia into the hall and into the pavilion;
    a flat roof of slabs, its terrace railed front and back from wall to wall."""
    x1 = x0 + LINK_W
    D.brick_wall(b, D.Wall(x0, PAV_Y, LINK_W, "x", BASE, LINK_TOP - 0.15 - BASE, 0.4), rng, part="stone_cool", block=(0.62, 0.31))
    fy = PAV_Y + PAV_D - 0.2  # the front beam's south face
    for xa, sgn in ((x0, 1), (x1, -1)):  # the antae: a pilaster, its base and its capital
        xl = xa if sgn > 0 else xa - 0.14
        b.solid("loggia anta %.1f" % xa, t(xl), t(fy - 0.36), t(BASE), t(xl + 0.14), t(fy), t(LINK_TOP - 0.45), block="loggia")
        b.cbox(t(xl), t(fy - 0.34), t(BASE), t(0.14), t(0.34), t(LINK_TOP - 0.45 - BASE), t(0.01), "marble", stage=0.45, tint=0.62)
        b.cbox(t(xl - (0.0 if sgn > 0 else 0.04)), t(fy - 0.38), t(BASE), t(0.18), t(0.38), t(0.16), t(0.01), "marble", stage=0.46,
               tint=0.68)
        b.cbox(t(xl - (0.0 if sgn > 0 else 0.05)), t(fy - 0.39), t(LINK_TOP - 0.65), t(0.19), t(0.39), t(0.2), t(0.012), "marble",
               stage=0.46, tint=0.7)
    b.solid("loggia beam", t(x0), t(fy - 0.4), t(LINK_TOP - 0.45), t(x1), t(fy), t(LINK_TOP - 0.15), block="loggia")
    b.box(t(x0), t(fy - 0.4), t(LINK_TOP - 0.45), t(LINK_W), t(0.4), t(0.3), "marble", stage=0.5, tint=0.6)
    if b.detail:
        b.box(t(x0 + 0.02), t(fy), t(LINK_TOP - 0.36), t(LINK_W - 0.04), t(0.006), t(0.14), "blue_paint", stage=0.52)
    b.solid("loggia roof", t(x0), t(PAV_Y), t(LINK_TOP - 0.15), t(x1), t(fy), t(LINK_TOP), block="loggia")
    b.box(t(x0), t(PAV_Y), t(LINK_TOP - 0.15), t(LINK_W), t(fy - PAV_Y), t(0.15), "marble", stage=0.55, tint=0.55)
    # The terrace's balustrade (owner 2026-12-03: "dociągnij jeszcze poręcze balkonowe do ścian - tylko z przodu i
    # z tyłu bez balustrad skierowanych na portyki"): front and back only, each running from the pavilion's wall to
    # the hall's and dying into both; the walls close the sides.
    ys, yn = fy - 0.12, PAV_Y + 0.16
    rail(b, (x0, ys), (x1, ys))
    rail(b, (x0, yn), (x1, yn))


def rail(b, a, c):
    """A marble balustrade between two posts (plot metres, on the loggia's roof): turned balusters about 16 cm
    apart under a moulded handrail; the far view a plain screen."""
    (xa, ya), (xc, yc) = a, c
    L = math.hypot(xc - xa, yc - ya)
    ux, uy = (xc - xa) / L, (yc - ya) / L
    inner = L - 0.16  # between the posts
    n = max(2, int(round(inner / 0.16)))
    x0, y0 = min(xa, xc), min(ya, yc)
    along_x = abs(ux) > 0.5
    w = 0.12
    b.solid("balustrade %.2f %.2f %.2f %.2f" % (xa, ya, xc, yc), t(x0 - (0 if along_x else w / 2)), t(y0 - (w / 2 if along_x else 0)),
            t(LINK_TOP), t(x0 + (L if along_x else w / 2)), t(y0 + (w / 2 if along_x else L)), t(LINK_TOP + 0.55), block="loggia")
    if b.detail:
        for k in range(n):
            f = 0.08 + inner * (k + 0.5) / n
            bx, by = xa + ux * f, ya + uy * f
            hh = 0.47
            b.lathe(t(bx), t(by), t(LINK_TOP), [(t(0.042), 0), (t(0.042), t(hh * 0.1)), (t(0.024), t(hh * 0.22)), (t(0.048), t(hh * 0.5)),
                                              (t(0.023), t(hh * 0.78)), (t(0.038), t(hh * 0.92)), (t(0.042), t(hh))], "marble",
                    sides=12, stage=0.6, tint=0.62, smooth=2)
    else:
        if along_x:
            b.box(t(x0), t(y0 - 0.04), t(LINK_TOP), t(L), t(0.08), t(0.47), "marble", stage=0.6)
        else:
            b.box(t(x0 - 0.04), t(y0), t(LINK_TOP), t(0.08), t(L), t(0.47), "marble", stage=0.6)
    if along_x:  # the handrail
        b.box(t(x0), t(y0 - w / 2), t(LINK_TOP + 0.47), t(L), t(w), t(0.07), "marble", stage=0.61, tint=0.65)
    else:
        b.box(t(x0 - w / 2), t(y0), t(LINK_TOP + 0.47), t(w), t(L), t(0.07), "marble", stage=0.61, tint=0.65)


# --- the forecourt's furniture ---------------------------------------------------------------------------------

@makes("fire")
def lantern(b, x, y, z=0.11):
    """A lantern on a bronze post: a stone foot, the post, a cage of four bars under a cap, a gilt ball on top."""
    h = 2.6
    b.prop("lantern %.1f" % x, t(x - 0.2), t(y - 0.2), t(z), t(x + 0.2), t(y + 0.2), t(z + h + 0.32))
    b.cbox(t(x - 0.18), t(y - 0.18), t(z), t(0.36), t(0.36), t(0.36), t(0.03), "stone_cool", stage=0.85, tint=0.5)
    b.lathe(t(x), t(y), t(z + 0.36), [(t(0.07), 0), (t(0.05), t(0.15)), (t(0.04), t(h - 0.9)), (t(0.07), t(h - 0.85))],
            "bronze", sides=10 if b.detail else 6, stage=0.86, tint=0.45)
    zc = z + 0.36 + h - 0.85
    if b.detail:
        for k in range(4):
            a = math.pi / 4 + k * math.pi / 2
            b.log((t(x + 0.1 * math.cos(a)), t(y + 0.1 * math.sin(a)), t(zc)), (t(x + 0.12 * math.cos(a)), t(y + 0.12 * math.sin(a)),
                  t(zc + 0.4)), t(0.012), sides=5, stage=0.87)
        b.lathe(t(x), t(y), t(zc + 0.05), [(t(0.0), 0), (t(0.08), t(0.02)), (t(0.07), t(0.28)), (t(0.0), t(0.3))], "flame",
                sides=8, stage=0.9, tint=0.7)  # the lamp's glow inside
    else:
        b.box(t(x - 0.12), t(y - 0.12), t(zc), t(0.24), t(0.24), t(0.4), "bronze", stage=0.87)
    b.lathe(t(x), t(y), t(zc + 0.4), [(t(0.17), 0), (t(0.17), t(0.03)), (t(0.05), t(0.12)), (t(0.0), t(0.13))], "bronze",
            sides=12 if b.detail else 6, stage=0.88)
    K.blob(b, (x, y, zc + 0.66), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.13, "gilt_bronze",
           rings=8 if b.detail else 4, segs=12 if b.detail else 6, stage=0.9, tint=0.6)


@makes("cloth")
def mast(b, rng, k, mx, my, colour):
    """A mast on a stone foot with a gilt finial; its pennant in four segments flying west (groups 4k+1..4k+4 of the
    work loop, each hinged on the one before, as the watch post's). Returns the hinges."""
    b.prop("mast %d" % k, t(mx - 0.2), t(my - 0.2), t(0.11), t(mx + 0.2), t(my + 0.2), t(MAST_H + 0.25))
    b.cbox(t(mx - 0.18), t(my - 0.18), t(0.11), t(0.36), t(0.36), t(0.3), t(0.03), "stone_cool", stage=0.3, tint=0.45)
    joints = (0.41, 2.5, 4.6, MAST_H)
    for j in range(3):
        r0 = 0.05 - 0.006 * j  # a turned and painted pole (as round in the far view: its outline the same)
        b.lathe(t(mx), t(my), t(joints[j]), [(t(r0), 0), (t(r0 - 0.004), t(joints[j + 1] - joints[j])),
                                             (t(0.0), t(joints[j + 1] - joints[j]))], "painted_wood", sides=10, stage=0.5,
                tint=0.5 + 0.05 * j)
        if j and b.detail:
            b.lathe(t(mx), t(my), t(joints[j] - 0.06), [(t(0.056), 0), (t(0.056), t(0.12))], "bronze", sides=8, stage=0.55)
    K.blob(b, (mx, my, MAST_H + 0.12), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.1, "gilt_bronze",
           rings=6 if b.detail else 4, segs=10 if b.detail else 6, stage=0.9, tint=0.6)
    h0, n, seg = FLAG
    z0 = MAST_H - 0.1 - h0
    hinges = []
    for s in range(n):
        b.loop = 4 * k + s + 1 if b.detail else None
        xa = mx - 0.05 - s * seg
        ha = h0 * (1.0 - 0.55 * s / n)
        hb = h0 * (1.0 - 0.55 * (s + 1) / n)
        za = z0 + (h0 - ha) / 2
        hinges.append(xa)
        b.box(t(xa - seg), t(my - 0.006), t(za + (ha - hb) / 2), t(seg), t(0.012), t(hb), colour, stage=0.95,
              tint=0.45 + 0.05 * s)  # the same two boxes in the far view (its outline as the close one's)
        b.box(t(xa - seg * 0.5), t(my - 0.006), t(za), t(seg * 0.5), t(0.012), t(ha), colour, stage=0.95,
              tint=0.45 + 0.05 * s)
        if s == 0 and b.detail:  # a gilt band at the hoist
            b.box(t(xa - 0.06), t(my - 0.008), t(za), t(0.05), t(0.016), t(ha), "gilt_bronze", stage=0.96)
    b.loop = None
    return hinges


def _pot(b, x, y, z, r, h):
    """A big terracotta pot with a rolled lip and a band, earth in it."""
    b.lathe(t(x), t(y), t(z), [(t(r * 0.7), 0), (t(r * 0.9), t(h * 0.5)), (t(r), t(h * 0.86)), (t(r * 1.1), t(h * 0.9)),
                               (t(r * 1.1), t(h)), (t(r * 0.95), t(h)), (t(0.0), t(h * 0.96))], "roof_tile",
            sides=24 if b.detail else 8, stage=0.9, tint=0.5, smooth=2 if b.detail else 0)
    if b.detail:
        b.lathe(t(x), t(y), t(z + h * 0.62), [(t(r * 0.955), 0), (t(r * 0.975), t(0.02)), (t(r * 0.99), t(0.05)), (t(r * 0.97), t(0.07))],
                "red_paint", sides=24, stage=0.9, tint=0.4)  # a painted band
        b.lathe(t(x), t(y), t(z + h * 0.955), [(t(r * 0.95), 0), (t(0.0), t(0.015))], "soil", sides=16, stage=0.91, tint=0.5)


def cypress(b, rng, x, y, z=0.0, h=3.2, potted=False):
    """A cypress (owner 2026-12-03: "popraw drzewa"): a slim column of dark green tufts of scale-leaves rising in a
    spiral round a straight stem, fullest a quarter up, closing to a soft point, the lowest tufts lifted off the
    stem's foot; in a big terracotta pot on the platform. The far view: its outline in one turned body."""
    R = 0.38
    b.prop("cypress %.1f %.1f" % (x, y), t(x - R - 0.06), t(y - R - 0.06), t(z), t(x + R + 0.06), t(y + R + 0.06), t(z + h + 0.15))
    zz = z
    if potted:
        _pot(b, x, y, z, 0.3, 0.52)
        zz = z + 0.5
    hh = h - (zz - z)
    f0 = 0.1  # the foliage from here up (share of hh)

    def env(f):  # the crown's radius at share f of its height
        if f < f0:
            return 0.0
        q = (f - f0) / (1 - f0)
        return R * min(1.0, (q / 0.22) ** 0.6) * (1.0 - q) ** 0.75
    b.log((t(x), t(y), t(zz - 0.02)), (t(x), t(y), t(zz + hh * 0.5)), t(0.06), sides=8 if b.detail else 4, stage=0.96, tint=0.4)
    prof = [(env(k / 12) * 0.98, hh * k / 12) for k in range(13)]
    prof[0] = (0.0, hh * f0)
    prof = [(0.06, hh * f0 - 0.05)] + prof[1:]
    tint = rng.uniform(0.25, 0.4)
    if not b.detail:
        b.lathe(t(x), t(y), t(zz), [(t(r), t(v)) for r, v in prof] + [(t(0.0), t(hh))], "leaves", sides=10, stage=0.97, tint=tint)
        return
    b.lathe(t(x), t(y), t(zz), [(t(r * 0.78), t(v)) for r, v in prof] + [(t(0.0), t(hh * 0.98))], "leaves", sides=14, stage=0.97,
            tint=tint * 0.7)  # the dark core between the tufts
    g = random.Random("cypress %.2f %.2f" % (x, y))
    n = 34
    for k in range(n):
        f = f0 + 0.03 + (0.94 - f0) * k / (n - 1)
        r = env(f)
        a = 2.39996 * k + g.uniform(-0.3, 0.3)
        tr = max(0.07, 0.5 * r + 0.05)
        cx, cy = x + 0.55 * r * math.cos(a), y + 0.55 * r * math.sin(a)
        cz = zz + hh * f
        ph = g.uniform(0, 6)
        K.blob(b, (cx, cy, cz), (math.cos(a), math.sin(a), 0.0), (0.0, 0.0, 1.0), (-math.sin(a), math.cos(a), 0.0),
               lambda u, v, w, tr=tr, ph=ph: tr / math.sqrt(u * u * 1.4 + (v / 1.7) ** 2 + w * w) *
               (1.0 + 0.12 * math.sin(6 * u + ph) * math.cos(5 * v + ph)), "leaves", rings=7, segs=9, stage=0.97,
               tint=tint + g.uniform(-0.05, 0.2))


def bay(b, rng, x, y, z=0.0, h=1.9, name="bay"):
    """A bay laurel clipped to a ball on a straight stem, in a terracotta pot (by the great door): the stem with
    its bark, the crown of glossy leaf tufts round a dark core. The far view: the ball and the stem."""
    R = 0.36
    b.prop(name, t(x - R - 0.05), t(y - R - 0.05), t(z), t(x + R + 0.05), t(y + R + 0.05), t(z + h + 0.05))
    _pot(b, x, y, z, 0.24, 0.42)
    cz = z + h - R
    b.log((t(x), t(y), t(z + 0.38)), (t(x), t(y), t(cz)), t(0.035), sides=8 if b.detail else 4, stage=0.96, tint=0.45)
    tint = rng.uniform(0.35, 0.5)
    K.blob(b, (x, y, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: R * (0.82 if b.detail else 0.97), "leaves",
           rings=8 if b.detail else 5, segs=12 if b.detail else 7, stage=0.97, tint=tint * 0.7)
    if not b.detail:
        return
    g = random.Random("%s %.2f" % (name, x))
    for k in range(26):  # the tufts over the ball (a Fibonacci sphere)
        v = 1 - 2 * (k + 0.5) / 26
        rr = math.sqrt(1 - v * v)
        a = 2.39996 * k
        p = (x + 0.62 * R * rr * math.cos(a), y + 0.62 * R * rr * math.sin(a), cz + 0.62 * R * v)
        ph = g.uniform(0, 6)
        K.blob(b, p, (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v_, w, ph=ph: 0.13 * (1.0 + 0.15 * math.sin(5 * u + ph) * math.cos(4 * w + ph)),
               "leaves", rings=6, segs=8, stage=0.97, tint=tint + g.uniform(-0.05, 0.2))


@makes("plant", "soil")
def garden(b, rng):
    """Potted cypresses on the platform in front of the pavilions, bay laurels clipped to balls in pots either
    side of the great door."""
    for px in PAVS:
        cypress(b, rng, px + PAV_W / 2, 7.75, z=BASE, h=3.0, potted=True)
    for x in (HALL[0] + 1.0, HALL[0] + HALL[2] - 1.0):
        bay(b, rng, x, HALL[1] + HALL[3] + 0.5, z=BASE, name="laurel %.1f" % x)


# --- the stories -----------------------------------------------------------------------------------------------

def _grip():
    """The founder's right fist and the wreath's frame (statue's local metres): the fist's middle, the wreath's
    face (towards the city, a little to its right), its up and its side."""
    import bo_hermes as HE
    H = (0.35, 0.29, 1.865)
    nL = HE._norm((0.3, 1.0, 0.12))
    uL = HE._norm(HE._sub((0.0, 0.0, 1.0), tuple(nL[i] * nL[2] for i in range(3))))
    sL = HE._cross(uL, nL)
    return H, nL, uL, sL


WREATH_GRIP = _grip()


def _ss(v, a, b_):
    u = min(1.0, max(0.0, (v - a) / (b_ - a)))
    return u * u * (3 - 2 * u)


def _ridge(az, el, pts, h0, h1, w0, w1):
    """A ridge (or with h < 0 a groove) along a polyline of (az, el) points (degrees): its height and its width
    (one sigma) changing from the first point to the last, a gaussian across it, its ends rounded."""
    best = None
    total = sum(math.dist(a, b_) for a, b_ in zip(pts, pts[1:])) or 1.0
    run = 0.0
    for (a0, e0), (a1, e1) in zip(pts, pts[1:]):
        la, le = a1 - a0, e1 - e0
        L2 = la * la + le * le or 1e-9
        q = max(0.0, min(1.0, ((az - a0) * la + (el - e0) * le) / L2))
        d = math.hypot(az - a0 - q * la, el - e0 - q * le)
        f = (run + q * math.sqrt(L2)) / total
        if best is None or d < best[0]:
            best = (d, f)
        run += math.sqrt(L2)
    d, f = best
    w = w0 + (w1 - w0) * f
    return (h0 + (h1 - h0) * f) * math.exp(-0.5 * (d / w) ** 2)


def _bump(az, el, a0, e0, h, sa, se):
    return h * math.exp(-0.5 * (((az - a0) / sa) ** 2 + ((el - e0) / se) ** 2))


def _locks(az, el, da_step, de_step, sa, se, phase=0.0):
    """Locks of hair or beard (0..1): rows of soft round bumps, each row shifted half a lock and every lock moved
    a little from its place (a fixed hash: no two alike, the rows not ruled), each longer below its middle (it
    hangs to its tip); measured across the surface (the azimuth shrunk by the cosine of the elevation, so the
    locks keep their size up to the crown); blended softly (a soft maximum) so a shallow crease shows between."""
    w = az * max(0.25, math.cos(math.radians(el)))
    i0 = math.floor(el / de_step)
    acc = 0.0
    for i in (i0 - 1, i0, i0 + 1, i0 + 2):
        off = (0.5 * da_step if i % 2 else 0.0) + phase
        j0 = math.floor((w - off) / da_step)
        for jj in (j0 - 1, j0, j0 + 1, j0 + 2):
            hsh = math.sin(i * 12.9898 + jj * 78.233) * 43758.5453
            hsh -= math.floor(hsh)
            a0 = jj * da_step + off + (hsh - 0.5) * 0.45 * da_step
            e0 = i * de_step + (math.modf(hsh * 7.31)[0] - 0.5) * 0.35 * de_step
            de = el - e0
            sev = se * (1.3 if de < 0 else 0.8)
            acc += math.exp(8.0 * math.exp(-0.5 * (((w - a0) / sa) ** 2 + (de / sev) ** 2)))
    return max(0.0, min(1.0, math.log(acc) / 8.0))


def founder_head(x, y, z, s):
    """The founder's head (owner 2026-12-03: "popraw jeszcze twarz i brodę"), its own, as the bronzes of bearded
    gods and statesmen of the 5th century BC are made (pattern: public-domain bronzes, the god from Artemision,
    the Riace warriors): the skull as bo_hermes.head_radius's; the face's forms drawn along their curves (a flat
    bar across the face read as a band): the brows arching over each eye and meeting over the nose's root, the eyes
    in oval sockets with their lids, the straight nose narrow at its root and broad at its wings, cheekbones, the
    temples sunk, the lips; a man of years: two lines on the forehead, the brow knitted, the bags under the eyes.
    The beard in rows of hanging locks from the cheekbones and the sideburns round the jaw, fuller and longer under
    the chin, the lips left bare; the moustache from under the nose sweeping down past the mouth into the beard;
    the hair in rows of locks, bound with a fillet (tainia) round the head. Direction (x right, y up, z the
    face's), metres."""
    az = math.degrees(math.atan2(x, z))
    el = math.degrees(math.asin(max(-1.0, min(1.0, y))))
    across, fwd = (0.072, 0.094) if z >= 0 else (0.074, 0.1)
    up = 0.105 if y >= 0 else 0.096
    if y < -0.2:
        across *= 1.0 - 0.34 * min(1.0, (-y - 0.2) / 0.7)
        fwd *= 1.0 - 0.1 * min(1.0, (-y - 0.2) / 0.7) * (1.0 if z < 0 else 0.0)
    pw = 2.0 if z < 0 else 2.6
    r = 1.0 / ((abs(x / across) ** pw + abs(z / fwd) ** pw) ** (2.0 / pw) + (y / up) ** 2) ** 0.5
    A_ = abs(az)
    if A_ < 110:
        sd = 1.0 if az >= 0 else -1.0
        a = A_  # the face is symmetric: its features drawn for one side
        f = 0.0
        f += _bump(a, el, 0, 20, 0.004, 22, 9)  # the forehead's round
        f += _ridge(a, el, [(0, 9.5), (8, 11.5), (18, 12.5), (28, 9.5), (34, 5)], 0.0075, 0.004, 2.2, 3.0)  # the brow
        f += _ridge(a, el, [(0, 18.5), (10, 19), (20, 18)], -0.0014, -0.0008, 1.1, 1.0)  # the forehead's lines
        f += _ridge(a, el, [(0, 22.5), (9, 23), (17, 22)], -0.0012, -0.0006, 1.1, 1.0)
        f += _bump(a, el, 17, 3.5, -0.015, 7.5, 5.2)  # the eye socket, oval
        f += _bump(a, el, 17, 2.5, 0.0085, 4.6, 3.0)  # the eyeball
        f += _ridge(a, el, [(10, 2.5), (14, 5.2), (19, 5.8), (24, 3.5)], 0.0028, 0.002, 1.2, 1.1)  # the upper lid
        f += _ridge(a, el, [(11, 1), (17, -0.6), (23, 1.2)], 0.0022, 0.0018, 1.0, 1.0)  # the lower lid
        f += _bump(a, el, 17, -4.5, 0.002, 5, 1.8)  # the bag under the eye
        # The Greek nose (owner 2026-12-03: "popraw jeszcze nos na bardziej grecki"): one straight line from the
        # forehead to the tip, no dip at its root; the ridge narrow and straight, the tip fine, the wings small.
        f += _ridge(a, el, [(0, 17), (0, 8), (0, -2), (0, -12.5)], 0.0, 0.0215, 2.6, 3.0)  # the ridge from the brow
        f += _bump(a, el, 0, 6, 0.0035, 3.0, 4.0)  # the root filled: the line runs on from the brow
        f += _bump(a, el, 0, -13.5, 0.0025, 2.6, 2.0)  # its tip, fine
        f += _bump(a, el, 4.8, -14.5, 0.0055, 2.4, 2.2)  # its wings, small
        f += _bump(a, el, 3.2, -17.0, -0.004, 1.5, 1.2)  # the nostril
        f += _bump(a, el, 0, -18.5, -0.005, 6, 1.6)  # under the nose
        f += _ridge(a, el, [(7, -12), (11, -18), (14, -25)], -0.0022, -0.0015, 1.6, 1.8)  # the fold from the nose
        f += _bump(a, el, 32, -6, 0.0075, 9, 6)  # the cheekbone
        f += _bump(a, el, 30, -20, -0.004, 10, 7)  # the cheek falling in
        f += _bump(a, el, 46, 9, -0.004, 8, 8)  # the temple
        f += _ridge(a, el, [(0, -24), (5, -23.5), (10, -25.5)], 0.0045, 0.002, 1.8, 1.4)  # the upper lip
        f += _ridge(a, el, [(0, -27), (10, -26.8)], -0.003, -0.002, 0.8, 0.8)  # the lips' parting, closed
        f += _ridge(a, el, [(0, -29.5), (8, -28.8)], 0.0055, 0.003, 2.2, 1.8)  # the lower lip, full
        f += _bump(a, el, 11.5, -27, -0.004, 2.4, 2.4)  # the mouth's corner
        f += _bump(a, el, 0, -41, 0.008, 8, 4.5)  # the chin
        f += _bump(a, el, 44, -36, 0.006, 6, 5)  # the jaw's angle
        r += f
        # The beard: from under the cheekbones, the sideburns up to the hair, round the jaw and under the chin.
        top_el = -13.0 + 22.0 * _ss(a, 55.0, 85.0)
        beard = _ss(top_el - el, 0.0, 9.0) * _ss(-a, -105.0, -85.0)
        deep = _ss(top_el - el, 0.0, 22.0)  # thin at its edge, full further in
        lips = math.exp(-0.5 * ((a / 9.5) ** 2 + ((el + 28.0) / 3.4) ** 2))
        if beard > 0.0:
            under = _ss(-el, 34.0, 68.0) * _ss(-a, -60.0, -15.0)
            lk = _locks(az, el, 10.0, 8.5, 4.4, 3.9)
            r += beard * (1.0 - 0.9 * lips) * (0.003 + 0.006 * deep + 0.009 * lk * (0.4 + 0.6 * deep) + 0.03 * under)
        r += 0.009 * lips * _ss(top_el - el, 0.0, 9.0)  # the lips brought forward to the beard's face: no hollow
        r += _ridge(a, el, [(1.5, -20.3), (7, -21.2), (12, -24), (15, -29)], 0.0085, 0.006, 1.9, 1.6)  # the moustache
    # The hair: locks over the crown, the back and the sides above the ears, its edge blended; the fillet round it.
    front = _ss(el, 22.0, 34.0)
    side = _ss(A_, 36.0, 48.0) * _ss(el, -12.0, -4.0)
    back = _ss(A_, 95.0, 110.0) * _ss(el, -38.0, -28.0)
    hair = max(front, side, back)
    if hair > 0.0:
        lk = _locks(az, el, 14.0, 11.0, 6.2, 5.2, phase=2.0)
        r += hair * (0.007 + 0.011 * lk)
    band = 40.0 - 18.0 * _ss(A_, 30.0, 150.0)  # the fillet: over the forehead's hair, lower round the back
    r += 0.007 * math.exp(-0.5 * ((el - band) / 1.8) ** 2) * hair
    return r * s * 1.06


def head_mesh(b, c, u, v, w, rfn, part, tint):
    """A head as K.blob's, sampled finer over the face: 80 columns across its front 120 degrees and 48 round the
    back, 60 rows from the hairline to under the chin and fewer over the crown and under the jaw (a face's forms
    are a few degrees wide: a coarse even net blurs them into bands)."""
    azs = [-60.0 + 120.0 * k / 80 for k in range(80)] + [60.0 + 240.0 * k / 48 for k in range(48)]
    els = [90.0 - 55.0 * k / 18 for k in range(1, 18)] + [35.0 - 85.0 * k / 60 for k in range(60)] + \
        [-50.0 - 40.0 * k / 10 for k in range(10)]

    def p(az, el):
        ca, ce = math.radians(az), math.radians(el)
        x, y, z = math.cos(ce) * math.sin(ca), math.sin(ce), math.cos(ce) * math.cos(ca)
        r = rfn(x, y, z)
        return tuple(c[k] + (u[k] * x + v[k] * y + w[k] * z) * r for k in range(3))
    top = K._v(b, K._tiles, p(0.0, 90.0))
    bottom = K._v(b, K._tiles, p(0.0, -90.0))
    rows = [[K._v(b, K._tiles, p(a_, e_)) for a_ in azs] for e_ in els]
    n = len(azs)
    faces = []
    for j in range(n):
        k = (j + 1) % n  # the columns run toward the figure's left (+az): the faces wound outward
        faces.append(b.bm.faces.new((top, rows[0][j], rows[0][k])))
        faces.append(b.bm.faces.new((bottom, rows[-1][k], rows[-1][j])))
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(n):
            k = (j + 1) % n
            faces.append(b.bm.faces.new((r0[j], r1[j], r1[k], r0[k])))
    b._tag(faces, part, 0.9, False, False, A.STILL, (0, 0), tint)
    b.smooth.update(faces)
    return faces


def statue(b, x, y, z, height=1.95, yaw=0.35):
    """The founder in bronze (owner 2026-12-03: "popraw pomnik"), modelled as bo_hermes.py models Hermes, mass by
    mass in clay melted into one surface: a bearded man of mature years standing in a long chiton with a mantle
    (himation) wound round him, its roll drawn across the body from the right hip over the left shoulder, its end
    hanging from the left forearm; the weight on the right leg, the left knee pressing through the cloth, the left
    foot forward under the hem; the left hand holding a scroll at the waist, the right arm raised forward holding
    out a gilt laurel wreath to the city; the head with its curls and beard turned a little up. The far view:
    plain masses (figure)."""
    if not b.detail:
        figure(b, x, y, z, None, height)
        return
    import bo_hermes as HE
    s = height / 1.75
    fr = HE.Frame(x, y, z, s, yaw)
    c = HE.Clay(fr)
    # The robe from the hem to the hips (owner 2026-12-03: "popraw jeszcze dolne szaty na równomierne opadające"):
    # a body as deep as a man's, straight to the hem and widening a little over the feet; the cloth falling in
    # even vertical folds all round it from under the mantle's roll to the hem, as the charioteer's chiton at
    # Delphi falls (pattern: public-domain bronze of the 5th c. BC), each a rounded ridge of the same size, the
    # same distance apart, straight, a little fuller at the hem where the cloth lies on the ground.
    for u, sx, sy in ((0.05, 0.2, 0.17), (0.3, 0.185, 0.16), (0.55, 0.18, 0.155), (0.8, 0.185, 0.155), (0.97, 0.195, 0.16)):
        c.ell((0.0, 0.0, u), sx, sy, 0.16)
    n_f = 22
    for k in range(n_f):
        a = 2 * math.pi * (k + 0.5) / n_f
        sa, ca = math.sin(a), math.cos(a)
        top_u = 0.86 if ca > -0.3 else 0.92  # under the roll in front, under the mantle's edge at the back

        def at(u, sa=sa, ca=ca):
            r = 1.0 + 0.06 * max(0.0, (0.3 - u) / 0.3)  # fuller at the hem
            return (0.172 * r * sa, 0.146 * r * ca, u)
        us = [top_u - (top_u - 0.05) * q / 6 for q in range(7)]
        for u0, u1 in zip(us, us[1:]):
            c.cap(at(u0), at(u1), 0.021)
    c.ball((-0.08, 0.09, 0.52), 0.06)  # the left knee, only just pressing through the folds
    for side, fwd in ((-1, 0.15), (1, 0.07)):  # the feet under the hem, in sandals, the toes rounded
        c.ell((side * 0.09, fwd, 0.035), 0.045, 0.11, 0.033, ax=(1, 0, 0), ay=(0, 1, 0))
        c.ell((side * 0.09, fwd + 0.07, 0.03), 0.04, 0.04, 0.025)
    # The body (owner 2026-12-03: "popraw ramiona i mięśnie rąk oraz klatki piersiowej"): the mantle wound round
    # the hips and over the left shoulder, the chest and the right arm bare, as the mature gods and the healer are
    # carved (pattern: public-domain marbles of the Asklepios and Zeus types); the anatomy as bo_hermes.body's,
    # a man of mature years: broad pectorals with their lower edge clear, the breastbone's groove between them,
    # the belly's blocks soft, the obliques over the hip, the ribcage's side, collarbones, neck muscles, trapezius.
    c.ell((0.0, 0.0, 1.0), 0.205, 0.16, 0.14)  # the hips in the mantle
    c.ell((0.0, 0.0, 1.14), 0.16, 0.115, 0.12)  # the belly
    c.ell((0.0, 0.0, 1.3), 0.17, 0.12, 0.16)  # the ribcage
    c.ell((0.0, 0.025, 1.41), 0.15, 0.075, 0.07)  # the upper chest under the collarbones
    for sd in (-1, 1):
        c.ell((sd * 0.08, 0.088, 1.355), 0.095, 0.044, 0.064, ax=(1, 0, -0.18 * sd))  # the pectorals, broad and flat
        c.cap((sd * 0.03, 0.105, 1.3), (sd * 0.13, 0.09, 1.31), 0.022)  # their lower edge, crisp
        c.ell((sd * 0.15, -0.01, 1.27), 0.04, 0.08, 0.12)  # the lats, the ribcage's side
        c.ell((sd * 0.08, -0.095, 1.36), 0.06, 0.03, 0.08, ax=(1, 0, 0.3 * sd))  # the shoulder blades
        c.cap((0.0, -0.03, 1.55), (sd * 0.19, -0.02, 1.46), 0.05)  # the trapezius, heavy
        c.cap((sd * 0.018, 0.075, 1.45), (sd * 0.17, 0.03, 1.47), 0.011)  # the collarbone
        c.cap((sd * 0.045, -0.005, 1.6), (sd * 0.02, 0.06, 1.475), 0.022)  # the sterno-mastoid
        c.ball((sd * 0.205, 0.0, 1.41), 0.07)  # the shoulder's round under the deltoid
    for uu in (1.08, 1.15, 1.22):  # the rectus in its blocks, soft (a man of years)
        for sd in (-1, 1):
            c.ell((sd * 0.038, 0.08, uu), 0.036, 0.022, 0.034)
    c.ell((0.14, 0.04, 1.1), 0.04, 0.075, 0.08)  # the oblique over the right hip
    for k in range(3):  # the serratus's fingers on the right side of the ribs, under the raised arm
        c.ell((0.15, 0.05, 1.31 - 0.045 * k), 0.018, 0.026, 0.015, ax=(0.3, 1, -0.4))
    c.cap((0.0, -0.125, 1.05), (0.0, -0.12, 1.42), 0.014, neg=True)  # the groove of the spine
    # The toga's sash (balteus): a broad flat band of folded cloth across the body from the right hip over the left
    # shoulder and down the back, its two edges standing out as rolled hems; the cloth over it pulled out in
    # a pouch at the chest (the umbo).
    sash = [(0.205, 0.07, 0.85), (0.14, 0.17, 0.98), (0.03, 0.2, 1.12), (-0.08, 0.185, 1.26), (-0.16, 0.12, 1.39),
            (-0.2, 0.0, 1.49), (-0.17, -0.12, 1.45), (-0.12, -0.17, 1.2)]

    def outward(p_):
        d = HE._norm((p_[0], p_[1] + 0.02, 0.25 if p_[2] > 1.4 else 0.0))
        return d
    fine = []  # the band's line through its points, smooth (Catmull-Rom), 5 steps a span: no scallops at its edges
    for i_ in range(len(sash) - 1):
        p0_, p1_, p2_, p3_ = sash[max(0, i_ - 1)], sash[i_], sash[i_ + 1], sash[min(len(sash) - 1, i_ + 2)]
        for k in range(5):
            q = k / 5
            fine.append(tuple(0.5 * (2 * p1_[j] + (-p0_[j] + p2_[j]) * q + (2 * p0_[j] - 5 * p1_[j] + 4 * p2_[j] - p3_[j]) * q * q
                                     + (-p0_[j] + 3 * p1_[j] - 3 * p2_[j] + p3_[j]) * q ** 3) for j in range(3)))
    fine.append(sash[-1])
    for a_, b_ in zip(fine, fine[1:]):
        along = HE._norm(HE._sub(b_, a_))
        out = outward(HE._lerp(a_, b_, 0.5))
        cross = HE._norm(HE._cross(along, out))
        half = HE._len(HE._sub(b_, a_)) / 2 + 0.012
        c.ell(HE._lerp(a_, b_, 0.5), half, 0.026, 0.055, ax=along, ay=out)
        for e in (-1, 1):  # its edges: a rolled hem (a groove beside it punched holes where it met the folds)
            c.cap(HE._add(a_, cross, e * 0.052), HE._add(b_, cross, e * 0.052), 0.012)
    c.ell((0.06, 0.2, 1.05), 0.07, 0.04, 0.06)  # the umbo pulled out over the sash
    c.cap((-0.21, -0.03, 0.98), (0.21, -0.03, 0.86), 0.055)  # the mantle's edge round the hips at the back
    # The mantle's cloth under its roll: folds over the left of the belly, fanning to the right hip.
    c.ell((-0.07, 0.03, 1.12), 0.13, 0.13, 0.1)  # the mantle over the left of the belly, under the roll
    for k in range(4):
        c.cap((-0.13 + 0.03 * k, 0.15, 1.17 - 0.045 * k), (0.12 + 0.02 * k, 0.155, 0.9 - 0.02 * k), 0.011)
    # The arms (owner 2026-12-03: "popraw ramiona i mięśnie rąk"), as bo_hermes.body's: the deltoid in three heads
    # round the shoulder, biceps in front and triceps behind, the elbow's knob, the forearm swelling below the
    # elbow and slimming to the wrist. The left upper arm wrapped in the mantle from the shoulder, its forearm
    # bare, the hand at the waist round the scroll; the cloth from the forearm hanging in a heavy fall to the knee.
    shL, elL, wrL = (-0.21, 0.0, 1.42), (-0.26, 0.03, 1.13), (-0.12, 0.2, 1.07)
    shR, elR, wrR = (0.21, 0.0, 1.43), (0.31, 0.14, 1.59), (0.34, 0.27, 1.81)
    for sh, el, wr in ((shL, elL, wrL), (shR, elR, wrR)):
        sd = 1 if sh[0] > 0 else -1
        up = HE._norm(HE._sub(el, sh))
        fa = HE._norm(HE._sub(wr, el))
        # the side the forearm folds to: the biceps's
        bend = HE._norm(HE._sub(fa, tuple(up[i_] * sum(fa[j_] * up[j_] for j_ in range(3)) for i_ in range(3))))
        side = HE._norm(HE._cross(up, bend))
        for off in (tuple(0.03 * v for v in bend), (sd * 0.028, 0.0, 0.0), tuple(-0.03 * v for v in bend)):  # the
            # deltoid's front, side and back heads
            c.ell(HE._add(HE._add(sh, up, 0.05), off), 0.048, 0.046, 0.08, ax=side, ay=bend)
        HE._limb(c, sh, el, 0.054, 0.04)
        HE._muscle(c, sh, el, 0.55, tuple(0.024 * v for v in bend), 0.04, 0.038, 0.11, side=side)  # the biceps
        HE._muscle(c, sh, el, 0.42, tuple(-0.028 * v for v in bend), 0.042, 0.038, 0.13, side=side)  # the triceps
        c.ball(el, 0.031)
        c.ball(HE._add(el, bend, -0.022), 0.018)  # the elbow's knob
        HE._limb(c, el, wr, 0.045, 0.028)
        HE._muscle(c, el, wr, 0.22, tuple(0.012 * v for v in side), 0.048, 0.04, 0.09, side=side)  # the forearm's belly, thick by the elbow
        HE._muscle(c, el, wr, 0.3, tuple(-0.011 * v for v in side), 0.033, 0.03, 0.08, side=side)  # the inner forearm
    HE._limb(c, (-0.2, 0.0, 1.45), HE._lerp(shL, elL, 0.85), 0.078, 0.066)  # the mantle round the left upper arm
    for k in range(3):  # its folds hanging from the shoulder over the arm
        c.cap((-0.17 - 0.03 * k, 0.05 - 0.04 * k, 1.47), (-0.27 - 0.01 * k, 0.04 - 0.04 * k, 1.17), 0.016)
    c.ell((-0.27, 0.08, 0.86), 0.075, 0.06, 0.24)  # the fall of cloth from the forearm
    for k in range(3):
        c.cap((-0.29 + 0.03 * k, 0.1 + 0.02 * k, 1.06), (-0.31 + 0.035 * k, 0.11 + 0.02 * k, 0.62), 0.024)
    c.ell((-0.1, 0.225, 1.06), 0.032, 0.03, 0.042)  # the left hand closed round the scroll
    for k in range(3):  # its fingers over the scroll
        c.cap((-0.085, 0.245, 1.085 - 0.022 * k), (-0.06, 0.25, 1.08 - 0.022 * k), 0.011)
    # The hand closed round the wreath's lower edge (owner 2026-12-03: "niech chwyta ten dysk bo na razie
    # lewituje"): the fist, four fingers wrapped over the ring from behind, the thumb round it from the front.
    H, nL, uL, sL = WREATH_GRIP
    c.ell(HE._add(H, nL, -0.012), 0.04, 0.034, 0.046, ax=sL, ay=nL)
    for o in (-0.024, -0.008, 0.008, 0.024):
        k1 = HE._add(HE._add(HE._add(H, nL, -0.022), uL, 0.016), sL, o)
        k2 = HE._add(HE._add(HE._add(H, nL, 0.018), uL, 0.018), sL, o)
        k3 = HE._add(HE._add(HE._add(H, nL, 0.024), uL, -0.012), sL, o)
        c.cap(k1, k2, 0.0115)
        c.cap(k2, k3, 0.0105)
    c.cap(HE._add(HE._add(H, sL, -0.035), nL, 0.0), HE._add(HE._add(HE._add(H, sL, -0.02), nL, 0.022), uL, 0.008), 0.012)
    # The neck (the beard is the head's: founder_head).
    c.cap((0.0, -0.01, 1.46), (0.0, 0.015, 1.61), 0.068)
    c.surface(b, "bronze", 0.42, resolution=0.012, target_tris=16000)
    face = fr.vec(HE._norm((0.08, 0.95, 0.18)))
    hf = HE.HeadFrame(fr, fr((0.0, 0.025, 1.685)), face, (0.0, 0.0, 1.0))  # the head a tenth over life against the
    # broad mantled body, as the sculptors made it
    head_mesh(b, hf(0.0, 0.0, 0.0), hf.ra, hf.ua, hf.fa, lambda u_, v_, w_: founder_head(u_, v_, w_, s * 1.1), "bronze", 0.42)
    # The scroll in the left hand, the wreath held up in the right: a ring of gilt laurel leaves round a twig.
    p0, p1 = fr((-0.17, 0.235, 1.035)), fr((-0.0, 0.245, 1.055))  # the scroll: a roll with its two rolled ends
    L = math.dist(p0, p1)
    K.revolve(b, p0, HE._norm(tuple(p1[i_] - p0[i_] for i_ in range(3))),
              [(0.034 * s, 0.0), (0.036 * s, 0.006), (0.03 * s, 0.012), (0.03 * s, L - 0.012), (0.036 * s, L - 0.006),
               (0.034 * s, L), (0.0, L)], "bronze", sides=16, stage=0.93, tint=0.55)
    H, nL, uL, sL = WREATH_GRIP  # the wreath upright, facing the city, its lower edge through the fist
    R = 0.1
    cL = HE._add(H, uL, R)
    ax = HE._norm(fr.vec(nL))
    ring_l = [HE._add(HE._add(cL, sL, R * math.cos(a)), uL, R * math.sin(a)) for a in [2 * math.pi * k / 24 for k in range(25)]]
    ring = [fr(p_) for p_ in ring_l]
    b.tube_path(_T(ring), t(0.008 * s), "gilt_bronze", sides=5, stage=0.94, caps=False)
    sideax, upax = HE._norm(fr.vec(sL)), HE._norm(fr.vec(uL))
    for k in range(24):
        a = 2 * math.pi * k / 24
        if abs(((a + math.pi / 2 + math.pi) % (2 * math.pi)) - math.pi) < 0.55:
            continue  # the fist holds it there: no leaves
        p0 = ring[k]
        rad = tuple(math.cos(a) * sideax[i] + math.sin(a) * upax[i] for i in range(3))
        tan = tuple(-math.sin(a) * sideax[i] + math.cos(a) * upax[i] for i in range(3))
        for e in (-1, 1):
            d = tuple(0.8 * tan[i] + e * 0.6 * rad[i] for i in range(3))
            tip = tuple(p0[i] + 0.045 * s * d[i] for i in range(3))
            mid = tuple(p0[i] + 0.022 * s * d[i] for i in range(3))
            wing = tuple(0.012 * s * (e * tan[i] - 0.6 * rad[i]) for i in range(3))
            K.plate(b, [p0, tuple(mid[i] + wing[i] for i in range(3)), tip, tuple(mid[i] - wing[i] for i in range(3))], ax, 0.004,
                    "gilt_bronze", stage=0.95, tint=0.55)


def figure(b, x, y, z, rng, height=1.95, stage=0.95):
    """A bronze figure in a long robe: the robe's folds round the legs, the himation over the left shoulder, the
    head with its hair bound, the right arm raised holding out a gilt laurel wreath, the left holding a scroll."""
    s = height / 1.95
    def sh(a):
        return 1.0 - 0.04 * abs(math.sin(9 * a))  # the folds
    b.lathe(t(x), t(y), t(z), [(t(0.27 * s), 0), (t(0.24 * s), t(0.3 * s)), (t(0.2 * s), t(0.9 * s)), (t(0.18 * s), t(1.05 * s)),
                               (t(0.22 * s), t(1.35 * s)), (t(0.24 * s), t(1.48 * s)), (t(0.1 * s), t(1.56 * s)),
                               (t(0.06 * s), t(1.62 * s))], "bronze", sides=24 if b.detail else 8, stage=stage, tint=0.42,
            shape=sh if b.detail else None)
    K.blob(b, (x, y, z + 1.74 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.12 * s, "bronze",
           rings=10 if b.detail else 4, segs=12 if b.detail else 6, stage=stage, tint=0.45)
    arm_r = 0.045 * s
    shoulder = (x + 0.22 * s, y, z + 1.45 * s)
    elbow = (x + 0.36 * s, y + 0.1 * s, z + 1.62 * s)
    hand = (x + 0.42 * s, y + 0.2 * s, z + 1.9 * s)
    b.tube_path(_T([shoulder, elbow, hand]), t(arm_r), "bronze", sides=8 if b.detail else 4, stage=stage)
    b.tube_path(_T([(x - 0.22 * s, y, z + 1.45 * s), (x - 0.28 * s, y + 0.06 * s, z + 1.18 * s),
                    (x - 0.2 * s, y + 0.18 * s, z + 1.02 * s)]), t(arm_r), "bronze", sides=8 if b.detail else 4, stage=stage)
    b.log((t(x - 0.26 * s), t(y + 0.2 * s), t(z + 0.98 * s)), (t(x - 0.12 * s), t(y + 0.22 * s), t(z + 1.0 * s)), t(0.035 * s),
          sides=8 if b.detail else 4, stage=stage + 0.01, tint=0.6)  # the scroll
    if b.detail:
        pts = [(hand[0] + 0.1 * s * math.cos(2 * math.pi * i / 16), hand[1] + 0.02, hand[2] + 0.08 * s + 0.1 * s * math.sin(2 * math.pi * i / 16))
               for i in range(17)]
        b.tube_path(_T(pts), t(0.016), "gilt_bronze", sides=6, stage=stage + 0.02, caps=False)  # the wreath held up
        b.tube_path(_T([(x + 0.2 * s, y - 0.12 * s, z + 1.5 * s), (x - 0.05 * s, y + 0.2 * s, z + 1.1 * s),
                        (x - 0.24 * s, y + 0.16 * s, z + 0.6 * s)]), t(0.05 * s), "bronze", sides=6, stage=stage + 0.01, tint=0.5)
        # the himation's fold over the chest and down the left side


@makes("plant")
@D.finishing
def story(b, rng, name, field):
    """The south-east of the forecourt (x 13.6-15.6, y 10.4-11.6), and for two stories the hall's pediment."""
    sx, sy = STORY
    if name == "founder":  # a bronze statue of the founder on a marble pedestal, a stele with his name beside it
        if field is not None:
            founding_pediment(b, field)
        b.prop("founder", t(sx - 0.62), t(sy - 0.62), t(0.11), t(sx + 0.62), t(sy + 0.62), t(3.8))
        b.cbox(t(sx - 0.5), t(sy - 0.5), t(0.11), t(1.0), t(1.0), t(0.2), t(0.02), "marble", stage=0.9, tint=0.55)
        b.cbox(t(sx - 0.4), t(sy - 0.4), t(0.31), t(0.8), t(0.8), t(0.85), t(0.02), "marble", stage=0.9, tint=0.65)
        b.cbox(t(sx - 0.47), t(sy - 0.47), t(1.16), t(0.94), t(0.94), t(0.1), t(0.02), "marble", stage=0.9, tint=0.6)
        statue(b, sx, sy, 1.26)
        if b.detail:
            W.inscription(b, sx - 0.35, sx + 0.35, sy + 0.4, 0.95, ["ΚΛΕΟΜΕΝΗΣ"], height=0.07, stroke=0.006)
        b.prop("stele", t(sx - 1.35), t(sy + 0.05), t(0.11), t(sx - 0.75), t(sy + 0.35), t(1.65))
        b.cbox(t(sx - 1.32), t(sy + 0.08), t(0.11), t(0.54), t(0.24), t(0.18), t(0.02), "marble", stage=0.9, tint=0.5)
        b.cbox(t(sx - 1.25), t(sy + 0.12), t(0.29), t(0.4), t(0.14), t(1.2), t(0.01), "marble", stage=0.9, tint=0.7)
        if b.detail:
            fan(b, [(sx - 1.05, sy + 0.26, 1.49), (sx - 1.25, sy + 0.26, 1.49), (sx - 1.05, sy + 0.26, 1.62), (sx - 0.85, sy + 0.26, 1.49)],
                "marble", stage=0.9)  # its pediment, face
            K.plate(b, [(sx - 1.27, sy + 0.19, 1.49), (sx - 1.05, sy + 0.19, 1.62), (sx - 0.83, sy + 0.19, 1.49)], (0, 1, 0), 0.14,
                    "marble", stage=0.9, tint=0.7)
            W.inscription(b, sx - 1.22, sx - 0.88, sy + 0.26, 1.32, ["ΚΛΕΟΜΕΝΗΣ", "ΤΗΣ", "ΠΟΛΕΩΣ"], height=0.04, stroke=0.004)
    elif name == "city":  # the city's emblem in the pediment, a tall standard with it in the forecourt
        if field is not None:
            fx = HALL[0] + HALL[2] / 2
            fz = HALL_TOP + 0.85
            sun(b, fx, PORCH_Y + 0.02, fz, 0.5)
        b.prop("standard", t(sx - 0.35), t(sy - 0.25), t(0.11), t(sx + 0.35), t(sy + 0.25), t(4.6))
        b.cbox(t(sx - 0.22), t(sy - 0.22), t(0.11), t(0.44), t(0.44), t(0.35), t(0.03), "marble", stage=0.9, tint=0.6)
        b.lathe(t(sx), t(sy), t(0.46), [(t(0.045), 0), (t(0.04), t(3.84)), (t(0.0), t(3.84))], "painted_wood", sides=10,
                stage=0.9, tint=0.5)  # the pole, the cross bar: as round in both views
        b.box(t(sx - 0.32), t(sy - 0.02), t(4.13), t(0.64), t(0.04), t(0.04), "painted_wood", stage=0.9)
        K.blob(b, (sx, sy, 4.42), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.12, "gilt_bronze", rings=6 if b.detail else 4,
               segs=10 if b.detail else 6, stage=0.95)
        with b.making("cloth"):  # the banner hanging from the cross bar, swallow-tailed, the emblem on it
            pts = [(sx - 0.3, sy + 0.05, 4.13), (sx + 0.3, sy + 0.05, 4.13), (sx + 0.3, sy + 0.05, 2.5), (sx, sy + 0.05, 2.75),
                   (sx - 0.3, sy + 0.05, 2.5)]
            K.plate(b, pts, (0, 1, 0), 0.012, "purple_cloth", stage=0.95, tint=0.5)
        if b.detail:
            sun(b, sx, sy + 0.062, 3.55, 0.2, wreath=False)
    else:  # patron: the painted pediment and a bronze tripod with a gilt cauldron on a pedestal
        if field is not None:
            painted_pediment(b, field)
        b.prop("tripod", t(sx - 0.55), t(sy - 0.55), t(0.11), t(sx + 0.55), t(sy + 0.55), t(2.6))
        b.cbox(t(sx - 0.45), t(sy - 0.45), t(0.11), t(0.9), t(0.9), t(0.7), t(0.02), "marble", stage=0.9, tint=0.6)
        tripod(b, sx, sy, 0.81)


def tripod(b, sx, sy, z0):
    """A gilt tripod cauldron, a victor's prize given to the god (owner 2026-12-03: "popraw rzeźbę złotą w
    wariancie mecenas na bardziej realistyczną ... trzeba dodać jej głębię"), as the bronze tripods of Olympia and
    Delphi are made (pattern: public-domain bronzes of the 8th-7th c. BC): the cauldron (lebes) a deep round bowl
    open at the top, its wall with a thickness, its rim rolled outward, its inside in shadow; three tall legs standing
    out round it, each on a lion's paw, bowed a little and fastened under the rim by a collar; a hoop half way up
    bracing them; three upright ring handles on the rim; on the shoulder between them three griffins' heads looking
    out; the far view the bowl and the legs."""
    rim = z0 + 1.48  # the rim's height
    R = 0.4  # the bowl's radius at its rim
    det = b.detail
    # The bowl: its outside from the bottom up to the rolled lip, back over it and down its inside.
    outer = [(0.0, 0.0), (0.14, 0.015), (0.26, 0.06), (0.35, 0.14), (0.4, 0.25), (0.415, 0.36), (0.41, 0.42)]
    lip = [(0.43, 0.445), (0.455, 0.46), (0.445, 0.485), (0.415, 0.48)]
    inner = [(0.39, 0.45), (0.385, 0.36), (0.37, 0.25), (0.32, 0.15), (0.23, 0.09), (0.12, 0.065), (0.0, 0.06)]
    base = rim - 0.45
    b.lathe(t(sx), t(sy), t(base), [(t(r), t(h)) for r, h in outer + lip + (inner if det else [(0.0, 0.47)])], "gilt_bronze",
            sides=28 if det else 10, stage=0.93, tint=0.6, smooth=3 if det else 0)  # one wall, out over the lip and in
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.5
        ca, sa = math.cos(a), math.sin(a)
        foot = (sx + 0.42 * ca, sy + 0.42 * sa, z0)
        knee = (sx + 0.49 * ca, sy + 0.49 * sa, z0 + 0.75)
        top = (sx + (R + 0.07) * ca, sy + (R + 0.07) * sa, rim - 0.06)
        b.tube_path(_T([foot, (foot[0], foot[1], z0 + 0.12), knee, top]), t(0.036), "gilt_bronze", sides=8 if det else 4,
                    stage=0.92, tint=0.55)
        if det:  # the lion's paw: a pad, four toes forward; the palmette fastening the leg under the rim
            K.blob(b, (foot[0], foot[1], z0 + 0.04), (-sa, ca, 0.0), (0.0, 0.0, 1.0), (ca, sa, 0.0),
                   lambda x, y, z: 0.055 * (1.0 + 0.25 * max(0.0, z)) * (0.75 if y > 0.3 else 1.0), "gilt_bronze", rings=8, segs=12,
                   stage=0.92, tint=0.55)
            for e in (-1.5, -0.5, 0.5, 1.5):
                tx = foot[0] + 0.06 * ca - e * 0.022 * sa
                ty = foot[1] + 0.06 * sa + e * 0.022 * ca
                b.lathe(t(tx), t(ty), t(z0), [(t(0.016), 0), (t(0.018), t(0.02)), (t(0.0), t(0.035))], "gilt_bronze", sides=6,
                        stage=0.92, tint=0.6)
            K.revolve(b, (top[0], top[1], rim - 0.2), (0.0, 0.0, 1.0), [(0.034, 0.0), (0.048, 0.03), (0.04, 0.07), (0.03, 0.1)],
                      "gilt_bronze", sides=10, stage=0.92, tint=0.6)  # the collar where the leg is fastened to the bowl
        # A ring handle upright on the rim over each leg's gap, in the rim's tangent plane.
        h = a + math.pi / 3
        ch, sh = math.cos(h), math.sin(h)
        if det:
            K.revolve(b, (sx + (R + 0.035) * ch, sy + (R + 0.035) * sh, rim + 0.1), (ch, sh, 0.0),
                      [(0.085, -0.012), (0.11, -0.012), (0.11, 0.012), (0.085, 0.012), (0.085, -0.012)], "gilt_bronze", sides=14,
                      stage=0.95, tint=0.6)
            # A griffin's head on the shoulder looking out: the neck rising, the head, the beak, the ears up.
            g = a - math.pi / 6  # between a leg and a handle
            cg, sg = math.cos(g), math.sin(g)
            nb = (sx + 0.41 * cg, sy + 0.41 * sg, rim - 0.08)
            neck = [nb, (nb[0] + 0.07 * cg, nb[1] + 0.07 * sg, rim + 0.06), (nb[0] + 0.09 * cg, nb[1] + 0.09 * sg, rim + 0.16)]
            b.tube_path(_T(neck), t(0.03), "gilt_bronze", sides=8, stage=0.95, tint=0.6)
            hd = neck[-1]
            K.blob(b, hd, (-sg, cg, 0.0), (0.0, 0.0, 1.0), (cg, sg, 0.0),
                   lambda x, y, z: 0.042 * (1.0 + 0.6 * max(0.0, z) ** 2), "gilt_bronze", rings=8, segs=12, stage=0.95, tint=0.6)
            b.lathe(t(hd[0] + 0.06 * cg), t(hd[1] + 0.06 * sg), t(hd[2] - 0.035), [(t(0.016), 0), (t(0.012), t(0.03)), (t(0.0), t(0.045))],
                    "gilt_bronze", sides=6, stage=0.95)  # the beak, hooked down
            for e in (-1, 1):
                b.lathe(t(hd[0] - 0.01 * cg - e * 0.022 * sg), t(hd[1] - 0.01 * sg + e * 0.022 * cg), t(hd[2] + 0.03),
                        [(t(0.01), 0), (t(0.0), t(0.05))], "gilt_bronze", sides=5, stage=0.95)  # its ears
    # The hoop half way up bracing the legs.
    hoop = [(sx + 0.47 * math.cos(2 * math.pi * k / 18), sy + 0.47 * math.sin(2 * math.pi * k / 18), z0 + 0.62) for k in range(19)]
    b.tube_path(_T(hoop), t(0.016), "gilt_bronze", sides=6 if det else 4, stage=0.92, tint=0.55, caps=False)


def sun(b, x, y, z, r, wreath=True):
    """A gilt sun in a laurel wreath: a disc, sixteen rays, the wreath's two branches tied at the foot."""
    K.revolve(b, (x, y, z), (0.0, 1.0, 0.0), [(0.0, 0.0), (r * 0.4, 0.0), (r * 0.42, r * 0.03), (r * 0.3, r * 0.07), (0.0, r * 0.08)],
              "gilt_bronze", sides=20, stage=0.9, tint=0.6)
    for k in range(16):
        a = 2 * math.pi * k / 16
        ln = r * (0.95 if k % 2 == 0 else 0.72)
        K.plate(b, [(x + r * 0.42 * math.cos(a - 0.12), y + 0.01, z + r * 0.42 * math.sin(a - 0.12)),
                    (x + ln * math.cos(a), y + 0.01, z + ln * math.sin(a)),
                    (x + r * 0.42 * math.cos(a + 0.12), y + 0.01, z + r * 0.42 * math.sin(a + 0.12))], (0, 1, 0), 0.012,
                "gilt_bronze", stage=0.9, tint=0.6)
    if not wreath:
        return
    for s in (-1, 1):  # the branches from the foot up round the sun, their leaves pointing up
        for k in range(10):
            a = -math.pi / 2 + s * (0.25 + 2.6 * k / 9)
            rr = r * 1.18
            p = (x + rr * math.cos(a), y + 0.012, z + rr * math.sin(a))
            ta = a + s * math.pi / 2
            for e in (-1, 1):
                la = ta + e * 0.5
                K.plate(b, [p, (p[0] + r * 0.12 * math.cos(la) - 0.02 * math.sin(la), y + 0.012, p[2] + r * 0.12 * math.sin(la)),
                            (p[0] + r * 0.2 * math.cos(la), y + 0.012, p[2] + r * 0.2 * math.sin(la)),
                            (p[0] + r * 0.12 * math.cos(la) + 0.02 * math.sin(la), y + 0.012, p[2] + r * 0.12 * math.sin(la))],
                        (0, 1, 0), 0.01, "gilt_bronze", stage=0.9, tint=0.5)


def _pediment_top(field):
    """The field's upper edge over u, from its outline (pediment_field), and its foot."""
    z0 = HALL_TOP + 0.16
    edge = sorted(field[1:])

    def top(u):
        if u <= edge[0][0] or u >= edge[-1][0]:
            return z0
        for (ua, za), (ub, zb) in zip(edge, edge[1:]):
            if ua <= u <= ub:
                return za + (zb - za) * (u - ua) / ((ub - ua) or 1.0)
        return z0
    return top, z0


def painted_pediment(b, field):
    """Figures painted on the pediment's blue field (bo_painted.py; owner 2026-12-03: realistic human figures): the
    city's goddess standing in the middle with her spear and shield, a young woman and a young man walking to her
    with wreaths, a river's god reclining in each corner; skin, garments, hair and the dark outlines in paint."""
    import bo_painted as P
    fx = HALL[0] + HALL[2] / 2
    yf = PORCH_Y + 0.012  # the field's face (pediment_field)
    top, z0 = _pediment_top(field)
    P.lay(b, P.goddess(), fx, z0, 1.3, False, yf, top)
    P.lay(b, P.walker(True, "ochre", "plaster"), fx - 0.95, z0, 1.02, False, yf, top)
    P.lay(b, P.walker(False, "red_paint", "skin_paint"), fx + 0.95, z0, 1.02, True, yf, top)
    P.lay(b, P.recliner("skin_paint", "ochre"), fx - 1.55, z0, 1.0, False, yf, top)
    P.lay(b, P.recliner("skin_paint", "red_paint", beard=True), fx + 1.55, z0, 1.0, True, yf, top)


def founding_pediment(b, field):
    """The founder's story painted on the pediment (owner 2026-12-03: "do wariantu fundator też dałbym jakieś inne
    malowidło ludzi na górze"): the founding of the city. In the middle the founder, a bearded man in his mantle,
    a tall staff in one hand, the other pointing out where the walls will run; walking to him from the west a young
    man carrying a squared stone on his shoulder, from the east a young woman with a water jar on her head; in each
    corner a mason kneeling at the new wall, setting a stone, his mallet raised."""
    import bo_painted as P
    fx = HALL[0] + HALL[2] / 2
    yf = PORCH_Y + 0.012
    top, z0 = _pediment_top(field)
    P.lay(b, P.walker(False, "red_paint", "skin_paint", beard=True, load="staff"), fx + 0.12, z0, 1.32, True, yf, top)
    P.lay(b, P.walker(False, "ochre", "skin_paint", load="stone"), fx - 0.9, z0, 1.05, False, yf, top)
    P.lay(b, P.walker(True, "red_paint", "plaster", load="jar"), fx + 0.92, z0, 1.0, True, yf, top)
    P.lay(b, P.kneeler("skin_paint", "red_paint", beard=True), fx - 1.62, z0, 1.0, False, yf, top)
    P.lay(b, P.kneeler("skin_paint", "ochre"), fx + 1.62, z0, 1.0, True, yf, top)


# --- the whole -------------------------------------------------------------------------------------------------

def build(b, rng, story_name, room):
    """`room` lays four walls as every house's (models._room)."""
    b.wonk = 0.25  # the hand-made swell grows with the distance from the middle (bo_asset._wonk): 9 tiles wide, a
    # quarter of it bends the palace's ends as far as a 2-tile building's (some 7 cm), not 30 cm (masts, eaves)
    podium(b, rng)
    forecourt(b, rng)
    field = hall(b, rng, room)
    for px in PAVS:
        pavilion(b, rng, room, px)
    loggia(b, rng, PAVS[0] + PAV_W)
    loggia(b, rng, HALL[0] + HALL[2])
    for lx, ly in LANTERNS:
        lantern(b, lx, ly)
    hinges = [mast(b, rng, k, mx, my, colour) for k, (mx, my, colour) in enumerate(MASTS)]
    garden(b, rng)
    story(b, rng, story_name, field)
    D.grass(b, rng, 10)
    b.scaffold(height=t(10.5))
    if not b.detail:
        return
    from mathutils import Matrix, Vector

    def turn(x_hinge, my, a):
        p = Vector((t(x_hinge), -t(my), 0.0))
        return Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-p)

    def pose(time):
        out = {}
        for k, (mx, my, _c) in enumerate(MASTS):
            m, prev = Matrix.Identity(4), 0.0
            for s, xh in enumerate(hinges[k]):
                a = math.radians(9 + 5 * s) * math.sin(2 * math.pi * time / PERIOD - 0.9 * s + 1.3 * k)
                m = m @ turn(xh, my, a - prev)
                prev = a
                out[4 * k + s + 1] = m.copy()
        return out
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = tuple("mast %d" % k for k in range(len(MASTS)))
