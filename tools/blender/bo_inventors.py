"""The inventors' workshop (Inventors' Workshop; P:11, docs/gameplay/15-atlantyda.md; docs/STYL-BUDOWLI.md ch. 64).

Mechanics unchanged (data/buildings.json, data/building_stats.json): an Atlantean building, 3x3 by a road, 12
workers, a risk of fire (B 8 to O 20), no risk of falling down, no appeal; it trains inventors, who walk to a
laboratory joined to it by road. Pattern (S-008, eZeus, analysis only): one image of the building and a work
overlay; the owner (2026-12-04): "przerobić warsztat wynalazców na coś bardziej szalonego - ten budynek w
oryginalnej grze był zakręcony". Our own (common knowledge, no shapes taken): Hero's wind wheel (the anemourion that
worked an organ), Daedalus' wings, Archytas' flying dove, gear trains of the Alexandrian engineers: one wind wheel
driving everything at once, as an inventor's folly. Atlantis (ch. 6): marble, sea turquoise tiles, orichalc, waves.

The workshop (6 x 6 m, x east, y south, the camera from the south-east): a hall of marble ashlar along the north
under turquoise tiles; in the north-east corner a narrow tower with a wind wheel of six linen sails on its south face.
The wheel turns a crown gear, the crown gear a shaft running down the tower, the shaft a line shaft running south
over trestles to a scotch yoke under a pair of linen wings on a cradle: the wings flap. From an arm on the tower a
bronze wire runs to a mast in the south-west; a bronze dove flies along it and back. West of the court an open shed
with the apprentices' bench; the story in the south-east corner, a cypress in the south-west.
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
HALL = (0.3, 0.3, 3.8, 1.9)
THICK = 0.34
WALL_H = 2.8
TOP = BASE + WALL_H
RISE = 0.6
OVER = 0.32
DOOR_W, DOOR_H = 1.0, 2.0
DOOR_X = 2.5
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
# The tower: flat-topped, a terrace with a parapet; on its south edge the head of the wind wheel, the wheel facing
# the camera (its axle pointing south-east), a shaft from the head down the tower's south face.
TOWER = (4.7, 0.35, 1.2, 1.2)
TOWER_H = 4.4
TERRACE = BASE + TOWER_H + 0.15  # the top of its roof slab
AX = 5.15  # the x of the drive: head, shaft, line shaft, wings
HEAD = (5.15, 1.7, 6.1)  # the head on the terrace's south edge (x, y, z of the axle)
AXLE = 0.26  # from the head to the hub along the axle
WHEEL_R = 0.9
SHAFT_Y = 1.75
SHAFT_Z = (0.95, 5.95)
LINE_Z = 0.8
LINE_Y = (1.9, 3.63)
CRANK = 0.09
# The hall's wall gears (axis along y, on its front between the window and the door).
GEAR_BIG = (1.95, 1.95, 0.42, 18)  # x, z, r, teeth
GEAR_SMALL = (1.95, 2.6, 0.21, 9)
# The wings: two cradles of posts (x AX -+ 0.15) at y 3.45 and 3.75, hinges at z 1.6, the push rod between them.
HINGE_Z = 1.6
HINGES = (3.45, 3.75)
STUB = 0.15
SPAN = 0.85
RIG_Y = (3.3, 3.9)  # the cradle's box
# The dove's wire: from the tower's arm to a mast.
WIRE_A = (4.62, 1.9, 3.75)
WIRE_B = (2.35, 5.55, 2.45)
DOVE_U = (0.2, 0.72)
PERIOD = 8.0
PUMP = (4.55, 5.5)
BEAM_Z = 0.69
PISTON = 0.035
SHRINE = (5.1, 5.45, 0.72)
ALTAR = (5.62, 5.7, 0.5)
CART = (5.05, 5.5, 0.36)  # x, y of the axle, wheel radius
ROLL = 0.28
PEBBLE = (4.81, 5.5, 0.69, 5.7, 0.68)  # x, y and z in the bowl; y and z of the jar's floor
STORIES = {"pump": "pompa: tłocznia Ktesibiosa, dwa brązowe cylindry, wahacz i dysza, strumień wody do kadzi",
           "automaton": "automat: świątynka z otwartymi drzwiami na marmurowym postumencie, figurka z orichalku, ołtarzyk",
           "hodometer": "drogomierz: dwukołowy wózek z kołem zębatym na skrzyni i misą kamyków liczących mile"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def hall(b, rng, room):
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="marble", block=(0.5, 0.28),
         doors=[("s", DOOR_X - x, DOOR_W, DOOR_H)],
         windows=[("s", 0.6, 0.4, 1.0, 0.8), ("w", "mid", 0.4, 1.2, 0.6)], wreath=True, ornate=True)
    dx0, dx1 = DOOR_X, DOOR_X + DOOR_W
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


def tower(b, rng, room):
    """The wind tower: marble ashlar on its own footing, narrow windows, a flat roof: a marble slab, a parapet with a
    gap on the south edge for the wind wheel's head; an orichalc shell and waves on its east face."""
    x, y, w, d = TOWER
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, TOWER_H, thick=0.3, part="marble", block=(0.5, 0.28), doors=[],
         windows=[("s", 0.3, 0.25, 2.2, 0.55), ("e", "mid", 0.35, 0.9, 0.7), ("e", "mid", 0.35, 2.7, 0.6)],
         wreath=False, ornate=True)
    top = BASE + TOWER_H
    x0, x1, y0, y1 = x - 0.05, x + w + 0.05, y - 0.03, y + d + 0.03
    b.solid("tower roof", t(x0), t(y0), t(top), t(x1), t(y1), t(TERRACE), block="tower")
    b.cbox(t(x0), t(y0), t(top), t(x1 - x0), t(y1 - y0), t(TERRACE - top), t(0.012), "marble", stage=0.8, tint=0.6)
    ph = 0.26
    runs = [(x0, y0, x1, y0 + 0.12), (x0, y0 + 0.12, x0 + 0.12, y1), (x1 - 0.12, y0 + 0.12, x1, y1),
            (x0 + 0.12, y1 - 0.12, AX - 0.17, y1), (AX + 0.17, y1 - 0.12, x1 - 0.12, y1)]
    for a0, b0, a1, b1 in runs:
        b.solid("parapet", t(a0), t(b0), t(TERRACE), t(a1), t(b1), t(TERRACE + ph), block="tower")
        b.cbox(t(a0), t(b0), t(TERRACE), t(a1 - a0), t(b1 - b0), t(ph), t(0.01), "marble", stage=0.82, tint=0.55)
    RF.shell_fan(b, x + w, y + d / 2, top - 0.5, 0.26, normal=(1, 0), stage=0.88, ribs=9 if b.detail else 5)
    UN.waves(b, (x + w, y + 0.15), d - 0.3, "y", (1, 0), top - 0.85)


