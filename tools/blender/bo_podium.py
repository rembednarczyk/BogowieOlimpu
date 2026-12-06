"""The podium (Z:85-86; docs/gameplay/09-kultura.md; docs/STYL-BUDOWLI.md ch. 56).

Mechanics unchanged (data/buildings.json, data/building_stats.json): 2x2 by a road, joined by road to a college, 4
workers, no risk of fire, a risk of falling down (from medium difficulty), a good neighbour (appeal +3, -1 a tile,
range 3); a philosopher walks to it from the college and lectures; while he speaks, others leave it for the
houses. Pattern (S-008, eZeus, analysis only): one image and a work overlay. Our own (common knowledge, no shapes
taken): the bema, the stepped stone platform of the Athenian assembly on the Pnyx from which a speaker addressed the
people; the speech timed by an outflow water clock, a terracotta jar with a bronze spout at its foot that emptied
into a basin (the clepsydra found in the Athenian Agora holds about two choes, 6.4 litres, and runs out in about six
minutes); listeners on a stone bench.

The bema (4 x 4 m, x east, y south, the camera from the south-east): three tiers, two of blue-grey stone and a top
of marble slabs, open to the sky (a speaker's platform has no roof, as the Pnyx bema); a parapet at its back with a
painted key and the word ΛΟΓΟΣ; on the top a marble lectern with an open scroll and, east of it, the water clock
(the work loop): the jar on its stand empties through its spout into a basin, the jet falling shorter as the head
over it sinks (Torricelli); when it is empty a terracotta hydria on trunnions beside it tips and fills it again,
and the basin drains through its pipe into a pot in the ground. A listeners' bench in front, west; the story in
front, east.
"""
import math
import random

import bo_detail as D
import bo_palace as P
import bo_sculpt as K
import bo_watch as W
from bo_asset import makes
from bo_detail import t

PERIOD = 8.0
TIERS = ((0.3, 0.2, 3.7, 2.4, 0.0, 0.18, "stone_cool"), (0.55, 0.2, 3.45, 2.12, 0.18, 0.36, "stone_cool"),
         (0.8, 0.2, 3.2, 1.84, 0.36, 0.54, "marble"))  # x0, y0, x1, y1, z0, z1, part
TOP = 0.54
PARAPET = (0.9, 0.2, 3.1, 0.38, 1.22)  # x0, y0, x1, y1, its top (the coping over it); its ends in the piers
PIERS = (0.84, 3.16)  # R-022: a marble pier on each end of the parapet (x0 of the west one, x1 of the east one)
LECTERN = (1.75, 1.3)
G_ACC = 9.81
JAR = (2.75, 0.75)
STAND_Z = 0.94  # the jar's foot
JAR_R = 0.115  # inside
JAR_FLOOR = STAND_Z + 0.03
SPOUT_Z = JAR_FLOOR + 0.02  # the spout's axis: the water under it stays (dead water)
SPOUT_Y = JAR[1] + 0.19  # its mouth
HEAD = 0.155  # the head over the spout when full: 6.4 litres over it, two choes
HOLE_R = 0.00325  # the spout's bore
CD = 0.62  # its discharge coefficient (a short bronze tube) [ZAŁOŻENIE]
BASIN = (2.75, 1.21)
BASIN_R = 0.25  # inside
BASIN_FLOOR = TOP + 0.05
PIVOT = (2.42, JAR[1], 1.34)  # the hydria's trunnions (axis along y)
ARM = 0.22  # from the trunnions to its mouth
TIP = math.radians(115)
DRAIN_POT = (3.86, 1.21)
JETS = 6  # the jet drawn at six heads, each shown for a sixth of the emptying
SHARE = (0.78, 0.84, 0.94)  # the loop: emptying until 0.78, the hydria tips until 0.84, pours until 0.94, rights itself
STORY = (3.28, 3.27)
STORIES = {"olive": "święta oliwka: drzewo oliwne w kamiennym kręgu, jak w gaju Akademii",
           "teacher": "nauczyciel: brązowy posąg brodatego mędrca ze zwojem i wieńcem na marmurowym cokole z napisem ΣΟΦΙΑ",
           "tripod": "trójnóg: brązowy trójnóg ze złoconym kotłem na cokole, nagroda za zwycięstwo w sporze"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def drain_time():
    """The real seconds the full jar takes to run down to its spout: dh/dt = -Cd a sqrt(2 g h) / A."""
    area = math.pi * JAR_R ** 2
    a = CD * math.pi * HOLE_R ** 2
    return area / a * math.sqrt(2 * HEAD / G_ACC)


def head_at(f):
    """The head over the spout at the share f (0-1) of the emptying: h = (sqrt(H) - k t)^2, linear in sqrt(h)."""
    return HEAD * (1.0 - min(max(f, 0.0), 1.0)) ** 2


def basin_level(f):
    """The basin's water at the share f of the emptying: what left the jar spread over the basin."""
    return BASIN_FLOOR + 0.004 + (HEAD - head_at(f)) * (JAR_R / BASIN_R) ** 2


def tiers(b, rng):
    """Three tiers, each of blocks on a bed: the two lower of blue-grey stone, the top of marble slabs."""
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " tiers")
    for k, (x0, y0, x1, y1, z0, z1, part) in enumerate(TIERS):
        b.solid("tier %d" % k, t(x0), t(y0), t(z0), t(x1), t(y1), t(z1), block="bema")
        if not b.detail:
            b.cbox(t(x0), t(y0), t(z0), t(x1 - x0), t(y1 - y0), t(z1 - z0), t(0.02), part, stage=0.1 + 0.15 * k, tint=0.55)
            continue
        nx = max(1, round((x1 - x0) / 0.6))
        ny = max(1, round((y1 - y0) / 0.55))
        for i in range(nx):
            for j in range(ny):
                bx0, bx1 = x0 + (x1 - x0) * i / nx, x0 + (x1 - x0) * (i + 1) / nx
                by0, by1 = y0 + (y1 - y0) * j / ny, y0 + (y1 - y0) * (j + 1) / ny
                b.cbox(t(bx0 + 0.003), t(by0 + 0.003), t(z0), t(bx1 - bx0 - 0.006), t(by1 - by0 - 0.006), t(z1 - z0), t(0.015),
                       part, stage=0.1 + 0.15 * k, tint=g.uniform(0.4, 0.7))


