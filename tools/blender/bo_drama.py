"""The drama school (Z:107-108; docs/gameplay/09-kultura.md; docs/STYL-BUDOWLI.md ch. 58).

Mechanics unchanged (data/buildings.json, data/building_stats.json): 3x3 by a road, 10 workers, no risk of fire, a
risk of falling down, no appeal; it trains a few actors a month, who walk to a theatre. Pattern (S-008, eZeus,
analysis only): one image and a work overlay. Our own (common knowledge, no shapes taken): the school is a small
theatre where actors rehearse (owner, 2026-12-03: "niech stanie się skene i proskenion a reszta to widownia w
półokręgu i Orchestra w środku"): the stage building (skene) with a door in its middle; before it the proskenion, a
low colonnade with painted panels (pinakes) between its columns, its roof the actors' platform (logeion); the round
orchestra of beaten sand in a stone kerb for the chorus, the altar of Dionysus (thymele) at its middle; the seats
(cavea) in rows round half of it, cut by stepped aisles; the passages between the seats and the stage (parodoi).
The scenery was changed by the periaktoi, three-sided prisms on pivots at the logeion's ends, a different scene
painted on each face (Vitruvius V.6), turned by hand; a god came down from above hung on the crane (mechane); the
actors wore masks of stiffened linen, the tragic mouth turned down, the comic up.

The school (6 x 6 m, x east, y south, the camera from the south-east): at the back the skene of blue-grey ashlar
(culture, ch. 2) under slate-blue tiles on a plinth as high as the logeion, two masks over its door, pinakes on its
face; before it the proskenion and on the logeion the two periaktoi, turning a third of a turn together three times
in the work loop (sea, grove, city); in the middle the orchestra; to the south the cavea of five rows, low (1.0 m at
its back) so the camera sees the stage over it; a path of slabs from the road round the cavea's west end into the
west parodos. The stories: the altar of Dionysus in the orchestra, the masks in the east parodos, the crane by the
skene's east end, its rope over the logeion ending in a bronze hook (where an actor will hang, owner 2026-12-03).
"""
import math
import random

import bo_detail as D
import bo_sculpt as K
from bo_asset import makes
from bo_detail import t
from bo_gymnasium import arc_solids, sector