def _y_disc(b, x, y0, y1, z, r, part, sides, stage, tint=0.5):
    """A disc or a short drum with its axis along y."""
    b.tube_path(_T([(x, y0, z), (x, y1, z)]), t(r), part, sides=sides, stage=stage, tint=tint)


def _teeth_y(b, x, y, z, r, n, width, tooth=0.04):
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        b.obox((t(x + c * r), t(y), t(z + s * r)), (t(c * tooth / 2), 0.0, t(s * tooth / 2)),
               (0.0, t(width / 2), 0.0), (t(-s * 0.016), 0.0, t(c * 0.016)), "bronze", stage=0.93, tint=0.5)


def _teeth_z(b, x, y, z, r, n, height, tooth=0.04):
    for k in range(n):
        a = 2 * math.pi * k / n
        c, s = math.cos(a), math.sin(a)
        b.obox((t(x + c * r), t(y + s * r), t(z + height / 2)), (t(c * tooth / 2), t(s * tooth / 2), 0.0),
               (t(-s * 0.016), t(c * 0.016), 0.0), (0.0, 0.0, t(height / 2)), "bronze", stage=0.93, tint=0.5)


def _hub():
    h = (math.sqrt(0.5), math.sqrt(0.5), 0.0)  # the axle, pointing south-east at the camera
    return tuple(HEAD[k] + AXLE * h[k] for k in range(3)), h


@makes("cloth")
def wind_works(b, rng):
    """Hero's wind wheel and the drive: on the terrace's south edge a bronze head on two oak legs; from it an oak
    axle pointing south-east with a bronze crown gear and a bronze hub, eight oak spars with sails of white and sky
    blue linen and a rim (group 1); a bronze shaft from the head down the tower's south face in bronze straps, a gear
    at its foot (group 2); a line shaft south over two trestles, its gear under the foot gear and a crank disc at its
    end (group 3)."""
    det = b.detail
    hub, h = _hub()
    e1 = (h[1], -h[0], 0.0)
    ext = WHEEL_R * abs(e1[0]) + 0.03
    b.prop("wind wheel", t(hub[0] - ext), t(min(hub[1] - WHEEL_R * abs(e1[1]), HEAD[1] - 0.1) - 0.03), t(hub[2] - WHEEL_R - 0.03),
           t(hub[0] + ext), t(hub[1] + WHEEL_R * abs(e1[1]) + 0.05), t(hub[2] + WHEEL_R + 0.03))
    zlow = hub[2] - WHEEL_R - 0.03
    b.prop("wheel head", t(AX - 0.17), t(1.4), t(TERRACE), t(AX + 0.17), t(1.95), t(zlow))
    hx, hy, hz = HEAD
    for lx in (hx - 0.1, hx + 0.1):  # the head's legs
        b.tube_path(_T([(lx, 1.45, TERRACE), (lx, hy - 0.05, hz - 0.15)]), t(0.03), "wood", sides=6 if det else 4, stage=0.86, tint=0.45)
    b.cbox(t(hx - 0.12), t(hy - 0.1), t(hz - 0.15), t(0.24), t(0.2), t(0.3), t(0.01), "bronze", stage=0.88, tint=0.5)
    b.loop = 1 if det else None

    def at(r, a, off=0.0):
        c, s_ = math.cos(a), math.sin(a)
        return (hub[0] + r * c * e1[0] + off * h[0], hub[1] + r * c * e1[1] + off * h[1], hub[2] + r * s_)
    b.tube_path(_T([(hx + 0.08 * h[0], hy + 0.08 * h[1], hz), (hub[0] + 0.06 * h[0], hub[1] + 0.06 * h[1], hub[2])]), t(0.04),
                "wood", sides=10 if det else 6, stage=0.9, tint=0.45)
    c0 = (hx + 0.16 * h[0], hy + 0.16 * h[1], hz)
    b.tube_path(_T([(c0[0] - 0.02 * h[0], c0[1] - 0.02 * h[1], hz), (c0[0] + 0.02 * h[0], c0[1] + 0.02 * h[1], hz)]), t(0.16),
                "bronze", sides=18 if det else 8, stage=0.91)  # the crown gear
    b.tube_path(_T([(hub[0] - 0.04 * h[0], hub[1] - 0.04 * h[1], hub[2]), (hub[0] + 0.04 * h[0], hub[1] + 0.04 * h[1], hub[2])]),
                t(0.12), "bronze", sides=14 if det else 6, stage=0.92, tint=0.55)
    n = 8
    for k in range(n):
        a = 2 * math.pi * k / n + 0.15
        b.tube_path(_T([at(0.1, a), at(WHEEL_R, a)]), t(0.02), "wood", sides=6 if det else 4, stage=0.92, tint=0.5)
        r0, r1, wd = 0.2, WHEEL_R - 0.05, 0.26
        mid = (r0 + r1) / 2
        d = (math.cos(a) * e1[0], math.cos(a) * e1[1], math.sin(a))
        q = (-math.sin(a) * e1[0], -math.sin(a) * e1[1], math.cos(a))
        cc = at(mid, a, 0.02)
        cc = tuple(cc[i] + q[i] * wd / 2 for i in range(3))
        b.obox(tuple(t(v) for v in cc), tuple(t(d[i] * (r1 - r0) / 2) for i in range(3)),
               tuple(t(q[i] * wd / 2 + h[i] * 0.04) for i in range(3)), tuple(t(h[i] * 0.002) for i in range(3)),
               "linen" if k % 2 == 0 else "sky_cloth", stage=0.95, tint=0.5)
    if det:
        ring = [at(WHEEL_R - 0.01, 2 * math.pi * i / 40) for i in range(41)]
        b.tube_path(_T(ring), t(0.014), "wood", sides=5, stage=0.93, tint=0.4, caps=False)
    b.loop = 2 if det else None
    b.tube_path(_T([(AX, SHAFT_Y, SHAFT_Z[0]), (AX, SHAFT_Y, SHAFT_Z[1])]), t(0.025), "bronze", sides=8 if det else 4,
                stage=0.9, tint=0.5)
    b.lathe(t(AX), t(SHAFT_Y), t(SHAFT_Z[0]), [(t(0.12), 0), (t(0.12), t(0.03)), (t(0.0), t(0.03))], "bronze",
            sides=16 if det else 6, stage=0.92)
    if det:
        _teeth_z(b, AX, SHAFT_Y, SHAFT_Z[0], 0.12, 14, 0.03)
    b.loop = None
    for zz in (1.7, 2.7, 3.7, 4.5):  # the straps holding the shaft to the wall
        b.box(t(AX - 0.02), t(TOWER[1] + TOWER[3]), t(zz), t(0.04), t(SHAFT_Y - 0.03 - TOWER[1] - TOWER[3]), t(0.03), "bronze",
              stage=0.9, tint=0.4)
        if det:
            b.lathe(t(AX), t(SHAFT_Y), t(zz), [(t(0.045), 0), (t(0.045), t(0.03)), (t(0.03), t(0.03)), (t(0.03), 0)], "bronze",
                    sides=10, stage=0.9, tint=0.4)
    b.prop("tower drive", t(AX - 0.15), t(TOWER[1] + TOWER[3] + 0.03), t(SHAFT_Z[0] - 0.01), t(AX + 0.15), t(LINE_Y[0]), t(TERRACE))
    b.prop("line shaft", t(AX - 0.16), t(LINE_Y[0]), t(PAVE), t(AX + 0.16), t(RIG_Y[0]), t(LINE_Z + 0.16))
    for ty in (2.35, 3.0):  # oak trestles on the paving
        for s in (-1, 1):
            b.tube_path(_T([(AX + s * 0.14, ty, PAVE), (AX + s * 0.02, ty, LINE_Z - 0.03)]), t(0.022), "wood",
                        sides=6 if det else 4, stage=0.85, tint=0.45)
        b.box(t(AX - 0.06), t(ty - 0.04), t(LINE_Z - 0.06), t(0.12), t(0.08), t(0.03), "wood", stage=0.86, tint=0.4)
    b.loop = 3 if det else None
    b.tube_path(_T([(AX, LINE_Y[0], LINE_Z), (AX, LINE_Y[1] - 0.03, LINE_Z)]), t(0.025), "bronze", sides=8 if det else 4,
                stage=0.9, tint=0.55)
    _y_disc(b, AX, LINE_Y[0], LINE_Y[0] + 0.03, LINE_Z, 0.12, "bronze", 16 if det else 6, 0.92)
    _y_disc(b, AX, LINE_Y[1] - 0.06, LINE_Y[1] - 0.03, LINE_Z, 0.12, "bronze", 14 if det else 6, 0.92, 0.45)  # the crank
    b.tube_path(_T([(AX + CRANK, LINE_Y[1] - 0.06, LINE_Z), (AX + CRANK, LINE_Y[1] + 0.01, LINE_Z)]), t(0.012), "iron",
                sides=6 if det else 4, stage=0.93)  # its pin
    if det:
        _teeth_y(b, AX, LINE_Y[0] + 0.015, LINE_Z, 0.12, 12, 0.03)
    b.loop = None


