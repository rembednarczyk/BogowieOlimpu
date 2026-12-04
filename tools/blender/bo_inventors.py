"""The inventors' workshop (Inventors' Workshop; P:11, docs/gameplay/15-atlantyda.md; docs/STYL-BUDOWLI.md ch. 64).

Mechanics unchanged (data/buildings.json, data/building_stats.json): an Atlantean building, 3x3 by a road, 12
workers, a risk of fire (B 8 to O 20), no risk of falling down, no appeal; it trains inventors, who walk to a
laboratory joined to it by road. Pattern (S-008, eZeus, analysis only): one image of the building and a work
overlay. Our own (common knowledge, no shapes taken): the apprentices of the Alexandrian engineers learnt on
machines: shear legs with a pulley and a windlass lifting a block (Vitruvius' hoisting machines), Ctesibius' force
pump throwing a jet of water, Hero's little temple of automata, the hodometer cart that counts the miles. Atlantis
(ch. 6): marble, sea turquoise tiles, orichalc, waves, water by the building.

The workshop (6 x 6 m, x east, y south, the camera from the south-east): a hall of marble ashlar along the north
under turquoise tiles, its ridge east-west, a shell of orichalc in its east gable, a rack of tools on its front.
West of the court an open shed on four Atlantean columns with the apprentices' bench; east of the path the shear
legs: a windlass between them winds the rope over the pulley and lifts a marble block and lets it down again (the
work loop). The story in the south-east corner, a cypress in the south-west.
"""
import math
import random

import bo_detail as D
import bo_laboratory as LA
import bo_observatory as OB
import bo_palace as P
import bo_refinery as RF
import bo_tools as TL
import bo_university as UN
from bo_asset import makes
from bo_detail import t

BASE = 0.3
HALL = (0.3, 0.3, 5.4, 1.9)
THICK = 0.34
WALL_H = 2.8
TOP = BASE + WALL_H
RISE = 0.6
OVER = 0.32
DOOR_W, DOOR_H = 1.0, 2.0
HY = HALL[1] + HALL[3]  # 2.2
PATH = (2.7, 3.3)
PAVE = 0.14
COURT = (2.0, 5.7, 4.9)  # x0, x1, y1
SHED = (0.3, 2.6, 1.95, 4.9)  # its floor
SHED_COLS = (0.5, 1.75)
SHED_YS = (3.1, 4.35)
SHED_BEAM = (1.95, 2.18)
SHED_ROOF = (0.36, 2.86, 1.53, 1.78)  # x, y, w, d
BENCH = (0.78, 3.15, 1.42, 4.3)
# The shear legs: feet north of the block, the apex over it; the windlass between the legs.
CRANE = (4.7, 3.75)
APEX_Z = 2.5
FEET = ((4.15, 3.25), (5.25, 3.25))
DRUM_Z = 0.75
BLOCK = (0.5, 0.4, 0.32)  # w, d, h
LIFT = 0.85
DRUM_R = 0.06
PERIOD = 8.0
STORIES = {"pump": "pompa: tłocznia Ktesibiosa, dwa brązowe cylindry, wahacz i dysza, strumień wody do kadzi",
           "automaton": "automat: świątynka z otwartymi drzwiami na marmurowym postumencie, figurka z orichalku, ołtarzyk",
           "hodometer": "drogomierz: dwukołowy wózek z kołem zębatym na skrzyni i misą kamyków liczących mile"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def hall(b, rng, room):
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="marble", block=(0.5, 0.28),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)],
         windows=[("s", 1.4, 0.4, 1.0, 0.8), ("s", w - 1.4 - 0.4, 0.4, 1.0, 0.8),
                  ("e", "mid", 0.4, 1.2, 0.6), ("w", "mid", 0.4, 1.2, 0.6)], wreath=True, ornate=True)
    dx0 = x + (w - DOOR_W) / 2
    dx1 = dx0 + DOOR_W
    for jx in (dx0 - 0.06, dx1):
        b.cbox(t(jx), t(HY), t(BASE), t(0.06), t(0.03), t(DOOR_H), t(0.006), "orichalc", stage=0.85, tint=0.55)
    b.cbox(t(dx0 - 0.09), t(HY), t(BASE + DOOR_H), t(DOOR_W + 0.18), t(0.035), t(0.07), t(0.006), "orichalc", stage=0.85,
           tint=0.6)
    for top, dy in ((BASE - 0.1, 0.36), (BASE, 0.18)):
        b.solid("door steps", t(PATH[0] - 0.3), t(HY), 0, t(PATH[1] + 0.3), t(HY + dy), t(top), block="steps")
        b.cbox(t(PATH[0] - 0.3), t(HY), 0, t(PATH[1] - PATH[0] + 0.6), t(dy), t(top), t(0.012), "marble", stage=0.08,
               tint=0.5 if dy > 0.2 else 0.62)
    D.tiled_roof(b, x, y, w, d, TOP, RISE, rng, along_x=True, overhang=OVER, antefix=True, tiles="roof_turquoise",
                 gable="marble")
    RF.shell_fan(b, x + w, y + d / 2, TOP + 0.08, 0.32, normal=(1, 0), stage=0.88, ribs=9 if b.detail else 5)
    UN.waves(b, (x + w, y + 0.2), d - 0.4, "y", (1, 0), BASE + 2.05)
    UN.waves(b, (dx1 + 0.25, HY), 0.95, "x", (0, 1), BASE + 2.25)


