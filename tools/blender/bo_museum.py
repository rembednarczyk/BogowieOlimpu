"""The museum (Museum; P:12, docs/gameplay/15-atlantyda.md; docs/STYL-BUDOWLI.md ch. 65).

Mechanics unchanged (data/buildings.json, data/building_stats.json): an Atlantean building, 6x6 by a road, one to a
city, 50 workers, a risk of fire (M 8 to O 10) and of falling down (B 8 to O 20), a good neighbour (appeal +12, -3
every 2 tiles within 4); curators trained at the university come to it, and while it works the whole city gains
culture; Apollo sanctifies it. Pattern (S-008, eZeus, analysis only): one image of the building and a work overlay;
in the reference it is one of the tallest buildings of the science group (ch. 4: 171 px, 5.2 figures). Owner
2026-12-04: a row of massive, ornamented columns round the building, wide stairs up to the main door, a gable roof
with a rich cornice and the geometric ornament of Atlantis; no orichalc statues. Our own (common knowledge, no
shapes taken): the peripteral temples and treasuries of Greek sanctuaries (a cella in a ring of columns on a
three-stepped base, the stairs in front of the Temple of Zeus at Olympia and of the Parthenon's ramp), the Museion
of Alexandria; Plato's Atlantis of three rings of water round its island (the rings as its emblem in the frieze
and the pediment); the geared calendar raised from the wreck off Antikythera, a bronze dial whose hands showed the
Sun and the Moon in the zodiac, turned by a crank. Atlantis (ch. 6): marble, sea turquoise tiles, orichalc on the
door, waves and rings, water by the building.

The museum (12 x 12 m, x east, y south, the camera from the south-east): on a base of three steps a peristyle of
7 x 5 Ionic columns of marble with a painted band of sea blue, round a cella of marble ashlar with an orichalc door;
the entablature round all four sides (an architrave of three fasciae, a frieze of ring roundels between grooved
bars, a blue band with a white meander, dentils, a cornice); a gable roof of turquoise tiles with antefixes, its
pediment to the south painted blue with the rings of Atlantis, marble acroteria. Wide marble stairs with cheeks
down to the forecourt. In front: the great dial of the sea on the west (the work loop: the crank turns the pinion,
the great wheel and the Sun's hand go round once, the Moon's hand four times), a basin between it and the path,
the story in the south-east corner on the grass.
"""
import math
import random

import bo_detail as D
import bo_palace as P
import bo_university as UN
from bo_asset import makes
from bo_detail import t

STEP = 0.3  # each of the base's three steps
BASE = 3 * STEP  # the stylobate's top
PLAT = (1.4, 1.2, 10.6, 7.8)  # the stylobate (the top step): x0, y0, x1, y1
COLS_X = (1.85, 10.15)  # the columns' lines
COLS_Y = (1.65, 7.35)
N_FRONT, N_SIDE = 7, 5
COL_R = 0.32  # massive: 4.5 m high, 7 diameters
COL_TOP = 5.4
ARCH_TOP = 5.85  # the architrave's top
FRIEZE_TOP = 6.22
TOP = 6.5  # the entablature's and the cella's top: the roof's walls
HALF = 0.35  # the entablature's half width over the column lines
ENT = (COLS_X[0] - HALF, COLS_Y[0] - HALF, COLS_X[1] + HALF, COLS_Y[1] + HALF)  # its outer faces
OUT = 0.22  # how far the cornice stands out
RISE = 1.5
CELLA = (3.1, 2.7, 5.8, 3.5)  # x, y, w, d of its walls
DOOR = (1.8, 3.6)
STAIR = (3.5, 8.5)  # the stairs' sides
N_STAIR, RISER, TREAD = 6, 0.15, 0.35
STAIR_END = PLAT[3] + N_STAIR * TREAD  # their foot
APRON = (STAIR[0], STAIR_END, STAIR[1], 10.4)
PATH = (5.0, 7.0)
GROUND = 0.0
DIAL = (1.95, 10.95, 1.75)  # the dial's middle: x, its front face's y, z
DIAL_R = 0.5
GEAR_R, PINION_R = 0.62, 0.62 / 3
GEAR_Y = (DIAL[1] - 0.14, DIAL[1] - 0.09)
PINION_A = math.radians(-35)
PINION = (DIAL[0] + (GEAR_R + PINION_R) * math.cos(PINION_A), DIAL[2] + (GEAR_R + PINION_R) * math.sin(PINION_A))
CRANK_R = 0.16
PIER = (DIAL[0] - 0.3, DIAL[1] - 0.35, DIAL[0] + 0.3, DIAL[1] + 0.05, 1.0)
POOL = (3.2, 10.65, 4.75, 11.85)
PERIOD = 12.0
STORIES = {"ketos": "kości potwora morskiego: łuk z dwóch kości szczęki nad marmurową podstawą z czterema kręgami i napisem ΚΗΤΟΣ",
           "vases": "kolekcja waz: dwustopniowa marmurowa ława z malowanymi amforami, hydrią, kraterem, czarą i lekytem",
           "trophy": "trofeum: dębowy słup w pancerzu z brązu, z hełmem korynckim pod czarnym grzebieniem, tarczą hoplity z trójzębem i włócznią, na kamiennej podstawie"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _xs(n, a, c):
    return [a + (c - a) * k / (n - 1) for k in range(n)]


def base(b, rng):
    """Three steps of blue-grey dressed stone round the stylobate, each a course of slabs with joints (the palace's
    base, ch. 49); the stylobate paved in marble with turquoise slabs, nothing paved under the cella."""
    x0, y0, x1, y1 = PLAT
    for k in range(3):
        ex = (2 - k) * 0.4
        ax0, ay0, ax1, ay1 = x0 - ex, y0 - ex, x1 + ex, y1 + ex
        z0, z1 = k * STEP, (k + 1) * STEP
        b.solid("base", t(ax0), t(ay0), t(z0 if k == 0 else 0.0), t(ax1), t(ay1), t(z1))
        if not b.detail:
            b.box(t(ax0), t(ay0), t(z0), t(ax1 - ax0), t(ay1 - ay0), t(STEP), "stone_cool", stage=0.05 + 0.02 * k, tint=0.5)
            continue
        b.box(t(ax0 + 0.3), t(ay0 + 0.3), t(z0), t(ax1 - ax0 - 0.6), t(ay1 - ay0 - 0.6), t(STEP - 0.01), "mortar",
              stage=0.05 + 0.02 * k, tint=0.4)
        g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " step %d" % k)
        for side in range(4):
            along_x = side in (0, 2)
            a0, a1 = (ax0, ax1) if along_x else (ay0 + 0.42, ay1 - 0.42)
            s = a0
            while s < a1 - 1e-6:
                ln = min(g.uniform(0.7, 1.1), a1 - s)
                if a1 - s - ln < 0.3:
                    ln = a1 - s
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
    cx, cy, cw, cd = CELLA
    g = random.Random(b.name.replace("_lod1", "") + " paving")
    n, m = 15, 11
    sx, sy = (x1 - x0) / n, (y1 - y0) / m
    for i in range(n):
        for j in range(m):
            px, py = x0 + i * sx, y0 + j * sy
            if cx + 0.1 <= px and px + sx <= cx + cw - 0.1 and cy + 0.1 <= py and py + sy <= cy + cd - 0.1:
                continue
            b.cbox(t(px + 0.005), t(py + 0.005), t(BASE - 0.004), t(sx - 0.01), t(sy - 0.01), t(0.016), t(0.006),
                   "teal_stone" if (i + j) % 4 == 0 else "marble", stage=0.12, tint=g.uniform(0.4, 0.7))