def parapet(b, rng):
    """At the bema's back: a low wall of blue-grey blocks under a marble coping, a painted key along its face and
    the word ΛΟΓΟΣ (speech) in the middle; a laurel in a pot at its west end."""
    x0, y0, x1, y1, ztop = PARAPET
    b.solid("parapet", t(x0), t(y0), t(TOP), t(x1), t(y1), t(ztop + 0.1), block="bema")
    if b.detail:
        g = random.Random(b.name.replace("_lod1", "") + " parapet")
        z = TOP
        for row, h in enumerate((0.24, 0.22, 0.22)):
            off = 0.3 if row % 2 else 0.0
            xs = [x0] + [x0 + off + 0.6 * k for k in range(1, 5) if x0 + off + 0.6 * k < x1 - 0.1] + [x1]
            for a, c in zip(xs, xs[1:]):
                b.cbox(t(a + 0.003), t(y0), t(z), t(c - a - 0.006), t(y1 - y0), t(h), t(0.012), "stone_cool", stage=0.6,
                       tint=g.uniform(0.4, 0.65))
            z += h
    else:
        b.cbox(t(x0), t(y0), t(TOP), t(x1 - x0), t(y1 - y0), t(ztop - TOP), t(0.015), "stone_cool", stage=0.6, tint=0.55)
    b.cbox(t(x0 - 0.03), t(y0 - 0.02), t(ztop), t(x1 - x0 + 0.06), t(y1 - y0 + 0.05), t(0.1), t(0.015), "marble", stage=0.62,
           tint=0.68)
    if b.detail:
        D.meander(b, x0 + 0.06, y1 + 0.005, x1 - x0 - 0.12, ztop - 0.12, along_x=True, outward=1, unit=0.05, part="ochre",
                  stage=0.64)
        W.inscription(b, 1.6, 2.2, y1 + 0.004, ztop - 0.25, ["ΛΟΓΟΣ"], height=0.09, stroke=0.007)
    D.potted_plant(b, 1.05, 0.68, scale=0.5, rng=rng, z=TOP, name="laurel", bloom=None)
    w, h = 0.34, ztop + 0.1 + 0.2 - TOP  # R-022: the parapet ends in two marble piers, a gilt palmette on each
    for k, px in enumerate((PIERS[0], PIERS[1] - w)):
        D.wall_end(b, px, y0 + 0.04, w, y1 - y0 + 0.04, TOP, h, finial="palmette", name="parapet pier %d" % k, part="marble",
                   stage=0.6, tint=0.62)


