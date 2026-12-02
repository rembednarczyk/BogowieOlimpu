"""The chariot works (P:18; data/buildings.json, data/production.json; docs/STYL-BUDOWLI.md ch. 47).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the works 4x4 by a road,
Atlantis only, 30 workers, a risk of fire and of collapse; it takes wood (from a timber mill, a storehouse or a trade
post importing it) and horses (from a horse ranch, led by a hostler), one of each a chariot, up to 3 of each
(L-106); 6 chariots a year; the chariots wait to be fetched by a chariot vendor's stall (pickup only). Pattern
(S-008, eZeus buildings/echariotfactory.cpp, analysis only): the works with its horses waiting (1-4 by how many),
its finished chariots (1-4 by how many), the wood waiting with a work overlay, and the work going on while no
chariot is waiting. The ancient chariot maker (common knowledge: the wheelwright and the joiner of the car; the
vase paintings): wheels made and trued on a stand, the car built on trestles, chariots kept tipped up on their
backs, their poles in the air.

The works (8 x 8 m), in the look of Atlantis (ch. 6) as the refinery: a long hall of whitewashed brick under brown
tiles (a workshop, R-018) across the back, a sea-blue dado on the faces the camera sees, its door framed in
orichalc, an orichalc shell on its east gable; the path from its door in the west to the road; in the yard the
wood waiting (slot 0, a stack a load, 1-3), the car of a chariot on trestles and a wheel being trued on its stand
(the work loop: the wheel turns), the horses tied to a rail (slot 2, 1-3), the finished chariots tipped up in a row
along the front (slot 1, 1-4); the story by the wood.
"""
import math
import random

import bo_detail as D
import bo_ranch as RA
import bo_refinery as RF
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

HALL = (0.4, 0.4, 7.2, 2.6)  # x, y, w, d of its walls (m)
WALL_Z, WALL_H = 0.3, 2.2
DOOR = (0.45, 0.85, 1.9)  # from the south wall's west end: x 0.85-1.7
PATH = (0.8, 1.75)
WOOD = (2.1, 3.35)  # the wood's stacks: the north-west corner of their row
STAND = (2.55, 5.15)  # the wheel's stand: the wheel's centre (x, y), its plane y
CAR = (3.9, 5.15)  # the car on its trestles: the axle line's middle
RAIL_Y = 3.4  # the hitching rail along the hall's front, east part
TIED = ((5.45, 4.7), (6.35, 4.75), (7.25, 4.7))  # the horses tied, heading north to the rail
ROW = (2.45, 3.75, 5.05, 6.35)  # the finished chariots' axles, tipped up, along the front
ROW_Y = 7.0
TIP = math.radians(68)  # how far a finished chariot is tipped back, its pole up
STORY = (4.42, 3.8)
PERIOD = 4.0
STORIES = {"prize": "nagroda: amfora z oliwą i wieniec dla zwycięzcy wyścigu na stojaku",
           "wheels": "koła: stojak z zapasowymi kołami i wiązka szprych",
           "yokes": "jarzma: jarzma i dyszle oparte o kozioł"}