BASE = 0.9  # the skene's floor and the logeion's
HALL = (1.0, 0.25, 4.0, 1.1)  # the skene's walls (m): x, y, w, d
THICK = 0.3
WALL_H = 2.0
TOP = BASE + WALL_H
DOOR_W, DOOR_H = 0.8, 1.6
RISE = 0.4
OVER = 0.3
PROSK = (1.0, 1.4, 5.0, 2.24)  # the proskenion (x0, y0, x1, y1), the logeion on it at BASE
PLANK = 0.05
COLS = 9  # the proskenion's columns
COL_Y = 2.15
PRISMS = ((1.4, 1.81), (4.6, 1.81))  # the periaktoi's pivots on the logeion
PR_R = 0.3  # a periaktos's corner radius (its face 0.52 m wide)
PR_Z = (BASE + 0.03, BASE + 1.55)  # its body's foot and head
PERIOD = 8.0
TURN = 0.9  # each third of a turn takes 0.9 s, then the scene stands
OC = (3.0, 3.35)  # the orchestra's middle
ORCH_R = 0.97  # its sand; the kerb to KERB_R
KERB_R = 1.1
ROW0, TREAD, RISER, ROWS = 1.1, 0.27, 0.2, 5  # the cavea: five rows of seats round the orchestra's south half
BACK = (ROW0 + ROWS * TREAD, ROW0 + ROWS * TREAD + 0.13)  # its back wall (radii)
AISLES = (math.pi / 4, math.pi / 2, 3 * math.pi / 4)  # the stepped aisles (angles; pi / 2 due south)
AISLE_W = 0.4
END_T = 0.14  # the cavea's end walls (analemmata), north of its diameter
MAST = (5.62, 0.7)  # the crane's mast
TIP = (3.6, 1.95, 3.97)  # the boom's tip over the logeion
HOOK_Z = 2.25  # the rope's hook, where an actor will hang
STORIES = {"dionysus": "ołtarz Dionizosa (thymele) pośrodku orchestry: ołtarz z wieńcem bluszczu, brązowym kantarosem i kiścią winogron, amfora wina",
           "masks": "maski: stojak z trzema maskami (tragiczna, komiczna, satyra) i skrzynia z kostiumem w parodosie wschodnim",
           "mechane": "żuraw (mechane) przy wschodnim końcu skene: maszt, wysięgnik nad logejonem, lina z brązowym hakiem, na którym zawiśnie aktor, przeciwwaga i kołowrót"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


@makes("cloth")
def mask(b, x, y, z, kind, s=1.0, part="linen", stage=0.9):
    """A theatre mask of stiffened linen facing south (+y), its middle at (x, y, z) (m): an oval face, dark eye
    holes, the mouth an open arc (tragic down, comic up, satyr wide with a beard), brows; ochre hair for the comic,
    a dark beard for the satyr."""
    rx, rz, d = 0.1 * s, 0.14 * s, 0.05 * s
    K.blob(b, (x, y, z), (1, 0, 0), (0, 0, 1), (0, 1, 0),
           lambda u, v, w: 1.0 / math.sqrt((u / rx) ** 2 + (v / rz) ** 2 + (w / d) ** 2),
           part, rings=10 if b.detail else 5, segs=14 if b.detail else 6, stage=stage, tint=0.75)
    if not b.detail:
        return

    def on(ux, uz, out=0.003):  # a point on the face's front at (ux, uz) from its middle
        f = 1.0 - (ux / rx) ** 2 - (uz / rz) ** 2
        return (x + ux, y + d * math.sqrt(max(f, 0.0)) + out, z + uz)
    for sd in (-1, 1):  # the eye holes, the brows over them
        c = on(sd * 0.038 * s, 0.03 * s, 0.0)
        K.blob(b, c, (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda u, v, w: 1.0 / math.sqrt((u / (0.02 * s)) ** 2 + (v / (0.013 * s)) ** 2 + (w / (0.006 * s)) ** 2),
               "black_paint", rings=5, segs=8, stage=stage + 0.01)
        tilt = {"tragic": 0.022, "comic": -0.012, "satyr": -0.02}[kind] * s
        b.tube_path(_T([on(sd * 0.012 * s, 0.06 * s + tilt), on(sd * 0.04 * s, 0.065 * s), on(sd * 0.065 * s, 0.055 * s - tilt * 0.5)]),
                    t(0.005 * s), "black_paint", sides=4, stage=stage + 0.01)
    bend = {"tragic": -0.025, "comic": 0.028, "satyr": 0.018}[kind] * s
    wide = 0.05 * s if kind == "satyr" else 0.036 * s
    b.tube_path(_T([on(-wide, -0.055 * s + bend), on(-wide * 0.5, -0.065 * s + bend * 0.25), on(0.0, -0.068 * s),
                    on(wide * 0.5, -0.065 * s + bend * 0.25), on(wide, -0.055 * s + bend)]), t(0.009 * s), "red_paint",
                sides=5, stage=stage + 0.01)
    if kind == "comic":  # a roll of ochre curls over the brow
        b.tube_path(_T([on(-0.08 * s + 0.16 * s * k / 8, (0.1 + 0.012 * math.sin(k * 2.2)) * s, -0.004) for k in range(9)]),
                    t(0.016 * s), "ochre", sides=6, stage=stage + 0.01)
    if kind == "satyr":  # a pointed dark beard under the mouth
        b.tube_path(_T([on(-0.05 * s, -0.08 * s, -0.01), on(0.0, -0.17 * s, 0.02), on(0.05 * s, -0.08 * s, -0.01)]),
                    t(0.018 * s), "black_paint", sides=6, stage=stage + 0.01)


def skene(b, rng, room):
    """The stage building: a hall on a plinth as high as the logeion, its door onto it, the roof along x; two masks
    over the door, a painted panel (pinax) each side of it."""
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="stone_cool", block=(0.5, 0.28),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)], ornate=True)
    fy = y + d + 0.032  # the skene's front face, past its solid (3 cm out)
    for k, kind in enumerate(("tragic", "comic")):
        mx = x + w / 2 + (k - 0.5) * 0.34
        zm = BASE + DOOR_H + 0.16
        b.prop("skene mask %d" % k, t(mx - 0.08), t(fy), t(zm - 0.12), t(mx + 0.08), t(fy + 0.05), t(zm + 0.12))
        mask(b, mx, fy + 0.005, zm, kind, s=0.7, stage=0.85)
    if b.detail:
        z0, z1 = BASE + 0.3, BASE + 1.35
        for k, (px, part) in enumerate(((1.85, "painted_wood_blue"), (3.55, "painted_wood_ochre"))):
            b.prop("pinax %d" % k, t(px - 0.04), t(fy), t(z0), t(px + 0.64), t(fy + 0.08), t(z1))
            b.box(t(px - 0.04), t(fy), t(z0), t(0.68), t(0.04), t(z1 - z0), "dark_wood", stage=0.8, tint=0.4)
            b.hexa(_T([(px + dx, fy + dy, zz) for zz in (z0 + 0.04, z1 - 0.04) for dy in (0.06, 0.07) for dx in (0.0, 0.6)]),
                   part, stage=0.82)
            if k == 0:  # waves on the sea
                for r in range(3):
                    zz = z0 + 0.25 + 0.22 * r
                    b.tube_path(_T([(px + 0.05 + 0.5 * j / 10, fy + 0.073, zz + 0.025 * math.sin(j * 1.9 + r)) for j in range(11)]),
                                t(0.008), "plaster", sides=4, stage=0.84)
            else:  # a little temple front
                for j in range(4):
                    b.box(t(px + 0.12 + 0.11 * j), t(fy + 0.07), t(z0 + 0.2), t(0.035), t(0.006), t(0.45), "plaster", stage=0.84)
                b.box(t(px + 0.08), t(fy + 0.07), t(z0 + 0.15), t(0.44), t(0.006), t(0.05), "plaster", stage=0.84)
                b.box(t(px + 0.08), t(fy + 0.07), t(z0 + 0.65), t(0.44), t(0.006), t(0.05), "plaster", stage=0.84)
                b.tube_path(_T([(px + 0.08, fy + 0.076, z0 + 0.71), (px + 0.3, fy + 0.076, z0 + 0.87), (px + 0.52, fy + 0.076, z0 + 0.71),
                                (px + 0.08, fy + 0.076, z0 + 0.71)]), t(0.01), "red_paint", sides=4, stage=0.84)
    D.tiled_roof(b, x, y, w, d, TOP, RISE, rng, along_x=True, overhang=OVER, antefix=True, tiles="roof_slate",
                 gable="stone_cool")
    if b.detail:
        D.acroteria(b, x, y, w, d, TOP, RISE * D.ROOF_STEEP, OVER, size=0.26)


