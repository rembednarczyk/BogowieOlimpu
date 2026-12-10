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
import json
import math
import os
import random

import bo_atlantis_ae as A
import bo_detail as D
import bo_aesthetics as AE
import bo_garden as G
import bo_elite as EL
import bo_growers as GR
import bo_hermes as HE
import bo_monuments as MO
import bo_observatory as OB
import bo_palace as P
import bo_sculpt as K
import bo_sculptor as SC
from bo_asset import makes
from bo_detail import t

PAVE = 0.12  # the paving's top
TILE = 2.0  # a tile of the plot (m)
with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", "data", "gods_rules.json"), encoding="utf-8") as _f:
    # The grove's or the ore's tiles inside the plot (owner 2026-12-05): the core frees them when the sanctuary is
    # done and puts the god's vines, olive or orange trees on them, or turns them to silver or copper ore; the model
    # leaves them unpaved and empty (STYL-BUDOWLI ch. 78). (x, y): the tile along the plot's width and its depth.
    SPECIAL = {k: [tuple(c) for c in v] for k, v in json.load(_f)["sanctuary_special_tiles"].items()}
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
_COL_Y, _FRONT = COL_Y, FRONT  # the temple's own, moved by its `dy`
RISE = 0.75
OVER = 0.36
DOOR_W, DOOR_H = 1.4, 2.6
ALTAR = (8.9, 8.5, 11.1, 9.3)  # x0, y0, x1, y1
ALTAR_H = 1.0
GOD = (2.7, 9.3)  # the colossus's pedestal's middle
GOD_DIE = (0.7, 4.6)  # its half width, its height: a pillar over the town's roofs (owner 2026-12-10; 1.4 m until then)
GOD_H = 3.4
MAENADS = (6.1, 13.9)  # x of their pedestals either side of the steps
MAENAD_Y = 8.3
PERGOLAS = ((2.3, 1.0, 4.9, 7.0), (15.1, 1.0, 17.7, 7.0))  # x0, y0, x1, y1; west and east of them the vines (SPECIAL)
PERGOLA_H = 2.7
KRATER = (17.2, 9.4)


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def paving(b, w, d, rng, holes=(), bare=()):
    """The plot paved with marble slabs a metre square in rows; round the axis rhombs of porphyry and rose stone,
    a border of teal slabs along the plot's edge (STYL-BUDOWLI ch. 2, sanctuary floors). The far view: one slab.
    `holes`: the special tiles (SPECIAL) left unpaved, the ground of the map showing through. `bare`: rectangles (x0, y0,
    x1, y1, m) without slabs, over the bed, for a walled patch of earth (the hand-made unevenness of the slabs, `wonk`,
    would show them through a thin layer of earth)."""
    holes = set(holes)
    b.solid("paving", 0, 0, 0, t(w), t(d), t(PAVE), block="paving")
    for j in range(round(d / TILE)):  # the bed under the slabs, or the far view's slab, in runs round the holes
        i, n = 0, round(w / TILE)
        while i < n:
            if (i, j) in holes:
                i += 1
                continue
            k = i
            while k < n and (k, j) not in holes:
                k += 1
            if b.detail:
                b.box(t(i * TILE), t(j * TILE), 0, t((k - i) * TILE), t(TILE), t(PAVE - 0.02), "mortar", stage=0.03, tint=0.45)
            else:
                b.box(t(i * TILE), t(j * TILE), 0, t((k - i) * TILE), t(TILE), t(PAVE), "marble", stage=0.04, tint=0.55)
            i = k
    if not b.detail:
        return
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
            tint = g.uniform(0.45, 0.68)
            if (int((i + 0.5) * SLAB // TILE), int((j + 0.5) * SLAB // TILE)) in holes:
                continue
            if any(r[0] < (i + 0.5) * SLAB < r[2] and r[1] < (j + 0.5) * SLAB < r[3] for r in bare):
                continue
            b.cbox(t(i * SLAB + 0.006), t(j * SLAB + 0.006), t(PAVE - 0.02), t(SLAB - 0.012), t(SLAB - 0.012), t(0.02), t(0.005),
                   part, stage=0.05, tint=tint)


def krepis(b, rng, dx=0.0, dy=0.0):
    """The temple's three steps of marble, each a course of slabs with joints; the stylobate's top paved. `dx` moves
    the temple east from its place in the Grove of Dionysus (a wider plot), `dy` south (a deeper one)."""
    x0, y0, x1, y1 = TEMPLE
    x0, x1, y0, y1 = x0 + dx, x1 + dx, y0 + dy, y1 + dy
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


def temple(b, rng, room, pediment, dx=0.0, dy=0.0):
    """The prostyle temple on the krepis: a marble cella with its door south, a porch of four Ionic columns before
    it under a beam with a painted meander, the gold-tiled roof with its gable south, acroteria, the god's emblem in
    the pediment (`pediment(b, centre)`, gilt)."""
    x, y, w, d = CELLA
    x += dx
    y += dy
    COL_Y, FRONT = _COL_Y + dy, _FRONT + dy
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


def altar(b, rng, dx=0.0, offering=None, ivy=True, dy=0.0):
    """The long altar on the axis in front of the steps: a marble foot, a body of blue-grey stone (with a frieze of
    painted ivy for Dionysus), a marble top with its rolled ends; the god's offering on it (`offering(b, rng, x0,
    y0, x1, y1, top)`)."""
    x0, y0, x1, y1 = ALTAR
    x0, x1, y0, y1 = x0 + dx, x1 + dx, y0 + dy, y1 + dy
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
    if b.detail and ivy:
        pts = [(x0 + 0.1 + (x1 - x0 - 0.2) * k / 20, y1 + 0.004, z + 0.55 + 0.06 * math.sin(k * 1.1)) for k in range(21)]
        b.tube_path(_T(pts), t(0.012), "black_paint", sides=4, stage=0.6)  # the ivy painted in black
        for k in range(0, 21, 2):
            p = pts[k]
            K.plate(b, [(p[0], p[1] + 0.002, p[2]), (p[0] + 0.04, p[1] + 0.002, p[2] + 0.05), (p[0], p[1] + 0.002, p[2] + 0.08),
                        (p[0] - 0.04, p[1] + 0.002, p[2] + 0.05)], (0, 1, 0), 0.003, "black_paint", stage=0.6)
    if offering:
        offering(b, rng, x0, y0, x1, y1, z + ALTAR_H)


@makes("wine")  # a libation: the god's wine in the cup
def wine_offering(b, rng, x0, y0, x1, y1, top):
    """Dionysus's: a kantharos of wine and bunches of grapes."""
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
        cx, cy, cw, cd = LOFTY["CELLA"]
        st = PAVE + LOFTY["STEPS"] * LOFTY["STEP_H"]
        D.ivy(b, cx + cw, cy + 0.3, cd - 0.6, st, st + 2.6, rng, along_x=False, out=1)
    for px in (5.2, 14.8):
        D.potted_plant(b, px, 10.9, scale=0.75, rng=rng, z=PAVE, name="laurel %.1f" % px, bloom=None)


def build_dionysus(b, rng, room):
    b.wonk = 0.25  # the hand-made swell grows with the distance from the middle (bo_asset._wonk): 10 tiles wide, as the stadium
    paving(b, 20.0, 12.0, rng, SPECIAL["sanctuary_dionysus"])
    with _level(**LOFTY):
        krepis(b, rng)
        temple(b, rng, room, lambda bb, c: grapes_relief(bb, c))
    altar(b, rng, offering=wine_offering)
    colossus(b, rng)
    maenads(b, rng)
    pergolas(b, rng)
    krater(b, rng)
    greens(b, rng)
    temenos(b, rng, 20.0, 12.0)
    scaffolds(b, [(LOFTY["TEMPLE"], LOFTY_H)] + [(pg, PERGOLA_H + 0.6) for pg in PERGOLAS]
              + [((GOD[0] - 0.9, GOD[1] - 0.9, GOD[0] + 0.9, GOD[1] + 0.9), GOD_DIE[1] + GOD_H + 0.4)])


def scaffolds(b, parts, dx=0.0, bases=None):
    """A scaffold round each building of the sanctuary (owner 2026-12-05: "każdy budynek w danej świątyni powinien
    dostać swoje rusztowanie"): the temple, the stoas or pergolas, the colossus on its pedestal; `parts` the
    (x0, y0, x1, y1) of each and its height (m). The paving, the altar and the small statues go up without one."""
    for k, ((x0, y0, x1, y1), h) in enumerate(parts):  # `bases`: the floor of each (m, a terrace), else the ground
        b.scaffold(height=t(h), area=(t(x0 - 0.2), t(y0 - 0.2), t(x1 + 0.2), t(y1 + 0.2)), base=t(bases[k]) if bases else 0.0)



# The god's colours in the sanctuary (owner 2026-12-10): no terracotta, the houses' roof, anywhere in it; the temple
# gold, the stoas, the porticoes and the gateway in the god's tiles, the precinct's wall with a band of his colour.
ROOF, BAND = "roof_tile", "blue_paint"  # set for each sanctuary by `STYLE` (BUILD)
STYLE = {"sanctuary_dionysus": ("roof_patina", "porphyry"), "sanctuary_hermes": ("roof_patina", "blue_paint"),
         "sanctuary_aphrodite": ("roof_turquoise", "rose_stone"), "sanctuary_ares": ("roof_brown", "red_paint"),
         "sanctuary_hephaestus": ("roof_slate", "porphyry"), "sanctuary_artemis": ("roof_slate", "teal_stone"),
         "sanctuary_apollo": ("roof_gold", "rose_stone"), "sanctuary_athena": ("roof_patina", "green_stone"),
         "sanctuary_atlas": ("roof_turquoise", "orichalc"), "sanctuary_demeter": ("roof_brown", "ochre"),
         "sanctuary_hera": ("roof_turquoise", "teal_stone"), "sanctuary_hades": ("roof_slate", "black_marble"),
         "sanctuary_poseidon": ("roof_turquoise", "blue_paint"), "sanctuary_zeus": ("roof_slate", "blue_paint"),
         "sanctuary_poseidon_citadel": ("roof_turquoise", "blue_paint")}
TEMENOS_H = 2.0  # the sacred precinct's wall over the paving (owner 2026-12-10: the sanctuaries stand out of the town)
TEMENOS_T = 0.45


def temenos(b, rng, w, d, gate=None, band=None, roof=None, gate_w=3.2, gate_d=1.9, col_h=4.2, z=None):
    """The wall of the sacred precinct (temenos, owner 2026-12-10: "zdecydowanie mają się wyróżniać na tle miasta")
    round the plot's edge: courses of marble blocks, a course painted in the god's colour (`band`, STYLE) under a
    marble coping with a white meander on it, outward; in the south wall the gateway (propylon) on the plot's axis,
    or at each x of `gate` (a tuple): two marble piers ending the wall, two Doric columns between them under a beam,
    its gable south roofed in the god's tiles (`roof`), `gate_d` deep into the plot. `z` the wall's foot."""
    z = PAVE if z is None else z
    gates = (w / 2,) if gate is None else (gate if isinstance(gate, tuple) else (gate,))
    band, roof = band or BAND, roof or ROOF
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " temenos")
    th, h = TEMENOS_T, TEMENOS_H
    hb = h - 0.42  # the ashlar under the band and the coping
    runs = [(0.0, 0.0, w, th, True, False), (0.0, th, th, d - th, False, False), (w - th, th, th, d - th, False, True)]
    x = th
    for gx in sorted(gates):  # the south wall between the gateways' piers
        runs.append((x, d - th, gx - gate_w / 2 - 0.6 - x, th, True, True))
        x = gx + gate_w / 2 + 0.6
    runs.append((x, d - th, w - th - x, th, True, True))
    for x, y, rw, rd, along, seen in runs:
        _ashlar(b, g, x, y, rw, rd, z, hb, (0.04, 0.1), along, block="temenos")
        b.solid("temenos band", t(x), t(y), t(z + hb), t(x + rw), t(y + rd), t(z + h), block="temenos")
        b.cbox(t(x), t(y), t(z + hb), t(rw), t(rd), t(0.28), t(0.01), band, stage=0.11, tint=0.55)
        b.cbox(t(x - (0.04 if x > 0 else 0)), t(y - (0.04 if y > 0 else 0)), t(z + hb + 0.28),
               t(rw + (0.04 if x > 0 else 0) + (0.04 if x + rw < w else 0)), t(rd + (0.04 if y > 0 else 0) + (0.04 if y + rd < d else 0)),
               t(0.14), t(0.01), "marble", stage=0.12, tint=0.65)
        if b.detail and seen:  # the meander on the faces the camera sees: east, south
            if along:
                D.meander(b, x + 0.08, y + rd + 0.004, rw - 0.16, z + hb + 0.06, along_x=True, outward=1, unit=0.07,
                          part="white_paint", stage=0.12)
            else:
                D.meander(b, x + rw + 0.004, y + 0.08, rd - 0.16, z + hb + 0.06, along_x=False, outward=1, unit=0.07,
                          part="white_paint", stage=0.12)
    for gate in gates:
        _propylon(b, rng, gate, d, band, roof, gate_w, gate_d, col_h, z)


def _propylon(b, rng, gate, d, band, roof, gate_w, gate_d, col_h, z):
    """A gateway of the precinct's wall (temenos)."""
    gx0, gx1 = gate - gate_w / 2, gate + gate_w / 2
    y1, y0 = d, d - gate_d
    for px in (gx0 - 0.6, gx1):  # the piers, as deep as the gateway
        b.solid("propylon pier", t(px), t(y0), t(z), t(px + 0.6), t(y1), t(z + col_h + 0.5), block="propylon")
        b.cbox(t(px), t(y0), t(z), t(0.6), t(gate_d), t(col_h), t(0.012), "marble", stage=0.4, tint=0.6)
        b.cbox(t(px - 0.03), t(y0 - 0.03), t(z + col_h - 0.3), t(0.66), t(gate_d + 0.03), t(0.3), t(0.012), band, stage=0.42,
               tint=0.55)
    for cx in (gate - gate_w / 6, gate + gate_w / 6):
        D.doric_column(b, cx, y1 - min(0.45, gate_d / 2), z, col_h, radius=0.24, stage=0.45, group="propylon")
    zb = z + col_h
    b.solid("propylon beam", t(gx0 - 0.6), t(y0), t(zb), t(gx1 + 0.6), t(y1), t(zb + 0.5), block="propylon")
    b.cbox(t(gx0 - 0.6), t(y0), t(zb), t(gate_w + 1.2), t(gate_d), t(0.5), t(0.012), "marble", stage=0.5, tint=0.62)
    if b.detail:
        import bo_materials as BM  # the meander is paint: the band's colour when it is a coat, else red
        paint = band if BM.MATERIALS.get(band, {}).get("coat") else "red_paint"
        D.meander(b, gx0 - 0.5, y1 + 0.004, gate_w + 1.0, zb + 0.12, along_x=True, outward=1, unit=0.08, part=paint, stage=0.52)
    o = min(0.3, gate_d / 4)
    D.tiled_roof(b, gx0 - 0.6 + o, y0 + o, gate_w + 1.2 - 2 * o, gate_d - 2 * o, zb + 0.5, 0.8, rng, along_x=False, overhang=o,
                 antefix=True, gable="marble", stage=(0.6, 0.7), tiles=roof)
    if b.detail:
        D.acroteria(b, gx0 - 0.6 + o, y0 + o, gate_w + 1.2 - 2 * o, gate_d - 2 * o, zb + 0.5, 0.8 * D.ROOF_STEEP, o, size=0.3,
                    along_x=False)


# --- Hermes' Refuge (12 x 6 tiles, 24 x 12 m) --------------------------------------------------------------------
# Hermes (common knowledge): the messenger, the god of roads, travellers, merchants and herdsmen; the caduceus
# (a herald's staff with two snakes and wings), the winged cap and sandals; the herms (square pillars with his
# bearded head) at doors and crossroads; the heaps of stones travellers added by the road (hermaion). The plot: the
# temple of the Grove moved to the middle (HX east), a stoa for travellers either side of it, the altar with a
# libation bowl and a censer, two marble herms by the steps (the two sculptures), the bronze Hermes in flight
# (bo_hermes.py) on the great pedestal at the entrance in the south-west, the travellers' cairn in the south-east.

HX = 2.0  # the temple, the altar, the steps' herms east of their places in the Grove (24 m wide, the middle at 12)
STOAS = ((0.6, 0.8, 6.6, 5.6), (17.4, 0.8, 23.4, 5.6))  # x0, y0, x1, y1
STOA_H = 3.0  # the stoa's walls over the paving, under the roof
CAIRN = (21.4, 9.6)


@D.finishing
def caduceus_relief(b, c):
    """A gilt caduceus on the pediment's face: the staff, two snakes wound round it face to face, wings at its top."""
    x, y, z = c
    b.prop("pediment caduceus", t(x - 0.3), t(y), t(z - 0.36), t(x + 0.3), t(y + 0.1), t(z + 0.3))
    if not b.detail:
        b.box(t(x - 0.12), t(y), t(z - 0.33), t(0.24), t(0.06), t(0.58), "gilt_bronze", stage=0.9)
        return
    yy = y + 0.03
    b.tube_path(_T([(x, yy, z - 0.33), (x, yy, z + 0.22)]), t(0.018), "gilt_bronze", sides=8, stage=0.9)
    b.lathe(t(x), t(yy - 0.03), t(z + 0.2), [(t(0.0), 0), (t(0.035), t(0.02)), (t(0.03), t(0.06)), (t(0.0), t(0.07))], "gilt_bronze",
            sides=10, stage=0.9)
    for sd in (-1, 1):  # the two snakes
        pts = [(x + sd * 0.07 * math.sin(math.pi * k / 4) * (1.0 - 0.3 * k / 12), yy + 0.01, z - 0.3 + 0.042 * k) for k in range(13)]
        pts.append((x + sd * 0.06, yy + 0.01, z + 0.25))
        b.tube_path(_T(pts), t(0.013), "gilt_bronze", sides=6, stage=0.9)
        K.plate(b, [(x + sd * 0.03, yy + 0.01, z + 0.16), (x + sd * 0.28, yy + 0.01, z + 0.27), (x + sd * 0.24, yy + 0.01, z + 0.2),
                    (x + sd * 0.2, yy + 0.01, z + 0.15), (x + sd * 0.05, yy + 0.01, z + 0.12)], (0, 1, 0), 0.012, "gilt_bronze",
                stage=0.9, tint=0.6)  # a wing


def libation_offering(b, rng, x0, y0, x1, y1, top):
    """Hermes's: a bronze libation bowl (phiale) and a bronze censer (thymiaterion) on its stand."""
    px, py = x0 + 0.6, (y0 + y1) / 2
    b.prop("altar phiale", t(px - 0.16), t(py - 0.16), t(top), t(px + 0.16), t(py + 0.16), t(top + 0.05))
    b.lathe(t(px), t(py), t(top), [(t(0.04), 0), (t(0.12), t(0.02)), (t(0.15), t(0.04)), (t(0.14), t(0.045))], "bronze",
            sides=20 if b.detail else 8, stage=0.95, tint=0.5)
    cx = x1 - 0.6
    b.prop("altar censer", t(cx - 0.13), t(py - 0.13), t(top), t(cx + 0.13), t(py + 0.13), t(top + 0.55))
    b.lathe(t(cx), t(py), t(top), [(t(0.12), 0), (t(0.1), t(0.03)), (t(0.025), t(0.06)), (t(0.02), t(0.42)), (t(0.05), t(0.44)),
                                   (t(0.11), t(0.5)), (t(0.1), t(0.55)), (t(0.0), t(0.55))], "bronze",
            sides=16 if b.detail else 6, stage=0.95, tint=0.45)


def hermes_colossus(b, rng, s=1.8):
    """The great Hermes in flight in bronze (bo_hermes.py, `s` times life size) on the tall pedestal at the entrance."""
    cx, cy = GOD[0] + 0.3, GOD[1]
    dw, dh = GOD_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.24, part="bronze", leaves=18)
    m = b.mark()
    HE.hermes(b, cx, cy, z, s=s, yaw=0.5)
    b.solid_since("colossus", m)


def herms(b, rng):
    """The two sculptures (data/gods.json `sculptures`): marble herms either side of the steps, facing the way in."""
    for x in MAENADS:
        EL.herm(b, x + HX, MAENAD_Y, z=PAVE, yaw=0.0)


def _ashlar(b, g, x, y, w, d, z, h, stage, along_x, block=None):
    """A wall of marble blocks in courses, the joints of each course over the middles of the one under it."""
    b.solid("stoa wall", t(x), t(y), t(z), t(x + w), t(y + d), t(z + h), block=block)
    if not b.detail:
        b.box(t(x), t(y), t(z), t(w), t(d), t(h), "marble", stage=stage[0], tint=0.55)
        return
    length = w if along_x else d
    rows = max(1, round(h / 0.4))
    ch = h / rows
    st = stage
    for r in range(rows):
        stage = st[0] + (st[1] - st[0]) * r / max(rows - 1, 1)  # course by course
        s = 0.0 if r % 2 == 0 else -0.4
        while s < length - 1e-6:
            a, e = max(s, 0.0), min(s + g.uniform(0.7, 0.95), length)
            if length - e < 0.25:
                e = length
            if along_x:
                b.cbox(t(x + a + 0.004), t(y), t(z + r * ch + 0.004), t(e - a - 0.008), t(d), t(ch - 0.008), t(0.012), "marble",
                       stage=stage, tint=g.uniform(0.5, 0.68))
            else:
                b.cbox(t(x), t(y + a + 0.004), t(z + r * ch + 0.004), t(w), t(e - a - 0.008), t(ch - 0.008), t(0.012), "marble",
                       stage=stage, tint=g.uniform(0.5, 0.68))
            s = e


def _wall_ends(b, x0, y0, x1, y1, height, finial, name):
    """Both free ends of a wall along x (x0..x1, y0..y1, `height` over the paving) end in an ornamented pier (R-022)."""
    w, dd = 0.6, (y1 - y0) + 0.2
    for k, px in enumerate((x0 - w + 0.05, x1 - 0.05)):
        D.wall_end(b, px, y0 - 0.1, w, dd, PAVE, height + 0.3, finial=finial, name="%s end %d" % (name, k + 1))


def stoas(b, rng, rects=None, tiles=None):
    """A stoa for travellers either side of the temple: marble walls north, west and east, open to the south on
    three Doric columns under a beam, a tiled roof with its ridge along x, a boarded ceiling; a marble bench along
    the back wall."""
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " stoas")
    for n, (x0, y0, x1, y1) in enumerate(rects or STOAS):
        w, d, th = x1 - x0, y1 - y0, 0.4
        z1 = PAVE + STOA_H
        _ashlar(b, g, x0, y0, w, th, PAVE, STOA_H, (0.2, 0.45), True, block="stoa %d" % n)
        for sx in (x0, x1 - th):
            _ashlar(b, g, sx, y0 + th, th, d - th, PAVE, STOA_H, (0.2, 0.45), False, block="stoa %d" % n)
        for k in (1, 2, 3):
            D.doric_column(b, x0 + w * k / 4, y1 - 0.25, PAVE, STOA_H - 0.35, radius=0.17, stage=0.5, group="stoa %d" % n)
        b.solid("stoa beam", t(x0), t(y1 - 0.5), t(z1 - 0.35), t(x1), t(y1), t(z1), block="stoa %d" % n)
        b.cbox(t(x0), t(y1 - 0.5), t(z1 - 0.35), t(w), t(0.5), t(0.35), t(0.012), "marble", stage=0.6, tint=0.6)
        b.solid("stoa ceiling", t(x0), t(y0), t(z1 - 0.1), t(x1), t(y1 - 0.5), t(z1), block="stoa %d" % n)  # it bears on the walls
        b.box(t(x0 + th), t(y0 + th), t(z1 - 0.1), t(w - 2 * th), t(d - th - 0.5), t(0.1), "dark_wood", stage=0.62, tint=0.45)
        if b.detail:
            D.meander(b, x0 + 0.1, y1 + 0.005, w - 0.2, z1 - 0.28, along_x=True, outward=1, unit=0.07, part="red_paint", stage=0.62)
        D.tiled_roof(b, x0, y0, w, d, z1, 0.6, rng, along_x=True, overhang=0.3, antefix=True, gable="marble", stage=(0.7, 0.95),
                     tiles=tiles or ROOF)
        b.solid("stoa bench", t(x0 + 0.6), t(y0 + th), t(PAVE), t(x1 - 0.6), t(y0 + th + 0.45), t(PAVE + 0.45))
        b.cbox(t(x0 + 0.6), t(y0 + th), t(PAVE + 0.33), t(w - 1.2), t(0.45), t(0.12), t(0.012), "marble", stage=0.65, tint=0.62)
        for lx in (x0 + 0.75, (x0 + x1) / 2, x1 - 0.95):
            b.cbox(t(lx), t(y0 + th + 0.05), t(PAVE), t(0.2), t(0.35), t(0.33), t(0.01), "marble", stage=0.65, tint=0.55)
        travellers(b, rng, x0, y0 + th, x1, n)


@makes("cloth")
@D.finishing
def travellers(b, rng, x0, y0, x1, n):
    """What travellers left in the stoa: a bundle on the bench, an amphora by it, a staff leant on the wall."""
    bx = x0 + 1.4 if n == 0 else x1 - 1.6
    D.sack(b, bx, y0 + 0.22, scale=0.5, rng=rng, name="bundle %d" % n, z=PAVE + 0.45)
    D.amphora(b, x0 + 3.6, y0 + 0.75, scale=0.7, rng=rng, name="stoa amphora %d" % n, z=PAVE)
    sx = x0 + 2.4
    b.prop("staff %d" % n, t(sx - 0.03), t(y0 + 0.02), t(PAVE + 0.45), t(sx + 0.03), t(y0 + 0.5), t(PAVE + 1.85))
    b.tube_path(_T([(sx, y0 + 0.46, PAVE + 0.45), (sx, y0 + 0.05, PAVE + 1.82)]), t(0.02), "wood", sides=6 if b.detail else 4,
                stage=0.96, tint=0.4)


def cairn(b, rng):
    """The travellers' heap of stones (hermaion) by the way in, each passer-by adding one."""
    cx, cy = CAIRN
    r, h = 0.95, 0.75
    b.solid("cairn", t(cx - r * 0.7), t(cy - r * 0.7), t(PAVE), t(cx + r * 0.7), t(cy + r * 0.7), t(PAVE + h * 0.6))
    if not b.detail:
        b.lathe(t(cx), t(cy), t(PAVE), [(t(r), 0), (t(r * 0.7), t(h * 0.45)), (t(r * 0.25), t(h * 0.9)), (t(0.0), t(h))], "stone_cool",
                sides=8, stage=0.96, tint=0.4)
        return
    b.lathe(t(cx), t(cy), t(PAVE), [(t(r * 0.85), 0), (t(r * 0.55), t(h * 0.45)), (t(r * 0.15), t(h * 0.85)), (t(0.0), t(h * 0.88))],
            "stone_cool", sides=16, stage=0.96, tint=0.3)  # the heap's core, under the stones
    g = random.Random(b.name.replace("_ruin", "") + " cairn")
    for k in range(70):
        a, f = g.uniform(0, 2 * math.pi), math.sqrt(g.random())
        d = r * 0.92 * f
        top = h * max(0.0, 1.0 - d / r) * 0.95
        sz = g.uniform(0.08, 0.14)
        sx, sy = cx + d * math.cos(a), cy + d * math.sin(a)
        K.blob(b, (sx, sy, PAVE + max(top - sz * 0.3, sz * 0.5)), (math.cos(a), math.sin(a), 0), (0, 0, 1), (-math.sin(a), math.cos(a), 0),
               lambda u, v, w, sz=sz: sz * (1.0 - 0.25 * abs(v)), "stone_cool" if k % 3 else "stone", rings=4, segs=6, stage=0.96,
               tint=g.uniform(0.2, 0.6))  # fieldstones, grey and pale


@makes("plant")
def hermes_greens(b, rng):
    """Laurels in pots by the porch's steps."""
    for px in (5.2 + HX, 14.8 + HX):
        D.potted_plant(b, px, 10.9, scale=0.75, rng=rng, z=PAVE, name="laurel %.1f" % px, bloom=None)


# The lofty temple (owner 2026-12-10): on a krepis of four 0.4 m steps, its walls 7.4 m, its ridge about 10.6 m over
# the paving, half again a house of the seventh level (7.4 m); the colossus on a pillar over the town's roofs.
LOFTY = dict(STEPS=4, STEP_H=0.4, TEMPLE=(5.1, 0.5, 14.9, 7.8), CELLA=(6.3, 1.6, 7.4, 3.3), WALL_H=7.4, BEAM=0.7, COL_R=0.4,
             _COL_Y=6.1, _FRONT=6.6, RISE=0.95, OVER=0.5, DOOR_W=2.2, DOOR_H=4.4)
LOFTY_H = 11.2  # the lofty temple's scaffold: its ridge (about 10.6 m) and a little


def build_hermes(b, rng, room):
    b.wonk = 0.25  # the hand-made swell grows with the distance from the middle (bo_asset._wonk): 12 tiles wide
    paving(b, 24.0, 12.0, rng)
    with _level(**LOFTY):
        krepis(b, rng, dx=HX)
        temple(b, rng, room, lambda bb, c: caduceus_relief(bb, c), dx=HX)
        ridge = TOP + RISE * D.ROOF_STEEP
    altar(b, rng, dx=HX, offering=libation_offering, ivy=False)
    with _level(GOD_DIE=(0.8, 5.2)):  # a pillar, as the victories set up on columns
        hermes_colossus(b, rng)
        gdie = GOD_DIE
    herms(b, rng)
    stoas(b, rng)
    cairn(b, rng)
    hermes_greens(b, rng)
    temenos(b, rng, 24.0, 12.0)
    gx, gy = GOD[0] + 0.3, GOD[1]
    x0, y0, x1, y1 = LOFTY["TEMPLE"]
    scaffolds(b, [((x0 + HX, y0, x1 + HX, y1), ridge + 0.6)] + [(st, STOA_H + 1.0) for st in STOAS]
              + [((gx - 1.0, gy - 1.0, gx + 1.0, gy + 1.0), gdie[1] + 4.7)])


# --- Aphrodite's Haven (14 x 6 tiles, 28 x 12 m) -----------------------------------------------------------------
# Aphrodite (common knowledge): the goddess of love and beauty, born of the sea's foam and carried ashore on a
# scallop shell; her doves, her myrtle and roses, the mirror, the golden apple; the Graces in her train. The plot:
# the temple of the Grove moved to the middle (AX east), a garden of roses and myrtle in four raised beds on the
# west with a dove basin where its paths cross, a round pool on the east with a great marble scallop standing at
# its back, doves on its rim; the altar with a bowl of rose petals and a censer; six marble sculptures (data/gods.json
# `sculptures`): two Graces by the steps, two at the garden's front, two at the pool's; the bronze Aphrodite holding
# out the golden apple on the great pedestal at the entrance in the south-west; a marble bench with doves under
# myrtles in the south-east.

AX = 4.0  # the temple, the altar, the steps' statues east of their places in the Grove (28 m wide, the middle at 14)
BEDS = ((1.0, 1.0, 4.5, 3.6), (5.1, 1.0, 8.6, 3.6), (1.0, 4.2, 4.5, 6.8), (5.1, 4.2, 8.6, 6.8))  # the rose garden
DOVES = (4.8, 3.9)  # the dove basin where the garden's paths cross
POOL = (23.4, 3.9, 2.4)  # cx, cy, r
POOL_RIM = PAVE + 0.45
GRACES = ((MAENADS[0] + AX, MAENAD_Y), (MAENADS[1] + AX, MAENAD_Y), (1.2, 7.7), (8.4, 7.7), (19.6, 7.7), (27.0, 7.7))
BENCH = (23.4, 26.2, 9.4)  # x0, x1, its back's y


@D.finishing
def shell_relief(b, c):
    """A gilt scallop shell on the pediment's face, its hinge down, its ribs fanned up."""
    x, y, z = c
    b.prop("pediment shell", t(x - 0.34), t(y), t(z - 0.36), t(x + 0.34), t(y + 0.1), t(z + 0.3))
    if not b.detail:
        b.box(t(x - 0.26), t(y), t(z - 0.3), t(0.52), t(0.06), t(0.5), "gilt_bronze", stage=0.9)
        return
    A.scallop(b, (x, y + 0.012, z - 0.3), 0.55, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), part="gilt_bronze", tint=0.6,
              amax=75, back=0.01, stage=0.9)


@makes("plant")
def rose_offering(b, rng, x0, y0, x1, y1, top):
    """Aphrodite's: a bronze bowl heaped with rose petals and a bronze censer on its stand."""
    px, py = x0 + 0.6, (y0 + y1) / 2
    b.prop("altar bowl", t(px - 0.17), t(py - 0.17), t(top), t(px + 0.17), t(py + 0.17), t(top + 0.09))
    b.lathe(t(px), t(py), t(top), [(t(0.05), 0), (t(0.13), t(0.03)), (t(0.16), t(0.06)), (t(0.15), t(0.065))], "bronze",
            sides=20 if b.detail else 8, stage=0.95, tint=0.5)
    b.lathe(t(px), t(py), t(top + 0.03), [(t(0.14), 0), (t(0.1), t(0.04)), (t(0.0), t(0.055))], "flower_red",
            sides=16 if b.detail else 6, stage=0.96, tint=0.5, shape=(lambda a: 1.0 + 0.08 * math.sin(7 * a)) if b.detail else None)
    cx = x1 - 0.6
    b.prop("altar censer", t(cx - 0.13), t(py - 0.13), t(top), t(cx + 0.13), t(py + 0.13), t(top + 0.55))
    b.lathe(t(cx), t(py), t(top), [(t(0.12), 0), (t(0.1), t(0.03)), (t(0.025), t(0.06)), (t(0.02), t(0.42)), (t(0.05), t(0.44)),
                                   (t(0.11), t(0.5)), (t(0.1), t(0.55)), (t(0.0), t(0.55))], "bronze",
            sides=16 if b.detail else 6, stage=0.95, tint=0.45)


def aphrodite_colossus(b, rng):
    """The great Aphrodite in bronze at the entrance: on a tall pedestal with a myrtle wreath in relief, in a long
    robe, her left hand held out with the golden apple in it."""
    cx, cy = GOD
    dw, dh = GOD_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.24, part="bronze", leaves=18)
    s = GOD_H / 1.7
    m = b.mark()
    SC.figure(b, cx, cy, z, GOD_H, robed=True, raised=False, spear=False, tint=0.42)
    lx, ly, lz = cx - 0.27 * s, cy + 0.16 * s, z + 1.0 * s  # the left hand held out, the apple on its palm
    b.tube_path(_T([(cx - 0.2 * s, cy + 0.02 * s, z + 1.12 * s), (lx, ly, lz)]), t(0.05 * s), "bronze", sides=8 if b.detail else 4,
                stage=0.92, tint=0.4)
    K.blob(b, (lx, ly + 0.02, lz + 0.11), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.1 * (1.0 - 0.15 * v * v), "gilt_bronze",
           rings=8 if b.detail else 4, segs=10 if b.detail else 5, stage=0.93, tint=0.6)
    b.solid_since("colossus", m)


def graces(b, rng):
    """The six sculptures (data/gods.json `sculptures`): marble Graces and nymphs on pedestals, robed; three hold up
    a bronze mirror, three stand with their arms down."""
    for k, (x, y) in enumerate(GRACES):
        z = MO.die(b, x, y, PAVE, 0.36, 0.9, meander=b.detail)
        h = 1.85
        s = h / 1.7
        m = b.mark()
        SC.figure(b, x, y, z, h, part="marble", robed=True, raised=k % 2 == 0, spear=False, tint=0.62)
        if k % 2 == 0:  # the mirror held up: a bronze disc on a short handle
            hx, hz = x + 0.33 * s, z + 1.84 * s
            b.tube_path(_T([(hx, y + 0.02, hz - 0.02), (hx, y + 0.02, hz + 0.12)]), t(0.015), "bronze", sides=6 if b.detail else 4,
                        stage=0.92)
            K.revolve(b, (hx, y - 0.0, hz + 0.24), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.12, 0.0), (0.12, 0.02), (0.0, 0.02)], "bronze",
                      sides=16 if b.detail else 6, stage=0.92, tint=0.6)
        b.solid_since("grace %d" % (k + 1), m)


@makes("plant")
def rose_garden(b, rng):
    """Four raised beds of red and white roses with myrtle at their corners, paths of the paving between them; a
    marble dove basin where the paths cross."""
    for k, (x0, y0, x1, y1) in enumerate(BEDS):
        rim = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        G.flower_bed(b, [rim], rim, PAVE, rng, ("flower_red", "flower_white", "flower_red"),
                     shrubs=((x0 + 0.4, y0 + 0.4, 0.6, "myrtle"), (x1 - 0.4, y1 - 0.4, 0.6, "myrtle")), name="rose bed %d" % (k + 1))
    dove_basin(b, rng, *DOVES)


@makes("water")
def dove_basin(b, rng, cx, cy):
    """A shallow marble bowl of water on a slender stem, two marble doves on its lip (as the bird basin)."""
    z = PAVE
    b.solid("dove basin foot", t(cx - 0.25), t(cy - 0.25), t(z), t(cx + 0.25), t(cy + 0.25), t(z + 0.7))
    b.lathe(t(cx), t(cy), t(z), [(t(0.25), 0), (t(0.25), t(0.06)), (t(0.1), t(0.12)), (t(0.07), t(0.45)), (t(0.1), t(0.62)),
                                 (t(0.12), t(0.7)), (t(0.0), t(0.7))], "marble", sides=20 if b.detail else 6, stage=0.6, tint=0.6,
            smooth=2 if b.detail else 0)
    z += 0.7
    rb, zr = 0.5, z + 0.12
    b.solid("dove basin bowl", t(cx - rb), t(cy - rb), t(z), t(cx + rb), t(cy + rb), t(zr))
    b.lathe(t(cx), t(cy), t(z), [(t(0.12), 0), (t(0.36), t(0.05)), (t(rb), t(0.1)), (t(rb), t(0.12)), (t(rb - 0.04), t(0.12)),
                                 (t(rb - 0.06), t(0.08)), (t(0.0), t(0.07))], "marble", sides=28 if b.detail else 8, stage=0.62,
            tint=0.65)
    A.pool_face(b, cx, cy, rb - 0.06, zr - 0.025, n=24 if b.detail else 8)
    m = b.mark()
    A.dove(b, cx + 0.38, cy + 0.22, zr, math.pi + 0.5, beak="rose_stone")
    A.dove(b, cx - 0.36, cy - 0.26, zr, 0.6, beak="rose_stone")
    b.solid_since("basin doves", m)


@makes("water")
def shell_pool(b, rng):
    """The round pool of the foam-born goddess: a marble basin with a turquoise band, water in it, a great marble
    scallop standing open at its back facing the way in; marble doves on its rim."""
    cx, cy, r = POOL
    A.basin(b, "pool", cx, cy, r, PAVE, POOL_RIM, wall=0.12, part="marble", tint=0.6)
    A.pool_face(b, cx, cy, r - 0.12, POOL_RIM - 0.08, n=32 if b.detail else 10)
    m = b.mark()
    hz = POOL_RIM - 0.08
    b.lathe(t(cx), t(cy - r + 0.75), t(PAVE + 0.06), [(t(0.32), 0), (t(0.3), t(0.08)), (t(0.24), t(0.12)), (t(0.24), t(hz - PAVE - 0.06 + 0.12)),
                                                      (t(0.3), t(hz - PAVE - 0.06 + 0.16)), (t(0.0), t(hz - PAVE - 0.06 + 0.16))],
            "marble", sides=20 if b.detail else 6, stage=0.6, tint=0.6)  # its foot standing in the water
    A.scallop(b, (cx, cy - r + 0.62, hz + 0.16), 1.55, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), part="marble", tint=0.72,
              amax=78, back=0.04, stage=0.7)
    b.solid_since("great scallop", m)
    m = b.mark()
    for k, a in enumerate((0.35, 0.75, 2.55)):  # doves on the rim, toward the camera
        A.dove(b, cx + (r - 0.06) * math.cos(a), cy + (r - 0.06) * math.sin(a), POOL_RIM, a + math.pi * 0.5 + 0.4 * k, beak="rose_stone")
    b.solid_since("pool doves", m)


@makes("plant")
def aphrodite_greens(b, rng):
    """Myrtle in pots by the porch's steps; in the south-east a marble bench under two myrtles, two doves on it."""
    for px in (5.2 + AX, 14.8 + AX):
        D.potted_plant(b, px, 10.9, scale=0.75, rng=rng, z=PAVE, name="myrtle pot %.1f" % px, bloom=None)
    x0, x1, by = BENCH
    AE.marble_bench(b, x0, x1, by, PAVE, rng, name="bench")
    for k, sx in enumerate((x0 - 0.55, x1 + 0.55)):
        G.shrub(b, sx, by + 0.25, PAVE, 0.85, "myrtle", rng, name="myrtle %d" % (k + 1))
    m = b.mark()
    A.dove(b, x0 + 0.8, by + 0.2, PAVE + 0.45, 0.3, beak="rose_stone")
    A.dove(b, x1 - 0.7, by + 0.25, PAVE + 0.45, math.pi - 0.4, beak="rose_stone")
    b.solid_since("bench doves", m)


def build_aphrodite(b, rng, room):
    b.wonk = 0.2  # the hand-made swell grows with the distance from the middle (bo_asset._wonk): 14 tiles wide
    paving(b, 28.0, 12.0, rng)
    with _level(**LOFTY):
        krepis(b, rng, dx=AX)
        temple(b, rng, room, lambda bb, c: shell_relief(bb, c), dx=AX)
    altar(b, rng, dx=AX, offering=rose_offering, ivy=False)
    aphrodite_colossus(b, rng)
    graces(b, rng)
    rose_garden(b, rng)
    shell_pool(b, rng)
    aphrodite_greens(b, rng)
    x0, y0, x1, y1 = LOFTY["TEMPLE"]
    temenos(b, rng, 28.0, 12.0)
    scaffolds(b, [((x0 + AX, y0, x1 + AX, y1), LOFTY_H)]
              + [((GOD[0] - 0.9, GOD[1] - 0.9, GOD[0] + 0.9, GOD[1] + 0.9), GOD_DIE[1] + GOD_H + 0.4)])


# --- The sanctuary of Ares (13 x 8 tiles, 26 x 16 m) ---------------------------------------------------------------
# Ares (common knowledge): the god of war, the hoplite's god; a crested helmet, the spear and the round shield; the
# victors' trophy (tropaion) of captured arms on a trunk; the shields hung up in his temples as offerings; his
# horses and war chariot. The plot is deeper than the Grove's: the temple of the Grove moved to the middle (RX east,
# RY south); on the west a marble wall hung with bronze votive shields and before it a trophy; on the east the god's
# bronze team, two horses before his chariot, on a long pedestal; the altar with a bronze helmet and a libation
# bowl; the two sculptures (data/gods.json `sculptures`): bronze hoplites by the steps; the bronze Ares with helmet,
# spear and shield on the great pedestal at the entrance in the south-west; cypresses at the front corners.

RX, RY = 3.0, 2.0  # the temple, the altar, the steps' statues east and south of their places in the Grove (26 x 16 m)
ARES_GOD = (GOD[0] + 0.3, GOD[1] + RY + 1.0)  # the colossus's pedestal's middle, by the way in
HOPLITES = ((MAENADS[0] + RX, MAENAD_Y + RY), (MAENADS[1] + RX, MAENAD_Y + RY))
SHIELD_WALL = (0.9, 1.4, 7.7, 1.85)  # x0, y0, x1, y1
SHIELD_WALL_H = 2.3  # over the paving, its coping included
TROPHY = (4.3, 5.6)
TEAM = (19.6, 4.6, 24.6, 7.6)  # the pedestal of the god's team: x0, y0, x1, y1
TEAM_H = 0.8


def _cast(b, mark, part="bronze"):
    """Every piece built since `mark` cast in `part` (a chariot made of bronze for the god, as votive bronzes were):
    the same shapes, their material changed, their shading kept."""
    import bo_asset as BA
    u = (BA.PALETTE_INDEX[part] + 0.5) / BA.PALETTE_SIZE
    b.bm.faces.ensure_lookup_table()
    for i in range(mark, len(b.bm.faces)):
        for loop in b.bm.faces[i].loops:
            loop[b.uv].uv = (u, loop[b.uv].uv[1])


@D.finishing
def ares_relief(b, c):
    """A gilt round shield over two crossed spears on the pediment's face."""
    x, y, z = c
    b.prop("pediment arms", t(x - 0.4), t(y), t(z - 0.36), t(x + 0.4), t(y + 0.1), t(z + 0.3))
    if not b.detail:
        b.box(t(x - 0.26), t(y), t(z - 0.3), t(0.52), t(0.06), t(0.5), "gilt_bronze", stage=0.9)
        return
    for sd in (-1, 1):  # the spears, butt low on one side, the leaf-shaped head high on the other
        p0, p1 = (x - sd * 0.38, y + 0.015, z - 0.32), (x + sd * 0.3, y + 0.015, z + 0.2)
        b.tube_path(_T([p0, p1]), t(0.012), "gilt_bronze", sides=6, stage=0.9, tint=0.5)
        b.tube_path(_T([p1, (p1[0] + sd * 0.05, p1[1], p1[2] + 0.04), (p1[0] + sd * 0.09, p1[1], p1[2] + 0.07)]),
                    lambda f: t(0.026 * (1.0 - f) + 0.004), "gilt_bronze", sides=6, stage=0.9, tint=0.6)
    K.revolve(b, (x, y + 0.03, z - 0.08), (0.0, 1.0, 0.0), [(r * 0.75, h * 0.75) for r, h in MK_SHIELD], "gilt_bronze", sides=20,
              stage=0.9, tint=0.6)


MK_SHIELD = [(0.33, 0.0), (0.33, 0.02), (0.22, 0.06), (0.0, 0.08)]  # the hoplite shield's profile (bo_market SHIELD)


@makes("cloth", "hide")  # the helmet's horsehair crest, its leather lining
def arms_offering(b, rng, x0, y0, x1, y1, top):
    """Ares's: a crested bronze helmet given to the god and a bronze libation bowl."""
    import bo_market as MK
    hx, hy = x0 + 0.55, (y0 + y1) / 2
    b.prop("altar helmet", t(hx - 0.14), t(hy - 0.2), t(top), t(hx + 0.14), t(hy + 0.2), t(top + 0.5))
    MK._helmet(b, hx, hy, top, 0.5, crest="scarlet_cloth")
    px, py = x1 - 0.55, hy
    b.prop("altar bowl", t(px - 0.15), t(py - 0.15), t(top), t(px + 0.15), t(py + 0.15), t(top + 0.06))
    b.lathe(t(px), t(py), t(top), [(t(0.04), 0), (t(0.12), t(0.025)), (t(0.15), t(0.055)), (t(0.14), t(0.06))], "bronze",
            sides=20 if b.detail else 8, stage=0.95, tint=0.5)


def _armed(b, x, y, z, s, tint=0.42):
    """A crested helmet pushed up off the face, a spear's head on the raised shaft and a round shield on the left arm,
    all bronze, on a standing figure (bo_sculptor.figure, `s` its height / 1.7)."""
    fine = b.detail
    b.lathe(t(x), t(y + 0.012 * s), t(z + 1.645 * s), [(t(0.11 * s), 0), (t(0.112 * s), t(0.04 * s)), (t(0.092 * s), t(0.11 * s)),
                                                       (t(0.046 * s), t(0.15 * s)), (t(0.0), t(0.16 * s))], "bronze",
            sides=16 if fine else 6, stage=0.92, tint=tint + 0.05)
    K.blob(b, (x, y + 0.012 * s, z + 1.84 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
           lambda u, v, w, s=s: 1.0 / math.sqrt((u / (0.022 * s)) ** 2 + (v / (0.07 * s)) ** 2 + (w / (0.15 * s)) ** 2),
           "bronze", rings=6 if fine else 3, segs=8 if fine else 4, stage=0.92, tint=tint - 0.05)  # the crest
    hx, hz = x + 0.33 * s, z + 2.0 * s  # the spear's head over the raised hand's shaft
    b.tube_path(_T([(hx, y, hz - 0.01), (hx, y, hz + 0.1 * s), (hx, y, hz + 0.2 * s)]), lambda f: t((0.03 * (1.0 - f) + 0.004) * s),
                "bronze", sides=6 if fine else 3, stage=0.92, tint=tint + 0.1)
    k = 0.8 * s
    K.revolve(b, (x - 0.33 * s, y + 0.12 * s, z + 1.0 * s), (-0.5, 0.866, 0.0), [(r * k, h * k) for r, h in MK_SHIELD], "bronze",
              sides=20 if fine else 8, stage=0.92, tint=tint + 0.08)
    b.tube_path(_T([(x - 0.245 * s, y + 0.05 * s, z + 0.92 * s), (x - 0.33 * s, y + 0.12 * s, z + 1.0 * s)]), t(0.02 * s), "bronze",
                sides=6 if fine else 3, stage=0.92, tint=tint)  # the arm's band to the shield's back


def ares_colossus(b, rng):
    """The great Ares in bronze at the entrance: on a tall pedestal with a laurel wreath in relief, naked but for
    his crested helmet, the spear raised in his right hand, the round shield on his left arm."""
    cx, cy = ARES_GOD
    dw, dh = GOD_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.24, part="bronze", leaves=18)
    m = b.mark()
    SC.figure(b, cx, cy, z, GOD_H, raised=True, spear=True, tint=0.4)
    _armed(b, cx, cy, z, GOD_H / 1.7, tint=0.4)
    b.solid_since("colossus", m)


def hoplites(b, rng):
    """The two sculptures (data/gods.json `sculptures`): bronze hoplites on pedestals either side of the steps."""
    for k, (x, y) in enumerate(HOPLITES):
        z = MO.die(b, x, y, PAVE, 0.36, 0.9, meander=b.detail)
        h = 1.85
        m = b.mark()
        SC.figure(b, x, y, z, h, raised=True, spear=True, tint=0.44)
        _armed(b, x, y, z, h / 1.7, tint=0.44)
        b.solid_since("hoplite %d" % (k + 1), m)


def shield_wall(b, rng):
    """On the west a wall of marble blocks under a coping, bronze shields hung on its south face (the shields given
    to the god after a victory)."""
    import bo_market as MK
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " shield wall")
    x0, y0, x1, y1 = SHIELD_WALL
    h = SHIELD_WALL_H - 0.16
    _ashlar(b, g, x0, y0, x1 - x0, y1 - y0, PAVE, h, (0.2, 0.45), True, block="shield wall")
    b.solid("wall coping", t(x0 - 0.06), t(y0 - 0.06), t(PAVE + h), t(x1 + 0.06), t(y1 + 0.06), t(PAVE + SHIELD_WALL_H),
            block="shield wall")
    b.cbox(t(x0 - 0.06), t(y0 - 0.06), t(PAVE + h), t(x1 - x0 + 0.12), t(y1 - y0 + 0.12), t(0.16), t(0.015), "marble", stage=0.55,
           tint=0.65)
    n = 6
    for k in range(n):
        sx = x0 + 0.55 + (x1 - x0 - 1.1) * k / (n - 1)
        sz = PAVE + 1.35 + (0.12 if k % 2 else 0.0)
        b.prop("votive shield %d" % (k + 1), t(sx - 0.34), t(y1), t(sz - 0.34), t(sx + 0.34), t(y1 + 0.09), t(sz + 0.34))
        MK._shield(b, (sx, y1 + 0.002, sz), (0.0, 1.0, 0.0), 0.4 + 0.06 * (k % 3), deco=b.detail)
    _wall_ends(b, x0, y0, x1, y1, SHIELD_WALL_H, "palmette", "shield wall")


def trophy(b, rng):
    """Before the wall the victors' trophy: captured arms on an oak trunk cut to a cross, on a low marble step."""
    tx, ty = TROPHY
    b.solid("trophy step", t(tx - 0.8), t(ty - 0.6), t(PAVE), t(tx + 0.8), t(ty + 0.6), t(PAVE + 0.2))
    b.cbox(t(tx - 0.8), t(ty - 0.6), t(PAVE), t(1.6), t(1.2), t(0.2), t(0.015), "marble", stage=0.55, tint=0.6)
    with b.making("cloth", "hide"):  # the helmet's crest and lining
        AE._trophy(b, tx, ty, PAVE + 0.2, rng)


def team(b, rng):
    """On the east the god's team in bronze: two horses abreast, heading east, either side of his chariot's pole, all cast, on a
    long pedestal of a marble base, a blue-grey body and a marble cornice."""
    import bo_ranch as RA
    x0, y0, x1, y1 = TEAM
    b.solid("team pedestal", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(PAVE + TEAM_H))
    b.cbox(t(x0), t(y0), t(PAVE), t(x1 - x0), t(y1 - y0), t(0.16), t(0.012), "marble", stage=0.3, tint=0.6)
    b.cbox(t(x0 + 0.06), t(y0 + 0.06), t(PAVE + 0.16), t(x1 - x0 - 0.12), t(y1 - y0 - 0.12), t(TEAM_H - 0.3), t(0.012), "stone_cool",
           stage=0.32, tint=0.55)
    b.cbox(t(x0), t(y0), t(PAVE + TEAM_H - 0.14), t(x1 - x0), t(y1 - y0), t(0.14), t(0.012), "marble", stage=0.34, tint=0.65)
    if b.detail:
        D.meander(b, x0 + 0.15, y1 - 0.06 + 0.005, x1 - x0 - 0.3, PAVE + TEAM_H - 0.3, along_x=True, outward=1, unit=0.07, part="red_paint",
                  stage=0.36)
    ay = (y0 + y1) / 2
    ax = x0 + 0.75
    with b.raised(t(PAVE + TEAM_H)):
        m = b.mark()
        b.prop("bronze chariot", t(ax - 0.51), t(ay - 0.91), 0, t(ax + 0.66), t(ay + 0.91), t(1.22))
        with b.making("hide"):  # its floor of thongs, cast with the rest
            RA.chariot(b, ax, ay, trestle=False, props=False)  # its pole runs between the horses (their own boxes)
        _cast(b, m)
        for k, dy in enumerate((-0.43, 0.43)):
            hx = ax + 1.75
            b.prop("bronze horse %d" % (k + 1), t(hx - 1.0), t(ay + dy - 0.3), 0, t(hx + 1.45), t(ay + dy + 0.3), t(1.85))
            RA.horse(b, hx, ay + dy, ang=0.0, s=1.0, coat="bronze", mane="bronze")


@makes("plant")
def ares_greens(b, rng):
    """Laurels in pots by the porch's steps, cypresses at the plot's front corners."""
    for px in (5.2 + RX, 14.8 + RX):
        D.potted_plant(b, px, 10.9 + RY, scale=0.75, rng=rng, z=PAVE, name="laurel %.1f" % px, bloom=None)
    crng = random.Random(11)
    for x in (0.9, 25.1):
        P.cypress(b, crng, x, 15.1, z=PAVE, h=3.6 + crng.uniform(-0.2, 0.3))


def build_ares(b, rng, room):
    b.wonk = 0.2  # the hand-made swell grows with the distance from the middle (bo_asset._wonk): 13 tiles wide
    paving(b, 26.0, 16.0, rng)
    with _level(**LOFTY):
        krepis(b, rng, dx=RX, dy=RY)
        temple(b, rng, room, lambda bb, c: ares_relief(bb, c), dx=RX, dy=RY)
    altar(b, rng, dx=RX, dy=RY, offering=arms_offering, ivy=False)
    ares_colossus(b, rng)
    hoplites(b, rng)
    shield_wall(b, rng)
    trophy(b, rng)
    team(b, rng)
    ares_greens(b, rng)
    x0, y0, x1, y1 = LOFTY["TEMPLE"]
    gx, gy = ARES_GOD
    temenos(b, rng, 26.0, 16.0)
    scaffolds(b, [((x0 + RX, y0 + RY, x1 + RX, y1 + RY), LOFTY_H), (SHIELD_WALL, SHIELD_WALL_H + 0.6), (TEAM, TEAM_H + 2.4),
                  ((gx - 0.9, gy - 0.9, gx + 0.9, gy + 0.9), GOD_DIE[1] + GOD_H + 0.6)])


# --- The sanctuary of Hephaestus (13 x 8 tiles, 26 x 16 m) -----------------------------------------------------------
# Hephaestus (common knowledge): the smith of the gods, lame, in a smith's short tunic and a felt cap (pilos), with
# hammer and tongs; his forge and anvil, the bellows; his works: the tripods he made for the gods' hall, the golden
# maidens who served him. The plot as the sanctuary of Ares (RX east, RY south): on the west his forge under a
# portico, a hearth of glowing coals with flames, the bellows, the anvil with hammer and tongs, bronze ingots; on the
# east three gilt tripods of his making on a long pedestal; the altar with a fire burning on it and a bronze ingot;
# six sculptures (data/gods.json `sculptures`): golden maidens of gilt bronze, two by the steps, two before the forge,
# two before the tripods; the bronze Hephaestus with his hammer raised on the great pedestal at the entrance in the
# south-west; cypresses at the front corners.

FORGE = (0.8, 1.2, 7.4, 6.0)  # x0, y0, x1, y1: walls north, west and east, open to the south
FORGE_H = 3.0
F_HEARTH = (1.4, 1.8, 3.0, 2.8)  # against the back wall, west
F_ANVIL = (4.4, 4.0)
MAIDENS = (HOPLITES[0], HOPLITES[1], (1.7, 7.9), (6.5, 7.9), (19.9, 7.9), (24.3, 7.9))
TRIPODS = (19.4, 3.8, 24.8, 5.8)  # their pedestal: x0, y0, x1, y1
TRIPODS_H = 0.6
HEPH_GOD = ARES_GOD


@D.finishing
def tools_relief(b, c):
    """A gilt smith's hammer and tongs crossed on the pediment's face."""
    import bo_tools as TL
    x, y, z = c
    b.prop("pediment tools", t(x - 0.4), t(y), t(z - 0.36), t(x + 0.4), t(y + 0.1), t(z + 0.3))
    if not b.detail:
        b.box(t(x - 0.26), t(y), t(z - 0.3), t(0.52), t(0.06), t(0.5), "gilt_bronze", stage=0.9)
        return
    TL.smith_hammer(b, (x + 0.2, y + 0.04, z + 0.2), (0.0, 1.0, 0.0), (-0.55, 0.0, -0.83), scale=1.4, haft_len=0.36,
                    part="gilt_bronze", stage=0.9, tint=0.6)
    for sd in (-1, 1):  # the tongs: two reins from the lower right up to the jaws at the upper left
        b.tube_path(_T([(x + 0.3 + 0.02 * sd, y + 0.015, z - 0.3), (x - 0.18 + 0.012 * sd, y + 0.015, z + 0.12),
                        (x - 0.26 - 0.03 * sd, y + 0.015, z + 0.24)]), t(0.012), "gilt_bronze", sides=6, stage=0.9, tint=0.55)


def _fire(b, x, y, z, hw, hd, heights, n, seed):
    """Coals and tongues of flame, still (no work loop: the shader runs the colour in them)."""
    import bo_foundry as FO
    FO.flames(b, x, y, z, hw, hd, heights, n, (None, None), seed)


@makes("fire")
def fire_offering(b, rng, x0, y0, x1, y1, top):
    """Hephaestus's: a fire burning on the altar, a bronze ingot laid by it."""
    import bo_foundry as FO
    cx, cy = (x0 + x1) / 2 - 0.25, (y0 + y1) / 2
    b.prop("altar fire", t(cx - 0.32), t(cy - 0.24), t(top), t(cx + 0.32), t(cy + 0.24), t(top + 0.5))
    b.lathe(t(cx), t(cy), t(top), [(t(0.3), 0), (t(0.22), t(0.04)), (t(0.0), t(0.06))], "embers", sides=16 if b.detail else 6,
            stage=0.95, tint=0.7, shape=lambda a: 1.0 - 0.25 * abs(math.sin(a)))
    _fire(b, cx, cy, top + 0.03, 0.2, 0.08, (0.22, 0.42), 7, "altar")
    ix = x1 - 0.4
    b.prop("altar ingot", t(ix - 0.13), t(cy - 0.2), t(top), t(ix + 0.13), t(cy + 0.2), t(top + 0.06))
    FO.ingot(b, ix, cy, top, False, 0.55)


def _smith(b, x, y, z, s, tint=0.42, part="bronze"):
    """A smith's felt cap (pilos), the hammer raised in the right hand, the tongs hanging from the left, on a standing
    figure (bo_sculptor.figure, `raised`, `spear` False; `s` its height / 1.7)."""
    import bo_tools as TL
    fine = b.detail
    b.lathe(t(x), t(y + 0.01 * s), t(z + 1.64 * s), [(t(0.108 * s), 0), (t(0.1 * s), t(0.06 * s)), (t(0.07 * s), t(0.14 * s)),
                                                     (t(0.03 * s), t(0.2 * s)), (t(0.0), t(0.215 * s))], part,
            sides=14 if fine else 6, stage=0.92, tint=tint - 0.05)
    hx, hy, hz = x + 0.33 * s, y, z + 1.84 * s  # the raised hand
    sc = 0.9 * s
    TL.smith_hammer(b, (hx + 0.08 * sc, hy, hz + 0.42 * sc), (1.0, 0.0, 0.0), (0.0, 0.0, -1.0), scale=sc, haft_len=0.42, part=part,
                    stage=0.92, tint=tint + 0.05)
    wx, wy, wz = x - 0.245 * s, y + 0.05 * s, z + 0.9 * s  # the left hand down: the tongs
    for sd in (-1, 1):
        b.tube_path(_T([(wx + 0.01 * sd * s, wy, wz), (wx + 0.004 * sd * s, wy + 0.02 * s, wz - 0.28 * s),
                        (wx - 0.008 * sd * s, wy + 0.03 * s, wz - 0.36 * s)]), t(0.008 * s), part, sides=5 if fine else 3, stage=0.92,
                    tint=tint)


def heph_colossus(b, rng):
    """The great Hephaestus in bronze at the entrance: on a tall pedestal with a wreath in relief, in his felt cap,
    the hammer raised in his right hand, the tongs in his left."""
    cx, cy = HEPH_GOD
    dw, dh = GOD_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.24, part="bronze", leaves=18)
    m = b.mark()
    SC.figure(b, cx, cy, z, GOD_H, raised=True, spear=False, tint=0.4)
    _smith(b, cx, cy, z, GOD_H / 1.7, tint=0.4)
    b.solid_since("colossus", m)


def maidens(b, rng):
    """The six sculptures (data/gods.json `sculptures`): the god's golden maidens, gilt bronze, robed, on pedestals."""
    for k, (x, y) in enumerate(MAIDENS):
        z = MO.die(b, x, y, PAVE, 0.36, 0.9, meander=b.detail)
        m = b.mark()
        SC.figure(b, x, y, z, 1.8, part="gilt_bronze", robed=True, raised=False, spear=False, tint=0.55)
        b.solid_since("golden maiden %d" % (k + 1), m)


@makes("fire", "hide")
def forge(b, rng):
    """On the west the god's forge: a portico of marble blocks open to the south on three Doric columns under a tiled
    roof; in it a hearth of stone against the back wall, glowing coals and flames on it, the goatskin bellows by
    it; the anvil on its oak block, a hammer and tongs on it; bronze ingots stacked by the wall."""
    import bo_armory as AR
    import bo_foundry as FO
    import bo_tools as TL
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " forge")
    x0, y0, x1, y1 = FORGE
    w, d, th = x1 - x0, y1 - y0, 0.4
    z1 = PAVE + FORGE_H
    _ashlar(b, g, x0, y0, w, th, PAVE, FORGE_H, (0.2, 0.45), True, block="forge")
    for sx in (x0, x1 - th):
        _ashlar(b, g, sx, y0 + th, th, d - th, PAVE, FORGE_H, (0.2, 0.45), False, block="forge")
    for k in (1, 2, 3):
        D.doric_column(b, x0 + w * k / 4, y1 - 0.25, PAVE, FORGE_H - 0.35, radius=0.17, stage=0.5, group="forge")
    b.solid("forge beam", t(x0), t(y1 - 0.5), t(z1 - 0.35), t(x1), t(y1), t(z1), block="forge")
    b.cbox(t(x0), t(y1 - 0.5), t(z1 - 0.35), t(w), t(0.5), t(0.35), t(0.012), "marble", stage=0.6, tint=0.6)
    b.solid("forge ceiling", t(x0), t(y0), t(z1 - 0.1), t(x1), t(y1 - 0.5), t(z1), block="forge")
    b.box(t(x0 + th), t(y0 + th), t(z1 - 0.1), t(w - 2 * th), t(d - th - 0.5), t(0.1), "dark_wood", stage=0.62, tint=0.4)
    if b.detail:
        D.meander(b, x0 + 0.1, y1 + 0.005, w - 0.2, z1 - 0.28, along_x=True, outward=1, unit=0.07, part="red_paint", stage=0.62)
    D.tiled_roof(b, x0, y0, w, d, z1, 0.6, rng, along_x=True, overhang=0.3, antefix=True, gable="marble", stage=(0.7, 0.95),
                 tiles=ROOF)
    # The hearth: a block of stone at working height, a kerb round its top, coals heaped on it, flames.
    hx0, hy0, hx1, hy1 = F_HEARTH
    hz = PAVE + 0.72
    b.solid("forge hearth", t(hx0), t(hy0), t(PAVE), t(hx1), t(hy1), t(hz))
    b.cbox(t(hx0), t(hy0), t(PAVE), t(hx1 - hx0), t(hy1 - hy0), t(hz - PAVE), t(0.02), "stone", stage=0.4, tint=0.45)
    k = 0.05
    for sx, sy, sw, sd in ((hx0, hy0, hx1 - hx0, k), (hx0, hy1 - k, hx1 - hx0, k), (hx0, hy0 + k, k, hy1 - hy0 - 2 * k),
                           (hx1 - k, hy0 + k, k, hy1 - hy0 - 2 * k)):
        b.cbox(t(sx), t(sy), t(hz), t(sw), t(sd), t(0.07), t(0.01), "stone", stage=0.42, tint=0.5)
    cx, cy = (hx0 + hx1) / 2, (hy0 + hy1) / 2
    b.prop("forge coals", t(hx0 + k), t(hy0 + k), t(hz), t(hx1 - k), t(hy1 - k), t(hz + 0.5))
    b.box(t(hx0 + k), t(hy0 + k), t(hz), t(hx1 - hx0 - 2 * k), t(hy1 - hy0 - 2 * k), t(0.02), "embers", stage=0.95, tint=0.5)
    if b.detail:
        FO.heap(b, cx, cy, 0.4, 0.1, hz + 0.02, 180, (0.035, 0.07), AR.ember_lump, "forge", core=0.0)
    else:
        b.lathe(t(cx), t(cy), t(hz + 0.02), [(t(0.42), 0), (t(0.0), t(0.1))], "embers", sides=6, stage=0.95)
    _fire(b, cx, cy, hz + 0.06, 0.35, 0.15, (0.2, 0.36), 9, "forge")
    bx, by = hx1 + 0.35, (hy0 + hy1) / 2  # the bellows east of the hearth, its nozzle into the coals
    b.prop("forge bellows", t(bx - 0.25), t(by - 0.25), t(PAVE), t(bx + 0.25), t(by + 0.25), t(PAVE + 0.36))
    b.lathe(t(bx), t(by), t(PAVE), [(t(0.2), 0), (t(0.23), t(0.1)), (t(0.2), t(0.26)), (t(0.15), t(0.32))], "hide",
            sides=14 if b.detail else 6, stage=0.9, tint=0.45, shape=lambda a: 1.0 + 0.05 * math.sin(4 * a))
    b.lathe(t(bx), t(by), t(PAVE + 0.32), [(t(0.13), 0), (t(0.13), t(0.04)), (t(0.0), t(0.04))], "wood", sides=12 if b.detail else 5,
            stage=0.92, tint=0.5)
    b.log((t(bx - 0.18), t(by), t(PAVE + 0.14)), (t(hx1 + 0.005), t(by), t(PAVE + 0.5)), t(0.03), sides=6, stage=0.92, tint=0.4)
    # The anvil on its block of oak, its horn east; a hammer and tongs on its face.
    ax, ay = F_ANVIL
    fz = PAVE + 0.8
    b.prop("forge anvil", t(ax - 0.3), t(ay - 0.3), t(PAVE), t(ax + 0.4), t(ay + 0.3), t(fz + 0.07))
    b.log((t(ax), t(ay), t(PAVE)), (t(ax), t(ay), t(PAVE + 0.5)), t(0.25), sides=16 if b.detail else 6, stage=0.6, tint=0.45)
    b.cbox(t(ax - 0.17), t(ay - 0.1), t(PAVE + 0.5), t(0.34), t(0.2), t(0.07), t(0.01), "iron", stage=0.9, tint=0.35)
    b.cbox(t(ax - 0.11), t(ay - 0.07), t(PAVE + 0.57), t(0.22), t(0.14), t(0.13), t(0.01), "iron", stage=0.9, tint=0.35)
    b.cbox(t(ax - 0.2), t(ay - 0.085), t(PAVE + 0.7), t(0.4), t(0.17), t(fz - PAVE - 0.7), t(0.012), "iron", stage=0.9, tint=0.45)
    K.revolve(b, (ax + 0.2, ay, PAVE + 0.75), (1.0, 0.0, 0.0), [(0.055, 0.0), (0.04, 0.09), (0.014, 0.17), (0.0, 0.18)], "iron",
              sides=10 if b.detail else 4, stage=0.9, tint=0.45)
    if b.detail:
        TL.smith_hammer(b, (ax - 0.1, ay - 0.02, fz + 0.025), (0.0, 0.0, -1.0), (0.3, 1.0, 0.0), haft_len=0.38)
        for sd in (-1, 1):  # the tongs lying across the face, their reins over its south edge
            b.tube_path(_T([(ax + 0.08, ay - 0.06 + 0.012 * sd, fz + 0.008), (ax + 0.02, ay + 0.08 + 0.01 * sd, fz + 0.008),
                            (ax - 0.06, ay + 0.3 + 0.02 * sd, fz - 0.06)]), t(0.007), "iron", sides=5, stage=0.95, tint=0.3)
    # Bronze ingots stacked by the east wall, crosswise in courses.
    sx, sy = x1 - th - 0.4, y0 + th + 0.5
    b.prop("ingot stack", t(sx - 0.22), t(sy - 0.22), t(PAVE), t(sx + 0.22), t(sy + 0.22), t(PAVE + 0.3))
    for c in range(5):
        for e in (-1, 1):
            along = c % 2 == 0
            FO.ingot(b, sx + (0 if along else e * 0.1), sy + (e * 0.1 if along else 0), PAVE + c * 0.055, along, 0.45 + 0.05 * c,
                     th=0.05)


def tripods(b, rng):
    """On the east three gilt tripod cauldrons of the god's making on a long pedestal of marble and blue-grey stone."""
    x0, y0, x1, y1 = TRIPODS
    b.solid("tripods pedestal", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(PAVE + TRIPODS_H))
    b.cbox(t(x0), t(y0), t(PAVE), t(x1 - x0), t(y1 - y0), t(0.14), t(0.012), "marble", stage=0.3, tint=0.6)
    b.cbox(t(x0 + 0.06), t(y0 + 0.06), t(PAVE + 0.14), t(x1 - x0 - 0.12), t(y1 - y0 - 0.12), t(TRIPODS_H - 0.26), t(0.012),
           "stone_cool", stage=0.32, tint=0.55)
    b.cbox(t(x0), t(y0), t(PAVE + TRIPODS_H - 0.12), t(x1 - x0), t(y1 - y0), t(0.12), t(0.012), "marble", stage=0.34, tint=0.65)
    if b.detail:
        D.meander(b, x0 + 0.15, y1 - 0.06 + 0.005, x1 - x0 - 0.3, PAVE + 0.2, along_x=True, outward=1, unit=0.07, part="red_paint",
                  stage=0.36)
    cy = (y0 + y1) / 2
    for k in range(3):
        cx = x0 + (x1 - x0) * (k + 0.5) / 3
        m = b.mark()
        P.tripod(b, cx, cy, PAVE + TRIPODS_H)
        b.solid_since("tripod %d" % (k + 1), m)


@makes("plant")
def heph_greens(b, rng):
    """Laurels in pots by the porch's steps; the plot's front corners are the copper's (SPECIAL), no cypresses."""
    for px in (5.2 + RX, 14.8 + RX):
        D.potted_plant(b, px, 10.9 + RY, scale=0.75, rng=rng, z=PAVE, name="laurel %.1f" % px, bloom=None)


def build_hephaestus(b, rng, room):
    b.wonk = 0.2  # 13 tiles wide, as Ares's
    paving(b, 26.0, 16.0, rng, SPECIAL["sanctuary_hephaestus"])
    with _level(**LOFTY):
        krepis(b, rng, dx=RX, dy=RY)
        temple(b, rng, room, lambda bb, c: tools_relief(bb, c), dx=RX, dy=RY)
    altar(b, rng, dx=RX, dy=RY, offering=fire_offering, ivy=False)
    heph_colossus(b, rng)
    maidens(b, rng)
    forge(b, rng)
    tripods(b, rng)
    heph_greens(b, rng)
    x0, y0, x1, y1 = LOFTY["TEMPLE"]
    gx, gy = HEPH_GOD
    temenos(b, rng, 26.0, 16.0)
    scaffolds(b, [((x0 + RX, y0 + RY, x1 + RX, y1 + RY), LOFTY_H), (FORGE, FORGE_H + 1.2), (TRIPODS, TRIPODS_H + 1.8),
                  ((gx - 0.9, gy - 0.9, gx + 0.9, gy + 0.9), GOD_DIE[1] + GOD_H + 0.8)])


# --- The sanctuary of Artemis (16 x 10 tiles, 32 x 20 m) --------------------------------------------------------------
# Artemis (common knowledge): the huntress, the goddess of the wild and of the moon; her bow and quiver, the
# crescent on her brow, the torches she carries by night; her sacred groves; the hunters' offerings of antlers and
# boars' heads hung in her sanctuaries. The plot: the temple of the Grove moved to the middle (TX east, TY south); on
# the west her sacred grove of cypresses and myrtle in a bed with a marble kerb; on the east a marble wall hung with
# the hunters' trophies, stags' heads and boars' heads on their plaques, cypresses behind it; the altar between two
# bronze torches burning; six sculptures (data/gods.json `sculptures`): marble huntresses with bronze bows, two by
# the steps, two before the grove, two before the trophies; the bronze Artemis with bow and quiver on the great
# pedestal at the entrance in the south-west; cypresses at the front corners.

TX, TY = 6.0, 4.0
ARTEMIS_GOD = (GOD[0] + 0.6, GOD[1] + TY + 2.5)
HUNTRESSES = ((MAENADS[0] + TX, MAENAD_Y + TY), (MAENADS[1] + TX, MAENAD_Y + TY), (2.6, 11.0), (8.4, 11.0), (24.0, 8.2),
              (30.0, 8.2))
GROVE = (1.0, 1.0, 9.8, 9.2)  # the sacred grove's bed: x0, y0, x1, y1
GROVE_KERB = 0.22
TROPHY_WALL = (22.4, 4.2, 31.2, 4.65)  # x0, y0, x1, y1
TROPHY_WALL_H = 2.6


@D.finishing
def crescent_relief(b, c):
    """A gilt crescent moon, its horns up, on the pediment's face."""
    x, y, z = c
    b.prop("pediment crescent", t(x - 0.4), t(y), t(z - 0.36), t(x + 0.4), t(y + 0.1), t(z + 0.3))
    if not b.detail:
        b.box(t(x - 0.26), t(y), t(z - 0.3), t(0.52), t(0.06), t(0.5), "gilt_bronze", stage=0.9)
        return
    n = 16
    pts = [(x + 0.32 * math.cos(math.radians(200 + 140 * k / n)), y + 0.03, z - 0.02 + 0.32 * math.sin(math.radians(200 + 140 * k / n)))
           for k in range(n + 1)]
    b.tube_path(_T(pts), lambda f: t(0.075 * math.sin(math.pi * f) + 0.008), "gilt_bronze", sides=10, stage=0.9, tint=0.6)


@makes("fire")
def torches(b, rng, x0, y0, x1, y1, top):
    """Artemis's: two bronze torches burning either side of the altar, on tall stands, a bowl of coals on each."""
    cy = (y0 + y1) / 2
    for k, cx in enumerate((x0 - 0.75, x1 + 0.75)):
        h = 1.55
        b.solid("torch %d" % (k + 1), t(cx - 0.2), t(cy - 0.2), t(PAVE), t(cx + 0.2), t(cy + 0.2), t(PAVE + h))
        b.lathe(t(cx), t(cy), t(PAVE), [(t(0.2), 0), (t(0.18), t(0.05)), (t(0.06), t(0.12)), (t(0.04), t(0.3)), (t(0.035), t(h - 0.25)),
                                        (t(0.06), t(h - 0.2)), (t(0.17), t(h - 0.05)), (t(0.18), t(h)), (t(0.15), t(h))], "bronze",
                sides=16 if b.detail else 6, stage=0.6, tint=0.45, smooth=2 if b.detail else 0)
        b.lathe(t(cx), t(cy), t(PAVE + h - 0.06), [(t(0.15), 0), (t(0.1), t(0.05)), (t(0.0), t(0.07))], "embers",
                sides=12 if b.detail else 6, stage=0.95, tint=0.7)
        b.prop("torch flame %d" % (k + 1), t(cx - 0.15), t(cy - 0.15), t(PAVE + h), t(cx + 0.15), t(cy + 0.15), t(PAVE + h + 0.5))
        _fire(b, cx, cy, PAVE + h - 0.01, 0.1, 0.06, (0.25, 0.45), 6, "torch %d" % k)


def _huntress(b, x, y, z, s, part="bronze", tint=0.42, crescent=False):
    """A bow held down in the left hand, its string to the body; a quiver of arrows slung on the back; a crescent on
    the brow (`crescent`, the goddess); on a standing robed figure (bo_sculptor.figure, arms down; `s` its height
    / 1.7)."""
    fine = b.detail
    wx, wy, wz = x - 0.25 * s, y + 0.06 * s, z + 0.9 * s  # the left hand
    n = 10 if fine else 4
    bow = [(wx - 0.09 * s * math.sin(math.pi * k / n), wy, wz - 0.5 * s + 1.0 * s * k / n) for k in range(n + 1)]
    b.tube_path(_T(bow), lambda f: t((0.016 - 0.008 * abs(2 * f - 1)) * s), part, sides=6 if fine else 3, stage=0.92, tint=tint + 0.08)
    if fine:
        b.tube_path(_T([bow[0], bow[-1]]), t(0.003 * s), part, sides=3, stage=0.92, tint=tint)  # the string
    q0, q1 = (x + 0.1 * s, y - 0.15 * s, z + 0.98 * s), (x - 0.07 * s, y - 0.15 * s, z + 1.58 * s)  # the quiver, its mouth up left
    b.tube_path(_T([q0, q1]), t(0.055 * s), part, sides=10 if fine else 4, stage=0.92, tint=tint - 0.05)
    if fine:
        for k in range(4):  # the arrows' feathered ends out of its mouth
            a = 2 * math.pi * k / 4
            r0 = (q1[0] + 0.025 * s * math.cos(a), q1[1] + 0.025 * s * math.sin(a), q1[2])
            b.tube_path(_T([r0, (r0[0] - 0.05 * s, r0[1], r0[2] + 0.14 * s)]), t(0.008 * s), part, sides=4, stage=0.92, tint=tint + 0.1)
    if crescent:
        m = 8 if fine else 3
        pts = [(x + 0.09 * s * math.cos(math.radians(200 + 140 * k / m)), y + 0.11 * s, z + 1.76 * s + 0.09 * s * math.sin(math.radians(200 + 140 * k / m)))
               for k in range(m + 1)]
        b.tube_path(_T(pts), lambda f: t((0.02 * math.sin(math.pi * f) + 0.004) * s), "gilt_bronze", sides=6 if fine else 3, stage=0.93,
                    tint=0.6)


def artemis_colossus(b, rng):
    """The great Artemis in bronze at the entrance: on a tall pedestal with a wreath in relief, in a short robe, her
    bow in her left hand, her quiver on her back, the gilt crescent on her brow."""
    cx, cy = ARTEMIS_GOD
    dw, dh = GOD_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.24, part="bronze", leaves=18)
    m = b.mark()
    SC.figure(b, cx, cy, z, GOD_H, robed=True, raised=False, spear=False, tint=0.4)
    _huntress(b, cx, cy, z, GOD_H / 1.7, tint=0.4, crescent=True)
    b.solid_since("colossus", m)


def huntresses(b, rng):
    """The six sculptures (data/gods.json `sculptures`): marble huntresses, the goddess's companions, robed, a bronze
    bow and quiver each, on pedestals."""
    for k, (x, y) in enumerate(HUNTRESSES):
        z = MO.die(b, x, y, PAVE, 0.36, 0.9, meander=b.detail)
        m = b.mark()
        SC.figure(b, x, y, z, 1.8, part="marble", robed=True, raised=False, spear=False, tint=0.62)
        _huntress(b, x, y, z, 1.8 / 1.7, tint=0.45)
        b.solid_since("huntress %d" % (k + 1), m)


@makes("plant", "soil")
def sacred_grove(b, rng):
    """On the west the sacred grove: a bed of earth in a marble kerb, cypresses in rows in it, myrtles between them."""
    x0, y0, x1, y1 = GROVE
    z = PAVE + GROVE_KERB
    b.solid("grove bed", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(z), block="grove")
    for sx, sy, sw, sd in ((x0, y0, x1 - x0, 0.25), (x0, y1 - 0.25, x1 - x0, 0.25), (x0, y0 + 0.25, 0.25, y1 - y0 - 0.5),
                           (x1 - 0.25, y0 + 0.25, 0.25, y1 - y0 - 0.5)):
        b.cbox(t(sx), t(sy), t(PAVE), t(sw), t(sd), t(GROVE_KERB + 0.04), t(0.015), "marble", stage=0.3, tint=0.6)
    b.box(t(x0 + 0.25), t(y0 + 0.25), t(PAVE), t(x1 - x0 - 0.5), t(y1 - y0 - 0.5), t(GROVE_KERB - 0.02), "soil", stage=0.35, tint=0.4)
    crng = random.Random(17)
    for i in range(4):
        for j in range(3):
            cx = x0 + 1.1 + (x1 - x0 - 2.2) * i / 3 + (0.5 if j % 2 else 0.0) * (1 if i < 3 else -1)
            cy = y0 + 1.1 + (y1 - y0 - 2.2) * j / 2
            P.cypress(b, crng, cx, cy, z=z, h=4.0 + crng.uniform(-0.5, 0.6))
    for k, (sx, sy) in enumerate(((x0 + 2.4, y0 + 2.6), (x0 + 6.0, y0 + 2.6), (x0 + 4.2, y1 - 2.6), (x0 + 6.6, y1 - 2.3))):
        G.shrub(b, sx, sy, z, 0.9, "myrtle", rng, name="grove myrtle %d" % (k + 1))


def trophy_wall(b, rng):
    """On the east a marble wall under a coping hung on its south face with the hunters' offerings: stags' and
    boars' heads on wooden plaques; cypresses behind it."""
    import bo_hunt as HU
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " trophy wall")
    x0, y0, x1, y1 = TROPHY_WALL
    h = TROPHY_WALL_H - 0.16
    _ashlar(b, g, x0, y0, x1 - x0, y1 - y0, PAVE, h, (0.2, 0.45), True, block="trophy wall")
    b.solid("trophy wall coping", t(x0 - 0.06), t(y0 - 0.06), t(PAVE + h), t(x1 + 0.06), t(y1 + 0.06), t(PAVE + TROPHY_WALL_H),
            block="trophy wall")
    b.cbox(t(x0 - 0.06), t(y0 - 0.06), t(PAVE + h), t(x1 - x0 + 0.12), t(y1 - y0 + 0.12), t(0.16), t(0.015), "marble", stage=0.55,
           tint=0.65)
    n = 7
    for k in range(n):
        sx = x0 + 0.7 + (x1 - x0 - 1.4) * k / (n - 1)
        stag = k % 2 == 0
        sz = PAVE + (1.55 if stag else 1.6)
        b.prop("trophy %d" % (k + 1), t(sx - 0.42), t(y1), t(sz - 0.3), t(sx + 0.42), t(y1 + 0.6), t(sz + (0.75 if stag else 0.6)))
        HU._plaque(b, sx, y1, sz, "s")
        if stag:
            HU.deer_head(b, sx, y1 + 0.04, sz, "s", scale=0.85, rng=rng)
        else:
            HU.boar_head(b, sx, y1 + 0.04, sz, "s", scale=0.85, rng=rng)
    _wall_ends(b, x0, y0, x1, y1, TROPHY_WALL_H, "pine", "trophy wall")
    crng = random.Random(19)
    for k in range(5):  # the cypresses behind it
        with b.making("plant"):
                P.cypress(b, crng, x0 + 0.8 + (x1 - x0 - 1.6) * k / 4, y0 - 1.6, z=PAVE, h=3.8 + crng.uniform(-0.3, 0.5))


@makes("plant")
def artemis_greens(b, rng):
    """Laurels in pots by the porch's steps, cypresses at the plot's front corners."""
    for px in (5.2 + TX, 14.8 + TX):
        D.potted_plant(b, px, 10.9 + TY, scale=0.75, rng=rng, z=PAVE, name="laurel %.1f" % px, bloom=None)
    crng = random.Random(23)
    for x in (0.9, 31.1):
        P.cypress(b, crng, x, 19.1, z=PAVE, h=3.6 + crng.uniform(-0.2, 0.3))


def build_artemis(b, rng, room):
    b.wonk = 0.16  # 16 tiles wide
    paving(b, 32.0, 20.0, rng)
    with _level(**LOFTY):
        krepis(b, rng, dx=TX, dy=TY)
        temple(b, rng, room, lambda bb, c: crescent_relief(bb, c), dx=TX, dy=TY)
    altar(b, rng, dx=TX, dy=TY, offering=torches, ivy=False)
    artemis_colossus(b, rng)
    huntresses(b, rng)
    sacred_grove(b, rng)
    trophy_wall(b, rng)
    artemis_greens(b, rng)
    x0, y0, x1, y1 = LOFTY["TEMPLE"]
    gx, gy = ARTEMIS_GOD
    temenos(b, rng, 32.0, 20.0)
    scaffolds(b, [((x0 + TX, y0 + TY, x1 + TX, y1 + TY), LOFTY_H), (TROPHY_WALL, TROPHY_WALL_H + 0.6),
                  ((gx - 0.9, gy - 0.9, gx + 0.9, gy + 0.9), GOD_DIE[1] + GOD_H + 0.6)])


# --- the Oracle of Apollo (16 x 10, ch. 78 pt 15) ---------------------------------------------------------------------
# Apollo (common knowledge): god of prophecy, music and light; the kithara, the laurel, the sun; his oracle with the
# omphalos, the navel stone of the world in its carved net, and the Pythia's gilt tripod; the sacred spring where
# the pilgrims wash; the Muses his companions. The plot as Artemis's (TX east, TY south): on the west the oracle, a
# round marble platform with the omphalos and the tripod among laurel trees; on the east the spring, a round basin
# fed by a bronze spout from a marble wall; six sculptures (data/gods.json `sculptures`): marble Muses, every second
# with a bronze kithara; the bronze Apollo with his kithara and a gilt laurel wreath on the great pedestal.

ORACLE = (5.2, 6.6, 2.8, 0.24)  # the platform: centre x, y, radius, height
LAURELS = ((1.75, 2.2, 3.6), (4.8, 1.9, 4.1), (7.8, 1.9, 3.8), (9.6, 4.6, 3.4), (1.43, 6.4, 2.5))  # x, y, height (inside the precinct wall since 2026-12-10)
MUSES = ((MAENADS[0] + TX, MAENAD_Y + TY), (MAENADS[1] + TX, MAENAD_Y + TY), (2.6, 11.6), (7.8, 11.6), (24.0, 9.6),
         (30.0, 9.6))
SPRING = (27.0, 5.8, 2.2, 0.45)  # the basin: centre x, y, radius, rim height
SPRING_WALL = (25.0, 2.6, 29.0, 3.1)  # x0, y0, x1, y1
SPRING_WALL_H = 2.4


@D.finishing
def sun_relief(b, c):
    """A gilt sun in a laurel wreath on the pediment's face."""
    x, y, z = c
    b.prop("pediment sun", t(x - 0.42), t(y), t(z - 0.4), t(x + 0.42), t(y + 0.12), t(z + 0.42))
    if not b.detail:
        b.box(t(x - 0.3), t(y), t(z - 0.3), t(0.6), t(0.06), t(0.6), "gilt_bronze", stage=0.9)
        return
    P.sun(b, x, y + 0.04, z, 0.3)


def _kithara(b, x, y, z, s, part="bronze", tint=0.42):
    """A small kithara facing south, its foot at z, s its height (m): a deep box-like soundbox with rounded corners,
    two broad arms rising from its top corners and curving in to the gilt yoke, seven strings in the near view."""
    fine = b.detail
    w, hb = 0.42 * s, 0.4 * s  # the soundbox
    out = []
    for k in range(24):  # a rounded rectangle, its foot a little narrower
        a = 2 * math.pi * k / 24
        cx_, cz_ = math.cos(a), math.sin(a)
        px = (abs(cx_) ** 0.45) * (1 if cx_ >= 0 else -1) * w / 2 * (0.82 if cz_ < 0 else 1.0)
        pz = (abs(cz_) ** 0.45) * (1 if cz_ >= 0 else -1) * hb / 2
        out.append((x + px, y, z + hb / 2 + pz))
    K.plate(b, out, (0.0, 1.0, 0.0), 0.14 * s, part, stage=0.92, tint=tint)
    for side in (-1, 1):
        pts = [(x + side * 0.17 * s, y, z + hb - 0.02 * s), (x + side * 0.27 * s, y, z + 0.6 * s), (x + side * 0.26 * s, y, z + 0.82 * s),
               (x + side * 0.2 * s, y, z + 0.98 * s)]
        b.tube_path(_T(pts), lambda f: t((0.055 - 0.02 * f) * s), part, sides=8 if fine else 4, stage=0.92, tint=tint + 0.04)
    b.tube_path(_T([(x - 0.24 * s, y, z + 0.94 * s), (x + 0.24 * s, y, z + 0.94 * s)]), t(0.03 * s), "gilt_bronze",
                sides=8 if fine else 4, stage=0.93, tint=0.6)
    if fine:
        for k in range(7):
            sx = x - 0.12 * s + 0.04 * s * k
            b.tube_path(_T([(sx, y + 0.075 * s, z + 0.12 * s), (sx, y + 0.01 * s, z + 0.94 * s)]), t(0.006 * s), "gilt_bronze",
                        sides=3, stage=0.93)


def apollo_colossus(b, rng):
    """The great Apollo in bronze at the entrance: on a tall pedestal with a laurel wreath in relief, in the long robe
    of a singer to the kithara, the kithara on his left arm, a gilt laurel wreath on his head."""
    cx, cy = ARTEMIS_GOD
    dw, dh = GOD_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.24, part="bronze", leaves=18)
    s = GOD_H / 1.7
    m = b.mark()
    SC.figure(b, cx, cy, z, GOD_H, robed=True, raised=False, spear=False, tint=0.4)
    _kithara(b, cx - 0.3 * s, cy + 0.2 * s, z + 0.78 * s, 0.62 * s, tint=0.42)
    n = 14 if b.detail else 6  # the wreath round the head
    ring = [(cx + 0.105 * s * math.cos(2 * math.pi * k / n), cy + 0.01 * s + 0.105 * s * math.sin(2 * math.pi * k / n), z + 1.6 * s)
            for k in range(n + 1)]
    b.tube_path(_T(ring), t(0.022 * s), "gilt_bronze", sides=6 if b.detail else 3, stage=0.93, tint=0.55)
    b.solid_since("colossus", m)


def muses(b, rng):
    """The six sculptures (data/gods.json `sculptures`): marble Muses, robed, on pedestals; every second holds a
    bronze kithara."""
    for k, (x, y) in enumerate(MUSES):
        z = MO.die(b, x, y, PAVE, 0.36, 0.9, meander=b.detail)
        h = 1.8
        s = h / 1.7
        m = b.mark()
        SC.figure(b, x, y, z, h, part="marble", robed=True, raised=False, spear=False, tint=0.62)
        if k % 2 == 0:
            _kithara(b, x - 0.3 * s, y + 0.2 * s, z + 0.78 * s, 0.6 * s, tint=0.45)
        b.solid_since("muse %d" % (k + 1), m)


def oracle(b, rng):
    """On the west the oracle: a round marble platform; on it the omphalos, the egg-shaped navel stone in its carved
    net on a square plinth, and behind it the Pythia's gilt tripod."""
    cx, cy, r, h = ORACLE
    b.solid("oracle platform", t(cx - r), t(cy - r), t(PAVE), t(cx + r), t(cy + r), t(PAVE + h))
    b.lathe(t(cx), t(cy), t(PAVE), [(t(r), 0), (t(r), t(h - 0.04)), (t(r - 0.04), t(h)), (t(0.0), t(h))], "marble",
            sides=40 if b.detail else 12, stage=0.3, tint=0.6)
    z = PAVE + h
    ox, oy = cx, cy + 0.9
    b.solid("omphalos plinth", t(ox - 0.5), t(oy - 0.5), t(z), t(ox + 0.5), t(oy + 0.5), t(z + 0.32))
    b.cbox(t(ox - 0.5), t(oy - 0.5), t(z), t(1.0), t(1.0), t(0.32), t(0.015), "stone_cool", stage=0.5, tint=0.5)
    z += 0.32
    eh, er = 1.0, 0.42
    prof = [(t(er * 0.88), 0)] + [(t(er * math.cos(math.pi / 2 * k / 10) ** 0.8), t(eh * 0.42 + eh * 0.58 * math.sin(math.pi / 2 * k / 10)))
                                  for k in range(11)]
    b.solid("omphalos", t(ox - er), t(oy - er), t(z), t(ox + er), t(oy + er), t(z + eh))
    b.lathe(t(ox), t(oy), t(z), [(t(er * 0.88), 0), (t(er), t(eh * 0.25))] + prof[1:], "marble", sides=24 if b.detail else 8,
            stage=0.55, tint=0.7, smooth=2 if b.detail else 0)
    if b.detail:  # the net carved on it: meridians and three rings, a little proud of the stone
        for k in range(8):
            a = 2 * math.pi * k / 8
            pts = [(ox + (er * math.cos(math.pi / 2 * j / 8) ** 0.8 + 0.012) * math.cos(a),
                    oy + (er * math.cos(math.pi / 2 * j / 8) ** 0.8 + 0.012) * math.sin(a),
                    z + eh * 0.42 + eh * 0.58 * math.sin(math.pi / 2 * j / 8)) for j in range(8)]
            b.tube_path(_T(pts), t(0.016), "marble", sides=4, stage=0.56, tint=0.5)
        for j in (2, 4, 6):
            rr = er * math.cos(math.pi / 2 * j / 8) ** 0.8 + 0.012
            zz = z + eh * 0.42 + eh * 0.58 * math.sin(math.pi / 2 * j / 8)
            b.tube_path(_T([(ox + rr * math.cos(2 * math.pi * k / 20), oy + rr * math.sin(2 * math.pi * k / 20), zz) for k in range(21)]),
                        t(0.016), "marble", sides=4, stage=0.56, tint=0.5)
    m = b.mark()
    P.tripod(b, cx, cy - 1.1, PAVE + h)
    b.solid_since("pythia tripod", m)


@makes("plant", "soil")
def laurels(b, rng):
    """The god's laurel trees round the oracle, each in a round bed of earth in a marble kerb: a leaning trunk, a
    loose crown of dark glossy leaves."""
    g = random.Random(29)
    for k, (x, y, h) in enumerate(LAURELS):
        R = 0.55
        b.solid("laurel bed %d" % (k + 1), t(x - R), t(y - R), t(PAVE), t(x + R), t(y + R), t(PAVE + 0.16))
        b.lathe(t(x), t(y), t(PAVE), [(t(R), 0), (t(R), t(0.16)), (t(R - 0.1), t(0.16)), (t(R - 0.1), t(0.12)), (t(0.0), t(0.12))],
                "marble", sides=20 if b.detail else 6, stage=0.3, tint=0.6)
        b.lathe(t(x), t(y), t(PAVE + 0.12), [(t(R - 0.1), 0), (t(0.0), t(0.02))], "soil", sides=20 if b.detail else 6, stage=0.35,
                tint=0.4)
        z = PAVE + 0.13
        cr = 0.28 * h
        lean = (g.uniform(-0.15, 0.15), g.uniform(-0.15, 0.15))
        top = (x + lean[0], y + lean[1], z + h - cr * 0.9)
        b.prop("laurel %d" % (k + 1), t(x - cr - 0.25), t(y - cr - 0.25), t(PAVE + 0.16), t(x + cr + 0.25), t(y + cr + 0.25), t(z + h + 0.1))
        with b.making("plant"):
            b.log((t(x), t(y), t(z)), (t(top[0]), t(top[1]), t(top[2])), t(0.06 + 0.01 * h), sides=8 if b.detail else 4, stage=0.96,
                  tint=0.45)
            tint = g.uniform(0.3, 0.45)
            lobes = [(0.0, 0.0, 0.05, 0.62)]  # an irregular crown of leaf clumps, wider than tall, on two forks
            for j in range(7):
                a = 2 * math.pi * j / 7 + g.uniform(-0.3, 0.3)
                rad = g.uniform(0.45, 0.75)
                lobes.append((rad * math.cos(a), rad * math.sin(a), g.uniform(-0.35, 0.15), g.uniform(0.38, 0.5)))
            if b.detail:
                for a in (0.8, 3.6):  # two forks from the trunk's top into the crown
                    b.log((t(top[0]), t(top[1]), t(top[2] - 0.5 * cr)),
                          (t(top[0] + 0.45 * cr * math.cos(a)), t(top[1] + 0.45 * cr * math.sin(a)), t(top[2] - 0.05 * cr)),
                          t(0.04 + 0.006 * h), sides=6, stage=0.96, tint=0.45)
            for j, (lx, ly, lz, lr) in enumerate(lobes):  # the far view keeps the clumps, coarser
                rr = cr * lr
                K.blob(b, (top[0] + lx * cr, top[1] + ly * cr, top[2] + lz * cr), (1, 0, 0), (0, 1, 0), (0, 0, 1),
                       lambda u, v, w, rr=rr: rr * (1.0 - 0.25 * max(v, 0.0) ** 2), "leaves", rings=7 if b.detail else 4,
                       segs=10 if b.detail else 6, stage=0.97, tint=tint + 0.05 * (j % 3))


@makes("water")
def spring(b, rng):
    """On the east the sacred spring: a marble wall under a coping, a bronze spout in it pouring into a round marble
    basin below; cypresses behind the wall."""
    import bo_college as CO
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " spring wall")
    x0, y0, x1, y1 = SPRING_WALL
    h = SPRING_WALL_H - 0.16
    _ashlar(b, g, x0, y0, x1 - x0, y1 - y0, PAVE, h, (0.2, 0.45), True, block="spring wall")
    b.solid("spring wall coping", t(x0 - 0.06), t(y0 - 0.06), t(PAVE + h), t(x1 + 0.06), t(y1 + 0.06), t(PAVE + SPRING_WALL_H),
            block="spring wall")
    b.cbox(t(x0 - 0.06), t(y0 - 0.06), t(PAVE + h), t(x1 - x0 + 0.12), t(y1 - y0 + 0.12), t(0.16), t(0.015), "marble", stage=0.55,
           tint=0.65)
    cx, cy, r, rim = SPRING
    _wall_ends(b, x0, y0, x1, y1, SPRING_WALL_H, "urn", "spring wall")
    A.basin(b, "spring", cx, cy, r, PAVE, rim, wall=0.12, part="marble", tint=0.6)
    wz = PAVE + rim - 0.08
    sx, sy, sz = cx, y1, PAVE + 1.5
    b.prop("spring spout", t(sx - 0.14), t(y1), t(sz - 0.12), t(sx + 0.14), t(y1 + 0.42), t(sz + 0.14))
    b.tube_path(_T([(sx, y1 - 0.02, sz), (sx, y1 + 0.3, sz), (sx, y1 + 0.38, sz - 0.04)]), t(0.05), "bronze",
                sides=10 if b.detail else 4, stage=0.6, tint=0.45)
    if b.detail:
        b.lathe(t(sx), t(y1 + 0.005), t(sz), [(t(0.13), 0), (t(0.0), 0)], "bronze", sides=12, stage=0.6, tint=0.5)  # its boss
    pts = CO._stream(b, (sx, y1 + 0.38, sz - 0.04), (0.0, 1.1, 0.0), wz, 0.022, n=10)
    fall = pts[-1]
    dist = math.hypot(fall[0] - cx, fall[1] - cy)
    ang = math.atan2(fall[1] - cy, fall[0] - cx)
    A.pool_face(b, cx, cy, r - 0.12, wz, n=32 if b.detail else 10, ripples=(1, dist, ang))
    crng = random.Random(31)
    for k in range(3):
        with b.making("plant"):
            P.cypress(b, crng, x0 + 0.6 + (x1 - x0 - 1.2) * k / 2, y0 - 1.4, z=PAVE, h=3.6 + crng.uniform(-0.3, 0.4))


@makes("plant")
def apollo_greens(b, rng):
    """Laurels in pots by the porch's steps, cypresses at the plot's front corners."""
    for px in (5.2 + TX, 14.8 + TX):
        D.potted_plant(b, px, 10.9 + TY, scale=0.75, rng=rng, z=PAVE, name="laurel pot %.1f" % px, bloom=None)
    crng = random.Random(37)
    for x in (0.9, 31.1):
        P.cypress(b, crng, x, 19.1, z=PAVE, h=3.6 + crng.uniform(-0.2, 0.3))


def build_apollo(b, rng, room):
    b.wonk = 0.16  # 16 tiles wide
    paving(b, 32.0, 20.0, rng)
    with _level(**LOFTY):
        krepis(b, rng, dx=TX, dy=TY)
        temple(b, rng, room, lambda bb, c: sun_relief(bb, c), dx=TX, dy=TY)
    altar(b, rng, dx=TX, dy=TY, offering=libation_offering, ivy=False)
    apollo_colossus(b, rng)
    muses(b, rng)
    oracle(b, rng)
    laurels(b, rng)
    spring(b, rng)
    apollo_greens(b, rng)
    x0, y0, x1, y1 = LOFTY["TEMPLE"]
    gx, gy = ARTEMIS_GOD
    temenos(b, rng, 32.0, 20.0)
    scaffolds(b, [((x0 + TX, y0 + TY, x1 + TX, y1 + TY), LOFTY_H), (SPRING_WALL, SPRING_WALL_H + 0.6),
                  ((gx - 0.9, gy - 0.9, gx + 0.9, gy + 0.9), GOD_DIE[1] + GOD_H + 0.6)])


# --- the Arbor of Athena (16 x 12, ch. 78 pt 16) -----------------------------------------------------------------------
# Athena (common knowledge): goddess of wisdom, crafts and the city's defence; the owl, the olive she gave the city,
# the crested helmet, the spear and the round shield with the gorgon's head; on her hill the porch whose roof is
# carried by six maidens (caryatids) and the walled enclosure of her sacred olive. The plot (32 x 24 m): the temple of
# the Grove moved to the middle (TX east, AY south); on the west the maidens' porch on a high podium against a
# marble back wall; on the east the sacred olive in its low walled enclosure; eight sculptures (data/gods.json
# `sculptures`): the six maidens and two bronze owls on Doric columns by the steps; the bronze Athena in arms on the
# great pedestal at the entrance in the south-west. The front corners are the olive grove's (SPECIAL), left bare.

AY = 6.0
ATHENA_GOD = (GOD[0] + 0.6, GOD[1] + AY + 2.5)
OWL_COLUMNS = ((MAENADS[0] + TX, MAENAD_Y + AY), (MAENADS[1] + TX, MAENAD_Y + AY))
PORCH = (1.6, 5.2, 9.4, 9.0)  # the podium: x0, y0, x1, y1
PORCH_POD = 1.4  # the podium's height over the paving
PORCH_WALL = 0.5  # the back wall's depth (north)
MAIDEN_H = 2.2
MAIDENS_AT = ((2.5, 8.2), (4.6, 8.2), (6.4, 8.2), (8.5, 8.2), (2.5, 6.6), (8.5, 6.6))
ENCLOSURE = (23.0, 3.6, 29.4, 9.6)  # x0, y0, x1, y1
ENCLOSURE_H = 1.0
ENCLOSURE_GATE = 2.2  # the gap in the south wall, the gate's piers in it
GATE_H = 2.1  # the gate piers' height over the paving
OLIVE = (26.2, 6.1, 4.6)  # x, y, height


@D.finishing
def owl_relief(b, c):
    """A gilt owl seen from the front on the pediment's face: the body, the round head, two big eyes."""
    x, y, z = c
    b.prop("pediment owl", t(x - 0.3), t(y), t(z - 0.42), t(x + 0.3), t(y + 0.12), t(z + 0.4))
    if not b.detail:
        b.box(t(x - 0.22), t(y), t(z - 0.38), t(0.44), t(0.06), t(0.74), "gilt_bronze", stage=0.9)
        return
    def ell(cx, cz, rx, rz, ry=0.05, part="gilt_bronze", tint=0.55):
        K.blob(b, (cx, y + ry, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda u, v, w: 1.0 / math.sqrt((u / rx) ** 2 + (v / rz) ** 2 + (w / ry) ** 2), part, rings=8, segs=12, stage=0.9,
               tint=tint)
    ell(x, z - 0.12, 0.2, 0.26)  # the body
    ell(x, z + 0.2, 0.21, 0.16, tint=0.6)  # the head
    for side in (-1, 1):
        ell(x + side * 0.12, z - 0.12, 0.07, 0.2, ry=0.06, tint=0.45)  # the folded wings
        K.revolve(b, (x + side * 0.085, y + 0.07, z + 0.22), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.07, 0.0), (0.066, 0.025), (0.0, 0.03)],
                  "gilt_bronze", sides=14, stage=0.9, tint=0.7)  # the eye's disc
        K.revolve(b, (x + side * 0.085, y + 0.1, z + 0.22), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.028, 0.0), (0.0, 0.012)], "black_marble",
                  sides=10, stage=0.9, tint=0.5)
    b.lathe(t(x), t(y + 0.1), t(z + 0.04), [(t(0.025), 0), (t(0.0), t(0.08))], "gilt_bronze", sides=6, stage=0.9)  # the beak


def athena_colossus(b, rng):
    """The great Athena in bronze at the entrance: on a tall pedestal with a wreath in relief, in a long robe, the
    crested helmet pushed up off her face, the spear raised in her right hand, the round shield on her left arm
    with the gorgon's gilt head on it."""
    cx, cy = ATHENA_GOD
    dw, dh = GOD_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.24, part="bronze", leaves=18)
    s = GOD_H / 1.7
    m = b.mark()
    SC.figure(b, cx, cy, z, GOD_H, robed=True, raised=True, spear=True, tint=0.4)
    _armed(b, cx, cy, z, s, tint=0.4)
    ax = (-0.5, 0.866, 0.0)  # the shield's axis; the gorgon on its face
    face = 0.08 * 0.8 * s
    c = (cx - 0.33 * s + ax[0] * face, cy + 0.12 * s + ax[1] * face, z + 1.0 * s)
    K.revolve(b, c, ax, [(0.0, 0.0), (0.075 * s, 0.0), (0.07 * s, 0.02 * s), (0.0, 0.03 * s)], "gilt_bronze",
              sides=14 if b.detail else 6, stage=0.93, tint=0.6)
    b.solid_since("colossus", m)


def owl_columns(b, rng):
    """Two of the eight sculptures (data/gods.json `sculptures`): bronze owls on Doric columns on pedestals either
    side of the steps, the votive columns of her hill."""
    for k, (x, y) in enumerate(OWL_COLUMNS):
        z = MO.die(b, x, y, PAVE, 0.36, 0.7, meander=b.detail)
        D.doric_column(b, x, y, z, 2.3, radius=0.19, stage=0.4, group="owl column %d" % (k + 1))
        m = b.mark()
        GR.owl(b, x, y, z + 2.3, s=2.4)
        b.solid_since("owl %d" % (k + 1), m)


def maidens_porch(b, rng):
    """On the west the maidens' porch: a high podium of marble blocks with a moulded top, a marble back wall to the
    north; six of the eight sculptures (data/gods.json `sculptures`), marble maidens in long robes, four in front and
    one behind each front corner, each carrying on her head a cushion capital under the architrave; over them the
    beams and a flat marble roof with a cornice."""
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " porch")
    x0, y0, x1, y1 = PORCH
    _ashlar(b, g, x0, y0, x1 - x0, y1 - y0, PAVE, PORCH_POD - 0.14, (0.18, 0.3), True, block="porch podium")
    zp = PAVE + PORCH_POD
    b.solid("porch floor", t(x0 - 0.06), t(y0), t(zp - 0.14), t(x1 + 0.06), t(y1 + 0.06), t(zp), block="porch podium")
    b.cbox(t(x0 - 0.06), t(y0), t(zp - 0.14), t(x1 - x0 + 0.12), t(y1 - y0 + 0.06), t(0.14), t(0.015), "marble", stage=0.32, tint=0.66)
    s = MAIDEN_H / 1.7
    zc = zp + 1.755 * s  # the heads' tops, the capitals' feet
    zb = zc + 0.26  # the capitals' tops, the beams' feet
    BH = 0.42
    zr = zb + BH  # the roof slab's foot
    _ashlar(b, g, x0, y0, x1 - x0, PORCH_WALL, zp, zr - zp, (0.4, 0.55), True, block="porch wall")
    for k, (x, y) in enumerate(MAIDENS_AT):
        m = b.mark()
        SC.figure(b, x, y, zp, MAIDEN_H, part="marble", robed=True, raised=False, spear=False, tint=0.62)
        b.solid_since("maiden %d" % (k + 1), m)
        b.solid("maiden capital %d" % (k + 1), t(x - 0.24), t(y - 0.24), t(zc), t(x + 0.24), t(y + 0.24), t(zb))
        b.lathe(t(x), t(y), t(zc - 0.02), [(t(0.11), 0), (t(0.12), t(0.1)), (t(0.2), t(0.16)), (t(0.0), t(0.16))], "marble",
                sides=16 if b.detail else 6, stage=0.6, tint=0.6)  # the basket on her head and the cushion
        b.cbox(t(x - 0.24), t(y - 0.24), t(zb - 0.1), t(0.48), t(0.48), t(0.1), t(0.01), "marble", stage=0.6, tint=0.64)
    fy = MAIDENS_AT[0][1]  # the front beam and the side beams back to the wall
    xl, xr = MAIDENS_AT[0][0], MAIDENS_AT[3][0]
    beams = [(xl - 0.28, fy - 0.26, xr + 0.28, fy + 0.26), (xl - 0.26, y0 + PORCH_WALL, xl + 0.26, fy - 0.26),
             (xr - 0.26, y0 + PORCH_WALL, xr + 0.26, fy - 0.26)]
    for k, (a0, b0, a1, b1) in enumerate(beams):
        b.solid("porch beam %d" % (k + 1), t(a0), t(b0), t(zb), t(a1), t(b1), t(zr), block="porch roof")
        b.cbox(t(a0), t(b0), t(zb), t(a1 - a0), t(b1 - b0), t(BH), t(0.012), "marble", stage=0.7, tint=0.62)
    if b.detail:  # the rosettes on the front beam's face
        for k in range(9):
            rx = xl - 0.1 + (xr - xl + 0.2) * k / 8
            K.revolve(b, (rx, fy + 0.26, zb + BH / 2), (0.0, 1.0, 0.0), [(0.06, 0.0), (0.045, 0.02), (0.0, 0.025)], "marble", sides=8,
                      stage=0.71, tint=0.75)
    rx0, ry0, rx1, ry1 = x0 + 0.3, y0, x1 - 0.3, fy + 0.4  # the roof slab and its cornice
    b.solid("porch roof", t(rx0), t(ry0), t(zr), t(rx1), t(ry1), t(zr + 0.3), block="porch roof")
    b.cbox(t(rx0), t(ry0), t(zr), t(rx1 - rx0), t(ry1 - ry0), t(0.3), t(0.02), "marble", stage=0.8, tint=0.66)
    if b.detail:
        D.meander(b, rx0 + 0.1, ry1, rx1 - rx0 - 0.2, zr + 0.08, along_x=True, outward=1, unit=0.07, part="red_paint", stage=0.81)
    return zr + 0.3


@makes("plant", "soil", "food", "cloth")
def sacred_olive(b, rng):
    """On the east the sacred olive the goddess gave the city, in its enclosure: a low wall of marble blocks under a
    coping, earth inside, the gate to the south (sacred_gate); the old tree on a ring of marble round its foot: roots
    gripping the earth, three stems twisted round each other with burls, nine limbs each forking into twigs, an open
    crown of grey-green clumps, ripe olives in it, the wool fillets of the pilgrims tied to its lower limbs."""
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " enclosure")
    x0, y0, x1, y1 = ENCLOSURE
    h = ENCLOSURE_H - 0.12
    d = 0.4
    mid = (x0 + x1) / 2
    gl, gr = mid - ENCLOSURE_GATE / 2, mid + ENCLOSURE_GATE / 2
    runs = [(x0, y0, x1 - x0, d, True), (x0, y0 + d, d, y1 - y0 - d, False), (x1 - d, y0 + d, d, y1 - y0 - d, False),
            (x0 + d, y1 - d, gl - x0 - d, d, True), (gr, y1 - d, x1 - d - gr, d, True)]
    for k, (ax, ay, w, dd, along) in enumerate(runs):
        _ashlar(b, g, ax, ay, w, dd, PAVE, h, (0.2, 0.3), along, block="enclosure %d" % (k + 1))
        b.solid("enclosure coping %d" % (k + 1), t(ax - 0.04), t(ay - 0.04), t(PAVE + h), t(ax + w + 0.04), t(ay + dd + 0.04),
                t(PAVE + ENCLOSURE_H), block="enclosure %d" % (k + 1))
        b.cbox(t(ax - 0.04), t(ay - 0.04), t(PAVE + h), t(w + 0.08), t(dd + 0.08), t(0.12), t(0.012), "marble", stage=0.35, tint=0.66)
    b.box(t(x0 + d), t(y0 + d), t(PAVE - 0.02), t(x1 - x0 - 2 * d), t(y1 - y0 - 2 * d), t(0.05), "soil", stage=0.36, tint=0.45)
    b.solid("enclosure earth", t(x0 + d), t(y0 + d), t(PAVE), t(x1 - d), t(y1 - d), t(PAVE + 0.03))
    sacred_gate(b, rng)
    ox, oy, H = OLIVE
    z = PAVE + 0.03
    KR, KH = 0.95, 0.22  # the marble ring round its foot, earth inside it
    b.solid("olive ring", t(ox - KR), t(oy - KR), t(z), t(ox + KR), t(oy + KR), t(z + KH))
    b.lathe(t(ox), t(oy), t(z), [(t(KR), 0), (t(KR), t(KH)), (t(KR - 0.16), t(KH)), (t(KR - 0.16), t(KH - 0.04)), (t(0.0), t(KH - 0.04))],
            "marble", sides=28 if b.detail else 8, stage=0.37, tint=0.62)
    b.lathe(t(ox), t(oy), t(z + KH - 0.04), [(t(KR - 0.16), 0), (t(0.0), t(0.03))], "soil", sides=28 if b.detail else 8, stage=0.38,
            tint=0.4)
    zg = z + KH - 0.02  # the ground in the ring
    cz = z + 0.6 * H  # the crown's middle
    fork = (ox + 0.12, oy - 0.05, cz - 0.75)  # where the stems part into the limbs
    big = []
    for j in range(9):
        a = 2 * math.pi * j / 9 + g.uniform(-0.25, 0.25)
        rad = g.uniform(1.2, 1.7) if j % 2 == 0 else g.uniform(0.7, 1.1)
        big.append((ox + rad * math.cos(a), oy + rad * math.sin(a), cz + g.uniform(-0.25, 0.3), g.uniform(0.42, 0.55), a))
    small = []
    for (lx, ly, lz, lr, a) in big:  # two smaller clumps at the end of each limb's twigs
        for side in (-1, 0, 1):
            aa = a + side * g.uniform(0.3, 0.55)
            rr = math.hypot(lx - ox, ly - oy) + g.uniform(0.25, 0.6)
            small.append((ox + rr * math.cos(aa), oy + rr * math.sin(aa), lz + g.uniform(-0.2, 0.4), g.uniform(0.26, 0.38), lx, ly, lz))
    top = [(ox + 0.2, oy - 0.1, cz + 0.8, 0.55), (ox - 0.5, oy + 0.35, cz + 0.6, 0.5), (ox + 0.6, oy + 0.5, cz + 0.4, 0.48), (ox - 0.2, oy - 0.6, cz + 0.55, 0.45)]
    clumps = [(c[0], c[1], c[2], c[3]) for c in big] + [(c[0], c[1], c[2], c[3]) for c in small] + top
    reach = max(math.hypot(cx_ - ox, cy_ - oy) + cr for cx_, cy_, _, cr in clumps) + 0.12
    low = min(cz_ - cr * 0.7 for _, _, cz_, cr in clumps)
    b.prop("sacred olive trunk", t(ox - 0.5), t(oy - 0.5), t(z + KH), t(ox + 0.5), t(oy + 0.5), t(low - 0.05))
    b.prop("sacred olive crown", t(ox - reach), t(oy - reach), t(low - 0.05), t(ox + reach), t(oy + reach),
           t(max(cz_ + cr * 0.7 for _, _, cz_, cr in clumps) + 0.1))
    fine = b.detail
    with b.making("plant"):
        if fine:
            for k in range(6):  # the roots gripping the earth in the ring
                a = 2 * math.pi * k / 6 + 0.3
                b.tube_path(_T([(ox + 0.14 * math.cos(a), oy + 0.14 * math.sin(a), zg + 0.35), (ox + 0.38 * math.cos(a), oy + 0.38 * math.sin(a), zg + 0.08),
                                (ox + 0.62 * math.cos(a + 0.15), oy + 0.62 * math.sin(a + 0.15), zg - 0.02)]), lambda f: t(0.1 - 0.07 * f), "bark",
                            sides=6, stage=0.9, tint=0.36)
        for k in range(3 if fine else 1):  # three stems twisted round each other
            ph = 2 * math.pi * k / 3
            n = 12 if fine else 4
            pts = [(ox + (0.17 - 0.05 * f) * math.cos(ph + 3.0 * f) + (fork[0] - ox) * f, oy + (0.17 - 0.05 * f) * math.sin(ph + 3.0 * f) + (fork[1] - oy) * f,
                    zg - 0.02 + (fork[2] - zg + 0.02) * f) for f in [i / n for i in range(n + 1)]]
            b.tube_path(_T(pts), (lambda f: t(0.15 - 0.05 * f)) if fine else (lambda f: t(0.3 - 0.1 * f)), "bark",
                        sides=8 if fine else 5, stage=0.9, tint=0.34 + 0.08 * k)
        if fine:
            for k in range(5):  # the burls of an old trunk
                a = g.uniform(0, 2 * math.pi)
                zz = zg + g.uniform(0.3, fork[2] - zg - 0.2)
                f = (zz - zg) / (fork[2] - zg)
                K.blob(b, (ox + (fork[0] - ox) * f + 0.2 * math.cos(a), oy + (fork[1] - oy) * f + 0.2 * math.sin(a), zz), (1, 0, 0), (0, 0, 1),
                       (0, 1, 0), lambda u, v, w, r=g.uniform(0.07, 0.11): r, "bark", rings=4, segs=6, stage=0.9, tint=0.3)
        for k, (lx, ly, lz, lr, a) in enumerate(big if fine else big[::2]):  # the limbs, bent once, up to their clumps
            mid_ = (fork[0] + (lx - fork[0]) * 0.5 + 0.15 * math.cos(a + 1.2), fork[1] + (ly - fork[1]) * 0.5 + 0.15 * math.sin(a + 1.2),
                    fork[2] + (lz - fork[2]) * 0.35)
            b.tube_path(_T([fork, mid_, (lx, ly, lz - 0.25)]), lambda f: t(0.11 - 0.06 * f), "bark", sides=7 if fine else 4, stage=0.9,
                        tint=0.4)
        if fine:
            for (sx, sy, sz, sr, lx, ly, lz) in small:  # the twigs from the limbs' ends to the small clumps
                b.tube_path(_T([(lx, ly, lz - 0.25), (sx, sy, sz - 0.1)]), lambda f: t(0.04 - 0.02 * f), "bark", sides=5, stage=0.91, tint=0.45)
        for k, (lx, ly, lz, lr) in enumerate(clumps):  # the crown: grey-green clumps, their tints silver to dark
            ph = g.uniform(0, 6)
            K.blob(b, (lx, ly, lz), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda a_, e, f, r=lr, ph=ph: r / math.sqrt(a_ * a_ + (e / 0.7) ** 2 + f * f) * (1.0 + (0.22 * math.sin(7 * a_ + ph) * math.cos(5 * f + ph) if fine else 0.0)),
                   "olive_leaves", rings=8 if fine else 4, segs=12 if fine else 6, stage=0.97, tint=0.32 + 0.09 * (k % 4))
    if fine:
        with b.making("food"):  # ripe olives on the clumps' undersides
            for k, (lx, ly, lz, lr) in enumerate(clumps):
                for j in range(3):
                    a = g.uniform(0, 2 * math.pi)
                    e = g.uniform(-0.75, -0.2)
                    rr = lr * 0.96
                    p_ = (lx + rr * math.sqrt(1 - e * e) * math.cos(a), ly + rr * math.sqrt(1 - e * e) * math.sin(a), lz + rr * 0.7 * e)
                    K.blob(b, p_, (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.025 * (1.0 + 0.3 * abs(v)), "olive_ripe", rings=3, segs=5,
                           stage=0.975, tint=0.4 + 0.1 * (j % 2))
        with b.making("cloth"):  # the pilgrims' wool fillets tied to three lower limbs, hanging down
            for k, (lx, ly, lz, lr, a) in enumerate(big[1:7:2]):
                px, py, pz = fork[0] + (lx - fork[0]) * 0.42, fork[1] + (ly - fork[1]) * 0.42, fork[2] + (lz - fork[2]) * 0.3 + 0.05
                for j, part in enumerate(("scarlet_cloth", "linen")):
                    off = 0.04 * (j - 0.5)
                    b.tube_path(_T([(px + off, py, pz), (px + off + 0.03, py + 0.02, pz - 0.25), (px + off - 0.02, py + 0.04, pz - 0.55 - 0.08 * k)]),
                                t(0.014), part, sides=4, stage=0.976, tint=0.5)


def sacred_gate(b, rng):
    """The enclosure's gate (owner 2026-12-06: "dodaj ozdobną bramkę"): two marble piers ending the south wall (R-022),
    a beam over them with rosettes, a low pediment on it with a gilt olive wreath and palmettes at its apex and ends,
    two bronze lattice leaves opened in against the wall."""
    x0, y0, x1, y1 = ENCLOSURE
    mid = (x0 + x1) / 2
    gl, gr = mid - ENCLOSURE_GATE / 2, mid + ENCLOSURE_GATE / 2
    pw, pd, ph = 0.56, 0.62, GATE_H
    py = y1 - 0.2 - pd / 2  # the piers centred on the wall
    piers = ((gl - 0.12, py), (gr + 0.12 - pw, py))
    for k, (px, pyy) in enumerate(piers):
        D.wall_end(b, px, pyy, pw, pd, PAVE, ph, finial=None, name="gate pier %d" % (k + 1))
    xa, xb = piers[0][0] - 0.06, piers[1][0] + pw + 0.06  # the beam
    ya, yb = py - 0.04, py + pd + 0.04
    zb = PAVE + ph
    b.solid("gate beam", t(xa), t(ya), t(zb), t(xb), t(yb), t(zb + 0.32), block="gate")
    b.cbox(t(xa), t(ya), t(zb), t(xb - xa), t(yb - ya), t(0.32), t(0.012), "marble", stage=0.62, tint=0.64)
    if b.detail:
        D.meander(b, xa + 0.08, yb, xb - xa - 0.16, zb + 0.1, along_x=True, outward=1, unit=0.06, part="red_paint", stage=0.63)
    zp = zb + 0.32  # the pediment: a low marble triangle, its face south
    rise = 0.46
    b.solid("gate pediment", t(xa + 0.5), t(ya + 0.06), t(zp), t(xb - 0.5), t(yb - 0.06), t(zp + rise), block="gate")
    K.plate(b, [(xa, (ya + yb) / 2, zp), (xb, (ya + yb) / 2, zp), ((xa + xb) / 2, (ya + yb) / 2, zp + rise)], (0.0, 1.0, 0.0), yb - ya - 0.12,
            "marble", stage=0.64, tint=0.66)
    MO.wreath(b, ((xa + xb) / 2, yb - 0.06, zp + rise * 0.38), (0, 1), 0.13, part="gilt_bronze", leaves=14)
    for k, (px, pz, sz) in enumerate((((xa + xb) / 2, zp + rise, 0.42), (xa + 0.18, zp, 0.28), (xb - 0.18, zp, 0.28))):
        b.prop("gate palmette %d" % (k + 1), t(px - sz), t(yb - 0.14), t(pz), t(px + sz), t(yb - 0.02), t(pz + sz + 0.06))
        D.palmette_plate(b, px, yb - 0.08, pz, sz)
    fine = b.detail
    lw, lh = (gr - gl - 0.24) / 2 - 0.1, 1.5  # the leaves, opened in (north) against the wall's inner face
    for k, (hx, sgn) in enumerate(((piers[0][0] + pw + 0.1, 1), (piers[1][0] - 0.1, -1))):
        hy = py + 0.06
        ang = math.radians(80)
        ex, ey = hx + sgn * lw * math.cos(ang), hy - lw * math.sin(ang)
        b.prop("gate leaf %d" % (k + 1), t(min(hx, ex) - 0.03), t(ey - 0.03), t(PAVE + 0.04), t(max(hx, ex) + 0.03), t(hy + 0.03),
               t(PAVE + 0.04 + lh))
        def at(u, v, hx=hx, hy=hy, sgn=sgn):  # u along the leaf from its hinge, v up
            return (hx + sgn * u * math.cos(ang), hy - u * math.sin(ang), PAVE + 0.06 + v)
        frame = [at(0, 0), at(lw, 0), at(lw, lh - 0.04), at(0, lh - 0.04), at(0, 0)]
        b.tube_path(_T(frame), t(0.025), "bronze", sides=6 if fine else 3, stage=0.7, tint=0.45)
        if fine:
            for j in range(1, 5):  # the uprights with finials over the rail
                u = lw * j / 5
                b.tube_path(_T([at(u, 0), at(u, lh + 0.08)]), t(0.012), "bronze", sides=4, stage=0.7, tint=0.5)
                b.lathe(*[t(c) for c in at(u, lh + 0.08)], [(t(0.025), 0), (t(0.0), t(0.07))], "gilt_bronze", sides=6, stage=0.71, tint=0.6)
            for j in range(4):  # the lattice: diagonals both ways
                v0 = 0.15 + (lh - 0.4) * j / 3
                b.tube_path(_T([at(0, v0), at(lw, v0 + 0.25)]), t(0.01), "bronze", sides=4, stage=0.7, tint=0.5)
                b.tube_path(_T([at(0, v0 + 0.25), at(lw, v0)]), t(0.01), "bronze", sides=4, stage=0.7, tint=0.5)
        else:
            b.tube_path(_T([at(lw / 2, 0), at(lw / 2, lh - 0.04)]), t(0.02), "bronze", sides=3, stage=0.7, tint=0.45)


@makes("plant")
def athena_greens(b, rng):
    """Olive saplings in pots by the steps, cypresses at the back corners (the front ones are the grove's)."""
    for px in (5.2 + TX, 14.8 + TX):
        D.potted_plant(b, px, 10.9 + AY, scale=0.75, rng=rng, z=PAVE, name="pot %.1f" % px, bloom=None)
    crng = random.Random(41)
    for x, y in ((0.9, 1.4), (31.1, 1.4)):
        P.cypress(b, crng, x, y, z=PAVE, h=3.6 + crng.uniform(-0.2, 0.3))


def build_athena(b, rng, room):
    b.wonk = 0.16  # 16 tiles wide
    paving(b, 32.0, 24.0, rng, SPECIAL["sanctuary_athena"], bare=(ENCLOSURE,))
    with _level(**LOFTY):
        krepis(b, rng, dx=TX, dy=AY)
        temple(b, rng, room, lambda bb, c: owl_relief(bb, c), dx=TX, dy=AY)
    altar(b, rng, dx=TX, dy=AY, offering=libation_offering, ivy=False)
    athena_colossus(b, rng)
    owl_columns(b, rng)
    top = maidens_porch(b, rng)
    sacred_olive(b, rng)
    athena_greens(b, rng)
    x0, y0, x1, y1 = LOFTY["TEMPLE"]
    gx, gy = ATHENA_GOD
    mid = (ENCLOSURE[0] + ENCLOSURE[2]) / 2
    temenos(b, rng, 32.0, 24.0)
    scaffolds(b, [((x0 + TX, y0 + AY, x1 + TX, y1 + AY), LOFTY_H), (PORCH, top - PAVE + 0.6),
                  ((mid - ENCLOSURE_GATE / 2 - 0.2, ENCLOSURE[3] - 0.6, mid + ENCLOSURE_GATE / 2 + 0.2, ENCLOSURE[3] + 0.2), GATE_H + 1.4),
                  ((gx - 0.9, gy - 0.9, gx + 0.9, gy + 0.9), GOD_DIE[1] + GOD_H + 0.6)])



# --- The sanctuary of Atlas (14 x 14 tiles, 28 x 28 m) --------------------------------------------------------------
# Atlas (common knowledge): the Titan who carries the sky on his shoulders at the western edge of the world, the
# father of the Hesperides, the nymphs who keep the garden of the golden apples with the serpent coiled round its
# tree; the kneeling Atlas with the starry globe of the sky in later sculpture; the teacher of the stars. The game
# (P:22-23, data/gods.json): his sanctuary blesses the stonecutters. The plot: the temple of the Grove moved to the
# middle (LX east, LY south), a stoa for pilgrims either side of it at the back, the bronze Atlas lifting the starry
# globe on the great pedestal at the entrance, the walled garden of the Hesperides in the south-west (the four
# sculptures, marble Hesperides, round the tree of golden apples with the bronze serpent), the stonecutters' votive
# stack of white and dark marble blocks in the south-east.

LX, LY = 4.0, 3.0
ATLAS_STOAS = ((0.8, 1.0, 8.0, 7.0), (20.0, 1.0, 27.2, 7.0))
ATLAS_GOD = (14.0, 20.2)  # the colossus's pedestal's middle
ATLAS_DIE = (1.1, 1.8)  # its half width, its height
ATLAS_H = 4.2  # the Titan from his soles
GLOBE_R = 1.25
GARDEN = (1.0, 13.4, 10.0, 23.4)  # x0, y0, x1, y1 of its walls
GARDEN_H = 1.0
GARDEN_GATE = 2.2
APPLE_TREE = (5.5, 18.0, 2.8)  # x, y, scale (bo_orchard.tree)
HESPERIDES = ((2.3, 14.7), (8.7, 14.7), (2.3, 21.3), (8.7, 21.3))
HESPERID_H = 2.0
STONES = (18.0, 14.4, 27.0, 22.4)  # the votive stack's platform: x0, y0, x1, y1


@D.finishing
def globe_relief(b, c):
    """The starry globe in gilt on the pediment's face: a disc with the band of the zodiac across it."""
    x, y, z = c
    b.prop("pediment globe", t(x - 0.36), t(y), t(z - 0.36), t(x + 0.36), t(y + 0.1), t(z + 0.36))
    K.revolve(b, (x, y, z), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.32, 0.0), (0.3, 0.04), (0.0, 0.06)], "gilt_bronze",
              sides=20 if b.detail else 8, stage=0.9, tint=0.5)
    if b.detail:  # the zodiac's band, tilted, and the equator
        for tilt, part in ((0.41, "gilt_bronze"), (0.0, "orichalc")):
            c_, s_ = 0.29 * math.cos(tilt), 0.29 * math.sin(tilt)
            b.tube_path(_T([(x - c_, y + 0.065, z - s_), (x + c_, y + 0.065, z + s_)]), t(0.022 if tilt else 0.016), part, sides=5,
                        stage=0.9, tint=0.65)


@makes("food")
def apples_offering(b, rng, x0, y0, x1, y1, top):
    """Atlas's: a bronze bowl heaped with golden apples, a censer by it."""
    px, py = x0 + 0.65, (y0 + y1) / 2
    b.prop("altar bowl", t(px - 0.22), t(py - 0.22), t(top), t(px + 0.22), t(py + 0.22), t(top + 0.22))
    b.lathe(t(px), t(py), t(top), [(t(0.06), 0), (t(0.17), t(0.04)), (t(0.21), t(0.1)), (t(0.2), t(0.11))], "bronze",
            sides=20 if b.detail else 8, stage=0.95, tint=0.5)
    g = random.Random(b.name.replace("_lod1", "") + " apples")
    for k in range(9 if b.detail else 3):
        a, r = 2 * math.pi * k / 7, (0.0 if k == 8 else 0.1)
        zz = top + (0.12 if k == 8 else 0.06)
        b.lathe(t(px + r * math.cos(a)), t(py + r * math.sin(a)), t(zz), [(t(0.0), 0), (t(0.045), t(0.02)), (t(0.05), t(0.05)),
                (t(0.0), t(0.09))], "gilt_bronze", sides=10 if b.detail else 5, stage=0.95, tint=g.uniform(0.45, 0.7))
    cx = x1 - 0.6
    b.prop("altar censer", t(cx - 0.13), t(py - 0.13), t(top), t(cx + 0.13), t(py + 0.13), t(top + 0.55))
    b.lathe(t(cx), t(py), t(top), [(t(0.12), 0), (t(0.1), t(0.03)), (t(0.025), t(0.06)), (t(0.02), t(0.42)), (t(0.05), t(0.44)),
                                   (t(0.11), t(0.5)), (t(0.1), t(0.55)), (t(0.0), t(0.55))], "bronze",
            sides=16 if b.detail else 6, stage=0.95, tint=0.45)


def _sky_globe(b, cx, cy, cz, r):
    """The sky as a globe: a ball painted deep blue, gilt stars on it, the equator in orichalc, the band of the
    zodiac (tilted 24 degrees) and two rings through the poles in gilt bronze."""
    fine = b.detail
    for rad, part in ((r - 0.012, "marble"), (r, "blue_paint")):  # the paint on a marble ball
        K.blob(b, (cx, cy, cz), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w, rad=rad: rad, part, rings=14 if fine else 6,
               segs=24 if fine else 8, stage=0.94, tint=0.35)
    n = 48 if fine else 0
    rr = r * 1.012  # the rings, a little proud of the ball

    def ring(axis_tilt, turn, part, rad, w):
        pts = []
        for i in range(n if fine else 12):
            a = 2 * math.pi * i / (n if fine else 12)
            px, py, pz = math.cos(a), math.sin(a), 0.0
            py, pz = py * math.cos(axis_tilt) - pz * math.sin(axis_tilt), py * math.sin(axis_tilt) + pz * math.cos(axis_tilt)
            px, py = px * math.cos(turn) - py * math.sin(turn), px * math.sin(turn) + py * math.cos(turn)
            pts.append((cx + rad * px, cy + rad * py, cz + rad * pz))
        pts.append(pts[0])
        b.tube_path(_T(pts), t(w), part, sides=6 if fine else 3, stage=0.95, tint=0.6, caps=False)
    ring(0.0, 0.0, "orichalc", rr, 0.045)  # the equator
    ring(math.radians(24), 0.4, "gilt_bronze", rr * 1.01, 0.07)  # the zodiac
    if fine:
        ring(math.pi / 2, 0.0, "gilt_bronze", rr, 0.03)  # the colures
        ring(math.pi / 2, math.pi / 2, "gilt_bronze", rr, 0.03)
        g = random.Random("atlas stars")
        for k in range(60):  # the stars: small gilt studs
            u, v = g.uniform(-1.0, 1.0), g.uniform(0, 2 * math.pi)
            q = math.sqrt(1 - u * u)
            d = (q * math.cos(v), q * math.sin(v), u)
            K.revolve(b, (cx + r * d[0], cy + r * d[1], cz + r * d[2]), d, [(0.0, 0.0), (0.035, 0.0), (0.0, 0.02)], "gilt_bronze",
                      sides=5, stage=0.95, tint=g.uniform(0.5, 0.8))


def atlas_colossus(b, rng):
    """The great Atlas in bronze at the entrance: on a tall pedestal with a wreath in relief, the Titan standing,
    both arms up with the palms flat over his head, carrying the starry globe of the sky on them."""
    cx, cy = ATLAS_GOD
    dw, dh = ATLAS_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.28, part="bronze", leaves=20)
    s = ATLAS_H / 1.7
    m = b.mark()
    SC.figure(b, cx, cy, z, ATLAS_H, lift=True, spear=False, tint=0.4)
    b.solid_since("colossus", m)
    m = b.mark()
    _sky_globe(b, cx, cy, z + 1.92 * s + GLOBE_R - 0.06, GLOBE_R)
    b.solid_since("sky globe", m)


def _apple_lobes(name):
    """The lobes of bo_orchard.tree's crown for a tree of this name (the same draw)."""
    g = random.Random(name)
    return [(0.0, 0.0, 0.12, 0.52)] + [(0.4 * math.cos(a), 0.4 * math.sin(a), g.uniform(-0.08, 0.06), 0.4)
                                       for a in [k * 2 * math.pi / 6 + g.uniform(-0.25, 0.25) for k in range(6)]]


@makes("plant", "soil")
def hesperides_garden(b, rng):
    """The garden of the Hesperides in the south-west: a low wall of marble blocks under a coping, earth and grass
    inside, the gate to the south between two piers with gilt palmettes (R-022); the tree of the golden apples in the
    middle, a bronze serpent coiled up its trunk; the four marble Hesperides round it on low pedestals (the four
    sculptures, data/gods.json)."""
    import bo_orchard as OR
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " garden")
    x0, y0, x1, y1 = GARDEN
    h = GARDEN_H - 0.12
    d = 0.4
    mid = (x0 + x1) / 2
    gl, gr = mid - GARDEN_GATE / 2, mid + GARDEN_GATE / 2
    runs = [(x0, y0, x1 - x0, d, True), (x0, y0 + d, d, y1 - y0 - d, False), (x1 - d, y0 + d, d, y1 - y0 - d, False),
            (x0 + d, y1 - d, gl - x0 - d, d, True), (gr, y1 - d, x1 - d - gr, d, True)]
    for k, (ax, ay, w, dd, along) in enumerate(runs):
        _ashlar(b, g, ax, ay, w, dd, PAVE, h, (0.2, 0.3), along, block="garden wall %d" % (k + 1))
        b.solid("garden coping %d" % (k + 1), t(ax - 0.04), t(ay - 0.04), t(PAVE + h), t(ax + w + 0.04), t(ay + dd + 0.04),
                t(PAVE + GARDEN_H), block="garden wall %d" % (k + 1))
        b.cbox(t(ax - 0.04), t(ay - 0.04), t(PAVE + h), t(w + 0.08), t(dd + 0.08), t(0.12), t(0.012), "marble", stage=0.35, tint=0.66)
    for k, px in enumerate((gl - 0.5, gr - 0.1)):  # R-022: the gate's piers end the south wall
        D.wall_end(b, px, y1 - d - 0.1, 0.6, d + 0.2, PAVE, GARDEN_H + 0.3, finial="palmette", name="garden pier %d" % (k + 1),
                   stage=0.36)
    b.box(t(x0 + d), t(y0 + d), t(PAVE - 0.02), t(x1 - x0 - 2 * d), t(y1 - y0 - 2 * d), t(0.05), "soil", stage=0.36, tint=0.45)
    b.solid("garden earth", t(x0 + d), t(y0 + d), t(PAVE), t(x1 - d), t(y1 - d), t(PAVE + 0.03))
    if b.detail:  # tufts of grass on the earth, clear of the tree and the pedestals
        for k in range(70):
            gx, gy = g.uniform(x0 + d + 0.15, x1 - d - 0.15), g.uniform(y0 + d + 0.15, y1 - d - 0.15)
            if math.hypot(gx - APPLE_TREE[0], gy - APPLE_TREE[1]) < 0.7 or any(abs(gx - hx) < 0.5 and abs(gy - hy) < 0.5
                                                                               for hx, hy in HESPERIDES):
                continue
            for j in range(3):
                a = g.uniform(0, 2 * math.pi)
                b.strand((t(gx), t(gy), t(PAVE + 0.03)), (t(gx + 0.05 * math.cos(a)), t(gy + 0.05 * math.sin(a)),
                         t(PAVE + 0.03 + g.uniform(0.1, 0.2))), t(0.025), "grass", stage=0.4, tint=g.uniform(0.3, 0.7))
    # The tree: an orange tree's form (bo_orchard.tree) without its fruit, golden apples on its crown instead.
    ax, ay, sc = APPLE_TREE
    name = "tree of the golden apples"
    z0 = PAVE + 0.03
    # The far view's crown (bo_orchard.tree: half the lobes, each 1.15 times) is drawn a little smaller: at this
    # scale it would stand out of the near one (check_lod_fit).
    OR.tree(b, ax, ay, sc if b.detail else sc * 0.94, 0, name=name, fallen=False, z0=z0)
    crown_z = z0 + 0.82 * sc
    lobes = _apple_lobes(name)
    ga = random.Random(name + " apples")
    for k in range(56 if b.detail else 14):
        lx, ly, lz, r = ga.choice(lobes[1:])
        th, el = ga.uniform(0, 2 * math.pi), ga.uniform(-0.7, 0.4)
        rr = r * sc * (1.0 if b.detail else 1.15)
        ccx, ccy, ccz = ax + lx * sc, ay + ly * sc, crown_z + lz * sc + rr * 0.85
        ro = rr * (1.03 if b.detail else 0.96)  # hanging out of the leaves
        px, py, pz = ccx + ro * math.cos(el) * math.cos(th), ccy + ro * math.cos(el) * math.sin(th), ccz + ro * math.sin(el)
        if math.hypot(px - ax, py - ay) < 0.25 * sc:
            continue
        ar = 0.11
        b.lathe(t(px), t(py), t(pz - ar), [(t(0.0), 0), (t(ar * 0.8), t(ar * 0.35)), (t(ar), t(ar)), (t(ar * 0.7), t(ar * 1.7)),
                (t(0.0), t(ar * 1.8))], "gilt_bronze", sides=10 if b.detail else 5, stage=0.97, tint=ga.uniform(0.5, 0.8))
    if b.detail:  # the serpent coiled up the trunk, its head reaching out to the south
        tr = 0.09 * sc + 0.06
        pts = []
        for i in range(61):
            f = i / 60
            a = 2 * math.pi * 2.5 * f
            pts.append((ax + tr * math.cos(a), ay + tr * math.sin(a), z0 + 0.06 + 1.15 * f))
        a = 2 * math.pi * 2.5
        pts += [(ax + (tr + 0.15) * math.cos(a), ay + 0.12, z0 + 1.3), (ax + (tr + 0.25) * math.cos(a), ay + 0.32, z0 + 1.33)]
        b.tube_path(_T(pts), t(0.055), "bronze", sides=8, stage=0.96, tint=0.4)
        hx, hy, hz = pts[-1]
        K.blob(b, (hx, hy + 0.06, hz), (1, 0, 0), (0, 1, 0), (0, 0, 1),
               lambda u, v, w: 0.08 / math.sqrt((u / 0.8) ** 2 + (v / 1.3) ** 2 + (w / 0.6) ** 2), "bronze", rings=6, segs=8, stage=0.96,
               tint=0.45)
    for k, (hx, hy) in enumerate(HESPERIDES):  # the four Hesperides
        zz = MO.die(b, hx, hy, PAVE + 0.03, 0.3, 0.4, meander=False, body="marble")
        m = b.mark()
        SC.figure(b, hx, hy, zz, HESPERID_H, part="marble", robed=True, raised=(k % 2 == 0), spear=False, tint=0.62)
        b.solid_since("hesperid %d" % (k + 1), m)


def votive_stones(b, rng):
    """The stonecutters' gift in the south-east (Atlas blesses their yards): on a low marble platform a stepped
    stack of squared blocks, white marble and dark marble in turns, a column drum and a capital roughed out on it."""
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " stones")
    x0, y0, x1, y1 = STONES
    zp = PAVE + 0.2
    b.solid("stones platform", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(zp))
    b.cbox(t(x0), t(y0), t(PAVE), t(x1 - x0), t(y1 - y0), t(0.2), t(0.015), "marble", stage=0.3, tint=0.6)
    tiers = ((x0 + 0.5, y0 + 0.5, x1 - 0.5, y1 - 0.5, 0.7), (x0 + 1.4, y0 + 1.3, x1 - 1.4, y1 - 1.3, 0.7),
             (x0 + 2.3, y0 + 2.1, x1 - 2.3, y1 - 2.1, 0.65), (x0 + 3.2, y0 + 2.9, x1 - 3.2, y1 - 2.9, 0.6))
    z = zp
    for i, (a0, b0, a1, b1, hh) in enumerate(tiers):
        b.solid("stones tier %d" % (i + 1), t(a0), t(b0), t(z), t(a1), t(b1), t(z + hh), block="stones")
        nx, ny = max(1, round((a1 - a0) / 1.1)), max(1, round((b1 - b0) / 1.0))
        for ix in range(nx):
            for iy in range(ny):
                bx0, bx1 = a0 + (a1 - a0) * ix / nx, a0 + (a1 - a0) * (ix + 1) / nx
                by0, by1 = b0 + (b1 - b0) * iy / ny, b0 + (b1 - b0) * (iy + 1) / ny
                dark = (ix + iy + i) % 3 == 0
                b.cbox(t(bx0 + 0.01), t(by0 + 0.01), t(z), t(bx1 - bx0 - 0.02), t(by1 - by0 - 0.02), t(hh), t(0.02),
                       "black_marble" if dark else "marble", stage=0.4 + 0.1 * i, tint=g.uniform(0.45, 0.7))
        z += hh
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    sd = 20 if b.detail else 8
    b.prop("stones drum", t(cx - 0.5), t(cy - 0.5), t(z), t(cx + 0.5), t(cy + 0.5), t(z + 1.2))  # a drum and a capital on top
    b.lathe(t(cx), t(cy), t(z), [(t(0.42), 0), (t(0.42), t(0.7)), (t(0.0), t(0.7))], "marble", sides=sd, stage=0.75, tint=0.64,
            shape=(lambda a: 1.0 + 0.03 * math.cos(20 * a)) if b.detail else None)
    b.lathe(t(cx), t(cy), t(z + 0.7), [(t(0.36), 0), (t(0.48), t(0.22)), (t(0.0), t(0.22))], "marble", sides=sd, stage=0.78, tint=0.68)
    b.cbox(t(cx - 0.5), t(cy - 0.5), t(z + 0.92), t(1.0), t(1.0), t(0.2), t(0.01), "marble", stage=0.8, tint=0.66)


@makes("plant", "soil")
def atlas_greens(b, rng):
    """Urns of flowers by the steps, a row of cypresses along the front, two pots by the way in."""
    for px in (MAENADS[0] + LX, MAENADS[1] + LX):
        zz = MO.die(b, px, MAENAD_Y + LY, PAVE, 0.32, 0.6, meander=b.detail)
        AE._urn(b, px, MAENAD_Y + LY, zz, s=1.1, flowers="flower_yellow", rng=rng, name="urn %.1f" % px)
    crng = random.Random(43)
    for x in (1.2, 4.4, 7.6, 20.4, 23.6, 26.8):  # a row along the front either side of the way in
        P.cypress(b, crng, x, 26.6, z=PAVE, h=3.6 + crng.uniform(-0.2, 0.3))
    for px in (11.4, 16.6):
        D.potted_plant(b, px, 25.0, scale=0.8, rng=rng, z=PAVE, name="pot %.1f" % px, bloom=None)


def build_atlas(b, rng, room):
    b.wonk = 0.16  # 14 tiles wide
    paving(b, 28.0, 28.0, rng, bare=(GARDEN,))
    stoas(b, rng, ATLAS_STOAS)
    with _level(**LOFTY):
        krepis(b, rng, dx=LX, dy=LY)
        temple(b, rng, room, lambda bb, c: globe_relief(bb, c), dx=LX, dy=LY)
    altar(b, rng, dx=LX, dy=LY, offering=apples_offering, ivy=False)
    atlas_colossus(b, rng)
    hesperides_garden(b, rng)
    votive_stones(b, rng)
    atlas_greens(b, rng)
    x0, y0, x1, y1 = LOFTY["TEMPLE"]
    gx, gy = ATLAS_GOD
    mid = (GARDEN[0] + GARDEN[2]) / 2
    temenos(b, rng, 28.0, 28.0)
    scaffolds(b, [((x0 + LX, y0 + LY, x1 + LX, y1 + LY), LOFTY_H)] + [(r_, STOA_H + 1.2) for r_ in ATLAS_STOAS] +
              [((mid - GARDEN_GATE / 2 - 0.7, GARDEN[3] - 0.7, mid + GARDEN_GATE / 2 + 0.7, GARDEN[3] + 0.2), GARDEN_H + 1.4),
               ((gx - 1.2, gy - 1.2, gx + 1.2, gy + 1.2), ATLAS_DIE[1] + ATLAS_H * 1.13 + 2 * GLOBE_R + 0.4)])


# --- The sanctuary of Demeter (18 x 12 tiles, 36 x 24 m) ------------------------------------------------------------
# Demeter (common knowledge): the goddess of the grain and the harvest, the mother of Persephone, whom she sought
# with torches; the sheaf and the ears of wheat, the poppy, the torch; at Eleusis the sacred field where the first
# grain was sown, the threshing floors, the kernos (a ring of little cups for the first fruits), the procession of
# maidens carrying baskets of first fruits on their heads (kanephoroi). The game (Z:120, data/gods.json): her
# sanctuary blesses the farms, the land round it turns to meadow; ten sculptures. The plot: the temple of the Grove
# moved to the middle (DMX east, DMY south), a stoa either side of it at the back, the sacred field of wheat in the
# west, the threshing floor with its sheaves and its heap of grain in the east, the bronze Demeter with a torch and
# ears of wheat on the great pedestal at the front, the ten marble basket bearers lining the way to her.

DMX, DMY = 8.0, 5.0
DEM_STOAS = ((1.0, 1.0, 9.0, 6.4), (27.0, 1.0, 35.0, 6.4))
DEM_GOD = (18.0, 19.4)  # the colossus's pedestal's middle
DEM_DIE = (0.95, 1.5)
DEM_H = 3.8
BEARERS = tuple((x, y) for y in (15.8, 17.6, 19.4, 21.2, 23.0) for x in (13.8, 22.2))
BEARER_H = 1.9
SACRED_FIELD = (1.4, 8.4, 11.4, 20.8)  # x0, y0, x1, y1 of its kerb
FIELD_KERB = 0.22
THRESHING = (29.6, 15.6, 3.6)  # the floor's middle and radius


@D.finishing
def sheaf_relief(b, c):
    """A gilt sheaf of wheat on the pediment's face: stalks bound at the waist, the ears fanned at the head."""
    x, y, z = c
    b.prop("pediment sheaf", t(x - 0.36), t(y), t(z - 0.42), t(x + 0.36), t(y + 0.1), t(z + 0.4))
    n = 9 if b.detail else 3
    for k in range(n):
        f = (k - (n - 1) / 2) / max(1, (n - 1) / 2)
        foot, waist, head = (x + 0.14 * f, y + 0.04, z - 0.38), (x + 0.02 * f, y + 0.04, z - 0.1), (x + 0.26 * f, y + 0.04, z + 0.22)
        b.tube_path(_T([foot, waist, head]), t(0.018), "gilt_bronze", sides=5 if b.detail else 3, stage=0.9, tint=0.55)
        if b.detail:
            K.blob(b, (head[0] + 0.05 * f, y + 0.05, head[2] + 0.08), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda u, v, w: 0.06 / math.sqrt((u / 0.4) ** 2 + 1.0 * v * v + (w / 0.4) ** 2), "gilt_bronze", rings=5,
                   segs=6, stage=0.9, tint=0.65)
    b.lathe(t(x), t(y + 0.04), t(z - 0.14), [(t(0.05), 0), (t(0.05), t(0.06))], "gilt_bronze", sides=8, stage=0.9, tint=0.4)


@makes("grain")
def kernos_offering(b, rng, x0, y0, x1, y1, top):
    """Demeter's: a kernos (a clay ring with little cups of first fruits on it, grain in them) and a sheaf laid down."""
    px, py = x0 + 0.65, (y0 + y1) / 2
    R = 0.2
    b.prop("altar kernos", t(px - R - 0.08), t(py - R - 0.08), t(top), t(px + R + 0.08), t(py + R + 0.08), t(top + 0.2))
    b.lathe(t(px), t(py), t(top), [(t(0.12), 0), (t(0.16), t(0.05)), (t(0.24), t(0.08)), (t(0.24), t(0.1)), (t(0.0), t(0.1))],
            "orange_clay", sides=20 if b.detail else 8, stage=0.95, tint=0.5)
    for k in range(8 if b.detail else 4):
        a = 2 * math.pi * k / (8 if b.detail else 4)
        cx, cy = px + R * math.cos(a), py + R * math.sin(a)
        b.lathe(t(cx), t(cy), t(top + 0.1), [(t(0.03), 0), (t(0.05), t(0.07)), (t(0.045), t(0.08)), (t(0.0), t(0.06))], "orange_clay",
                sides=10 if b.detail else 5, stage=0.95, tint=0.45)
        b.lathe(t(cx), t(cy), t(top + 0.16), [(t(0.04), 0), (t(0.0), t(0.02))], "grain", sides=8 if b.detail else 4, stage=0.95,
                tint=0.6)
    _sheaf(b, x1 - 0.55, py, top, lying=True)


@makes("grain", "straw")
def _sheaf(b, x, y, z, lying=False, s=1.0, name=None):
    """A sheaf of wheat (bo_farm.sheaf's): stalks of straw bound at the waist, the ears fanned at the head; stood up,
    or laid along x."""
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " sheaf %.1f %.1f" % (x, y))
    if lying:
        b.prop(name or "sheaf %.1f %.1f" % (x, y), t(x - 0.45 * s), t(y - 0.13 * s), t(z), t(x + 0.45 * s), t(y + 0.13 * s), t(z + 0.2 * s))
    else:
        b.prop(name or "sheaf %.1f %.1f" % (x, y), t(x - 0.15 * s), t(y - 0.13 * s), t(z), t(x + 0.15 * s), t(y + 0.13 * s), t(z + 0.98 * s))
    n = 14 if b.detail else 5

    def P(u, v, w):  # along, across, up -> world
        return (x + u, y + v, z + w) if not lying else (x + w - 0.42 * s, y + v, z + 0.1 * s + u * 0.3)
    for k in range(n):
        a = 2 * math.pi * k / n + g.uniform(-0.2, 0.2)
        r0, r1 = g.uniform(0.04, 0.1) * s, g.uniform(0.07, 0.12) * s
        foot = P(r0 * math.cos(a), r0 * math.sin(a) * 0.8, 0.013)
        waist = P(0.02 * math.cos(a), 0.02 * math.sin(a), 0.4 * s)
        head = P(r1 * math.cos(a), r1 * math.sin(a) * 0.8, g.uniform(0.75, 0.85) * s)
        b.tube_path(_T([foot, waist, head]), t(0.012 * s), "hay", sides=4, stage=0.95, tint=g.uniform(0.5, 0.8))
        if b.detail:
            tip = P(r1 * 1.1 * math.cos(a), r1 * 1.1 * math.sin(a) * 0.8, g.uniform(0.75, 0.85) * s + 0.09 * s)
            b.strand(tuple(t(c) for c in head), tuple(t(c) for c in tip), t(0.022 * s), "grain", stage=0.95, tint=g.uniform(0.4, 0.8))
    wx, wy, wz = P(0.0, 0.0, 0.37 * s)
    if lying:
        b.tube_path(_T([(wx, wy - 0.05 * s, wz - 0.05 * s), (wx, wy + 0.05 * s, wz - 0.05 * s), (wx, wy + 0.05 * s, wz + 0.05 * s),
                        (wx, wy - 0.05 * s, wz + 0.05 * s), (wx, wy - 0.05 * s, wz - 0.05 * s)]), t(0.01), "rope", sides=4, stage=0.95)
    else:
        b.lathe(t(wx), t(wy), t(wz), [(t(0.04 * s), 0), (t(0.04 * s), t(0.05 * s))], "rope", sides=8 if b.detail else 5, stage=0.95)


@makes("fire", "grain")
def demeter_colossus(b, rng):
    """The great Demeter in bronze at the front: on a tall pedestal with a wreath of wheat ears in relief, in a long
    robe, a torch raised in her right hand (burning), a bunch of gilt ears of wheat held out in her left."""
    cx, cy = DEM_GOD
    dw, dh = DEM_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.26, part="gilt_bronze", leaves=18)
    s = DEM_H / 1.7
    m = b.mark()
    SC.figure(b, cx, cy, z, DEM_H, robed=True, raised=True, spear=False, tint=0.4)
    hx, hy, hz = cx + 0.33 * s, cy, z + 1.84 * s  # the raised hand: the torch's shaft through it
    b.tube_path(_T([(hx, hy + 0.02, hz - 0.5), (hx, hy + 0.02, hz + 0.6)]), t(0.04), "bronze", sides=8 if b.detail else 4,
                stage=0.92, tint=0.45)
    b.lathe(t(hx), t(hy + 0.02), t(hz + 0.55), [(t(0.04), 0), (t(0.11), t(0.12)), (t(0.1), t(0.16)), (t(0.0), t(0.14))], "bronze",
            sides=12 if b.detail else 6, stage=0.92, tint=0.5)
    lx, ly, lz = cx - 0.245 * s, cy + 0.05 * s + 0.08, z + 0.9 * s + 0.1  # the left hand held out, the ears in it
    b.tube_path(_T([(cx - 0.2 * s, cy + 0.02 * s, z + 1.12 * s), (lx, ly, lz)]), t(0.05 * s), "bronze", sides=8 if b.detail else 4,
                stage=0.92, tint=0.4)
    for k in range(7 if b.detail else 3):
        a = math.pi * (0.2 + 0.6 * k / 6)
        tip = (lx - 0.45 * math.cos(a) * 0.6, ly + 0.05, lz + 0.45 * math.sin(a) + 0.1)
        b.tube_path(_T([(lx, ly, lz - 0.15), tip]), t(0.014), "gilt_bronze", sides=4, stage=0.93, tint=0.55)
        K.blob(b, tip, (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.06 / math.sqrt((u / 0.35) ** 2 + v * v + (w / 0.35) ** 2),
               "gilt_bronze", rings=5 if b.detail else 3, segs=6 if b.detail else 4, stage=0.93, tint=0.65)
    b.solid_since("colossus", m)
    zf = hz + 0.69  # the flame on the torch's cup
    b.prop("torch flame", t(hx - 0.14), t(hy - 0.12), t(hz + 0.72), t(hx + 0.14), t(hy + 0.16), t(zf + 0.55))  # above the cup
    _fire(b, hx, hy + 0.02, zf - 0.02, 0.09, 0.07, (0.3, 0.5), 6, "demeter torch")


def basket_bearers(b, rng):
    """The ten sculptures (data/gods.json `sculptures`): marble maidens in long robes lining the way to the goddess,
    five either side, each on a low pedestal with a basket of first fruits on her head, gilt ears of wheat standing
    out of it."""
    for k, (x, y) in enumerate(BEARERS):
        z = MO.die(b, x, y, PAVE, 0.3, 0.42, meander=False, body="marble")
        s = BEARER_H / 1.7
        m = b.mark()
        SC.figure(b, x, y, z, BEARER_H, part="marble", robed=True, raised=False, spear=False, tint=0.62)
        zc = z + 1.755 * s  # her head's top: the basket's foot
        b.lathe(t(x), t(y), t(zc - 0.02), [(t(0.1), 0), (t(0.17), t(0.16)), (t(0.18), t(0.2)), (t(0.0), t(0.17))], "marble",
                sides=16 if b.detail else 6, stage=0.6, tint=0.6, shape=(lambda a: 1.0 + 0.04 * math.sin(12 * a)) if b.detail else None)
        b.solid_since("bearer %d" % (k + 1), m)
        if b.detail:
            for j in range(5):
                a = 2 * math.pi * j / 5 + k
                foot = (x + 0.05 * math.cos(a), y + 0.05 * math.sin(a), zc + 0.15)
                tip = (x + 0.13 * math.cos(a), y + 0.13 * math.sin(a), zc + 0.42)
                b.tube_path(_T([foot, tip]), t(0.01), "gilt_bronze", sides=4, stage=0.62, tint=0.5)
                K.blob(b, tip, (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.04 / math.sqrt(u * u + v * v + (w / 2.2) ** 2),
                       "gilt_bronze", rings=4, segs=5, stage=0.62, tint=0.65)


@makes("grain", "straw", "plant", "soil")
def sacred_field(b, rng):
    """The sacred field in the west, where the first grain was sown: a low marble kerb round tilled earth in ridges,
    ripe wheat on them in rows; poppies among the wheat at its edges; a sheaf stood at each corner."""
    import bo_farm as FA
    x0, y0, x1, y1 = SACRED_FIELD
    k = 0.2
    for i, (ax, ay, w, d) in enumerate(((x0, y0, x1 - x0, k), (x0, y1 - k, x1 - x0, k), (x0, y0 + k, k, y1 - y0 - 2 * k),
                                        (x1 - k, y0 + k, k, y1 - y0 - 2 * k))):
        b.solid("field kerb %d" % (i + 1), t(ax), t(ay), t(PAVE), t(ax + w), t(ay + d), t(PAVE + FIELD_KERB), block="field")
        b.cbox(t(ax), t(ay), t(PAVE), t(w), t(d), t(FIELD_KERB), t(0.012), "marble", stage=0.3, tint=0.62)
    ix0, iy0, ix1, iy1 = x0 + k, y0 + k, x1 - k, y1 - k
    b.box(t(ix0), t(iy0), t(PAVE), t(ix1 - ix0), t(iy1 - iy0), t(0.04), "soil", stage=0.32, tint=0.4)
    b.solid("field earth", t(ix0), t(iy0), t(PAVE), t(ix1), t(iy1), t(PAVE + 0.04))
    z = PAVE + 0.04
    rows = 20
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " field")
    for r in range(rows):
        cy = iy0 + (iy1 - iy0) * (r + 0.5) / rows
        b.box(t(ix0 + 0.15), t(cy - 0.1), t(z), t(ix1 - ix0 - 0.3), t(0.2), t(0.05), "soil", stage=0.33, tint=0.5)  # the ridge
        if not b.detail:
            b.box(t(ix0 + 0.2), t(cy - 0.1), t(z + 0.05), t(ix1 - ix0 - 0.4), t(0.2), t(0.78), "hay", stage=0.95, tint=0.55)
            continue
        b.box(t(ix0 + 0.22), t(cy - 0.07), t(z + 0.05), t(ix1 - ix0 - 0.44), t(0.14), t(0.42), "hay", stage=0.94, tint=0.45)  # the stalks' mass
        xx = ix0 + 0.25
        while xx < ix1 - 0.2:
            FA._plant(b, "wheat", 5, xx + g.uniform(-0.04, 0.04), cy + g.uniform(-0.03, 0.03), z + 0.05, g)
            if (r in (0, rows - 1) or xx < ix0 + 0.6 or xx > ix1 - 0.6) and g.random() < 0.3:  # a poppy at the edges
                px, py = xx + 0.12, cy + g.uniform(-0.08, 0.08)
                ph = g.uniform(0.5, 0.7)
                b.strand((t(px), t(py), t(z + 0.05)), (t(px), t(py), t(z + 0.05 + ph)), t(0.012), "grass", stage=0.95, tint=0.4)
                b.lathe(t(px), t(py), t(z + 0.05 + ph), [(t(0.0), 0), (t(0.045), t(0.02)), (t(0.05), t(0.04)), (t(0.0), t(0.035))],
                        "flower_red", sides=6, stage=0.96, tint=g.uniform(0.5, 0.8))
            xx += 0.24
    for sx, sy in ((x0 - 0.35, y0 - 0.0), (x1 + 0.35, y0 - 0.0), (x0 - 0.35, y1), (x1 + 0.35, y1)):
        _sheaf(b, sx, sy, PAVE)


@makes("grain", "straw")
def threshing_floor(b, rng):
    """The threshing floor in the east: a round floor of stone slabs with a kerb of upright stones, a heap of
    threshed grain in its middle, a wooden winnowing shovel stuck in it, sheaves stacked round its edge waiting."""
    cx, cy, R = THRESHING
    sd = 40 if b.detail else 10
    b.solid("threshing floor", t(cx - R), t(cy - R), t(PAVE), t(cx + R), t(cy + R), t(PAVE + 0.1))
    b.lathe(t(cx), t(cy), t(PAVE), [(t(R), 0), (t(R), t(0.1)), (t(0.0), t(0.1))], "stone", sides=sd, stage=0.3, tint=0.5)
    if b.detail:  # the slabs: rings of joints
        for rr in (R * 0.33, R * 0.66):
            ring = [(cx + rr * math.cos(a), cy + rr * math.sin(a), PAVE + 0.1) for a in [2 * math.pi * i / 40 for i in range(41)]]
            b.tube_path(_T(ring), t(0.012), "mortar", sides=3, stage=0.31, caps=False)
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " threshing")
    n = 28
    for k in range(n):  # the kerb of upright stones round it
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 0.9) / n
        mx, my = cx + (R + 0.1) * math.cos((a0 + a1) / 2), cy + (R + 0.1) * math.sin((a0 + a1) / 2)
        L = 2 * math.pi * (R + 0.1) / n * 0.9
        ang = (a0 + a1) / 2 + math.pi / 2
        u = (math.cos(ang) * L / 2, math.sin(ang) * L / 2, 0.0)
        v = (math.cos(ang - math.pi / 2) * 0.1, math.sin(ang - math.pi / 2) * 0.1, 0.0)
        w = (0.0, 0.0, 0.14)
        b.obox((t(mx), t(my), t(PAVE + 0.14)), tuple(t(c) for c in u), tuple(t(c) for c in v), tuple(t(c) for c in w), "stone",
               stage=0.32, tint=g.uniform(0.35, 0.6))
        ex, ey = abs(u[0]) + abs(v[0]), abs(u[1]) + abs(v[1])  # each stone its own solid: the floor inside stays free
        b.solid("threshing kerb %d" % (k + 1), t(mx - ex), t(my - ey), t(PAVE), t(mx + ex), t(my + ey), t(PAVE + 0.28))
    zf = PAVE + 0.1
    b.prop("grain heap", t(cx - 1.45), t(cy - 1.45), t(zf), t(cx + 1.45), t(cy + 1.45), t(zf + 1.8))
    b.lathe(t(cx), t(cy), t(zf), [(t(1.4), 0), (t(1.08), t(0.32)), (t(0.54), t(0.72)), (t(0.0), t(0.88))], "grain",
            sides=24 if b.detail else 8, stage=0.9, tint=0.55, smooth=2 if b.detail else 0)
    sx, sy = cx + 0.25, cy + 0.1  # the winnowing shovel stuck in the heap
    b.tube_path(_T([(sx, sy, zf + 0.35), (sx + 0.25, sy + 0.1, zf + 1.65)]), t(0.025), "wood", sides=6 if b.detail else 4, stage=0.92,
                tint=0.5)
    b.obox((t(sx - 0.04), t(sy - 0.02), t(zf + 0.3)), (t(0.14), t(0.0), t(0.0)), (t(0.0), t(0.02), t(0.0)), (t(0.0), t(0.0), t(0.2)),
           "wood", stage=0.92, tint=0.45)
    for k in range(12):  # sheaves stood round the edge, inside the kerb
        a = 2 * math.pi * (k + 0.5) / 12
        _sheaf(b, cx + (R - 0.62) * math.cos(a), cy + (R - 0.62) * math.sin(a), zf, s=1.05)
    for j, yy in enumerate((cy - R - 1.5, cy - R - 0.9)):  # sheaves brought in from the field, laid in two rows behind it
        for i in range(6):
            _sheaf(b, cx - 2.75 + 1.1 * i + 0.3 * j, yy, PAVE, lying=True, s=1.0)


@makes("plant", "soil")
def demeter_greens(b, rng):
    """Urns of poppies by the steps, cypresses at the front corners, pots of herbs by the way in."""
    for px in (MAENADS[0] + DMX, MAENADS[1] + DMX):
        zz = MO.die(b, px, MAENAD_Y + DMY, PAVE, 0.32, 0.6, meander=b.detail)
        AE._urn(b, px, MAENAD_Y + DMY, zz, s=1.1, flowers="flower_red", rng=rng, name="urn %.1f" % px)
    crng = random.Random(47)
    for x, y in ((1.0, 22.9), (35.0, 22.9), (11.4, 1.3), (24.6, 1.3)):
        P.cypress(b, crng, x, y, z=PAVE, h=3.6 + crng.uniform(-0.2, 0.3))


def build_demeter(b, rng, room):
    b.wonk = 0.14  # 18 tiles wide
    paving(b, 36.0, 24.0, rng)
    stoas(b, rng, DEM_STOAS)
    with _level(**LOFTY):
        krepis(b, rng, dx=DMX, dy=DMY)
        temple(b, rng, room, lambda bb, c: sheaf_relief(bb, c), dx=DMX, dy=DMY)
    altar(b, rng, dx=DMX, dy=DMY, offering=kernos_offering, ivy=False)
    demeter_colossus(b, rng)
    basket_bearers(b, rng)
    sacred_field(b, rng)
    threshing_floor(b, rng)
    demeter_greens(b, rng)
    x0, y0, x1, y1 = LOFTY["TEMPLE"]
    gx, gy = DEM_GOD
    temenos(b, rng, 36.0, 24.0)
    scaffolds(b, [((x0 + DMX, y0 + DMY, x1 + DMX, y1 + DMY), LOFTY_H)] + [(r_, STOA_H + 1.2) for r_ in DEM_STOAS] +
              [((gx - 1.1, gy - 1.1, gx + 1.1, gy + 1.1), DEM_DIE[1] + DEM_H * 1.15 + 1.0)])


# --- The sanctuary of Hera (20 x 12 tiles, 40 x 24 m) --------------------------------------------------------------
# Hera (common knowledge): the queen of the gods, Zeus's wife, the goddess of marriage and of women's lives; the
# peacock whose tail carries the hundred eyes of her watchman, the pomegranate, the lily, the tall crown (polos) and
# the sceptre; the cows of her herds ("ox-eyed" Hera), the robe (peplos) the women of her city wove for her every
# fourth year. The game (P:21-22, data/gods.json): her orchard, two groves of orange trees inside the plot (the
# front corners, R-021, SPECIAL); she blesses the cattle pens and the orange keepers. The plot: the temple of the
# Grove moved to the middle (HX east, HY south), a stoa either side of it at the back, in the west the loom of the
# peplos under a roof on four columns, in the east the pen of her sacred cows, the bronze Hera with her sceptre and a
# pomegranate on the great pedestal at the front, the six sculptures (data/gods.json) painted marble peacocks with
# their tails spread lining the way to her.

HR_X, HR_Y = 10.0, 5.0
HERA_STOAS = ((1.0, 1.0, 10.0, 6.4), (30.0, 1.0, 39.0, 6.4))
HERA_GOD = (20.0, 19.6)  # the colossus's pedestal's middle
HERA_DIE = (1.0, 1.6)
HERA_H = 4.0
PEACOCKS = tuple((x, y) for y in (16.6, 19.2, 21.8) for x in (15.0, 25.0))
PEACOCK_S = 1.1
LOOM_HALL = (2.0, 10.0, 12.0, 17.0)  # the loom's platform: x0, y0, x1, y1
LOOM_HALL_H = 3.4  # the loom's top over the platform
HERD_PEN = (27.0, 9.0, 38.0, 19.0)  # x0, y0, x1, y1 of its walls
HERD_WALL_H = 1.0
HERD_GATE = 2.4


@D.finishing
def peacock_relief(b, c):
    """A gilt peacock on the pediment's face: its tail spread in a fan behind it, the eyes on the tail painted."""
    x, y, z = c
    b.prop("pediment peacock", t(x - 0.4), t(y), t(z - 0.42), t(x + 0.4), t(y + 0.12), t(z + 0.12))
    R, cz = 0.38, z - 0.32
    n = 16 if b.detail else 6
    pts = [(x + R * math.cos(math.pi * (0.04 + 0.92 * i / n)), y + 0.03, cz + R * math.sin(math.pi * (0.04 + 0.92 * i / n)))
           for i in range(n + 1)] + [(x, y + 0.03, cz - 0.02)]
    K.plate(b, pts, (0.0, 1.0, 0.0), 0.02, "gilt_bronze", stage=0.9, tint=0.5)
    K.blob(b, (x, y + 0.07, cz - 0.02), (1, 0, 0), (0, 1, 0), (0, 0, 1),
           lambda u, v, w: 1.0 / math.sqrt((u / 0.07) ** 2 + (v / 0.04) ** 2 + (w / 0.09) ** 2), "gilt_bronze",
           rings=5 if b.detail else 3, segs=8 if b.detail else 4, stage=0.9, tint=0.6)
    b.tube_path(_T([(x, y + 0.07, cz + 0.05), (x + 0.02, y + 0.08, cz + 0.2)]), t(0.02), "gilt_bronze", sides=5 if b.detail else 3,
                stage=0.9, tint=0.6)
    if b.detail:  # the eyes on the tail
        for r_, k_ in ((0.62, 5), (0.86, 7)):
            for i in range(k_):
                a = math.pi * (0.12 + 0.76 * i / (k_ - 1))
                K.revolve(b, (x + R * r_ * math.cos(a), y + 0.04, cz + R * r_ * math.sin(a)), (0.0, 1.0, 0.0),
                          [(0.0, 0.0), (0.022, 0.0), (0.0, 0.008)], "blue_paint", sides=6, stage=0.9, tint=0.4)


@makes("food", "cloth", "plant")
def peplos_offering(b, rng, x0, y0, x1, y1, top):
    """Hera's: a new robe folded on the altar, purple with a saffron border, and a clay bowl of pomegranates."""
    px, py = x0 + 0.62, (y0 + y1) / 2
    b.prop("altar peplos", t(px - 0.36), t(py - 0.26), t(top), t(px + 0.36), t(py + 0.26), t(top + 0.18))
    for k in range(4):  # the folds stacked, each a little smaller
        w, d = 0.68 - 0.04 * k, 0.48 - 0.03 * k
        b.cbox(t(px - w / 2), t(py - d / 2), t(top + 0.04 * k), t(w), t(d), t(0.04), t(0.012), "purple_cloth" if k % 2 == 0 else
               "saffron_cloth", stage=0.95, tint=0.5)
    cx = x1 - 0.55
    b.prop("altar bowl", t(cx - 0.2), t(py - 0.2), t(top), t(cx + 0.2), t(py + 0.2), t(top + 0.24))
    b.lathe(t(cx), t(py), t(top), [(t(0.06), 0), (t(0.15), t(0.04)), (t(0.19), t(0.1)), (t(0.18), t(0.11))], "orange_clay",
            sides=16 if b.detail else 6, stage=0.95, tint=0.5)
    for k in range(5 if b.detail else 2):  # pomegranates (the corral's altar: red, a little crown on top)
        a, r = 2 * math.pi * k / 4, (0.0 if k == 4 else 0.08)
        zz = top + (0.09 if k == 4 else 0.04)
        b.lathe(t(cx + r * math.cos(a)), t(py + r * math.sin(a)), t(zz), [(t(0.0), 0), (t(0.05), t(0.03)), (t(0.047), t(0.075)),
                (t(0.014), t(0.1)), (t(0.0), t(0.105))], "flower_red", sides=10 if b.detail else 5, stage=0.96, tint=0.4)


def hera_colossus(b, rng):
    """The great Hera in bronze at the front: on a tall pedestal with a wreath in relief, in a long robe, a tall
    gilt crown on her head, her sceptre raised in her right hand (a gilt lotus on its top, a cuckoo on it), a gilt
    pomegranate held out in her left."""
    cx, cy = HERA_GOD
    dw, dh = HERA_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.26, part="gilt_bronze", leaves=18)
    s = HERA_H / 1.7
    m = b.mark()
    SC.figure(b, cx, cy, z, HERA_H, robed=True, raised=True, spear=False, tint=0.4)
    b.lathe(t(cx), t(cy + 0.01 * s), t(z + 1.69 * s), [(t(0.092 * s), 0), (t(0.112 * s), t(0.16 * s)), (t(0.1 * s), t(0.17 * s)),
            (t(0.0), t(0.17 * s))], "gilt_bronze", sides=18 if b.detail else 6, stage=0.92, tint=0.55)  # the polos
    hx, hy, hz = cx + 0.33 * s, cy, z + 1.84 * s  # the raised hand: the sceptre through it
    top = hz + 0.95
    b.tube_path(_T([(hx, hy + 0.02, hz - 1.3), (hx, hy + 0.02, top)]), t(0.035), "bronze", sides=8 if b.detail else 4, stage=0.92,
                tint=0.45)
    b.lathe(t(hx), t(hy + 0.02), t(top), [(t(0.035), 0), (t(0.1), t(0.1)), (t(0.11), t(0.14)), (t(0.0), t(0.12))], "gilt_bronze",
            sides=12 if b.detail else 5, stage=0.92, tint=0.55)  # the lotus
    K.blob(b, (hx, hy + 0.02, top + 0.2), (1, 0, 0), (0, 1, 0), (0, 0, 1),  # the cuckoo on it, facing south
           lambda u, v, w: 1.0 / math.sqrt((u / 0.06) ** 2 + (v / 0.12) ** 2 + (w / 0.07) ** 2), "gilt_bronze",
           rings=5 if b.detail else 3, segs=8 if b.detail else 4, stage=0.93, tint=0.6)
    K.blob(b, (hx, hy + 0.12, top + 0.29), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.045, "gilt_bronze",
           rings=4 if b.detail else 3, segs=6 if b.detail else 4, stage=0.93, tint=0.6)
    lx, ly, lz = cx - 0.245 * s, cy + 0.05 * s + 0.08, z + 0.9 * s + 0.1  # the left hand held out, the pomegranate on it
    b.tube_path(_T([(cx - 0.2 * s, cy + 0.02 * s, z + 1.12 * s), (lx, ly, lz)]), t(0.05 * s), "bronze", sides=8 if b.detail else 4,
                stage=0.92, tint=0.4)
    b.lathe(t(lx), t(ly + 0.04), t(lz + 0.06), [(t(0.0), 0), (t(0.13), t(0.08)), (t(0.12), t(0.2)), (t(0.04), t(0.26)),
            (t(0.05), t(0.3)), (t(0.0), t(0.28))], "gilt_bronze", sides=12 if b.detail else 5, stage=0.93, tint=0.6)
    b.solid_since("colossus", m)


def _peacock(b, x, y, z, s, name):
    """A peacock in painted marble facing south: the body and the neck painted blue, a gilt crest and beak, bronze
    legs; the tail spread behind it in a fan leaning back, painted green-blue, rows of gilt eyes with black pupils."""
    m = b.mark()
    fine = b.detail
    for d_, part in ((0.0, "marble"), (0.012, "blue_paint")):  # the paint on a marble body
        K.blob(b, (x, y, z + 0.34 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),
               lambda u, v, w, d_=d_: 1.0 / math.sqrt((u / (0.12 * s + d_)) ** 2 + (v / (0.22 * s + d_)) ** 2 +
                                                      (w / (0.14 * s + d_)) ** 2), part,
               rings=8 if fine else 4, segs=12 if fine else 5, stage=0.9, tint=0.4)
        neck = [(x, y + 0.14 * s, z + 0.4 * s), (x, y + 0.2 * s, z + 0.6 * s), (x, y + 0.22 * s, z + 0.7 * s)]
        b.tube_path(_T(neck), t(0.04 * s + d_), part, sides=8 if fine else 4, stage=0.9, tint=0.4)
        K.blob(b, (x, y + 0.24 * s, z + 0.73 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w, d_=d_: 0.05 * s + d_, part,
               rings=5 if fine else 3, segs=7 if fine else 4, stage=0.9, tint=0.4)
    b.tube_path(_T([(x, y + 0.28 * s, z + 0.73 * s), (x, y + 0.34 * s, z + 0.715 * s)]), t(0.012 * s), "gilt_bronze", sides=4,
                stage=0.9, tint=0.6)  # the beak
    if fine:
        for k in (-1, 0, 1):  # the crest: three gilt plumes
            tip = (x + 0.035 * k * s, y + 0.22 * s, z + 0.88 * s)
            b.tube_path(_T([(x, y + 0.24 * s, z + 0.77 * s), tip]), t(0.004 * s), "gilt_bronze", sides=3, stage=0.9, tint=0.6)
            K.blob(b, tip, (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.014 * s, "gilt_bronze", rings=3, segs=4, stage=0.9,
                   tint=0.65)
    for k in (-1, 1):  # the legs
        b.tube_path(_T([(x + 0.045 * k * s, y + 0.02 * s, z + 0.24 * s), (x + 0.05 * k * s, y + 0.03 * s, z)]), t(0.016 * s), "bronze",
                    sides=5 if fine else 3, stage=0.9, tint=0.45)
    lean = math.radians(15)
    ex, ez = (1.0, 0.0, 0.0), (0.0, -math.sin(lean), math.cos(lean))
    nrm = (0.0, math.cos(lean), math.sin(lean))
    C = (x, y - 0.18 * s, z + 0.36 * s)
    R = 0.95 * s
    n = 22 if fine else 7

    def at(r, a, off=0.0):
        return tuple(C[i] + r * math.cos(a) * ex[i] + r * math.sin(a) * ez[i] + off * nrm[i] for i in range(3))
    fan = [at(R * (1.0 if not fine or i % 2 == 0 else 0.96), math.pi * (0.03 + 0.94 * i / n)) for i in range(n + 1)]
    fan.append(at(0.02, -math.pi / 2))
    K.plate(b, fan, nrm, 0.03, "teal_stone", stage=0.9, tint=0.45)
    if fine:  # the eyes: gilt rings, black pupils, in three rows
        for rr, k_ in ((0.5, 5), (0.72, 7), (0.9, 9)):
            for i in range(k_):
                a = math.pi * (0.1 + 0.8 * i / (k_ - 1))
                K.revolve(b, at(R * rr, a, 0.015), nrm, [(0.0, 0.0), (0.055 * s, 0.0), (0.0, 0.008)], "gilt_bronze", sides=8,
                          stage=0.91, tint=0.55)
                K.revolve(b, at(R * rr, a, 0.019), nrm, [(0.0, 0.0), (0.024 * s, 0.0), (0.0, 0.006)], "black_paint", sides=6,
                          stage=0.91, tint=0.4)
    b.solid_since(name, m)


def peacocks(b, rng):
    """The six sculptures (data/gods.json `sculptures`): peacocks of painted marble on pedestals lining the way to the
    goddess, three either side, their tails spread."""
    for k, (x, y) in enumerate(PEACOCKS):
        z = MO.die(b, x, y, PAVE, 0.34, 0.7, meander=b.detail, body="marble")
        _peacock(b, x, y, z, PEACOCK_S, "peacock %d" % (k + 1))


@makes("cloth", "straw", "wool")
def loom_hall(b, rng):
    """In the west the loom of the peplos: on a low marble platform, in the open (a roof would hide it from the
    camera), the great upright loom of two posts leaning back, the cloth beam on top, the robe woven so far (purple,
    a saffron border, a meander band) hanging from it, the warp below in bunches, each pulled taut by a clay weight,
    the heddle bar across; by it a stool, a basket of wool, last year's robe folded on a bench."""
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " loom")
    x0, y0, x1, y1 = LOOM_HALL
    zp = PAVE + 0.2
    b.solid("loom platform", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(zp))
    b.cbox(t(x0), t(y0), t(PAVE), t(x1 - x0), t(y1 - y0), t(0.2), t(0.015), "marble", stage=0.3, tint=0.62)
    # The loom, facing south, leaning back 10 degrees: two posts, the cloth beam over them.
    lx0, lx1, ly = x0 + 2.4, x1 - 2.4, (y0 + y1) / 2 - 0.6
    lean = math.radians(10)
    up = (0.0, -math.sin(lean), math.cos(lean))
    nrm = (0.0, math.cos(lean), math.sin(lean))
    H = 3.0
    m = b.mark()

    def P(x, h, off=0.0):
        return (x, ly + h * up[1] + off * nrm[1], zp + h * up[2] + off * nrm[2])
    for px in (lx0, lx1):
        b.tube_path(_T([P(px, 0.0, -0.08), P(px, H + 0.15, -0.08)]), t(0.07), "wood", sides=6 if b.detail else 4, stage=0.7, tint=0.45)
    b.tube_path(_T([P(lx0 - 0.15, H, 0.0), P(lx1 + 0.15, H, 0.0)]), t(0.07), "wood", sides=8 if b.detail else 4, stage=0.72,
                tint=0.5)  # the cloth beam
    b.tube_path(_T([P(lx0 - 0.1, 1.15, 0.12), P(lx1 + 0.1, 1.15, 0.12)]), t(0.03), "wood", sides=6 if b.detail else 4, stage=0.72,
                tint=0.55)  # the heddle bar
    b.tube_path(_T([P(lx0, 0.85, -0.02), P(lx1, 0.85, -0.02)]), t(0.04), "wood", sides=6 if b.detail else 4, stage=0.72,
                tint=0.5)  # the shed rod
    wv = 1.5  # the woven robe from the beam down
    W = (lx1 - lx0) / 2 - 0.12
    mid = (lx0 + lx1) / 2
    c = P(mid, H - 0.07 - wv / 2, 0.06)
    b.obox(tuple(t(v) for v in c), (t(W), 0.0, 0.0), tuple(t(0.01 * v) for v in nrm), tuple(t(wv / 2 * v) for v in up), "purple_cloth",
           stage=0.8, tint=0.5)
    for hb, hh in ((H - 0.07 - wv + 0.08, 0.14), (H - 0.42, 0.08)):  # the saffron bands
        c = P(mid, hb, 0.075)
        b.obox(tuple(t(v) for v in c), (t(W), 0.0, 0.0), tuple(t(0.006 * v) for v in nrm), tuple(t(hh / 2 * v) for v in up),
               "saffron_cloth", stage=0.82, tint=0.55)
    if b.detail:  # a meander woven in the lower band
        for i in range(int(2 * W / 0.16)):
            xx = mid - W + 0.08 + 0.16 * i
            for (a_, b_) in (((0.0, -0.04), (0.0, 0.04)), ((0.0, 0.04), (0.08, 0.04))):
                p0 = P(xx + a_[0], H - 0.07 - wv + 0.08 + a_[1], 0.085)
                p1 = P(xx + b_[0], H - 0.07 - wv + 0.08 + b_[1], 0.085)
                b.tube_path(_T([p0, p1]), t(0.008), "purple_cloth", sides=3, stage=0.83, tint=0.35)
    hb = H - 0.07 - wv  # the warp below it, in bunches to the weights
    nb = 18 if b.detail else 6
    for i in range(nb):
        xx = mid - W + 0.06 + (2 * W - 0.12) * i / (nb - 1)
        wz = 0.42 + 0.06 * (i % 2)
        if b.detail:
            for j in (-1, 0, 1):
                b.tube_path(_T([P(xx + 0.03 * j, hb + 0.02, 0.06), P(xx, wz + 0.1, 0.07)]), t(0.004), "linen", sides=3, stage=0.84,
                            tint=0.6)
        else:
            b.tube_path(_T([P(xx, hb + 0.02, 0.06), P(xx, wz + 0.1, 0.07)]), t(0.01), "linen", sides=3, stage=0.84, tint=0.6)
        wx, wy, wz_ = P(xx, wz, 0.07)
        b.lathe(t(wx), t(wy), t(wz_ - 0.02), [(t(0.0), 0), (t(0.055), t(0.0)), (t(0.035), t(0.13)), (t(0.0), t(0.13))], "orange_clay",
                sides=4, stage=0.85, tint=g.uniform(0.4, 0.6))
    b.solid_since("loom", m, pad=0.02)
    sx, sy = mid + 0.3, ly + 1.0  # the weaver's stool and the basket of wool
    b.prop("loom stool", t(sx - 0.22), t(sy - 0.22), t(zp), t(sx + 0.22), t(sy + 0.22), t(zp + 0.48))
    b.cbox(t(sx - 0.2), t(sy - 0.2), t(zp + 0.4), t(0.4), t(0.4), t(0.06), t(0.01), "wood", stage=0.86, tint=0.5)
    for ddx in (-0.16, 0.16):
        for ddy in (-0.16, 0.16):
            b.box(t(sx + ddx - 0.025), t(sy + ddy - 0.025), t(zp), t(0.05), t(0.05), t(0.4), "wood", stage=0.86, tint=0.45)
    kx, ky = lx0 - 0.6, ly + 1.1
    b.prop("wool basket", t(kx - 0.26), t(ky - 0.26), t(zp), t(kx + 0.26), t(ky + 0.26), t(zp + 0.62))
    b.lathe(t(kx), t(ky), t(zp), [(t(0.12), 0), (t(0.17), t(0.2)), (t(0.25), t(0.45)), (t(0.23), t(0.45)), (t(0.15), t(0.2)),
                                  (t(0.0), t(0.2))], "straw", sides=14 if b.detail else 6, stage=0.86, tint=0.5)
    for j in range(5 if b.detail else 2):  # balls of wool, one purple
        a = 2 * math.pi * j / 5
        K.blob(b, (kx + 0.09 * math.cos(a), ky + 0.09 * math.sin(a), zp + 0.48), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.08,
               "purple_cloth" if j == 0 else "wool", rings=4, segs=6, stage=0.87, tint=0.5)
    bx0, by = lx1 + 0.4, y0 + 0.9  # last year's robe folded on a marble bench at the back
    b.solid("loom bench", t(bx0), t(by - 0.25), t(zp), t(bx0 + 1.6), t(by + 0.25), t(zp + 0.45))
    b.cbox(t(bx0), t(by - 0.25), t(zp + 0.33), t(1.6), t(0.5), t(0.12), t(0.012), "marble", stage=0.65, tint=0.62)
    for lx_ in (bx0 + 0.1, bx0 + 1.3):
        b.cbox(t(lx_), t(by - 0.2), t(zp), t(0.2), t(0.4), t(0.33), t(0.01), "marble", stage=0.65, tint=0.55)
    b.prop("folded robe", t(bx0 + 0.25), t(by - 0.22), t(zp + 0.45), t(bx0 + 1.05), t(by + 0.22), t(zp + 0.62))
    for k in range(3):
        b.cbox(t(bx0 + 0.3 + 0.02 * k), t(by - 0.2 + 0.015 * k), t(zp + 0.45 + 0.05 * k), t(0.7 - 0.04 * k), t(0.4 - 0.03 * k), t(0.05),
               t(0.012), "saffron_cloth" if k == 1 else "purple_cloth", stage=0.88, tint=0.5)
    cx0 = x0 + 0.5  # a wooden chest for the finished robes at the back, west
    b.solid("robe chest", t(cx0), t(y0 + 0.5), t(zp), t(cx0 + 1.2), t(y0 + 1.2), t(zp + 0.62))
    b.cbox(t(cx0), t(y0 + 0.5), t(zp + 0.06), t(1.2), t(0.7), t(0.48), t(0.015), "painted_wood", stage=0.86, tint=0.5)
    b.cbox(t(cx0 - 0.03), t(y0 + 0.47), t(zp + 0.54), t(1.26), t(0.76), t(0.08), t(0.015), "painted_wood", stage=0.87, tint=0.4)
    for fx in (cx0 + 0.08, cx0 + 1.02):
        b.box(t(fx), t(y0 + 0.55), t(zp), t(0.1), t(0.6), t(0.06), "wood", stage=0.86, tint=0.45)
    k2x, k2y = lx1 - 0.7, ly + 1.3  # a second basket, of spun yarn
    b.prop("yarn basket", t(k2x - 0.22), t(k2y - 0.22), t(zp), t(k2x + 0.22), t(k2y + 0.22), t(zp + 0.45))
    b.lathe(t(k2x), t(k2y), t(zp), [(t(0.14), 0), (t(0.2), t(0.3)), (t(0.18), t(0.3)), (t(0.12), t(0.04)), (t(0.0), t(0.04))], "straw",
            sides=14 if b.detail else 6, stage=0.86, tint=0.45)
    for j in range(4 if b.detail else 1):
        a = 2 * math.pi * j / 4
        K.blob(b, (k2x + 0.07 * math.cos(a), k2y + 0.07 * math.sin(a), zp + 0.3), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.065,
               "saffron_cloth" if j % 2 else "purple_cloth", rings=4, segs=6, stage=0.87, tint=0.5)
    with b.making("plant"):
        for k, (px, py) in enumerate(((x0 + 0.5, y1 - 0.5), (x1 - 0.5, y1 - 0.5), (x1 - 0.5, y0 + 1.6))):  # potted shrubs at the corners
            D.potted_plant(b, px, py, scale=0.9, rng=g, z=zp, name="loom pot %d" % (k + 1), bloom=None)


@makes("plant", "soil", "straw")
def herd_pen(b, rng):
    """In the east the pen of the goddess's cows: a low wall of marble blocks under a coping, its gate to the south
    between two piers with gilt palmettes (R-022); grass on the earth inside, a stone manger of hay along the north
    wall; three cows and a calf of her herd."""
    import bo_corral as CR
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " herd")
    x0, y0, x1, y1 = HERD_PEN
    h = HERD_WALL_H - 0.12
    d = 0.4
    mid = (x0 + x1) / 2
    gl, gr = mid - HERD_GATE / 2, mid + HERD_GATE / 2
    runs = [(x0, y0, x1 - x0, d, True), (x0, y0 + d, d, y1 - y0 - d, False), (x1 - d, y0 + d, d, y1 - y0 - d, False),
            (x0 + d, y1 - d, gl - x0 - d, d, True), (gr, y1 - d, x1 - d - gr, d, True)]
    for k, (ax, ay, w, dd, along) in enumerate(runs):
        _ashlar(b, g, ax, ay, w, dd, PAVE, h, (0.2, 0.3), along, block="pen wall %d" % (k + 1))
        b.solid("pen coping %d" % (k + 1), t(ax - 0.04), t(ay - 0.04), t(PAVE + h), t(ax + w + 0.04), t(ay + dd + 0.04),
                t(PAVE + HERD_WALL_H), block="pen wall %d" % (k + 1))
        b.cbox(t(ax - 0.04), t(ay - 0.04), t(PAVE + h), t(w + 0.08), t(dd + 0.08), t(0.12), t(0.012), "marble", stage=0.35, tint=0.66)
    for k, px in enumerate((gl - 0.5, gr - 0.1)):  # R-022: the gate's piers end the south wall
        D.wall_end(b, px, y1 - d - 0.1, 0.6, d + 0.2, PAVE, HERD_WALL_H + 0.3, finial="palmette", name="pen pier %d" % (k + 1),
                   stage=0.36)
    b.box(t(x0 + d), t(y0 + d), t(PAVE - 0.02), t(x1 - x0 - 2 * d), t(y1 - y0 - 2 * d), t(0.05), "soil", stage=0.36, tint=0.45)
    b.solid("pen earth", t(x0 + d), t(y0 + d), t(PAVE), t(x1 - d), t(y1 - d), t(PAVE + 0.03))
    z0 = PAVE + 0.03
    mx0, mx1, my = x0 + 2.0, x1 - 2.0, y0 + d  # the manger along the north wall
    b.solid("manger", t(mx0), t(my), t(z0), t(mx1), t(my + 0.6), t(z0 + 0.6))
    b.cbox(t(mx0), t(my), t(z0), t(mx1 - mx0), t(0.6), t(0.6), t(0.015), "stone", stage=0.4, tint=0.5)
    b.box(t(mx0 + 0.1), t(my + 0.1), t(z0 + 0.6), t(mx1 - mx0 - 0.2), t(0.4), t(0.08), "hay", stage=0.45, tint=0.55)
    cows = ((30.5, 12.6, 0.15, "cattle_fawn", "cow"), (34.6, 13.4, math.pi - 0.2, "cattle_fawn", "cow"),
            (30.8, 16.0, -0.3, "cattle_brown", "cow"), (33.6, 16.4, math.pi + 0.3, "cattle_fawn", "calf"))
    for k, (cx_, cy_, ang, coat, kind) in enumerate(cows):
        s_ = 0.5 if kind == "calf" else CR.PEN_SCALE
        L, Wd = 1.25 * s_ / 0.85, 0.5 * s_ / 0.85
        ext = (abs(L * math.cos(ang)) + abs(Wd * math.sin(ang)), abs(L * math.sin(ang)) + abs(Wd * math.cos(ang)))
        b.prop("cow %d" % (k + 1), t(cx_ - ext[0]), t(cy_ - ext[1]), t(z0), t(cx_ + ext[0]), t(cy_ + ext[1]), t(z0 + 1.45 * s_ / 0.85))
        CR.cattle(b, cx_, cy_, z=z0, ang=ang, s=s_, coat=coat, kind=kind)
    if b.detail:  # tufts of grass, clear of the cows and the manger
        for k in range(110):
            gx, gy = g.uniform(x0 + d + 0.15, x1 - d - 0.15), g.uniform(my + 0.75, y1 - d - 0.15)
            if any(math.hypot(gx - c_[0], gy - c_[1]) < 1.3 for c_ in cows):
                continue
            for j in range(3):
                a = g.uniform(0, 2 * math.pi)
                b.strand((t(gx), t(gy), t(z0)), (t(gx + 0.05 * math.cos(a)), t(gy + 0.05 * math.sin(a)), t(z0 + g.uniform(0.1, 0.2))),
                         t(0.025), "grass", stage=0.4, tint=g.uniform(0.3, 0.7))


@makes("plant", "soil")
def hera_greens(b, rng):
    """Urns of white lilies by the steps, cypresses at the back between the stoas and the temple and by the groves."""
    for px in (MAENADS[0] + HR_X, MAENADS[1] + HR_X):
        zz = MO.die(b, px, MAENAD_Y + HR_Y, PAVE, 0.32, 0.6, meander=b.detail)
        AE._urn(b, px, MAENAD_Y + HR_Y, zz, s=1.1, flowers="flower_white", rng=rng, name="urn %.1f" % px)
    crng = random.Random(53)
    for x, y in ((12.4, 1.3), (27.6, 1.3), (8.4, 22.9), (31.6, 22.9)):
        P.cypress(b, crng, x, y, z=PAVE, h=3.6 + crng.uniform(-0.2, 0.3))


def build_hera(b, rng, room):
    b.wonk = 0.12  # 20 tiles wide
    paving(b, 40.0, 24.0, rng, SPECIAL["sanctuary_hera"], bare=(HERD_PEN,))
    stoas(b, rng, HERA_STOAS)
    with _level(**LOFTY):
        krepis(b, rng, dx=HR_X, dy=HR_Y)
        temple(b, rng, room, lambda bb, c: peacock_relief(bb, c), dx=HR_X, dy=HR_Y)
    altar(b, rng, dx=HR_X, dy=HR_Y, offering=peplos_offering, ivy=False)
    hera_colossus(b, rng)
    peacocks(b, rng)
    loom_hall(b, rng)
    herd_pen(b, rng)
    hera_greens(b, rng)
    x0, y0, x1, y1 = LOFTY["TEMPLE"]
    gx, gy = HERA_GOD
    mid = (HERD_PEN[0] + HERD_PEN[2]) / 2
    temenos(b, rng, 40.0, 24.0)
    scaffolds(b, [((x0 + HR_X, y0 + HR_Y, x1 + HR_X, y1 + HR_Y), LOFTY_H), (LOOM_HALL, LOOM_HALL_H + 1.4)] +
              [(r_, STOA_H + 1.2) for r_ in HERA_STOAS] +
              [((mid - HERD_GATE / 2 - 0.7, HERD_PEN[3] - 0.7, mid + HERD_GATE / 2 + 0.7, HERD_PEN[3] + 0.2), HERD_WALL_H + 1.4),
               ((gx - 1.1, gy - 1.1, gx + 1.1, gy + 1.1), HERA_DIE[1] + HERA_H * 1.15 + 1.4)])


# --- The sanctuary of Hades (21 x 14 tiles, 42 x 28 m) -------------------------------------------------------------
# Hades (common knowledge): the lord of the dead under the earth, Zeus's brother; as Plouton the giver of the riches
# under the ground (the silver in the rock, the horn of plenty); his queen Persephone and her pomegranate; Cerberus
# the three-headed hound at his gate; his bident and his keys; the Styx the dead cross in Charon's boat; the
# asphodel meadow; the cypress; his rites at night by torchlight; the gates to his realm, caves breathing vapour
# (the Ploutonia). The game (Z:120, data/gods.json): his sanctuary turns its front corners to silver ore (SPECIAL),
# Cerberus guards the city. The plot (owner 2026-12-06: "te trzy ostatnie zrób z rozmachem, wielopoziomowe") rises
# in three levels to the north: the forecourt at ground level with the bronze Hades and Cerberus on the great
# pedestal, the Styx with Charon's boat before the cave of the Ploutonion in the west, Plouton's gilt horn of plenty
# pouring silver and gold in the east; a grand stair to the middle terrace (2 m) with the altar, two stoas, the
# asphodel meadow and Persephone's pomegranate trees; a second stair to the upper terrace (4 m) and the temple on
# it, larger than the Grove's. The four sculptures (data/gods.json): torchbearers in black marble by the stairs.

from contextlib import contextmanager

HADES_W, HADES_D = 42.0, 28.0
HD_Z1, HD_Z2 = 2.0, 4.0  # the middle and the upper terrace's tops (m)
HD_L1 = (4.0, 3.0, 38.0, 18.5)  # the middle terrace: x0, y0, x1, y1
HD_L2 = (12.0, 0.6, 30.0, 11.0)  # the upper terrace, standing on the middle one
HD_STAIR1 = (17.0, 25.0, 18.5, 22.5)  # x0, x1, the terrace's face, the foot (y)
HD_STAIR2 = (18.0, 24.0, 11.0, 15.0)
HD_TEMPLE = dict(TEMPLE=(15.4, 1.4, 26.6, 10.2), CELLA=(16.8, 2.4, 8.4, 4.6), _COL_Y=8.8, _FRONT=9.3, COL_R=0.3, WALL_H=4.4,
                 RISE=1.0, OVER=0.45, DOOR_W=1.8, DOOR_H=3.2)
HD_ALTAR = (19.6, 15.7, 22.4, 16.6)
HD_STOAS = ((4.6, 3.6, 12.0, 8.8), (30.0, 3.6, 37.4, 8.8))
HD_GOD = (21.0, 24.8)
HD_DIE = (1.3, 1.6)
HD_H = 4.6
HD_TORCHERS = ((15.6, 21.4, 0), (26.4, 21.4, 0), (16.6, 14.4, HD_Z1), (25.4, 14.4, HD_Z1))  # x, y, floor
HD_TORCHER_H = 2.2
HD_STYX = (8.6, 22.6, 2.5)  # the pool: x, y, radius
HD_CAVE = (6.6, 10.6)  # the cave's mouth in the middle terrace's face: x0, x1
HD_MEADOW = (5.0, 11.6, 12.8, 17.8)  # the asphodel meadow's kerb, on the middle terrace
HD_GROVE = (29.2, 11.6, 37.0, 17.8)  # Persephone's pomegranates' kerb
HD_HORN = (27.4, 19.6, 37.6, 25.4)  # the horn of plenty's platform


@contextmanager
def _level(**kw):
    """The Grove's temple, altar and stoas built on a terrace or larger: the module's constants they read (PAVE their
    floor, the temple's plan and heights) set for the time of the call, then put back."""
    g = globals()
    if "PAVE" in kw or "STEPS" in kw or "STEP_H" in kw:
        kw.setdefault("STYL", kw.get("PAVE", PAVE) + kw.get("STEPS", STEPS) * kw.get("STEP_H", STEP_H))
    if "WALL_H" in kw or "STYL" in kw:
        kw.setdefault("TOP", kw.get("STYL", STYL) + kw.get("WALL_H", WALL_H))
    old = {k: g[k] for k in kw}
    g.update(kw)
    try:
        yield
    finally:
        g.update(old)


def _terrace(b, g, rect, z0, z1, name, bare=()):
    """A terrace from z0 to z1: its faces of blue-grey squared blocks in courses over a plinth course of black marble,
    a marble coping with a painted meander along its south face, its top paved with marble slabs (`bare`: the
    rectangles left to earth). A solid."""
    x0, y0, x1, y1 = rect
    h = z1 - z0
    b.solid(name, t(x0), t(y0), t(z0), t(x1), t(y1), t(z1), block=name)
    if not b.detail:
        b.box(t(x0), t(y0), t(z0), t(x1 - x0), t(y1 - y0), t(h - 0.15), "stone_cool", stage=0.06, tint=0.5)
        b.cbox(t(x0 - 0.05), t(y0 - 0.05), t(z1 - 0.15), t(x1 - x0 + 0.1), t(y1 - y0 + 0.1), t(0.15), t(0.015), "marble", stage=0.07,
               tint=0.62)
        return
    th = 0.3
    b.box(t(x0 + th), t(y0 + th), t(z0), t(x1 - x0 - 2 * th), t(y1 - y0 - 2 * th), t(h - 0.17), "mortar", stage=0.05, tint=0.4)
    rows = max(1, round((h - 0.15) / 0.45))
    ch = (h - 0.15) / rows
    for side, (ax, ay, L, along) in enumerate(((x0, y1 - th, x1 - x0, True), (x0, y0, x1 - x0, True), (x0, y0 + th, y1 - y0 - 2 * th, False),
                                              (x1 - th, y0 + th, y1 - y0 - 2 * th, False))):
        for r in range(rows):
            s = 0.0 if r % 2 == 0 else -0.45
            z = z0 + r * ch
            part = "black_marble" if r == 0 else "stone_cool"
            while s < L - 1e-6:
                a, ln = max(s, 0.0), min(s + g.uniform(0.9, 1.3), L) - max(s, 0.0)
                if L - (a + ln) < 0.35:
                    ln = L - a
                if along:
                    b.cbox(t(ax + a + 0.004), t(ay), t(z + 0.004), t(ln - 0.008), t(th), t(ch - 0.008), t(0.012), part, stage=0.06 + 0.04 * r,
                           tint=g.uniform(0.4, 0.65))
                else:
                    b.cbox(t(ax), t(ay + a + 0.004), t(z + 0.004), t(th), t(ln - 0.008), t(ch - 0.008), t(0.012), part, stage=0.06 + 0.04 * r,
                           tint=g.uniform(0.4, 0.65))
                s = a + ln
    b.cbox(t(x0 - 0.05), t(y0 - 0.05), t(z1 - 0.15), t(x1 - x0 + 0.1), t(0.4), t(0.13), t(0.015), "marble", stage=0.3, tint=0.62)
    b.cbox(t(x0 - 0.05), t(y1 - 0.35), t(z1 - 0.15), t(x1 - x0 + 0.1), t(0.4), t(0.13), t(0.015), "marble", stage=0.3, tint=0.62)
    b.cbox(t(x0 - 0.05), t(y0 + 0.35), t(z1 - 0.15), t(0.4), t(y1 - y0 - 0.7), t(0.13), t(0.015), "marble", stage=0.3, tint=0.62)
    b.cbox(t(x1 - 0.35), t(y0 + 0.35), t(z1 - 0.15), t(0.4), t(y1 - y0 - 0.7), t(0.13), t(0.015), "marble", stage=0.3, tint=0.62)
    D.meander(b, x0 + 0.2, y1 + 0.055, x1 - x0 - 0.4, z1 - 0.12, along_x=True, outward=1, unit=0.08, part="red_paint", stage=0.32)
    for i in range(int((x1 - x0 - 0.7) // SLAB)):  # the top's slabs inside the coping
        for j in range(int((y1 - y0 - 0.7) // SLAB)):
            sx, sy = x0 + 0.35 + i * SLAB, y0 + 0.35 + j * SLAB
            if any(r_[0] < sx + 0.5 < r_[2] and r_[1] < sy + 0.5 < r_[3] for r_ in bare):
                continue
            b.cbox(t(sx + 0.006), t(sy + 0.006), t(z1 - 0.17), t(SLAB - 0.012), t(SLAB - 0.012), t(0.17), t(0.005),
                   "marble" if (i + j) % 7 else "rose_stone", stage=0.33, tint=g.uniform(0.45, 0.68))


def _stair(b, g, x0, x1, y_top, y_foot, z_foot, z_top, name):
    """A flight of marble steps running down south from a terrace's face to its foot: each step a solid from the
    flight's floor, its tread and riser of marble blocks."""
    n = max(2, round((z_top - z_foot) / 0.25))
    rise, tread = (z_top - z_foot) / n, (y_foot - y_top) / n
    for k in range(n):
        yf = y_foot - k * tread
        zt = z_foot + (k + 1) * rise
        b.solid("%s step %d" % (name, k + 1), t(x0), t(y_top), t(z_foot), t(x1), t(yf), t(zt), block=name)
        if b.detail:
            b.box(t(x0 + 0.02), t(y_top), t(z_foot), t(x1 - x0 - 0.04), t(yf - y_top - 0.02), t(zt - z_foot - 0.02), "mortar",
                  stage=0.08, tint=0.4)
            s = x0
            while s < x1 - 1e-6:
                ln = min(g.uniform(1.0, 1.6), x1 - s)
                if x1 - s - ln < 0.4:
                    ln = x1 - s
                b.cbox(t(s + 0.004), t(yf - tread - 0.02), t(zt - rise), t(ln - 0.008), t(tread + 0.02), t(rise), t(0.012), "marble",
                       stage=0.1 + 0.2 * k / n, tint=g.uniform(0.5, 0.7))
                s += ln
        else:
            b.box(t(x0), t(yf - tread), t(z_foot), t(x1 - x0), t(tread), t(zt - z_foot), "marble", stage=0.1, tint=0.6)


@D.finishing
def bident_relief(b, c):
    """Hades's bident and his key crossed, in gilt, on the pediment's face, a wreath of narcissus round them."""
    x, y, z = c
    b.prop("pediment bident", t(x - 0.5), t(y), t(z - 0.5), t(x + 0.5), t(y + 0.12), t(z + 0.42))
    yy = y + 0.04
    for sgn, shaft in ((1, "bident"), (-1, "key")):
        a = sgn * 0.6
        p0 = (x - 0.4 * math.sin(a), yy, z - 0.4 * math.cos(a))
        p1 = (x + 0.36 * math.sin(a), yy, z + 0.36 * math.cos(a))
        b.tube_path(_T([p0, p1]), t(0.018), "gilt_bronze", sides=5 if b.detail else 3, stage=0.9, tint=0.55)
        if not b.detail:
            continue
        ux, uz = math.sin(a), math.cos(a)
        if shaft == "bident":
            for k in (-1, 1):  # the two prongs
                q0 = (p1[0] + 0.06 * k * uz, yy, p1[2] - 0.06 * k * ux)
                b.tube_path(_T([(p1[0], yy, p1[2]), q0, (q0[0] + 0.12 * ux, yy, q0[2] + 0.12 * uz)]), t(0.014), "gilt_bronze", sides=4,
                            stage=0.9, tint=0.6)
        else:  # the key's bow and its bit
            K.revolve(b, (p1[0] + 0.05 * ux, yy, p1[2] + 0.05 * uz), (0.0, 1.0, 0.0), [(0.04, 0.0), (0.07, 0.0), (0.07, 0.02), (0.04, 0.02)],
                      "gilt_bronze", sides=10, stage=0.9, tint=0.6)
            q = (p0[0] + 0.05 * ux, yy, p0[2] + 0.05 * uz)
            b.tube_path(_T([q, (q[0] + 0.08 * uz, yy, q[2] - 0.08 * ux)]), t(0.016), "gilt_bronze", sides=4, stage=0.9, tint=0.6)
    if b.detail:
        for k in range(14):  # the wreath of narcissus
            a = 2 * math.pi * k / 14
            K.blob(b, (x + 0.44 * math.cos(a), yy, z + 0.4 * math.sin(a) - 0.04), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.035,
                   "gilt_bronze", rings=3, segs=5, stage=0.9, tint=0.65)


@makes("food", "plant")
def obol_offering(b, rng, x0, y0, x1, y1, top):
    """Hades's: a black-glazed bowl of pomegranates, one split open, and a silver dish of obols for the ferryman."""
    px, py = x0 + 0.65, (y0 + y1) / 2
    b.prop("altar bowl", t(px - 0.24), t(py - 0.24), t(top), t(px + 0.24), t(py + 0.24), t(top + 0.26))
    b.lathe(t(px), t(py), t(top), [(t(0.07), 0), (t(0.17), t(0.04)), (t(0.22), t(0.11)), (t(0.21), t(0.12))], "black_glaze",
            sides=18 if b.detail else 6, stage=0.95, tint=0.5)
    for k in range(5 if b.detail else 2):
        a, r = 2 * math.pi * k / 4, (0.0 if k == 4 else 0.09)
        zz = top + (0.1 if k == 4 else 0.05)
        b.lathe(t(px + r * math.cos(a)), t(py + r * math.sin(a)), t(zz), [(t(0.0), 0), (t(0.05), t(0.03)), (t(0.047), t(0.075)),
                (t(0.014), t(0.1)), (t(0.0), t(0.105))], "flower_red", sides=10 if b.detail else 5, stage=0.96, tint=0.35)
    cx = x1 - 0.7
    b.prop("altar obols", t(cx - 0.2), t(py - 0.2), t(top), t(cx + 0.2), t(py + 0.2), t(top + 0.08))
    b.lathe(t(cx), t(py), t(top), [(t(0.18), 0), (t(0.19), t(0.03)), (t(0.0), t(0.03))], "silver", sides=18 if b.detail else 6,
            stage=0.95, tint=0.5)
    if b.detail:
        g = random.Random("obols")
        for k in range(9):
            a, r = g.uniform(0, 2 * math.pi), g.uniform(0, 0.12)
            b.lathe(t(cx + r * math.cos(a)), t(py + r * math.sin(a)), t(top + 0.03), [(t(0.025), 0), (t(0.025), t(0.008)), (t(0.0), t(0.008))],
                    "silver", sides=8, stage=0.96, tint=g.uniform(0.4, 0.8))


def _cerberus(b, x, y, z, s, part="bronze", tint=0.4):
    """Cerberus seated, facing south: the haunches, the deep chest upright on the forelegs, three heads on three
    necks fanned out (the middle one highest), each with its muzzle, ears and a gilt collar; the tail round the
    side."""
    fine = b.detail
    rg, sg = (7, 10) if fine else (4, 5)

    def ell(c, a, bb, cc, p=part):
        K.blob(b, c, (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 1.0 / math.sqrt((u / a) ** 2 + (v / bb) ** 2 + (w / cc) ** 2), p,
               rings=rg, segs=sg, stage=0.9, tint=tint)
    ell((x, y - 0.22 * s, z + 0.3 * s), 0.3 * s, 0.34 * s, 0.3 * s)  # the haunches
    ell((x, y - 0.02 * s, z + 0.7 * s), 0.25 * s, 0.24 * s, 0.42 * s)  # the chest
    for k in (-1, 1):
        ell((x + 0.24 * k * s, y + 0.08 * s, z + 0.07 * s), 0.08 * s, 0.17 * s, 0.07 * s)  # the hind feet
        b.tube_path(_T([(x + 0.13 * k * s, y + 0.1 * s, z + 0.65 * s), (x + 0.14 * k * s, y + 0.2 * s, z + 0.08 * s)]), t(0.07 * s), part,
                    sides=8 if fine else 4, stage=0.9, tint=tint)  # the forelegs
        ell((x + 0.14 * k * s, y + 0.27 * s, z + 0.05 * s), 0.07 * s, 0.11 * s, 0.05 * s)  # the forepaws
    for k, (dx, lift) in enumerate(((-0.17, 0.0), (0.0, 0.1), (0.17, 0.0))):
        root = (x + dx * 0.6 * s, y + 0.05 * s, z + 1.0 * s)
        head = (x + dx * 2.0 * s, y + 0.2 * s, z + (1.3 + lift) * s)
        b.tube_path(_T([root, head]), t(0.1 * s), part, sides=8 if fine else 4, stage=0.9, tint=tint)
        ell(head, 0.12 * s, 0.13 * s, 0.11 * s)
        ell((head[0], head[1] + 0.15 * s, head[2] - 0.03 * s), 0.06 * s, 0.1 * s, 0.055 * s)  # the muzzle
        if fine:
            for e in (-1, 1):  # the ears
                b.tube_path(_T([(head[0] + 0.07 * e * s, head[1] - 0.02 * s, head[2] + 0.07 * s),
                                (head[0] + 0.1 * e * s, head[1] - 0.05 * s, head[2] + 0.2 * s)]), t(0.03 * s), part, sides=4,
                            stage=0.9, tint=tint)
            mid = tuple(root[i] + (head[i] - root[i]) * 0.55 for i in range(3))  # the collar
            K.revolve(b, mid, tuple((head[i] - root[i]) for i in range(3)), [(0.105 * s, -0.02 * s), (0.115 * s, 0.0), (0.105 * s, 0.02 * s)],
                      "gilt_bronze", sides=12, stage=0.91, tint=0.6)
            for e in (-1, 1):  # the eyes, gilt
                K.blob(b, (head[0] + 0.055 * e * s, head[1] + 0.09 * s, head[2] + 0.04 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),
                       lambda u, v, w: 0.02 * s, "gilt_bronze", rings=3, segs=4, stage=0.91, tint=0.7)
    tail = [(x + 0.1 * s, y - 0.5 * s, z + 0.15 * s), (x + 0.32 * s, y - 0.4 * s, z + 0.06 * s), (x + 0.42 * s, y - 0.05 * s, z + 0.05 * s),
            (x + 0.4 * s, y + 0.2 * s, z + 0.06 * s)]
    b.tube_path(_T(tail), t(0.045 * s), part, sides=6 if fine else 4, stage=0.9, tint=tint)


@makes("fire")
def hades_colossus(b, rng):
    """The great Hades in bronze in the forecourt: on a broad pedestal with a wreath, bearded in a long robe, his
    bident raised in his right hand, a gilt key held out in his left; Cerberus seated at his left side."""
    cx, cy = HD_GOD
    dw, dh = HD_DIE
    z = MO.die(b, cx, cy, PAVE, dw, dh)
    if b.detail:
        MO.wreath(b, (cx, cy + dw, PAVE + dh * 0.5), (0, 1), 0.3, part="gilt_bronze", leaves=20)
    hx0 = cx + 0.45
    s = HD_H / 1.7
    m = b.mark()
    SC.figure(b, hx0, cy, z, HD_H, robed=True, raised=True, spear=False, tint=0.38)
    K.blob(b, (hx0, cy + 0.13 * s, z + 1.52 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),  # the beard
           lambda u, v, w: 1.0 / math.sqrt((u / (0.075 * s)) ** 2 + (v / (0.05 * s)) ** 2 + (w / (0.11 * s)) ** 2), "bronze",
           rings=5 if b.detail else 3, segs=7 if b.detail else 4, stage=0.92, tint=0.34)
    hx, hy, hz = hx0 + 0.33 * s, cy, z + 1.84 * s
    top = hz + 1.3
    b.tube_path(_T([(hx, hy + 0.02, hz - 1.9), (hx, hy + 0.02, top)]), t(0.045), "bronze", sides=8 if b.detail else 4, stage=0.92,
                tint=0.42)
    for k in (-1, 1):  # the bident's two prongs
        b.tube_path(_T([(hx, hy + 0.02, top - 0.05), (hx + 0.16 * k, hy + 0.02, top + 0.1), (hx + 0.17 * k, hy + 0.02, top + 0.6)]),
                    t(0.035), "gilt_bronze", sides=6 if b.detail else 3, stage=0.93, tint=0.55)
    lx, ly, lz = hx0 - 0.245 * s, cy + 0.05 * s + 0.08, z + 0.9 * s + 0.1  # the left hand held out, the key in it
    b.tube_path(_T([(hx0 - 0.2 * s, cy + 0.02 * s, z + 1.12 * s), (lx, ly, lz)]), t(0.05 * s), "bronze", sides=8 if b.detail else 4,
                stage=0.92, tint=0.38)
    b.tube_path(_T([(lx - 0.04, ly, lz + 0.05), (lx - 0.62, ly, lz + 0.12)]), t(0.04), "gilt_bronze", sides=6 if b.detail else 3,
                stage=0.93, tint=0.6)  # the key held out west, its bow at the hand, its bit hanging at the far end
    K.revolve(b, (lx + 0.02, ly, lz + 0.05), (1.0, 0.0, 0.0), [(0.05, 0.0), (0.11, 0.0), (0.11, 0.04), (0.05, 0.04)], "gilt_bronze",
              sides=12 if b.detail else 5, stage=0.93, tint=0.6)
    b.cbox(t(lx - 0.6), t(ly - 0.015), t(lz - 0.06), t(0.12), t(0.03), t(0.16), t(0.005), "gilt_bronze", stage=0.93, tint=0.6)
    _cerberus(b, cx - 0.75, cy - 0.1, z, 1.5)
    b.solid_since("colossus", m)


@makes("fire")
def torchbearers(b, rng):
    """The four sculptures (data/gods.json `sculptures`): torchbearers in black marble on pedestals either side of
    the two stairs, a bronze torch burning in each raised hand."""
    for k, (x, y, fz) in enumerate(HD_TORCHERS):
        zb = PAVE + fz if fz == 0 else fz
        z = MO.die(b, x, y, zb, 0.34, 0.6, meander=False, body="black_marble")
        s = HD_TORCHER_H / 1.7
        m = b.mark()
        SC.figure(b, x, y, z, HD_TORCHER_H, part="black_marble", robed=True, raised=True, spear=False, tint=0.5)
        hx, hy, hz = x + 0.33 * s, y, z + 1.84 * s
        b.tube_path(_T([(hx, hy + 0.02, hz - 0.35), (hx, hy + 0.02, hz + 0.4)]), t(0.03), "bronze", sides=6 if b.detail else 3,
                    stage=0.92, tint=0.45)
        b.lathe(t(hx), t(hy + 0.02), t(hz + 0.38), [(t(0.03), 0), (t(0.09), t(0.1)), (t(0.08), t(0.13)), (t(0.0), t(0.12))], "bronze",
                sides=10 if b.detail else 5, stage=0.92, tint=0.5)
        b.solid_since("torchbearer %d" % (k + 1), m)
        zf = hz + 0.52
        b.prop("torchbearer flame %d" % (k + 1), t(hx - 0.12), t(hy - 0.1), t(zf), t(hx + 0.12), t(hy + 0.14), t(zf + 0.5))
        _fire(b, hx, hy + 0.02, zf - 0.03, 0.07, 0.06, (0.25, 0.42), 6, "torchbearer %d" % k)


@makes("water")
def styx_and_cave(b, rng):
    """In the west of the forecourt the Styx: a round pool of dark water in a black marble rim, Charon's boat moored
    in it, its pole laid along it, a bronze dish of obols on the rim; behind it in the middle terrace's face the
    mouth of the Ploutonion: rough blocks round a dark opening shut by a bronze gate of bars (Hades's gates), gilt
    knobs on the bars' tops."""
    cx, cy, r = HD_STYX
    rim = PAVE + 0.5
    A.basin(b, "styx", cx, cy, r, PAVE, rim, wall=0.14, part="black_marble", tint=0.5, band=False)
    wz = rim - 0.1
    A.pool_face(b, cx, cy, r - 0.14, wz, n=32 if b.detail else 10)
    # Charon's boat: the fishing boat's hull (bo_fishery.hull) all in pitch-black planks, her stem and stern posts
    # raised and curled in, two thwarts, the ferryman's pole laid along her.
    import bo_fishery as FI
    L, W, H = 3.2, 0.9, 0.42
    bx0, bx1, by = cx - 0.1 - L / 2, cx - 0.1 + L / 2, cy + 0.2
    zk = wz + 0.03  # the keel just over the water: the open hull shows no water inside (owner 2026-12-06)
    zt = zk + H
    m = b.mark()
    FI.hull(b, bx0, bx1, by, zk, W, H, "pitched_wood", tint=0.3, sections=32 if b.detail else 8, around=16 if b.detail else 4)
    for e, x in ((-1, bx0), (1, bx1)):  # the posts: up from the ends and curled back in
        b.tube_path(_T([(x - e * 0.12, by, zt + 0.05), (x + e * 0.04, by, zt + 0.25), (x + e * 0.02, by, zt + 0.55),
                        (x - e * 0.1, by, zt + 0.62)]), t(0.045), "pitched_wood", sides=6 if b.detail else 3, stage=0.8, tint=0.3)
    if b.detail:
        for f in (0.36, 0.64):  # the thwarts
            b.box(t(bx0 + L * f - 0.07), t(by - 0.36), t(zt - 0.1), t(0.14), t(0.72), t(0.035), "pitched_wood", stage=0.82, tint=0.35)
    b.tube_path(_T([(bx0 + 0.35, by + 0.16, zt - 0.05), (bx1 - 0.3, by - 0.14, zt + 0.0)]), t(0.025), "pitched_wood", sides=5 if b.detail else 3,
                stage=0.82, tint=0.4)  # the pole
    b.solid_since("charon's boat", m)
    x0, x1 = HD_CAVE
    yf = HD_L1[3]
    zc = HD_Z1 - 0.15
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " cave")
    ow, oh = x1 - x0 - 1.0, 1.5  # the opening, dark (black paint over the terrace's face)
    ox = (x0 + x1) / 2
    pts = [(ox - ow / 2, yf + 0.03, PAVE + 0.02)]
    for k in range(9):
        a = math.pi * k / 8
        pts.append((ox - ow / 2 * math.cos(a), yf + 0.03, PAVE + 0.75 + (oh - 0.75) * math.sin(a) + (0.0 if k in (0, 8) else 0.06 * g.uniform(-1, 1))))
    pts.append((ox + ow / 2, yf + 0.03, PAVE + 0.02))
    K.plate(b, pts, (0.0, 1.0, 0.0), 0.02, "black_paint", stage=0.35, tint=0.3)
    n = 11 if b.detail else 5
    for k in range(n):  # the rough blocks round it
        a = math.pi * k / (n - 1)
        rx, rz = ow / 2 + 0.4, oh + 0.25
        px, pz = ox - rx * math.cos(a), PAVE + max(0.25, 0.75 + (rz - 0.75) * math.sin(a))
        sz = g.uniform(0.32, 0.5)
        b.cbox(t(px - sz / 2), t(yf), t(pz - sz / 2), t(sz), t(0.35), t(sz), t(0.04), "stone", stage=0.36, tint=g.uniform(0.3, 0.5))
    b.solid("cave blocks", t(ox - ow / 2 - 0.7), t(yf), t(PAVE), t(ox + ow / 2 + 0.7), t(yf + 0.36), t(PAVE + oh + 0.55))
    gy = yf + 0.14  # the gate in the opening: two leaves of bronze bars, three rails, gilt knobs
    half = ow / 2 - 0.06
    def arch(x):
        u = min(1.0, abs(x - ox) / (ow / 2))
        return PAVE + 0.75 + (oh - 0.75) * math.sqrt(max(0.0, 1 - u * u)) - 0.08
    nb = 13 if b.detail else 5
    for k in range(nb):
        x = ox - half + 2 * half * k / (nb - 1)
        top = arch(x)
        b.tube_path(_T([(x, gy, PAVE + 0.02), (x, gy, top)]), t(0.025), "bronze", sides=6 if b.detail else 3, stage=0.38, tint=0.35)
        if b.detail:
            K.blob(b, (x, gy, top + 0.03), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.04, "gilt_bronze", rings=3, segs=5, stage=0.39,
                   tint=0.6)
    for zr in (0.25, 0.75, 1.15):
        xs = [x for x in (ox - half + 2 * half * j / 20 for j in range(21)) if arch(x) > PAVE + zr + 0.05]
        if len(xs) > 1:
            b.box(t(xs[0] - 0.03), t(gy - 0.03), t(PAVE + zr), t(xs[-1] - xs[0] + 0.06), t(0.06), t(0.06), "bronze", stage=0.38, tint=0.3)
    b.box(t(ox - 0.03), t(gy - 0.04), t(PAVE + 0.02), t(0.06), t(0.08), t(arch(ox) - PAVE - 0.02), "bronze", stage=0.38, tint=0.25)  # the leaves' meeting
    _ = zc


@makes("plant", "soil")
def asphodel_meadow(b, rng):
    """On the middle terrace in the west the asphodel meadow: earth in a low marble kerb, grass, asphodels (tall
    stems, spikes of white stars) and narcissus."""
    x0, y0, x1, y1 = HD_MEADOW
    z = HD_Z1
    k = 0.2
    for i, (ax, ay, w, d) in enumerate(((x0, y0, x1 - x0, k), (x0, y1 - k, x1 - x0, k), (x0, y0 + k, k, y1 - y0 - 2 * k),
                                        (x1 - k, y0 + k, k, y1 - y0 - 2 * k))):
        b.solid("meadow kerb %d" % (i + 1), t(ax), t(ay), t(z - 0.17), t(ax + w), t(ay + d), t(z + 0.2), block="meadow")
        b.cbox(t(ax), t(ay), t(z - 0.17), t(w), t(d), t(0.37), t(0.012), "marble", stage=0.4, tint=0.62)
    b.box(t(x0 + k), t(y0 + k), t(z - 0.17), t(x1 - x0 - 2 * k), t(y1 - y0 - 2 * k), t(0.25), "soil", stage=0.42, tint=0.4)
    b.solid("meadow earth", t(x0 + k), t(y0 + k), t(z - 0.17), t(x1 - k), t(y1 - k), t(z + 0.08))
    if not b.detail:
        g = random.Random("asphodel far")  # far off: the white spikes and the narcissi as tufts on the earth
        nx, ny = 9, 7  # a jittered grid over the whole bed
        for i in range(nx):
            for j in range(ny):
                px = x0 + 0.6 + (x1 - x0 - 1.2) * (i + 0.5) / nx + g.uniform(-0.2, 0.2)
                py = y0 + 0.6 + (y1 - y0 - 1.2) * (j + 0.5) / ny + g.uniform(-0.2, 0.2)
                K.blob(b, (px, py, z + 0.3), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.3,
                       "flower_yellow" if (i + 2 * j) % 3 == 2 else "flower_white", rings=3, segs=4, stage=0.95, tint=0.5)
        return
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " asphodel")
    zg = z + 0.08
    for n in range(1500):
        gx, gy = g.uniform(x0 + 0.35, x1 - 0.35), g.uniform(y0 + 0.35, y1 - 0.35)
        roll = g.random()
        if roll < 0.3:  # grass
            for j in range(3):
                a = g.uniform(0, 2 * math.pi)
                b.strand((t(gx), t(gy), t(zg)), (t(gx + 0.05 * math.cos(a)), t(gy + 0.05 * math.sin(a)), t(zg + g.uniform(0.15, 0.3))),
                         t(0.025), "grass", stage=0.95, tint=g.uniform(0.3, 0.7))
        elif roll < 0.68:  # an asphodel: a stem, a spike of white stars
            h = g.uniform(0.6, 0.95)
            b.strand((t(gx), t(gy), t(zg)), (t(gx), t(gy), t(zg + h)), t(0.014), "grass", stage=0.95, tint=0.45)
            for j in range(4):
                K.blob(b, (gx, gy, zg + h - 0.3 + 0.09 * j), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.035, "flower_white",
                       rings=3, segs=4, stage=0.96, tint=g.uniform(0.5, 0.8))
        else:  # a narcissus
            h = g.uniform(0.3, 0.45)
            b.strand((t(gx), t(gy), t(zg)), (t(gx), t(gy), t(zg + h)), t(0.012), "grass", stage=0.95, tint=0.5)
            b.lathe(t(gx), t(gy), t(zg + h), [(t(0.0), 0), (t(0.06), t(0.015)), (t(0.025), t(0.03)), (t(0.02), t(0.06)), (t(0.0), t(0.05))],
                    "flower_yellow", sides=6, stage=0.96, tint=g.uniform(0.5, 0.8))


@makes("plant", "soil")
def pomegranate_grove(b, rng):
    """On the middle terrace in the east Persephone's pomegranate trees: three small trees in a kerbed bed of earth
    (bo_orchard.tree's form), red fruit hanging out of their crowns."""
    import bo_orchard as OR
    x0, y0, x1, y1 = HD_GROVE
    z = HD_Z1
    k = 0.2
    for i, (ax, ay, w, d) in enumerate(((x0, y0, x1 - x0, k), (x0, y1 - k, x1 - x0, k), (x0, y0 + k, k, y1 - y0 - 2 * k),
                                        (x1 - k, y0 + k, k, y1 - y0 - 2 * k))):
        b.solid("grove kerb %d" % (i + 1), t(ax), t(ay), t(z - 0.17), t(ax + w), t(ay + d), t(z + 0.2), block="grove")
        b.cbox(t(ax), t(ay), t(z - 0.17), t(w), t(d), t(0.37), t(0.012), "marble", stage=0.4, tint=0.62)
    b.box(t(x0 + k), t(y0 + k), t(z - 0.17), t(x1 - x0 - 2 * k), t(y1 - y0 - 2 * k), t(0.25), "soil", stage=0.42, tint=0.4)
    b.solid("grove earth", t(x0 + k), t(y0 + k), t(z - 0.17), t(x1 - k), t(y1 - k), t(z + 0.08))
    zg = z + 0.08
    for n, tx in enumerate((x0 + 1.5, (x0 + x1) / 2, x1 - 1.5)):
        ty = (y0 + y1) / 2 + (1.4 if n == 1 else -1.4)
        sc = 1.4
        name = "pomegranate tree %d" % (n + 1)
        OR.tree(b, tx, ty, sc if b.detail else sc * 0.94, 0, name=name, fallen=False, z0=zg)
        crown_z = zg + 0.82 * sc
        ga = random.Random(name + " fruit")
        for k_ in range(26 if b.detail else 6):
            lx, ly, lz, r = ga.choice(_apple_lobes(name)[1:])
            th, el = ga.uniform(0, 2 * math.pi), ga.uniform(-0.7, 0.3)
            rr = r * sc * (1.0 if b.detail else 1.15)
            ccx, ccy, ccz = tx + lx * sc, ty + ly * sc, crown_z + lz * sc + rr * 0.85
            ro = rr * (1.03 if b.detail else 0.96)
            px, py, pz = ccx + ro * math.cos(el) * math.cos(th), ccy + ro * math.cos(el) * math.sin(th), ccz + ro * math.sin(el)
            if math.hypot(px - tx, py - ty) < 0.25 * sc:
                continue
            ar = 0.09
            b.lathe(t(px), t(py), t(pz - ar), [(t(0.0), 0), (t(ar * 0.9), t(ar * 0.5)), (t(ar), t(ar)), (t(ar * 0.3), t(ar * 1.8)),
                    (t(ar * 0.35), t(ar * 2.0)), (t(0.0), t(ar * 1.9))], "flower_red", sides=8 if b.detail else 5, stage=0.97,
                    tint=ga.uniform(0.3, 0.55))


def _horn_spine(mx, cy, zp, n):
    """The horn of plenty's spine from its tip to its mouth: the mouth on the ground facing west, the body running
    east low along the platform, then rising and curling up and back over itself to the slender tip (a smooth
    curve through these points, Catmull-Rom)."""
    ctrl = [(mx + 2.55, zp + 2.95), (mx + 3.05, zp + 3.35), (mx + 3.7, zp + 3.0), (mx + 3.85, zp + 2.1), (mx + 3.2, zp + 1.35),
            (mx + 1.7, zp + 1.0), (mx, zp + 1.0)]
    pts = []
    m = len(ctrl) - 1
    for k in range(n):
        u = k / (n - 1) * m
        i = min(int(u), m - 1)
        f = u - i
        p0, p1, p2, p3 = ctrl[max(i - 1, 0)], ctrl[i], ctrl[i + 1], ctrl[min(i + 2, m)]
        c = [0.5 * ((2 * p1[j]) + (-p0[j] + p2[j]) * f + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * f * f +
                    (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * f ** 3) for j in range(2)]
        pts.append((c[0], cy, c[1]))
    return pts


def horn_of_plenty(b, rng):
    """In the east of the forecourt Plouton's horn of plenty: on a marble platform a great gilt horn lying on its
    side, its wide mouth on the ground facing west, its body curling up and back to a slender tip, two orichalc
    bands winding round it, a rolled rim at the mouth; the mouth brimming with silver, and silver cakes and gold
    coins pouring out of it in a tongue across the platform."""
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " horn")
    x0, y0, x1, y1 = HD_HORN
    zp = PAVE + 0.4
    b.solid("horn platform", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(zp))
    b.cbox(t(x0), t(y0), t(PAVE), t(x1 - x0), t(y1 - y0), t(0.4), t(0.015), "marble", stage=0.3, tint=0.6)
    if b.detail:
        D.meander(b, x0 + 0.1, y1 + 0.005, x1 - x0 - 0.2, PAVE + 0.15, along_x=True, outward=1, unit=0.07, part="red_paint", stage=0.32)
    cy = (y0 + y1) / 2 + 0.2
    mx = x1 - 4.6  # the mouth's plane
    R = 1.0  # the mouth's radius
    n = 34 if b.detail else 12
    spine = _horn_spine(mx, cy, zp, n)
    rad = lambda f: 0.05 + (R - 0.05) * f ** 1.5
    m = b.mark()
    K.loft(b, spine, (0.0, 1.0, 0.0), rad, rad, lambda f: 0.0, "gilt_bronze", sides=22 if b.detail else 8, stage=0.8, tint=0.55)
    K.revolve(b, (mx + 0.02, cy, zp + R), (-1.0, 0.0, 0.0), [(R - 0.02, -0.06), (R + 0.07, -0.02), (R + 0.07, 0.05), (R - 0.02, 0.09)],
              "gilt_bronze", sides=24 if b.detail else 8, stage=0.81, tint=0.7)  # the rolled rim
    K.revolve(b, (mx + 0.05, cy, zp + R), (-1.0, 0.0, 0.0), [(R - 0.04, 0.0), (0.8 * R, 0.22), (0.45 * R, 0.36), (0.0, 0.42)], "silver",
              sides=20 if b.detail else 8, stage=0.84, tint=0.5)  # the silver brimming in the mouth
    if b.detail:
        fr = K.frames(spine, (0.0, 1.0, 0.0))
        for band in (0, 1):  # two orichalc bands winding round the body
            pts = []
            for k in range(2, n - 1):
                f = k / (n - 1)
                tg, d, sd = fr[k]
                a = 2 * math.pi * 2.5 * f + math.pi * band
                r = rad(f) + 0.012
                pts.append(tuple(spine[k][i] + r * (d[i] * math.cos(a) + sd[i] * math.sin(a)) for i in range(3)))
            b.tube_path(_T(pts), t(0.03), "orichalc", sides=5, stage=0.82, tint=0.6, caps=False)
    # The tongue of treasure from the mouth across the platform to the west (one solid with the horn).
    hx0, hx1 = x0 + 0.5, mx - 0.5
    for k, (hx, r, h) in enumerate(((hx1 - 0.6, 1.15, 0.62), (hx1 - 2.0, 1.0, 0.42), (hx0 + 0.6, 0.8, 0.25))):
        b.lathe(t(hx), t(cy), t(zp), [(t(r), 0), (t(0.75 * r), t(0.45 * h)), (t(0.4 * r), t(0.85 * h)), (t(0.0), t(h))], "silver",
                sides=18 if b.detail else 7, stage=0.85, tint=0.42 + 0.05 * k, smooth=1 if b.detail else 0)
    if b.detail:
        for k in range(110):
            hx = g.uniform(hx0, hx1)
            seg = (hx - hx0) / (hx1 - hx0)
            span = 0.6 + 0.6 * seg
            py = cy + g.uniform(-span, span)
            hz = zp + max(0.0, (0.2 + 0.4 * seg) * (1 - abs(py - cy) / (span + 0.3))) + 0.01
            if g.random() < 0.6:
                b.lathe(t(hx), t(py), t(hz), [(t(0.05), 0), (t(0.05), t(0.012)), (t(0.0), t(0.012))], "gilt_bronze", sides=8, stage=0.86,
                        tint=g.uniform(0.4, 0.8))
            else:
                b.cbox(t(hx - 0.12), t(py - 0.06), t(hz), t(0.24), t(0.12), t(0.06), t(0.01), "silver", stage=0.86, tint=g.uniform(0.4, 0.8))
    b.solid_since("horn", m)


@makes("plant")
def hades_greens(b, rng):
    """Cypresses (his tree) at the back corners of the upper terrace and along the forecourt's front, bronze torches
    on tall stands at the foot of the grand stair."""
    crng = random.Random(59)
    for x, y in ((13.0, 1.4), (29.0, 1.4)):
        P.cypress(b, crng, x, y, z=HD_Z2, h=4.0 + crng.uniform(-0.2, 0.3))
    for x, y in ((6.0, 26.9), (14.5, 26.9), (27.5, 26.9), (36.0, 26.9)):
        P.cypress(b, crng, x, y, z=PAVE, h=3.8 + crng.uniform(-0.2, 0.3))


def build_hades(b, rng, room):
    b.wonk = 0.12  # 21 tiles wide
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " terraces")
    paving(b, HADES_W, HADES_D, rng, SPECIAL["sanctuary_hades"], bare=((HD_L1[0], HD_L1[1], HD_L1[2], HD_L1[3]),))
    _terrace(b, g, HD_L1, 0.0, HD_Z1, "middle terrace", bare=(HD_MEADOW, HD_GROVE))
    _terrace(b, g, HD_L2, HD_Z1, HD_Z2, "upper terrace")
    sx0, sx1, sy0, sy1 = HD_STAIR1
    _stair(b, g, sx0, sx1, sy0, sy1, PAVE, HD_Z1, "grand stair")
    sx0, sx1, sy0, sy1 = HD_STAIR2
    _stair(b, g, sx0, sx1, sy0, sy1, HD_Z1, HD_Z2, "upper stair")
    with _level(PAVE=HD_Z1):
        stoas(b, rng, HD_STOAS)
    with _level(PAVE=HD_Z2, **HD_TEMPLE):
        krepis(b, rng)
        temple(b, rng, room, lambda bb, c: bident_relief(bb, c))
    with _level(PAVE=HD_Z1, ALTAR=HD_ALTAR):
        altar(b, rng, offering=obol_offering, ivy=False)
    hades_colossus(b, rng)
    torchbearers(b, rng)
    styx_and_cave(b, rng)
    asphodel_meadow(b, rng)
    pomegranate_grove(b, rng)
    horn_of_plenty(b, rng)
    hades_greens(b, rng)
    temenos(b, rng, HADES_W, HADES_D, gate_d=1.6)
    tx0, ty0, tx1, ty1 = HD_TEMPLE["TEMPLE"]
    gx, gy = HD_GOD
    top = HD_Z2 + STEPS * STEP_H + HD_TEMPLE["WALL_H"] + 1.6
    scaffolds(b, [((tx0, ty0, tx1, ty1), top)] + [(r_, HD_Z1 + STOA_H + 1.2) for r_ in HD_STOAS] +
              [((gx - 1.5, gy - 1.5, gx + 1.5, gy + 1.5), HD_DIE[1] + HD_H * 1.15 + 1.6)],
              bases=[HD_Z2] + [HD_Z1] * len(HD_STOAS) + [0.0])


# --- The sanctuary of Poseidon (21 x 14 tiles, 42 x 28 m) ----------------------------------------------------------
# Poseidon (common knowledge): the lord of the sea and of earthquakes, Zeus's brother; his trident; the dolphins
# and the sea's creatures his; the horse his gift and his animal (horse races in his honour); the pine wreath of
# his games at the Isthmus; his temples on headlands over the sea; votive gifts from sailors. The game (Z:119,
# data/gods.json): he sanctifies the fisheries, the urchin quays and the horse ranches, the kraken patrols the
# city's waters; 12 sculptures. The plot (owner 2026-12-06, as Hades: grand, on several levels) rises in three
# levels to the north, the water running down them: the temple on the upper terrace (4 m), the altar before it; a
# bronze dolphin on the upper terrace's face spouting into a long channel on the middle terrace (2 m), the channel
# brimming over the middle terrace's face in a fall of streams into the great round basin of the forecourt; in it
# the bronze Poseidon on a rock, his trident raised, eight bronze dolphins leaping round him; twin stairs up each
# level; four bronze horses on pedestals by the lower stairs (the 12 sculptures: the dolphins and the horses); two
# stoas, groves of stone pines on the middle terrace.

PS_W, PS_D = 42.0, 28.0
PS_Z1, PS_Z2 = 2.0, 4.0
PS_L1 = (4.0, 3.0, 38.0, 18.5)
PS_L2 = (12.0, 0.6, 30.0, 12.4)
PS_STAIRS1 = ((8.5, 13.5), (28.5, 33.5))  # the lower stairs' x spans: from the middle terrace's face (18.5) to 22.5
PS_STAIRS2 = ((13.0, 16.6), (25.4, 29.0))  # the upper stairs: from the upper terrace's face (12.4) to 15.4
PS_ALTAR = (19.6, 10.9, 22.4, 11.7)
PS_CHANNEL = (19.0, 12.8, 23.0, 18.5)  # on the middle terrace: x0, y0, x1, its lip at the terrace's face
PS_POOL = (21.0, 23.25, 4.2)  # the forecourt's basin: x, y, radius
PS_GOD = (21.0, 23.25)
PS_H = 5.0
PS_STOAS = ((4.6, 3.6, 11.6, 8.8), (30.4, 3.6, 37.4, 8.8))
PS_PINES = ((4.4, 9.6, 12.4, 17.8), (29.6, 9.6, 37.6, 17.8))
HORSE_S = 1.9  # the bronze horses' size (bo_ranch.horse)
PS_HORSES = ((7.2, 21.0), (14.8, 21.0), (27.2, 21.0), (34.8, 21.0))


def _stone_pine(b, x, y, z, h, rng, name):
    """A stone pine (the pine of Poseidon's games): a bare trunk of red-brown bark leaning and bending up, two limbs
    out near its top, the crown a broad flat umbrella of dark needles in a few domed masses."""
    lean = rng.uniform(0, 2 * math.pi)
    ox, oy = 0.35 * math.cos(lean), 0.35 * math.sin(lean)
    top = (x + ox, y + oy, z + h - 0.55)
    R = min(0.36 * h, 2.0)
    b.prop(name + " crown", t(top[0] - R - 0.1), t(top[1] - R - 0.1), t(top[2] - 0.35), t(top[0] + R + 0.1), t(top[1] + R + 0.1),
           t(z + h + 0.25))
    b.prop(name + " trunk", t(min(x, top[0]) - 0.2), t(min(y, top[1]) - 0.2), t(z), t(max(x, top[0]) + 0.2), t(max(y, top[1]) + 0.2),
           t(top[2] - 0.35))
    b.tube_path(_T([(x, y, z - 0.02), (x + 0.15 * ox, y + 0.15 * oy, z + 0.4 * h), (x + 0.7 * ox, y + 0.7 * oy, z + 0.7 * h),
                    (top[0], top[1], top[2] - 0.3)]), t(0.11 * h / 4), "bark", sides=8 if b.detail else 4, stage=0.9, tint=0.55)
    if b.detail:
        for k in range(3):  # the limbs up into the crown
            a = lean + 2.1 * k
            b.tube_path(_T([(top[0], top[1], top[2] - 0.45), (top[0] + 0.55 * R * math.cos(a), top[1] + 0.55 * R * math.sin(a), top[2] + 0.05)]),
                        t(0.05), "bark", sides=5, stage=0.9, tint=0.5)
    n = 6
    for k in range(n):  # the umbrella: a ring of flat domes round a middle one
        if k == 0:
            cx, cy, r, hh = top[0], top[1], 0.55 * R, 0.34 * R
        else:
            a = lean + 2 * math.pi * k / (n - 1)
            cx, cy, r, hh = top[0] + 0.5 * R * math.cos(a), top[1] + 0.5 * R * math.sin(a), 0.5 * R, 0.26 * R
        ph = rng.uniform(0, 6.3)
        K.blob(b, (cx, cy, top[2] + 0.15), (1, 0, 0), (0, 1, 0), (0, 0, 1),
               lambda u, v, w, r=r, hh=hh, ph=ph: (1.0 + 0.06 * math.sin(5 * u + ph) * math.cos(4 * v)) /
               math.sqrt((u * u + v * v) / (r * r) + (w * w) / (hh * hh) + 1e-9) * (1.0 if w >= 0 else 0.7),
               "leaves", rings=8 if b.detail else 4, segs=12 if b.detail else 7, stage=0.95, tint=rng.uniform(0.12, 0.3))


@D.finishing
def trident_relief(b, c):
    """Poseidon's trident upright in gilt on the pediment, two gilt dolphins leaping toward it."""
    import bo_baths as BA
    x, y, z = c
    b.prop("pediment trident", t(x - 0.75), t(y), t(z - 0.5), t(x + 0.75), t(y + 0.16), t(z + 0.5))
    yy = y + 0.05
    b.tube_path(_T([(x, yy, z - 0.45), (x, yy, z + 0.2)]), t(0.02), "gilt_bronze", sides=5 if b.detail else 3, stage=0.9, tint=0.55)
    for k in (-1, 0, 1):
        b.tube_path(_T([(x + 0.1 * k, yy, z + 0.12 + (0.0 if k == 0 else 0.03)), (x + 0.11 * k, yy, z + 0.42)]), t(0.016), "gilt_bronze",
                    sides=4 if b.detail else 3, stage=0.9, tint=0.6)
    b.tube_path(_T([(x - 0.11, yy, z + 0.14), (x + 0.11, yy, z + 0.14)]), t(0.016), "gilt_bronze", sides=4 if b.detail else 3, stage=0.9,
                tint=0.6)
    if b.detail:
        for e in (-1, 1):
            BA.dolphin(b, (x + 0.7 * e, yy + 0.02, z - 0.3), (x + 0.45 * e, yy + 0.02, z + 0.25), (x + 0.18 * e, yy + 0.02, z - 0.1), sc=0.3,
                       part="gilt_bronze", prop=False)


@makes("food")
def sea_offering(b, rng, x0, y0, x1, y1, top):
    """Poseidon's: a great tuna laid along the altar's top on a bed of sea-weed (grass), a conch shell beside it."""
    import bo_fishery as FI
    py = (y0 + y1) / 2
    b.prop("altar tuna", t(x0 + 0.2), t(py - 0.3), t(top), t(x0 + 1.75), t(py + 0.3), t(top + 0.3))
    FI.real_fish(b, x0 + 0.95, py, top + 0.12, 1.4, rng, pose="lie", yaw=0.0)
    cx = x1 - 0.55
    b.prop("altar conch", t(cx - 0.3), t(py - 0.2), t(top), t(cx + 0.3), t(py + 0.2), t(top + 0.22))
    A.conch(b, (cx - 0.26, py, top + 0.1), (1.0, 0.0, 0.0), 0.5, rng=rng)


def _rect_pool(b, name, rect, z0, rim, lip=None):
    """A long basin of marble on a floor at z0: its walls 0.22 m thick to `rim`, its front (south) wall cut down to
    `lip` (the water brims over it), a floor of blue-grey stone; the water's face 3 cm under the rim (at the lip
    over the front wall). A solid. Returns the water's height."""
    import bo_laboratory as LA
    x0, y0, x1, y1 = rect
    w = 0.22
    lip = rim if lip is None else lip
    b.solid(name, t(x0), t(y0), t(z0), t(x1), t(y1), t(rim))
    for k, (ax, ay, aw, ad, top) in enumerate(((x0, y0, x1 - x0, w, rim), (x0, y0 + w, w, y1 - y0 - w, rim), (x1 - w, y0 + w, w, y1 - y0 - w, rim),
                                               (x0 + w, y1 - w, x1 - x0 - 2 * w, w, lip))):
        b.cbox(t(ax), t(ay), t(z0), t(aw), t(ad), t(top - z0), t(0.015), "marble", stage=0.45, tint=0.62)
    b.box(t(x0 + w), t(y0 + w), t(z0), t(x1 - x0 - 2 * w), t(y1 - y0 - 2 * w), t(0.04), "stone_cool", stage=0.46, tint=0.4)
    wz = lip + 0.02
    LA._sheet(b, x0 + w, y0 + w, x1 - w, y1 + 0.03, wz, (((x0 + x1) / 2, y0 + 0.6), 1, 0.0, 0.0))
    return wz


@makes("water")
def poseidon_waters(b, rng):
    """The water's way down: a bronze dolphin on the upper terrace's face, diving, spouting into the channel on the
    middle terrace; the channel brimming over its lip at the terrace's face in nine streams falling into the great
    basin of the forecourt (a black-marble rim with a turquoise band)."""
    import bo_baths as BA
    import bo_laboratory as LA
    cx, cy, r = PS_POOL
    rim = PAVE + 0.55
    A.basin(b, "great basin", cx, cy, r, PAVE, rim, wall=0.16, part="marble", tint=0.6)
    wz0 = rim - 0.1
    A.pool_face(b, cx, cy, r - 0.16, wz0, n=40 if b.detail else 12, ripples=(9, r - 1.0, 0.0))
    x0, y0, x1, y1 = PS_CHANNEL
    wz1 = _rect_pool(b, "channel", PS_CHANNEL, PS_Z1, PS_Z1 + 0.45, lip=PS_Z1 + 0.3)
    # The spouting dolphin: diving down the upper terrace's face on a bronze bracket.
    yf = PS_L2[3]
    m = b.mark()
    b.box(t(cx - 0.12), t(yf), t(PS_Z2 - 0.75), t(0.24), t(0.2), t(0.4), "bronze", stage=0.6, tint=0.35)
    mouth, tg = BA.dolphin(b, (cx, yf + 0.2, PS_Z2 - 0.45), (cx, yf + 0.75, PS_Z2 - 0.95), (cx, yf + 0.55, PS_Z2 - 1.55), sc=1.1,
                           part="bronze", prop=False)
    b.solid_since("spout dolphin", m)
    if b.detail:
        LA._pour(b, mouth, tuple(0.6 * v for v in tg), wz1, 0.045, spray=12)
    _curtain(b, x0 + 0.3, x1 - 0.3, (y1 + 0.03, wz1 - 0.005), 1.5, wz0)  # far off too: the fall is the sanctuary's face


def _curtain(b, xa, xb, start, v, z_end):
    """A sheet of water falling over a lip from xa to xb (m): it leaves the lip at `start` (y, z) at v m/s south and
    falls free (bo_fountain.flight) to z_end, one band of faces from side to side, running as a stream (FLOW);
    spray all along where it falls in."""
    import bo_fountain as F
    xm = (xa + xb) / 2
    pts, times, speeds, T = F.flight((xm, start[0], start[1]), (0.0, v, 0.0), z_end, 10 if b.detail else 4)
    faces = []
    for k in range(len(pts) - 1):
        p, q = pts[k], pts[k + 1]
        faces += b.poly(_T([(xa, p[1], p[2]), (xb, p[1], p[2]), (xb, q[1], q[2]), (xa, q[1], q[2])]), "water", stage=0.99)
    b.two_sided.update(faces)
    base = F._along_time(pts, times)
    b.water(faces, along=lambda x, y, z: base(t(xm), y, z), total=T)
    g = random.Random(b.name + " curtain")
    for k in range(6 if b.detail else 0):
        sx = xa + (xb - xa) * (k + 0.5) / 6
        b.spray((t(sx), t(pts[-1][1]), t(z_end + 0.004)), g, n=10, size=0.014)


@makes("fire")
def poseidon_colossus(b, rng):
    """The great Poseidon in bronze on a rock in the basin: a heap of rough rocks rising out of the water to a
    round marble plinth; the god standing, bearded, his right hand raised with the gilt trident, his left arm out."""
    cx, cy = PS_GOD
    g = random.Random("poseidon rock")
    m = b.mark()
    for k in range(9 if b.detail else 4):  # the rock
        a = 2 * math.pi * k / (9 if b.detail else 4) + g.uniform(-0.2, 0.2)
        rr = 0.75 + g.uniform(-0.1, 0.15)
        K.blob(b, (cx + rr * math.cos(a), cy + rr * math.sin(a), PAVE + 0.72), (1, 0, 0), (0, 1, 0), (0, 0, 1),
               lambda u, v, w, ph=g.uniform(0, 6): 0.62 * (1.0 + 0.12 * math.sin(4 * u + ph) * math.cos(3 * w)), "stone",
               rings=5 if b.detail else 3, segs=7 if b.detail else 4, stage=0.55, tint=g.uniform(0.3, 0.5))
    K.blob(b, (cx, cy, PAVE + 0.9), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.85, "stone", rings=6 if b.detail else 3,
           segs=8 if b.detail else 4, stage=0.55, tint=0.4)
    z = PAVE + 1.45
    b.lathe(t(cx), t(cy), t(z - 0.35), [(t(0.72), 0), (t(0.75), t(0.05)), (t(0.75), t(0.3)), (t(0.68), t(0.35)), (t(0.0), t(0.35))], "marble",
            sides=24 if b.detail else 8, stage=0.6, tint=0.62)
    s = PS_H / 1.7
    SC.figure(b, cx, cy, z, PS_H, robed=False, raised=True, spear=False, tint=0.36)
    K.blob(b, (cx, cy + 0.13 * s, z + 1.52 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),  # the beard
           lambda u, v, w: 1.0 / math.sqrt((u / (0.075 * s)) ** 2 + (v / (0.05 * s)) ** 2 + (w / (0.11 * s)) ** 2), "bronze",
           rings=5 if b.detail else 3, segs=7 if b.detail else 4, stage=0.92, tint=0.32)
    hx, hy, hz = cx + 0.33 * s, cy, z + 1.84 * s
    top = hz + 1.5
    b.tube_path(_T([(hx, hy + 0.02, hz - 2.2), (hx, hy + 0.02, top)]), t(0.05), "bronze", sides=8 if b.detail else 4, stage=0.92, tint=0.42)
    for k in (-1, 0, 1):  # the trident's three prongs, gilt
        b.tube_path(_T([(hx, hy + 0.02, top - 0.05), (hx + 0.2 * k, hy + 0.02, top + 0.1), (hx + 0.21 * k, hy + 0.02, top + 0.7 + (0.1 if k == 0 else 0.0))]),
                    t(0.04), "gilt_bronze", sides=6 if b.detail else 3, stage=0.93, tint=0.55)
    b.tube_path(_T([(hx - 0.21, hy + 0.02, top + 0.1), (hx + 0.21, hy + 0.02, top + 0.1)]), t(0.04), "gilt_bronze", sides=6 if b.detail else 3,
                stage=0.93, tint=0.55)
    b.tube_path(_T([(cx - 0.2 * s, cy + 0.02 * s, z + 1.12 * s), (cx - 0.5 * s, cy + 0.12 * s, z + 1.0 * s)]), t(0.05 * s), "bronze",
                sides=8 if b.detail else 4, stage=0.92, tint=0.36)  # the left arm held out over the water
    b.solid_since("colossus", m)


def leaping_dolphins(b, rng):
    """Eight of the twelve sculptures (data/gods.json): bronze dolphins leaping out of the basin round the god, in
    a ring, every other one the other way round."""
    import bo_baths as BA
    cx, cy, r = PS_POOL
    wz = PAVE + 0.45
    R = 2.75
    for k in range(8):
        a = 2 * math.pi * (k + 0.5) / 8
        d = 0.33 * (1 if k % 2 else -1)
        p0 = (cx + R * math.cos(a - d), cy + R * math.sin(a - d), wz + 0.02)
        p1 = (cx + (R + 0.1) * math.cos(a), cy + (R + 0.1) * math.sin(a), wz + 0.95)
        p2 = (cx + R * math.cos(a + d), cy + R * math.sin(a + d), wz + 0.08)
        m = b.mark()
        BA.dolphin(b, p0, p1, p2, sc=1.7, part="bronze", prop=False)
        b.solid_since("leaping dolphin %d" % (k + 1), m)


def bronze_horses(b, rng):
    """Four of the twelve sculptures: bronze horses (bo_ranch.horse, all bronze) standing on long pedestals either
    side of the lower stairs, facing south, the horse his gift."""
    import bo_ranch as RA
    for k, (x, y) in enumerate(PS_HORSES):
        x0, y0, x1, y1, h = x - 0.6, y - 1.45, x + 0.6, y + 1.45, 1.0
        b.solid("horse pedestal %d" % (k + 1), t(x0), t(y0), t(PAVE), t(x1), t(y1), t(PAVE + h))
        b.cbox(t(x0), t(y0), t(PAVE), t(x1 - x0), t(y1 - y0), t(0.2), t(0.015), "black_marble", stage=0.5, tint=0.5)
        b.cbox(t(x0 + 0.06), t(y0 + 0.06), t(PAVE + 0.2), t(x1 - x0 - 0.12), t(y1 - y0 - 0.12), t(h - 0.32), t(0.015), "marble", stage=0.52,
               tint=0.6)
        b.cbox(t(x0 - 0.04), t(y0 - 0.04), t(PAVE + h - 0.12), t(x1 - x0 + 0.08), t(y1 - y0 + 0.08), t(0.12), t(0.015), "marble", stage=0.54,
               tint=0.66)
        if b.detail:
            D.meander(b, x0 + 0.12, y1 - 0.055, x1 - x0 - 0.24, PAVE + h - 0.3, along_x=True, outward=1, unit=0.06, part="blue_paint",
                      stage=0.56)
        m = b.mark()
        RA.horse(b, x, y, PAVE + h, ang=math.pi / 2, s=HORSE_S, coat="bronze")
        b.solid_since("bronze horse %d" % (k + 1), m)


@makes("plant", "soil")
def pine_groves(b, rng):
    """On the middle terrace either side of the channel: three stone pines in a kerbed bed of earth with grass,
    their umbrellas at three heights (3.8, 5.2 and 6.6 m), one over another."""
    z = PS_Z1
    for gi, (x0, y0, x1, y1) in enumerate(PS_PINES):
        k = 0.2
        for i, (ax, ay, w, d) in enumerate(((x0, y0, x1 - x0, k), (x0, y1 - k, x1 - x0, k), (x0, y0 + k, k, y1 - y0 - 2 * k),
                                            (x1 - k, y0 + k, k, y1 - y0 - 2 * k))):
            b.solid("pine kerb %d %d" % (gi + 1, i + 1), t(ax), t(ay), t(z - 0.17), t(ax + w), t(ay + d), t(z + 0.2), block="pines %d" % gi)
            b.cbox(t(ax), t(ay), t(z - 0.17), t(w), t(d), t(0.37), t(0.012), "marble", stage=0.4, tint=0.62)
        b.box(t(x0 + k), t(y0 + k), t(z - 0.17), t(x1 - x0 - 2 * k), t(y1 - y0 - 2 * k), t(0.25), "soil", stage=0.42, tint=0.4)
        b.solid("pine earth %d" % (gi + 1), t(x0 + k), t(y0 + k), t(z - 0.17), t(x1 - k), t(y1 - k), t(z + 0.08))
        g = random.Random("pines %d" % gi)
        for n, (fx, fy) in enumerate(((0.27, 0.3), (0.73, 0.33), (0.5, 0.75))):
            _stone_pine(b, x0 + (x1 - x0) * fx, y0 + (y1 - y0) * fy, z + 0.08, (3.8, 5.2, 6.6)[n] + g.uniform(-0.1, 0.1), g, "stone pine %d %d" % (gi + 1, n + 1))
        if b.detail:
            for n in range(160):
                gx, gy = g.uniform(x0 + 0.35, x1 - 0.35), g.uniform(y0 + 0.35, y1 - 0.35)
                for j in range(3):
                    a = g.uniform(0, 2 * math.pi)
                    b.strand((t(gx), t(gy), t(z + 0.08)), (t(gx + 0.05 * math.cos(a)), t(gy + 0.05 * math.sin(a)), t(z + 0.08 + g.uniform(0.12, 0.25))),
                             t(0.025), "grass", stage=0.95, tint=g.uniform(0.3, 0.7))


def build_poseidon(b, rng, room):
    b.wonk = 0.12
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " terraces")
    cx, cy, r = PS_POOL
    paving(b, PS_W, PS_D, rng, (), bare=(PS_L1,))
    _terrace(b, g, PS_L1, 0.0, PS_Z1, "middle terrace", bare=PS_PINES)
    _terrace(b, g, PS_L2, PS_Z1, PS_Z2, "upper terrace")
    for k, (sx0, sx1) in enumerate(PS_STAIRS1):
        _stair(b, g, sx0, sx1, PS_L1[3], PS_L1[3] + 4.0, PAVE, PS_Z1, "lower stair %d" % (k + 1))
    for k, (sx0, sx1) in enumerate(PS_STAIRS2):
        _stair(b, g, sx0, sx1, PS_L2[3], PS_L2[3] + 3.0, PS_Z1, PS_Z2, "upper stair %d" % (k + 1))
    with _level(PAVE=PS_Z1):
        stoas(b, rng, PS_STOAS)
    with _level(PAVE=PS_Z2, **HD_TEMPLE):
        krepis(b, rng)
        temple(b, rng, room, lambda bb, c: trident_relief(bb, c))
    with _level(PAVE=PS_Z2, ALTAR=PS_ALTAR):
        altar(b, rng, offering=sea_offering, ivy=False)
    poseidon_waters(b, rng)
    poseidon_colossus(b, rng)
    leaping_dolphins(b, rng)
    bronze_horses(b, rng)
    pine_groves(b, rng)
    temenos(b, rng, PS_W, PS_D, gate=(11.0, 31.0))  # a gateway before each lower stair, the basin on the axis
    tx0, ty0, tx1, ty1 = HD_TEMPLE["TEMPLE"]
    top = PS_Z2 + STEPS * STEP_H + HD_TEMPLE["WALL_H"] + 1.6
    scaffolds(b, [((tx0, ty0, tx1, ty1), top)] + [(r_, PS_Z1 + STOA_H + 1.2) for r_ in PS_STOAS] +
              [((cx - 1.6, cy - 1.6, cx + 1.6, cy + 1.6), 1.45 + PS_H * 1.15 + 1.6)],
              bases=[PS_Z2] + [PS_Z1] * len(PS_STOAS) + [0.0])


# The Sanctuary of Zeus (24 × 16 tiles, 48 × 32 m; data/gods.json: 22 sculptures, no special tiles): the god's
# mountain in four levels. The forecourt at the ground, three terraces stepping up north, each 1.5 m over the one
# below; one axis of stairs climbs them to the temple on the summit, the largest of the sanctuaries. In the
# forecourt the god enthroned (ivory and gold, a Victory on his hand, his sceptre with the eagle), either side of him
# a row of bronze statues of the god with his thunderbolt; on the summit eagles on columns at the corners, on the
# second terrace winged Victories on columns, the oracle's oak ringed with bronze tripods (west) and a grove of
# oaks (east); stoas and cypresses on the first.
ZS_W, ZS_D = 48.0, 32.0
ZS_Z1, ZS_Z2, ZS_Z3 = 1.5, 3.0, 4.5
ZS_L1 = (3.0, 0.4, 45.0, 24.0)
ZS_L2 = (8.0, 0.4, 40.0, 18.5)
ZS_L3 = (13.0, 0.4, 35.0, 13.0)
ZS_STAIRS1 = ((12.6, 17.4), (30.6, 35.4))  # the forecourt's twin stairs: from the first terrace's face (24.0) to 27.6
ZS_STAIR2 = (20.0, 28.0)  # from the second terrace's face (18.5) to 22.1
ZS_STAIR3 = (20.6, 27.4)  # from the summit's face (13.0) to 16.6
ZS_TEMPLE = dict(TEMPLE=(17.4, 0.8, 30.6, 10.4), CELLA=(19.0, 1.8, 10.0, 5.2), _COL_Y=9.0, _FRONT=9.5, COL_R=0.36, WALL_H=5.0,
                 RISE=1.2, OVER=0.5, DOOR_W=2.0, DOOR_H=3.8)
ZS_ALTAR = (22.2, 11.3, 25.8, 12.2)
ZS_GOD = (24.0, 27.8)  # the throne's pedestal's middle (28.6 until the precinct's gateway, 2026-12-10)
ZS_DIE = (2.3, 2.6, 1.2)  # its half width, half depth, height
ZS_S = 3.6  # the enthroned god's scale (standing he would be 1.7 × it, 6.1 m)
ZS_STOAS = ((3.6, 19.0, 11.8, 23.4), (36.2, 19.0, 44.4, 23.4))
ZS_EAGLES = ((14.6, 4.0), (33.4, 4.0), (14.6, 11.6), (33.4, 11.6))  # on the summit
ZS_EAGLE_COL = 3.2
ZS_NIKAI = ((10.6, 17.0), (16.4, 17.0), (31.6, 17.0), (37.4, 17.0))  # on the second terrace
ZS_NIKE_COL = 2.4
ZS_ZANES = tuple((1.8 + 1.6 * k, 25.2) for k in range(7)) + tuple((46.2 - 1.6 * k, 25.2) for k in range(7))
ZS_ZANE_H = 2.1
ZS_ORACLE = (10.5, 6.0)  # the oracle's oak, on the second terrace's west strip (x 8-13)
ZS_OAKS = ((37.5, 2.8), (37.5, 7.0), (37.5, 11.2))  # the grove on its east strip


def _bolt(b, c, a, p, L, part="gilt_bronze", tint=0.6):
    """A thunderbolt `L` long through `c` along the unit `a`, its prongs spread along `p`: a turned grip in the
    middle; at each end three zig-zag prongs, the middle one straight on, the side ones flaring."""
    sides = 6 if b.detail else 3

    def P(u, v):
        return tuple(c[i] + u * L * a[i] + v * L * p[i] for i in range(3))
    b.tube_path(_T([P(-0.16, 0.0), P(0.16, 0.0)]), t(0.045 * L), part, sides=sides + 2, stage=0.92, tint=tint)
    for e in (-1, 1):
        b.tube_path(_T([P(0.14 * e, 0.0), P(0.18 * e, 0.0)]), t(0.07 * L), part, sides=sides + 2, stage=0.92, tint=tint)
        b.tube_path(_T([P(0.17 * e, 0.0), P(0.3 * e, 0.035), P(0.38 * e, -0.03), P(0.5 * e, 0.0)]), t(0.026 * L), part, sides=sides,
                    stage=0.92, tint=tint)
        for f in (-1, 1):
            b.tube_path(_T([P(0.17 * e, 0.02 * f), P(0.27 * e, 0.12 * f), P(0.33 * e, 0.09 * f), P(0.45 * e, 0.2 * f)]), t(0.02 * L),
                        part, sides=sides, stage=0.92, tint=tint)


def _eagle(b, x, y, z, s, part="gilt_bronze", tint=0.55):
    """An eagle standing at (x, y, z) facing south, `s` its scale (1: 1.5 m across the wings): the body, the neck
    and the head with its hooked beak, the wings raised in a V, the tail fanned down behind, the legs with their
    talons."""
    fine = b.detail
    K.blob(b, (x, y, z + 0.3 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),
           lambda u, v, w: 1.0 / math.sqrt((u / (0.12 * s)) ** 2 + (v / (0.24 * s)) ** 2 + (w / (0.14 * s)) ** 2), part,
           rings=7 if fine else 3, segs=10 if fine else 5, stage=0.9, tint=tint)
    b.tube_path(_T([(x, y + 0.14 * s, z + 0.36 * s), (x, y + 0.21 * s, z + 0.5 * s)]), t(0.06 * s), part, sides=8 if fine else 4,
                stage=0.9, tint=tint)
    K.blob(b, (x, y + 0.23 * s, z + 0.53 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),
           lambda u, v, w: 1.0 / math.sqrt((u / (0.06 * s)) ** 2 + (v / (0.08 * s)) ** 2 + (w / (0.06 * s)) ** 2), part,
           rings=5 if fine else 3, segs=8 if fine else 4, stage=0.9, tint=tint)
    b.tube_path(_T([(x, y + 0.29 * s, z + 0.54 * s), (x, y + 0.34 * s, z + 0.53 * s), (x, y + 0.36 * s, z + 0.49 * s)]), t(0.018 * s),
                part, sides=5 if fine else 3, stage=0.9, tint=tint + 0.1)  # the hooked beak
    for e in (-1, 1):
        wing = [(x + 0.06 * e * s, y + 0.06 * s, z + 0.42 * s), (x + 0.4 * e * s, y + 0.02 * s, z + 0.72 * s),
                (x + 0.76 * e * s, y - 0.04 * s, z + 0.98 * s), (x + 0.72 * e * s, y - 0.08 * s, z + 0.8 * s),
                (x + 0.66 * e * s, y - 0.1 * s, z + 0.66 * s), (x + 0.56 * e * s, y - 0.12 * s, z + 0.56 * s),
                (x + 0.44 * e * s, y - 0.12 * s, z + 0.46 * s), (x + 0.28 * e * s, y - 0.1 * s, z + 0.36 * s),
                (x + 0.1 * e * s, y - 0.06 * s, z + 0.3 * s)]
        if not fine:
            wing = wing[:3] + wing[5::2]
        K.plate(b, wing, (0.0, 1.0, 0.2), 0.035 * s, part, stage=0.9, tint=tint)
        b.tube_path(_T([(x + 0.06 * e * s, y + 0.04 * s, z + 0.2 * s), (x + 0.07 * e * s, y + 0.06 * s, z + 0.01)]), t(0.025 * s), part,
                    sides=5 if fine else 3, stage=0.9, tint=tint)  # the leg
        if fine:
            for f in (-1, 0, 1):  # the talons
                b.tube_path(_T([(x + 0.07 * e * s, y + 0.06 * s, z + 0.02), (x + (0.07 * e + 0.03 * f) * s, y + 0.12 * s, z + 0.01)]),
                            t(0.012 * s), part, sides=4, stage=0.9, tint=tint)
    K.plate(b, [(x - 0.07 * s, y - 0.2 * s, z + 0.26 * s), (x + 0.07 * s, y - 0.2 * s, z + 0.26 * s), (x + 0.15 * s, y - 0.48 * s, z + 0.12 * s),
                (x, y - 0.5 * s, z + 0.1 * s), (x - 0.15 * s, y - 0.48 * s, z + 0.12 * s)], (0.0, 0.45, 1.0), 0.03 * s, part, stage=0.9,
            tint=tint)  # the tail


@D.finishing
def bolt_relief(b, c):
    """Zeus's thunderbolt across the pediment in gilt, an eagle either side of it."""
    x, y, z = c
    b.prop("pediment thunderbolt", t(x - 1.18), t(y), t(z - 0.48), t(x + 1.18), t(y + 0.24), t(z + 0.5))
    _bolt(b, (x, y + 0.1, z + 0.02), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), 2.3)
    if b.detail:
        for e in (-1, 1):
            b.prop("pediment eagle %d" % (e + 2), t(min(x + 1.2 * e, x + 2.02 * e)), t(y), t(z - 0.48), t(max(x + 1.2 * e, x + 2.02 * e)),
                   t(y + 0.24), t(z + 0.06))
            _eagle(b, x + 1.6 * e, y + 0.06, z - 0.46, 0.5)


@makes("fire")
def zeus_offering(b, rng, x0, y0, x1, y1, top):
    """Zeus's: a fire burning on the altar over a heap of ash (his altar at the ancient sanctuaries was a hill of the
    sacrifices' ash), a gilt libation bowl by it."""
    cx, cy = (x0 + x1) / 2 - 0.3, (y0 + y1) / 2
    b.prop("altar fire", t(cx - 0.55), t(cy - 0.32), t(top), t(cx + 0.55), t(cy + 0.32), t(top + 0.62))
    b.lathe(t(cx), t(cy), t(top), [(t(0.5), 0), (t(0.36), t(0.08)), (t(0.15), t(0.16)), (t(0.0), t(0.18))], "embers",
            sides=18 if b.detail else 6, stage=0.95, tint=0.55, shape=lambda a: 1.0 - 0.35 * abs(math.sin(a)))
    _fire(b, cx, cy, top + 0.12, 0.26, 0.12, (0.25, 0.48), 9, "zeus altar")
    px = x1 - 0.42
    b.prop("altar phiale", t(px - 0.2), t(cy - 0.2), t(top), t(px + 0.2), t(cy + 0.2), t(top + 0.07))
    b.lathe(t(px), t(cy), t(top), [(t(0.0), 0), (t(0.08), t(0.005)), (t(0.17), t(0.05)), (t(0.15), t(0.055)), (t(0.0), t(0.02))],
            "gilt_bronze", sides=16 if b.detail else 6, stage=0.95, tint=0.6)


def _enthroned(b, cx, cy, z, s):
    """The god seated facing south, `s` his scale: the throne of black marble with gilt legs, arms and the crest of
    its back, a gilt footstool; his flesh of ivory-white marble, the cloak of gold over his lap and his legs and
    over the left shoulder; the hair, the beard and the olive wreath gilt; the right forearm held out with a gilt
    Victory standing on the palm, the left hand raised on his sceptre with the eagle on its top. Returns nothing:
    the caller makes it one solid."""
    import bo_corral as CO
    fine = b.detail
    flesh, gold, ivory_t = "marble", "gilt_bronze", 0.78
    tx0, tx1, ty0, ty1 = cx - 0.36 * s, cx + 0.36 * s, cy - 0.34 * s, cy + 0.2 * s
    seat = z + 0.44 * s
    # The throne: a body of black marble, the seat's slab gilt, four gilt legs on lion's paws, the arms, the back.
    b.cbox(t(tx0 + 0.05 * s), t(ty0 + 0.05 * s), t(z), t(tx1 - tx0 - 0.1 * s), t(ty1 - ty0 - 0.05 * s), t(seat - z - 0.05 * s),
           t(0.02), "black_marble", stage=0.6, tint=0.45)
    b.cbox(t(tx0), t(ty0), t(seat - 0.05 * s), t(tx1 - tx0), t(ty1 - ty0), t(0.05 * s), t(0.015), gold, stage=0.62, tint=0.55)
    for lx in (tx0 + 0.05 * s, tx1 - 0.05 * s):
        for ly in (ty0 + 0.05 * s, ty1 - 0.03 * s):
            b.lathe(t(lx), t(ly), t(z), [(t(0.07 * s), 0), (t(0.08 * s), t(0.04 * s)), (t(0.045 * s), t(0.1 * s)), (t(0.05 * s), t(0.3 * s)),
                                       (t(0.06 * s), t(0.36 * s)), (t(0.045 * s), t(0.39 * s)), (t(0.0), t(0.39 * s))], gold,
                    sides=12 if fine else 5, stage=0.62, tint=0.55)
        b.cbox(t(lx - 0.05 * s), t(ty0 + 0.05 * s), t(seat + 0.2 * s), t(0.1 * s), t(ty1 - ty0 - 0.03 * s), t(0.05 * s), t(0.015), gold,
               stage=0.63, tint=0.55)  # the arm
        b.cbox(t(lx - 0.04 * s), t(ty0 + 0.08 * s), t(seat), t(0.08 * s), t(ty1 - ty0 - 0.18 * s), t(0.2 * s), t(0.015), "black_marble",
               stage=0.63, tint=0.45)  # the arm's side panel
        b.lathe(t(lx), t(ty1 - 0.03 * s), t(seat), [(t(0.04 * s), 0), (t(0.035 * s), t(0.15 * s)), (t(0.055 * s), t(0.22 * s)),
                                                   (t(0.04 * s), t(0.3 * s)), (t(0.0), t(0.31 * s))], gold, sides=10 if fine else 4,
                stage=0.63, tint=0.6)  # the arm's front post with its knob
    back_top = seat + 0.8 * s
    b.cbox(t(tx0 + 0.03 * s), t(ty0), t(seat), t(tx1 - tx0 - 0.06 * s), t(0.1 * s), t(back_top - seat), t(0.02), "black_marble",
           stage=0.64, tint=0.42)
    b.cbox(t(tx0), t(ty0 - 0.01 * s), t(back_top), t(tx1 - tx0), t(0.12 * s), t(0.05 * s), t(0.015), gold, stage=0.65, tint=0.55)
    for e in (-1, 0, 1):  # the crest: gilt palmettes on the back's top
        px = cx + 0.28 * e * s
        b.lathe(t(px), t(ty0 + 0.05 * s), t(back_top + 0.05 * s), [(t(0.06 * s), 0), (t(0.08 * s), t(0.08 * s)), (t(0.03 * s), t(0.16 * s)),
                (t(0.0), t(0.2 * s if e == 0 else 0.15 * s))], gold, sides=10 if fine else 4, stage=0.66, tint=0.6)
    if fine:
        D.meander(b, tx0 + 0.08 * s, ty1 - 0.0 + 0.005, tx1 - tx0 - 0.16 * s, seat - 0.2 * s, along_x=True, outward=1, unit=0.07,
                  part="red_paint", stage=0.64)
    fy0, fy1 = cy + 0.28 * s, cy + 0.62 * s  # the footstool
    b.cbox(t(cx - 0.32 * s), t(fy0), t(z), t(0.64 * s), t(fy1 - fy0), t(0.07 * s), t(0.015), gold, stage=0.62, tint=0.52)
    fz = z + 0.07 * s
    # The god: the torso up a spine from the lap, as bo_sculptor.figure's.
    hy = cy - 0.14 * s
    lap = seat + 0.06 * s
    W = ((0.0, 0.17), (0.3, 0.14), (0.55, 0.165), (0.8, 0.2), (1.0, 0.07))
    Dp = ((0.0, 0.11), (0.3, 0.09), (0.55, 0.115), (0.8, 0.095), (1.0, 0.055))

    def table(tab, f):
        for (f0, v0), (f1, v1) in zip(tab, tab[1:]):
            if f <= f1:
                return v0 + (v1 - v0) * (f - f0) / (f1 - f0)
        return tab[-1][1]
    n = 10 if fine else 5
    K.loft(b, [(cx, hy, lap - 0.04 * s + 0.7 * s * k / (n - 1)) for k in range(n)], (1.0, 0.0, 0.0), lambda f: table(W, f) * s,
           lambda f: table(Dp, f) * s, lambda f: -0.012 * s * math.sin(math.pi * f), flesh, sides=14 if fine else 6, stage=0.9,
           tint=ivory_t)
    sh_z = lap + 0.6 * s
    CO.limb(b, [(cx, hy, sh_z), (cx, hy + 0.01 * s, sh_z + 0.11 * s)], [0.055 * s, 0.05 * s], flesh, tint=ivory_t, fine=fine)
    head = (cx, hy + 0.015 * s, sh_z + 0.2 * s)
    K.blob(b, head, (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.095 * s / math.sqrt(u * u + (v / 1.2) ** 2 + (w / 1.05) ** 2), flesh,
           rings=8 if fine else 4, segs=10 if fine else 5, tint=ivory_t)
    K.blob(b, (head[0], head[1] - 0.012 * s, head[2] + 0.03 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),  # the hair, gilt, to the nape
           lambda u, v, w: 0.104 * s / math.sqrt(u * u + v * v + w * w) * (1.0 if v > -0.25 else 0.6), gold,
           rings=6 if fine else 3, segs=10 if fine else 5, tint=0.5)
    K.blob(b, (head[0], head[1] + 0.07 * s, head[2] - 0.1 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),  # the beard, gilt
           lambda u, v, w: 1.0 / math.sqrt((u / (0.08 * s)) ** 2 + (v / (0.055 * s)) ** 2 + (w / (0.12 * s)) ** 2), gold,
           rings=6 if fine else 3, segs=8 if fine else 4, tint=0.5)
    ring = [(head[0] + 0.105 * s * math.cos(a), head[1] + 0.105 * s * math.sin(a) - 0.01 * s, head[2] + 0.05 * s + 0.012 * s * math.sin(a))
            for a in [2 * math.pi * k / 16 for k in range(17)]]
    b.tube_path(_T(ring), t(0.014 * s), gold, sides=6 if fine else 3, stage=0.93, tint=0.65)  # the wreath
    # The cloak of gold: round the hips, over the lap and the thighs to the knees, falling to the footstool; a
    # fold from the right hip across the chest's foot and up over the left shoulder.
    kn = cy + 0.3 * s
    K.loft(b, [(cx, hy - 0.04 * s, lap + 0.02 * s), (cx, (hy + kn) / 2, lap + 0.03 * s), (cx, kn, lap + 0.0 * s)], (1.0, 0.0, 0.0),
           lambda f: (0.25 - 0.02 * f) * s, lambda f: (0.12 - 0.03 * f) * s, lambda f: 0.0, gold, sides=12 if fine else 6, stage=0.9,
           tint=0.55)
    K.loft(b, [(cx, kn - 0.02 * s, fz), (cx, kn - 0.01 * s, (fz + lap) / 2), (cx, kn - 0.04 * s, lap + 0.04 * s)], (1.0, 0.0, 0.0),
           lambda f: (0.27 - 0.03 * f) * s, lambda f: (0.11 - 0.02 * f) * s, lambda f: 0.0, gold, sides=12 if fine else 6, stage=0.9,
           tint=0.52)  # the cloak falling from the knees
    b.tube_path(_T([(cx + 0.16 * s, hy + 0.1 * s, lap + 0.08 * s), (cx, hy + 0.12 * s, lap + 0.2 * s), (cx - 0.14 * s, hy + 0.08 * s, lap + 0.46 * s),
                    (cx - 0.2 * s, hy, sh_z + 0.03 * s), (cx - 0.18 * s, hy - 0.1 * s, lap + 0.3 * s)]), t(0.055 * s), gold,
                sides=8 if fine else 4, stage=0.91, tint=0.55)
    for e in (-1, 1):  # the feet out of the cloak's hem on the footstool
        K.blob(b, (cx + 0.1 * e * s, kn + 0.12 * s, fz + 0.03 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda u, v, w: 0.1 * s / math.sqrt((u / 0.4) ** 2 + (v / 0.3) ** 2 + w * w), flesh, rings=4 if fine else 3,
               segs=6 if fine else 4, tint=ivory_t)
    # The arms: the right held out, a Victory on its palm; the left raised on the sceptre.
    sh_r, el_r, wr_r = (cx + 0.19 * s, hy, sh_z), (cx + 0.27 * s, hy + 0.06 * s, lap + 0.32 * s), (cx + 0.28 * s, hy + 0.36 * s, lap + 0.36 * s)
    CO.limb(b, [sh_r, el_r, wr_r], [0.062 * s, 0.047 * s, 0.035 * s], flesh, tint=ivory_t, fine=fine)
    K.blob(b, (wr_r[0], wr_r[1] + 0.05 * s, wr_r[2] - 0.005 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),
           lambda u, v, w: 1.0 / math.sqrt((u / (0.045 * s)) ** 2 + (v / (0.06 * s)) ** 2 + (w / (0.02 * s)) ** 2), flesh,
           rings=4 if fine else 3, segs=6 if fine else 4, tint=ivory_t)  # the palm turned up
    _nike(b, wr_r[0], wr_r[1] + 0.05 * s, wr_r[2] + 0.015 * s, 0.4 * s)
    sh_l, el_l, wr_l = (cx - 0.19 * s, hy, sh_z), (cx - 0.35 * s, hy + 0.07 * s, lap + 0.48 * s), (cx - 0.42 * s, hy + 0.17 * s, lap + 0.72 * s)
    CO.limb(b, [sh_l, el_l, wr_l], [0.062 * s, 0.047 * s, 0.035 * s], flesh, tint=ivory_t, fine=fine)
    top = lap + 1.22 * s
    b.tube_path(_T([(wr_l[0], wr_l[1], z), (wr_l[0], wr_l[1], top)]), t(0.022 * s), gold, sides=8 if fine else 4, stage=0.92, tint=0.5)
    K.blob(b, (wr_l[0], wr_l[1], wr_l[2]), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.045 * s, flesh, rings=4 if fine else 3,
           segs=6 if fine else 4, tint=ivory_t)  # the fist round it
    _eagle(b, wr_l[0], wr_l[1], top, 0.16 * s)


def _nike(b, x, y, z, h, part="gilt_bronze", tint=0.55):
    """A winged Victory standing facing south, `h` tall: a robed figure (bo_sculptor.figure), her right hand raised
    with a wreath, the wings spread up and back from her shoulders."""
    s = h / 1.7
    SC.figure(b, x, y, z, h, part=part, robed=True, raised=True, spear=False, tint=tint)
    for e in (-1, 1):
        wing = [(x + 0.08 * e * s, y - 0.07 * s, z + 1.42 * s), (x + 0.3 * e * s, y - 0.16 * s, z + 1.75 * s),
                (x + 0.5 * e * s, y - 0.26 * s, z + 2.1 * s), (x + 0.52 * e * s, y - 0.25 * s, z + 1.8 * s),
                (x + 0.44 * e * s, y - 0.22 * s, z + 1.45 * s), (x + 0.3 * e * s, y - 0.16 * s, z + 1.12 * s),
                (x + 0.14 * e * s, y - 0.1 * s, z + 1.1 * s)]
        K.plate(b, wing if b.detail else wing[::2], (0.0, 1.0, 0.25), 0.03 * s, part, stage=0.92, tint=tint)
    if b.detail:
        MO.wreath(b, (x + 0.33 * s, y + 0.02, z + 1.96 * s), (0, 1), 0.1 * s, part=part, leaves=10)


def zeus_colossus(b, rng):
    """The great Zeus enthroned in the forecourt on the axis, on a broad pedestal of blue-grey stone with marble
    mouldings and a gilt wreath on its face, his back to the stairs."""
    cx, cy = ZS_GOD
    dw, dd, dh = ZS_DIE
    x0, y0, x1, y1 = cx - dw, cy - dd, cx + dw, cy + dd
    b.solid("colossus pedestal", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(PAVE + dh))
    b.cbox(t(x0), t(y0), t(PAVE), t(x1 - x0), t(y1 - y0), t(0.2), t(0.015), "black_marble", stage=0.5, tint=0.5)
    b.cbox(t(x0 + 0.08), t(y0 + 0.08), t(PAVE + 0.2), t(x1 - x0 - 0.16), t(y1 - y0 - 0.16), t(dh - 0.36), t(0.015), "stone_cool", stage=0.52,
           tint=0.55)
    b.cbox(t(x0 - 0.05), t(y0 - 0.05), t(PAVE + dh - 0.16), t(x1 - x0 + 0.1), t(y1 - y0 + 0.1), t(0.16), t(0.015), "marble", stage=0.54,
           tint=0.66)
    if b.detail:
        D.meander(b, x0 + 0.15, y1 - 0.08 + 0.005, x1 - x0 - 0.3, PAVE + dh - 0.36, along_x=True, outward=1, unit=0.08, part="red_paint",
                  stage=0.56)
        MO.wreath(b, (cx, y1 - 0.08, PAVE + dh * 0.45), (0, 1), 0.28, part="gilt_bronze", leaves=18)
    m = b.mark()
    _enthroned(b, cx, cy - 0.35, PAVE + dh, ZS_S)
    b.solid_since("colossus", m)


def eagle_columns(b, rng):
    """Four of the 22 sculptures (data/gods.json): gilt eagles with their wings raised, each on an Ionic column on a
    die, at the summit's corners round the temple."""
    for k, (x, y) in enumerate(ZS_EAGLES):
        z = MO.die(b, x, y, ZS_Z3, 0.5, 0.7, meander=False)
        P.ionic(b, x, y, z, ZS_EAGLE_COL, 0.24, rng, group="eagle column %d" % (k + 1))
        b.solid("eagle abacus %d" % (k + 1), t(x - 0.4), t(y - 0.4), t(z + ZS_EAGLE_COL), t(x + 0.4), t(y + 0.4), t(z + ZS_EAGLE_COL + 0.12))
        b.cbox(t(x - 0.4), t(y - 0.4), t(z + ZS_EAGLE_COL), t(0.8), t(0.8), t(0.12), t(0.01), "marble", stage=0.6, tint=0.62)
        m = b.mark()
        _eagle(b, x, y + 0.08, z + ZS_EAGLE_COL + 0.12, 1.0)
        b.solid_since("eagle %d" % (k + 1), m)


def victories(b, rng):
    """Four of the 22 sculptures: gilt winged Victories, each on an Ionic column on a die, on the second terrace
    either side of the summit's stairs, holding up their wreaths."""
    for k, (x, y) in enumerate(ZS_NIKAI):
        z = MO.die(b, x, y, ZS_Z2, 0.45, 0.6, meander=False)
        P.ionic(b, x, y, z, ZS_NIKE_COL, 0.22, rng, group="victory column %d" % (k + 1))
        b.solid("victory abacus %d" % (k + 1), t(x - 0.36), t(y - 0.36), t(z + ZS_NIKE_COL), t(x + 0.36), t(y + 0.36),
                t(z + ZS_NIKE_COL + 0.1))
        b.cbox(t(x - 0.36), t(y - 0.36), t(z + ZS_NIKE_COL), t(0.72), t(0.72), t(0.1), t(0.01), "marble", stage=0.6, tint=0.62)
        m = b.mark()
        _nike(b, x, y, z + ZS_NIKE_COL + 0.1, 1.8)
        b.solid_since("victory %d" % (k + 1), m)


def bronze_zeuses(b, rng):
    """Fourteen of the 22 sculptures: a row of bronze statues of the god on dies along the first terrace's face
    either side of the twin stairs, each striding with the gilt thunderbolt raised in his right hand, bearded."""
    for k, (x, y) in enumerate(ZS_ZANES):
        z = MO.die(b, x, y, PAVE, 0.36, 0.9)
        s = ZS_ZANE_H / 1.7
        m = b.mark()
        SC.figure(b, x, y, z, ZS_ZANE_H, robed=False, raised=True, spear=False, tint=0.34 + 0.02 * (k % 3))
        K.blob(b, (x, y + 0.13 * s, z + 1.52 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),  # the beard
               lambda u, v, w: 1.0 / math.sqrt((u / (0.075 * s)) ** 2 + (v / (0.05 * s)) ** 2 + (w / (0.11 * s)) ** 2), "bronze",
               rings=5 if b.detail else 3, segs=7 if b.detail else 4, stage=0.92, tint=0.3)
        _bolt(b, (x + 0.33 * s, y, z + 1.86 * s), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), 0.75)
        b.solid_since("bronze zeus %d" % (k + 1), m)


def _oak(b, x, y, z, h, R, name, foot=0.0):
    """An oak: a stout trunk of grey bark flaring at its foot, limbs out from its top into the crown, the crown broad
    and rounded in lobes of dark leaves; the same lobes far off (their outline). `foot`: how far up its trunk's
    collision starts (over its bed's kerb)."""
    g = random.Random(name)
    cb, ct = z + 0.56 * h - 0.45 * R, z + 0.82 * h + 0.45 * R
    b.prop(name + " crown", t(x - 1.12 * R), t(y - 1.12 * R), t(cb), t(x + 1.12 * R), t(y + 1.12 * R), t(ct))
    b.prop(name + " trunk", t(x - 0.45), t(y - 0.45), t(z + foot), t(x + 0.45), t(y + 0.45), t(cb))
    tr = 0.055 * h
    b.lathe(t(x), t(y), t(max(z - 0.02, 0.0)), [(t(tr * 1.6), 0), (t(tr * 1.1), t(0.3)), (t(tr), t(cb - z - 0.6)), (t(tr * 0.9), t(cb - z + 0.4)),
            (t(0.0), t(cb - z + 0.5))], "bark", sides=12 if b.detail else 5, stage=0.9, tint=0.4,
            shape=(lambda a: 1.0 + 0.1 * math.sin(5 * a)) if b.detail else None)
    if b.detail:
        for k in range(5):  # the limbs up into the crown
            a = 2 * math.pi * k / 5 + g.uniform(-0.3, 0.3)
            b.tube_path(_T([(x, y, cb + 0.1), (x + 0.3 * R * math.cos(a), y + 0.3 * R * math.sin(a), cb + 0.6),
                            (x + 0.55 * R * math.cos(a), y + 0.55 * R * math.sin(a), cb + 1.2)]), t(tr * 0.45), "bark", sides=6, stage=0.9,
                        tint=0.38)
    lobes = [(0.0, 0.0, 0.68, 0.6)] + [(0.55 * math.cos(a), 0.55 * math.sin(a), 0.58, 0.5) for a in
                                       [2 * math.pi * k / 6 + g.uniform(-0.2, 0.2) for k in range(6)]] + \
            [(0.3 * math.cos(a), 0.3 * math.sin(a), 0.82, 0.4) for a in [2 * math.pi * k / 3 + 0.5 for k in range(3)]]
    for lx, ly, lz, r in lobes:
        ph = g.uniform(0, 6.3)
        K.blob(b, (x + lx * R, y + ly * R, z + lz * h), (1, 0, 0), (0, 1, 0), (0, 0, 1),
               lambda u, v, w, rr=r * R, ph=ph: rr * (1.0 + 0.08 * math.sin(5 * u / rr + ph) * math.cos(4 * v / rr)) /
               math.sqrt(u * u + v * v + (w / 0.85) ** 2 + 1e-9), "leaves", rings=7 if b.detail else 4, segs=10 if b.detail else 6,
               stage=0.95, tint=g.uniform(0.15, 0.3))


@makes("plant", "soil")
def _oak_bed(b, x, y, z, r, name):
    """A round bed of earth in a marble kerb for an oak."""
    b.solid(name + " kerb", t(x - r), t(y - r), t(z - 0.17), t(x + r), t(y + r), t(z + 0.22))
    b.lathe(t(x), t(y), t(z - 0.17), [(t(r), 0), (t(r), t(0.39)), (t(r - 0.16), t(0.39)), (t(r - 0.16), t(0.27)), (t(0.0), t(0.27))],
            "marble", sides=28 if b.detail else 8, stage=0.4, tint=0.62)
    b.lathe(t(x), t(y), t(z + 0.08), [(t(r - 0.16), 0), (t(r - 0.16), t(0.03)), (t(0.0), t(0.05))], "soil", sides=24 if b.detail else 8,
            stage=0.42, tint=0.4)


@makes("plant", "soil")
def oracle_oak(b, rng):
    """The oracle (data/gods.json: Zeus's benefit): the god's old oak on the second terrace in the west, whose
    rustling the priests read; six gilt bronze tripod cauldrons ringing it (bo_palace.tripod), as at the oak oracle
    of old, where one struck set the next ringing round the ring."""
    x, y = ZS_ORACLE
    _oak_bed(b, x, y, ZS_Z2, 1.15, "oracle oak bed")
    _oak(b, x, y, ZS_Z2 + 0.1, 7.6, 2.3, "oracle oak", foot=0.12)
    for k in range(6):
        a = 2 * math.pi * (k + 0.5) / 6
        m = b.mark()
        P.tripod(b, x + 1.75 * math.cos(a), y + 1.75 * math.sin(a), ZS_Z2)
        b.solid_since("oracle tripod %d" % (k + 1), m)


@makes("plant", "soil")
def oak_grove(b, rng):
    """On the second terrace in the east three oaks of the god's grove, each in its kerbed bed; cypresses in rows
    on the first terrace's strips either side."""
    for k, (x, y) in enumerate(ZS_OAKS):
        _oak_bed(b, x, y, ZS_Z2, 0.9, "grove oak bed %d" % (k + 1))
        _oak(b, x, y, ZS_Z2 + 0.1, 6.2 + 0.4 * (k % 2), 1.75, "grove oak %d" % (k + 1), foot=0.12)
    for e, cx in ((-1, 5.5), (1, 42.5)):
        for k in range(7):
            P.cypress(b, rng, cx + 0.5 * e * (k % 2), 2.2 + 2.4 * k, ZS_Z1, h=3.6 + 0.4 * ((k + (e > 0)) % 2))


def build_zeus(b, rng, room):
    b.wonk = 0.12
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " terraces")
    paving(b, ZS_W, ZS_D, rng, (), bare=(ZS_L1,))
    _terrace(b, g, ZS_L1, 0.0, ZS_Z1, "first terrace")
    _terrace(b, g, ZS_L2, ZS_Z1, ZS_Z2, "second terrace")
    _terrace(b, g, ZS_L3, ZS_Z2, ZS_Z3, "summit terrace")
    for k, (sx0, sx1) in enumerate(ZS_STAIRS1):
        _stair(b, g, sx0, sx1, ZS_L1[3], ZS_L1[3] + 3.6, PAVE, ZS_Z1, "forecourt stair %d" % (k + 1))
    _stair(b, g, ZS_STAIR2[0], ZS_STAIR2[1], ZS_L2[3], ZS_L2[3] + 3.6, ZS_Z1, ZS_Z2, "second stair")
    _stair(b, g, ZS_STAIR3[0], ZS_STAIR3[1], ZS_L3[3], ZS_L3[3] + 3.6, ZS_Z2, ZS_Z3, "summit stair")
    with _level(PAVE=ZS_Z1):
        stoas(b, rng, ZS_STOAS)
    with _level(PAVE=ZS_Z3, **ZS_TEMPLE):
        krepis(b, rng)
        temple(b, rng, room, lambda bb, c: bolt_relief(bb, c))
    with _level(PAVE=ZS_Z3, ALTAR=ZS_ALTAR):
        altar(b, rng, offering=zeus_offering, ivy=False)
    zeus_colossus(b, rng)
    eagle_columns(b, rng)
    victories(b, rng)
    bronze_zeuses(b, rng)
    oracle_oak(b, rng)
    oak_grove(b, rng)
    temenos(b, rng, ZS_W, ZS_D, gate_d=1.4)
    cx, cy = ZS_GOD
    tx0, ty0, tx1, ty1 = ZS_TEMPLE["TEMPLE"]
    top = ZS_Z3 + STEPS * STEP_H + ZS_TEMPLE["WALL_H"] + 1.8
    scaffolds(b, [((tx0, ty0, tx1, ty1), top)] + [(r_, ZS_Z1 + STOA_H + 1.2) for r_ in ZS_STOAS] +
              [((cx - 2.0, cy - 2.4, cx + 2.0, cy + 2.4), ZS_DIE[2] + 1.7 * ZS_S + 1.2)],
              bases=[ZS_Z3] + [ZS_Z1] * len(ZS_STOAS) + [0.0])


# The Citadel of Poseidon (the expansion's, Atlantean; 20 × 20 tiles, 40 × 40 m; data/gods.json: 2 sculptures, 16
# loads of orichalc): the island city of the old story in rings of land and water round one middle. The paved ground
# with fountains in its corners; an outer moat in a marble kerb with a bronze coping; the ring terrace (1.8 m) faced
# in courses of white, black and red stone; an inner moat; the island (3.6 m) walled in the same courses under an
# orichalc coping, and on it the round temple of the god under a turquoise dome. Stair bridges cross the moats from
# the south: one wide on the axis over the outer moat, two over the inner one either side of the god's sea chariot.
CT_W = 40.0
CT_C = (20.0, 20.0)  # the rings' middle
CT_Z1, CT_Z2 = 1.8, 3.6  # the ring terrace's and the island's tops
CT_W1, CT_W2 = 0.55, 1.5  # the outer and the inner moat's water
CT_ISLAND = 7.2
CT_INNER = 9.6  # the inner moat from the island to the ring terrace
CT_RING = 13.0  # the ring terrace's outer face
CT_KERB = (16.0, 16.4)  # the outer moat's kerb
CT_STAIR1 = (17.5, 22.5, 32.8, 36.6)  # x0, x1, the top's y, the foot's y
CT_STAIRS2 = ((15.0, 17.2), (22.8, 25.0))  # the inner stair bridges' x spans, from y 25.2 to 29.4
CT_TC = (20.0, 17.6)  # the temple's middle
CT_PODIUM = ((4.0, 0.2), (3.75, 0.4), (3.5, 0.6))  # radius, top over the island
CT_BASE = CT_Z2 + 0.6
CT_COLS = (3.15, 12, 0.24)  # radius, number, column radius
CT_COL_TOP = CT_BASE + 3.4
CT_ARCH = (2.85, 3.45, CT_COL_TOP, CT_COL_TOP + 0.36)
CT_DRUM = (2.2, 0.3, CT_COL_TOP + 1.6)  # radius, wall, top
CT_DOME_TOP = CT_DRUM[2] + 1.9
CT_CHARIOT = (20.0, 24.4)  # the chariot group's pedestal's middle
CT_ALTAR = (23.6, 20.6, 26.4, 21.4)
CT_NEREIDS = ((12.0, 28.0), (28.0, 28.0))  # on the ring terrace, south-west and south-east
CT_FOUNTAINS = ((4.5, 4.5), (35.5, 4.5), (4.5, 35.5), (35.5, 35.5))


def _wave_band(b, cx, cy, r, z, h, n):
    """White waves curling round a ring (bo_baths._waves about any middle)."""
    for i in range(n):
        a = 2 * math.pi * i / n
        pts = []
        for j in range(9):
            f = j / 8
            ang = a + (2 * math.pi / n) * (0.1 + 0.7 * f)
            zz = z + h * math.sin(math.pi * min(1.0, f * 1.25))
            if f > 0.8:
                zz -= h * 0.5 * (f - 0.8) / 0.2
            rr = r + 0.008
            pts.append((t(cx + rr * math.cos(ang)), t(cy + rr * math.sin(ang)), t(zz)))
        b.tube_path(pts, t(0.012), "white_paint", sides=4, stage=0.63, caps=False)


def _round_wall(b, rng, cx, cy, r, z0, z1, coping, name, stage=0.1, inner=0.0):
    """A round wall's face from z0 to z1: courses of squared blocks of white marble, black marble and red stone in
    turn (the old story's three stones), the joints offset course on course, a mortar core behind; a coping of
    `coping` metal over its top edge (`inner`: the core's inner radius, for a ring). The far view: the courses as
    three bands."""
    import bo_baths as BA
    sides = 96 if b.detail else 28
    parts = ("marble", "black_marble", "rose_stone")
    courses = max(2, round((z1 - z0 - 0.12) / 0.45))
    ch = (z1 - z0 - 0.12) / courses
    if not b.detail:
        for k in range(courses):
            OB.band(b, t(cx), t(cy), t(z0 + k * ch), [(t(r), 0), (t(r), t(ch))], parts[k % 3], sides=sides, stage=stage + 0.05 * k,
                    tint=0.55)
    else:
        hh = z1 - z0 - 0.12
        OB.band(b, t(cx), t(cy), t(z0), [(t(r - 0.24), 0), (t(r - 0.24), t(hh)), (t(inner), t(hh)), (t(inner), 0), (t(r - 0.24), 0)],
                "mortar", sides=48, stage=stage, tint=0.4)
        n = max(12, int(2 * math.pi * r / 1.15))
        for k in range(courses):
            for i in range(n):
                a0, a1 = 2 * math.pi * (i + 0.5 * (k % 2)) / n, 2 * math.pi * (i + 1 + 0.5 * (k % 2)) / n
                gap = 0.006 / r
                BA._sector(b, cx, cy, r - 0.25, r, a0 + gap, a1 - gap, z0 + k * ch + 0.003, z0 + (k + 1) * ch - 0.003, parts[k % 3],
                           stage + 0.05 * k, rng.uniform(0.4, 0.68))
    OB.band(b, t(cx), t(cy), t(z1 - 0.12), [(t(r - 0.32), 0), (t(r + 0.05), 0), (t(r + 0.07), t(0.06)), (t(r + 0.05), t(0.12)),
                                            (t(r - 0.32), t(0.12)), (t(r - 0.32), 0)], coping, sides=sides, stage=stage + 0.3, tint=0.6)


def _ring_paving(b, rng, cx, cy, r0, r1, z, stage=0.35):
    """A ring's top paved with marble slabs in rings (the far view one band)."""
    import bo_baths as BA
    if not b.detail:
        OB.band(b, t(cx), t(cy), t(z - 0.06), [(t(r0), 0), (t(r1), 0), (t(r1), t(0.06)), (t(r0), t(0.06)), (t(r0), 0)], "marble",
                sides=28, stage=stage, tint=0.6)
        return
    rows = max(1, round((r1 - r0) / 0.9))
    dr = (r1 - r0) / rows
    for j in range(rows):
        ra, rb = r0 + j * dr, r0 + (j + 1) * dr
        n = max(8, int(2 * math.pi * rb / 0.85))
        for i in range(n):
            a0, a1 = 2 * math.pi * (i + 0.5 * (j % 2)) / n, 2 * math.pi * (i + 1 + 0.5 * (j % 2)) / n
            gap = 0.006 / rb
            BA._sector(b, cx, cy, ra + 0.005, rb - 0.005, a0 + gap, a1 - gap, z - 0.06, z, "marble" if (i + j) % 9 else "teal_stone",
                       stage, rng.uniform(0.45, 0.72))


@makes("water")
def _water_ring(b, cx, cy, r0, r1, z):
    """A moat's still water between two circles (a pool's face about the middle)."""
    n = 72 if b.detail else 24
    faces = []
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        quad = [(t(cx + r0 * math.cos(a0)), t(cy + r0 * math.sin(a0)), t(z)), (t(cx + r1 * math.cos(a0)), t(cy + r1 * math.sin(a0)), t(z)),
                (t(cx + r1 * math.cos(a1)), t(cy + r1 * math.sin(a1)), t(z)), (t(cx + r0 * math.cos(a1)), t(cy + r0 * math.sin(a1)), t(z))]
        faces += b.poly(list(reversed(quad)), "water", stage=0.99)
    b.two_sided.update(faces)
    b.water(faces, pool=((t(cx), t(cy)), 0, 0.0, 0.0))


def citadel_rings(b, rng):
    """The rings: the outer moat in its kerb, the ring terrace, the inner moat, the island; their walls, copings,
    tops and water."""
    import bo_baths as BA
    cx, cy = CT_C
    k0, k1 = CT_KERB
    BA._ring_solids(b, "outer kerb", cx, cy, k0, k1, 0.0, CT_W1 + 0.2, n=40)
    sides = 96 if b.detail else 28
    OB.band(b, t(cx), t(cy), t(PAVE - 0.02), [(t(k0), 0), (t(k1), 0), (t(k1), t(CT_W1 + 0.1 - PAVE)), (t(k0), t(CT_W1 + 0.1 - PAVE)),
                                              (t(k0), 0)], "marble", sides=sides, stage=0.1, tint=0.62)
    OB.band(b, t(cx), t(cy), t(PAVE + 0.2), [(t(k1 + 0.004), 0), (t(k1 + 0.004), t(0.08))], "teal_stone", sides=sides, stage=0.12,
            tint=0.55)
    OB.band(b, t(cx), t(cy), t(CT_W1 + 0.08), [(t(k0 - 0.04), 0), (t(k1 + 0.05), 0), (t(k1 + 0.05), t(0.12)), (t(k0 - 0.04), t(0.12)),
                                                (t(k0 - 0.04), 0)], "bronze", sides=sides, stage=0.4, tint=0.5)  # the old story's brass
    BA._ring_solids(b, "outer moat", cx, cy, CT_RING, k0, 0.0, CT_W1, n=40)
    OB.band(b, t(cx), t(cy), t(PAVE - 0.01), [(t(CT_RING), 0), (t(k0), 0), (t(k0), t(0.02)), (t(CT_RING), t(0.02)), (t(CT_RING), 0)],
            "stone_cool", sides=sides, stage=0.08, tint=0.35)  # the moat's floor
    _water_ring(b, cx, cy, CT_RING, k0, CT_W1)
    BA._ring_solids(b, "ring terrace", cx, cy, CT_INNER, CT_RING, 0.0, CT_Z1, n=40)
    _round_wall(b, rng, cx, cy, CT_RING, 0.0, CT_Z1, "bronze", "ring terrace", inner=CT_INNER + 0.05)
    OB.band(b, t(cx), t(cy), t(CT_W2 - 0.5), [(t(CT_INNER), 0), (t(CT_INNER), t(CT_Z1 - CT_W2 + 0.5))], "stone_cool", sides=sides,
            stage=0.2, tint=0.45)  # its inner face over the inner moat
    _ring_paving(b, rng, cx, cy, CT_INNER - 0.05, CT_RING - 0.3, CT_Z1)
    BA._ring_solids(b, "inner moat", cx, cy, CT_ISLAND, CT_INNER, 0.0, CT_W2, n=40)
    OB.band(b, t(cx), t(cy), t(CT_W2 - 0.45), [(t(CT_ISLAND), 0), (t(CT_INNER), 0), (t(CT_INNER), t(0.02)), (t(CT_ISLAND), t(0.02)),
                                                (t(CT_ISLAND), 0)], "stone_cool", sides=sides, stage=0.2, tint=0.35)
    _water_ring(b, cx, cy, CT_ISLAND, CT_INNER, CT_W2)
    BA._disc_solids(b, "island", cx, cy, CT_ISLAND, 0.0, CT_Z2, n=40)
    _round_wall(b, rng, cx, cy, CT_ISLAND, 0.0, CT_Z2, "orichalc", "island", stage=0.15)
    OB.band(b, t(cx), t(cy), t(CT_Z2 - 0.08), [(t(0.0), 0), (t(2.0), 0), (t(2.0), t(0.08)), (t(0.0), t(0.08))], "marble", sides=24,
            stage=0.3, tint=0.6)  # the island's middle under the temple
    _ring_paving(b, rng, cx, cy, 2.0, CT_ISLAND - 0.3, CT_Z2)
    if b.detail:
        _wave_band(b, cx, cy, CT_ISLAND + 0.01, CT_Z2 - 0.42, 0.14, 56)  # waves under the island's coping


def _temple_dome(b, rng):
    """The round temple: three round steps, twelve Atlantean columns (none on the door's line), a ring architrave with
    a band of waves, a turquoise ring roof up to the drum of the cella, the cella's drum in courses with its orichalc
    door south, over it the dome of turquoise tiles with eight orichalc ribs, a marble lantern and the god's trident
    of orichalc on its top."""
    import bo_baths as BA
    cx, cy = CT_TC
    z = CT_Z2
    for k, (r, top) in enumerate(CT_PODIUM):
        BA._disc_solids(b, "temple podium", cx, cy, r, z, z + top, n=32)
        zz = z + (CT_PODIUM[k - 1][1] if k else 0.0)
        if not b.detail:
            b.lathe(t(cx), t(cy), t(z), [(t(r), 0), (t(r), t(top)), (t(0.0), t(top))], "marble", sides=24, stage=0.3 + 0.02 * k, tint=0.6)
            continue
        b.lathe(t(cx), t(cy), t(z), [(t(r - 0.22), 0), (t(r - 0.22), t(top - 0.004)), (t(0.0), t(top - 0.004))], "mortar", sides=48,
                stage=0.3 + 0.02 * k, tint=0.4)
        n = int(2 * math.pi * r / 0.8)
        for i in range(n):
            a0, a1 = 2 * math.pi * (i + 0.5 * (k % 2)) / n, 2 * math.pi * (i + 1 + 0.5 * (k % 2)) / n
            gap = 0.006 / r
            BA._sector(b, cx, cy, r - 0.22, r, a0 + gap, a1 - gap, zz, z + top, "marble", 0.3 + 0.02 * k, rng.uniform(0.5, 0.72))
    cr, cn, crr = CT_COLS
    for k in range(cn):
        a = 2 * math.pi * (k + 0.5) / cn
        OB.column(b, cx + cr * math.cos(a), cy + cr * math.sin(a), CT_BASE, CT_COL_TOP - CT_BASE, crr, rng)
    r0, r1, z0, z1 = CT_ARCH
    BA._ring_solids(b, "architrave", cx, cy, r0, r1, z0, z1, n=24)
    sides = 96 if b.detail else 24
    OB.band(b, t(cx), t(cy), t(z0), [(t(r0), 0), (t(r1), 0), (t(r1), t(z1 - z0)), (t(r0), t(z1 - z0)), (t(r0), 0)], "marble", sides=sides,
            stage=0.5, tint=0.62)
    if b.detail:
        OB.band(b, t(cx), t(cy), t(z0 + 0.08), [(t(r1 + 0.003), 0), (t(r1 + 0.003), t(0.16))], "blue_paint", sides=sides, stage=0.52,
                tint=0.55)
        _wave_band(b, cx, cy, r1, z0 + 0.09, 0.1, 40)
    dr, dt, dtop = CT_DRUM
    OB.band(b, t(cx), t(cy), t(z1 - 0.12), [(t(dr - 0.02), 0), (t(r0 + 0.02), 0), (t(r0 + 0.02), t(0.06)), (t(dr - 0.02), t(0.06)),
                                            (t(dr - 0.02), 0)], "dark_wood", sides=sides, stage=0.55, tint=0.45)  # the ceiling
    BA._ring_solids(b, "ceiling", cx, cy, dr, r0, z1 - 0.12, z1 - 0.06, n=24)
    BA._disc_solids(b, "cella", cx, cy, dr, CT_BASE, dtop, n=32)
    if not b.detail:
        b.lathe(t(cx), t(cy), t(CT_BASE), [(t(dr), 0), (t(dr), t(dtop - CT_BASE)), (t(0.0), t(dtop - CT_BASE))], "marble", sides=24,
                stage=0.4, tint=0.62)
    else:
        b.lathe(t(cx), t(cy), t(CT_BASE), [(t(dr - dt + 0.03), 0), (t(dr - dt + 0.03), t(dtop - CT_BASE)), (t(0.0), t(dtop - CT_BASE))],
                "mortar", sides=48, stage=0.4, tint=0.45)
        courses = 12
        ch = (dtop - CT_BASE) / courses
        n = 16
        for k in range(courses):
            for i in range(n):
                a0, a1 = 2 * math.pi * (i + 0.5 * (k % 2)) / n, 2 * math.pi * (i + 1 + 0.5 * (k % 2)) / n
                BA._sector(b, cx, cy, dr - dt, dr, a0 + 0.004, a1 - 0.004, CT_BASE + k * ch + 0.003, CT_BASE + (k + 1) * ch - 0.003,
                           "marble", 0.4 + 0.25 * k / courses, rng.uniform(0.5, 0.72))
    dw, dh = 1.3, 2.7  # the door: marble jambs and lintel, two orichalc leaves with panels, on the drum's south face
    fy = cy + dr
    for s in (-1, 1):
        b.box(t(cx + s * (dw / 2 + 0.07) - 0.07), t(fy - 0.12), t(CT_BASE), t(0.14), t(0.2), t(dh), "marble", stage=0.5, tint=0.72)
        b.box(t(cx + (s - 1) * dw / 4 + 0.006), t(fy - 0.03), t(CT_BASE + 0.03), t(dw / 2 - 0.012), t(0.08), t(dh - 0.03), "orichalc",
              stage=0.85, tint=0.5)
        if b.detail:
            for zz, hh in ((0.3, 0.9), (1.4, 0.95)):
                b.box(t(cx + (s - 1) * dw / 4 + 0.08), t(fy + 0.05), t(CT_BASE + zz), t(dw / 2 - 0.16), t(0.015), t(hh), "orichalc", stage=0.86,
                      tint=0.75)
    b.box(t(cx - dw / 2 - 0.14), t(fy - 0.12), t(CT_BASE + dh), t(dw + 0.28), t(0.2), t(0.24), "marble", stage=0.5, tint=0.72)
    OB.ring_roof(b, rng, cx, cy, r1 + 0.26, z1 + 0.12, dr + 0.25, z1 + 0.8)
    OB.band(b, t(cx), t(cy), t(dtop - 0.1), [(t(dr - 0.05), 0), (t(dr + 0.08), 0), (t(dr + 0.09), t(0.1)), (t(dr - 0.05), t(0.1)),
                                             (t(dr - 0.05), 0)], "orichalc", sides=sides, stage=0.64, tint=0.6)
    lr = 0.45
    OB.ring_roof(b, rng, cx, cy, dr + 0.2, dtop + 0.02, lr + 0.05, CT_DOME_TOP, stage=(0.86, 0.94), bow=-0.55, dome=True)
    if b.detail:
        for k in range(8):  # the dome's orichalc ribs over its tiles
            a = 2 * math.pi * (k + 0.5) / 8
            pts = []
            for j in range(13):
                f = j / 12
                r = dr + 0.2 - (dr + 0.2 - lr - 0.05) * f
                zz = dtop + 0.02 + (CT_DOME_TOP - dtop - 0.02) * f + 0.55 * math.sin(math.pi * f) + 0.1
                pts.append((cx + r * math.cos(a), cy + r * math.sin(a), zz))
            b.tube_path(_T(pts), t(0.05), "orichalc", sides=6, stage=0.95, tint=0.6)
    z_l = CT_DOME_TOP - 0.12
    b.solid("lantern", t(cx - lr), t(cy - lr), t(dtop), t(cx + lr), t(cy + lr), t(z_l + 2.0))
    b.lathe(t(cx), t(cy), t(z_l), [(t(lr), 0), (t(lr), t(0.5)), (t(lr + 0.08), t(0.55)), (t(lr + 0.08), t(0.6)), (t(0.0), t(0.6))],
            "marble", sides=24 if b.detail else 8, stage=0.95, tint=0.66)
    b.lathe(t(cx), t(cy), t(z_l + 0.6), [(t(lr + 0.06), 0), (t(0.25), t(0.2)), (t(0.07), t(0.32)), (t(0.0), t(0.33))], "orichalc",
            sides=24 if b.detail else 8, stage=0.96, tint=0.6)
    _trident(b, cx, cy, z_l + 0.9, 1.0, 0.035)


def _trident(b, x, y, z0, L, r, part="orichalc"):
    """The god's trident upright from z0: the shaft, the cross bar and three prongs, `L` the prongs' head."""
    top = z0 + L * 0.4
    b.tube_path(_T([(x, y, z0), (x, y, top)]), t(r), part, sides=8 if b.detail else 4, stage=0.96, tint=0.6)
    for k in (-1, 0, 1):
        b.tube_path(_T([(x, y, top - 0.04), (x + 0.2 * L * k, y, top + 0.1 * L), (x + 0.21 * L * k, y, top + (0.7 if k == 0 else 0.6) * L)]),
                    t(r * 0.8), part, sides=6 if b.detail else 3, stage=0.96, tint=0.6)
    b.tube_path(_T([(x - 0.21 * L, y, top + 0.1 * L), (x + 0.21 * L, y, top + 0.1 * L)]), t(r * 0.8), part, sides=6 if b.detail else 3,
                stage=0.96, tint=0.6)


def sea_chariot(b, rng):
    """The great Poseidon in his sea chariot on the island before the temple's door, facing south over the stairs:
    on a long pedestal of black marble with a band of sea-blue waves, four bronze horses abreast with orichalc wings
    raised, a scallop shell of orichalc for the car on two orichalc wheels, the god standing in it, bearded, his
    trident raised in the right hand, the reins in the left."""
    import bo_ranch as RA
    cx, cy = CT_CHARIOT
    x0, y0, x1, y1, h = cx - 1.75, cy - 2.5, cx + 1.75, cy + 2.5, 0.55
    z = CT_Z2
    b.solid("chariot pedestal", t(x0), t(y0), t(z), t(x1), t(y1), t(z + h))
    b.cbox(t(x0), t(y0), t(z), t(x1 - x0), t(y1 - y0), t(h - 0.1), t(0.015), "black_marble", stage=0.5, tint=0.5)
    b.cbox(t(x0 - 0.04), t(y0 - 0.04), t(z + h - 0.1), t(x1 - x0 + 0.08), t(y1 - y0 + 0.08), t(0.1), t(0.015), "marble", stage=0.52,
           tint=0.62)
    for e in (-1, 1):  # orichalc bands on its cornice's long sides
        b.box(t(x0 - 0.05 if e < 0 else x1 + 0.01), t(y0 + 0.1), t(z + h - 0.08), t(0.04), t(y1 - y0 - 0.2), t(0.06), "orichalc", stage=0.53,
              tint=0.6)
    if b.detail:
        for side_y in (y1 + 0.004,):
            b.box(t(x0 + 0.1), t(side_y - 0.004), t(z + 0.16), t(x1 - x0 - 0.2), t(0.01), t(0.18), "blue_paint", stage=0.53, tint=0.55)
    zt = z + h
    hy = cy + 0.75  # the horses' bodies' middle line
    m = b.mark()
    s_h = 1.45
    for k, hx in enumerate((cx - 1.08, cx - 0.36, cx + 0.36, cx + 1.08)):
        RA.horse(b, hx, hy, zt, ang=math.pi / 2, s=s_h, coat="bronze")
        out = -1 if hx < cx else 1
        for e in ((out,) if abs(hx - cx) < 0.5 else (-1, 1)):  # the wings: both on the outer horses, the outer one on the inner
            wx, wy, wz = hx + 0.12 * e, hy + 0.35, zt + 1.55
            wing = [(wx, wy, wz), (wx + 0.45 * e, wy - 0.2, wz + 0.6), (wx + 0.75 * e, wy - 0.5, wz + 1.35), (wx + 0.72 * e, wy - 0.7, wz + 1.0),
                    (wx + 0.6 * e, wy - 0.85, wz + 0.65), (wx + 0.4 * e, wy - 0.85, wz + 0.3), (wx + 0.15 * e, wy - 0.55, wz - 0.05)]
            K.plate(b, wing if b.detail else wing[::2], (0.0, 1.0, 0.3), 0.04, "orichalc", stage=0.92, tint=0.6)
    b.solid_since("sea horses", m)
    m = b.mark()
    car_y = cy - 1.25
    for e in (-1, 1):  # the wheels
        wc = (cx + 0.72 * e, car_y - 0.25, zt + 0.5)
        ring = [(wc[0], wc[1] + 0.48 * math.cos(a), wc[2] + 0.48 * math.sin(a)) for a in [2 * math.pi * k / 20 for k in range(21)]]
        b.tube_path(_T(ring), t(0.04), "orichalc", sides=6 if b.detail else 3, stage=0.9, tint=0.55)
        for k in range(6 if b.detail else 3):
            a = math.pi * k / (6 if b.detail else 3)
            b.tube_path(_T([(wc[0], wc[1] - 0.46 * math.cos(a), wc[2] - 0.46 * math.sin(a)), (wc[0], wc[1] + 0.46 * math.cos(a),
                                                                                                wc[2] + 0.46 * math.sin(a))]),
                        t(0.022), "orichalc", sides=4 if b.detail else 3, stage=0.9, tint=0.5)
    b.tube_path(_T([(cx - 0.8, car_y - 0.25, zt + 0.5), (cx + 0.8, car_y - 0.25, zt + 0.5)]), t(0.04), "orichalc", sides=6, stage=0.9,
                tint=0.5)  # the axle
    b.cbox(t(cx - 0.6), t(car_y - 0.8), t(zt + 0.42), t(1.2), t(1.0), t(0.1), t(0.01), "orichalc", stage=0.9, tint=0.5)  # the floor
    A.scallop(b, (cx, car_y + 0.25, zt + 0.45), 1.05, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), part="orichalc", tint=0.6)
    b.tube_path(_T([(cx, car_y + 0.3, zt + 0.5), (cx, hy - 0.3, zt + 0.85 * s_h)]), t(0.04), "orichalc", sides=6, stage=0.9, tint=0.5)
    b.tube_path(_T([(cx - 1.1, hy - 0.2, zt + 0.95 * s_h), (cx + 1.1, hy - 0.2, zt + 0.95 * s_h)]), t(0.035), "orichalc", sides=6,
                stage=0.9, tint=0.5)  # the yoke over the withers
    gz = zt + 0.52
    gh = 2.9
    s = gh / 1.7
    gx, gy = cx, car_y - 0.35
    SC.figure(b, gx, gy, gz, gh, robed=False, raised=True, spear=False, tint=0.36)
    K.blob(b, (gx, gy + 0.13 * s, gz + 1.52 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),  # the beard
           lambda u, v, w: 1.0 / math.sqrt((u / (0.075 * s)) ** 2 + (v / (0.05 * s)) ** 2 + (w / (0.11 * s)) ** 2), "bronze",
           rings=5 if b.detail else 3, segs=7 if b.detail else 4, stage=0.92, tint=0.32)
    hx_, hz_ = gx + 0.33 * s, gz + 1.84 * s
    _trident(b, hx_, gy + 0.02, hz_ - 1.6, 1.0, 0.045)
    lh = (gx - 0.245 * s, gy + 0.05 * s, gz + 0.9 * s)
    for k, hx in enumerate((cx - 1.08, cx - 0.36, cx + 0.36, cx + 1.08)):  # the reins
        b.tube_path(_T([lh, (hx, hy + 0.55, zt + 1.15 * s_h)]), t(0.012), "orichalc", sides=4 if b.detail else 3, stage=0.93, tint=0.5)
    b.solid_since("sea chariot", m)


def nereids(b, rng):
    """The two sculptures (data/gods.json): on the ring terrace south-west and south-east, a Nereid of marble on a
    turquoise pedestal, a conch held up in her right hand, an orichalc dolphin leaping by her."""
    import bo_baths as BA
    for k, (x, y) in enumerate(CT_NEREIDS):
        z = MO.die(b, x, y, CT_Z1, 0.55, 0.8, meander=False, body="teal_stone")
        m = b.mark()
        SC.figure(b, x - 0.15, y, z, 2.0, part="marble", robed=True, raised=True, spear=False, tint=0.7)
        s = 2.0 / 1.7
        A.conch(b, (x - 0.15 + 0.33 * s, y + 0.02, z + 1.88 * s), (0.0, 0.3, 1.0), 0.34, part="orichalc", rng=rng)
        e = 1 if x < CT_C[0] else -1
        BA.dolphin(b, (x + 0.1, y + 0.45, z + 0.02), (x + 0.3, y, z + 0.9), (x + 0.12, y - 0.45, z + 0.3), sc=0.75, part="orichalc",
                   prop=False)
        b.solid_since("nereid %d" % (k + 1), m)


@makes("plant", "soil")
def citadel_greens(b, rng):
    """Box trees clipped into balls and spirals in turquoise pots round the ring terrace (none by the stairs and the
    Nereids); in each corner of the ground a round fountain basin with an orichalc conch on a marble post, two
    spiral box trees by it."""
    cx, cy = CT_C
    r = 11.3
    for k, deg in enumerate((0, 30, 150, 180, 210, 240, 270, 300, 330)):
        a = math.radians(deg)
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if k % 2:
            A._spiral_tree(b, x, y, CT_Z1, 2.3, 0.55, rng, "ring box %d" % (k + 1))
        else:
            A._tier_tree(b, x, y, CT_Z1, 2.2, 0.6, rng, "ring box %d" % (k + 1))
    for k, (x, y) in enumerate(CT_FOUNTAINS):
        A.basin(b, "corner fountain %d" % (k + 1), x, y, 1.5, PAVE, PAVE + 0.55)
        A.pool_face(b, x, y, 1.43, PAVE + 0.47)
        b.solid("fountain post %d" % (k + 1), t(x - 0.2), t(y - 0.2), t(PAVE + 0.55), t(x + 0.2), t(y + 0.2), t(PAVE + 1.25))
        b.lathe(t(x), t(y), t(PAVE + 0.06), [(t(0.18), 0), (t(0.14), t(0.3)), (t(0.12), t(1.0)), (t(0.2), t(1.12)), (t(0.0), t(1.14))],
                "marble", sides=16 if b.detail else 6, stage=0.55, tint=0.66)
        b.prop("fountain conch %d" % (k + 1), t(x - 0.35), t(y - 0.35), t(PAVE + 1.25), t(x + 0.35), t(y + 0.35), t(PAVE + 1.9))
        A.conch(b, (x, y, PAVE + 1.3), (0.0, 0.2, 1.0), 0.55, part="orichalc", rng=rng)
        ex = 1 if x < cx else -1
        ey = 1 if y < cy else -1
        A._spiral_tree(b, x + 2.6 * ex, y, PAVE, 2.4, 0.55, rng, "corner box %d a" % (k + 1))
        A._spiral_tree(b, x, y + 2.6 * ey, PAVE, 2.4, 0.55, rng, "corner box %d b" % (k + 1))


def build_citadel(b, rng, room):
    import bo_garden as G
    b.wonk = 0.1
    cx, cy = CT_C
    G.irregular_paving(b, 0.0, 0.0, CT_W, CT_W, PAVE, rng, skip=lambda x, y: math.hypot(x - cx, y - cy) < CT_KERB[1] - 0.1,
                       parts=A.PARTS)
    citadel_rings(b, rng)
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " stairs")
    sx0, sx1, yt, yf = CT_STAIR1
    _stair(b, g, sx0, sx1, yt, yf, PAVE, CT_Z1, "outer stair bridge")
    for k, (ax0, ax1) in enumerate(CT_STAIRS2):
        _stair(b, g, ax0, ax1, 25.2, 29.4, CT_Z1, CT_Z2, "inner stair bridge %d" % (k + 1))
    _temple_dome(b, rng)
    with _level(PAVE=CT_Z2, ALTAR=CT_ALTAR):
        altar(b, rng, offering=sea_offering, ivy=False)
    sea_chariot(b, rng)
    nereids(b, rng)
    citadel_greens(b, rng)
    tx, ty = CT_TC
    scaffolds(b, [((tx - 4.2, ty - 4.2, tx + 4.2, ty + 4.2), CT_DOME_TOP + 2.2),
                  ((CT_CHARIOT[0] - 1.9, CT_CHARIOT[1] - 2.6, CT_CHARIOT[0] + 1.9, CT_CHARIOT[1] + 2.6), CT_Z2 + 4.6)],
              bases=[CT_Z2, CT_Z2])


BUILD = {"sanctuary_dionysus": build_dionysus, "sanctuary_hermes": build_hermes, "sanctuary_aphrodite": build_aphrodite, "sanctuary_ares": build_ares,
         "sanctuary_hephaestus": build_hephaestus,
         "sanctuary_artemis": build_artemis, "sanctuary_apollo": build_apollo,
         "sanctuary_athena": build_athena, "sanctuary_atlas": build_atlas, "sanctuary_demeter": build_demeter,
         "sanctuary_hera": build_hera,
         "sanctuary_hades": build_hades,
         "sanctuary_poseidon": build_poseidon,
         "sanctuary_zeus": build_zeus,
         "sanctuary_poseidon_citadel": build_citadel}


def _styled(name, build):
    """The sanctuary built in its god's colours (STYLE)."""
    def run(b, rng, room):
        roof, band = STYLE[name]
        with _level(ROOF=roof, BAND=band):
            build(b, rng, room)
    run.__doc__ = build.__doc__
    return run


BUILD = {k: _styled(k, f) for k, f in BUILD.items()}