def stairs(b, rng):
    """Wide marble stairs from the forecourt up to the stylobate in front of the door: six steps, each a row of
    slabs, between two cheeks stepping down with them."""
    xa, xc = STAIR
    for k in range(N_STAIR):  # k = 0 the top step
        ya, yb = PLAT[3], PLAT[3] + (k + 1) * TREAD
        z1 = BASE - k * RISER
        b.solid("stairs", t(xa), t(ya), 0, t(xc), t(yb), t(z1))
        if not b.detail:
            b.box(t(xa), t(yb - TREAD), 0, t(xc - xa), t(TREAD), t(z1), "marble", stage=0.1, tint=0.6)
            continue
        b.box(t(xa + 0.02), t(yb - TREAD), 0, t(xc - xa - 0.04), t(TREAD - 0.02), t(z1 - 0.06), "mortar", stage=0.1, tint=0.4)
        nx = 6
        w = (xc - xa) / nx
        for i in range(nx):
            b.cbox(t(xa + i * w + 0.003), t(yb - TREAD + 0.003), t(z1 - 0.07), t(w - 0.006), t(TREAD - 0.006), t(0.07), t(0.008),
                   "marble", stage=0.1 + 0.01 * k, tint=rng.uniform(0.5, 0.75))
    for cx0 in (xa - 0.3, xc):  # the cheeks: a marble block beside each step, 25 cm over its tread
        for k in range(N_STAIR):
            ya, yb = PLAT[3] + k * TREAD, PLAT[3] + (k + 1) * TREAD
            z1 = BASE - k * RISER + 0.25
            b.solid("stair cheek", t(cx0), t(ya), 0, t(cx0 + 0.3), t(yb), t(z1))
            b.cbox(t(cx0), t(ya + 0.002), 0, t(0.3), t(TREAD - 0.004), t(z1), t(0.012 if b.detail else 0.0), "marble", stage=0.11,
                   tint=0.6 + 0.02 * k)


def forecourt(b, rng):
    """At the stairs' foot an apron of marble slabs, from it a path of blue-grey and turquoise slabs to the road."""
    x0, y0, x1, y1 = APRON
    h = 0.14  # a stone slab as thick as its material (bo_asset._board would thicken a thinner one about its middle,
    # down into the ground)
    g = random.Random(b.name.replace("_lod1", "") + " court")
    b.solid("apron", t(x0), t(y0), 0, t(x1), t(y1), t(h), block="court")
    if b.detail:
        nx = 8
        w = (x1 - x0) / nx
        for i in range(nx):
            b.cbox(t(x0 + i * w + 0.004), t(y0 + 0.004), 0, t(w - 0.008), t(y1 - y0 - 0.008), t(h), t(0.008),
                   "teal_stone" if i % 3 == 1 else "marble", stage=0.07, tint=g.uniform(0.4, 0.7))
    else:
        b.box(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(h), "marble", stage=0.07, tint=0.55)
    b.solid("path", t(PATH[0]), t(y1), 0, t(PATH[1]), t(11.98), t(h), block="path")
    yy = y1 + 0.02
    while yy < 11.9:
        for k in range(4):
            px = PATH[0] + 0.02 + k * 0.49 + g.uniform(0.0, 0.01)
            b.cbox(t(px), t(yy), 0, t(0.47), t(min(0.36, 11.97 - yy)), t(h), t(0.015),
                   "teal_stone" if (k + int(yy / 0.39)) % 3 == 0 else "stone_cool", stage=0.1, tint=g.uniform(0.35, 0.65))
        yy += 0.39


def column(b, x, y, rng):
    """A massive Ionic column (the palace's, ch. 49) with a band of sea blue between two white rings a quarter up its
    shaft, painted on the marble (Atlantis, ch. 6)."""
    P.ionic(b, x, y, BASE, COL_TOP - BASE, COL_R, rng, group="peristyle")
    k = COL_R / 0.28
    zb = BASE + 0.26 * k + 0.95
    r = COL_R * 1.035
    sides = 32 if b.detail else 12
    b.lathe(t(x), t(y), t(zb), [(t(r - 0.03), 0), (t(r), 0), (t(r), t(0.22)), (t(r - 0.03), t(0.22))], "blue_paint", sides=sides,
            stage=0.45, tint=0.5)
    if b.detail:
        for zz in (-0.035, 0.22):
            b.lathe(t(x), t(y), t(zb + zz), [(t(r - 0.03), 0), (t(r + 0.008), 0), (t(r + 0.008), t(0.035)), (t(r - 0.03), t(0.035))],
                    "white_paint", sides=sides, stage=0.46)


def peristyle(b, rng):
    xs = _xs(N_FRONT, *COLS_X)
    ys = _xs(N_SIDE, *COLS_Y)
    for x in xs:
        for y in COLS_Y:
            column(b, x, y, rng)
    for y in ys[1:-1]:
        for x in COLS_X:
            column(b, x, y, rng)


def _faces():
    """The entablature's four faces: (name, the face's line, its run start, end, along x, the outward sign)."""
    x0, y0, x1, y1 = ENT
    return [("s", y1, x0, x1, True, 1), ("n", y0, x0, x1, True, -1), ("e", x1, y0, y1, False, 1), ("w", x0, y0, y1, False, -1)]


def _band(b, face, z0, z1, out, part, stage, tint=0.55):
    """A course of the entablature along one face, the beam's width deep, `out` before the face. The south and north
    courses run the whole width; the east and west ones only between them (no faces of two courses on one plane at
    the corners)."""
    _n, f, a, c, along_x, s = face
    back = 2 * HALF
    lo, hi = (f - back, f + out) if s > 0 else (f - out, f + back)
    if along_x:
        b.box(t(a - out), t(lo), t(z0), t(c - a + 2 * out), t(hi - lo), t(z1 - z0), part, stage=stage, tint=tint)
    else:
        b.box(t(lo), t(a + back), t(z0), t(hi - lo), t(c - a - 2 * back), t(z1 - z0), part, stage=stage, tint=tint)


def _on_face(face, along, out, z):
    """A point `out` before a face, `along` its run, at z; and the face's outward normal."""
    _n, f, _a, _c, along_x, s = face
    if along_x:
        return (along, f + s * out, z), (0.0, float(s), 0.0)
    return (f + s * out, along, z), (float(s), 0.0, 0.0)


def _ring(b, c, nrm, r, tube, part, stage, tint=0.6, sides=5, n=28):
    """A ring of tube in the plane of a face (normal `nrm`) round the point c."""
    u = (1.0, 0.0, 0.0) if abs(nrm[0]) < 0.5 else (0.0, 1.0, 0.0)
    pts = [tuple(c[i] + r * (math.cos(2 * math.pi * j / n) * u[i] + math.sin(2 * math.pi * j / n) * (1.0 if i == 2 else 0.0))
                 for i in range(3)) for j in range(n + 1)]
    b.tube_path(_T(pts), t(tube), part, sides=sides, stage=stage, tint=tint, caps=False)


