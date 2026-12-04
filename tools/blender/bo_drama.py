"""The drama school (Z:107-108; docs/gameplay/09-kultura.md; docs/STYL-BUDOWLI.md ch. 58).

Mechanics unchanged (data/buildings.json, data/building_stats.json): 3x3 by a road, 10 workers, no risk of fire, a
risk of falling down, no appeal; it trains a few actors a month, who walk to a theatre. Pattern (S-008, eZeus,
analysis only): one image and a work overlay. Our own (common knowledge, no shapes taken): actors rehearsed on a
raised wooden stage (logeion) before a stage building (skene) with a door in its middle; the scenery was changed by
the periaktoi, tall three-sided prisms on pivots at the stage's ends, a different scene painted on each face (Vitruvius
V.6: tragic, comic and satyric), turned by hand when the scene changed; the actors wore masks of stiffened linen,
the tragic mouth turned down, the comic up; the winning chorus's sponsor set up a bronze tripod (a choregic
monument); Dionysus, god of the theatre, had his altar by it.

The school (6 x 6 m, x east, y south, the camera from the south-east): at the back a hall of blue-grey ashlar
(culture, ch. 2) under slate-blue tiles on a plinth as high as the stage, its door in the middle opening onto the
stage; two masks over the door, painted panels (pinakes) on its face; before it the stage, a stone body with a floor
of planks, steps down to the path; on its ends the two periaktoi, turning a third of a turn together three times in
the work loop (sea, grove, city). In the court a bench for the teacher, laurels, a cypress; the story in the
south-east corner.
"""
import math
import random

import bo_detail as D
import bo_palace as P
import bo_sculpt as K
import bo_watch as W
from bo_asset import makes
from bo_detail import t