def wall_gears(b, rng):
    """Two bronze gears on the hall's front between the window and the door, on iron pins: the big one turns once,
    the small one twice the other way (groups 8, 9): the workshop's clockwork shown off to the street."""
    det = b.detail
    y0 = HY + 0.03
    gx, gz, gr, gn = GEAR_BIG
    sx, sz, sr, sn = GEAR_SMALL
    b.prop("wall gears", t(gx - gr - 0.04), t(y0), t(gz - gr - 0.04), t(gx + gr + 0.04), t(y0 + 0.1), t(sz + sr + 0.04))
    for (cx, cz, r, n), grp in ((GEAR_BIG, 8), (GEAR_SMALL, 9)):
        b.tube_path(_T([(cx, y0, cz), (cx, y0 + 0.09, cz)]), t(0.025), "iron", sides=8 if det else 4, stage=0.9)
        b.loop = grp if det else None
        _y_disc(b, cx, y0 + 0.03, y0 + 0.06, cz, r - 0.02, "bronze", 24 if det else 8, 0.92, 0.5 if grp == 8 else 0.6)
        if det:
            _teeth_y(b, cx, y0 + 0.045, cz, r - 0.01, n, 0.03)
            for k in range(4 if grp == 8 else 3):  # spokes cut in its web: dark bars
                a = 2 * math.pi * k / (4 if grp == 8 else 3) + 0.3
                b.tube_path(_T([(cx + 0.06 * math.cos(a), y0 + 0.065, cz + 0.06 * math.sin(a)),
                                (cx + (r - 0.07) * math.cos(a), y0 + 0.065, cz + (r - 0.07) * math.sin(a))]), t(0.012), "bronze",
                            sides=4, stage=0.93, tint=0.3)
        b.loop = None