def proskenion(b, rng):
    """The proskenion: a body of stone, before it a row of small Doric columns on a marble step, painted panels
    between them, a beam over them; on it the logeion, a floor of planks with a marble edge."""
    x0, y0, x1, y1 = PROSK
    g = random.Random(b.name.replace("_lod1", "") + " proskenion")
    b.solid("proskenion", t(x0), t(y0), 0, t(x1), t(y1 + 0.01), t(BASE), block="stage")
    det = b.detail
    core = BASE - PLANK
    face = 2.07  # the body's front, the columns before it
    b.box(t(x0), t(y0), 0, t(x1 - x0), t(face - y0), t(core), "stone_cool", stage=0.1, tint=0.45)
    b.cbox(t(x0), t(face), 0, t(x1 - x0), t(y1 - face), t(0.12), t(0.01), "marble", stage=0.12, tint=0.6)
    b.cbox(t(x0), t(face), t(0.71), t(x1 - x0), t(y1 - 0.01 - face), t(core - 0.71), t(0.008), "stone_cool", stage=0.2, tint=0.55)
    for k in range(COLS):
        cx = x0 + 0.06 + (x1 - x0 - 0.12) * k / (COLS - 1)
        b.lathe(t(cx), t(COL_Y), t(0.12), [(t(0.055), 0), (t(0.045), t(0.48)), (t(0.0), t(0.48))], "marble",
                sides=12 if det else 6, stage=0.15, tint=0.6)
        if det:  # the echinus and the abacus
            b.lathe(t(cx), t(COL_Y), t(0.595), [(t(0.046), 0), (t(0.07), t(0.085)), (t(0.07), t(0.115)), (t(0.0), t(0.115))],
                    "marble", sides=12, stage=0.16, tint=0.65)  # the echinus and the abacus over it
        if det and k < COLS - 1:  # a pinax between this column and the next
            nx = x0 + 0.06 + (x1 - x0 - 0.12) * (k + 1) / (COLS - 1)
            part = ("painted_wood_blue", "painted_wood_ochre")[k % 2]
            b.hexa(_T([(px, py, pz) for pz in (0.16, 0.66) for py in (face + 0.001, face + 0.011) for px in (cx + 0.09, nx - 0.09)]),
                   part, stage=0.18, tint=g.uniform(0.4, 0.6))
            mx = (cx + nx) / 2  # a white garland painted across it
            b.tube_path(_T([(mx - 0.13 + 0.26 * j / 8, face + 0.014, 0.55 - 0.08 * math.sin(math.pi * j / 8)) for j in range(9)]),
                        t(0.008), "plaster", sides=4, stage=0.19)
    n = 6  # the logeion's planks along x
    for i in range(n):
        py0 = y0 + (y1 - 0.04 - y0) * i / n + (0.004 if det else 0)
        py1 = y0 + (y1 - 0.04 - y0) * (i + 1) / n - (0.004 if det else 0)
        b.box(t(x0 + 0.02), t(py0), t(core), t(x1 - x0 - 0.04), t(py1 - py0), t(PLANK), "wood", stage=0.3,
              tint=g.uniform(0.4, 0.65))
    b.hexa(_T([(xx, yy, zz) for zz in (core - 0.02, BASE + 0.01) for yy in (y1 - 0.06, y1 + 0.005) for xx in (x0 - 0.01, x1 + 0.01)]),
           "marble", stage=0.32, tint=0.65)  # the marble edge


def orchestra(b, rng):
    """The orchestra: a round floor of sand raked smooth in a kerb of stone."""
    g = random.Random(b.name.replace("_lod1", "") + " orchestra")
    det = b.detail
    h = ORCH_R * 0.7
    b.solid("orchestra", t(OC[0] - h), t(OC[1] - h), 0, t(OC[0] + h), t(OC[1] + h), t(0.04), block="orchestra")
    arc_solids(b, "orchestra", OC, h * 0.95, ORCH_R, 0.0, 2 * math.pi, 0.0, 0.04, 16, block="orchestra")
    arc_solids(b, "orchestra kerb", OC, ORCH_R, KERB_R, 0.0, 2 * math.pi, 0.0, 0.07, 16, block="orchestra")
    n = 20 if det else 8
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        gap = 0.004 / KERB_R if det else 0.0
        sector(b, OC, ORCH_R, KERB_R, a0 + gap, a1 - gap, 0.0, 0.07, 0.07, "stone", stage=0.2, tint=g.uniform(0.4, 0.6),
               segs=2 if det else 1)
    b.lathe(t(OC[0]), t(OC[1]), 0, [(t(ORCH_R + 0.002), 0), (t(ORCH_R + 0.002), t(0.03)), (t(0.0), t(0.03))], "sand",
            sides=48 if det else 16, stage=0.3, tint=0.6)
    if det:
        for k in range(3):  # the rake's rings
            rr = 0.5 + 0.17 * k
            b.tube_path(_T([(OC[0] + rr * math.cos(2 * math.pi * j / 40), OC[1] + rr * math.sin(2 * math.pi * j / 40), 0.032)
                            for j in range(41)]), t(0.007), "sand", sides=4, stage=0.9, tint=0.3)