def lectern(b, rng):
    """A marble lectern on the bema's front: a turned shaft on a base, a sloping board on it (its high edge to the
    listeners), an open scroll on the board."""
    lx, ly = LECTERN
    sides = 16 if b.detail else 8
    b.prop("lectern", t(lx - 0.26), t(ly - 0.2), t(TOP), t(lx + 0.26), t(ly + 0.2), t(1.42))
    b.cbox(t(lx - 0.14), t(ly - 0.12), t(TOP), t(0.28), t(0.24), t(0.06), t(0.01), "marble", stage=0.7, tint=0.6)
    b.lathe(t(lx), t(ly), t(TOP + 0.06), [(t(0.08), 0), (t(0.065), t(0.04)), (t(0.055), t(0.62)), (t(0.08), t(0.68)),
                                         (t(0.0), t(0.68))], "marble", sides=sides, stage=0.72, tint=0.66)
    zb = TOP + 0.74  # the board's middle
    slope = math.radians(22)
    u = (t(0.22), 0.0, 0.0)
    v = (0.0, t(0.15 * math.cos(slope)), t(0.15 * math.sin(slope)))
    w = (0.0, -t(0.02 * math.sin(slope)), t(0.02 * math.cos(slope)))
    b.obox((t(lx), t(ly), t(zb)), u, v, w, "marble", stage=0.74, tint=0.7)
    if not b.detail:
        return
    # The open scroll: the sheet lying on the board, a roll at each end, lines of writing.
    def on(x, s, h=0.0):  # a point on the board: x along it, s up its slope (m from its middle), h over it
        return (x, ly + s * math.cos(slope) - h * math.sin(slope), zb + 0.02 + s * math.sin(slope) + h * math.cos(slope))
    sheet = [on(lx - 0.15, -0.1, 0.002), on(lx + 0.15, -0.1, 0.002), on(lx + 0.15, 0.1, 0.002), on(lx - 0.15, 0.1, 0.002)]
    K.plate(b, sheet, (0.0, -math.sin(slope), math.cos(slope)), 0.003, "papyrus", stage=0.95, tint=0.7)
    for sx in (-0.17, 0.17):
        b.tube_path(_T([on(lx + sx, -0.115, 0.02), on(lx + sx, 0.115, 0.02)]), t(0.022), "papyrus", sides=10, stage=0.95,
                    tint=0.55)
    for col in (-0.13, 0.015):
        for row in range(7):
            ll = 0.11 - (0.04 if row == 6 else 0.0)
            b.tube_path(_T([on(lx + col, 0.075 - row * 0.024, 0.006), on(lx + col + ll, 0.075 - row * 0.024, 0.006)]),
                        t(0.0025), "black_paint", sides=3, stage=0.97)


def bench(b, rng):
    """In front of the bema, west: a listeners' bench, a marble seat on three stone blocks, facing the speaker."""
    x0, y0, x1, y1, zs = 0.45, 3.2, 2.25, 3.58, 0.45
    b.solid("bench", t(x0), t(y0), 0, t(x1), t(y1), t(zs))
    for bx in (x0 + 0.08, (x0 + x1) / 2 - 0.1, x1 - 0.28):
        b.cbox(t(bx), t(y0 + 0.04), 0, t(0.2), t(y1 - y0 - 0.08), t(zs - 0.12), t(0.012), "stone", stage=0.55, tint=0.45)
    b.cbox(t(x0), t(y0), t(zs - 0.12), t(x1 - x0), t(y1 - y0), t(0.12), t(0.015), "marble", stage=0.6, tint=0.62)


def _stream(b, p0, v0, z_end, r, n=10):
    import bo_college as CL
    return CL._stream(b, p0, v0, z_end, r, n)


def _jar_profile():
    """The water jar (terracotta): a flat foot, a wide body, a rolled rim; hollow to its floor."""
    r, fl = JAR_R, JAR_FLOOR - STAND_Z
    return [(0.0, 0.0), (0.1, 0.0), (0.13, 0.05), (0.14, 0.14), (0.135, 0.24), (0.15, 0.27), (0.15, 0.285), (r + 0.004, 0.285),
            (r, 0.25), (r, fl), (0.0, fl)]


