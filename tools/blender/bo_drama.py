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
    """A theatre mask of stiffened linen facing south (+y), its middle at (x, y, z) (m), modelled like the masks of
    the Greek stage (owner 2026-12-04, a photograph of classical masks: "maski popraw na któreś z tych"): one ivory
    colour, the features modelled in relief, the eyes and the mouth open (dark holes). Three of them: "tragic", a
    young face under a cap of curls, the brows drawn up over the nose, the mouth a little open, turned down; "comic",
    an old man with curled hair and a curled beard, laughing with the mouth wide open; "satyr", a bald Silenus with
    pointed ears, a snub nose, a wreath over the brow, a curled beard and a wide laugh."""
    rx, rz, d = 0.1 * s, 0.14 * s, 0.05 * s
    K.blob(b, (x, y, z), (1, 0, 0), (0, 0, 1), (0, 1, 0),
           lambda u, v, w: 1.0 / math.sqrt((u / (rx * (1.0 + 0.08 * v - 0.1 * max(-v, 0.0) ** 2))) ** 2 + (v / rz) ** 2
                                           + (w / d) ** 2),
           part, rings=12 if b.detail else 5, segs=16 if b.detail else 6, stage=stage, tint=0.8)
    if not b.detail:
        return

    def front(ux, uz):  # the face's front at (ux, uz) from its middle (m)
        vv = uz / rz
        wx = rx * (1.0 + 0.08 * vv - 0.1 * max(-vv, 0.0) ** 2)
        f = 1.0 - (ux / wx) ** 2 - vv ** 2
        return y + d * math.sqrt(max(f, 0.0))

    def on(ux, uz, out=0.003):
        return (x + ux, front(ux, uz) + out, z + uz)

    def hole(cx, cz, w, top, bottom, n=8):
        """A dark opening on the face across 2w round (cx, cz): its upper edge at cz + top(f), its lower at
        cz + bottom(f), f from -1 to 1 across it."""
        b.surface(lambda u, v: tuple(t(c) for c in on(cx + w * (2 * u - 1),
                                                     cz + top(2 * u - 1) * (1 - v) + bottom(2 * u - 1) * v, 0.0025)),
                  n, 3, "black_paint", stage=stage + 0.01)

    def ridge(pts, r, out=0.002):  # a modelled ridge on the face: a brow, a lid, a lip
        b.tube_path(_T([on(px, pz, out) for px, pz in pts]), t(r), part, sides=5, stage=stage, tint=0.78)

    def lump(c, rr, tint=0.78, n=(4, 6)):  # a round lump: a curl, a nose, a cheek
        K.blob(b, c, (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: rr, part, rings=n[0], segs=n[1], stage=stage,
               tint=tint)

    def curl(ux, uz, rr, back=0.004):  # a curl of hair or beard sitting on the face (or past its edge)
        e = max(abs(ux) - rx * 0.95, 0.0)
        lump((x + ux, front(min(max(ux, -rx * 0.93), rx * 0.93), uz) - back * s - e * 0.6, z + uz), rr,
             tint=0.7 + 0.06 * ((int(ux * 997) + int(uz * 991)) % 3))

    # The nose: a ridge down from the brow, its tip and wings; the satyr's short, wide and turned up.
    if kind == "satyr":
        K.blob(b, (x, front(0.0, -0.005 * s) - 0.004 * s, z - 0.005 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda u, v, w: 1.0 / math.sqrt((u / (0.026 * s)) ** 2 + (v / (0.024 * s)) ** 2 + (w / (0.018 * s)) ** 2),
               part, rings=6, segs=8, stage=stage, tint=0.8)
    else:
        K.blob(b, (x, front(0.0, 0.0) - 0.008 * s, z + 0.002 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda u, v, w: 1.0 / math.sqrt((u / (0.014 * s * (1.0 + 0.5 * max(-v, 0.0)))) ** 2
                                               + (v / (0.042 * s)) ** 2 + (w / (0.017 * s)) ** 2),
               part, rings=7, segs=8, stage=stage, tint=0.8)
    # The eyes: dark almonds under a modelled lid and brow.
    ez = 0.034 * s
    for sd in (-1, 1):
        ex = sd * 0.04 * s
        if kind == "tragic":  # sad: the inner corners raised, the brows drawn up to the nose
            top = lambda f, sd=sd: (0.009 * (1 - f * f) - 0.004 * f * sd) * s
            bottom = lambda f, sd=sd: (-0.007 * (1 - f * f) - 0.004 * f * sd) * s
            brow = [(sd * 0.012, 0.072), (sd * 0.032, 0.066), (sd * 0.055, 0.052), (sd * 0.07, 0.04)]
        else:  # laughing: the eyes narrowed to arcs over the raised cheeks, the brows high
            top = lambda f: 0.009 * (1 - f * f) * s
            bottom = lambda f: 0.002 * (1 - f * f) * s - 0.003 * s
            brow = [(sd * 0.014, 0.06), (sd * 0.035, 0.07), (sd * 0.058, 0.066), (sd * 0.074, 0.05)]
        hole(ex, ez, 0.02 * s, top, bottom)
        ridge([(ex + 0.02 * s * f, ez + top(f) + 0.002 * s) for f in (-1.0, -0.5, 0.0, 0.5, 1.0)], 0.0035 * s)
        ridge([(bx * s, bz * s) for bx, bz in brow], 0.006 * s, out=0.0)
        if kind != "tragic":  # the cheeks pushed up by the laugh
            lump(on(sd * 0.055 * s, -0.02 * s, -0.012 * s), 0.016 * s, n=(5, 8))
    # The mouth: a dark opening between modelled lips.
    if kind == "tragic":
        mz, mw = -0.068 * s, 0.03 * s
        top = lambda f: (0.008 - 0.016 * f * f) * s
        bottom = lambda f: (-0.012 * (1 - f * f) - 0.012 * f * f) * s
    elif kind == "comic":
        mz, mw = -0.068 * s, 0.046 * s
        top = lambda f: (0.006 + 0.014 * f * f) * s
        bottom = lambda f: (-0.03 * (1 - f * f) + 0.018 * f * f) * s
    else:
        mz, mw = -0.07 * s, 0.05 * s
        top = lambda f: (0.004 + 0.016 * f * f) * s
        bottom = lambda f: (-0.034 * (1 - f * f) + 0.02 * f * f) * s
    hole(0.0, mz, mw, top, bottom, n=10)
    for edge in (top, bottom):
        ridge([(mw * f, mz + edge(f) + (0.003 if edge is top else -0.003) * s) for f in (-1.0, -0.6, -0.2, 0.2, 0.6, 1.0)],
              0.005 * s)
    # Hair, beard, ears, wreath.
    if kind in ("tragic", "comic"):  # rows of curls round the brow down to the temples
        rows = 3 if kind == "tragic" else 2
        for r in range(rows):
            n = 9 + r
            for k in range(n):
                a = math.pi * (0.06 + 0.88 * k / (n - 1))
                ux = math.cos(a) * rx * (0.9 + 0.08 * r)
                uz = 0.02 * s + math.sin(a) * (0.072 + 0.026 * r) * s + (0.012 * s if r == 0 else 0.0)
                curl(ux, uz, (0.015 - 0.001 * r) * s, back=0.004 + 0.004 * r)
    if kind in ("comic", "satyr"):  # a beard of curls round the jaw and the chin, a moustache
        for r, kk in enumerate((0.8, 0.92, 1.03, 1.13)):
            n = 12 - r
            for k in range(n):
                a = math.pi * (1.07 + 0.86 * k / (n - 1))
                ux, uz = math.cos(a) * rx * kk * 0.97, -0.012 * s + math.sin(a) * 0.118 * s * kk
                if abs(ux) < mw + 0.008 * s and uz > mz - 0.04 * s:
                    continue  # the mouth
                curl(ux, uz, (0.013 + 0.001 * r) * s, back=0.002 + 0.005 * r)
        for sd in (-1, 1):  # the moustache: two locks over the lip's corners
            ridge([(sd * 0.008 * s, mz + 0.02 * s), (sd * 0.03 * s, mz + 0.016 * s), (sd * (mw + 0.006 * s), mz + 0.002 * s)],
                  0.007 * s)
    if kind == "satyr":  # pointed ears, a wreath of leaves over the bald brow
        for sd in (-1, 1):
            K.blob(b, (x + sd * 0.1 * s, y - 0.004 * s, z + 0.035 * s), (sd * 0.6, 0, 0.8), (-sd * 0.8, 0, 0.6), (0, 1, 0),
                   lambda u, v, w: 1.0 / math.sqrt((u / (0.042 * s)) ** 2 + (v / (0.012 * s)) ** 2 + (w / (0.006 * s)) ** 2),
                   part, rings=6, segs=8, stage=stage, tint=0.78)
        for k in range(11):
            a = math.pi * (0.08 + 0.84 * k / 10)
            ux, uz = math.cos(a) * rx * 0.9, 0.03 * s + math.sin(a) * 0.08 * s
            c = (x + ux, front(ux, uz) - 0.002 * s, z + uz)
            K.blob(b, c, (math.cos(a + 1.2), 0, math.sin(a + 1.2)), (-math.sin(a + 1.2), 0, math.cos(a + 1.2)), (0, 1, 0),
                   lambda u, v, w: 1.0 / math.sqrt((u / (0.016 * s)) ** 2 + (v / (0.009 * s)) ** 2 + (w / (0.005 * s)) ** 2),
                   part, rings=4, segs=6, stage=stage, tint=0.72)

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
                                t(0.008), "white_paint", sides=4, stage=0.84)
            else:  # a little temple front
                for j in range(4):
                    b.box(t(px + 0.12 + 0.11 * j), t(fy + 0.068), t(BASE + 0.65), t(0.035), t(0.007), t(0.45), "white_paint", stage=0.84)
                b.box(t(px + 0.08), t(fy + 0.068), t(BASE + 0.6), t(0.44), t(0.007), t(0.05), "white_paint", stage=0.84)
                b.box(t(px + 0.08), t(fy + 0.068), t(BASE + 1.1), t(0.44), t(0.007), t(0.05), "white_paint", stage=0.84)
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


def _face(c, k, u, z, out, r=PR_R):
    """A point (m) on face k of a periaktos about c (corner radius r): u along the face (0 at its corner k), z up,
    `out` off its plane (the plane through the corners; the body's face lies 1 cm behind it)."""
    a0, a1 = 2 * math.pi * k / 3, 2 * math.pi * (k + 1) / 3
    p0 = (c[0] + r * math.cos(a0), c[1] + r * math.sin(a0))
    p1 = (c[0] + r * math.cos(a1), c[1] + r * math.sin(a1))
    an = a0 + math.pi / 3
    return (p0[0] + (p1[0] - p0[0]) * u + math.cos(an) * out, p0[1] + (p1[1] - p0[1]) * u + math.sin(an) * out, z)


# The layers of a scene off the face's plane (m). Each lies on the one under it with its back 2 mm inside it, so no two
# faces share a plane (no z-fighting) and each relief stands far enough out to cast a shadow (owner 2026-12-04: "aby
# nie było z-przecięcia i żeby cienie się dobrze kładły na wypukłościach również podczas okręcania").
BOARD = (-0.012, 0.010)  # the painted board, its back 2 mm in the body
SINK = 0.002
PAINT = BOARD[1] + 0.003  # a coat of paint on the board (a line, a mast, a trunk): 3 mm proud
RELIEF = BOARD[1] + 0.014  # a cut-out board on it (a hill, a hull, a temple): 14 mm proud
ON_RELIEF = RELIEF + 0.003  # paint on a cut-out (the pediment's red)


def _quad(b, c, k, corners, out0, out1, part, r, stage=0.88, tint=0.5):
    """A block on face k between four (u, z) corners (bottom left, bottom right, top left, top right), out0 to out1
    off the face: a board cut to a trapezium (a hull, a pediment)."""
    (ua, za), (ub, zb), (uc, zc), (ud, zd) = corners
    pts = [_face(c, k, u, z, o, r) for (u, z) in ((ua, za), (ub, zb)) for o in (out0, out1)]
    pts = [pts[0], pts[2], pts[1], pts[3]]
    top = [_face(c, k, u, z, o, r) for (u, z) in ((uc, zc), (ud, zd)) for o in (out0, out1)]
    pts += [top[0], top[2], top[1], top[3]]
    b.hexa(_T([pts[0], pts[1], pts[2], pts[3], pts[4], pts[5], pts[6], pts[7]]), part, stage=stage, tint=tint)


def _panel(b, c, k, u0, u1, z0, z1, out0, out1, part, r=PR_R, stage=0.86, tint=0.5):
    """A flat board on face k of a periaktos: from u0 to u1 along it, z0 to z1 up, out0 to out1 off it."""
    pts = [_face(c, k, u, z, o, r) for z in (z0, z1) for o in (out0, out1) for u in (u0, u1)]
    b.hexa(_T(pts), part, stage=stage, tint=tint)


def periaktos(b, rng, c, group, r=PR_R, zr=PR_Z, base=BASE):
    """A periaktos (corner radius r, its body from zr[0] to zr[1] on the floor at `base`): a three-sided prism of dark
    wood on a bronze turntable, a scene on each face, painted and cut in low relief: the sea with a ship, a grove, a
    city's temple; its own loop group (it turns about its pivot, whole: bo_asset._wonk does not bend it). The scenes
    are drawn for a face 1.82 m high and 0.74 m wide and scaled to it."""
    z0, z1 = zr
    b.lathe(t(c[0]), t(c[1]), t(base), [(t(0.09), 0), (t(0.09), t(0.03)), (t(0.0), t(0.03))], "bronze", sides=12, stage=0.6,
            tint=0.5)  # the turntable on its pin (it stands)
    if not b.detail:
        b.prop("periaktos %d" % group, t(c[0] - r), t(c[1] - r), t(base), t(c[0] + r), t(c[1] + r), t(z1 + 0.05))
    b.loop = group if b.detail else None
    b.lathe(t(c[0]), t(c[1]), t(z0), [(t(r - 0.02), 0), (t(r - 0.02), t(z1 - z0)), (t(0.0), t(z1 - z0))], "dark_wood",
            sides=3, stage=0.8, tint=0.4)
    for zz in (z0, z1 - 0.05):  # the head and the foot: a frame a little wider
        b.lathe(t(c[0]), t(c[1]), t(zz), [(t(r + 0.02), 0), (t(r + 0.02), t(0.05)), (t(0.0), t(0.05))], "dark_wood",
                sides=3, stage=0.8, tint=0.3)
    if b.detail:
        lo, hi = z0 + 0.1, z1 - 0.1
        s, q = (hi - lo) / 1.82, r / 0.43

        def face(k, u, z, out):
            return _face(c, k, u, z, out, r)

        def panel(k, u0, u1, za, zb, out0, out1, part, stage=0.88, tint=0.5):
            _panel(b, c, k, u0, u1, za, zb, out0, out1, part, r, stage=stage, tint=tint)

        def quad(k, corners, out0, out1, part, tint=0.5):
            _quad(b, c, k, corners, out0, out1, part, r, tint=tint)

        def crown(k, u, z, rx, rz, deep):  # a round cut-out (a tree's crown), its back sunk in the board
            an = 2 * math.pi * k / 3 + math.pi / 3
            nrm, tan = (math.cos(an), math.sin(an), 0.0), (-math.sin(an), math.cos(an), 0.0)
            K.blob(b, face(k, u, z, BOARD[1] + deep / 2 - SINK), tan, (0, 0, 1), nrm,
                   lambda qq, v, w: 1.0 / math.sqrt((qq / rx) ** 2 + (v / rz) ** 2 + (w / (deep / 2 + SINK)) ** 2),
                   "painted_wood_green", rings=8, segs=12, stage=0.89, tint=0.25)

        # The sea: a blue board, four rows of white waves (paint laid thick, a rounded ridge), a black ship (a hull of
        # pitched planks cut out) with a black mast and a white sail (cut out).
        panel(0, 0.07, 0.93, lo, hi, *BOARD, "painted_wood_blue", stage=0.86)
        for row in range(4):
            zz = lo + (0.25 + 0.3 * row) * s
            b.tube_path(_T([face(0, 0.12 + 0.76 * j / 16, zz + 0.03 * s * math.sin(j * 1.35 + row), BOARD[1] + 0.001)
                            for j in range(17)]), t(0.007 * s), "white_paint", sides=6, stage=0.88)
        hz = lo + 1.33 * s
        quad(0, ((0.36, hz), (0.64, hz), (0.3, hz + 0.09 * s), (0.7, hz + 0.09 * s)), BOARD[1] - SINK, RELIEF, "pitched_wood")
        panel(0, 0.494, 0.506, hz + 0.08 * s, lo + 1.76 * s, BOARD[1] - SINK, PAINT, "black_paint")
        quad(0, ((0.4, lo + 1.47 * s), (0.6, lo + 1.47 * s), (0.41, lo + 1.73 * s), (0.59, lo + 1.73 * s)),
             BOARD[1] - SINK, RELIEF - 0.004, "painted_wood_white")
        # The grove: a white board (the sky), a green hill cut out with a rounded top, three trees: trunks painted
        # ochre, crowns cut out round.
        panel(1, 0.07, 0.93, lo, hi, *BOARD, "painted_wood_white", stage=0.86)
        hill = lambda u: lo + (0.3 + 0.17 * math.sin(math.pi * (u - 0.08) / 0.84)) * s
        n = 8
        for j in range(n):
            ua, ub = 0.08 + 0.84 * j / n, 0.08 + 0.84 * (j + 1) / n
            quad(1, ((ua, lo + 0.005), (ub, lo + 0.005), (ua, hill(ua)), (ub, hill(ub))), BOARD[1] - SINK, RELIEF - 0.004,
                 "painted_wood_green", tint=0.6)
        for j, u in enumerate((0.27, 0.5, 0.73)):
            h = (0.55, 0.8, 0.6)[j] * s
            foot = hill(u) - 0.04 * s  # the trunk goes down behind the hill's cut-out
            panel(1, u - 0.016, u + 0.016, foot, hill(u) + h, BOARD[1] - SINK, PAINT, "ochre")
            crown(1, u, hill(u) + h + 0.05 * s, 0.11 * q, 0.16 * s, 0.016)
        # The city: an ochre board, a temple's front cut out of white boards (steps, four columns, the beam, the
        # pediment), the pediment's field painted red.
        panel(2, 0.07, 0.93, lo, hi, *BOARD, "painted_wood_ochre", stage=0.86)
        bz = lo + 0.5 * s
        panel(2, 0.2, 0.8, bz, bz + 0.08 * s, BOARD[1] - SINK, RELIEF, "painted_wood_white")
        for j in range(4):
            u = 0.26 + 0.16 * j
            panel(2, u - 0.022, u + 0.022, bz + 0.08 * s - 0.004, bz + 0.7 * s + 0.004, BOARD[1] - SINK, RELIEF - 0.004,
                  "painted_wood_white")
        panel(2, 0.2, 0.8, bz + 0.7 * s, bz + 0.79 * s, BOARD[1] - SINK, RELIEF, "painted_wood_white")
        pz = bz + 0.79 * s
        quad(2, ((0.2, pz - 0.004), (0.8, pz - 0.004), (0.49, pz + 0.22 * s), (0.51, pz + 0.22 * s)), BOARD[1] - SINK, RELIEF,
             "painted_wood_white")
        quad(2, ((0.28, pz + 0.025 * s), (0.72, pz + 0.025 * s), (0.495, pz + 0.17 * s), (0.505, pz + 0.17 * s)),
             RELIEF - SINK, ON_RELIEF, "red_paint")
        # the corner posts: rounded edges of the frame
        for k in range(3):
            a = 2 * math.pi * k / 3
            b.log((t(c[0] + (r - 0.01) * math.cos(a)), t(c[1] + (r - 0.01) * math.sin(a)), t(z0 + 0.05)),
                  (t(c[0] + (r - 0.01) * math.cos(a)), t(c[1] + (r - 0.01) * math.sin(a)), t(z1 - 0.05)), t(0.025), sides=6,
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