def _row(i):
    """Row i of the cavea: its radii (m) and the height of its seat."""
    r0 = ROW0 + TREAD * i
    return r0, r0 + TREAD, RISER * (i + 1)


def cavea(b, rng):
    """The seats: five rows round the orchestra's south half, each a ring of stone blocks with a seat slab on top,
    the front row of marble (the seats of honour); three aisles of half steps up through them; a back wall of
    ashlar and an end wall on each side of the diameter."""
    g = random.Random(b.name.replace("_lod1", "") + " cavea")
    det = b.detail
    for i in range(ROWS):
        r0, r1, zt = _row(i)
        rm = (r0 + r1) / 2
        arc_solids(b, "cavea row", OC, r0, r1, 0.0, math.pi, 0.0, zt, 8 + 3 * i, block="cavea")
        hw = AISLE_W / 2 / rm
        cuts = [0.0] + [a + s * hw for a in AISLES for s in (-1, 1)] + [math.pi]
        for k in range(0, len(cuts), 2):  # the wedges of seats between the aisles
            a0, a1 = cuts[k], cuts[k + 1]
            if not det:
                sector(b, OC, r0, r1, a0, a1, 0.0, zt, zt, "stone", stage=0.1, tint=0.5, segs=3)
                continue
            m = max(1, round((a1 - a0) * rm / 0.55))
            for j in range(m):
                s0, s1 = a0 + (a1 - a0) * j / m, a0 + (a1 - a0) * (j + 1) / m
                gap = 0.004 / rm
                s0, s1 = s0 + (gap if j else 0.0), s1 - (gap if j < m - 1 else 0.0)
                sector(b, OC, r0, r1, s0, s1, 0.0, zt - 0.05, zt - 0.05, "stone_cool", stage=0.1, tint=g.uniform(0.4, 0.6),
                       segs=2)
                sector(b, OC, r0 - 0.03, r1, s0, s1, zt - 0.05, zt, zt, "marble" if i == 0 else "stone", stage=0.14,
                       tint=g.uniform(0.45, 0.7), segs=2)
        for a in AISLES:  # two half steps a row
            sector(b, OC, r0, rm, a - hw, a + hw, 0.0, zt - RISER / 2, zt - RISER / 2, "stone", stage=0.12, tint=0.62,
                   segs=1)
            sector(b, OC, rm, r1, a - hw, a + hw, 0.0, zt, zt, "stone", stage=0.12, tint=0.62, segs=1)
    # The back wall of ashlar with a coping.
    w0, w1 = BACK
    top = RISER * ROWS + 0.1
    arc_solids(b, "cavea back", OC, w0, w1, 0.0, math.pi, 0.0, top + 0.04, 24, block="cavea")
    if det:
        z, row = 0.0, 0
        while z < top - 0.01:
            z1 = min(z + 0.28, top)
            n = 14
            for i in range(n + 1):
                a = max(0.0, (i - 0.5 * (row % 2)) / n) * math.pi
                c = min(1.0, (i + 1 - 0.5 * (row % 2)) / n) * math.pi
                if c - a < 1e-3:
                    continue
                gap = 0.004 / w1
                sector(b, OC, w0, w1, a + (gap if a > 0 else 0), c - (gap if c < math.pi else 0), z, z1 - 0.004, z1 - 0.004,
                       "stone_cool", stage=0.1, tint=g.uniform(0.4, 0.6), segs=3)
            z, row = z1, row + 1
    else:
        sector(b, OC, w0, w1, 0.0, math.pi, 0.0, top, top, "stone_cool", stage=0.1, tint=0.5, segs=8)
    sector(b, OC, w0 - 0.02, w1 + 0.02, 0.0, math.pi, top, top + 0.04, top + 0.04, "stone_cool", stage=0.16, tint=0.7,
           segs=24 if det else 8)
    # The end walls, their tops stepping up with the rows.
    for s in (-1, 1):
        xa, xb = OC[0] + s * ROW0, OC[0] + s * (w1 + 0.02)
        lo, hi = min(xa, xb), max(xa, xb)
        b.solid("cavea end", t(lo), t(OC[1] - END_T), 0, t(hi), t(OC[1]), t(top + 0.04), block="cavea")
        z0, z1 = RISER + 0.04, top + 0.04
        b.hexa(_T([(xx, yy, (z0 if xx == xa else z1) if up else 0.0) for up in (False, True)
                   for yy in (OC[1] - END_T, OC[1]) for xx in (lo, hi)]), "stone_cool", stage=0.1, tint=0.55)


def path(b):
    """A path of slabs from the road round the cavea's west end into the west parodos."""
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    line = [(0.95, 5.78), (0.3, 4.75), (0.24, 3.6), (0.5, 2.98), (1.65, 2.86)]
    k = 0
    for (ax, ay), (bx, by) in zip(line, line[1:]):
        ln = math.hypot(bx - ax, by - ay)
        n = max(1, round(ln / 0.4))
        for j in range(n):
            f = (j + 0.5) / n
            cx, cy = ax + (bx - ax) * f, ay + (by - ay) * f
            sw = g.uniform(0.28, 0.32)
            b.solid("path %d" % k, t(cx - sw / 2), t(cy - sw / 2), 0, t(cx + sw / 2), t(cy + sw / 2), t(0.11), block="path")
            b.cbox(t(cx - sw / 2), t(cy - sw / 2), 0, t(sw), t(sw), t(0.11), t(0.02), "stone", stage=0.1, tint=g.uniform(0.35, 0.65))
            k += 1