def shed(b, rng):
    """The apprentices' open shed: a floor of flags, four Atlantean columns under marble beams, tie beams under the
    gables, a ceiling of dark boards, a gable roof of turquoise tiles along y."""
    D.workshop_floor(b, *SHED, rng)
    group = "shed"
    y0, y1 = SHED_ROOF[1] - 0.02, SHED_ROOF[1] + SHED_ROOF[3] + 0.02
    with b.raised(t(D.FLOOR)):
        for cx in SHED_COLS:
            for cy in SHED_YS:
                OB.column(b, cx, cy, 0.0, SHED_BEAM[0] - D.FLOOR, 0.1, rng)
    for cx in SHED_COLS:
        b.solid("shed beam", t(cx - 0.12), t(y0), t(SHED_BEAM[0]), t(cx + 0.12), t(y1), t(SHED_BEAM[1]), block=group)
        b.cbox(t(cx - 0.12), t(y0), t(SHED_BEAM[0]), t(0.24), t(y1 - y0), t(SHED_BEAM[1] - SHED_BEAM[0]), t(0.01), "marble",
               stage=0.5, tint=0.6)
    wx0, wx1 = SHED_COLS[0] + 0.12, SHED_COLS[1] - 0.12
    for ty in (y0 + 0.08, y1 - 0.28):
        b.solid("shed tie", t(wx0), t(ty), t(SHED_BEAM[0]), t(wx1), t(ty + 0.2), t(SHED_BEAM[1]), block=group)
        b.box(t(wx0), t(ty), t(SHED_BEAM[0]), t(wx1 - wx0), t(0.2), t(SHED_BEAM[1] - SHED_BEAM[0]), "marble", stage=0.5, tint=0.55)
    b.solid("shed ceiling", t(wx0), t(y0), t(SHED_BEAM[1] - 0.06), t(wx1), t(y1), t(SHED_BEAM[1]), block=group)
    b.box(t(wx0), t(y0), t(SHED_BEAM[1] - 0.06), t(wx1 - wx0), t(y1 - y0), t(0.06), "dark_wood", stage=0.55, tint=0.45)
    UN.waves(b, (SHED_COLS[1] + 0.12, y0 + 0.25), y1 - y0 - 0.5, "y", (1, 0), SHED_BEAM[0] + 0.04)
    x, y, w, d = SHED_ROOF
    D.tiled_roof(b, x, y, w, d, SHED_BEAM[1], 0.36, rng, along_x=False, overhang=0.2, tiles="roof_turquoise", gable="marble",
                 group=group)