def rings(b, c, nrm, r, stage=0.56):
    """The rings of Atlantis (Plato: three rings of water round the island): a turquoise disc, two orichalc rings on
    it and an orichalc boss, set on a face."""
    import bo_sculpt as K
    K.revolve(b, c, nrm, [(0.0, 0.0), (r, 0.0), (r, 0.012), (0.0, 0.012)], "teal_stone", sides=24, stage=stage, tint=0.5)
    for f in (1.0, 0.62):
        cc = tuple(c[i] + nrm[i] * 0.014 for i in range(3))
        _ring(b, cc, nrm, r * f, r * 0.09, "orichalc", stage + 0.01, tint=0.6)
    K.revolve(b, tuple(c[i] + nrm[i] * 0.01 for i in range(3)), nrm, [(0.0, 0.0), (r * 0.26, 0.0), (r * 0.24, r * 0.12), (0.0, r * 0.14)],
              "orichalc", sides=14, stage=stage + 0.02, tint=0.7)


def entablature(b, rng):
    """Round all four sides over the columns: the architrave in three fasciae, the frieze with a roundel of the rings
    of Atlantis in each bay and three grooved turquoise bars over each column, a band of sea blue with a white
    meander, a row of dentils and the cornice standing out under the eaves; under it a ceiling of dark boards over
    the walk between the columns and the cella."""
    x0, y0, x1, y1 = ENT
    for face in _faces():  # the solids: the beam and its mouldings out to the cornice's lip
        _n, f, a, c, along_x, s = face
        lo, hi = (f - 2 * HALF, f + OUT) if s > 0 else (f - OUT, f + 2 * HALF)
        if along_x:
            b.solid("entablature", t(a - OUT), t(lo), t(COL_TOP), t(c + OUT), t(hi), t(TOP), block="peristyle")
        else:
            b.solid("entablature", t(lo), t(a), t(COL_TOP), t(hi), t(c), t(TOP), block="peristyle")
    b.solid("ceiling", t(x0 + 2 * HALF), t(y0 + 2 * HALF), t(TOP - 0.14), t(x1 - 2 * HALF), t(y1 - 2 * HALF), t(TOP - 0.02),
            block="peristyle")
    b.box(t(x0 + 2 * HALF), t(y0 + 2 * HALF), t(TOP - 0.14), t(x1 - x0 - 4 * HALF), t(y1 - y0 - 4 * HALF), t(0.12), "dark_wood",
          stage=0.55, tint=0.4)
    if not b.detail:
        for face in _faces():
            _band(b, face, COL_TOP, FRIEZE_TOP, 0.0, "marble", 0.5, 0.6)
            _band(b, face, FRIEZE_TOP, TOP, OUT, "marble", 0.54, 0.7)
        return
    for face in _faces():
        for k, (za, zb, out) in enumerate(((COL_TOP, COL_TOP + 0.15, 0.0), (COL_TOP + 0.15, COL_TOP + 0.3, 0.02),
                                           (COL_TOP + 0.3, ARCH_TOP, 0.04))):  # the fasciae
            _band(b, face, za, zb, out, "marble", 0.5, 0.55 + 0.05 * k)
        _band(b, face, ARCH_TOP, FRIEZE_TOP, 0.0, "marble", 0.51, 0.62)  # the frieze
        _band(b, face, FRIEZE_TOP, FRIEZE_TOP + 0.14, 0.05, "blue_paint", 0.52, 0.5)
        _band(b, face, FRIEZE_TOP + 0.14, TOP - 0.13, 0.06, "marble", 0.53, 0.7)
        _band(b, face, TOP - 0.13, TOP - 0.1, OUT - 0.04, "marble", 0.54, 0.6)
        _band(b, face, TOP - 0.1, TOP, OUT, "marble", 0.54, 0.72)  # the cornice
        _n, f, a, c, along_x, s = face
        # The meander, white on the blue band.
        if along_x:
            D.meander(b, a + 0.05, f + s * 0.05 + (0.0 if s > 0 else 0.012), c - a - 0.1, FRIEZE_TOP + 0.02, True, s, unit=0.1,
                      part="white_paint", stage=0.53)
        else:
            D.meander(b, f + s * 0.05 + (0.0 if s > 0 else 0.012), a + 0.05, c - a - 0.1, FRIEZE_TOP + 0.02, False, s, unit=0.1,
                      part="white_paint", stage=0.53)
        # The dentils under the cornice.
        n = int((c - a) / 0.13)
        for i in range(n):
            al = a + (i + 0.5) * (c - a) / n
            lo = f if s > 0 else f - 0.11
            if along_x:
                b.box(t(al - 0.03), t(lo), t(TOP - 0.19), t(0.06), t(0.11), t(0.06), "marble", stage=0.54, tint=0.65)
            else:
                b.box(t(lo), t(al - 0.03), t(TOP - 0.19), t(0.11), t(0.06), t(0.06), "marble", stage=0.54, tint=0.65)
        # The frieze: three grooved bars over each column, a roundel of rings in each bay.
        cols = _xs(N_FRONT, *COLS_X) if along_x else _xs(N_SIDE, *COLS_Y)
        zm = (ARCH_TOP + FRIEZE_TOP) / 2
        for ci in cols:
            for j in (-1, 0, 1):
                al = ci + j * 0.075
                if along_x:
                    b.box(t(al - 0.022), t(f if s > 0 else f - 0.015), t(ARCH_TOP + 0.04), t(0.044), t(0.015), t(FRIEZE_TOP - ARCH_TOP - 0.08),
                          "teal_stone", stage=0.55, tint=0.45)
                else:
                    b.box(t(f if s > 0 else f - 0.015), t(al - 0.022), t(ARCH_TOP + 0.04), t(0.015), t(0.044), t(FRIEZE_TOP - ARCH_TOP - 0.08),
                          "teal_stone", stage=0.55, tint=0.45)
        for ca, cb in zip(cols, cols[1:]):
            p, nrm = _on_face(face, (ca + cb) / 2, 0.001, zm)
            rings(b, p, nrm, 0.15)


@D._on_roof
def acroterion(b, p, size, side=1):
    """A marble acroterion: a palmette on the roof's apex or corner, faced south (or north)."""
    D.palmette(b, p, True, side, size, part="marble")


def cella(b, rng, room):
    """The cella of marble ashlar up to the roof, its door south between the columns: two orichalc leaves in panels
    with knobs, a wreath over it; flowers in pots either side of it on the stylobate."""
    x, y, w, d = CELLA
    dw, dh = DOOR
    room(b, rng, x, y, w, d, BASE, TOP - BASE, thick=0.45, part="marble", block=(0.62, 0.31),
         doors=[("s", (w - dw) / 2, dw, dh)], wreath=True, ornate=True, group="cella")
    dx0 = x + (w - dw) / 2
    for s in range(2):
        b.box(t(dx0 + dw / 2 * s + 0.01), t(y + d - 0.32), t(BASE + 0.02), t(dw / 2 - 0.02), t(0.06), t(dh - 0.04), "orichalc", stage=0.85,
              tint=0.5)
        if b.detail:
            for zz, hh in ((0.5, 1.1), (1.8, 1.0), (3.0, 0.4)):
                b.box(t(dx0 + dw / 2 * s + 0.12), t(y + d - 0.265), t(BASE + zz), t(dw / 2 - 0.24), t(0.015), t(hh), "orichalc",
                      stage=0.86, tint=0.75)
            b.lathe(t(dx0 + dw / 2 + (s - 0.5) * 0.16), t(y + d - 0.25), t(BASE + 1.6), [(t(0.0), 0), (t(0.035), t(0.0)), (t(0.0), t(0.03))],
                    "orichalc", sides=8, stage=0.87, tint=0.9)


