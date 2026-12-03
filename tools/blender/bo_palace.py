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
PLAT = (1.8, 1.0, 16.2, 8.4)  # the platform (the top step): x0, y0, x1, y1
COURT_Y = 9.2  # the forecourt from here to the plot's south edge (ground level)
HALL = (6.0, 1.6, 6.0, 4.0)  # x, y, w, d of the hall's walls
PORCH_Y = 8.0  # the portico's front (its entablature's face)
HALL_TOP = 7.4  # the hall's walls' and the entablature's top
COL_Y, COL_R = 7.7, 0.28
COL_TOP = 6.8
HALL_RISE = 1.8
PAV_W, PAV_D = 2.8, 4.0
PAVS = (2.0, 13.2)  # the pavilions' west walls
PAV_Y = 2.4
PAV_TOP = 4.9
PAV_RISE = 1.0
LINK_TOP = 4.05  # the loggias' roof slab's top
OVERHANG = 0.35
MASTS = ((2.4, 10.9, "cloth"), (5.4, 10.9, "sky_cloth"), (12.5, 10.9, "saffron_cloth"), (16.9, 10.9, "purple_cloth"))
MAST_H = 7.0
FLAG = (0.68, 4, 0.42)  # the pennant's height at the mast, its segments, a segment's length
LANTERNS = ((6.6, 9.75), (11.4, 9.75), (2.6, 9.75), (15.4, 9.75))
STORY = (15.0, 11.0)  # the story's big thing in the forecourt's south-east
PERIOD = 2.4
STORIES = {"founder": "fundator: brązowy posąg fundatora na marmurowym cokole i stela z napisem",
           "city": "godło miasta: złocone słońce w wieńcu laurowym we frontonie i wysoki sztandar z godłem",
           "patron": "mecenas: malowany fronton z postaciami na błękitnym polu i brązowy trójnóg ze złoconym kotłem"}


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
    the capital with its two volutes front and back joined by their bolsters, the abacus."""
    b.solid("column", t(x - r * 1.5), t(y - r * 1.5), t(z), t(x + r * 1.5), t(y + r * 1.5), t(z + h), block=group)
    cap = 0.42  # the capital's height
    if not b.detail:
        b.lathe(t(x), t(y), t(z), [(t(r * 1.4), 0), (t(r * 1.4), t(0.2)), (t(r), t(0.22)), (t(r * 0.86), t(h - cap)),
                                   (t(r * 1.0), t(h - 0.12)), (t(0.0), t(h - 0.12))], "marble", sides=12, stage=0.4, tint=0.6)
        b.box(t(x - r * 1.5), t(y - r * 1.1), t(z + h - 0.3), t(r * 3.0), t(r * 2.2), t(0.18), "marble", stage=0.42)
        b.box(t(x - r * 1.3), t(y - r * 1.3), t(z + h - 0.12), t(r * 2.6), t(r * 2.6), t(0.12), "marble", stage=0.44)
        return
    b.lathe(t(x), t(y), t(z), [(t(r * 1.45), 0), (t(r * 1.45), t(0.06)), (t(r * 1.32), t(0.12)), (t(r * 1.2), t(0.14)),
                               (t(r * 1.3), t(0.19)), (t(r * 1.08), t(0.24)), (t(r), t(0.26))], "marble", sides=32,
            stage=0.38, tint=0.6)
    z0, z1 = z + 0.26, z + h - cap
    shaft = [(t(r * (1.0 - 0.14 * f + 0.04 * math.sin(math.pi * f))), t(z1 - z0) * f) for f in [i / 10 for i in range(11)]]
    b.lathe(t(x), t(y), t(z0), shaft, "marble", sides=48, stage=0.4, tint=rng.uniform(0.55, 0.7),
            shape=lambda a: 1.0 - 0.05 * abs(math.sin(12 * a)))  # 24 flutes
    rn = r * 0.86
    b.lathe(t(x), t(y), t(z1), [(t(rn), 0), (t(rn + 0.02), t(0.02)), (t(rn + 0.02), t(0.06)), (t(rn), t(0.08))], "gilt_bronze",
            sides=24, stage=0.42, tint=0.55)  # the necking ring
    b.lathe(t(x), t(y), t(z1 + 0.08), [(t(rn), 0), (t(r * 1.12), t(0.06)), (t(r * 1.2), t(0.12)), (t(r * 1.05), t(0.16))],
            "marble", sides=32, stage=0.42, tint=0.6)  # the echinus (egg moulding)
    vz = z + h - 0.24  # the volutes' eyes
    for side in (-1, 1):  # the bolsters along y, each ending in a volute on the front and the back
        cxv = x + side * r * 1.08
        b.log((t(cxv), t(y - r * 0.95), t(vz + 0.04)), (t(cxv), t(y + r * 0.95), t(vz + 0.04)), t(0.11), sides=14,
              stage=0.43, tint=0.6)
        for face in (-1, 1):
            yy = y + face * r * 0.97
            pts = []
            for i in range(29):  # 2.2 turns curling in, from the abacus out and down round the eye
                u = i / 28
                a = math.pi / 2 + side * 2 * math.pi * 2.2 * u
                rr = 0.15 * (1 - u) + 0.03
                pts.append((cxv + side * 0.02 + rr * math.cos(a) * -side, yy + face * 0.012, vz + rr * math.sin(a)))
            b.tube_path(_T(pts), t(0.018), "marble", sides=6, stage=0.43, caps=False)
            b.lathe(t(cxv), t(yy), t(vz - 0.025), [(t(0.0), 0), (t(0.03), t(0.01)), (t(0.03), t(0.04)), (t(0.0), t(0.05))],
                    "gilt_bronze", sides=8, stage=0.44)  # the volute's eye, gilt (lying on its own face)
    b.cbox(t(x - r * 1.3), t(y - r * 1.3), t(z + h - 0.1), t(r * 2.6), t(r * 2.6), t(0.1), t(0.015), "marble", stage=0.44,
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
         doors=[("s", (w - 1.8) / 2, 1.8, 3.5)],
         windows=[("s", 0.75, 0.8, 3.9, 1.3), ("s", w - 1.55, 0.8, 3.9, 1.3), ("e", "mid", 0.8, 4.0, 1.3),
                  ("w", "mid", 0.8, 4.0, 1.3), ("n", 1.2, 0.8, 4.0, 1.3), ("n", w - 2.0, 0.8, 4.0, 1.3)],
         wreath=True, ornate=True)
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
    room(b, rng, px, PAV_Y, PAV_W, PAV_D, BASE, PAV_TOP - BASE, thick=0.4, part="stone_cool", block=(0.62, 0.31),
         windows=[("s", 0.5, 0.65, 0.9, 2.1), ("s", PAV_W - 1.15, 0.65, 0.9, 2.1), ("e", "mid", 0.65, 0.9, 2.1),
                  ("w", "mid", 0.65, 0.9, 2.1)], ornate=True)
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


def loggia(b, rng, x0):
    """A loggia between a pavilion and the hall: a back wall, a column in front, a beam on it, a flat roof of
    slabs with a balustrade round its terrace."""
    x1 = x0 + 1.2
    D.brick_wall(b, D.Wall(x0, PAV_Y, 1.2, "x", BASE, LINK_TOP - 0.15 - BASE, 0.4), rng, part="stone_cool", block=(0.62, 0.31))
    fy = PAV_Y + PAV_D - 0.2  # the front beam's south face
    ionic(b, (x0 + x1) / 2, fy - 0.2, BASE, LINK_TOP - 0.45 - BASE, 0.17, rng, group="loggia")
    b.solid("loggia beam", t(x0), t(fy - 0.4), t(LINK_TOP - 0.45), t(x1), t(fy), t(LINK_TOP - 0.15), block="loggia")
    b.box(t(x0), t(fy - 0.4), t(LINK_TOP - 0.45), t(1.2), t(0.4), t(0.3), "marble", stage=0.5, tint=0.6)
    if b.detail:
        b.box(t(x0 + 0.02), t(fy), t(LINK_TOP - 0.36), t(1.16), t(0.006), t(0.14), "blue_paint", stage=0.52)
    b.solid("loggia roof", t(x0), t(PAV_Y), t(LINK_TOP - 0.15), t(x1), t(fy), t(LINK_TOP), block="loggia")
    b.box(t(x0), t(PAV_Y), t(LINK_TOP - 0.15), t(1.2), t(fy - PAV_Y), t(0.15), "marble", stage=0.55, tint=0.55)
    # The balustrade along its south edge.
    b.solid("balustrade", t(x0 + 0.02), t(fy - 0.2), t(LINK_TOP), t(x1 - 0.02), t(fy - 0.04), t(LINK_TOP + 0.55), block="loggia")
    if b.detail:
        for k in range(7):
            bx, hh = x0 + 0.12 + k * (0.96 / 6), 0.47
            b.lathe(t(bx), t(fy - 0.12), t(LINK_TOP), [(t(0.045), 0), (t(0.045), t(hh * 0.1)), (t(0.025), t(hh * 0.22)),
                    (t(0.05), t(hh * 0.5)), (t(0.024), t(hh * 0.78)), (t(0.04), t(hh * 0.92)), (t(0.045), t(hh))], "marble",
                    sides=12, stage=0.6, tint=0.62, smooth=2)
    else:
        b.box(t(x0 + 0.05), t(fy - 0.16), t(LINK_TOP), t(1.1), t(0.08), t(0.47), "marble", stage=0.6)
    b.box(t(x0 + 0.02), t(fy - 0.2), t(LINK_TOP + 0.47), t(1.16), t(0.16), t(0.08), "marble", stage=0.61, tint=0.65)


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


def cypress(b, rng, x, y, z=0.0, h=3.2, potted=False):
    """A cypress, in a big terracotta pot on the platform or in the ground."""
    r = 0.36
    b.prop("cypress %.1f %.1f" % (x, y), t(x - r), t(y - r), t(z), t(x + r), t(y + r), t(z + h + 0.2))
    zz = z
    if potted:
        b.lathe(t(x), t(y), t(z), [(t(0.22), 0), (t(0.3), t(0.36)), (t(0.33), t(0.5)), (t(0.28), t(0.52)), (t(0.0), t(0.52))],
                "roof_tile", sides=20 if b.detail else 8, stage=0.9, tint=0.5)
        zz = z + 0.5
    b.log((t(x), t(y), t(zz)), (t(x), t(y), t(zz + 0.4)), t(0.07), sides=8 if b.detail else 4, stage=0.96, tint=0.4)
    prof = [(0.0, 0.25), (0.3, 0.5), (0.33, 1.1), (0.26, 1.9), (0.13, 2.5), (0.0, h - (zz - z))]
    b.lathe(t(x), t(y), t(zz), [(t(rr * (1.0 if b.detail else 1.04)), t(hh)) for rr, hh in prof], "leaves",
            sides=14 if b.detail else 10, stage=0.97, tint=rng.uniform(0.25, 0.45),
            shape=(lambda a, s=rng.uniform(0, 6): 1.0 + 0.08 * math.sin(5 * a + s)) if b.detail else None)


@makes("plant", "soil")
def garden(b, rng):
    """Potted cypresses on the platform in front of the pavilions, potted laurels either side of the great door,
    cypresses in the ground at the forecourt's corners."""
    for px in PAVS:
        cypress(b, rng, px + PAV_W / 2, 7.75, z=BASE, h=3.0, potted=True)
    for x in (HALL[0] + 1.0, HALL[0] + HALL[2] - 1.0):
        D.potted_plant(b, x, HALL[1] + HALL[3] + 0.5, scale=0.7, rng=rng, z=BASE, name="laurel %.1f" % x, bloom=None)