@makes("water")
def clepsydra(b, rng):
    """The water clock on the bema's top, east of the lectern: the stand, the jar with its spout, the basin, the
    hydria on its trunnions, the drain pipe and its pot; the moving water and the hydria in the work loop."""
    sides = 32 if b.detail else 10
    jx, jy = JAR
    # The stand: a block of blue-grey stone under the jar's foot (the jar's body hangs over it to the south).
    b.solid("clepsydra stand", t(jx - 0.12), t(jy - 0.12), t(TOP), t(jx + 0.12), t(jy + 0.12), t(STAND_Z))
    b.cbox(t(jx - 0.12), t(jy - 0.12), t(TOP), t(0.24), t(0.24), t(STAND_Z - TOP), t(0.012), "stone_cool", stage=0.7, tint=0.5)
    b.prop("clepsydra jar", t(jx - 0.155), t(jy - 0.155), t(STAND_Z), t(jx + 0.155), t(SPOUT_Y + 0.005), t(STAND_Z + 0.29))
    b.lathe(t(jx), t(jy), t(STAND_Z), [(t(x), t(z)) for x, z in _jar_profile()], "roof_tile", sides=sides, stage=0.9, tint=0.45,
            smooth=2 if b.detail else 0)
    if b.detail:  # a black band round its shoulder, the bronze spout at its foot (south, to the basin)
        import bo_college as CL
        CL._band(b, jx, jy, STAND_Z + 0.17, 0.139, 0.04, "black_glaze", sides)
        b.tube_path(_T([(jx, jy + 0.12, SPOUT_Z), (jx, SPOUT_Y, SPOUT_Z)]), t(0.009), "bronze", sides=8, stage=0.92, tint=0.5)
    # The basin (a wide terracotta lekane on a foot) under the jet.
    bx, by = BASIN
    b.prop("clepsydra basin", t(bx - BASIN_R - 0.025), t(by - BASIN_R - 0.025), t(TOP), t(bx + BASIN_R + 0.025),
           t(by + BASIN_R + 0.025), t(TOP + 0.13))
    b.lathe(t(bx), t(by), t(TOP), [(t(0.0), 0), (t(0.12), 0), (t(0.12), t(0.03)), (t(BASIN_R + 0.015), t(0.05)),
                                   (t(BASIN_R + 0.025), t(0.12)), (t(BASIN_R + 0.025), t(0.13)), (t(BASIN_R), t(0.13)),
                                   (t(BASIN_R), t(BASIN_FLOOR - TOP)), (t(0.0), t(BASIN_FLOOR - TOP))],
            "roof_tile", sides=sides, stage=0.9, tint=0.55)
    # The hydria's frame: two posts with the trunnions' bearings at the top.
    px, py, pz = PIVOT
    for sy in (-1, 1):
        yy = py + sy * 0.16
        b.solid("hydria post", t(px - 0.03), t(yy - 0.03), t(TOP), t(px + 0.03), t(yy + 0.03), t(pz + 0.04))
        b.box(t(px - 0.03), t(yy - 0.03), t(TOP), t(0.06), t(0.06), t(pz + 0.04 - TOP), "dark_wood", stage=0.8, tint=0.45)
    if b.detail:
        b.tube_path(_T([(px, py - 0.17, pz), (px, py - 0.12, pz)]), t(0.012), "bronze", sides=8, stage=0.9, tint=0.5)
        b.tube_path(_T([(px, py + 0.12, pz), (px, py + 0.17, pz)]), t(0.012), "bronze", sides=8, stage=0.9, tint=0.5)
    # The drain: a bronze pipe from the basin's foot east down the tiers, a pot sunk in the ground at its end.
    dx, dy = DRAIN_POT
    if b.detail:  # it lies on the tiers and hugs their risers
        b.tube_path(_T([(bx + 0.11, by, TOP + 0.016), (3.214, by, TOP + 0.016), (3.214, by, 0.376), (3.464, by, 0.376),
                        (3.464, by, 0.196), (3.745, by, 0.196), (3.765, by, 0.17)]), t(0.014), "bronze", sides=8, stage=0.9,
                    tint=0.45)
    for k, (a0, a1, z0, z1) in enumerate(((3.026, 3.2, TOP, TOP + 0.032), (3.2, 3.229, 0.36, TOP + 0.032),
                                          (3.229, 3.45, 0.36, 0.392), (3.45, 3.479, 0.18, 0.392), (3.479, 3.74, 0.18, 0.212))):
        b.prop("drain pipe %d" % k, t(a0), t(by - 0.016), t(z0), t(a1), t(by + 0.016), t(z1))
    b.prop("drain pot", t(dx - 0.12), t(dy - 0.12), 0, t(dx + 0.12), t(dy + 0.12), t(0.12))
    b.lathe(t(dx), t(dy), 0, [(t(0.0), 0), (t(0.11), 0), (t(0.12), t(0.1)), (t(0.12), t(0.12)), (t(0.1), t(0.12)),
                              (t(0.1), t(0.03)), (t(0.0), t(0.03))], "roof_tile", sides=sides, stage=0.9, tint=0.35)
    # What moves.
    lv0 = SPOUT_Z + HEAD
    b.loop = 2 if b.detail else None  # the jar's water
    b.lathe(t(jx), t(jy), t(lv0 - 0.004), [(t(0.0), 0), (t(JAR_R - 0.002), 0), (t(JAR_R - 0.002), t(0.004)), (t(0.0), t(0.004))],
            "water", sides=sides, stage=0.95)
    b.loop = 3 if b.detail else None  # the basin's water
    b.lathe(t(bx), t(by), t(basin_level(0.0) - 0.004), [(t(0.0), 0), (t(BASIN_R - 0.002), 0), (t(BASIN_R - 0.002), t(0.004)),
                                                         (t(0.0), t(0.004))], "water", sides=sides, stage=0.95)
    b.loop = 4 if b.detail else None  # the hydria, upright on its trunnions
    h0 = pz - ARM
    hydria = [(0.0, 0.0), (0.07, 0.0), (0.1, 0.04), (0.125, 0.13), (0.13, 0.2), (0.12, 0.28), (0.085, 0.34), (0.04, 0.37),
              (0.035, 0.41), (0.05, 0.44), (0.04, 0.44), (0.0, 0.43)]
    b.lathe(t(px), t(py), t(h0), [(t(r), t(z)) for r, z in hydria], "roof_tile", sides=24 if b.detail else 8, stage=0.9,
            tint=0.35, top="water", smooth=2 if b.detail else 0)
    if b.detail:
        import bo_college as CL
        CL._band(b, px, py, h0 + 0.17, 0.13, 0.05, "black_glaze", 24)
        for sy in (-1, 1):  # the trunnions: short bronze pins in its body
            b.tube_path(_T([(px, py + sy * 0.12, pz), (px, py + sy * 0.135, pz)]), t(0.011), "bronze", sides=8, stage=0.9)
        b.tube_path(_T([(px - 0.04, py, h0 + 0.36), (px - 0.12, py, h0 + 0.34), (px - 0.13, py, h0 + 0.25), (px - 0.12, py, h0 + 0.2)]),
                    t(0.01), "roof_tile", sides=6, stage=0.9, tint=0.35)  # its pouring handle, at the back
        # The streams: the jet at six heads (groups 7-12), the pour from the hydria (5), the drain (6).
        for j in range(JETS):
            f = (j + 0.5) / JETS
            h = head_at(f)
            b.loop = 7 + j
            _stream(b, (jx, SPOUT_Y, SPOUT_Z), (0.0, math.sqrt(2 * G_ACC * h), 0.0), basin_level(f), HOLE_R * 1.8, n=10)
        b.loop = 5
        c, s = math.cos(TIP), math.sin(TIP)
        lip = (px + (ARM + 0.01) * s + 0.04 * c, py, pz + (ARM + 0.01) * c - 0.04 * s)
        _stream(b, lip, (0.35, 0.0, -0.2), SPOUT_Z + HEAD / 2, 0.012, n=8)
        b.loop = 6
        _stream(b, (3.775, by, 0.16), (0.25, 0.0, -0.2), 0.04, 0.01, n=6)
    b.loop = None