def bench(b, rng):
    """The apprentices' bench: an oak top on four legs; on it bronze toothed wheels, a bow drill on a board, a
    mallet and a little model of a crane's pulley block."""
    x0, y0, x1, y1 = BENCH
    zt = 0.82
    with b.raised(t(D.FLOOR)):
        b.solid("bench", t(x0), t(y0), 0, t(x1), t(y1), t(zt))
        for lx in (x0 + 0.04, x1 - 0.1):
            for ly in (y0 + 0.05, y1 - 0.11):
                b.box(t(lx), t(ly), 0, t(0.06), t(0.06), t(zt - 0.07), "wood", stage=0.88, tint=0.45)
        b.box(t(x0 + 0.06), t(y0 + 0.08), t(0.16), t(x1 - x0 - 0.12), t(y1 - y0 - 0.16), t(0.04), "wood", stage=0.88, tint=0.4)
        b.box(t(x0), t(y0), t(zt - 0.07), t(x1 - x0), t(y1 - y0), t(0.07), "wood", stage=0.88, tint=0.55)
        b.prop("bench things", t(x0 + 0.02), t(y0 + 0.02), t(zt), t(x1 - 0.02), t(y1 - 0.02), t(zt + 0.3))
        for gx, gy, r, n in ((x0 + 0.2, y0 + 0.22, 0.12, 14), (x0 + 0.42, y0 + 0.35, 0.07, 9)):
            b.lathe(t(gx), t(gy), t(zt), [(t(r - 0.015), 0), (t(r - 0.015), t(0.025)), (t(0.0), t(0.025))], "bronze",
                    sides=18 if b.detail else 8, stage=0.95, tint=0.55)
            if b.detail:
                for k in range(n):
                    a = 2 * math.pi * k / n
                    b.obox((t(gx + math.cos(a) * r), t(gy + math.sin(a) * r), t(zt + 0.0125)),
                           (t(math.cos(a) * 0.015), t(math.sin(a) * 0.015), 0.0), (t(-math.sin(a) * 0.012), t(math.cos(a) * 0.012), 0.0),
                           (0.0, 0.0, t(0.0125)), "bronze", stage=0.95, tint=0.5)
        dx, dy = x0 + 0.3, y0 + 0.72  # the bow drill: a board, the spindle standing in it, the bow lying across
        b.box(t(dx - 0.14), t(dy - 0.08), t(zt), t(0.28), t(0.16), t(0.07), "wood", stage=0.95, tint=0.65)
        b.tube_path(_T([(dx, dy, zt + 0.07), (dx, dy, zt + 0.25)]), t(0.01), "wood", sides=6 if b.detail else 4, stage=0.95)
        if b.detail:
            arc = [(dx - 0.2 + 0.4 * i / 8, dy + 0.1 - 0.06 * math.sin(math.pi * i / 8), zt + 0.08) for i in range(9)]
            b.tube_path(_T(arc), t(0.008), "wood", sides=5, stage=0.96)
            b.tube_path(_T([arc[0], (dx, dy + 0.012, zt + 0.15), arc[-1]]), t(0.0025), "rope", sides=3, stage=0.96)
        mx, my = x0 + 0.45, y1 - 0.2  # a mallet lying on the bench
        b.tube_path(_T([(mx - 0.16, my, zt + 0.02), (mx + 0.08, my, zt + 0.02)]), t(0.014), "wood", sides=6 if b.detail else 4,
                    stage=0.95, tint=0.5)
        b.box(t(mx + 0.08), t(my - 0.05), t(zt), t(0.08), t(0.1), t(0.08), "wood", stage=0.95, tint=0.35)


def court(b, rng):
    x0, x1, cy1 = COURT
    g = random.Random(b.name.replace("_lod1", "") + " court")
    b.solid("court paving", t(x0), t(HY + 0.36), 0, t(x1), t(cy1), t(PAVE), block="court")
    if b.detail:
        nx = 9
        sx = (x1 - x0) / nx
        yy, row = HY + 0.36, 0
        while yy < cy1 - 0.01:
            dy = min(0.42, cy1 - yy)
            for i in range(nx):
                part = "teal_stone" if (i + row) % 3 == 0 else "marble"
                b.cbox(t(x0 + i * sx + 0.004), t(yy + 0.004), 0, t(sx - 0.008), t(dy - 0.008), t(PAVE), t(0.008), part,
                       stage=0.07, tint=g.uniform(0.4, 0.7))
            yy += 0.42
            row += 1
    else:
        b.box(t(x0), t(HY + 0.36), 0, t(x1 - x0), t(cy1 - HY - 0.36), t(PAVE), "marble", stage=0.07, tint=0.55)
    for a0, a1 in ((x0, PATH[0] - 0.3), (PATH[1] + 0.3, x1)):
        b.solid("court paving", t(a0), t(HY), 0, t(a1), t(HY + 0.36), t(PAVE), block="court")
        b.cbox(t(a0 + 0.004), t(HY + 0.004), 0, t(a1 - a0 - 0.008), t(0.352), t(PAVE), t(0.008), "marble", stage=0.07, tint=0.5)
    b.solid("path", t(PATH[0]), t(cy1), 0, t(PATH[1]), t(5.98), t(PAVE), block="path")
    yy = cy1 + 0.02
    while yy < 5.9:
        for k, cx in enumerate((PATH[0] + 0.01 + g.uniform(0.0, 0.02), PATH[0] + 0.31 + g.uniform(0.0, 0.01))):
            b.cbox(t(cx), t(yy), 0, t(0.28), t(min(0.3, 5.97 - yy)), t(PAVE), t(0.015), "teal_stone" if k == 1 else "stone_cool",
                   stage=0.1, tint=g.uniform(0.35, 0.65))
        yy += 0.33