def roof(b, rng):
    """The gable roof of turquoise tiles over the whole peristyle, ridge north-south, antefixes on its eaves; the
    south pediment painted sea blue with the rings of Atlantis, a raking cornice; marble acroteria."""
    x0, y0, x1, y1 = ENT
    w, d = x1 - x0, y1 - y0
    ridge = D.tiled_roof(b, x0, y0, w, d, TOP, RISE, rng, along_x=False, overhang=P.OVERHANG, antefix=True, tiles="roof_turquoise",
                         gable="marble", group="main")
    cx = (x0 + x1) / 2
    if b.detail:
        field = P.pediment_field(b, cx, w, TOP, RISE, y1)
        span, rr, curve = P.roof_shape(w, RISE)  # the raking cornice along both edges of the pediment (the palace's,
        for s in (-1, 1):  # ch. 49, without its horizontal cornice: the entablature's cornice is under it)
            pts = []
            for k in range(15):
                dist = (w / 2 - 0.05) * (1 - k / 14)
                pts.append((cx + s * dist, y1 + 0.04, P._gable_z(span, rr, curve, TOP + D.ROOF_BED, dist) - 0.15))
            b.tube_path(_T(pts), t(0.05), "marble", sides=6, stage=0.6, tint=0.7, caps=True)
        zb = field[0][1]
        top = max(pz for _px, pz in field)
        rings(b, (cx, y1 + 0.02, zb + (top - zb) * 0.42), (0.0, 1.0, 0.0), 0.5, stage=0.89)
    acroterion(b, (cx, y1 + P.OVERHANG + 0.02, ridge(y1 + P.OVERHANG) - 0.02), 0.9)
    acroterion(b, (cx, y0 - P.OVERHANG - 0.02, ridge(y0 - P.OVERHANG) - 0.02), 0.6, side=-1)
    for cxp in (x0 - P.OVERHANG + 0.12, x1 + P.OVERHANG - 0.12):
        acroterion(b, (cxp, y1 + P.OVERHANG + 0.02, TOP + D.ROOF_BED + 0.02), 0.38)


def dial(b, rng):
    """The great dial of the sea on a marble pier: a bronze plate facing south with an orichalc rim, the twelve
    signs as orichalc studs and the days as black ticks; behind it the great bronze wheel with 36 teeth on the
    axle (group 1, with the Sun's hand of orichalc and its disc); the pinion of 12 teeth on its own post meshing with
    it, a crank on its axle at the front (group 2); the Moon's hand with a silver ball (group 3)."""
    import bo_inventors as IW
    import bo_sculpt as K
    dx, dy, dz = DIAL
    det = b.detail
    x0, y0, x1, y1, ztop = PIER
    b.solid("dial pier", t(x0), t(y0), t(GROUND), t(x1), t(y1), t(ztop))
    b.cbox(t(x0), t(y0), t(GROUND), t(x1 - x0), t(y1 - y0), t(ztop - GROUND - 0.08), t(0.012), "marble", stage=0.3, tint=0.6)
    b.cbox(t(x0 - 0.04), t(y0 - 0.04), t(ztop - 0.08), t(x1 - x0 + 0.08), t(y1 - y0 + 0.08), t(0.08), t(0.01), "marble",
           stage=0.32, tint=0.7)
    UN.waves(b, (x0 + 0.06, y1), x1 - x0 - 0.12, "x", (0, 1), ztop - 0.4)
    px, pz = PINION
    b.prop("dial", t(dx - GEAR_R - 0.05), t(GEAR_Y[0] - 0.22), t(ztop), t(px + PINION_R + 0.05), t(dy + 0.29),
           t(dz + GEAR_R + 0.05))
    b.prop("dial post", t(px - 0.04), t(GEAR_Y[0] - 0.22), t(GROUND), t(px + 0.04), t(GEAR_Y[0] - 0.1), t(ztop))
    sides = 40 if det else 14
    # The fixed axle from the hands to its upright behind the wheel; the upright on the pier.
    IW._y_disc(b, dx, GEAR_Y[0] - 0.18, dy + 0.12, dz, 0.022, "bronze", 8 if det else 4, 0.9)
    b.box(t(dx - 0.04), t(GEAR_Y[0] - 0.18), t(ztop), t(0.08), t(0.08), t(dz - ztop + 0.05), "bronze", stage=0.9, tint=0.45)
    # The plate, its rim, the signs and the days.
    IW._y_disc(b, dx, dy - 0.04, dy, dz, DIAL_R, "bronze", sides, 0.9, tint=0.55)
    rim = [(dx + DIAL_R * math.cos(2 * math.pi * i / sides), dy + 0.005, dz + DIAL_R * math.sin(2 * math.pi * i / sides))
           for i in range(sides + 1)]
    b.tube_path(_T(rim), t(0.018), "orichalc", sides=6 if det else 4, stage=0.91, tint=0.6, caps=False)
    if det:
        for k in range(12):
            a = 2 * math.pi * k / 12
            p = (dx + 0.43 * math.cos(a), dy + 0.006, dz + 0.43 * math.sin(a))
            b.obox(_T([p])[0], (t(0.018 * math.cos(a)), 0, t(0.018 * math.sin(a))), (0, t(0.006), 0),
                   (t(-0.012 * math.sin(a)), 0, t(0.012 * math.cos(a))), "orichalc", stage=0.92, tint=0.7)
        for k in range(36):
            a = 2 * math.pi * (k + 0.5) / 36
            p = (dx + 0.34 * math.cos(a), dy + 0.001, dz + 0.34 * math.sin(a))
            b.obox(_T([p])[0], (t(0.03 * math.cos(a)), 0, t(0.03 * math.sin(a))), (0, t(0.0015), 0),
                   (t(-0.004 * math.sin(a)), 0, t(0.004 * math.cos(a))), "black_paint", stage=0.93)
        ring = [(dx + 0.25 * math.cos(2 * math.pi * i / 32), dy + 0.002, dz + 0.25 * math.sin(2 * math.pi * i / 32)) for i in range(33)]
        b.tube_path(_T(ring), t(0.006), "orichalc", sides=4, stage=0.92, tint=0.6, caps=False)
    # Group 1: the great wheel behind the plate, its spokes and teeth; the Sun's hand at the front.
    b.loop = 1 if det else None
    IW._y_disc(b, dx, GEAR_Y[0], GEAR_Y[1], dz, GEAR_R - 0.03, "bronze", sides, 0.9, tint=0.45)
    if det:
        IW._teeth_y(b, dx, (GEAR_Y[0] + GEAR_Y[1]) / 2, dz, GEAR_R, 36, GEAR_Y[1] - GEAR_Y[0], tooth=0.05)
        for k in range(4):  # windows cut between the spokes (dark wood behind)
            a = 2 * math.pi * (k + 0.5) / 4
            p = (dx + 0.38 * math.cos(a), GEAR_Y[0] - 0.001, dz + 0.38 * math.sin(a))
            b.obox(_T([p])[0], (t(0.1 * math.cos(a)), 0, t(0.1 * math.sin(a))), (0, t(0.002), 0),
                   (t(-0.07 * math.sin(a)), 0, t(0.07 * math.cos(a))), "black_paint", stage=0.91)
    IW._y_disc(b, dx, dy + 0.02, dy + 0.06, dz, 0.045, "orichalc", 12 if det else 5, 0.93, tint=0.7)  # the hub
    b.obox((t(dx + 0.2), t(dy + 0.04), t(dz)), (t(0.25), 0, 0), (0, t(0.01), 0), (0, 0, t(0.018)), "orichalc", stage=0.93, tint=0.65)
    IW._y_disc(b, dx + 0.36, dy + 0.03, dy + 0.055, dz, 0.06, "orichalc", 14 if det else 6, 0.94, tint=0.85)  # the Sun
    if det:
        for k in range(8):  # its rays
            a = 2 * math.pi * k / 8
            p = (dx + 0.36 + 0.075 * math.cos(a), dy + 0.042, dz + 0.075 * math.sin(a))
            b.obox(_T([p])[0], (t(0.02 * math.cos(a)), 0, t(0.02 * math.sin(a))), (0, t(0.008), 0),
                   (t(-0.008 * math.sin(a)), 0, t(0.008 * math.cos(a))), "orichalc", stage=0.94, tint=0.9)
    # Group 3: the Moon's hand in front of the Sun's.
    b.loop = 3 if det else None
    b.obox((t(dx - 0.13), t(dy + 0.075), t(dz)), (t(0.15), 0, 0), (0, t(0.008), 0), (0, 0, t(0.014)), "bronze", stage=0.94, tint=0.6)
    K.blob(b, (dx - 0.27, dy + 0.085, dz), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.045, "silver",
           rings=8 if det else 4, segs=10 if det else 6, stage=0.95, tint=0.6)
    IW._y_disc(b, dx, dy + 0.07, dy + 0.1, dz, 0.03, "bronze", 10 if det else 5, 0.95, tint=0.5)
    # Group 2: the pinion, its axle, the crank at the front.
    b.loop = 2 if det else None
    IW._y_disc(b, px, GEAR_Y[0], GEAR_Y[1], pz, PINION_R - 0.03, "bronze", 20 if det else 8, 0.9, tint=0.5)
    if det:
        IW._teeth_y(b, px, (GEAR_Y[0] + GEAR_Y[1]) / 2, pz, PINION_R, 12, GEAR_Y[1] - GEAR_Y[0], tooth=0.05)
    IW._y_disc(b, px, GEAR_Y[0] - 0.12, dy + 0.14, pz, 0.018, "bronze", 8 if det else 4, 0.9)
    b.obox((t(px), t(dy + 0.13), t(pz - CRANK_R / 2)), (t(0.02), 0, 0), (0, t(0.012), 0), (0, 0, t(CRANK_R / 2 + 0.02)), "bronze",
           stage=0.92, tint=0.5)  # the crank's arm, pointing down at rest
    IW._y_disc(b, px, dy + 0.13, dy + 0.26, pz - CRANK_R, 0.022, "dark_wood", 8 if det else 4, 0.93, tint=0.5)  # its handle
    b.loop = None
    # The pinion's post from the paving to its axle, behind the wheels.
    b.box(t(px - 0.035), t(GEAR_Y[0] - 0.18), t(GROUND), t(0.07), t(0.07), t(pz - GROUND + 0.04), "bronze", stage=0.9, tint=0.45)