@makes("cloth")
def wings(b, rng):
    """Daedalus' wings tried on a cradle: two pairs of oak posts on sills, a bronze hinge pin across each pair; on
    each pin a wing: an oak spar along its leading edge and linen feathers fanned back from it, short and straight at
    the root, long and swept out at the tip, every other one with an oak quill; its stub reaches the push rod between
    the pairs. The crank's pin runs in a bronze yoke on the rod's foot: the rod rises and falls (group 4) and the
    wings flap (groups 5, 6)."""
    det = b.detail
    b.prop("wing rig", t(AX - 0.2), t(RIG_Y[0]), t(PAVE), t(AX + 0.2), t(RIG_Y[1]), t(HINGE_Z + 0.06))
    for sx in (AX - 0.15, AX + 0.15):
        b.box(t(sx - 0.035), t(HINGES[0] - 0.12), t(PAVE), t(0.07), t(HINGES[1] - HINGES[0] + 0.24), t(0.07), "wood", stage=0.82,
              tint=0.4)
        for hy in HINGES:
            b.box(t(sx - 0.03), t(hy - 0.03), t(PAVE + 0.07), t(0.06), t(0.06), t(HINGE_Z - 0.03 - PAVE - 0.07), "wood",
                  stage=0.84, tint=0.5)
    for hy in HINGES:
        b.tube_path(_T([(AX - 0.18, hy, HINGE_Z), (AX + 0.18, hy, HINGE_Z)]), t(0.015), "bronze", sides=6 if det else 4, stage=0.88)
        if det:  # a brace
            b.tube_path(_T([(AX - 0.15, hy, PAVE + 0.1), (AX + 0.15, hy, HINGE_Z - 0.3)]), t(0.012), "wood", sides=4, stage=0.84)
    b.loop = 4 if det else None
    ym = (HINGES[0] + HINGES[1]) / 2
    b.box(t(AX - 0.15), t(LINE_Y[1] + 0.012), t(LINE_Z - 0.04), t(0.3), t(0.02), t(0.012), "bronze", stage=0.9)  # the yoke
    b.box(t(AX - 0.15), t(LINE_Y[1] + 0.012), t(LINE_Z + 0.028), t(0.3), t(0.02), t(0.012), "bronze", stage=0.9)
    for s in (-1, 1):
        b.box(t(AX + s * 0.15 - 0.006), t(LINE_Y[1] + 0.012), t(LINE_Z - 0.04), t(0.012), t(0.02), t(0.08), "bronze", stage=0.9)
    b.tube_path(_T([(AX, ym, LINE_Z + 0.04), (AX, ym, HINGE_Z + 0.02)]), t(0.016), "bronze", sides=6 if det else 4, stage=0.9)
    b.loop = None
    lead = AX + 0.14
    zf = HINGE_Z + 0.01
    for side, hy in ((-1, HINGES[0]), (1, HINGES[1])):  # -1 the north wing (its tip at smaller y)
        b.loop = (5 if side < 0 else 6) if det else None
        tip = hy + side * SPAN
        root = hy - side * STUB
        b.tube_path(_T([(lead, root, HINGE_Z), (lead, tip, HINGE_Z + 0.02)]), t(0.02), "wood", sides=6 if det else 4, stage=0.94,
                    tint=0.45)
        b.tube_path(_T([(lead, root, HINGE_Z), (lead - 0.3, hy + side * 0.1, HINGE_Z)]), t(0.014), "wood", sides=5 if det else 4,
                    stage=0.94, tint=0.45)  # the root brace
        cov = 0.7 * SPAN  # the coverts: one sheet of linen along the spar's inner part
        b.obox((t(lead - 0.15), t(hy + side * (0.06 + cov / 2)), t(zf - 0.003)), (t(0.13), 0.0, 0.0), (0.0, t(cov / 2), 0.0),
               (0.0, 0.0, t(0.002)), "linen", stage=0.955, tint=0.7)
        lo, hi = [9.0, 9.0], [-9.0, -9.0]
        n = 11 if det else 5
        for k in range(n):
            f = 0.12 + 0.88 * k / (n - 1)
            th = math.radians(8 + 40 * f ** 1.5)
            ln = 0.38 + 0.2 * f
            wd = 0.1 if det else 0.2
            r0 = (lead - 0.02, hy + side * f * SPAN)
            dx, dy = -math.cos(th), side * math.sin(th)
            cx, cy = r0[0] + dx * ln / 2, r0[1] + dy * ln / 2
            z = zf + 0.004 * (k % 2)
            b.obox((t(cx), t(cy), t(z)), (t(dx * ln / 2), t(dy * ln / 2), 0.0), (t(-dy * wd / 2), t(dx * wd / 2), 0.0),
                   (0.0, 0.0, t(0.002)), "linen", stage=0.96, tint=0.55 + 0.08 * (k % 2))
            for px, py in ((r0[0], r0[1]), (r0[0] + dx * ln, r0[1] + dy * ln)):
                for i, v in enumerate((px, py)):
                    lo[i], hi[i] = min(lo[i], v), max(hi[i], v)
            if det and k % 2 == 0:
                b.tube_path(_T([(r0[0], r0[1], z + 0.006), (r0[0] + dx * ln * 0.9, r0[1] + dy * ln * 0.9, z + 0.006)]), t(0.006),
                            "wood", sides=4, stage=0.96, tint=0.4)
        b.loop = None
        y0, y1 = (min(lo[1], tip) - 0.06, RIG_Y[0]) if side < 0 else (RIG_Y[1], max(hi[1], tip) + 0.06)
        b.prop("north wing" if side < 0 else "south wing", t(lo[0] - 0.06), t(y0), t(HINGE_Z - 0.03), t(lead + 0.03), t(y1),
               t(HINGE_Z + 0.04))


def _wire_at(u):
    return tuple(WIRE_A[k] + (WIRE_B[k] - WIRE_A[k]) * u for k in range(3))


def dove(b, rng):
    """Archytas' dove: a bronze arm from the tower, a bronze wire to an oak mast with a bronze ring; a bronze dove
    hanging from the wire by a ring flies to the mast and back (group 7)."""
    det = b.detail
    ax, ay, az = WIRE_A
    tx = TOWER[0] + 0.12
    b.tube_path(_T([(tx, TOWER[1] + TOWER[3] + 0.01, az), (ax, ay - 0.15, az), (ax, ay, az)]), t(0.02), "bronze",
                sides=6 if det else 4, stage=0.88)
    bx, by, bz = WIRE_B
    b.prop("dove mast", t(bx - 0.08), t(by - 0.08), 0, t(bx + 0.08), t(by + 0.08), t(bz + 0.1))
    b.tube_path(_T([(bx, by, 0.0), (bx, by, bz + 0.06)]), t(0.04), "wood", sides=8 if det else 5, stage=0.8, tint=0.45)
    b.lathe(t(bx), t(by), t(bz + 0.04), [(t(0.05), 0), (t(0.05), t(0.04)), (t(0.0), t(0.05))], "bronze", sides=8, stage=0.85)
    b.tube_path(_T([WIRE_A, WIRE_B]), t(0.008), "bronze", sides=4, stage=0.9)
    d = [WIRE_B[k] - WIRE_A[k] for k in range(3)]
    hl = math.hypot(d[0], d[1])
    fx, fy = d[0] / hl, d[1] / hl  # its heading on the ground
    px, py = -fy, fx
    fx, fy, px, py = -fx, -fy, -px, -py  # at rest by the mast, facing the tower
    c = _wire_at(DOVE_U[1])
    b.prop("dove", t(bx + 0.08), t(c[1] - 0.25), t(c[2] - 0.4), t(c[0] + 0.4), t(by + 0.08), t(c[2] + 0.06))
    b.loop = 7 if det else None
    cz = c[2] - 0.17
    if det:
        LA._x_ring(b, c[0], c[1], c[2], 0.02, 0.004, "bronze", 8, 0.95)
    b.tube_path(_T([(c[0], c[1], c[2] - 0.02), (c[0], c[1], cz + 0.055)]), t(0.004), "bronze", sides=4, stage=0.95)
    _dove_body(b, (c[0], c[1], cz), (fx, fy), (px, py))
    for s in (-1, 1):  # its wings (groups 10, 11): beating while it flies
        b.loop = (10 if s < 0 else 11) if det else None
        _dove_wing(b, (c[0], c[1], cz), (fx, fy), (px, py), s)
    b.loop = None


def _dove_at(bc, f, p, fw, sd, up):
    return (bc[0] + f[0] * fw + p[0] * sd, bc[1] + f[1] * fw + p[1] * sd, bc[2] + up)


DOVE_SHOULDER = (0.035, 0.045, 0.035)  # forward, out, up from the body's middle