def _leg_at(foot, z):
    """The point of a leg from `foot` to the apex at height z."""
    f = (z - PAVE) / (APEX_Z - PAVE)
    return (foot[0] + (CRANE[0] - foot[0]) * f, foot[1] + (CRANE[1] - foot[1]) * f, z)


def crane(b, rng):
    """The shear legs: two oak legs from the paving north of the block meeting over it, lashed at the apex, a stay
    of rope back to a bronze ring on a stake; a bronze pulley at the apex; a windlass drum between the legs with
    handspikes at both ends winds the rope that runs up over the pulley and down to a bronze lewis in a marble
    block. Groups 1 (the drum), 2 (the block), 3 (the hanging rope, shortening as the block rises)."""
    cx, cy = CRANE
    b.prop("crane", t(4.02), t(2.62), t(PAVE), t(5.38), t(4.02), t(APEX_Z + 0.16))
    apex = (cx, cy, APEX_Z)
    for f in FEET:
        b.tube_path(_T([(f[0], f[1], PAVE + 0.04), apex]), t(0.05), "wood", sides=8 if b.detail else 5, stage=0.8, tint=0.45)
        b.box(t(f[0] - 0.08), t(f[1] - 0.08), t(PAVE), t(0.16), t(0.16), t(0.07), "wood", stage=0.78, tint=0.35)  # its pad
    tz = 1.25  # a tie between the legs
    a, c = _leg_at(FEET[0], tz), _leg_at(FEET[1], tz)
    b.tube_path(_T([a, c]), t(0.03), "wood", sides=6 if b.detail else 4, stage=0.8, tint=0.5)
    b.tube_path(_T([(cx, cy, APEX_Z + 0.02), (cx, 2.75, PAVE + 0.3)]), t(0.012), "rope", sides=5 if b.detail else 4, stage=0.85)
    b.tube_path(_T([(cx, 2.75, PAVE), (cx, 2.75, PAVE + 0.32)]), t(0.035), "wood", sides=6 if b.detail else 4, stage=0.8)  # the stake
    if b.detail:
        b.lathe(t(cx), t(cy), t(APEX_Z - 0.04), [(t(0.07), 0), (t(0.07), t(0.1)), (t(0.0), t(0.1))], "rope", sides=10, stage=0.85)
    LA._x_disc(b, cx - 0.03, cx + 0.03, cy, APEX_Z - 0.12, 0.08, "bronze", 16 if b.detail else 6, 0.86)  # the pulley
    LA._x_disc(b, cx - 0.06, cx + 0.06, cy, APEX_Z - 0.12, 0.015, "iron", 6, 0.86)
    ya = _leg_at(FEET[0], DRUM_Z)
    yb = _leg_at(FEET[1], DRUM_Z)
    dy = ya[1]
    b.loop = 1 if b.detail else None
    LA._x_disc(b, ya[0] - 0.07, yb[0] + 0.07, dy, DRUM_Z, DRUM_R, "wood", 12 if b.detail else 6, 0.86, tint=0.55)
    LA._x_disc(b, (ya[0] + yb[0]) / 2 - 0.15, (ya[0] + yb[0]) / 2 + 0.15, dy, DRUM_Z, DRUM_R + 0.025, "rope",
               12 if b.detail else 6, 0.87)  # the rope wound on it
    for ex in (ya[0] - 0.05, yb[0] + 0.05):  # handspikes through each end
        for k in range(2):
            a_ = math.pi / 4 + k * math.pi / 2
            b.tube_path(_T([(ex, dy - 0.28 * math.cos(a_), DRUM_Z - 0.28 * math.sin(a_)),
                            (ex, dy + 0.28 * math.cos(a_), DRUM_Z + 0.28 * math.sin(a_))]), t(0.016), "wood",
                        sides=5 if b.detail else 4, stage=0.88, tint=0.5)
    b.loop = None
    b.tube_path(_T([(cx, dy, DRUM_Z + DRUM_R + 0.02), (cx, cy - 0.085, APEX_Z - 0.12)]), t(0.01), "rope", sides=5 if b.detail else 4,
                stage=0.88)  # from the drum up over the pulley
    bw, bd, bh = BLOCK
    b.loop = 3 if b.detail else None
    b.tube_path(_T([(cx, cy + 0.085, APEX_Z - 0.12), (cx, cy + 0.085, PAVE + bh + 0.14)]), t(0.01), "rope",
                sides=5 if b.detail else 4, stage=0.88)
    b.loop = 2 if b.detail else None
    b.cbox(t(cx - bw / 2), t(cy + 0.085 - bd / 2), t(PAVE), t(bw), t(bd), t(bh), t(0.015), "marble", stage=0.88, tint=0.6)
    b.lathe(t(cx), t(cy + 0.085), t(PAVE + bh), [(t(0.04), 0), (t(0.04), t(0.03)), (t(0.0), t(0.03))], "bronze", sides=8, stage=0.9)
    if b.detail:  # the ring of the lewis and the hook
        LA._x_ring(b, cx, cy + 0.085, PAVE + bh + 0.08, 0.045, 0.008, "bronze", 12, 0.9)
    b.loop = None