def clepsydra_pose(time):
    """The water clock's groups at `time` (Blender's frame, tiles): the jar's level (2), the basin's (3), the hydria
    tipping (4), its pour (5), the drain (6), the jet at its six heads (7-12), each shown only while it runs."""
    from mathutils import Matrix, Vector
    f = (time % PERIOD) / PERIOD
    d, tip0, tip1 = SHARE
    hide = {}

    def gone(p):
        o = Vector(p)
        return Matrix.Translation(o) @ Matrix.Scale(0.001, 4) @ Matrix.Translation(-o)
    jx, jy = JAR
    bx, by = BASIN
    px, py, pz = PIVOT
    if f < d:
        fe = f / d
        lv = SPOUT_Z + head_at(fe)
        bl = basin_level(fe)
        ang = 0.0
    elif f < tip0:  # the hydria tips; the jar stands empty, the basin full
        lv, bl = SPOUT_Z, basin_level(1.0)
        e = (f - d) / (tip0 - d)
        ang = TIP * (0.5 - 0.5 * math.cos(math.pi * e))
    elif f < tip1:  # it pours, the jar fills; the basin drains
        e = (f - tip0) / (tip1 - tip0)
        lv = SPOUT_Z + HEAD * e
        bl = basin_level(1.0) + (basin_level(0.0) - basin_level(1.0)) * e
        ang = TIP
    else:  # it rights itself
        lv, bl = SPOUT_Z + HEAD, basin_level(0.0)
        e = (f - tip1) / (1.0 - tip1)
        ang = TIP * (0.5 + 0.5 * math.cos(math.pi * e))
    out = {1: Matrix.Identity(4),  # no group 1 (the frames run from 1)
           2: Matrix.Translation(Vector((0.0, 0.0, t(lv - SPOUT_Z - HEAD)))),
           3: Matrix.Translation(Vector((0.0, 0.0, t(bl - basin_level(0.0)))))}
    pivot = Vector((t(px), -t(py), t(pz)))
    out[4] = Matrix.Translation(pivot) @ Matrix.Rotation(ang, 4, "Y") @ Matrix.Translation(-pivot)  # its top to the east
    out[5] = Matrix.Identity(4) if tip0 <= f < tip1 else gone((t(px), -t(py), t(pz)))
    out[6] = Matrix.Identity(4) if tip0 <= f < tip1 else gone((t(3.775), -t(by), t(0.16)))
    for j in range(JETS):
        on = f < d and int(f / d * JETS) == j
        out[7 + j] = Matrix.Identity(4) if on else gone((t(jx), -t(SPOUT_Y), t(SPOUT_Z)))
    return out


