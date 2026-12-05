"""The sanctuaries of the gods (Z:116-124, P:21-28; docs/gameplay/10-mitologia.md, 21-mitologia-liczby.md;
docs/STYL-BUDOWLI.md ch. 78). The first: the Grove of Dionysus.

Mechanics unchanged (data/gods.json `sanctuary_data`, data/building_stats.json): the foundation and stairs are laid
at once from marble in the storehouses and drachmas; the rest goes up as artisans of the Artisans' Guild build in
the marble, wood and sculptures carted to the site (gdext `sanctuary_loads_total`, `sanctuary_loads_needed`); the
game shows that share as the model's building phase (boot.gd `sanctuary_build`). The player may turn it (an odd
rotation swaps its footprint); the front faces the camera, south when it lies wide, east when it lies deep.
Pattern (S-008, eZeus, analysis only; STYL-BUDOWLI ch. 8 point 9): a stepped platform of white marble with coloured
slabs, a temple with a colonnade on it, bronze statues on pedestals along the stairs and a great statue of the god
at the entrance; the temple in 3 building phases (docs/ASSETY.md). Our own (common knowledge, public-domain
antiquities as patterns, no shapes taken): the small prostyle temples of the Greek sanctuaries on their three-step
base (krepis), the long altar in front of the temple, the bronze cult statues with their attributes, the votive
statues on pedestals; for Dionysus his vine and ivy, the thyrsus (a fennel staff tipped with a pine cone), the
kantharos, the maenads with thyrsus and tambourine, the mixing bowl (krater) of wine.

The Grove of Dionysus (10 x 6 tiles, 20 x 12 m, x east, y south, the camera from the south-east): the whole plot
paved in marble with a pattern of coloured slabs (rhombs of porphyry and rose stone round the axis, a teal border);
in the back middle the temple on its three steps: a marble cella under gold tiles, its gable south, a porch of
four Ionic columns, a gilt bunch of grapes in the pediment, acroteria; vine pergolas on oak posts either side of
it, heavy with grapes; in front of the steps the long altar with grapes and a kantharos on it, a maenad in bronze
on a pedestal either side of the steps (the two sculptures, data/gods.json); the colossal bronze Dionysus with his
thyrsus and kantharos at the entrance in the south-west, the krater of wine and amphorae in the south-east.
"""
import math
import random

import bo_detail as D
import bo_growers as GR
import bo_monuments as MO
import bo_palace as P
import bo_sculpt as K
import bo_sculptor as SC
from bo_asset import makes
from bo_detail import t

PAVE = 0.12  # the paving's top
SLAB = 1.0  # the paving's slabs
STEP_H = 0.3
STEPS = 3
TEMPLE = (5.6, 0.6, 14.4, 7.4)  # the krepis's lowest step: x0, y0, x1, y1
STYL = PAVE + STEPS * STEP_H  # the stylobate's top, the temple's floor
CELLA = (7.0, 1.6, 6.0, 3.3)  # x, y, w, d
THICK = 0.4
WALL_H = 3.4
TOP = STYL + WALL_H
BEAM = 0.42
FRONT = 6.6  # the porch beam's face, the south gable
COL_Y, COL_R = 6.2, 0.22
RISE = 0.75
OVER = 0.36
DOOR_W, DOOR_H = 1.4, 2.6
ALTAR = (8.9, 8.5, 11.1, 9.3)  # x0, y0, x1, y1
ALTAR_H = 1.0
GOD = (2.7, 9.3)  # the colossus's pedestal's middle
GOD_DIE = (0.62, 1.4)  # its half width, its height
GOD_H = 3.4
MAENADS = (6.1, 13.9)  # x of their pedestals either side of the steps
MAENAD_Y = 8.3
PERGOLAS = ((0.7, 1.0, 4.9, 7.0), (15.1, 1.0, 19.3, 7.0))  # x0, y0, x1, y1
PERGOLA_H = 2.7
KRATER = (17.2, 9.4)


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def paving(b, w, d, rng):
    """The plot paved with marble slabs a metre square in rows; round the axis rhombs of porphyry and rose stone,
    a border of teal slabs along the plot's edge (STYL-BUDOWLI ch. 2, sanctuary floors). The far view: one slab."""
    b.solid("paving", 0, 0, 0, t(w), t(d), t(PAVE), block="paving")
    if not b.detail:
        b.box(0, 0, 0, t(w), t(d), t(PAVE), "marble", stage=0.04, tint=0.55)
        return
    b.box(0, 0, 0, t(w), t(d), t(PAVE - 0.02), "mortar", stage=0.03, tint=0.45)
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " paving")
    nx, ny = round(w / SLAB), round(d / SLAB)
    cx = (nx - 1) / 2
    for i in range(nx):
        for j in range(ny):
            ring = abs(i - cx) + abs(j - (ny - 1) / 2)  # rhombs round the plot's middle
            if i in (0, nx - 1) or j in (0, ny - 1):
                part = "teal_stone"
            elif round(ring) in (2, 7):  # two rhomb outlines of porphyry, one of rose stone between them
                part = "porphyry"
            elif round(ring) == 5:
                part = "rose_stone"
            else:
                part = "marble"
            b.cbox(t(i * SLAB + 0.006), t(j * SLAB + 0.006), t(PAVE - 0.02), t(SLAB - 0.012), t(SLAB - 0.012), t(0.02), t(0.005),
                   part, stage=0.05, tint=g.uniform(0.45, 0.68))