def dial_pose(time):
    """The crank and pinion turn three times, the great wheel and the Sun once the other way, the Moon four
    times (12 s)."""
    from mathutils import Matrix, Vector
    a = 2 * math.pi * (time % PERIOD) / PERIOD

    def about(px, pz, ang):
        p = Vector((t(px), 0.0, t(pz)))
        return Matrix.Translation(p) @ Matrix.Rotation(ang, 4, "Y") @ Matrix.Translation(-p)
    dx, _dy, dz = DIAL
    return {1: about(dx, dz, a), 2: about(PINION[0], PINION[1], -3 * a), 3: about(dx, dz, 4 * a)}


@makes("water")
def pool(b, rng):
    """West of the path: a basin of blue-grey stone with water in it, two orichalc shells on marble posts at
    its north rim (ch. 6: water by the building)."""
    import bo_sculpt as K
    x0, y0, x1, y1 = POOL
    h, wall, fl = 0.42, 0.12, 0.14  # its floor as thick as the stone (a thinner one grows down into the ground)
    b.solid("basin", t(x0), t(y0), t(GROUND), t(x1), t(y1), t(GROUND + h))
    b.cbox(t(x0), t(y0), t(GROUND), t(x1 - x0), t(y1 - y0), t(fl), t(0.01), "stone_cool", stage=0.3, tint=0.45)
    for (ax, ay, w, d) in ((x0, y0, x1 - x0, wall), (x0, y1 - wall, x1 - x0, wall), (x0, y0 + wall, wall, y1 - y0 - 2 * wall),
                           (x1 - wall, y0 + wall, wall, y1 - y0 - 2 * wall)):
        b.cbox(t(ax), t(ay), t(GROUND + fl), t(w), t(d), t(h - fl), t(0.012), "stone_cool", stage=0.31, tint=0.55)
    b.box(t(x0 + wall), t(y0 + wall), t(GROUND + fl), t(x1 - x0 - 2 * wall), t(y1 - y0 - 2 * wall), t(0.24), "water", stage=0.95)
    for k, sx in enumerate((x0 + 0.36, x1 - 0.36)):
        b.prop("shell spout %d" % k, t(sx - 0.13), t(y0 + 0.02), t(GROUND + h), t(sx + 0.13), t(y0 + 0.26), t(GROUND + h + 0.56))
        b.lathe(t(sx), t(y0 + 0.07), t(GROUND + h), [(t(0.05), 0), (t(0.05), t(0.36)), (t(0.0), t(0.36))], "marble",
                sides=10 if b.detail else 5, stage=0.9)
        K.revolve(b, (sx, y0 + 0.11, GROUND + h + 0.42), (0.0, 1.0, -0.5), [(0.0, 0.0), (0.1, 0.02), (0.11, 0.05), (0.0, 0.06)],
                  "orichalc", sides=12 if b.detail else 6, stage=0.92, tint=0.6)


@makes("plant")
def green(b, rng):
    """A cypress in the south-west corner and one east of the stairs, laurels in pots either side of the stairs'
    foot, flowers in pots either side of the door on the stylobate."""
    P.cypress(b, rng, 0.6, 11.5, z=0.02, h=3.0)
    P.cypress(b, rng, 11.5, 9.1, z=0.02, h=2.8)
    for px in (STAIR[0] - 0.55, STAIR[1] + 0.55):
        D.potted_plant(b, px, 9.3, scale=0.55, rng=rng, z=0.0, name="laurel %.1f" % px, bloom=None)
    x, y, w, d = CELLA
    for px in (x + (w - DOOR[0]) / 2 - 0.45, x + (w + DOOR[0]) / 2 + 0.45):
        D.potted_plant(b, px, y + d + 0.4, scale=0.45, rng=rng, z=BASE, name="flowers %.1f" % px)