# --- the stories -----------------------------------------------------------------------------------------------

def figure(b, x, y, z, rng, height=1.95):
    """A bronze figure in a long robe: the robe's folds round the legs, the himation over the left shoulder, the
    head with its hair bound, the right arm raised holding out a gilt laurel wreath, the left holding a scroll."""
    s = height / 1.95
    def sh(a):
        return 1.0 - 0.04 * abs(math.sin(9 * a))  # the folds
    b.lathe(t(x), t(y), t(z), [(t(0.27 * s), 0), (t(0.24 * s), t(0.3 * s)), (t(0.2 * s), t(0.9 * s)), (t(0.18 * s), t(1.05 * s)),
                               (t(0.22 * s), t(1.35 * s)), (t(0.24 * s), t(1.48 * s)), (t(0.1 * s), t(1.56 * s)),
                               (t(0.06 * s), t(1.62 * s))], "bronze", sides=24 if b.detail else 8, stage=0.95, tint=0.42,
            shape=sh if b.detail else None)
    K.blob(b, (x, y, z + 1.74 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.12 * s, "bronze",
           rings=10 if b.detail else 4, segs=12 if b.detail else 6, stage=0.95, tint=0.45)
    arm_r = 0.045 * s
    shoulder = (x + 0.22 * s, y, z + 1.45 * s)
    elbow = (x + 0.36 * s, y + 0.1 * s, z + 1.62 * s)
    hand = (x + 0.42 * s, y + 0.2 * s, z + 1.9 * s)
    b.tube_path(_T([shoulder, elbow, hand]), t(arm_r), "bronze", sides=8 if b.detail else 4, stage=0.95)
    b.tube_path(_T([(x - 0.22 * s, y, z + 1.45 * s), (x - 0.28 * s, y + 0.06 * s, z + 1.18 * s),
                    (x - 0.2 * s, y + 0.18 * s, z + 1.02 * s)]), t(arm_r), "bronze", sides=8 if b.detail else 4, stage=0.95)
    b.log((t(x - 0.26 * s), t(y + 0.2 * s), t(z + 0.98 * s)), (t(x - 0.12 * s), t(y + 0.22 * s), t(z + 1.0 * s)), t(0.035 * s),
          sides=8 if b.detail else 4, stage=0.96, tint=0.6)  # the scroll
    if b.detail:
        pts = [(hand[0] + 0.1 * s * math.cos(2 * math.pi * i / 16), hand[1] + 0.02, hand[2] + 0.08 * s + 0.1 * s * math.sin(2 * math.pi * i / 16))
               for i in range(17)]
        b.tube_path(_T(pts), t(0.016), "gilt_bronze", sides=6, stage=0.97, caps=False)  # the wreath held up
        b.tube_path(_T([(x + 0.2 * s, y - 0.12 * s, z + 1.5 * s), (x - 0.05 * s, y + 0.2 * s, z + 1.1 * s),
                        (x - 0.24 * s, y + 0.16 * s, z + 0.6 * s)]), t(0.05 * s), "bronze", sides=6, stage=0.96, tint=0.5)
        # the himation's fold over the chest and down the left side


@makes("plant")
@D.finishing
def story(b, rng, name, field):
    """The south-east of the forecourt (x 13.6-15.6, y 10.4-11.6), and for two stories the hall's pediment."""
    sx, sy = STORY
    if name == "founder":  # a bronze statue of the founder on a marble pedestal, a stele with his name beside it
        b.prop("founder", t(sx - 0.55), t(sy - 0.55), t(0.11), t(sx + 0.55), t(sy + 0.55), t(3.35))
        b.cbox(t(sx - 0.5), t(sy - 0.5), t(0.11), t(1.0), t(1.0), t(0.2), t(0.02), "marble", stage=0.9, tint=0.55)
        b.cbox(t(sx - 0.4), t(sy - 0.4), t(0.31), t(0.8), t(0.8), t(0.85), t(0.02), "marble", stage=0.9, tint=0.65)
        b.cbox(t(sx - 0.47), t(sy - 0.47), t(1.16), t(0.94), t(0.94), t(0.1), t(0.02), "marble", stage=0.9, tint=0.6)
        figure(b, sx, sy, 1.26, rng)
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
        b.prop("tripod", t(sx - 0.5), t(sy - 0.5), t(0.11), t(sx + 0.5), t(sy + 0.5), t(2.55))
        b.cbox(t(sx - 0.45), t(sy - 0.45), t(0.11), t(0.9), t(0.9), t(0.7), t(0.02), "marble", stage=0.9, tint=0.6)
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.5
            b.tube_path(_T([(sx + 0.36 * math.cos(a), sy + 0.36 * math.sin(a), 0.81), (sx + 0.3 * math.cos(a), sy + 0.3 * math.sin(a), 1.4),
                            (sx + 0.34 * math.cos(a), sy + 0.34 * math.sin(a), 1.9)]), t(0.03), "bronze", sides=8 if b.detail else 4,
                        stage=0.92)
        b.lathe(t(sx), t(sy), t(1.7), [(t(0.12), 0), (t(0.3), t(0.12)), (t(0.42), t(0.35)), (t(0.4), t(0.52)), (t(0.36), t(0.55)),
                                        (t(0.0), t(0.5))], "gilt_bronze", sides=24 if b.detail else 8, stage=0.94, tint=0.55)
        if b.detail:
            for s in (-1, 1):  # its ring handles
                K.revolve(b, (sx + s * 0.4, sy, 2.32), (0.0, 1.0, 0.0), [(0.1, -0.012), (0.13, -0.012), (0.13, 0.012), (0.1, 0.012),
                          (0.1, -0.012)], "gilt_bronze", sides=14, stage=0.95)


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


def painted_pediment(b, field):
    """Figures painted on the pediment's blue field (our own: a seated goddess with a spear in the middle, a figure
    bringing a wreath either side, reclining figures in the corners), each in red, ochre and white paint."""
    fx = HALL[0] + HALL[2] / 2
    yf = PORCH_Y + 0.02
    z0 = HALL_TOP + 0.13

    def shape(pts, part):
        fan(b, [(px, yf, pz) for px, pz in pts], part, stage=0.92)

    def person(cx, h, robe, skin="plaster", lean=0.0):
        shape([(cx, z0 + h * 0.4), (cx - 0.16 * h, z0), (cx + 0.16 * h, z0), (cx + 0.12 * h + lean, z0 + h * 0.72),
               (cx - 0.12 * h + lean, z0 + h * 0.72)], robe)
        shape([(cx + lean, z0 + h * 0.86)] + [(cx + lean + 0.08 * h * math.cos(2 * math.pi * k / 10), z0 + h * 0.86 + 0.09 * h *
                                               math.sin(2 * math.pi * k / 10)) for k in range(11)], skin)
    person(fx, 1.2, "red_paint")  # the goddess, seated on a throne (ochre), her spear
    shape([(fx, z0 + 0.25), (fx - 0.3, z0), (fx + 0.3, z0), (fx + 0.3, z0 + 0.5), (fx - 0.3, z0 + 0.5)], "ochre")
    shape([(fx + 0.32, z0 + 0.6), (fx + 0.3, z0), (fx + 0.34, z0), (fx + 0.36, z0 + 1.32), (fx + 0.32, z0 + 1.32)], "black_paint")
    for s in (-1, 1):
        person(fx + s * 1.05, 0.92, "ochre", lean=-s * 0.08)
        pts = [(fx + s * 0.78 + 0.08 * math.cos(2 * math.pi * k / 12), z0 + 0.78 + 0.08 * math.sin(2 * math.pi * k / 12)) for k in range(13)]
        b.tube_path(_T([(px, yf + 0.004, pz) for px, pz in pts]), t(0.012), "leaves", sides=4, stage=0.93, caps=False)
        cx = fx + s * 2.05  # reclining in the corner
        shape([(cx, z0 + 0.12), (cx - 0.38, z0), (cx + 0.38, z0), (cx + 0.3, z0 + 0.22), (cx - 0.3, z0 + 0.22)], "red_paint")
        shape([(cx - s * 0.32, z0 + 0.3)] + [(cx - s * 0.32 + 0.07 * math.cos(2 * math.pi * k / 10), z0 + 0.3 + 0.07 *
                                              math.sin(2 * math.pi * k / 10)) for k in range(11)], "plaster")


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