def krepis(b, rng):
    """The temple's three steps of marble, each a course of slabs with joints; the stylobate's top paved."""
    x0, y0, x1, y1 = TEMPLE
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " krepis")
    for k in range(STEPS):
        ex = k * 0.35
        ax0, ay0, ax1, ay1 = x0 + ex, y0 + ex, x1 - ex, y1 - ex
        z0, z1 = PAVE + k * STEP_H, PAVE + (k + 1) * STEP_H
        b.solid("krepis", t(ax0), t(ay0), t(PAVE), t(ax1), t(ay1), t(z1), block="temple")
        if not b.detail:
            b.box(t(ax0), t(ay0), t(z0), t(ax1 - ax0), t(ay1 - ay0), t(STEP_H), "marble", stage=0.08 + 0.02 * k, tint=0.6)
            continue
        b.box(t(ax0 + 0.3), t(ay0 + 0.3), t(z0), t(ax1 - ax0 - 0.6), t(ay1 - ay0 - 0.6), t(STEP_H - 0.01), "mortar",
              stage=0.08 + 0.02 * k, tint=0.4)
        for along_x, a0, a1, fixed in ((True, ax0, ax1, ay1 - 0.36), (True, ax0, ax1, ay0), (False, ay0 + 0.36, ay1 - 0.36, ax0),
                                       (False, ay0 + 0.36, ay1 - 0.36, ax1 - 0.36)):
            s = a0
            while s < a1 - 1e-6:
                ln = min(g.uniform(0.8, 1.2), a1 - s)
                if a1 - s - ln < 0.3:
                    ln = a1 - s
                if along_x:
                    b.cbox(t(s + 0.004), t(fixed + 0.004), t(z0), t(ln - 0.008), t(0.352), t(STEP_H - 0.004), t(0.01), "marble",
                           stage=0.08 + 0.02 * k, tint=g.uniform(0.5, 0.7))
                else:
                    b.cbox(t(fixed + 0.004), t(s + 0.004), t(z0), t(0.352), t(ln - 0.008), t(STEP_H - 0.004), t(0.01), "marble",
                           stage=0.08 + 0.02 * k, tint=g.uniform(0.5, 0.7))
                s += ln