def _face(c, k, u, z, out):
    """A point (m) on face k of a periaktos about c: u along the face (0 at its corner k), z up, `out` off it."""
    a0, a1 = 2 * math.pi * k / 3, 2 * math.pi * (k + 1) / 3
    p0 = (c[0] + PR_R * math.cos(a0), c[1] + PR_R * math.sin(a0))
    p1 = (c[0] + PR_R * math.cos(a1), c[1] + PR_R * math.sin(a1))
    an = a0 + math.pi / 3
    return (p0[0] + (p1[0] - p0[0]) * u + math.cos(an) * out, p0[1] + (p1[1] - p0[1]) * u + math.sin(an) * out, z)


def _panel(b, c, k, u0, u1, z0, z1, out0, out1, part, stage=0.86, tint=0.5):
    """A flat board on face k of a periaktos: from u0 to u1 along it, z0 to z1 up, out0 to out1 off it."""
    pts = [_face(c, k, u, z, o) for z in (z0, z1) for o in (out0, out1) for u in (u0, u1)]
    b.hexa(_T(pts), part, stage=stage, tint=tint)


def periaktos(b, rng, c, group):
    """A periaktos: a three-sided prism of dark wood on a bronze turntable, a scene painted on each face: the sea
    with a ship, a grove, a city's temple; its own loop group (it turns about its pivot)."""
    z0, z1 = PR_Z
    b.lathe(t(c[0]), t(c[1]), t(BASE), [(t(0.09), 0), (t(0.09), t(0.03)), (t(0.0), t(0.03))], "bronze", sides=12, stage=0.6,
            tint=0.5)  # the turntable on its pin (it stands)
    if not b.detail:
        b.prop("periaktos %d" % group, t(c[0] - PR_R), t(c[1] - PR_R), t(BASE), t(c[0] + PR_R), t(c[1] + PR_R), t(z1 + 0.05))
    b.loop = group if b.detail else None
    b.lathe(t(c[0]), t(c[1]), t(z0), [(t(PR_R - 0.02), 0), (t(PR_R - 0.02), t(z1 - z0)), (t(0.0), t(z1 - z0))], "dark_wood",
            sides=3, stage=0.8, tint=0.4)
    for zz in (z0, z1 - 0.05):  # the head and the foot: a frame a little wider
        b.lathe(t(c[0]), t(c[1]), t(zz), [(t(PR_R + 0.02), 0), (t(PR_R + 0.02), t(0.05)), (t(0.0), t(0.05))], "dark_wood",
                sides=3, stage=0.8, tint=0.3)
    if b.detail:
        lo, hi = z0 + 0.1, z1 - 0.1
        s, q = (hi - lo) / 1.82, PR_R / 0.43  # the scenes drawn for a face 1.82 m high and 0.74 m wide
        # the sea: blue, rows of white waves, a black ship with a white sail
        _panel(b, c, 0, 0.07, 0.93, lo, hi, -0.005, 0.012, "painted_wood_blue")
        for r in range(4):
            zz = lo + (0.25 + 0.3 * r) * s
            b.tube_path(_T([_face(c, 0, 0.12 + 0.76 * j / 12, zz + 0.03 * s * math.sin(j * 1.8 + r), 0.016) for j in range(13)]),
                        t(0.008), "plaster", sides=4, stage=0.88)
        _panel(b, c, 0, 0.32, 0.68, lo + 1.35 * s, lo + 1.43 * s, 0.012, 0.018, "black_paint", stage=0.88)
        _panel(b, c, 0, 0.495, 0.505, lo + 1.43 * s, lo + 1.75 * s, 0.012, 0.018, "black_paint", stage=0.88)
        _panel(b, c, 0, 0.4, 0.6, lo + 1.48 * s, lo + 1.72 * s, 0.018, 0.022, "plaster", stage=0.88)
        # the grove: a white sky, a green hill, three trees
        _panel(b, c, 1, 0.07, 0.93, lo, hi, -0.005, 0.012, "painted_wood_white")
        _panel(b, c, 1, 0.07, 0.93, lo, lo + 0.45 * s, 0.012, 0.016, "painted_wood_green", stage=0.88, tint=0.6)
        for j, u in enumerate((0.25, 0.5, 0.75)):
            h = (0.55, 0.8, 0.6)[j] * s
            _panel(b, c, 1, u - 0.015, u + 0.015, lo + 0.45 * s, lo + 0.45 * s + h, 0.012, 0.018, "ochre", stage=0.88)
            p = _face(c, 1, u, lo + 0.5 * s + h, 0.018)
            an = 2 * math.pi / 3 + math.pi / 3
            nrm = (math.cos(an), math.sin(an), 0.0)
            tan = (-math.sin(an), math.cos(an), 0.0)
            K.blob(b, p, tan, (0, 0, 1), nrm, lambda qq, v, w: 1.0 / math.sqrt((qq / (0.11 * q)) ** 2 + (v / (0.16 * s)) ** 2 + (w / 0.008) ** 2),
                   "painted_wood_green", rings=6, segs=10, stage=0.89, tint=0.2)
        # the city: ochre, a white temple front with a red pediment
        _panel(b, c, 2, 0.07, 0.93, lo, hi, -0.005, 0.012, "painted_wood_ochre")
        base = lo + 0.5 * s
        _panel(b, c, 2, 0.2, 0.8, base, base + 0.08 * s, 0.012, 0.018, "plaster", stage=0.88)
        for j in range(4):
            u = 0.26 + 0.16 * j
            _panel(b, c, 2, u - 0.02, u + 0.02, base + 0.08 * s, base + 0.7 * s, 0.012, 0.018, "plaster", stage=0.88)
        _panel(b, c, 2, 0.2, 0.8, base + 0.7 * s, base + 0.78 * s, 0.012, 0.018, "plaster", stage=0.88)
        b.tube_path(_T([_face(c, 2, 0.2, base + 0.8 * s, 0.018), _face(c, 2, 0.5, base + 1.02 * s, 0.018), _face(c, 2, 0.8, base + 0.8 * s, 0.018),
                        _face(c, 2, 0.2, base + 0.8 * s, 0.018)]), t(0.012), "red_paint", sides=4, stage=0.88)
        # the corner posts: rounded edges of the frame
        for k in range(3):
            a = 2 * math.pi * k / 3
            b.log((t(c[0] + (PR_R - 0.01) * math.cos(a)), t(c[1] + (PR_R - 0.01) * math.sin(a)), t(z0 + 0.05)),
                  (t(c[0] + (PR_R - 0.01) * math.cos(a)), t(c[1] + (PR_R - 0.01) * math.sin(a)), t(z1 - 0.05)), t(0.025), sides=6,
                  stage=0.82, tint=0.35)
    b.loop = None