def _lift(time):
    """The block's height over the paving: up in 3 s, held 1.5 s, down in 3 s, resting 0.5 s; smooth starts and
    stops (R-020)."""
    f = time % PERIOD

    def ease(x):
        return x * x * (3 - 2 * x)
    if f < 3.0:
        return LIFT * ease(f / 3.0)
    if f < 4.5:
        return LIFT
    if f < 7.5:
        return LIFT * (1 - ease((f - 4.5) / 3.0))
    return 0.0


def pose(time):
    from mathutils import Matrix, Vector
    cx, cy = CRANE
    h = _lift(time)
    dy = _leg_at(FEET[0], DRUM_Z)[1]
    pivot = Vector((0.0, -t(dy), t(DRUM_Z)))
    out = {1: Matrix.Translation(pivot) @ Matrix.Rotation(-h / DRUM_R, 4, "X") @ Matrix.Translation(-pivot),
           2: Matrix.Translation(Vector((0.0, 0.0, t(h))))}
    top = APEX_Z - 0.12
    length = top - (PAVE + BLOCK[2] + 0.14)
    p = Vector((0.0, 0.0, t(top)))
    s = Matrix.Diagonal((1.0, 1.0, (length - h) / length, 1.0))
    out[3] = Matrix.Translation(p) @ s @ Matrix.Translation(-p)
    return out


@makes("plant")
def green(b, rng):
    P.cypress(b, rng, 0.55, 5.45, z=0.02, h=2.6)
    for px in (2.4, 3.6):
        D.potted_plant(b, px, 5.45, scale=0.5, rng=rng, z=0.0, name="laurel %.1f" % px, bloom=None)
    D.potted_plant(b, 3.86, HY + 0.18, scale=0.45, rng=rng, z=PAVE, name="door flowers", bloom="flower_red")
    if b.detail:
        D.ivy(b, HALL[0], 0.55, 0.45, BASE, BASE + 2.0, rng, along_x=False, out=-1)


@D.finishing
@makes("water")
def story(b, rng, name):
    """In the south-east corner (x 4.0-5.95, y 5.0-5.95), in sight of the camera."""
    if name == "pump":
        pump(b, rng)
    elif name == "automaton":
        automaton(b, rng)
    else:
        hodometer(b, rng)