@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth")
def story(b, rng, name):
    """In the south-east corner (x 8.7-11.2, y 9.6-11.7), on the grass, in sight of the camera."""
    if name == "ketos":
        ketos(b, rng)
    elif name == "vases":
        vases(b, rng)
    else:
        trophy(b, rng)


def _pot(b, x, y, z, prof, body, tint, bands=(), handles=(), sides=16):
    """A painted vase: its profile (radius, height, metres) turned in `body`, a painted band (z0, z1, part) laid a hair
    over it, handles as (from, to) points relative to its foot."""
    b.lathe(t(x), t(y), t(z), [(t(r), t(h)) for r, h in prof], body, sides=sides, stage=0.92, tint=tint)
    def r_at(h):
        for (ra, ha), (rb, hb) in zip(prof, prof[1:]):
            if ha <= h <= hb and hb > ha:
                return ra + (rb - ra) * (h - ha) / (hb - ha)
        return prof[0][0]
    for z0, z1, part in bands:  # each painted band a hair over the body, in both views (B-042: the far view's outline)
        pts = [(t(r_at(z0 + (z1 - z0) * k / 4) + 0.003), t(z0 + (z1 - z0) * k / 4)) for k in range(5)]
        b.lathe(t(x), t(y), t(z), [(pts[0][0] - t(0.01), pts[0][1])] + pts + [(pts[-1][0] - t(0.01), pts[-1][1])], part,
                sides=sides, stage=0.93, tint=0.5)
    if b.detail:
        for p0, p1, p2 in handles:
            b.tube_path(_T([(x + p0[0], y + p0[1], z + p0[2]), (x + p1[0], y + p1[1], z + p1[2]), (x + p2[0], y + p2[1], z + p2[2])]),
                        t(0.012), body, sides=5, stage=0.93)


def _ellipsoid(a, h, d):
    return lambda x, y, z: 1.0 / math.sqrt((x / a) ** 2 + (y / h) ** 2 + (z / d) ** 2)


def ketos(b, rng):
    """The bones of a sea monster (the great bones of a whale, which were shown as the monster's: Pausanias, Pliny on
    the bones of the beast of Joppa): an arch of its two jawbones over a marble base, their feet in marble blocks,
    their tips meeting overhead; on the base four of its vertebrae in a row and ΚΗΤΟΣ cut on its front."""
    import bo_corral as C
    import bo_sculpt as K
    det = b.detail
    up, side, fwd = (0, 0, 1), (1, 0, 0), (0, 1, 0)
    x0, y0, x1, y1, h = 9.35, 10.05, 10.85, 10.55, 0.42  # the base under the arch
    b.solid("ketos base", t(x0), t(y0), 0, t(x1), t(y1), t(h))
    b.cbox(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(h - 0.06), t(0.012), "marble", stage=0.6, tint=0.55)
    b.cbox(t(x0 - 0.03), t(y0 - 0.03), t(h - 0.06), t(x1 - x0 + 0.06), t(y1 - y0 + 0.06), t(0.06), t(0.01), "marble", stage=0.62, tint=0.7)
    if det:
        import bo_letters as LT
        word = "ΚΗΤΟΣ"
        LT.write(b, word, (x0 + x1) / 2 - LT.text_width(word, 0.11) / 2, 0.12, 0.11, y1, part="black_paint", stage=0.9)
    ay = (y0 + y1) / 2
    for k, fx in enumerate((x0 - 0.3, x1 + 0.3)):  # the jawbones' feet in marble blocks beside the base
        b.solid("jaw block", t(fx - 0.17), t(ay - 0.17), 0, t(fx + 0.17), t(ay + 0.17), t(0.22))
        b.cbox(t(fx - 0.17), t(ay - 0.17), 0, t(0.34), t(0.34), t(0.22), t(0.012), "marble", stage=0.6, tint=0.6)
    top = h + 0.35  # over the vertebrae the arch's box spans the base; under it, a box round each jawbone's foot
    b.prop("jaw arch", t(x0 - 0.5), t(ay - 0.12), t(top), t(x1 + 0.5), t(ay + 0.12), t(2.32))
    for k, fx in enumerate((x0 - 0.3, x1 + 0.3)):
        b.prop("jaw foot %d" % k, t(fx - 0.14), t(ay - 0.12), t(0.22), t(fx + 0.14), t(ay + 0.12), t(top))
    mid = (x0 + x1) / 2
    for s_ in (-1, 1):  # each jawbone: up from its foot, bowing out, curving in to meet the other overhead
        fx = mid + s_ * ((x1 - x0) / 2 + 0.3)
        pts = []
        for i in range(9):  # a smooth bow: a quarter ellipse from the foot to the crown
            g = math.pi / 2 * i / 8
            pts.append((mid + (fx - mid) * math.cos(g) + s_ * 0.06 * math.sin(2 * g), ay, 0.2 + 2.0 * math.sin(g)))
        C.limb(b, pts, [0.13 - 0.07 * i / 8 for i in range(9)], "antler", tint=0.7, fine=det)
    for i in range(4):  # the vertebrae on the base: a round body, a spine up, two wings out
        vx = x0 + 0.3 + i * 0.3
        b.prop("vertebra %d" % i, t(vx - 0.14), t(ay - 0.11), t(h), t(vx + 0.14), t(ay + 0.11), t(h + 0.34))
        b.tube_path(_T([(vx - 0.06, ay, h + 0.1), (vx + 0.06, ay, h + 0.1)]), t(0.1), "antler", sides=14 if det else 6, stage=0.9,
                    tint=0.55 + 0.05 * i)
        b.tube_path(_T([(vx, ay, h + 0.18), (vx, ay - 0.01, h + 0.33)]), t(0.03), "antler", sides=6 if det else 4, stage=0.9, tint=0.65)
        for s_ in (-1, 1):
            b.obox(_T([(vx, ay + s_ * 0.06, h + 0.1)])[0], (t(0.03), 0, 0), (0, t(s_ * 0.045), 0), (0, 0, t(0.025)), "antler",
                   stage=0.9, tint=0.6)