def _dove_body(b, bc, f, p):
    """Archytas' dove in bronze: a plump egg of a body, longer behind, fuller below; a round head raised on the
    breast, a tapering beak, orichalc eyes; a fan of seven tail feathers."""
    import bo_sculpt as K
    from bo_corral import limb
    det = b.detail

    def egg(x, y, z):
        ax = 0.058
        ay = 0.055 if y > 0 else 0.068
        az = 0.12 if z > 0 else 0.17
        return 1.0 / math.sqrt((x / ax) ** 2 + (y / ay) ** 2 + (z / az) ** 2)
    K.blob(b, bc, (p[0], p[1], 0.0), (0.0, 0.0, 1.0), (f[0], f[1], 0.0), egg, "bronze", rings=10 if det else 4,
           segs=12 if det else 5, stage=0.95, tint=0.6)
    hc = _dove_at(bc, f, p, 0.12, 0.0, 0.065)

    def head(x, y, z):
        return 1.0 / math.sqrt((x / 0.04) ** 2 + (y / 0.042) ** 2 + (z / (0.05 if z > 0 else 0.045)) ** 2)
    K.blob(b, hc, (p[0], p[1], 0.0), (0.0, 0.0, 1.0), (f[0], f[1], 0.0), head, "bronze", rings=8 if det else 3,
           segs=10 if det else 4, stage=0.95, tint=0.64)
    if det:
        limb(b, [_dove_at(bc, f, p, 0.165, 0.0, 0.062), _dove_at(bc, f, p, 0.215, 0.0, 0.05)], [0.012, 0.003], "orichalc",
             tint=0.55, fine=True)  # the beak
        for s in (-1, 1):  # the eyes: orichalc beads
            e = _dove_at(bc, f, p, 0.14, s * 0.034, 0.078)
            K.blob(b, e, (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.009, "orichalc", rings=4, segs=6, stage=0.96, tint=0.7)
    n = 7 if det else 3
    for k in range(n):  # the tail
        a = math.radians(-30 + 60 * k / (n - 1))
        d = (-f[0] * math.cos(a) + p[0] * math.sin(a), -f[1] * math.cos(a) + p[1] * math.sin(a))
        r0 = _dove_at(bc, f, p, -0.13, 0.0, 0.01)
        ln, wd = 0.15 - 0.02 * abs(a), 0.034
        cc = (r0[0] + d[0] * ln / 2, r0[1] + d[1] * ln / 2, r0[2] + 0.02 + 0.002 * (k % 2))
        b.obox((t(cc[0]), t(cc[1]), t(cc[2])), (t(d[0] * ln / 2), t(d[1] * ln / 2), t(0.02)), (t(-d[1] * wd / 2), t(d[0] * wd / 2), 0.0),
               (0.0, 0.0, t(0.002)), "bronze", stage=0.96, tint=0.5 + 0.06 * (k % 2))


def _dove_wing(b, bc, f, p, side):
    """A wing of the dove: a tapering bronze leading edge lifting outward, a covert sheet at the root and six
    feathers fanned back, the outer ones long and swept like a pigeon's primaries."""
    from bo_corral import limb
    det = b.detail
    fw0, out0, up0 = DOVE_SHOULDER
    span = 0.27

    def lead(u):
        return _dove_at(bc, f, p, fw0 + 0.02 * u, side * (out0 + span * u), up0 + 0.07 * u)
    limb(b, [lead(0.0), lead(0.5), lead(1.0)], [0.016, 0.01, 0.004], "bronze", tint=0.58, fine=det)
    m = lead(0.25)
    d = (-f[0], -f[1])
    m = lead(0.4)
    b.obox((t(m[0] + d[0] * 0.06), t(m[1] + d[1] * 0.06), t(m[2] - 0.003)), (t(d[0] * 0.06), t(d[1] * 0.06), 0.0),
           (t(side * p[0] * 0.11), t(side * p[1] * 0.11), t(0.028)), (0.0, 0.0, t(0.002)), "bronze", stage=0.96, tint=0.62)
    n = 8 if det else 3
    for k in range(n):
        u = 0.12 + 0.88 * k / (n - 1)
        th = math.radians(4 + 46 * u ** 1.6)
        dd = (-f[0] * math.cos(th) + side * p[0] * math.sin(th), -f[1] * math.cos(th) + side * p[1] * math.sin(th))
        ln, wd = 0.1 + 0.08 * u, 0.062 if det else 0.12
        r0 = lead(u)
        cc = (r0[0] + dd[0] * ln / 2, r0[1] + dd[1] * ln / 2, r0[2] - 0.004 * (k % 2))
        b.obox((t(cc[0]), t(cc[1]), t(cc[2])), (t(dd[0] * ln / 2), t(dd[1] * ln / 2), t(-0.006)),
               (t(-dd[1] * wd / 2), t(dd[0] * wd / 2), 0.0), (0.0, 0.0, t(0.002)), "bronze", stage=0.96, tint=0.52 + 0.06 * (k % 2))


def _ease(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


def pose(time):
    from mathutils import Matrix, Vector
    f = time % PERIOD
    out = {}

    def about(px, py, pz, axis, a):
        p = Vector((t(px), -t(py), t(pz)))
        return Matrix.Translation(p) @ Matrix.Rotation(a, 4, axis) @ Matrix.Translation(-p)
    a1 = 2 * math.pi * f / PERIOD  # the wheel: once round
    hub, h = _hub()
    pv = Vector((t(hub[0]), -t(hub[1]), t(hub[2])))
    out[1] = Matrix.Translation(pv) @ Matrix.Rotation(-a1, 4, Vector((h[0], -h[1], 0.0))) @ Matrix.Translation(-pv)
    out[2] = about(AX, SHAFT_Y, 0.0, "Z", 2.5 * a1)  # the tower shaft
    out[8] = about(GEAR_BIG[0], 0.0, GEAR_BIG[1], "Y", a1)  # the wall gears
    out[9] = about(GEAR_SMALL[0], 0.0, GEAR_SMALL[1], "Y", -2 * a1)
    a3 = 4 * a1  # the line shaft: four times round, four beats of the wings
    out[3] = about(AX, 0.0, LINE_Z, "Y", a3)
    lift = CRANK * math.sin(a3)
    out[4] = Matrix.Translation(Vector((0.0, 0.0, t(lift))))
    phi = math.asin(lift / STUB)
    out[5] = about(0.0, HINGES[0], HINGE_Z, "X", -phi)
    out[6] = about(0.0, HINGES[1], HINGE_Z, "X", phi)
    # The dove: from the mast to the tower in 3.5 s, turns round in 0.5 s, back in 3.5 s, turns again.
    u0, u1 = DOVE_U
    if f < 3.5:
        u, turn = u1 - (u1 - u0) * _ease(f / 3.5), 0.0
    elif f < 4.0:
        u, turn = u0, math.pi * _ease((f - 3.5) / 0.5)
    elif f < 7.5:
        u, turn = u0 + (u1 - u0) * _ease((f - 4.0) / 3.5), math.pi
    else:
        u, turn = u1, math.pi * (1 + _ease((f - 7.5) / 0.5))
    c0, c = _wire_at(u1), _wire_at(u)
    out[7] = (Matrix.Translation(Vector((t(c[0] - c0[0]), -t(c[1] - c0[1]), t(c[2] - c0[2])))) @
              about(c0[0], c0[1], 0.0, "Z", turn))
    fx, fy, px, py = _dove_frame()
    flap = 0.55 * math.sin(2 * math.pi * 1.5 * f)  # 12 beats in the loop
    for side, grp in ((-1, 10), (1, 11)):
        sh = _dove_at((c0[0], c0[1], c0[2] - 0.17), (fx, fy), (px, py), DOVE_SHOULDER[0], side * DOVE_SHOULDER[1], DOVE_SHOULDER[2])
        sv = Vector((t(sh[0]), -t(sh[1]), t(sh[2])))
        out[grp] = out[7] @ Matrix.Translation(sv) @ Matrix.Rotation(-side * flap, 4, Vector((fx, -fy, 0.0))) @ Matrix.Translation(-sv)
    out.update(_story_pose(f, about))
    return out


def _dove_frame():
    d = [WIRE_B[k] - WIRE_A[k] for k in range(3)]
    hl = math.hypot(d[0], d[1])
    fx, fy = -d[0] / hl, -d[1] / hl  # at rest by the mast, facing the tower
    return fx, fy, -fy, fx


def _story_pose(f, about):
    """The stories at work: the pump's beam rocks and its pistons go up and down a stroke a second (groups 12-14);
    the fire on the automaton's altar flares, the doors swing open, the figure turns round, the fire sinks and the
    doors close (groups 15-19); the hodometer rolls east and back, its wheels turning, its gear stepping a tooth
    each way and a pebble dropping from the bowl into the jar at the east end (groups 20-23)."""
    from mathutils import Matrix, Vector
    out = {}
    d = PISTON * math.sin(2 * math.pi * f)  # the right piston's lift
    out[12] = about(PUMP[0], 0.0, BEAM_Z, "Y", -math.atan2(d, 0.24))
    out[13] = Matrix.Translation(Vector((0.0, 0.0, t(-d))))
    out[14] = Matrix.Translation(Vector((0.0, 0.0, t(d))))
    # Automaton: open (rest) 0-3 s with the fire high, closing 3-4, closed 4-7 with the fire low, opening 7-8.
    shut = _ease(f - 3.0) if f < 4.0 else (1.0 if f < 7.0 else 1.0 - _ease(f - 7.0))
    sx, sy, z0 = SHRINE
    for s, grp in ((-1, 18), (1, 19)):
        out[grp] = about(sx + s * 0.245, sy + 0.2, 0.0, "Z", -s * math.radians(100) * shut)
    out[17] = about(sx, sy + 0.02, 0.0, "Z", 2 * math.pi * _ease(f / 3.0) if f < 3.0 else 0.0)
    for k, grp in enumerate((15, 16)):
        fl = 0.85 + 0.15 * math.sin(2 * math.pi * 3 * f + k * 2.1)
        h = (1.0 - 0.8 * shut) * fl
        w = 0.6 + 0.4 * (1.0 - shut)
        p = Vector((t(ALTAR[0]), -t(ALTAR[1]), t(ALTAR[2])))
        out[grp] = Matrix.Translation(p) @ Matrix.Diagonal((w, w, h, 1.0)) @ Matrix.Translation(-p)
    # Hodometer: east 0-3.5 s, the pebble drops 3.5-4.2, back 4.2-7.7, rests.
    if f < 3.5:
        x = ROLL * _ease(f / 3.5)
    elif f < 4.2:
        x = ROLL
    elif f < 7.7:
        x = ROLL * (1.0 - _ease((f - 4.2) / 3.5))
    else:
        x = 0.0
    hc, hy, hr = CART
    mv = Matrix.Translation(Vector((t(x), 0.0, 0.0)))
    out[21] = mv
    out[20] = mv @ about(hc, 0.0, hr + 0.005, "Y", x / hr)
    step = 2 * math.pi / 20
    turned = step * (min(1.0, x / ROLL) if f < 4.2 else 1.0 + (1.0 - x / ROLL))
    out[22] = mv @ about(hc + 0.12, hy, 0.0, "Z", turned)
    px_, py_, pz_, jy_, jz_ = PEBBLE
    zm = jz_ + 0.11  # over the jar's mouth
    if f < 3.5 or f >= 7.95:
        m = Matrix.Identity(4)
    elif f < 4.2:
        u = (f - 3.5) / 0.7
        if u < 0.6:
            v = u / 0.6
            dy, dz = (jy_ - py_) * v, (zm - pz_) * math.sin(math.pi * v / 2)
        else:
            w = (u - 0.6) / 0.4
            dy, dz = jy_ - py_, (zm - pz_) - (zm - jz_) * w * w
        m = Matrix.Translation(Vector((0.0, -t(dy), t(dz))))
    else:  # in the jar: hidden until it is back in the bowl
        q = Vector((t(px_), -t(jy_), t(jz_)))
        m = (Matrix.Translation(q) @ Matrix.Diagonal((0.0, 0.0, 0.0, 1.0)) @ Matrix.Translation(-q) @
             Matrix.Translation(Vector((0.0, -t(jy_ - py_), t(jz_ - pz_)))))
    out[23] = mv @ m
    return out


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


@makes("plant")
def green(b, rng):
    P.cypress(b, rng, 0.55, 5.45, z=0.02, h=2.6)
    for px in (3.6,):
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
        b.tube_path(_T([(cxx, py, 0.15), (px, py, 0.15)]), t(0.02), "bronze", sides=6 if b.detail else 4, stage=0.92)
    b.lathe(t(px), t(py), t(0.07), [(t(0.07), 0), (t(0.07), t(0.3)), (t(0.05), t(0.36)), (t(0.025), t(0.4)), (t(0.0), t(0.4))],
            "bronze", sides=14 if b.detail else 6, stage=0.92, tint=0.6)  # the air chamber
    b.box(t(px - 0.03), t(py + 0.08), t(0.07), t(0.06), t(0.06), t(0.72), "wood", stage=0.9, tint=0.45)  # the beam's post
    b.tube_path(_T([(px, py + 0.06, BEAM_Z), (px, py + 0.16, BEAM_Z)]), t(0.01), "iron", sides=6 if b.detail else 4, stage=0.93)
    b.loop = 12 if b.detail else None
    b.tube_path(_T([(px - 0.34, py + 0.11, BEAM_Z), (px + 0.34, py + 0.11, BEAM_Z)]), t(0.022), "wood", sides=6 if b.detail else 4,
                stage=0.93, tint=0.5)  # the rocking beam
    for s in (-1, 1):  # the piston rods and their links up to the beam
        b.loop = (13 if s < 0 else 14) if b.detail else None
        b.tube_path(_T([(px + s * 0.24, py, 0.48), (px + s * 0.24, py, 0.66)]), t(0.012), "bronze", sides=5 if b.detail else 4,
                    stage=0.93)
        b.tube_path(_T([(px + s * 0.24, py, 0.66), (px + s * 0.24, py + 0.11, BEAM_Z)]), t(0.008), "bronze", sides=4, stage=0.94)
    b.loop = None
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


def _ellipsoid(a, h, d):
    """rfn for K.blob: an ellipsoid of half-width a, half-height h and half-depth d (m)."""
    return lambda x, y, z: 1.0 / math.sqrt((x / a) ** 2 + (y / h) ** 2 + (z / d) ** 2)


def _statuette(b, cx, cy, z, K):
    """The automaton's orichalc figure on its round plinth (axis cx, cy; plinth foot z, m): a robed reveller facing
    south, a wreath on the head, the right hand raising a two-handled cup and the left holding a staff with a cone
    tip. All within 0.12 m of the axis, so it turns inside the shrine."""
    import bo_corral as C
    fine = b.detail
    up, side, fwd = (0, 0, 1), (1, 0, 0), (0, 1, 0)
    kw = dict(stage=0.95)
    b.lathe(t(cx), t(cy), t(z), [(t(0.09), 0), (t(0.09), t(0.012)), (t(0.08), t(0.017)), (t(0.08), t(0.024)),
                                 (t(0.086), t(0.03)), (t(0.0), t(0.03))], "orichalc", sides=18 if fine else 8, tint=0.45, **kw)
    f = z + 0.03  # the plinth's top: the hem stands on it
    b.lathe(t(cx), t(cy), t(f), [(t(0.05), 0), (t(0.047), t(0.02)), (t(0.039), t(0.07)), (t(0.034), t(0.105)),
                                 (t(0.0), t(0.105))], "orichalc", sides=16 if fine else 6, tint=0.55, **kw)
    b.lathe(t(cx), t(cy), t(f + 0.1), [(t(0.034), 0), (t(0.036), t(0.03)), (t(0.042), t(0.06)), (t(0.043), t(0.075)),
                                       (t(0.034), t(0.088)), (t(0.016), t(0.094)), (t(0.0), t(0.095))], "orichalc",
            sides=16 if fine else 6, tint=0.6, smooth=fine, **kw)  # the chest, the shoulders rounding to the neck
    K.blob(b, (cx, cy + 0.003, f + 0.226), side, up, fwd, _ellipsoid(0.021, 0.027, 0.023), "orichalc",
           rings=8 if fine else 4, segs=10 if fine else 5, tint=0.65, **kw)  # the head
    if not fine:
        return
    b.lathe(t(cx), t(cy), t(f + 0.1), [(t(0.0375), 0), (t(0.0375), t(0.012)), (t(0.0), t(0.012))], "orichalc",
            sides=16, tint=0.75, **kw)  # the belt
    for k in range(7):  # the robe's folds, round the front and sides
        a = math.radians(-10 + 33 * k)
        c, s_ = math.cos(a), math.sin(a)
        b.tube_path(_T([(cx + 0.049 * c, cy + 0.049 * s_, f + 0.004), (cx + 0.041 * c, cy + 0.041 * s_, f + 0.055),
                        (cx + 0.035 * c, cy + 0.035 * s_, f + 0.098)]), t(0.0045), "orichalc", sides=5, tint=0.5, **kw)
    C.limb(b, [(cx, cy, f + 0.185), (cx, cy + 0.002, f + 0.208)], [0.012, 0.011], "orichalc", tint=0.6)  # the neck
    K.blob(b, (cx, cy + 0.025, f + 0.222), side, up, fwd, _ellipsoid(0.005, 0.009, 0.006), "orichalc",
           rings=4, segs=6, tint=0.7, **kw)  # the nose
    K.blob(b, (cx, cy - 0.018, f + 0.232), side, up, fwd, _ellipsoid(0.014, 0.013, 0.012), "orichalc",
           rings=5, segs=8, tint=0.55, **kw)  # the hair knotted behind
    ring = [(cx + 0.0215 * math.cos(math.radians(30 * i)), cy + 0.003 + 0.0235 * math.sin(math.radians(30 * i)),
             f + 0.236 - 0.004 * math.sin(math.radians(30 * i))) for i in range(13)]
    b.tube_path(_T(ring), t(0.0038), "orichalc", sides=5, tint=0.85, **kw)  # the wreath, lower over the brow
    for i in range(12):  # its leaves, lying out from the band
        a = math.radians(30 * i + 15)
        lx, ly = cx + 0.024 * math.cos(a), cy + 0.003 + 0.026 * math.sin(a)
        K.blob(b, (lx, ly, f + 0.236 - 0.004 * math.sin(a)), (-math.sin(a), math.cos(a), 0), up, (math.cos(a), math.sin(a), 0),
               _ellipsoid(0.0065, 0.0035, 0.004), "orichalc", rings=3, segs=5, tint=0.9, **kw)
    hand = (cx + 0.082, cy + 0.035, f + 0.255)  # the right arm raised, the cup held up to the sky
    C.limb(b, [(cx + 0.038, cy, f + 0.165), (cx + 0.074, cy + 0.016, f + 0.2), hand], [0.013, 0.011, 0.009],
           "orichalc", tint=0.6)
    hx, hy, hz = hand
    b.lathe(t(hx), t(hy), t(hz + 0.004), [(t(0.011), 0), (t(0.004), t(0.008)), (t(0.004), t(0.014)), (t(0.019), t(0.02)),
                                          (t(0.023), t(0.04)), (t(0.0), t(0.04))], "orichalc", sides=12, tint=0.9, **kw)
    for s in (-1, 1):  # the cup's two tall handles
        b.tube_path(_T([(hx + s * 0.019, hy, hz + 0.024), (hx + s * 0.032, hy, hz + 0.034), (hx + s * 0.03, hy, hz + 0.046),
                        (hx + s * 0.021, hy, hz + 0.04)]), t(0.003), "orichalc", sides=4, tint=0.9, **kw)
    sx_, sy_ = cx - 0.07, cy + 0.03  # the staff, its foot on the plinth, the left hand round it
    C.limb(b, [(cx - 0.038, cy, f + 0.165), (cx - 0.066, cy + 0.012, f + 0.12), (sx_ + 0.006, sy_, f + 0.13)],
           [0.013, 0.011, 0.009], "orichalc", tint=0.6)
    C.limb(b, [(sx_, sy_, f), (sx_, sy_, f + 0.3)], [0.0065, 0.0055], "orichalc", tint=0.7)
    b.lathe(t(sx_), t(sy_), t(f + 0.295), [(t(0.006), 0), (t(0.012), t(0.008)), (t(0.013), t(0.016)), (t(0.009), t(0.028)),
                                            (t(0.0), t(0.038))], "orichalc", sides=10, tint=0.85, smooth=True, **kw)  # the cone tip
    for k in range(4):  # its scales
        b.lathe(t(sx_), t(sy_), t(f + 0.299 + 0.007 * k), [(t(0.0125 - 0.0008 * k * k), 0), (t(0.0135 - 0.0009 * k * k), t(0.003)),
                                                           (t(0.0), t(0.003))], "orichalc", sides=10, tint=0.9, **kw)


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
    for s in (-1, 1):  # the doors on bronze hinges, standing open (groups 18, 19: they close and open again)
        hx, hy = sx + s * 0.245, sy + 0.2
        b.tube_path(_T([(hx, hy, z0 + 0.08), (hx, hy, z0 + 0.48)]), t(0.008), "bronze", sides=4, stage=0.94)
        b.loop = (18 if s < 0 else 19) if b.detail else None
        a = math.radians(-s * 100)
        dx, dy = -s * math.cos(a), -s * math.sin(a)  # the closed door's run (-s, 0) turned open by a
        ln = 0.215
        c = (hx + dx * (ln / 2 + 0.01), hy + dy * (ln / 2 + 0.01), z0 + 0.28)
        b.obox((t(c[0]), t(c[1]), t(c[2])), (t(dx * ln / 2), t(dy * ln / 2), 0.0), (t(-dy * 0.008), t(dx * 0.008), 0.0), (0.0, 0.0, t(0.19)),
               "wood", stage=0.94, tint=0.6)
    b.loop = 17 if b.detail else None  # the figure: it turns round while the doors stand open
    _statuette(b, sx, sy + 0.02, z0 + 0.07, K)
    b.loop = None
    ax, ay = 5.62, 5.7  # the altar, by the pedestal's south-east corner
    b.lathe(t(ax), t(ay), 0, [(t(0.18), 0), (t(0.18), t(0.06)), (t(0.12), t(0.1)), (t(0.12), t(0.42)), (t(0.17), t(0.46)),
                              (t(0.17), t(0.5)), (t(0.0), t(0.5))], "bronze", sides=14 if b.detail else 6, stage=0.92, tint=0.5)
    altar_fire(b, rng)


@makes("fire")
def altar_fire(b, rng):
    """Hero's fire on the altar: embers and tongues of flame (groups 15, 16): high while the doors stand open, low
    while they are shut (the heated air that worked the doors)."""
    import bo_foundry as FO
    ax, ay, az = ALTAR
    b.lathe(t(ax), t(ay), t(az), [(t(0.13), 0), (t(0.1), t(0.02)), (t(0.0), t(0.03))], "embers", sides=12 if b.detail else 6,
            stage=0.95, tint=0.7)
    FO.flames(b, ax, ay, az + 0.02, 0.08, 0.06, (0.14, 0.26), 6, (15, 16), "altar")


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
    cx, cy, r = CART
    b.loop = 20 if b.detail else None  # the wheels and axle roll (group 20), the cart moves (21), the gear steps (22)
    for wy in (cy - 0.36, cy + 0.36):
        _wheel_y(b, cx, wy, r + 0.005, r)
    b.tube_path(_T([(cx, cy - 0.42, r + 0.005), (cx, cy + 0.42, r + 0.005)]), t(0.03), "wood", sides=6 if b.detail else 4, stage=0.9)
    b.loop = 21 if b.detail else None
    b.box(t(cx - 0.4), t(cy - 0.26), t(r + 0.03), t(0.8), t(0.52), t(0.26), "wood", stage=0.91, tint=0.5)  # the box
    for s in (-1, 1):  # the shafts, down to the ground in the west
        b.tube_path(_T([(cx - 0.38, cy + s * 0.2, r + 0.08), (4.08, cy + s * 0.22, 0.03)]), t(0.025), "wood",
                    sides=6 if b.detail else 4, stage=0.9, tint=0.45)
    zt = r + 0.29
    gx, gy, gr, n = cx + 0.12, cy, 0.18, 20
    b.lathe(t(gx), t(gy), t(zt), [(t(0.03), 0), (t(0.03), t(0.06)), (t(0.0), t(0.06))], "bronze", sides=8, stage=0.93)
    jx, jy = PEBBLE[0], PEBBLE[3]  # the jar the pebbles drop into
    b.lathe(t(jx), t(jy), t(zt), [(t(0.035), 0), (t(0.05), t(0.05)), (t(0.03), t(0.09)), (t(0.04), t(0.1)), (t(0.025), t(0.1)),
                                  (t(0.0), t(0.015))], "orange_clay", sides=12 if b.detail else 6, stage=0.94, tint=0.5)
    b.loop = 22 if b.detail else None
    b.lathe(t(gx), t(gy), t(zt + 0.06), [(t(gr - 0.015), 0), (t(gr - 0.015), t(0.025)), (t(0.0), t(0.025))], "bronze",
            sides=24 if b.detail else 8, stage=0.94, tint=0.55)
    if b.detail:
        for k in range(n):
            a = 2 * math.pi * k / n
            b.obox((t(gx + math.cos(a) * gr), t(gy + math.sin(a) * gr), t(zt + 0.0725)),
                   (t(math.cos(a) * 0.015), t(math.sin(a) * 0.015), 0.0), (t(-math.sin(a) * 0.014), t(math.cos(a) * 0.014), 0.0),
                   (0.0, 0.0, t(0.0125)), "bronze", stage=0.95, tint=0.5)
    b.loop = 21 if b.detail else None
    bx, by = cx - 0.24, cy - 0.05  # the bowl of pebbles
    b.lathe(t(bx), t(by), t(zt), [(t(0.04), 0), (t(0.1), t(0.06)), (t(0.11), t(0.08)), (t(0.0), t(0.02))], "bronze",
            sides=14 if b.detail else 6, stage=0.94, tint=0.5)
    if b.detail:
        g = random.Random(b.name + " pebbles")
        for k in range(9):
            a, rr = g.uniform(0, 6.3), g.uniform(0.0, 0.07)
            b.lathe(t(bx + rr * math.cos(a)), t(by + rr * math.sin(a)), t(zt + 0.04), [(t(0.016), 0), (t(0.016), t(0.02)), (t(0.0), t(0.024))],
                    "marble", sides=6, stage=0.95, tint=g.uniform(0.4, 0.8))
        b.loop = 23  # the pebble that drops
        b.lathe(t(PEBBLE[0]), t(PEBBLE[1]), t(PEBBLE[2]), [(t(0.017), 0), (t(0.017), t(0.02)), (t(0.0), t(0.025))], "marble", sides=6,
                stage=0.95, tint=0.85)
    b.loop = None


def build(b, rng, story_name, room):
    hall(b, rng, room)
    tower(b, rng, room)
    TL.tool_rack(b, 1.7, HY + 0.06, 0.0, "x", 1, "builder", width=0.5)
    shed(b, rng)
    bench(b, rng)
    court(b, rng)
    wind_works(b, rng)
    wall_gears(b, rng)
    wings(b, rng)
    dove(b, rng)
    green(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 25)
    b.scaffold(height=t(7.2))
    if not b.detail:
        return
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("force pump", "automaton", "hodometer", "wind wheel", "wheel head", "wall gears", "tower drive", "line shaft", "wing rig", "north wing", "south wing", "dove", "dove mast")