def pump(b, rng):
    """Ctesibius' force pump on an oak plank: two bronze cylinders, a rocking beam on a post between them working
    their pistons, the air chamber in the middle and its pipe up to a turning nozzle; a jet of water arcs from it
    into a wooden tub (running while the workshop works, spray and ripples where it falls)."""
    import bo_fountain as F
    b.prop("force pump", t(4.05), t(5.05), 0, t(5.95), t(5.95), t(1.12))
    px, py = 4.55, 5.5
    b.box(t(px - 0.42), t(py - 0.22), 0, t(0.84), t(0.44), t(0.07), "wood", stage=0.88, tint=0.45)
    for s in (-1, 1):
        cxx = px + s * 0.24
        b.lathe(t(cxx), t(py), t(0.07), [(t(0.08), 0), (t(0.08), t(0.04)), (t(0.065), t(0.05)), (t(0.065), t(0.42)),
                                         (t(0.075), t(0.45)), (t(0.0), t(0.45))], "bronze", sides=14 if b.detail else 6, stage=0.92,
                tint=0.55)
        b.tube_path(_T([(cxx, py, 0.52), (cxx, py, 0.66)]), t(0.012), "bronze", sides=5 if b.detail else 4, stage=0.93)
        b.tube_path(_T([(cxx, py, 0.15), (px, py, 0.15)]), t(0.02), "bronze", sides=6 if b.detail else 4, stage=0.92)
    b.lathe(t(px), t(py), t(0.07), [(t(0.07), 0), (t(0.07), t(0.3)), (t(0.05), t(0.36)), (t(0.025), t(0.4)), (t(0.0), t(0.4))],
            "bronze", sides=14 if b.detail else 6, stage=0.92, tint=0.6)  # the air chamber
    b.box(t(px - 0.03), t(py + 0.08), t(0.07), t(0.06), t(0.06), t(0.72), "wood", stage=0.9, tint=0.45)  # the beam's post
    b.tube_path(_T([(px - 0.34, py + 0.11, 0.72), (px + 0.34, py + 0.11, 0.66)]), t(0.022), "wood", sides=6 if b.detail else 4,
                stage=0.93, tint=0.5)  # the rocking beam
    for s in (-1, 1):
        b.tube_path(_T([(px + s * 0.24, py, 0.66), (px + s * 0.24, py + 0.11, 0.69 - s * 0.02)]), t(0.008), "bronze", sides=4,
                    stage=0.94)
    nozzle = (px + 0.1, py, 0.98)
    b.tube_path(_T([(px, py, 0.46), (px, py, 0.9), (px + 0.04, py, 0.95), nozzle]), t(0.014), "bronze", sides=6 if b.detail else 4,
                stage=0.93)
    tx, ty, tr, rim = 5.5, 5.5, 0.34, 0.36  # the tub the jet falls into
    sides = 22 if b.detail else 8
    b.lathe(t(tx), t(ty), 0, [(t(tr - 0.03), 0), (t(tr), t(rim)), (t(tr - 0.04), t(rim)), (t(tr - 0.06), t(0.05)), (t(0.0), t(0.05))],
            "wood", sides=sides, stage=0.9, tint=0.5)
    wz = rim - 0.05
    b.lathe(t(tx), t(ty), t(0.05), [(t(tr - 0.06), 0), (t(tr - 0.05), t(wz - 0.055)), (t(0.0), t(wz - 0.055))], "water",
            sides=sides, stage=0.95)
    if b.detail:
        for hz in (0.06, 0.26):
            rr = tr - 0.03 + 0.03 * hz / rim
            b.lathe(t(tx), t(ty), t(hz), [(t(rr + 0.008), 0), (t(rr + 0.01), t(0.03)), (t(0.0), t(0.03))], "iron", sides=22, stage=0.91)
        F.aimed(b, nozzle, (1.0, 0.0, 0.6), (tx - 0.05, ty, wz), 0.014, n=10, sides=6, into=None)
        b.spray((t(tx - 0.05), t(ty), t(wz + 0.004)), random.Random(b.name + " jet"), n=14, size=0.01)
    LA._round_sheet(b, tx, ty, tr - 0.05, wz - 0.004, ((tx, ty), 1, 0.05, math.pi), sides)