def vases(b, rng):
    """A collection of painted vases on a stepped marble bench: on its back step two amphorae and a hydria, orange
    with black bands (black-figure), on its front step a black bell krater with an orange band of figures, a black
    drinking cup on its stem and a slim black lekythos."""
    det = b.detail
    sd = 16 if det else 6
    x0, x1, ya, ym, yb = 9.0, 11.0, 10.0, 10.3, 10.65
    h1, h2 = 0.32, 0.64
    b.solid("vase bench", t(x0), t(ya), 0, t(x1), t(yb), t(h1))
    b.solid("vase bench", t(x0), t(ya), t(h1), t(x1), t(ym), t(h2))
    b.cbox(t(x0), t(ya), 0, t(x1 - x0), t(yb - ya), t(h1), t(0.012), "marble", stage=0.6, tint=0.55)
    b.cbox(t(x0 + 0.03), t(ya + 0.02), t(h1), t(x1 - x0 - 0.06), t(ym - ya - 0.02), t(h2 - h1), t(0.012), "marble", stage=0.62, tint=0.65)
    amph = [(0.06, 0), (0.07, 0.04), (0.13, 0.16), (0.14, 0.34), (0.11, 0.46), (0.05, 0.54), (0.04, 0.64), (0.055, 0.66), (0.0, 0.66)]
    yc = (ya + ym) / 2
    for k, ax in enumerate((x0 + 0.35, x1 - 0.35)):
        b.prop("amphora %d" % k, t(ax - 0.16), t(yc - 0.15), t(h2), t(ax + 0.16), t(yc + 0.15), t(h2 + 0.67))
        _pot(b, ax, yc, h2, amph, "orange_clay", 0.45 + 0.15 * k, bands=[(0.2, 0.36, "black_glaze"), (0.55, 0.64, "black_glaze")],
             handles=[((s * 0.04, 0, 0.6), (s * 0.11, 0, 0.59), (s * 0.12, 0, 0.47)) for s in (-1, 1)], sides=sd)
    hx = (x0 + x1) / 2
    hyd = [(0.07, 0), (0.08, 0.03), (0.15, 0.14), (0.16, 0.24), (0.12, 0.34), (0.05, 0.4), (0.045, 0.48), (0.07, 0.5), (0.0, 0.49)]
    b.prop("hydria", t(hx - 0.2), t(yc - 0.15), t(h2), t(hx + 0.2), t(yc + 0.15), t(h2 + 0.51))
    _pot(b, hx, yc, h2, hyd, "orange_clay", 0.55, bands=[(0.24, 0.34, "black_glaze")],
         handles=[((s * 0.14, 0, 0.18), (s * 0.19, 0, 0.22), (s * 0.15, 0, 0.27)) for s in (-1, 1)]
         + [((0, -0.05, 0.45), (0, -0.13, 0.4), (0, -0.13, 0.3))], sides=sd)
    yf = (ym + yb) / 2
    krat = [(0.07, 0), (0.08, 0.03), (0.055, 0.06), (0.1, 0.1), (0.15, 0.2), (0.19, 0.33), (0.2, 0.36), (0.18, 0.36), (0.0, 0.32)]
    b.prop("krater", t(hx - 0.22), t(yf - 0.17), t(h1), t(hx + 0.22), t(yf + 0.17), t(h1 + 0.37))
    _pot(b, hx, yf, h1, krat, "orange_clay", 0.5, bands=[(0.06, 0.16, "black_glaze"), (0.27, 0.36, "black_glaze")],
         handles=[((s * 0.14, 0, 0.18), (s * 0.2, 0, 0.2), (s * 0.17, 0, 0.25)) for s in (-1, 1)], sides=sd)
    if det:  # the figures on its band: black dancers as small strokes
        for i in range(10):
            a = 2 * math.pi * i / 10
            r = 0.155
            b.obox(_T([(hx + r * math.cos(a), yf + r * math.sin(a), h1 + 0.215)])[0], (t(-0.012 * math.sin(a)), t(0.012 * math.cos(a)), 0),
                   (t(0.006 * math.cos(a)), t(0.006 * math.sin(a)), 0), (0, 0, t(0.04)), "black_glaze", stage=0.94)
    cx = x0 + 0.4
    cup = [(0.04, 0), (0.04, 0.008), (0.012, 0.02), (0.012, 0.07), (0.07, 0.09), (0.13, 0.13), (0.12, 0.13), (0.0, 0.1)]
    b.prop("cup", t(cx - 0.17), t(yf - 0.14), t(h1), t(cx + 0.17), t(yf + 0.14), t(h1 + 0.14))
    _pot(b, cx, yf, h1, cup, "orange_clay", 0.45, bands=[(0.09, 0.13, "black_glaze")],
         handles=[((s * 0.11, 0, 0.12), (s * 0.16, 0, 0.125), (s * 0.13, 0, 0.115)) for s in (-1, 1)], sides=sd)
    lx = x1 - 0.4
    lek = [(0.04, 0), (0.045, 0.02), (0.05, 0.05), (0.055, 0.2), (0.05, 0.22), (0.02, 0.25), (0.015, 0.29), (0.03, 0.31), (0.0, 0.3)]
    b.prop("lekythos", t(lx - 0.08), t(yf - 0.08), t(h1), t(lx + 0.08), t(yf + 0.08), t(h1 + 0.32))
    _pot(b, lx, yf, h1, lek, "orange_clay", 0.4, bands=[(0.02, 0.2, "black_glaze")],
         handles=[((0.0, 0.0, 0.28), (0.035, 0.0, 0.27), (0.04, 0.0, 0.225))], sides=sd)


def _torso(h, waist, chest, hem, depth):
    """A bell cuirass as a surface of directions (bo_sculpt.blob): a flattened tube `h` m from its middle to the
    shoulders and to the hem, its half-width `chest` at the shoulders, `waist` a third of the way down, flaring to
    `hem` at the hem; `depth` its depth over its width; flat on top and at the hem (a super-ellipse, power 4), the
    two breasts and the belly's arch raised on its front (+z of the frame)."""
    import bo_sculpt as K

    def half_width(v):  # v from -1 (the hem) to 1 (the shoulders)
        if v >= -0.35:
            k = (v + 0.35) / 1.35
            return waist + (chest - waist) * (3 * k * k - 2 * k ** 3)
        k = (-0.35 - v) / 0.65
        return waist + (hem - waist) * k * k

    def rfn(x, y, z):
        r = 0.25
        for _ in range(8):  # the half-width depends on the height the point reaches: settle it
            a = half_width(max(-1.0, min(1.0, r * y / h)))
            side = math.sqrt((x / a) ** 2 + (z / (a * depth)) ** 2)
            r = (side ** 4 + (abs(y) / h) ** 4) ** -0.25
        if z > 0:  # the muscles chased in the bronze
            r += 0.016 * (K.bump3(x, y, z, 0.42, 0.4, 0.8, 0.06, 0.04, 0.2) + K.bump3(x, y, z, -0.42, 0.4, 0.8, 0.06, 0.04, 0.2))
            r += 0.008 * K.bump3(x, y, z, 0.0, -0.3, 0.95, 0.08, 0.1, 0.2)
        return r
    return rfn