def _olive(b, x, y, s):
    """A sacred olive: two stems twisting round each other, four limbs, an open grey-green crown (as bo_growers'
    olive tree, here at a given place and size), in a ring of stones."""
    g = random.Random(b.name.replace("_lod1", "") + " podium olive")
    crown_z = 1.2 * s
    limbs = [(0.42 * s * math.cos(a), 0.42 * s * math.sin(a)) for a in (0.4, 1.9, 3.3, 4.9)]
    lobes = [(x + lx * 1.05, y + ly * 1.05, crown_z + g.uniform(-0.05, 0.1), g.uniform(0.21, 0.26) * s) for lx, ly in limbs]
    lobes += [(x + 0.55 * s * math.cos(a), y + 0.55 * s * math.sin(a), crown_z + g.uniform(-0.02, 0.16), g.uniform(0.17, 0.22) * s)
              for a in (1.15, 2.6, 4.1, 5.6)]
    lobes += [(x + 0.08, y - 0.06, crown_z + 0.3 * s, 0.26 * s), (x - 0.18 * s, y + 0.18 * s, crown_z + 0.24 * s, 0.22 * s)]
    reach = max(math.hypot(cx - x, cy - y) + r for cx, cy, _, r in lobes) * 1.08 + 0.04
    b.prop("olive trunk", t(x - 0.16), t(y - 0.16), t(0.1), t(x + 0.16), t(y + 0.16), t(crown_z - 0.3 * s))  # over its ring
    b.prop("olive crown", t(x - reach), t(y - reach), t(crown_z - 0.3 * s), t(x + reach), t(y + reach), t(crown_z + 0.7 * s))
    for k in range(2 if b.detail else 1):
        ph = k * math.pi
        pts = [(t(x + 0.07 * math.cos(ph + 2.2 * f)), t(y + 0.07 * math.sin(ph + 2.2 * f)), t(0.08 + (crown_z - 0.4 * s) * f))
               for f in [i / 8 for i in range(9)]]
        pts = [(pts[0][0], pts[0][1], 0.0)] + pts
        b.tube_path(pts, t(0.08 if b.detail else 0.12), "bark", sides=8 if b.detail else 5, stage=0.9, tint=0.4 + 0.15 * k)
    for k, (lx, ly) in enumerate(limbs if b.detail else limbs[::2]):
        b.tube_path([(t(x), t(y), t(crown_z - 0.4 * s)), (t(x + lx * 0.5), t(y + ly * 0.5), t(crown_z - 0.2 * s)),
                     (t(x + lx), t(y + ly), t(crown_z))], t(0.04), "bark", sides=6, stage=0.9, tint=0.5)
    for cx, cy, cz, r in (lobes if b.detail else lobes[:4]):
        ph = g.uniform(0, 6)
        K.blob(b, (cx, cy, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda a, e, f, r=r, ph=ph: r / math.sqrt(a * a + (e / 0.75) ** 2 + f * f) * (1.0 + 0.16 * math.sin(7 * a + ph) * math.cos(5 * f + ph)),
               "olive_leaves", rings=9 if b.detail else 4, segs=14 if b.detail else 6, tint=g.uniform(0.3, 0.7))


@makes("plant", "soil")
@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """In front of the bema, east (x 2.6-3.95, y 2.55-3.95), in sight of the camera."""
    sx, sy = STORY
    if name == "olive":
        n = 12 if b.detail else 6
        b.solid("olive ring", t(sx - 0.42), t(sy - 0.42), 0, t(sx + 0.42), t(sy + 0.42), t(0.1))
        for k in range(n):  # a ring of stones round its foot, earth inside
            a = 2 * math.pi * k / n
            b.obox((t(sx + 0.36 * math.cos(a)), t(sy + 0.36 * math.sin(a)), t(0.05)), (t(0.05 * math.cos(a)), t(0.05 * math.sin(a)), 0.0),
                   (t(-0.1 * math.sin(a)), t(0.1 * math.cos(a)), 0.0), (0.0, 0.0, t(0.05)), "stone", stage=0.9,
                   tint=0.4 + 0.2 * (k % 3) / 2)
        b.lathe(t(sx), t(sy), 0, [(t(0.31), 0), (t(0.3), t(0.06)), (t(0.0), t(0.07))], "soil", sides=16 if b.detail else 6,
                stage=0.9, tint=0.5)
        _olive(b, sx, sy, 0.72)
    elif name == "teacher":
        b.prop("teacher", t(sx - 0.62), t(sy - 0.62), 0, t(sx + 0.62), t(sy + 0.62), t(2.6))
        b.cbox(t(sx - 0.36), t(sy - 0.36), 0, t(0.72), t(0.72), t(0.14), t(0.02), "marble", stage=0.9, tint=0.55)
        b.cbox(t(sx - 0.28), t(sy - 0.28), t(0.14), t(0.56), t(0.56), t(0.36), t(0.02), "marble", stage=0.9, tint=0.65)
        b.cbox(t(sx - 0.33), t(sy - 0.33), t(0.5), t(0.66), t(0.66), t(0.08), t(0.02), "marble", stage=0.9, tint=0.6)
        if b.detail:
            P.statue(b, sx, sy, 0.58, height=1.5)
        else:  # the far view as tall as the statue (statue() scales by 1.75 m, figure() by 1.95 m), in the same
            # phase as the statue's clay (check_lod_fit leaves out what shows from 0.99 of the building on: B-042)
            P.figure(b, sx, sy, 0.58, None, height=1.5 * 1.95 / 1.75, stage=0.85)
        if b.detail:
            W.inscription(b, sx - 0.26, sx + 0.26, sy + 0.28, 0.42, ["ΣΟΦΙΑ"], height=0.07, stroke=0.006)
    else:
        b.prop("tripod", t(sx - 0.55), t(sy - 0.55), 0, t(sx + 0.55), t(sy + 0.55), t(2.25))
        b.cbox(t(sx - 0.42), t(sy - 0.42), 0, t(0.84), t(0.84), t(0.4), t(0.02), "marble", stage=0.9, tint=0.6)
        P.tripod(b, sx, sy, 0.4)


def build(b, rng, story_name):
    tiers(b, rng)
    parapet(b, rng)
    lectern(b, rng)
    clepsydra(b, rng)
    bench(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 30)
    b.scaffold(height=t(1.6))
    if not b.detail:
        return
    b.loop_anim = (PERIOD, clepsydra_pose)
    b.loop_allow = ("clepsydra jar", "clepsydra basin", "drain pot", "hydria post")