def automaton(b, rng):
    """Hero's little temple of automata on a marble pedestal: an oak shrine with two columns and a gable, its two
    doors standing open, an orichalc figure inside; a small bronze altar before it on the ground."""
    import bo_sculpt as K
    b.prop("automaton", t(4.3), t(5.05), 0, t(5.85), t(5.95), t(1.5))
    sx, sy = 5.1, 5.45
    b.cbox(t(sx - 0.32), t(sy - 0.3), 0, t(0.64), t(0.6), t(0.72), t(0.02), "marble", stage=0.88, tint=0.6)
    UN.waves(b, (sx - 0.26, sy + 0.3), 0.52, "x", (0, 1), 0.5)
    z0 = 0.72
    b.box(t(sx - 0.28), t(sy - 0.24), t(z0), t(0.56), t(0.4), t(0.07), "wood", stage=0.9, tint=0.45)  # its floor
    b.box(t(sx - 0.28), t(sy - 0.24), t(z0 + 0.07), t(0.56), t(0.07), t(0.44), "wood", stage=0.9, tint=0.5)  # its back
    for s in (-1, 1):  # its side walls and its columns
        b.box(t(sx + s * 0.245 - 0.035), t(sy - 0.17), t(z0 + 0.07), t(0.07), t(0.2), t(0.44), "wood", stage=0.9, tint=0.5)
        b.lathe(t(sx + s * 0.22), t(sy + 0.11), t(z0 + 0.07), [(t(0.03), 0), (t(0.025), t(0.42)), (t(0.035), t(0.44)), (t(0.0), t(0.44))],
                "marble", sides=10 if b.detail else 5, stage=0.91, tint=0.6)
    b.box(t(sx - 0.3), t(sy - 0.26), t(z0 + 0.51), t(0.6), t(0.44), t(0.07), "wood", stage=0.92, tint=0.45)  # the beam over it
    zg = z0 + 0.58
    for s in (-1, 1):  # the gable roof: two boards of turquoise-painted oak meeting at the ridge
        c = (sx + s * 0.16, sy - 0.04, zg + 0.1)
        b.obox((t(c[0]), t(c[1]), t(c[2])), (t(s * 0.16), 0.0, t(-0.08)), (0.0, t(0.24), 0.0), (t(s * 0.012), 0.0, t(0.024)),
               "painted_wood_blue", stage=0.93, tint=0.5)
    if b.detail:
        RF.shell_fan(b, sx, sy + 0.2, zg + 0.02, 0.1, normal=(0, 1), stage=0.94, ribs=7)
        for s in (-1, 1):  # the open doors, swung out
            c = (sx + s * 0.27, sy + 0.24, z0 + 0.3)
            b.obox((t(c[0]), t(c[1]), t(c[2])), (t(s * 0.03), t(0.08), 0.0), (t(0.008), t(-s * 0.003), 0.0), (0.0, 0.0, t(0.2)),
                   "wood", stage=0.94, tint=0.6)
    K.blob(b, (sx, sy + 0.02, z0 + 0.2), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.05 + 0.012 * w, "orichalc",
           rings=8 if b.detail else 4, segs=10 if b.detail else 6, stage=0.95, tint=0.6)
    K.blob(b, (sx, sy + 0.02, z0 + 0.33), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.032, "orichalc",
           rings=6 if b.detail else 4, segs=8 if b.detail else 5, stage=0.95, tint=0.65)
    ax, ay = 5.62, 5.7  # the altar, by the pedestal's south-east corner
    b.lathe(t(ax), t(ay), 0, [(t(0.18), 0), (t(0.18), t(0.06)), (t(0.12), t(0.1)), (t(0.12), t(0.42)), (t(0.17), t(0.46)),
                              (t(0.17), t(0.5)), (t(0.0), t(0.5))], "bronze", sides=14 if b.detail else 6, stage=0.92, tint=0.5)