def trophy(b, rng):
    """A trophy as raised on a battlefield and kept in the sanctuary: on a stone base an oak post with a crossbar at
    the shoulders; on it a bell cuirass of bronze with its chest and belly chased, the leather strips (pteryges) of
    its skirt below; on the post's top a Corinthian helmet (its face closed but for the eyes and the long slot of the
    mouth) under a tall black crest from front to back; on the bar's west arm a hoplite's shield, its bowl to the
    south with a broad rim and a black trident painted on it; a spear leaning on the bar's east arm, its butt on the
    ground."""
    import bo_corral as C
    import bo_sculpt as K
    det = b.detail
    side, up, fwd = (1, 0, 0), (0, 0, 1), (0, 1, 0)
    tx, ty = 10.0, 10.25
    b.solid("trophy base", t(tx - 0.4), t(ty - 0.35), 0, t(tx + 0.4), t(ty + 0.35), t(0.25))
    b.cbox(t(tx - 0.4), t(ty - 0.35), 0, t(0.8), t(0.7), t(0.25), t(0.015), "stone", stage=0.6, tint=0.5)
    b.prop("trophy", t(tx - 0.95), t(ty - 0.25), t(0.25), t(tx + 0.82), t(ty + 0.3), t(2.5))
    b.box(t(tx - 0.045), t(ty - 0.045), t(0.25), t(0.09), t(0.09), t(1.8), "wood", stage=0.88, tint=0.45)  # the post
    bar_z = 1.52
    b.box(t(tx - 0.8), t(ty - 0.04), t(bar_z), t(1.55), t(0.08), t(0.08), "wood", stage=0.88, tint=0.5)  # the crossbar
    # The cuirass: its shoulders just under the bar, its hem at 1.0 m.
    cz, ch = 1.27, 0.26
    K.blob(b, (tx, ty + 0.005, cz), side, up, fwd, _torso(ch, 0.17, 0.21, 0.195, 0.62), "bronze",
           rings=16 if det else 6, segs=20 if det else 8, stage=0.9, tint=0.6)
    if det:
        # the rolled edges at the neck and at the hem, and the shoulder guards over the bar
        for zz, rr in ((cz + ch - 0.02, 0.07), (cz - ch + 0.015, None)):
            if rr:
                ring = [(tx + rr * math.cos(2 * math.pi * i / 16), ty + 0.005 + 0.75 * rr * math.sin(2 * math.pi * i / 16), zz)
                        for i in range(17)]
                b.tube_path(_T(ring), t(0.012), "bronze", sides=5, stage=0.91, tint=0.75, caps=False)
        for sgn in (-1, 1):
            b.obox(_T([(tx + sgn * 0.14, ty + 0.005, cz + ch - 0.005)])[0], (t(0.06), 0, t(-sgn * 0.012)), (0, t(0.1), 0),
                   (t(0.004), 0, t(0.018)), "bronze", stage=0.91, tint=0.7)
    for k in range(9 if det else 5):  # the pteryges: leather strips round the front and sides below the hem
        a = math.radians(-80 + 160 * k / (8 if det else 4))
        px, py = tx + 0.19 * math.sin(a), ty + 0.005 + 0.12 * math.cos(a)
        b.obox(_T([(px, py, cz - ch - 0.08)])[0], (t(0.026 * math.cos(a)), t(-0.026 * math.sin(a)), 0),
               (t(0.008 * math.sin(a)), t(0.008 * math.cos(a)), 0), (0, 0, t(0.09)), "dark_wood", stage=0.9, tint=0.35 + 0.05 * (k % 2))
    # The Corinthian helmet on the post's top, its face to the south.
    hz = 1.8
    prof = [(0.112, 0.0), (0.118, 0.06), (0.128, 0.15), (0.13, 0.22), (0.118, 0.29), (0.085, 0.34), (0.04, 0.37), (0.0, 0.375)]
    b.lathe(t(tx), t(ty), t(hz), [(t(r), t(h)) for r, h in prof], "bronze", sides=20 if det else 8, stage=0.92, tint=0.62,
            smooth=det)
    if det:
        fy = ty + 0.118  # the face's surface at the eyes and the mouth
        for sgn in (-1, 1):  # the almond eyes
            b.obox(_T([(tx + sgn * 0.045, fy + 0.012, hz + 0.19)])[0], (t(0.03), t(-sgn * 0.006), t(sgn * 0.004)),
                   (0, t(0.012), 0), (0, 0, t(0.013)), "black_paint", stage=0.93)
        b.box(t(tx - 0.016), t(fy - 0.01), t(hz), t(0.032), t(0.02), t(0.18), "black_paint", stage=0.93)  # the mouth's slot
        b.box(t(tx - 0.012), t(fy + 0.004), t(hz + 0.175), t(0.024), t(0.012), t(0.025), "bronze", stage=0.93, tint=0.7)  # nose guard
    b.box(t(tx - 0.012), t(ty - 0.1), t(hz + 0.36), t(0.024), t(0.2), t(0.05), "bronze", stage=0.93, tint=0.5)  # the crest's holder
    n = 12 if det else 5
    crest = [(tx, ty + 0.17 - 0.42 * i / n, hz + 0.43 + 0.08 * math.sin(math.pi * i / n) - 0.06 * i / n) for i in range(n + 1)]
    for i in range(n):
        p0, p1 = crest[i], crest[i + 1]
        b.obox(_T([((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 - 0.02)])[0], (0, t((p1[1] - p0[1]) / 2 + 0.006), 0),
               (t(0.025), 0, 0), (0, 0, t(0.065)), "black_cloth", stage=0.94, tint=0.4)
    # The hoplite's shield on the west arm, hung from the bar by a strap: a shallow bronze bowl to the south with a
    # broad flat rim, a black trident painted in the middle.
    sx, sz, sr = tx - 0.53, 1.17, 0.31
    K.revolve(b, (sx, ty + 0.05, sz), (0.0, 1.0, 0.0),
              [(sr, 0.0), (sr + 0.01, 0.015), (sr - 0.005, 0.03), (sr - 0.05, 0.03), (sr - 0.12, 0.07), (sr - 0.22, 0.09), (0.0, 0.095)],
              "bronze", sides=28 if det else 10, stage=0.93, tint=0.55)
    b.box(t(sx - 0.025), t(ty + 0.0), t(sz + sr - 0.02), t(0.05), t(0.05), t(bar_z - sz - sr + 0.04), "dark_wood", stage=0.93)  # the strap
    if det:
        fy = ty + 0.05 + 0.088  # the bowl's face where the trident lies
        b.box(t(sx - 0.009), t(fy), t(sz - 0.15), t(0.018), t(0.012), t(0.26), "black_paint", stage=0.94)  # the shaft
        b.box(t(sx - 0.08), t(fy - 0.004), t(sz + 0.07), t(0.16), t(0.012), t(0.018), "black_paint", stage=0.94)  # the bar of the head
        for dx in (-0.075, 0.0, 0.075):  # its three prongs
            b.box(t(sx + dx - 0.008), t(fy - (0.004 if dx else 0.0)), t(sz + 0.085), t(0.016), t(0.012), t(0.08), "black_paint", stage=0.94)
    # The spear leaning on the east arm's end, its head over the bar, its butt on the ground to the south-east.
    touch = (tx + 0.7, ty + 0.04 + 0.018, bar_z + 0.08)
    foot = (tx + 0.78, ty + 0.27, 0.02)
    d = [touch[i] - foot[i] for i in range(3)]
    n_ = math.sqrt(sum(v * v for v in d))
    d = [v / n_ for v in d]
    top = tuple(foot[i] + d[i] * 2.15 for i in range(3))
    C.limb(b, [foot, top], [0.018, 0.016], "wood", tint=0.55, fine=det)
    tip = tuple(top[i] + d[i] * 0.2 for i in range(3))
    C.limb(b, [top, tip], [0.03, 0.004], "bronze", tint=0.7, fine=det)


def build(b, rng, story_name, room):
    b.wonk = 0.33  # the hand-made swell grows with the distance from the middle (bo_asset._wonk): 6 tiles wide, a
    # third of it bends the ends as far as a 2-tile building's (some 5 cm), not 15 cm (the far view's eaves)
    base(b, rng)
    stairs(b, rng)
    peristyle(b, rng)
    cella(b, rng, room)
    entablature(b, rng)
    roof(b, rng)
    forecourt(b, rng)
    dial(b, rng)
    pool(b, rng)
    green(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 40)
    b.scaffold(height=t(10.0))
    if not b.detail:
        return
    b.loop_anim = (PERIOD, dial_pose)
    b.loop_allow = ("dial", "dial post", "dial pier")