def hall(b, rng, wall):
    """The hall: whitewashed brick on its footing under brown tiles, its door south at the west end, a window east;
    a sea-blue dado on the south and east faces, the door framed in orichalc, a shell of orichalc on the east gable."""
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.36, part="brick", plaster="plaster",
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("e", "mid", 0.5, 0.9, 0.5)])
    D.tiled_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.7 * D.ROOF_STEEP, rng, along_x=True, overhang=0.25,
                 tiles="roof_brown", gable="plaster")
    face, east = y + d + 0.035, x + w + 0.035
    dx0, dx1 = x + DOOR[0], x + DOOR[0] + DOOR[1]
    for bx0, bx1 in ((x - 0.035, dx0 - 0.06), (dx1 + 0.06, x + w + 0.035)):  # set in the wall (ch. 3 point 6a)
        b.box(t(bx0), t(face), t(WALL_Z), t(bx1 - bx0), t(0.012), t(0.2), "blue_paint", stage=0.6)
    b.box(t(east), t(y - 0.035), t(WALL_Z), t(0.012), t(d + 0.07), t(0.2), "blue_paint", stage=0.6)
    for jx in (dx0 - 0.06, dx1):
        b.cbox(t(jx), t(face), t(WALL_Z), t(0.06), t(0.03), t(DOOR[2]), t(0.006), "orichalc", stage=0.85, tint=0.55)
    b.cbox(t(dx0 - 0.09), t(face), t(WALL_Z + DOOR[2]), t(dx1 - dx0 + 0.18), t(0.035), t(0.07), t(0.006), "orichalc",
           stage=0.85, tint=0.6)
    RF.shell_fan(b, east, y + d / 2, WALL_Z + WALL_H + 0.1, 0.3, normal=(1, 0), stage=0.88, ribs=7 if b.detail else 3)
    px0, px1 = PATH
    b.solid("path", t(px0), t(y + d + 0.05), 0, t(px1), t(7.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 7.75:
        for cx in (px0 + g.uniform(0.02, 0.05), px0 + 0.48 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.4, 0.43)), t(0.4), t(0.11), t(0.03), "stone_cool", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.48


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def wood(b, rng):
    """The wood waiting: a stack of trimmed timbers on two bearers a load (slot 0, 1-3)."""
    x0, y0 = WOOD
    code = __import__("bo_goods").code("wood")
    g = random.Random(b.name.replace("_lod1", "") + " wood")
    for k in range(3):
        cx = x0 + 0.27 + k * 0.6
        b.store = (0, code, k + 1)
        b.prop("wood load %d" % k, t(cx - 0.27), t(y0), 0, t(cx + 0.27), t(y0 + 0.95), t(0.42))
        for e in (0.15, 0.8):
            b.box(t(cx - 0.26), t(y0 + e - 0.04), 0, t(0.52), t(0.08), t(0.07), "wood", stage=0.9, tint=0.35)
        for row, n in ((0, 3), (1, 2)):  # three timbers below, two on them
            for i in range(n):
                lx = cx - (n - 1) * 0.085 + i * 0.17
                lz = 0.07 + 0.075 + row * 0.14
                b.log((t(lx), t(y0 + 0.02), t(lz)), (t(lx), t(y0 + 0.93), t(lz)), t(0.075), sides=8 if b.detail else 4,
                      stage=0.95, tint=g.uniform(0.35, 0.6))
    b.store = None


@makes("hide")
def work(b, rng):
    """The car of a chariot on two trestles, being built; by it a wheel being trued, turning on its stand (group 1)."""
    cx, cy = CAR
    b.prop("car on trestles", t(cx - 0.5), t(cy - 0.62), 0, t(cx + 0.72), t(cy + 0.62), t(1.25))
    for tx in (cx - 0.25, cx + 0.3):  # the trestles under the car's floor
        for e in (-1, 1):
            b.log((t(tx), t(cy + e * 0.35), t(0.02)), (t(tx), t(cy + e * 0.25), t(0.5)), t(0.025), sides=5, stage=0.6)
        b.box(t(tx - 0.04), t(cy - 0.4), t(0.48), t(0.08), t(0.8), t(0.06), "wood", stage=0.6, tint=0.45)
    RA.chariot(b, cx, cy, wheels=False, pole=False, trestle=False, props=False, cz=0.46)
    wx, wy = STAND
    r = 0.45
    b.prop("wheel stand", t(wx - 0.55), t(wy - 0.35), 0, t(wx + 0.55), t(wy + 0.35), t(1.05))
    for e in (-1, 1):  # two posts holding the axle across the wheel
        b.box(t(wx - 0.05), t(wy + e * 0.26 - 0.05), 0, t(0.1), t(0.1), t(0.62), "wood", stage=0.6, tint=0.4)
    b.log((t(wx), t(wy - 0.3), t(0.58)), (t(wx), t(wy + 0.3), t(0.58)), t(0.03), sides=6, stage=0.62)
    b.loop = 1 if b.detail else None
    RA.wheel(b, wx, wy, 0.58, r, 1)
    b.loop = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def horses(b, rng):
    """The horses the hostler led in, tied to the rail before the hall (slot 2, 1-3); the rail on two posts."""
    x0, x1 = TIED[0][0] - 0.45, TIED[-1][0] + 0.45
    b.prop("hitching rail", t(x0), t(RAIL_Y - 0.08), 0, t(x1), t(RAIL_Y + 0.08), t(1.05))
    for px in (x0 + 0.06, x1 - 0.06):
        b.log((t(px), t(RAIL_Y), 0), (t(px), t(RAIL_Y), t(1.0)), t(0.06), sides=7 if b.detail else 4, stage=0.5)
    b.log((t(x0), t(RAIL_Y), t(0.95)), (t(x1), t(RAIL_Y), t(0.95)), t(0.035), sides=6 if b.detail else 3, stage=0.52)
    code = __import__("bo_goods").code("wood")
    for k, (hx, hy) in enumerate(TIED):
        b.store = (2, code, k + 1)
        c, m = RA.COATS[k % 3]
        RA.horse(b, hx, hy, ang=-math.pi / 2 + (0.1 if k == 1 else -0.06), s=0.9, coat=c, mane=m, graze=0.15 * (k % 2))
        if b.detail:  # the halter rope from its head to the rail
            b.tube_path([(t(hx), t(hy - 1.15), t(1.15)), (t(hx), t(RAIL_Y + 0.1), t(0.8)), (t(hx), t(RAIL_Y), t(0.95))],
                        t(0.008), "rope", sides=4, stage=0.95)
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def chariots(b, rng):
    """The finished chariots waiting for the stall's man, tipped up on their backs, their poles in the air, in a row
    along the front (slot 1, 1-4)."""
    from mathutils import Matrix, Vector
    code = __import__("bo_goods").code("wood")
    r = 0.45
    cz = r + 0.04
    for k, ax in enumerate(ROW):
        b.store = (1, code, k + 1)
        # heading east, tipped back about its axle so the pole rises; built at the origin, then moved
        before = set(b.bm.verts)
        RA.chariot(b, 0.0, 0.0, trestle=False, props=False)
        made = [v for v in b.bm.verts if v not in before]
        pivot = Vector((0.0, 0.0, t(cz)))
        m = (Matrix.Translation(Vector((t(ax), -t(ROW_Y), 0.0))) @ Matrix.Translation(pivot) @
             Matrix.Rotation(-TIP, 4, "Y") @ Matrix.Translation(-pivot))
        for v in made:
            v.co = m @ v.co
        b.prop("finished chariot %d" % k, t(ax - 0.64), t(ROW_Y - 0.93), 0, t(ax + 0.64), t(ROW_Y + 0.93), t(2.75))
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("plant")
def story(b, rng, name):
    """By the wood (x 3.9-4.95, y 3.3-4.3)."""
    sx, sy = STORY
    if name == "prize":  # a prize amphora and a victor's olive wreath on a stand
        b.prop("prize stand", t(sx - 0.3), t(sy - 0.3), 0, t(sx + 0.3), t(sy + 0.3), t(0.7))
        b.cbox(t(sx - 0.25), t(sy - 0.25), 0, t(0.5), t(0.5), t(0.7), t(0.015), "stone_cool", stage=0.9, tint=0.55)
        D.amphora(b, sx, sy, scale=0.85, stage=0.95, rng=rng, name="prize amphora", z=0.7)
        pts = [(sx + 0.17 * math.cos(2 * math.pi * k / 16), sy + 0.17 * math.sin(2 * math.pi * k / 16), 0.71) for k in range(17)]
        b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in pts], t(0.012), "olive_leaves", sides=4, stage=0.95)
    elif name == "wheels":  # spare wheels on a rack, a bundle of spokes
        b.prop("wheel rack", t(sx - 0.5), t(sy - 0.3), 0, t(sx + 0.5), t(sy + 0.45), t(1.05))
        b.box(t(sx - 0.4), t(sy - 0.04), t(0.9), t(0.8), t(0.08), t(0.06), "wood", stage=0.6, tint=0.4)
        for e in (-1, 1):
            b.box(t(sx + e * 0.36 - 0.04), t(sy - 0.04), 0, t(0.08), t(0.08), t(0.9), "wood", stage=0.6, tint=0.4)
        for k, dx in enumerate((-0.15, 0.15)):  # two wheels leant against the rack
            RA.wheel(b, sx + dx, sy + 0.18 + k * 0.03, 0.41, 0.36, 1)
    else:  # yokes: two yokes and a pole leant on a trestle
        b.prop("yokes", t(sx - 0.42), t(sy - 0.3), 0, t(sx + 0.42), t(sy + 0.3), t(1.2))
        for e in (-1, 1):
            b.log((t(sx + e * 0.3), t(sy - 0.25), t(0.02)), (t(sx + e * 0.3), t(sy), t(0.7)), t(0.025), sides=5, stage=0.6)
            b.log((t(sx + e * 0.3), t(sy + 0.25), t(0.02)), (t(sx + e * 0.3), t(sy), t(0.7)), t(0.025), sides=5, stage=0.6)
        b.log((t(sx - 0.38), t(sy), t(0.72)), (t(sx + 0.38), t(sy), t(0.72)), t(0.03), sides=6, stage=0.62)
        for k, zz in enumerate((0.78, 0.86)):  # two yokes laid across, bowed over the horses' necks
            b.tube_path([(t(sx - 0.38), t(sy + 0.05 * k), t(zz + 0.04)), (t(sx), t(sy + 0.05 * k), t(zz)),
                         (t(sx + 0.38), t(sy + 0.05 * k), t(zz + 0.04))], t(0.025), "wood", sides=6, stage=0.95, tint=0.4)


def build(b, rng, story_name, wall):
    hall(b, rng, wall)
    wood(b, rng)
    work(b, rng)
    horses(b, rng)
    chariots(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 16)
    b.scaffold(height=t(3.4))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    wx, wy = STAND
    axle = Vector((t(wx), -t(wy), t(0.58)))

    def pose(time):  # the wheel turned once a loop, evenly, to see it runs true
        a = 2 * math.pi * (time % PERIOD) / PERIOD
        return {1: Matrix.Translation(axle) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation(-axle)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("wheel stand",)