def temple(b, rng, room, pediment):
    """The prostyle temple on the krepis: a marble cella with its door south, a porch of four Ionic columns before
    it under a beam with a painted meander, the gold-tiled roof with its gable south, acroteria, the god's emblem in
    the pediment (`pediment(b, centre)`, gilt)."""
    x, y, w, d = CELLA
    hy = y + d
    room(b, rng, x, y, w, d, STYL, WALL_H, thick=THICK, part="marble", block=(0.6, 0.3),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)], windows=[], wreath=True, ornate=True, stage=(0.2, 0.5))
    for k in range(4):
        P.ionic(b, x + 0.3 + k * (w - 0.6) / 3, COL_Y, STYL, TOP - BEAM - STYL, COL_R, rng)
    b.solid("porch beam", t(x), t(COL_Y - 0.3), t(TOP - BEAM), t(x + w), t(FRONT), t(TOP), block="porch")
    b.cbox(t(x), t(COL_Y - 0.3), t(TOP - BEAM), t(w), t(FRONT - COL_Y + 0.3), t(BEAM), t(0.015), "marble", stage=0.6, tint=0.6)
    for sx in (x, x + w - THICK):  # the side beams back to the cella's front
        b.solid("porch side beam", t(sx), t(hy), t(TOP - BEAM), t(sx + THICK), t(COL_Y - 0.3), t(TOP), block="porch")
        b.box(t(sx), t(hy), t(TOP - BEAM), t(THICK), t(COL_Y - 0.3 - hy), t(BEAM), "marble", stage=0.6, tint=0.55)
    b.solid("porch ceiling", t(x + THICK), t(hy), t(TOP - 0.1), t(x + w - THICK), t(COL_Y - 0.3), t(TOP), block="porch")
    b.box(t(x + THICK), t(hy), t(TOP - 0.1), t(w - 2 * THICK), t(COL_Y - 0.3 - hy), t(0.1), "dark_wood", stage=0.62, tint=0.45)
    if b.detail:
        D.meander(b, x + 0.1, FRONT + 0.005, w - 0.2, TOP - BEAM + 0.1, along_x=True, outward=1, unit=0.08, part="red_paint",
                  stage=0.62)
    D.tiled_roof(b, x, y, w, FRONT - y, TOP, RISE, rng, along_x=False, overhang=OVER, antefix=True, tiles="roof_gold",
                 gable="marble", stage=(0.7, 0.95))
    if b.detail:
        D.acroteria(b, x, y, w, FRONT - y, TOP, RISE * D.ROOF_STEEP, OVER, size=0.4, along_x=False)
    pz = TOP + 0.48
    b.solid("tympanum", t(x + w / 2 - 0.45), t(FRONT - 0.2), t(TOP), t(x + w / 2 + 0.45), t(FRONT), t(TOP + 0.85), block="porch")
    pediment(b, (x + w / 2, FRONT, pz))


@makes("food")
def grapes_relief(b, c):
    """A gilt bunch of grapes with its vine leaf on the pediment's face."""
    x, y, z = c
    b.prop("pediment grapes", t(x - 0.3), t(y), t(z - 0.36), t(x + 0.3), t(y + 0.1), t(z + 0.3))
    if not b.detail:
        b.box(t(x - 0.14), t(y), t(z - 0.3), t(0.28), t(0.06), t(0.5), "gilt_bronze", stage=0.9)
        return
    for row in range(5):
        n = 5 - row
        for k in range(n):
            bx = x + (k - (n - 1) / 2) * 0.07
            K.blob(b, (bx, y + 0.035, z - 0.05 * row + 0.08), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.036, "gilt_bronze",
                   rings=4, segs=6, stage=0.9, tint=0.55)
    K.plate(b, [(x, y + 0.02, z + 0.12), (x + 0.24, y + 0.02, z + 0.22), (x + 0.12, y + 0.02, z + 0.27), (x + 0.02, y + 0.02, z + 0.25),
                (x - 0.12, y + 0.02, z + 0.27), (x - 0.24, y + 0.02, z + 0.22)], (0, 1, 0), 0.012, "gilt_bronze", stage=0.9, tint=0.6)