def _wheel_y(b, cx, wy, cz, r):
    """A cart wheel standing in the plane y = wy: a felloe, eight spokes, a hub."""
    pts = [(cx + (r - 0.03) * math.cos(2 * math.pi * i / 32), wy, cz + (r - 0.03) * math.sin(2 * math.pi * i / 32)) for i in range(33)]
    b.tube_path(_T(pts), t(0.035), "wood", sides=6 if b.detail else 4, stage=0.92, tint=0.4, caps=False)
    for k in range(8 if b.detail else 4):
        a = 2 * math.pi * k / (8 if b.detail else 4)
        b.tube_path(_T([(cx + 0.05 * math.cos(a), wy, cz + 0.05 * math.sin(a)), (cx + (r - 0.05) * math.cos(a), wy,
                                                                                 cz + (r - 0.05) * math.sin(a))]),
                    t(0.014), "wood", sides=5 if b.detail else 4, stage=0.92, tint=0.5)
    b.tube_path(_T([(cx, wy - 0.06, cz), (cx, wy + 0.06, cz)]), t(0.06), "dark_wood", sides=10 if b.detail else 5, stage=0.92)


def hodometer(b, rng):
    """The hodometer: a two-wheeled cart, its box of oak carrying a bronze toothed wheel lying flat on top (turned
    a tooth each mile by a peg on the axle) and a bronze bowl of pebbles that drop one by one into a jar; its shafts
    resting on the ground."""
    b.prop("hodometer", t(4.0), t(5.05), 0, t(5.95), t(5.95), t(0.98))
    cx, cy, r = 5.05, 5.5, 0.36
    for wy in (cy - 0.36, cy + 0.36):
        _wheel_y(b, cx, wy, r + 0.005, r)
    b.tube_path(_T([(cx, cy - 0.42, r + 0.005), (cx, cy + 0.42, r + 0.005)]), t(0.03), "wood", sides=6 if b.detail else 4, stage=0.9)
    b.box(t(cx - 0.4), t(cy - 0.26), t(r + 0.03), t(0.8), t(0.52), t(0.26), "wood", stage=0.91, tint=0.5)  # the box
    for s in (-1, 1):  # the shafts, down to the ground in the west
        b.tube_path(_T([(cx - 0.38, cy + s * 0.2, r + 0.08), (4.08, cy + s * 0.22, 0.03)]), t(0.025), "wood",
                    sides=6 if b.detail else 4, stage=0.9, tint=0.45)
    zt = r + 0.29
    gx, gy, gr, n = cx + 0.12, cy, 0.18, 20
    b.lathe(t(gx), t(gy), t(zt), [(t(0.03), 0), (t(0.03), t(0.06)), (t(0.0), t(0.06))], "bronze", sides=8, stage=0.93)
    b.lathe(t(gx), t(gy), t(zt + 0.06), [(t(gr - 0.015), 0), (t(gr - 0.015), t(0.025)), (t(0.0), t(0.025))], "bronze",
            sides=24 if b.detail else 8, stage=0.94, tint=0.55)
    if b.detail:
        for k in range(n):
            a = 2 * math.pi * k / n
            b.obox((t(gx + math.cos(a) * gr), t(gy + math.sin(a) * gr), t(zt + 0.0725)),
                   (t(math.cos(a) * 0.015), t(math.sin(a) * 0.015), 0.0), (t(-math.sin(a) * 0.014), t(math.cos(a) * 0.014), 0.0),
                   (0.0, 0.0, t(0.0125)), "bronze", stage=0.95, tint=0.5)
    bx, by = cx - 0.24, cy  # the bowl of pebbles
    b.lathe(t(bx), t(by), t(zt), [(t(0.04), 0), (t(0.1), t(0.06)), (t(0.11), t(0.08)), (t(0.0), t(0.02))], "bronze",
            sides=14 if b.detail else 6, stage=0.94, tint=0.5)
    if b.detail:
        g = random.Random(b.name + " pebbles")
        for k in range(9):
            a, rr = g.uniform(0, 6.3), g.uniform(0.0, 0.07)
            b.lathe(t(bx + rr * math.cos(a)), t(by + rr * math.sin(a)), t(zt + 0.04), [(t(0.016), 0), (t(0.016), t(0.02)), (t(0.0), t(0.024))],
                    "marble", sides=6, stage=0.95, tint=g.uniform(0.4, 0.8))


def build(b, rng, story_name, room):
    hall(b, rng, room)
    TL.tool_rack(b, 1.15, HY + 0.06, 0.0, "x", 1, "builder", width=0.5)
    shed(b, rng)
    bench(b, rng)
    court(b, rng)
    crane(b, rng)
    green(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 25)
    b.scaffold(height=t(4.0))
    if not b.detail:
        return
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("crane",)
