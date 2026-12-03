"""The college (Z:85-86; docs/gameplay/09-kultura.md; docs/STYL-BUDOWLI.md ch. 55).

Mechanics unchanged (data/buildings.json, data/building_stats.json): 3x3 by a road, 12 workers, no risk of fire, a
risk of falling down, a poor neighbour (appeal -5, -8 within 2 tiles); it trains philosophers, a few a month, who
walk to a podium joined to it by road. Pattern (S-008, eZeus, analysis only): one image of the school and a work
overlay. Our own (common knowledge of the Greek schools, no shapes taken): the Academy and the Lyceum were
colonnades and exedrae, curved stone benches where the master sat with his pupils, in a grove; geometry was drawn
with a compass in fine sand spread on a tray (the abax: "let no one ignorant of geometry enter"); the books were
papyrus rolls kept upright in round boxes (capsae); speeches were timed by a water clock (the klepsydra of the
law courts); Athena, goddess of wisdom, and her owl.

The school (6 x 6 m, x east, y south, the camera from the south-east): a hall of blue-grey ashlar (culture, ch. 2)
under slate-blue tiles, its ridge east-west; the side walls drawn out as antae to a porch of four Ionic columns
(a stoa's front) under a beam with a painted key. In the court south of it, west of the path, a curved exedra of
stone with a marble seat; east of the path the geometry tray on stone trestles, a bronze compass turning in its
sand and drawing a circle (the work loop). The story in the south-east corner, a cypress in the south-west.
"""
import math
import random

import bo_detail as D
import bo_growers as GR
import bo_palace as P
from bo_asset import makes
from bo_detail import t