@makes("wine")  # a libation: the god's wine in the cups
def altar(b, rng):
    """The long altar on the axis in front of the steps: a marble foot, a body of blue-grey stone with a frieze of
    painted ivy, a marble top with its rolled ends; grapes and a kantharos on it."""
    x0, y0, x1, y1 = ALTAR
    z = PAVE
    b.solid("altar", t(x0), t(y0), t(z), t(x1), t(y1), t(z + ALTAR_H))
    b.cbox(t(x0 - 0.06), t(y0 - 0.06), t(z), t(x1 - x0 + 0.12), t(y1 - y0 + 0.12), t(0.16), t(0.012), "marble", stage=0.55, tint=0.6)
    b.cbox(t(x0), t(y0), t(z + 0.16), t(x1 - x0), t(y1 - y0), t(ALTAR_H - 0.3), t(0.012), "stone_cool", stage=0.56, tint=0.55)
    b.cbox(t(x0 - 0.06), t(y0 - 0.06), t(z + ALTAR_H - 0.14), t(x1 - x0 + 0.12), t(y1 - y0 + 0.12), t(0.14), t(0.012), "marble",
           stage=0.58, tint=0.65)
    if b.detail:
        for sx in (x0 - 0.02, x1 + 0.02):  # its rolled ends (bolsters)
            b.tube_path(_T([(sx, y0 - 0.02, z + ALTAR_H + 0.06), (sx, y1 + 0.02, z + ALTAR_H + 0.06)]), t(0.08), "marble", sides=12,
                        stage=0.59)
        pts = [(x0 + 0.1 + (x1 - x0 - 0.2) * k / 20, y1 + 0.004, z + 0.55 + 0.06 * math.sin(k * 1.1)) for k in range(21)]
        b.tube_path(_T(pts), t(0.012), "black_paint", sides=4, stage=0.6)  # the ivy painted in black
        for k in range(0, 21, 2):
            p = pts[k]
            K.plate(b, [(p[0], p[1] + 0.002, p[2]), (p[0] + 0.04, p[1] + 0.002, p[2] + 0.05), (p[0], p[1] + 0.002, p[2] + 0.08),
                        (p[0] - 0.04, p[1] + 0.002, p[2] + 0.05)], (0, 1, 0), 0.003, "black_paint", stage=0.6)
    top = z + ALTAR_H
    b.prop("altar kantharos", t(x0 + 0.45), t(y0 + 0.25), t(top), t(x0 + 0.75), t(y0 + 0.55), t(top + 0.25))
    GR.kantharos(b, x0 + 0.6, y0 + 0.4, top, s=1.4)
    _grapes_on(b, rng, x1 - 0.6, (y0 + y1) / 2, top)


@makes("food")
@D.finishing
def _grapes_on(b, rng, x, y, z):
    """Bunches of grapes laid on a stone (an offering)."""
    b.prop("offered grapes", t(x - 0.25), t(y - 0.2), t(z), t(x + 0.25), t(y + 0.2), t(z + 0.14))
    for k, (dx, dy) in enumerate(((-0.12, -0.05), (0.08, 0.06), (0.1, -0.08))):
        b.lathe(t(x + dx), t(y + dy), t(z), [(t(0.012), 0), (t(0.06), t(0.03)), (t(0.055), t(0.08)), (t(0.01), t(0.12))], "grape",
                sides=10 if b.detail else 5, stage=0.95, tint=0.3 + 0.1 * k, smooth=2 if b.detail else 0,
                shape=(lambda a: 1.0 + 0.15 * abs(math.sin(3 * a))) if b.detail else None)