def turn_angle(time):
    """A periaktos's turn (radians) at `time`: three thirds of a turn in the loop, each in TURN s eased in and out
    (pushed by hand from rest to rest), the scene standing between them."""
    third = PERIOD / 3
    tt = time % PERIOD
    k = int(tt // third)
    f = min(1.0, (tt - k * third) / TURN)
    e = f * f * (3 - 2 * f)
    return 2 * math.pi / 3 * (k + e)


@makes("plant")
def court(b, rng):
    """A cypress at the west parodos (clear of the camera's view of the orchestra), laurels in pots by the east
    parodos and in the south-east corner, ivy on the skene's
    west wall, a role's scroll left on the logeion."""
    import bo_palace as P
    P.cypress(b, rng, 0.52, 2.2, z=0.02, h=2.4)
    D.potted_plant(b, 5.45, 5.45, scale=0.55, rng=rng, name="laurel south-east", bloom=None)
    D.potted_plant(b, 5.6, 1.85, scale=0.55, rng=rng, name="laurel east", bloom=None)
    if b.detail:
        D.ivy(b, HALL[0], HALL[1] + 0.2, 0.7, BASE, BASE + 1.5, rng, along_x=False, out=-1)
        sx, sy, a = 2.15, 2.02, 0.3  # on the logeion, by the west pinax
        ux, uy = math.cos(a), math.sin(a)
        b.prop("scroll", t(sx - 0.16), t(sy - 0.1), t(BASE), t(sx + 0.16), t(sy + 0.1), t(BASE + 0.05))
        b.log((t(sx - 0.13 * ux), t(sy - 0.13 * uy), t(BASE + 0.022)), (t(sx + 0.13 * ux), t(sy + 0.13 * uy), t(BASE + 0.022)),
              t(0.02), sides=8, stage=0.95, tint=0.7)


def crane(b):
    """The mechane east of the skene: a mast on a stone block braced by three struts, a winch at its foot, a boom
    pivoted on its top reaching over the roof to the logeion, a counterweight on its short end; the rope from the
    winch up the mast, along the boom and down over the logeion to a bronze ring and hook (an actor's harness will
    hang on it)."""
    det = b.detail
    mx, my = MAST
    top = 4.2
    b.solid("mechane block", t(mx - 0.2), t(my - 0.2), 0, t(mx + 0.2), t(my + 0.2), t(0.25))
    b.cbox(t(mx - 0.2), t(my - 0.2), 0, t(0.4), t(0.4), t(0.25), t(0.02), "stone", stage=0.5, tint=0.45)
    b.solid("mechane mast", t(mx - 0.08), t(my - 0.08), t(0.25), t(mx + 0.08), t(my + 0.08), t(top + 0.12))
    b.log((t(mx), t(my), t(0.25)), (t(mx), t(my), t(top + 0.1)), t(0.07), sides=10 if det else 6, stage=0.6, tint=0.5)
    for fx, fy in ((5.88, my), (mx, 0.12), (mx, 1.28)):  # the struts
        ex, ey = mx + (fx - mx) * 0.12, my + (fy - my) * 0.12
        b.solid("mechane strut", t(min(fx, ex) - 0.07), t(min(fy, ey) - 0.07), 0, t(max(fx, ex) + 0.07), t(max(fy, ey) + 0.07), t(1.45))
        b.log((t(fx), t(fy), t(0.04)), (t(ex), t(ey), t(1.4)), t(0.04), sides=8 if det else 5, stage=0.6, tint=0.45)
        b.cbox(t(fx - 0.07), t(fy - 0.07), 0, t(0.14), t(0.14), t(0.11), t(0.015), "stone", stage=0.55, tint=0.4)  # its footing stone
    # The winch west of the mast: two cheeks, a drum, two pairs of spokes.
    wx = 5.25
    b.solid("mechane winch", t(wx - 0.1), t(my - 0.3), 0, t(wx + 0.1), t(my + 0.3), t(0.68))
    for sy in (my - 0.28, my + 0.24):
        b.box(t(wx - 0.09), t(sy), 0, t(0.18), t(0.04), t(0.62), "dark_wood", stage=0.6, tint=0.4)
    b.log((t(wx), t(my - 0.24), t(0.52)), (t(wx), t(my + 0.24), t(0.52)), t(0.07), sides=10 if det else 6, stage=0.62, tint=0.55)
    if det:
        for sy in (my - 0.255, my + 0.255):
            b.log((t(wx), t(sy), t(0.4)), (t(wx), t(sy), t(0.64)), t(0.015), sides=6, stage=0.63, tint=0.6)
            b.log((t(wx - 0.09), t(sy), t(0.52)), (t(wx + 0.09), t(sy), t(0.52)), t(0.015), sides=6, stage=0.63, tint=0.6)
        for k in range(5):  # the rope wound on the drum
            yy = my - 0.12 + 0.06 * k
            b.tube_path(_T([(wx + 0.074 * math.cos(2 * math.pi * j / 10), yy, 0.52 + 0.074 * math.sin(2 * math.pi * j / 10))
                            for j in range(11)]), t(0.011), "rope", sides=4, stage=0.64)
    # The boom on the mast's top, its short end with the counterweight past the mast.
    pv = (mx, my, top)
    dx, dy, dz = TIP[0] - mx, TIP[1] - my, TIP[2] - top
    ln = math.sqrt(dx * dx + dy * dy + dz * dz)
    ux, uy, uz = dx / ln, dy / ln, dz / ln
    tail = (mx - 0.3 * ux, my - 0.3 * uy, top - 0.3 * uz)
    b.solid("mechane boom", t(TIP[0] - 0.07), t(tail[1] - 0.07), t(TIP[2] - 0.12), t(tail[0] + 0.07), t(TIP[1] + 0.07), t(tail[2] + 0.07))
    b.log(tuple(t(v) for v in tail), tuple(t(v) for v in TIP), t(0.055), sides=10 if det else 6, stage=0.65, tint=0.5)
    b.cbox(t(mx - 0.09), t(my - 0.09), t(top - 0.08), t(0.18), t(0.18), t(0.1), t(0.01), "bronze", stage=0.66, tint=0.5)  # the pivot's collar
    b.cbox(t(TIP[0] - 0.05), t(TIP[1] - 0.05), t(TIP[2] - 0.1), t(0.1), t(0.1), t(0.06), t(0.01), "bronze", stage=0.66, tint=0.5)  # the pulley
    cw = 0.11
    b.box(t(tail[0] - cw), t(tail[1] - cw), t(tail[2] - 0.6), t(2 * cw), t(2 * cw), t(0.22), "stone", stage=0.67, tint=0.4)
    b.tube_path(_T([(tail[0], tail[1], tail[2] - 0.04), (tail[0], tail[1], tail[2] - 0.38)]), t(0.012), "rope", sides=5, stage=0.68)
    # The rope: the drum, the mast's top, along under the boom, down to the hook.
    b.prop("mechane rope", t(TIP[0] - 0.08), t(TIP[1] - 0.08), t(HOOK_Z - 0.2), t(TIP[0] + 0.08), t(TIP[1] + 0.08), t(TIP[2] - 0.13))
    b.tube_path(_T([(wx + 0.07, my, 0.56), (mx - 0.08, my, top - 0.08), (TIP[0], TIP[1], TIP[2] - 0.1),
                    (TIP[0], TIP[1], HOOK_Z + 0.05)]), t(0.011), "rope", sides=5 if det else 4, stage=0.7)
    hx, hy = TIP[0], TIP[1]
    ring = [(hx + 0.045 * math.sin(2 * math.pi * j / 12), hy, HOOK_Z + 0.045 * math.cos(2 * math.pi * j / 12)) for j in range(13)]
    b.tube_path(_T(ring), t(0.009), "bronze", sides=6 if det else 4, stage=0.72)
    b.tube_path(_T([(hx, hy, HOOK_Z - 0.045), (hx, hy, HOOK_Z - 0.13), (hx + 0.03, hy, HOOK_Z - 0.165), (hx + 0.06, hy, HOOK_Z - 0.13),
                    (hx + 0.055, hy, HOOK_Z - 0.1)]), t(0.009), "bronze", sides=6 if det else 4, stage=0.72)


@makes("plant", "food", "cloth")
@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """The altar in the orchestra's middle, the masks in the east parodos, or the crane by the skene's east end."""
    if name == "dionysus":  # an altar wreathed in ivy, a bronze kantharos and grapes on it, an amphora of wine
        sx, sy = OC
        ax, ay = sx - 0.25, sy - 0.18
        b.solid("altar", t(ax - 0.04), t(ay - 0.04), 0, t(ax + 0.54), t(ay + 0.4), t(0.78))
        b.cbox(t(ax - 0.04), t(ay - 0.04), 0, t(0.58), t(0.44), t(0.14), t(0.015), "stone", stage=0.55, tint=0.5)
        b.cbox(t(ax), t(ay), t(0.14), t(0.5), t(0.36), t(0.56), t(0.015), "stone_cool", stage=0.6, tint=0.55)
        b.cbox(t(ax - 0.03), t(ay - 0.03), t(0.7), t(0.56), t(0.42), t(0.08), t(0.012), "marble", stage=0.62, tint=0.6)
        b.prop("kantharos", t(sx - 0.15), t(sy - 0.08), t(0.78), t(sx + 0.05), t(sy + 0.08), t(0.98))
        kx, ky = sx - 0.05, sy
        b.lathe(t(kx), t(ky), t(0.78), [(t(0.0), 0), (t(0.04), 0), (t(0.02), t(0.04)), (t(0.015), t(0.07)), (t(0.06), t(0.1)),
                                        (t(0.07), t(0.17)), (t(0.065), t(0.18)), (t(0.0), t(0.12))], "bronze", sides=20 if b.detail else 8,
                stage=0.95, tint=0.55)
        if b.detail:
            for s in (-1, 1):  # its two tall handles
                b.tube_path(_T([(kx + s * 0.06, ky, 0.94), (kx + s * 0.09, ky, 0.97), (kx + s * 0.085, ky, 0.9),
                                (kx + s * 0.05, ky, 0.88)]), t(0.006), "bronze", sides=5, stage=0.95)
            b.prop("grapes", t(sx + 0.06), t(sy - 0.07), t(0.78), t(sx + 0.2), t(sy + 0.07), t(0.86))
            b.lathe(t(sx + 0.13), t(sy), t(0.78), [(t(0.01), 0), (t(0.05), t(0.02)), (t(0.045), t(0.06)), (t(0.0), t(0.075))],
                    "grape", sides=8, stage=0.95, tint=0.3, smooth=2, shape=lambda a: 1.0 + 0.15 * abs(math.sin(3 * a)))
            for j in range(26):  # the ivy wreath round the altar's top
                a = 2 * math.pi * j / 26
                px, py = sx + 0.31 * math.cos(a), sy + 0.23 * math.sin(a)
                tip = (px + 0.06 * math.cos(a + 1.2), py + 0.06 * math.sin(a + 1.2), 0.74 + rng.uniform(-0.02, 0.02))
                b.strand((t(px), t(py), t(0.72)), tuple(t(v) for v in tip), t(0.05), "leaves", stage=0.96, tint=rng.uniform(0.1, 0.5))
        D.amphora(b, sx + 0.5, sy + 0.45, scale=0.75, rng=rng, name="wine jar", z=0.04)
    elif name == "masks":  # a stand with three masks, a chest with a costume
        px0, px1, py = 4.45, 5.55, 2.5
        b.prop("mask stand", t(px0 - 0.13), t(py - 0.06), 0, t(px1 + 0.13), t(py + 0.16), t(1.55))
        for px in (px0, px1):
            b.box(t(px - 0.035), t(py - 0.035), 0, t(0.07), t(0.07), t(1.5), "wood", stage=0.9, tint=0.5)
            b.box(t(px - 0.12), t(py - 0.05), 0, t(0.24), t(0.1), t(0.05), "wood", stage=0.9, tint=0.4)
        b.box(t(px0 - 0.04), t(py - 0.035), t(1.43), t(px1 - px0 + 0.08), t(0.07), t(0.07), "wood", stage=0.9, tint=0.55)
        for j, kind in enumerate(("tragic", "comic", "satyr")):
            mx = px0 + (px1 - px0) * (j + 1) / 4
            if b.detail:
                b.tube_path(_T([(mx, py + 0.035, 1.47), (mx, py + 0.06, 1.33)]), t(0.004), "rope", sides=4, stage=0.95)
            mask(b, mx, py + 0.09, 1.2, kind, stage=0.95)
        cx0, cy0 = 4.6, 2.72
        b.prop("costume chest", t(cx0 - 0.01), t(cy0), 0, t(cx0 + 0.76), t(cy0 + 0.45), t(0.52))
        b.cbox(t(cx0), t(cy0), 0, t(0.75), t(0.45), t(0.42), t(0.01), "dark_wood", stage=0.9, tint=0.45)
        b.box(t(cx0 - 0.01), t(cy0 + 0.1), t(0.06), t(0.77), t(0.04), t(0.3), "bronze", stage=0.92, tint=0.5)
        if b.detail:  # a scarlet robe thrown over its lid, hanging down the front
            b.surface(lambda u, v: (t(cx0 + 0.05 + 0.6 * u), t(cy0 + 0.05 + 0.415 * min(v / 0.7, 1.0)),
                                    t(0.428 + 0.012 * math.sin(u * 7) if v <= 0.7 else 0.428 - (v - 0.7) / 0.3 * 0.25)),
                      8, 6, "scarlet_cloth", stage=0.95, tint=0.5)
    else:
        crane(b)


def build(b, rng, story_name, room):
    skene(b, rng, room)
    proskenion(b, rng)
    orchestra(b, rng)
    cavea(b, rng)
    path(b)
    for k, c in enumerate(PRISMS):
        periaktos(b, rng, c, k + 1)
    court(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 30)
    b.scaffold(height=t(4.5 if story_name == "mechane" else 3.8))
    if not b.detail:
        return
    from mathutils import Matrix, Vector

    def pose(time):  # both turn together, about their pivots (a tile's south is Blender's -y: the turn's sign flips)
        a = -turn_angle(time)
        out = {}
        for k, c in enumerate(PRISMS):
            pivot = Vector((t(c[0]), -t(c[1]), 0.0))
            out[k + 1] = Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-pivot)
        return out
    b.loop_anim = (PERIOD, pose)