BASE = 0.3  # the floor of the hall and the porch
HALL = (0.4, 0.4, 5.2, 2.1)  # the hall's walls (m): x, y, w, d
THICK = 0.36
WALL_H = 2.6
TOP = BASE + WALL_H  # the walls' and the beam's top
BEAM = 0.32  # the porch beam's height
FRONT = 3.4  # the porch's front (the beam's face, the eaves over it)
COL_Y, COL_R = 3.2, 0.14
DOOR_W, DOOR_H = 1.0, 2.0
RISE = 0.55
OVER = 0.34
FLOOR_Y = 3.48  # the porch floor's south edge
PATH = (2.65, 3.35)
EXEDRA = (1.35, 5.0)  # the exedra's middle: its bench curves round the north half
EX_R = (0.55, 0.95, 1.05)  # the seat's front, the back's front, the back's rear (m from the middle)
TRAY = (3.95, 4.0, 5.15, 4.9)  # the geometry tray (x0, y0, x1, y1)
TRAY_Z = 0.72  # its sand's top
PIVOT = (4.55, 4.45)  # the compass's fixed point in the sand
REACH = 0.28  # the circle it draws
HINGE = 0.36  # its head over the sand
PERIOD = 8.0
STORIES = {"athena": "ołtarzyk Ateny: ołtarz z brązową sową i wieńcem oliwnym",
           "scrolls": "zwoje: marmurowa ława z trzema okrągłymi skrzynkami zwojów papirusu i rozwiniętym zwojem",
           "klepsydra": "klepsydra: zegar wodny z dwóch glinianych naczyń na kamiennych stopniach, woda ściekająca brązową rurką"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def hall(b, rng, room):
    """The hall, its porch in antis with four Ionic columns, the roof along x."""
    x, y, w, d = HALL
    hy = y + d
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="stone_cool", block=(0.5, 0.28),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)],
         windows=[("s", 0.75, 0.5, 1.0, 0.75), ("s", w - 0.75 - 0.5, 0.5, 1.0, 0.75),
                  ("e", "mid", 0.4, 1.2, 0.5), ("w", "mid", 0.4, 1.2, 0.5)], wreath=True, ornate=True)
    # The porch floor (a stylobate as high as the hall's floor), its steps at the path, the antae.
    b.solid("porch floor", t(x - 0.05), t(hy + 0.05), 0, t(x + w + 0.05), t(FLOOR_Y), t(BASE), block="porch")
    b.cbox(t(x - 0.05), t(hy + 0.05), 0, t(w + 0.1), t(FLOOR_Y - hy - 0.05), t(BASE), t(0.02), "stone", stage=0.05, tint=0.55)
    b.solid("steps", t(PATH[0] - 0.15), t(FLOOR_Y), 0, t(PATH[1] + 0.15), t(FLOOR_Y + 0.22), t(0.15), block="porch")
    b.cbox(t(PATH[0] - 0.15), t(FLOOR_Y), 0, t(PATH[1] - PATH[0] + 0.3), t(0.22), t(0.15), t(0.015), "stone", stage=0.06,
           tint=0.45)
    anta_h = WALL_H - BEAM
    for wall in (D.Wall(x, hy, FRONT - hy, "y", BASE, anta_h, THICK),
                 D.Wall(x + w, hy, FRONT - hy, "y", BASE, anta_h, THICK, outward=-1)):
        D.brick_wall(b, wall, rng, part="stone_cool", stage=(0.08, 0.5), block=(0.5, 0.28), group="porch")
    for ax in (x, x + w - THICK):  # the antae's capitals: a marble band at their heads
        b.cbox(t(ax - 0.02), t(FRONT - 0.3), t(TOP - BEAM - 0.08), t(THICK + 0.04), t(0.32), t(0.08), t(0.01), "marble",
               stage=0.5, tint=0.65)
    inner = (x + THICK, x + w - THICK)
    bay = (inner[1] - inner[0]) / 5
    for k in range(1, 5):
        P.ionic(b, inner[0] + k * bay, COL_Y, BASE, TOP - BEAM - BASE, COL_R, rng)
    # The beam over the columns and the antae, the side beams back to the hall's front, the ceiling.
    b.solid("porch beam", t(x), t(COL_Y - 0.18), t(TOP - BEAM), t(x + w), t(FRONT), t(TOP), block="porch")
    b.cbox(t(x), t(COL_Y - 0.18), t(TOP - BEAM), t(w), t(FRONT - COL_Y + 0.18), t(BEAM), t(0.015), "stone_cool", stage=0.5,
           tint=0.55)
    b.box(t(x - 0.03), t(FRONT - 0.02), t(TOP - 0.07), t(w + 0.06), t(0.07), t(0.07), "marble", stage=0.52, tint=0.7)
    for sx in (x, x + w - THICK):
        b.solid("porch side beam", t(sx), t(hy), t(TOP - BEAM), t(sx + THICK), t(COL_Y - 0.18), t(TOP), block="porch")
        b.box(t(sx), t(hy), t(TOP - BEAM), t(THICK), t(COL_Y - 0.18 - hy), t(BEAM), "stone_cool", stage=0.5, tint=0.5)
    b.solid("porch ceiling", t(inner[0]), t(hy), t(TOP - 0.08), t(inner[1]), t(COL_Y - 0.18), t(TOP), block="porch")
    b.box(t(inner[0]), t(hy), t(TOP - 0.08), t(inner[1] - inner[0]), t(COL_Y - 0.18 - hy), t(0.08), "dark_wood", stage=0.55,
          tint=0.45)
    if b.detail:  # a painted key along the beam's face (ch. 2 point 3)
        D.meander(b, x + 0.1, FRONT + 0.005, w - 0.2, TOP - BEAM + 0.06, along_x=True, outward=1, unit=0.06, part="ochre",
                  stage=0.52)
    D.tiled_roof(b, x, y, w, FRONT - y, TOP, RISE, rng, along_x=True, overhang=OVER, antefix=True, tiles="roof_slate",
                 gable="stone_cool")
    if b.detail:
        D.acroteria(b, x, y, w, FRONT - y, TOP, RISE * D.ROOF_STEEP, OVER, size=0.32)