@makes("wine")  # a libation: the god's wine in the cups
def colossus(b, rng):
    """The great Dionysus in bronze at the entrance: on a tall pedestal, in a long robe, his right hand raised on
    the thyrsus (a fennel staff with a gilt pine cone and ribbons), the kantharos held out in his left; an ivy
    wreath on his hair."""
    cx, cy = GOD
    dw, dh = GOD_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.24, part="bronze", leaves=18)
    s = GOD_H / 1.7
    m = b.mark()
    SC.figure(b, cx, cy, z, GOD_H, robed=True, raised=True, spear=False, tint=0.4)
    hx, hy, hz = cx + 0.33 * s, cy, z + 1.84 * s  # the raised hand
    b.tube_path(_T([(hx, hy + 0.02, z + 0.02), (hx, hy + 0.02, hz + 0.75)]), t(0.035), "bronze", sides=8 if b.detail else 4,
                stage=0.92, tint=0.45)
    K.blob(b, (hx, hy + 0.02, hz + 0.86), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.11 * (1.0 + 0.35 * v), "gilt_bronze",
           rings=6 if b.detail else 3, segs=8 if b.detail else 4, stage=0.92, tint=0.55)  # the pine cone
    lx, ly, lz = cx - 0.245 * s, cy + 0.05 * s + 0.08, z + 0.9 * s + 0.1  # the left hand held out, the cup in it
    b.tube_path(_T([(cx - 0.2 * s, cy + 0.02 * s, z + 1.12 * s), (lx, ly, lz)]), t(0.05 * s), "bronze", sides=8 if b.detail else 4,
                stage=0.92, tint=0.4)
    GR.kantharos(b, lx, ly + 0.02, lz, s=2.2) if b.detail else b.lathe(
        t(lx), t(ly + 0.02), t(lz), [(t(0.06), 0), (t(0.14), t(0.2)), (t(0.0), t(0.25))], "bronze", sides=6, stage=0.92)
    if b.detail:
        for k in range(14):  # the ivy wreath on his hair
            a = 2 * math.pi * k / 14
            p0 = (cx + 0.1 * s * math.cos(a), cy + 0.1 * s * math.sin(a), z + 1.69 * s)
            p1 = (cx + 0.13 * s * math.cos(a + 0.3), cy + 0.13 * s * math.sin(a + 0.3), z + 1.72 * s)
            K.plate(b, [p0, (p1[0], p1[1], p1[2] + 0.03), p1, (p1[0], p1[1], p1[2] - 0.03)], (0, 0, 1), 0.006, "bronze", stage=0.93,
                    tint=0.35)
    b.solid_since("colossus", m)


def maenads(b, rng):
    """The two sculptures (data/gods.json `sculptures`): bronze maenads on pedestals either side of the steps, one
    with her thyrsus, one beating her tambourine over her head."""
    for k, x in enumerate(MAENADS):
        z = MO.die(b, x, MAENAD_Y, PAVE, 0.36, 0.9, meander=b.detail)
        h = 1.85
        s = h / 1.7
        m = b.mark()
        SC.figure(b, x, MAENAD_Y, z, h, robed=True, raised=True, spear=False, tint=0.42)
        hx, hz = x + 0.33 * s, z + 1.84 * s
        if k == 0:
            b.tube_path(_T([(hx, MAENAD_Y + 0.02, z + 0.02), (hx, MAENAD_Y + 0.02, hz + 0.4)]), t(0.02), "bronze",
                        sides=6 if b.detail else 4, stage=0.92)
            K.blob(b, (hx, MAENAD_Y + 0.02, hz + 0.46), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.06 * (1.0 + 0.35 * v),
                   "gilt_bronze", rings=5 if b.detail else 3, segs=6 if b.detail else 4, stage=0.92)
        else:
            K.revolve(b, (hx, MAENAD_Y - 0.03, hz + 0.08), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.17, 0.0), (0.17, 0.05), (0.0, 0.05)],
                      "bronze", sides=16 if b.detail else 6, stage=0.92, tint=0.5)  # the tambourine
        b.solid_since("maenad %d" % (k + 1), m)