BASE = 0.6  # the hall's floor and the stage's
HALL = (0.4, 0.4, 5.2, 1.7)  # the hall's walls (m): x, y, w, d
THICK = 0.36
WALL_H = 2.4
TOP = BASE + WALL_H
DOOR_W, DOOR_H = 1.0, 1.9
RISE = 0.55
OVER = 0.34
STAGE = (0.55, 2.1, 5.45, 3.2)  # the stage (x0, y0, x1, y1), its floor at BASE
PLANK = 0.05
PATH = (2.6, 3.4)
STEP = (3.2, 3.45, 3.7)  # the steps' edges: two steps of 0.2 m down from the stage
PRISMS = ((1.15, 2.62), (4.85, 2.62))  # the periaktoi's pivots
PR_R = 0.43  # a periaktos's corner radius (its face 0.74 m wide)
PR_Z = (BASE + 0.03, BASE + 2.05)  # its body's foot and head
PERIOD = 8.0
TURN = 0.9  # each third of a turn takes 0.9 s, then the scene stands
STORY = (5.0, 5.3)
STORIES = {"dionysus": "ołtarz Dionizosa: ołtarz z wieńcem bluszczu, brązowym kantarosem i kiścią winogron, amfora wina",
           "masks": "maski: stojak z trzema maskami (tragiczna, komiczna, satyra) i skrzynia z kostiumem",
           "choregic": "pomnik chorega: brązowy trójnóg ze złoconym kotłem na marmurowym cokole z napisem ΝΙΚΗ"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def mask_box(x, y, z, s=1.0):
    """The box round a mask from mask(..., s) (m): x0, y0, z0, x1, y1, z1; the onkos over it, the beard under it."""
    return x - 0.13 * s, y - 0.005 * s, z - 0.19 * s, x + 0.13 * s, y + 0.075 * s, z + 0.22 * s


@makes("cloth")
def mask(b, x, y, z, kind, s=1.0, part="linen", stage=0.9):
    """A theatre mask of stiffened linen facing south (+y), its middle at (x, y, z) (m), the three of the Greek
    stage (common knowledge, no shapes taken): the tragic one with the open mouth turned down at its corners, the
    brows drawn up over the nose, the eyes slanting down outward and the onkos, a tall crown of dark hair, with locks
    down to the jaw; the comic one with a wide open grin turned up, the eyes narrowed to arcs, high arched brows,
    red cheeks and a roll of ochre curls; the satyr with a snub nose, pointed ears, brows drawn down, a smaller grin
    and a pointed dark beard. The mouth and the eyes are open: dark holes painted inside, the lips red."""
    rx, rz, d = 0.1 * s, 0.14 * s, 0.05 * s
    K.blob(b, (x, y, z), (1, 0, 0), (0, 0, 1), (0, 1, 0),
           lambda u, v, w: 1.0 / math.sqrt((u / (rx * (1.0 + 0.1 * v))) ** 2 + (v / rz) ** 2 + (w / d) ** 2),
           part, rings=12 if b.detail else 5, segs=16 if b.detail else 6, stage=stage, tint=0.75)
    if kind == "tragic":  # the onkos: the hair piled high over the brow
        K.blob(b, (x, y - 0.012 * s, z + 0.11 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda u, v, w: 1.0 / math.sqrt((u / (0.09 * s * (1.0 - 0.28 * max(v, 0.0)))) ** 2
                                               + (v / (0.1 * s)) ** 2 + (w / (0.04 * s)) ** 2),
               "black_paint", rings=8 if b.detail else 4, segs=12 if b.detail else 6, stage=stage + 0.01, tint=0.3)
    if not b.detail:
        return

    def front(ux, uz):  # the face's front at (ux, uz) from its middle (m), the widening forehead included
        wx = rx * (1.0 + 0.1 * uz / rz)
        f = 1.0 - (ux / wx) ** 2 - (uz / rz) ** 2
        return y + d * math.sqrt(max(f, 0.0))

    def on(ux, uz, out=0.003):
        return (x + ux, front(ux, uz) + out, z + uz)

    def hole(cx, cz, w, top, bottom, part="black_paint", n=8):
        """A dark opening painted on the face: across 2w round (cx, cz), its upper edge at cz + top(f) and its
        lower at cz + bottom(f), f from -1 to 1 across it."""
        b.surface(lambda u, v: tuple(t(c) for c in on(cx + w * (2 * u - 1), cz + top(2 * u - 1) * (1 - v) + bottom(2 * u - 1) * v,
                                                     0.0025)),
                  n, 3, part, stage=stage + 0.01)

    def lip(cx, cz, w, edge, n=8, r=0.006):  # a red lip along an edge of the mouth
        b.tube_path(_T([on(cx + w * (2 * k / n - 1), cz + edge(2 * k / n - 1), 0.003) for k in range(n + 1)]),
                    t(r * s), "red_paint", sides=5, stage=stage + 0.015)

    # The nose: a ridge from the brow, the satyr's short and wide, turned up.
    if kind == "satyr":
        nose = (0.0, 0.0, 0.028 * s, 0.022 * s, 0.017 * s)
    else:
        nose = (0.0, 0.005 * s, 0.014 * s, 0.035 * s, 0.016 * s)
    nx, nz, nwx, nwz, nwy = nose
    K.blob(b, (x + nx, front(nx, nz) - 0.006 * s, z + nz), (1, 0, 0), (0, 0, 1), (0, 1, 0),
           lambda u, v, w: 1.0 / math.sqrt((u / nwx) ** 2 + (v / nwz) ** 2 + (w / nwy) ** 2), part,
           rings=6, segs=8, stage=stage, tint=0.72)
    ez = 0.035 * s
    for sd in (-1, 1):
        ex = sd * 0.042 * s
        if kind == "tragic":  # the eyes slanting down outward, the brows climbing to the nose
            hole(ex, ez, 0.024 * s, lambda f: (0.012 - 0.008 * f * sd - 0.006 * f * f) * s,
                 lambda f: (-0.011 - 0.007 * f * sd + 0.006 * f * f) * s)
            brow = [(sd * 0.012, 0.085), (sd * 0.035, 0.07), (sd * 0.062, 0.05), (sd * 0.075, 0.035)]
        elif kind == "comic":  # the eyes narrowed to arcs over the raised cheeks, the brows arched high
            hole(ex, ez, 0.024 * s, lambda f: (0.011 - 0.01 * f * f) * s, lambda f: (-0.001 - 0.01 * f * f) * s)
            brow = [(sd * 0.018, 0.07), (sd * 0.038, 0.088), (sd * 0.062, 0.083), (sd * 0.078, 0.062)]
        else:  # the satyr: round eyes, the brows drawn down to the nose
            hole(ex, ez, 0.016 * s, lambda f: 0.012 * math.sqrt(max(1 - f * f, 0.0)) * s,
                 lambda f: -0.012 * math.sqrt(max(1 - f * f, 0.0)) * s)
            brow = [(sd * 0.014, 0.05), (sd * 0.038, 0.062), (sd * 0.064, 0.075), (sd * 0.075, 0.08)]
        b.tube_path(_T([on(bx * s, bz * s, 0.002) for bx, bz in brow]), t(0.006 * s), "black_paint", sides=4,
                    stage=stage + 0.01)
    if kind == "tragic":  # a furrow between the brows, the open mouth turned down
        b.tube_path(_T([on(0.0, 0.085 * s, 0.002), on(0.0, 0.06 * s, 0.002)]), t(0.003 * s), "black_paint",
                    sides=4, stage=stage + 0.01)
        mz, mw = -0.075 * s, 0.044 * s
        top = lambda f: (0.022 - 0.036 * f * f) * s
        bottom = lambda f: (-0.02 - 0.002 * f * f) * s
    elif kind == "comic":  # the wide grin turned up, red cheeks
        mz, mw = -0.07 * s, 0.056 * s
        top = lambda f: (0.0 + 0.022 * f * f) * s
        bottom = lambda f: (-0.036 + 0.046 * f * f) * s
        for sd in (-1, 1):
            c = on(sd * 0.06 * s, -0.025 * s, -0.004 * s)
            K.blob(b, c, (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda u, v, w: 1.0 / math.sqrt((u / (0.018 * s)) ** 2 + (v / (0.014 * s)) ** 2 + (w / (0.006 * s)) ** 2),
                   "red_paint", rings=5, segs=8, stage=stage + 0.01, tint=0.35)
    else:  # the satyr's smaller grin
        mz, mw = -0.07 * s, 0.042 * s
        top = lambda f: (0.0 + 0.012 * f * f) * s
        bottom = lambda f: (-0.016 + 0.022 * f * f) * s
    hole(0.0, mz, mw, top, bottom, n=10)
    lip(0.0, mz, mw, lambda f: top(f) + 0.002 * s)
    lip(0.0, mz, mw, lambda f: bottom(f) - 0.002 * s)
    if kind == "tragic":  # curls of the onkos along the hairline, locks down beside the face to the jaw
        for k in range(7):
            ux = -0.072 * s + 0.144 * s * k / 6
            uz = (0.112 - 0.035 * (ux / (0.072 * s)) ** 2 + 0.006 * (k % 2)) * s
            K.blob(b, (x + ux, front(ux, min(uz, rz * 0.9)) - 0.01 * s, z + uz), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda u, v, w: 0.017 * s, "black_paint", rings=5, segs=8, stage=stage + 0.01, tint=0.3)
        for sd in (-1, 1):
            for k in range(3):
                x0 = sd * (0.075 + 0.009 * k) * s
                b.tube_path(_T([(x + x0, y - 0.004 * s, z + 0.08 * s), (x + x0 + sd * 0.01 * s, y - 0.006 * s, z - 0.0 * s),
                                (x + x0 + sd * 0.004 * s, y - 0.004 * s, z - 0.08 * s + 0.012 * k * s)]),
                            t(0.009 * s), "black_paint", sides=5, stage=stage + 0.01)
    if kind == "comic":  # a roll of ochre curls over the brow
        for k in range(9):
            ux = -0.085 * s + 0.17 * s * k / 8
            uz = (0.105 + 0.01 * math.sin(k * 2.2) - 0.02 * (ux / (0.085 * s)) ** 2) * s
            K.blob(b, (x + ux, front(ux, min(uz, rz * 0.9)) - 0.012 * s, z + uz), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda u, v, w: 0.02 * s, "ochre", rings=5, segs=8, stage=stage + 0.01, tint=0.4 + 0.05 * (k % 3))
    if kind == "satyr":  # pointed ears, a pointed dark beard
        for sd in (-1, 1):
            K.blob(b, (x + sd * 0.1 * s, y - 0.004 * s, z + 0.035 * s), (sd * 0.6, 0, 0.8), (-sd * 0.8, 0, 0.6), (0, 1, 0),
                   lambda u, v, w: 1.0 / math.sqrt((u / (0.042 * s)) ** 2 + (v / (0.012 * s)) ** 2 + (w / (0.006 * s)) ** 2),
                   part, rings=6, segs=8, stage=stage, tint=0.72)
        K.blob(b, (x, y + 0.012 * s, z - 0.12 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda u, v, w: 1.0 / math.sqrt((u / (0.06 * s * (0.35 + 0.65 * min(1.0, 1.0 + v)) * (1.0 - 0.75 * max(-v, 0.0)))) ** 2
                                               + (v / (0.065 * s)) ** 2 + (w / (0.035 * s)) ** 2),
               "black_paint", rings=8, segs=10, stage=stage + 0.01, tint=0.3)


def hall(b, rng, room):
    """The stage building: a hall on a plinth as high as the stage, its door onto the stage, the roof along x."""
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="stone_cool", block=(0.5, 0.28),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)],
         windows=[("e", "mid", 0.4, 1.0, 0.5), ("w", "mid", 0.4, 1.0, 0.5)], ornate=True)
    fy = y + d + 0.032  # the hall's front face, past its solid (3 cm out)
    # Two masks over the door, tragic and comic, on bronze nails.
    for k, kind in enumerate(("tragic", "comic")):
        mx = x + w / 2 + (k - 0.5) * 0.42
        zm = BASE + DOOR_H + 0.04 + 0.19 * 0.95
        b.prop("hall mask %d" % k, *(t(v) for v in mask_box(mx, fy + 0.005, zm, 0.95)))
        mask(b, mx, fy + 0.005, zm, kind, s=0.95, stage=0.85)
    # Painted panels (pinakes) in dark frames beside the door: the sea, a palace, a grove.
    if b.detail:
        for k, (px, part) in enumerate(((x + 1.55, "painted_wood_blue"), (x + w - 1.55 - 0.6, "painted_wood_ochre"))):
            b.prop("pinax %d" % k, t(px - 0.04), t(fy), t(BASE + 0.45), t(px + 0.64), t(fy + 0.08), t(BASE + 1.55))
            b.box(t(px - 0.04), t(fy), t(BASE + 0.45), t(0.68), t(0.04), t(1.1), "dark_wood", stage=0.8, tint=0.4)
            b.hexa([(t(px), t(fy + 0.06), t(BASE + 0.49)), (t(px + 0.6), t(fy + 0.06), t(BASE + 0.49)),
                    (t(px), t(fy + 0.07), t(BASE + 0.49)), (t(px + 0.6), t(fy + 0.07), t(BASE + 0.49)),
                    (t(px), t(fy + 0.06), t(BASE + 1.51)), (t(px + 0.6), t(fy + 0.06), t(BASE + 1.51)),
                    (t(px), t(fy + 0.07), t(BASE + 1.51)), (t(px + 0.6), t(fy + 0.07), t(BASE + 1.51))], part, stage=0.82)
            if k == 0:  # waves on the sea
                for r in range(3):
                    zz = BASE + 0.65 + 0.22 * r
                    b.tube_path(_T([(px + 0.05 + 0.5 * j / 10, fy + 0.073, zz + 0.025 * math.sin(j * 1.9 + r)) for j in range(11)]),
                                t(0.008), "plaster", sides=4, stage=0.84)
            else:  # a little temple front
                for j in range(4):
                    b.box(t(px + 0.12 + 0.11 * j), t(fy + 0.07), t(BASE + 0.65), t(0.035), t(0.006), t(0.45), "plaster", stage=0.84)
                b.box(t(px + 0.08), t(fy + 0.07), t(BASE + 0.6), t(0.44), t(0.006), t(0.05), "plaster", stage=0.84)
                b.box(t(px + 0.08), t(fy + 0.07), t(BASE + 1.1), t(0.44), t(0.006), t(0.05), "plaster", stage=0.84)
                b.tube_path(_T([(px + 0.08, fy + 0.076, BASE + 1.16), (px + 0.3, fy + 0.076, BASE + 1.32), (px + 0.52, fy + 0.076, BASE + 1.16),
                                (px + 0.08, fy + 0.076, BASE + 1.16)]), t(0.01), "red_paint", sides=4, stage=0.84)
    D.tiled_roof(b, x, y, w, d, TOP, RISE, rng, along_x=True, overhang=OVER, antefix=True, tiles="roof_slate",
                 gable="stone_cool")
    if b.detail:
        D.acroteria(b, x, y, w, d, TOP, RISE * D.ROOF_STEEP, OVER, size=0.3)


def stage(b, rng):
    """The stage: a body of stone blocks, a floor of planks, a marble edge, two steps down to the path."""
    x0, y0, x1, y1 = STAGE
    g = random.Random(b.name.replace("_lod1", "") + " stage")
    b.solid("stage", t(x0), t(y0), 0, t(x1), t(y1), t(BASE), block="stage")
    core = BASE - PLANK
    if b.detail:  # the front and the ends in courses of blocks
        z, row = 0.0, 0
        while z < core - 0.01:
            z1 = min(z + 0.28, core)
            n = 9
            off = 0.5 * (row % 2)
            for i in range(n + 1):
                a = max(0.0, (i - off) / n)
                c = min(1.0, (i + 1 - off) / n)
                if c - a < 1e-3:
                    continue
                bx0, bx1 = x0 + (x1 - x0) * a + (0.003 if a > 0 else 0), x0 + (x1 - x0) * c - (0.003 if c < 1 else 0)
                b.cbox(t(bx0), t(y1 - 0.3), t(z), t(bx1 - bx0), t(0.3), t(z1 - z - 0.004), t(0.01), "stone_cool", stage=0.1,
                       tint=g.uniform(0.4, 0.6))
            z, row = z1, row + 1
        b.box(t(x0), t(y0), 0, t(x1 - x0), t(y1 - 0.3 - y0), t(core), "stone_cool", stage=0.1, tint=0.45)
    else:
        b.box(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(core), "stone_cool", stage=0.1, tint=0.5)
    # The planks along x, a hand's gap between them.
    n = 6
    for i in range(n):
        py0 = y0 + (y1 - y0) * i / n + (0.004 if b.detail else 0)
        py1 = y0 + (y1 - y0) * (i + 1) / n - (0.004 if b.detail else 0)
        b.box(t(x0 + 0.02), t(py0), t(core), t(x1 - x0 - 0.04), t(py1 - py0), t(PLANK), "wood", stage=0.3,
              tint=g.uniform(0.4, 0.65))
    b.box(t(x0 - 0.02), t(y1 - 0.06), t(core - 0.02), t(x1 - x0 + 0.04), t(0.08), t(PLANK + 0.03), "marble", stage=0.32, tint=0.65)
    # The steps down to the path.
    for k, (sa, sb, h) in enumerate(((STEP[0], STEP[1], BASE - 0.2), (STEP[1], STEP[2], BASE - 0.4))):
        b.solid("stage step", t(PATH[0] - 0.1), t(sa), 0, t(PATH[1] + 0.1), t(sb), t(h), block="stage")
        b.cbox(t(PATH[0] - 0.1), t(sa), 0, t(PATH[1] - PATH[0] + 0.2), t(sb - sa), t(h), t(0.015), "stone", stage=0.12, tint=0.45)


def path(b):
    """The path of slabs from the steps to the road."""
    y0 = STEP[2] + 0.02
    b.solid("path", t(PATH[0]), t(y0), 0, t(PATH[1]), t(5.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y0 + 0.02
    while yy < 5.6:
        for cx in (PATH[0] + g.uniform(0.02, 0.05), PATH[0] + 0.4 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.33, 0.35)), t(0.36), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.4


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
        # the sea: blue, rows of white waves, a black ship with a white sail
        _panel(b, c, 0, 0.07, 0.93, lo, hi, -0.005, 0.012, "painted_wood_blue")
        for r in range(4):
            zz = lo + 0.25 + 0.3 * r
            b.tube_path(_T([_face(c, 0, 0.12 + 0.76 * j / 12, zz + 0.03 * math.sin(j * 1.8 + r), 0.016) for j in range(13)]),
                        t(0.008), "plaster", sides=4, stage=0.88)
        _panel(b, c, 0, 0.32, 0.68, lo + 1.35, lo + 1.43, 0.012, 0.018, "black_paint", stage=0.88)
        _panel(b, c, 0, 0.495, 0.505, lo + 1.43, lo + 1.75, 0.012, 0.018, "black_paint", stage=0.88)
        _panel(b, c, 0, 0.4, 0.6, lo + 1.48, lo + 1.72, 0.018, 0.022, "plaster", stage=0.88)
        # the grove: a white sky, a green hill, three trees
        _panel(b, c, 1, 0.07, 0.93, lo, hi, -0.005, 0.012, "painted_wood_white")
        _panel(b, c, 1, 0.07, 0.93, lo, lo + 0.45, 0.012, 0.016, "painted_wood_green", stage=0.88, tint=0.6)
        for j, u in enumerate((0.25, 0.5, 0.75)):
            h = (0.55, 0.8, 0.6)[j]
            _panel(b, c, 1, u - 0.015, u + 0.015, lo + 0.45, lo + 0.45 + h, 0.012, 0.018, "ochre", stage=0.88)
            p = _face(c, 1, u, lo + 0.5 + h, 0.018)
            an = 2 * math.pi / 3 + math.pi / 3
            nrm = (math.cos(an), math.sin(an), 0.0)
            tan = (-math.sin(an), math.cos(an), 0.0)
            K.blob(b, p, tan, (0, 0, 1), nrm, lambda q, v, w: 1.0 / math.sqrt((q / 0.11) ** 2 + (v / 0.16) ** 2 + (w / 0.008) ** 2),
                   "painted_wood_green", rings=6, segs=10, stage=0.89, tint=0.2)
        # the city: ochre, a white temple front with a red pediment
        _panel(b, c, 2, 0.07, 0.93, lo, hi, -0.005, 0.012, "painted_wood_ochre")
        base = lo + 0.5
        _panel(b, c, 2, 0.2, 0.8, base, base + 0.08, 0.012, 0.018, "plaster", stage=0.88)
        for j in range(4):
            u = 0.26 + 0.16 * j
            _panel(b, c, 2, u - 0.02, u + 0.02, base + 0.08, base + 0.7, 0.012, 0.018, "plaster", stage=0.88)
        _panel(b, c, 2, 0.2, 0.8, base + 0.7, base + 0.78, 0.012, 0.018, "plaster", stage=0.88)
        b.tube_path(_T([_face(c, 2, 0.2, base + 0.8, 0.018), _face(c, 2, 0.5, base + 1.02, 0.018), _face(c, 2, 0.8, base + 0.8, 0.018),
                        _face(c, 2, 0.2, base + 0.8, 0.018)]), t(0.012), "red_paint", sides=4, stage=0.88)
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
    """A bench for the teacher west of the path, laurels in pots beside the steps, a cypress in the south-west
    corner, ivy on the hall's west wall."""
    P.cypress(b, rng, 0.5, 5.45, z=0.02, h=2.4)
    for s in (-1, 1):
        D.potted_plant(b, 3.0 + s * 0.78, 3.45, scale=0.55, rng=rng, name="laurel %d" % s, bloom=None)
    bx0, bx1, by = 0.7, 1.9, 4.4
    b.solid("bench", t(bx0), t(by), 0, t(bx1), t(by + 0.38), t(0.46))
    for px in (bx0 + 0.08, bx1 - 0.3):
        b.cbox(t(px), t(by + 0.04), 0, t(0.22), t(0.3), t(0.4), t(0.012), "stone", stage=0.5, tint=0.45)
    b.cbox(t(bx0), t(by), t(0.4), t(bx1 - bx0), t(0.38), t(0.06), t(0.01), "marble", stage=0.52, tint=0.65)
    if b.detail:  # a role's scroll left on the bench
        b.prop("scroll", t(bx0 + 0.45), t(by + 0.1), t(0.46), t(bx0 + 0.75), t(by + 0.25), t(0.52))
        b.log((t(bx0 + 0.47), t(by + 0.17), t(0.485)), (t(bx0 + 0.73), t(by + 0.19), t(0.485)), t(0.022), sides=8, stage=0.95,
              tint=0.7)
        D.ivy(b, HALL[0], 0.65, 0.5, BASE, BASE + 1.7, rng, along_x=False, out=-1)


@makes("plant", "food", "cloth")
@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """In the south-east corner (x 4.1-5.9, y 4.4-5.95), in sight of the camera."""
    sx, sy = STORY
    if name == "dionysus":  # an altar wreathed in ivy, a bronze kantharos and grapes on it, an amphora of wine
        ax, ay = sx - 0.25, sy - 0.18
        b.solid("altar", t(ax), t(ay), 0, t(ax + 0.5), t(ay + 0.36), t(0.78))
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
                px, py = sx + 0.31 * math.cos(a), sy - 0.0 + 0.23 * math.sin(a)
                tip = (px + 0.06 * math.cos(a + 1.2), py + 0.06 * math.sin(a + 1.2), 0.74 + rng.uniform(-0.02, 0.02))
                b.strand((t(px), t(py), t(0.72)), tuple(t(v) for v in tip), t(0.05), "leaves", stage=0.96, tint=rng.uniform(0.1, 0.5))
        D.amphora(b, sx + 0.6, sy + 0.35, scale=0.75, rng=rng, name="wine jar")
    elif name == "masks":  # a stand with three masks, a chest with a costume
        px0, px1, py = sx - 0.7, sx + 0.6, sy - 0.25
        b.prop("mask stand", t(px0 - 0.05), t(py - 0.05), 0, t(px1 + 0.05), t(py + 0.16), t(1.55))
        for px in (px0, px1):
            b.box(t(px - 0.035), t(py - 0.035), 0, t(0.07), t(0.07), t(1.5), "wood", stage=0.9, tint=0.5)
            b.box(t(px - 0.12), t(py - 0.05), 0, t(0.24), t(0.1), t(0.05), "wood", stage=0.9, tint=0.4)
        b.box(t(px0 - 0.04), t(py - 0.035), t(1.43), t(px1 - px0 + 0.08), t(0.07), t(0.07), "wood", stage=0.9, tint=0.55)
        for j, kind in enumerate(("tragic", "comic", "satyr")):
            mx = px0 + (px1 - px0) * (j + 1) / 4
            if b.detail:
                b.tube_path(_T([(mx, py + 0.035, 1.47), (mx, py + 0.06, 1.33)]), t(0.004), "rope", sides=4, stage=0.95)
            mask(b, mx, py + 0.09, 1.2, kind, stage=0.95)
        cx0, cy0 = sx - 0.45, sy + 0.2
        b.prop("costume chest", t(cx0), t(cy0), 0, t(cx0 + 0.75), t(cy0 + 0.45), t(0.52))
        b.cbox(t(cx0), t(cy0), 0, t(0.75), t(0.45), t(0.42), t(0.01), "dark_wood", stage=0.9, tint=0.45)
        b.box(t(cx0 - 0.01), t(cy0 + 0.1), t(0.06), t(0.77), t(0.04), t(0.3), "bronze", stage=0.92, tint=0.5)
        if b.detail:  # a scarlet robe thrown over its lid, hanging down the front
            b.surface(lambda u, v: (t(cx0 + 0.05 + 0.6 * u), t(cy0 + 0.05 + 0.415 * min(v / 0.7, 1.0)),
                                    t(0.428 + 0.012 * math.sin(u * 7) if v <= 0.7 else 0.428 - (v - 0.7) / 0.3 * 0.25)),
                      8, 6, "scarlet_cloth", stage=0.95, tint=0.5)
    else:  # the choregic monument: a stepped marble base, the tripod, ΝΙΚΗ on the base's front
        b.prop("tripod", t(sx - 0.55), t(sy - 0.55), 0, t(sx + 0.55), t(sy + 0.55), t(2.25))
        b.cbox(t(sx - 0.45), t(sy - 0.45), 0, t(0.9), t(0.9), t(0.16), t(0.02), "marble", stage=0.9, tint=0.5)
        b.cbox(t(sx - 0.38), t(sy - 0.38), t(0.16), t(0.76), t(0.76), t(0.24), t(0.02), "marble", stage=0.9, tint=0.65)
        P.tripod(b, sx, sy, 0.4)
        if b.detail:
            W.inscription(b, sx - 0.2, sx + 0.2, sy + 0.38, 0.24, ["ΝΙΚΗ"], height=0.07, stroke=0.006)


def build(b, rng, story_name, room):
    hall(b, rng, room)
    stage(b, rng)
    path(b)
    for k, c in enumerate(PRISMS):
        periaktos(b, rng, c, k + 1)
    court(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 35)
    b.scaffold(height=t(4.0))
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