def path(b):
    """The path of slabs from the steps to the road."""
    y0 = FLOOR_Y + 0.22
    b.solid("path", t(PATH[0]), t(y0), 0, t(PATH[1]), t(5.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y0 + 0.02
    while yy < 5.6:
        for cx in (PATH[0] + g.uniform(0.02, 0.05), PATH[0] + 0.35 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.29, 0.31)), t(0.36), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.4


def _ring_box(b, name, cx, cy, r0, r1, a0, a1, z0, z1, part, tint, stage, solid=True):
    """One block of a curved bench: from r0 to r1 about (cx, cy), between the angles a0 and a1 (0 east, pi/2 north)."""
    am = (a0 + a1) / 2
    rm = (r0 + r1) / 2
    ux, uy = math.cos(am), -math.sin(am)  # outward (y grows south)
    vx, vy = -uy, ux  # along the arc
    half = rm * math.sin((a1 - a0) / 2) + 0.004
    c = (cx + rm * ux, cy + rm * uy, (z0 + z1) / 2)
    b.obox(_T([c])[0], (t(ux * (r1 - r0) / 2), t(uy * (r1 - r0) / 2), 0.0), (t(vx * half), t(vy * half), 0.0),
           (0.0, 0.0, t((z1 - z0) / 2)), part, stage=stage, tint=tint)
    if solid:
        xs = [cx + r * math.cos(a) for r in (r0, r1) for a in (a0, a1)]
        ys = [cy - r * math.sin(a) for r in (r0, r1) for a in (a0, a1)]
        b.solid(name, t(min(xs)), t(min(ys)), t(z0), t(max(xs)), t(max(ys)), t(z1), block="exedra")


def exedra(b, rng):
    """West of the path: a curved bench of stone round the north half of a circle, open to the south (to the
    camera), a marble seat on it and a back with a marble coping; lion's feet of stone at its two ends."""
    cx, cy = EXEDRA
    r0, r1, r2 = EX_R
    n = 14 if b.detail else 6
    g = random.Random(b.name.replace("_lod1", "") + " exedra")
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        _ring_box(b, "exedra seat", cx, cy, r0 + 0.04, r1, a0, a1, 0.0, 0.36, "stone_cool", g.uniform(0.4, 0.6), 0.3)
        _ring_box(b, "exedra seat top", cx, cy, r0, r1, a0, a1, 0.36, 0.42, "marble", g.uniform(0.55, 0.7), 0.35, solid=False)
        _ring_box(b, "exedra back", cx, cy, r1, r2, a0, a1, 0.0, 0.88, "stone_cool", g.uniform(0.4, 0.6), 0.3)
        _ring_box(b, "exedra coping", cx, cy, r1 - 0.02, r2 + 0.03, a0, a1, 0.88, 0.94, "marble", g.uniform(0.55, 0.7), 0.35,
                  solid=False)
    if b.detail:  # the bench's ends: a scroll of marble on each, as an arm
        for s in (-1, 1):
            ex = cx + s * (r0 + r1) / 2
            b.tube_path(_T([(ex, cy - 0.02, 0.42), (ex, cy + 0.03, 0.52), (ex, cy + 0.06, 0.48), (ex, cy + 0.05, 0.42)]),
                        t(0.05), "marble", sides=8, stage=0.36, caps=True)


@makes("plant")
def court(b, rng):
    """The court's life: a cypress in the south-west corner, laurels in pots on the porch beside the door's line,
    ivy on the east wall."""
    P.cypress(b, rng, 0.55, 5.5, z=0.02, h=2.6)  # its stem from the ground (it starts 2 cm under z)
    for px in (2.05, 3.95):
        D.potted_plant(b, px, 2.98, scale=0.55, rng=rng, z=BASE, name="porch laurel %.1f" % px, bloom=None)
    if b.detail:
        D.ivy(b, HALL[0] + HALL[2], 0.55, 0.45, BASE, BASE + 1.9, rng, along_x=False, out=1)


def tray(b, rng):
    """East of the path: the geometry tray, a shallow wooden box of fine sand on two stone trestles; figures drawn
    in the sand (a circle, the triangle in it, a line through its middle), a ruler on the rim. The compass stands in
    it (the work loop)."""
    x0, y0, x1, y1 = TRAY
    zb = TRAY_Z - 0.06  # the box's floor
    b.solid("sand table", t(x0), t(y0), 0, t(x1), t(y1), t(TRAY_Z + 0.02))
    for lx in (x0 + 0.1, x1 - 0.26):
        b.cbox(t(lx), t(y0 + 0.08), 0, t(0.16), t(y1 - y0 - 0.16), t(zb), t(0.015), "stone", stage=0.55, tint=0.45)
    b.box(t(x0), t(y0), t(zb), t(x1 - x0), t(y1 - y0), t(0.03), "dark_wood", stage=0.6, tint=0.4)  # its floor
    for (bx, by, sx, sy) in ((x0, y0, x1 - x0, 0.05), (x0, y1 - 0.05, x1 - x0, 0.05), (x0, y0 + 0.05, 0.05, y1 - y0 - 0.1),
                             (x1 - 0.05, y0 + 0.05, 0.05, y1 - y0 - 0.1)):
        b.box(t(bx), t(by), t(zb), t(sx), t(sy), t(0.08), "dark_wood", stage=0.6, tint=0.5)  # its rim
    b.box(t(x0 + 0.05), t(y0 + 0.05), t(zb + 0.03), t(x1 - x0 - 0.1), t(y1 - y0 - 0.1), t(TRAY_Z - zb - 0.03), "sand",
          stage=0.65, tint=0.6)
    if not b.detail:
        return
    px, py = PIVOT
    zs = TRAY_Z + 0.002
    ring = [(px + REACH * math.cos(2 * math.pi * k / 40), py - REACH * math.sin(2 * math.pi * k / 40), zs) for k in range(41)]
    b.tube_path(_T(ring), t(0.006), "sand", sides=4, stage=0.9, tint=0.2)  # the circle, a groove of darker sand
    tri = [(px + REACH * math.cos(a), py - REACH * math.sin(a), zs) for a in (math.pi / 2, math.pi * 7 / 6, math.pi * 11 / 6,
                                                                               math.pi / 2)]
    b.tube_path(_T(tri), t(0.005), "sand", sides=4, stage=0.9, tint=0.25)
    b.tube_path(_T([(px - REACH - 0.12, py, zs), (px + REACH + 0.12, py, zs)]), t(0.005), "sand", sides=4, stage=0.9,
                tint=0.25)
    b.box(t(x0 + 0.12), t(y1 - 0.045), t(TRAY_Z + 0.02), t(0.5), t(0.035), t(0.01), "wood", stage=0.95, tint=0.6)  # the ruler


def compass(b, rng):
    """The bronze compass standing in the sand: one leg on the fixed point, the other on the circle; it turns about
    the fixed leg (group 1), drawing the circle."""
    px, py = PIVOT
    zs = TRAY_Z
    head = (px + REACH / 2, py, zs + HINGE)
    b.loop = 1 if b.detail else None
    b.tube_path(_T([(px, py, zs - 0.01), head]), t(0.009), "bronze", sides=6, stage=0.95, tint=0.5)
    b.tube_path(_T([(px + REACH, py, zs - 0.01), head]), t(0.009), "bronze", sides=6, stage=0.95, tint=0.45)
    b.lathe(t(head[0]), t(head[1]), t(head[2] - 0.02), [(t(0.0), 0), (t(0.022), t(0.005)), (t(0.022), t(0.035)), (t(0.0), t(0.045))],
            "bronze", sides=10, stage=0.95, tint=0.6)  # its hinge
    b.loop = None


@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """In the south-east corner (x 3.8-5.9, y 5.15-5.95), in sight of the camera."""
    if name == "athena":
        ax, ay = 4.55, 5.35
        GR._altar(b, ax, ay)
        b.prop("owl", t(ax + 0.08), t(ay + 0.1), t(0.78), t(ax + 0.42), t(ay + 0.3), t(1.15))
        GR.owl(b, ax + 0.25, ay + 0.2, 0.78)
        with b.making("plant"):  # a wreath of olive leaves round the altar's top
            pts = [(t(ax - 0.03 + 0.56 * f), t(ay + 0.405), t(0.66 + 0.025 * math.sin(math.pi * f * 5))) for f in
                   [i / 14 for i in range(15)]]
            b.tube_path(pts, t(0.022), "olive_leaves", sides=5, stage=0.95, tint=0.5)
        D.amphora(b, 5.45, 5.55, scale=0.7, rng=rng, name="oil jar")
    elif name == "scrolls":
        scrolls(b, rng)
    else:
        klepsydra(b, rng)


def scrolls(b, rng):
    """A marble bench, three round boxes on it with scrolls standing in them, a fourth scroll open on the bench."""
    x0, y0, x1, y1 = 3.95, 5.3, 5.55, 5.72
    zt = 0.45
    b.solid("scroll bench", t(x0), t(y0), 0, t(x1), t(y1), t(zt))
    for lx in (x0 + 0.08, x1 - 0.26):
        b.cbox(t(lx), t(y0 + 0.04), 0, t(0.18), t(y1 - y0 - 0.08), t(zt - 0.07), t(0.012), "stone", stage=0.55, tint=0.45)
    b.cbox(t(x0), t(y0), t(zt - 0.07), t(x1 - x0), t(y1 - y0), t(0.07), t(0.012), "marble", stage=0.6, tint=0.62)
    g = random.Random(b.name.replace("_lod1", "") + " scrolls")
    for k, cx in enumerate((x0 + 0.2, x0 + 0.48, x0 + 0.76)):
        cy = (y0 + y1) / 2
        r = 0.1
        b.prop("capsa %d" % k, t(cx - r - 0.01), t(cy - r - 0.01), t(zt), t(cx + r + 0.01), t(cy + r + 0.01), t(zt + 0.42))
        b.lathe(t(cx), t(cy), t(zt), [(t(r), 0), (t(r), t(0.26)), (t(r - 0.012), t(0.26)), (t(r - 0.012), t(0.03)), (t(0.0), t(0.03))],
                "dark_wood", sides=16 if b.detail else 6, stage=0.92, tint=0.4 + 0.1 * k)  # the box, open
        b.lathe(t(cx), t(cy), t(zt + 0.07), [(t(r + 0.004), 0), (t(r + 0.004), t(0.025)), (t(0.0), t(0.025))], "bronze",
                sides=16 if b.detail else 6, stage=0.93, tint=0.4)  # a bronze band round it
        if b.detail:
            for j in range(6):  # the scrolls standing in it, their tops over the rim
                a = 2 * math.pi * j / 6 + g.uniform(-0.2, 0.2)
                sx, sy = cx + 0.05 * math.cos(a), cy + 0.05 * math.sin(a)
                h = 0.3 + g.uniform(0.0, 0.08)
                b.lathe(t(sx), t(sy), t(zt + 0.03), [(t(0.024), 0), (t(0.024), t(h)), (t(0.0), t(h))], "papyrus", sides=8,
                        stage=0.94, tint=g.uniform(0.4, 0.75))
                b.lathe(t(sx), t(sy), t(zt + 0.03 + h), [(t(0.008), 0), (t(0.012), t(0.01)), (t(0.0), t(0.025))], "dark_wood",
                        sides=6, stage=0.95, tint=0.35)  # the rod's knob
        else:
            b.lathe(t(cx), t(cy), t(zt + 0.03), [(t(r - 0.015), 0), (t(r - 0.015), t(0.33)), (t(0.0), t(0.33))], "papyrus", sides=6,
                    stage=0.94, tint=0.6)
    # The open scroll: two rolls and the sheet between them, lines of writing in columns on it.
    ox0, ox1, oy = x0 + 1.0, x1 - 0.08, (y0 + y1) / 2
    b.prop("open scroll", t(ox0 - 0.02), t(oy - 0.12), t(zt), t(ox1 + 0.02), t(oy + 0.12), t(zt + 0.07))
    for sx in (ox0, ox1 - 0.06):
        b.log((t(sx + 0.03), t(oy - 0.11), t(zt + 0.03)), (t(sx + 0.03), t(oy + 0.11), t(zt + 0.03)), t(0.028), sides=10,
              stage=0.96, tint=0.55)
    b.box(t(ox0 + 0.05), t(oy - 0.1), t(zt), t(ox1 - ox0 - 0.1), t(0.2), t(0.004), "papyrus", stage=0.96, tint=0.7)
    if b.detail:
        for col in range(2):
            for row in range(9):
                lx = ox0 + 0.08 + col * 0.18
                ll = 0.14 - (0.05 if row == 8 else g.uniform(0.0, 0.02))
                b.box(t(lx), t(oy - 0.085 + row * 0.02), t(zt + 0.004), t(ll), t(0.006), t(0.0015), "black_paint", stage=0.97)


@makes("water")
def klepsydra(b, rng):
    """A water clock: two steps of stone, a clay vessel full of water on the upper with a bronze spout near its
    foot, the water running from it into a second vessel on the lower step; the lines of the hours scored on it."""
    x0, y0, x1, y1 = 4.0, 5.25, 5.6, 5.75
    b.solid("clock step", t(x0), t(y0), 0, t(x1), t(y1), t(0.22))
    b.cbox(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(0.22), t(0.015), "stone", stage=0.55, tint=0.45)
    b.solid("clock stand", t(x0 + 0.05), t(y0 + 0.05), t(0.22), t(x0 + 0.7), t(y1 - 0.05), t(0.82))
    b.cbox(t(x0 + 0.05), t(y0 + 0.05), t(0.22), t(0.65), t(y1 - y0 - 0.1), t(0.6), t(0.015), "stone_cool", stage=0.58, tint=0.55)
    cy = (y0 + y1) / 2
    ux, uz = x0 + 0.38, 0.82
    b.prop("upper vessel", t(ux - 0.2), t(cy - 0.2), t(uz), t(ux + 0.2), t(cy + 0.2), t(uz + 0.42))
    sides = 28 if b.detail else 8
    b.lathe(t(ux), t(cy), t(uz), [(t(0.1), 0), (t(0.17), t(0.08)), (t(0.19), t(0.22)), (t(0.17), t(0.34)), (t(0.15), t(0.38)),
                                  (t(0.17), t(0.4))], "roof_tile", sides=sides, stage=0.9, tint=0.6, top="water", smooth=2)
    if b.detail:
        import bo_observatory as OB
        prof = [(0.1, 0.0), (0.17, 0.08), (0.19, 0.22), (0.17, 0.34)]
        for k in range(4):  # the hours: lines of black glaze round it
            zz = 0.12 + 0.06 * k
            r = next(r0 + (r1 - r0) * (zz - z0) / (z1 - z0) for (r0, z0), (r1, z1) in zip(prof, prof[1:]) if z0 <= zz <= z1) + 0.004
            OB.band(b, t(ux), t(cy), t(uz + zz), [(t(r), 0), (t(r + 0.004), 0), (t(r + 0.004), t(0.008)), (t(r), t(0.008)), (t(r), 0)],
                    "black_glaze", sides=sides, stage=0.92)
    # The spout: a bronze pipe from the vessel's foot east, bent down over the lower vessel's mouth.
    lx, lz = x0 + 1.15, 0.22
    sp = [(ux + 0.14, cy, uz + 0.05), (ux + 0.3, cy, uz + 0.04), (ux + 0.38, cy, uz + 0.0)]
    b.tube_path(_T(sp), t(0.014), "bronze", sides=6, stage=0.92, tint=0.45)
    b.prop("lower vessel", t(lx - 0.22), t(cy - 0.22), t(lz), t(lx + 0.22), t(cy + 0.22), t(lz + 0.44))
    b.lathe(t(lx), t(cy), t(lz), [(t(0.12), 0), (t(0.2), t(0.12)), (t(0.21), t(0.26)), (t(0.17), t(0.36)), (t(0.15), t(0.38)),
                                  (t(0.17), t(0.4))], "roof_tile", sides=sides, stage=0.9, tint=0.5, top="water", smooth=2)
    if b.detail:  # the thin stream from the spout into it
        b.tube_path(_T([(ux + 0.39, cy, uz - 0.01), (ux + 0.4, cy, lz + 0.38)]), t(0.005), "water", sides=5, stage=0.95)


def build(b, rng, story_name, room):
    hall(b, rng, room)
    path(b)
    exedra(b, rng)
    tray(b, rng)
    compass(b, rng)
    court(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 40)
    b.scaffold(height=t(4.0))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    px, py = PIVOT
    pivot = Vector((t(px), -t(py), t(TRAY_Z)))

    def pose(time):
        f = (time % PERIOD) / PERIOD
        a = 2 * math.pi * f  # one turn about the fixed leg: the circle drawn
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("sand table",)