@makes("plant", "food")
def pergolas(b, rng):
    """The god's vines: two pergolas on oak posts either side of the temple, their beams along y, rafters across;
    the vines climbing the posts, leaves over the rafters and hanging at the edges, bunches of grapes under them."""
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " vines")
    for n, (x0, y0, x1, y1) in enumerate(PERGOLAS):
        ys = [y0 + 0.15 + (y1 - y0 - 0.3) * k / 3 for k in range(4)]
        for px in (x0 + 0.15, x1 - 0.15):
            for py in ys:
                b.prop("pergola post", t(px - 0.1), t(py - 0.1), t(PAVE), t(px + 0.1), t(py + 0.1), t(PERGOLA_H))
                if b.detail:
                    b.log((t(px), t(py), t(PAVE)), (t(px), t(py), t(PERGOLA_H)), t(0.08), sides=8, stage=0.45, tint=0.45)
                else:  # a square post as wide as the round one and, where a vine climbs it, as the vine's spiral
                    h = 0.1 if (px, py) in ((x0 + 0.15, ys[-1]), (x1 - 0.15, ys[-1]), (x1 - 0.15, ys[0])) else 0.08
                    b.box(t(px - h), t(py - h), t(PAVE), t(2 * h), t(2 * h), t(PERGOLA_H - PAVE), "wood", stage=0.45, tint=0.45)
            b.prop("pergola beam", t(px - 0.08), t(y0), t(PERGOLA_H), t(px + 0.08), t(y1), t(PERGOLA_H + 0.16))
            b.box(t(px - 0.07), t(y0), t(PERGOLA_H), t(0.14), t(y1 - y0), t(0.16), "wood", stage=0.5, tint=0.5)
        zr = PERGOLA_H + 0.16
        b.prop("pergola rafters", t(x0), t(y0), t(zr), t(x1), t(y1), t(zr + 0.08))
        if b.detail:
            yy = y0 + 0.2
            while yy < y1 - 0.1:
                b.box(t(x0), t(yy - 0.03), t(zr), t(x1 - x0), t(0.06), t(0.08), "wood", stage=0.52, tint=0.55)
                yy += 0.5
        else:
            b.box(t(x0), t(y0), t(zr), t(x1 - x0), t(y1 - y0), t(0.06), "wood", stage=0.52, tint=0.55)
        canopy(b, g, x0, y0, x1, y1, zr + 0.08)
        for px, py in ((x0 + 0.15, ys[-1]), (x1 - 0.15, ys[-1]), (x1 - 0.15, ys[0])):  # the stems up the posts
            pts = [(px + 0.11 * math.cos(1.3 * k + n), py + 0.11 * math.sin(1.3 * k + n), PAVE + (zr - PAVE) * k / 10) for k in range(11)]
            if b.detail:  # the far view: the post's box takes the stem in
                b.tube_path(_T(pts), t(0.025), "bark", sides=6, stage=0.85)


def canopy(b, g, x0, y0, x1, y1, z):
    """The vine's leaves over a pergola's rafters, hanging down at its south and east edges; grapes under them."""
    b.prop("vine canopy", t(x0), t(y0), t(z), t(x1), t(y1), t(z + 0.16))
    if not b.detail:
        o = 0.03  # the close view's leaves reach a little past the rafters
        b.box(t(x0 - o), t(y0 - o), t(z), t(x1 - x0 + 2 * o), t(y1 - y0 + 2 * o), t(0.12), "leaves", stage=0.9, tint=0.55)
        b.box(t(x0), t(y1 - 0.08), t(z - 0.16), t(x1 - x0), t(0.08), t(0.16), "leaves", stage=0.9, tint=0.55)
        b.box(t(x1 - 0.08), t(y0), t(z - 0.16), t(0.08), t(y1 - y0 - 0.08), t(0.16), "leaves", stage=0.9, tint=0.55)
        return
    area = (x1 - x0) * (y1 - y0)
    for _ in range(int(area * 60)):
        lx, ly = g.uniform(x0 + 0.03, x1 - 0.03), g.uniform(y0 + 0.03, y1 - 0.03)
        lz = z + g.uniform(-0.02, 0.1)
        tip = (lx + g.uniform(-0.14, 0.14), ly + g.uniform(-0.14, 0.14), lz + g.uniform(-0.03, 0.06))
        b.strand((t(lx), t(ly), t(lz)), tuple(t(v) for v in tip), t(g.uniform(0.1, 0.14)), "leaves", stage=0.9,
                 tint=0.45 + g.uniform(-0.15, 0.3))
    for _ in range(int((x1 - x0 + y1 - y0) * 14)):  # hanging at the south and east edges, toward the camera
        if g.random() < (x1 - x0) / (x1 - x0 + y1 - y0):
            lx, ly = g.uniform(x0 + 0.05, x1 - 0.05), y1 - g.uniform(0.0, 0.12)
        else:
            lx, ly = x1 - g.uniform(0.0, 0.12), g.uniform(y0 + 0.05, y1 - 0.05)
        b.strand((t(lx), t(ly), t(z)), (t(lx), t(ly), t(z - g.uniform(0.12, 0.4))), t(0.07), "leaves", stage=0.9,
                 tint=0.5 + g.uniform(0, 0.3))
    for _ in range(int(area * 0.8)):
        gx, gy = g.uniform(x0 + 0.4, x1 - 0.4), g.uniform(y0 + 0.4, y1 - 0.4)
        b.lathe(t(gx), t(gy), t(z - 0.2), [(t(0.005), 0), (t(0.045), t(0.05)), (t(0.055), t(0.12)), (t(0.012), t(0.2))], "grape",
                sides=8, stage=0.92, tint=0.3, smooth=2, shape=lambda a: 1.0 + 0.15 * abs(math.sin(3 * a)))


@makes("wine")  # the god's wine in the krater
@D.finishing
def krater(b, rng):
    """In the south-east a great bronze krater of wine on a marble pedestal, amphorae by it."""
    kx, ky = KRATER
    b.solid("krater pedestal", t(kx - 0.4), t(ky - 0.4), t(PAVE), t(kx + 0.4), t(ky + 0.4), t(PAVE + 0.5))
    b.cbox(t(kx - 0.4), t(ky - 0.4), t(PAVE), t(0.8), t(0.8), t(0.5), t(0.012), "marble", stage=0.9, tint=0.6)
    z = PAVE + 0.5
    m = b.mark()
    b.lathe(t(kx), t(ky), t(z), [(t(0.2), 0), (t(0.12), t(0.08)), (t(0.11), t(0.2)), (t(0.3), t(0.35)), (t(0.4), t(0.62)),
                                 (t(0.44), t(0.78)), (t(0.42), t(0.8))], "bronze", sides=24 if b.detail else 8, stage=0.92, tint=0.45,
            top="wine")
    if b.detail:
        for sd in (-1, 1):  # its volute handles
            b.tube_path(_T([(kx + sd * 0.36, ky, z + 0.5), (kx + sd * 0.5, ky, z + 0.62), (kx + sd * 0.47, ky, z + 0.86),
                            (kx + sd * 0.4, ky, z + 0.8)]), t(0.025), "bronze", sides=6, stage=0.92)
    b.solid_since("krater", m)
    for k, (ax, ay) in enumerate(((18.5, 9.0), (18.75, 9.6), (16.0, 10.6))):
        D.amphora(b, ax, ay, scale=0.8, rng=rng, name="wine amphora %d" % (k + 1), z=PAVE)


@makes("plant")
def greens(b, rng):
    """Ivy on the cella's east wall, laurels in pots by the porch's steps."""
    if b.detail:
        D.ivy(b, CELLA[0] + CELLA[2], CELLA[1] + 0.3, CELLA[3] - 0.6, STYL, STYL + 2.6, rng, along_x=False, out=1)
    for px in (5.2, 14.8):
        D.potted_plant(b, px, 10.9, scale=0.75, rng=rng, z=PAVE, name="laurel %.1f" % px, bloom=None)


def build_dionysus(b, rng, room):
    b.wonk = 0.25  # the hand-made swell grows with the distance from the middle (bo_asset._wonk): 10 tiles wide, as the stadium
    paving(b, 20.0, 12.0, rng)
    krepis(b, rng)
    temple(b, rng, room, lambda bb, c: grapes_relief(bb, c))
    altar(b, rng)
    colossus(b, rng)
    maenads(b, rng)
    pergolas(b, rng)
    krater(b, rng)
    greens(b, rng)
    b.scaffold(height=t(5.6))


BUILD = {"sanctuary_dionysus": build_dionysus}
