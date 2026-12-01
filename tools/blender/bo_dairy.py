"""The dairy and its goats (Z:44; docs/gameplay/04-zywnosc.md "Kozy i Dairy"; docs/STYL-BUDOWLI.md ch. 33).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the dairy 2x2 by a road,
8 workers, fire risk; goats (up to 8, placed on meadow after the dairy) each give a load of cheese once a year (the
first 6 months after placing); the goatherd walks to a ready goat and milks it; the dairy holds up to 5 loads (doc
19), its cart takes them to a granary. Pattern (S-008, eZeus buildings/edairy.cpp, eresourcebuilding.cpp,
characters/egoat.cpp; analysis only): the dairy one image with a work overlay, the cheese waiting by count; a goat
grazing. The ancient dairy (common knowledge; the Odyssey's cave of the Cyclops is the classic picture): goats milked
into pails, the milk warmed in a cauldron and curdled with fig sap or rennet, the curd ladled into wicker baskets to
drain, the cheeses salted and dried on racks in a cool room.

The dairy: a low cheese room of rubble stone (cool) under thatch at the back (farming, ch. 2), stepping stones to
the road; east of it a pen of wattle hurdles where a goat tied to a post is being milked into a pail, a stool behind
it (the goat's head nibbles at a hay rack: group 1 of the work loop); in front a bronze cauldron of milk on hearth
stones over a fire, a paddle stirring it (group 2) and a draining table with the curd in wicker baskets; west of the
path the cheese waiting on a rack, a pair of wheels a load (up to 5: slot 0 loads 1-4 on the lower shelf, slot 1 the
fifth on the upper; boot.gd crate_slots("cheese")); the story in the south-east corner.
The goat (one tile of meadow): its udder by the days to its next milking (boot.gd goat_slots: 0 milked, 1 full;
slot 0), browsing (its head down to the grass and up again, the work loop, group 1).
"""
import math
import random

import bo_carding as CA
import bo_detail as D
import bo_growers as GR
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

ROOM = (0.3, 0.3, 1.9, 1.6)  # the cheese room's walls (m)
WALL_Z, WALL_H = 0.25, 1.8
DOOR = (0.55, 0.8, 1.6)  # from its front's west end: x 0.85-1.65 m
PEN = (2.45, 0.35, 3.9, 2.25)  # the milking pen inside its hurdles (m)
TIED = (3.05, 1.2)  # the goat being milked (its head east, to the hay rack)
CAULDRON = (2.25, 2.82)
TABLE = (2.92, 2.42, 3.88, 2.86)  # the draining table
PERIOD = 4.0
UDDER = {0: (0.05, 0.045), 1: (0.085, 0.075)}  # the udder's half width and depth (m) milked, full
NECK = 0.27  # the neck's root along the goat, the same in every udder (the head turns about it)


@makes("hide", "horn", "dark_flesh")
def goat(b, x, y, z=0.0, ang=0.0, stage=1, s=1.0, coat=0.5, head_group=None, parts="all"):
    """A goat standing (m; z its hooves, ang its heading from +x): a sturdy barrel of short dark brown hair (`goat_hair`,
    `coat` its tint), deep in the chest, the withers above the rump; slim legs darker below the
    knee, the hind ones bent at the hock, on split dark hooves (`horn`); a thick neck up to a straight-nosed head with
    a dark muzzle, horns swept back in a curve (`horn`), a beard, ears out to the sides, dark eyes; a short tail
    cocked up; the udder between the hind legs (UDDER[stage]). `parts`: "udder" the udder only (what changes with
    the milk, the caller sets its store), "rest" all but the udder (a work loop's part may not carry a store slot:
    both live in UV2.x). The head and the neck in `head_group` (it browses)."""
    ca, sa = math.cos(ang), math.sin(ang)
    fwd, up, side = (ca, sa, 0.0), (0.0, 0.0, 1.0), (-sa, ca, 0.0)

    def at(u, v):  # along the goat, across it, to the plot
        return x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s
    bz = z + 0.44 * s  # short legs: a goat stands lower than a deer
    rings, segs = (18, 28) if b.detail else (5, 7)
    if parts in ("all", "udder"):
        uw, ud = UDDER[stage]
        ux, uy = at(-0.14, 0.0)
        K.blob(b, (ux, uy, bz - 0.13 * s - ud * 0.4 * s), fwd, up, side,
               lambda a, e, f: 1.0 / math.sqrt((a / (uw * 1.1 * s)) ** 2 + (e / (ud * s)) ** 2 + (f / (uw * s)) ** 2), "hide",
               rings=8 if b.detail else 3, segs=10 if b.detail else 4, tint=0.85)
        if parts == "udder":
            return

    def body(a, e, f):  # a barrel: deep at the chest, the withers high, a little narrower at the rump
        chest = 0.5 + 0.5 * a  # 0 at the rump, 1 at the chest
        deep = (0.15 + 0.02 * chest if e > 0 else 0.15 + 0.035 * chest)
        wide = 0.14 + 0.02 * chest
        n = 2.4
        return s / ((abs(a) / 0.34) ** n + (abs(e) / deep) ** n + (abs(f) / wide) ** n) ** (1.0 / n)
    cx, cy = at(0.0, 0.0)
    K.blob(b, (cx, cy, bz), fwd, up, side, body, "goat_hair", rings=rings, segs=segs, tint=coat)
    tx, ty = at(-0.33, 0.0)  # the tail, cocked up
    K.blob(b, (tx, ty, bz + 0.1 * s), (-ca * 0.5, -sa * 0.5, 0.87), (ca * 0.87, sa * 0.87, 0.5), side,
           lambda a, e, f: 1.0 / math.sqrt((a / (0.07 * s)) ** 2 + (e / (0.025 * s)) ** 2 + (f / (0.022 * s)) ** 2), "goat_hair",
           rings=5 if b.detail else 3, segs=7 if b.detail else 5, tint=coat * 0.4)
    lr = 0.024 * s
    for du, dv, hind in ((0.22, 0.075, False), (0.22, -0.075, False), (-0.22, 0.08, True), (-0.22, -0.08, True)):
        if hind:
            path = [(du + 0.03, bz - 0.04 * s), (du - 0.03, z + 0.24 * s), (du - 0.05, z + 0.2 * s),
                    (du - 0.01, z + 0.06 * s), (du, z + 0.035 * s)]
        else:
            path = [(du, bz - 0.04 * s), (du + 0.01, z + 0.22 * s), (du, z + 0.19 * s), (du + 0.01, z + 0.06 * s),
                    (du + 0.015, z + 0.035 * s)]
        pts = []
        for u, h in path:
            px, py = at(u, dv)
            pts.append((t(px), t(py), t(h)))
        b.tube_path(pts[:2], t(lr * 1.6), "goat_hair", sides=7 if b.detail else 4, stage=0.9, tint=coat)  # the upper leg
        b.tube_path(pts[1:], t(lr), "goat_hair", sides=6 if b.detail else 4, stage=0.9, tint=0.02)
        hx_, hy_ = at(path[-1][0] + 0.005, dv)
        for k in ((-1, 1) if b.detail else (0,)):  # the hoof, split in two claws
            cx_, cy_ = hx_ + side[0] * 0.008 * k * s, hy_ + side[1] * 0.008 * k * s
            b.lathe(t(cx_), t(cy_), t(z), [(t(0.016 * s if k else 0.024 * s), 0), (t(0.014 * s if k else 0.022 * s),
                                           t(0.03 * s)), (t(0.0), t(0.04 * s))], "horn", sides=6, stage=0.9, tint=0.2)
    b.loop = head_group if b.detail else None
    # The neck, thick, up and forward from the chest; the head at its top, the face down and forward.
    nx, ny = at(NECK - 0.02, 0.0)
    hx, hy = at(NECK + 0.14, 0.0)
    hz = bz + 0.24 * s
    dx, dy, dz = hx - nx, hy - ny, hz - (bz + 0.04 * s)
    dn = math.sqrt(dx * dx + dy * dy + dz * dz)
    nax = (dx / dn, dy / dn, dz / dn)
    nup = (-nax[0] * nax[2], -nax[1] * nax[2], nax[0] ** 2 + nax[1] ** 2)
    un = math.sqrt(sum(c * c for c in nup))
    nup = tuple(c / un for c in nup)
    K.blob(b, ((nx + hx) / 2, (ny + hy) / 2, (bz + 0.04 * s + hz) / 2), nax, nup, side,
           lambda a, e, f: 1.0 / math.sqrt((a / (dn * 0.7)) ** 2 + (e / (0.075 * s)) ** 2 + (f / (0.06 * s)) ** 2),
           "goat_hair", rings=8 if b.detail else 4, segs=10 if b.detail else 5, tint=coat)
    tilt = -0.75  # the face pointing down and forward
    fu, fz = math.cos(tilt), math.sin(tilt)
    hax = (ca * fu, sa * fu, fz)
    hup = (-ca * fz, -sa * fz, fu)
    hc = (hx + hax[0] * 0.07 * s, hy + hax[1] * 0.07 * s, hz + hax[2] * 0.07 * s)

    def face(a, e, f):  # long and narrowing to the muzzle, a straight nose
        taper = 1.0 - 0.35 * max(a, 0.0)
        return s / math.sqrt((a / 0.12) ** 2 + (e / (0.05 * taper)) ** 2 + (f / (0.045 * taper)) ** 2)
    K.blob(b, hc, hax, hup, side, face, "goat_hair", rings=10 if b.detail else 4, segs=12 if b.detail else 6, tint=coat)

    def on_face(along, upv, across):  # a point in the face's frame (m from its centre)
        return tuple(hc[k] + (hax[k] * along + hup[k] * upv + side[k] * across) * s for k in range(3))
    if b.detail:
        K.blob(b, on_face(0.1, -0.003, 0.0), hax, hup, side,
               lambda a, e, f: s / math.sqrt((a / 0.022) ** 2 + (e / 0.026) ** 2 + (f / 0.03) ** 2), "dark_flesh",
               rings=4, segs=8, tint=0.4)  # the muzzle, dark
        chin = on_face(0.07, -0.035, 0.0)
        K.blob(b, (chin[0], chin[1], chin[2] - 0.045 * s), (0.0, 0.0, 1.0), fwd, side,
               lambda a, e, f: s / math.sqrt((a / 0.055) ** 2 + (e / 0.02) ** 2 + (f / 0.018) ** 2), "goat_hair",
               rings=5, segs=8, tint=0.0)  # the beard under the chin, hanging
        for k in (-1, 1):
            K.blob(b, on_face(-0.02, 0.02, k * 0.04), hax, hup, side,
                   lambda a, e, f: 0.011 * s, "dark_flesh", rings=4, segs=6, tint=0.15)  # an eye
            ex, ey, ez = on_face(-0.06, 0.015, k * 0.042)
            ed = (side[0] * k * 0.9 - ca * 0.2, side[1] * k * 0.9 - sa * 0.2, -0.3)  # out to the side, a little down
            en = math.sqrt(sum(c * c for c in ed))
            ed = tuple(c / en for c in ed)
            ec = (ex + ed[0] * 0.065 * s, ey + ed[1] * 0.065 * s, ez + ed[2] * 0.065 * s)
            K.blob(b, ec, ed, (0.0, 0.0, 1.0), (-ed[1], ed[0], 0.0),
                   lambda a, e, f: s / math.sqrt((a / 0.07) ** 2 + (e / 0.012) ** 2 + (f / 0.028) ** 2), "goat_hair",
                   rings=5, segs=8, tint=coat * 0.5)  # an ear
            pts = []  # a horn from the crown, swept up and back in a curve over the neck, tapering
            for i in range(7):
                f = i / 6
                p = on_face(-0.07 - 0.2 * f, 0.035 + 0.13 * math.sin(math.pi * 0.6 * f), k * (0.022 + 0.04 * f))
                pts.append((t(p[0]), t(p[1]), t(p[2] - 0.08 * s * f * f)))
            for i in range(3):
                b.tube_path(pts[i * 2:i * 2 + 3], t((0.019 - 0.005 * i) * s), "horn", sides=7, stage=0.9, tint=0.5)
    else:
        for k in (-1, 1):
            p0 = on_face(-0.07, 0.035, k * 0.022)
            p1 = on_face(-0.25, 0.13, k * 0.062)
            b.log((t(p0[0]), t(p0[1]), t(p0[2])), (t(p1[0]), t(p1[1]), t(p1[2])), t(0.014 * s), sides=4, stage=0.9,
                  tint=0.55)
    b.loop = None


def goat_pivot(x, y, z=0.0, s=1.0):
    """Where the head turns as it browses (m): the neck's root of a goat heading +x."""
    return x + NECK * s, y, z + 0.46 * s


@makes("hide")
def goat_model(b, rng):
    """One goat on its tile of meadow: its udder in two stages (slot 0: 0 milked, 1 full), the head browsing (group
    1 of the work loop: down to the grass, a bite, up again; 4 s)."""
    x, y = 0.95, 1.0
    b.prop("goat", t(x - 0.42), t(y - 0.2), 0, t(x + 0.58), t(y + 0.2), t(0.9))
    for stage in (0, 1):
        b.store, b.store_good = (0, stage, 1), False  # the slot holds the udder's stage (0-1, the shader's
        # held = v / 5 - 1 with boot.gd goat_slots' v = (stage + 1) * 5 + 1), not a good
        goat(b, x, y, stage=stage, parts="udder")
    b.store, b.store_good = None, True
    goat(b, x, y, head_group=1, parts="rest")
    D.grass(b, rng, 16)
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    px, py, pz = goat_pivot(x, y)
    pivot = Vector((t(px), -t(py), t(pz)))

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        down = 0.95 * (0.5 - 0.5 * math.cos(2 * math.pi * tt)) + 0.05 * math.sin(10 * math.pi * tt) * (tt > 0.35) * (tt < 0.65)
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(-down, 4, "Y") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("goat",)


def room(b, rng, wall):
    x, y, w, d = ROOM
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.4, part="stone", block=(0.5, 0.28),
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("w", "mid", 0.3, 0.95, 0.3)])
    D.thatch_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.9 * D.ROOF_STEEP, rng, hip=0.3, overhang=0.3)
    dx = x + DOOR[0]  # stepping stones from the door to the road (south)
    b.solid("path", t(dx - 0.05), t(y + d + 0.05), 0, t(dx + DOOR[1] + 0.05), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.8:
        b.cbox(t(dx + g.uniform(0.05, 0.25)), t(yy), 0, t(g.uniform(0.4, 0.5)), t(0.32), t(0.11), t(0.03), "stone",
               stage=0.1, tint=g.uniform(0.35, 0.65))
        yy += 0.42


@makes("milk", "straw")
def pen(b, rng):
    """East of the room: a pen of wattle hurdles, a gap to the yard; inside a goat tied to a post, its head at a hay
    rack (group 1: it nibbles), a three-legged stool behind it and a pail of milk under its udder."""
    x0, y0, x1, y1 = PEN
    g = random.Random(b.name.replace("_lod1", "") + " pen")
    CA.hurdles(b, [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y1), (x0 + 0.5, y1)), ((x0 + 1.0, y1), (x1, y1))], g)
    # The hay rack on two posts at the goat's head, the post it is tied to.
    rx, ry = TIED[0] + 0.7, TIED[1]
    b.prop("hay rack", t(rx - 0.08), t(ry - 0.3), 0, t(rx + 0.1), t(ry + 0.3), t(0.95))
    for dy in (-0.26, 0.26):
        b.log((t(rx), t(ry + dy), 0), (t(rx), t(ry + dy), t(0.95)), t(0.03), sides=6, stage=0.5, tint=0.4)
    b.box(t(rx - 0.06), t(ry - 0.26), t(0.5), t(0.14), t(0.52), t(0.04), "wood", stage=0.52, tint=0.5)  # its trough board
    for k in range(7 if b.detail else 0):  # its slats
        yy = ry - 0.21 + k * 0.07
        b.log((t(rx - 0.04), t(yy), t(0.54)), (t(rx + 0.06), t(yy), t(0.9)), t(0.008), sides=4, stage=0.55, tint=0.45)
    with b.making("straw"):  # the hay in it
        b.lathe(t(rx + 0.01), t(ry), t(0.54), [(t(0.05), 0), (t(0.07), t(0.2)), (t(0.0), t(0.3))], "hay",
                sides=10 if b.detail else 5, stage=0.95, tint=0.6, shape=lambda a: 1.0 + 1.9 * abs(math.sin(a)))
    b.prop("tied goat", t(TIED[0] - 0.42), t(TIED[1] - 0.2), 0, t(TIED[0] + 0.6), t(TIED[1] + 0.2), t(0.9))
    goat(b, TIED[0], TIED[1], ang=0.0, stage=1, coat=0.2, head_group=1)
    if b.detail:
        b.tube_path([(t(TIED[0] + 0.32), t(TIED[1] + 0.03), t(0.7)), (t(rx - 0.03), t(ry + 0.26), t(0.66))], t(0.008), "rope",
                    sides=4, stage=0.6)
    # The pail under the udder (a little to the goat's south, where the milker sits) and the stool behind it.
    px, py = TIED[0] - 0.14, TIED[1] + 0.33
    b.prop("milk pail", t(px - 0.12), t(py - 0.12), 0, t(px + 0.12), t(py + 0.12), t(0.24))
    with b.making("milk"):
        b.lathe(t(px), t(py), 0, [(t(0.09), 0), (t(0.11), t(0.22)), (t(0.1), t(0.22)), (t(0.09), t(0.17))], "wood",
                sides=16 if b.detail else 6, stage=0.95, tint=0.55, top="milk")
    if b.detail:  # two hoops on the staves
        for zz in (0.04, 0.17):
            r = 0.09 + 0.02 * zz / 0.22
            b.lathe(t(px), t(py), t(zz), [(t(r + 0.004), 0), (t(r + 0.006), t(0.012)), (t(r + 0.004), t(0.024))], "iron",
                    sides=16, stage=0.96, tint=0.4)
    sx, sy = TIED[0] - 0.12, TIED[1] + 0.62
    b.prop("stool", t(sx - 0.14), t(sy - 0.14), 0, t(sx + 0.14), t(sy + 0.14), t(0.32))
    b.lathe(t(sx), t(sy), t(0.27), [(t(0.0), 0), (t(0.13), t(0.0)), (t(0.13), t(0.04)), (t(0.0), t(0.045))], "wood",
            sides=14 if b.detail else 6, stage=0.6, tint=0.55)
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        b.log((t(sx + 0.11 * math.cos(a)), t(sy + 0.11 * math.sin(a)), t(0.005)), (t(sx + 0.06 * math.cos(a)),
              t(sy + 0.06 * math.sin(a)), t(0.27)), t(0.02), sides=5, stage=0.58, tint=0.45)


@makes("fire", "milk")
def cauldron(b, rng):
    """In front, east of the path: a bronze cauldron of milk on three hearth stones over a fire, a paddle stirring it
    as the curd sets (group 2: it goes once round the cauldron in the loop)."""
    cx, cy = CAULDRON
    b.prop("cauldron", t(cx - 0.42), t(cy - 0.42), 0, t(cx + 0.42), t(cy + 0.42), t(0.6))
    for k in range(3):  # the hearth stones
        a = 2 * math.pi * k / 3 + 0.4
        b.cbox(t(cx + 0.27 * math.cos(a) - 0.1), t(cy + 0.27 * math.sin(a) - 0.09), 0, t(0.2), t(0.18), t(0.2), t(0.03),
               "stone", stage=0.9, tint=rng.uniform(0.3, 0.6))
    for k in range(4 if b.detail else 2):  # the fire's logs under it
        a = 2 * math.pi * k / 4 + 0.2
        b.log((t(cx + 0.33 * math.cos(a)), t(cy + 0.33 * math.sin(a)), t(0.05)), (t(cx + 0.06 * math.cos(a)),
              t(cy + 0.06 * math.sin(a)), t(0.09)), t(0.032), sides=6, stage=0.9, tint=0.3)
    for k in range(5 if b.detail else 1):
        b.cbox(t(cx + rng.uniform(-0.12, 0.06)), t(cy + rng.uniform(-0.12, 0.06)), 0, t(0.06), t(0.06),
               t(rng.uniform(0.04, 0.08)), t(0.01), "embers", stage=0.95, tint=(0.3, 0.7)[k % 2])
    b.lathe(t(cx), t(cy), t(0.18), [(t(0.1), 0), (t(0.26), t(0.1)), (t(0.3), t(0.24)), (t(0.28), t(0.36)),
                                    (t(0.31), t(0.38)), (t(0.26), t(0.38)), (t(0.24), t(0.26))], "bronze",
            sides=24 if b.detail else 8, stage=0.92, tint=0.45)
    b.lathe(t(cx), t(cy), t(0.5), [(t(0.25), 0), (t(0.0), t(0.005))], "milk", sides=24 if b.detail else 8, stage=0.95)
    if not b.detail:
        b.log((t(cx + 0.1), t(cy), t(0.45)), (t(cx + 0.26), t(cy - 0.05), t(0.95)), t(0.02), sides=4, stage=0.95)
        return
    b.loop = 2
    b.log((t(cx + 0.1), t(cy), t(0.38)), (t(cx + 0.26), t(cy - 0.05), t(0.95)), t(0.016), sides=6, stage=0.95)
    b.box(t(cx + 0.07), t(cy - 0.03), t(0.36), t(0.06), t(0.06), t(0.12), "wood", stage=0.95)  # the blade
    b.loop = None


@makes("food", "reed")
def table(b, rng):
    """East of the cauldron: a table sloping to a spout, the curd draining in wicker baskets on it, whey running to a
    bowl under the spout."""
    x0, y0, x1, y1 = TABLE
    b.prop("draining table", t(x0), t(y0), 0, t(x1), t(y1), t(0.75))
    for x in (x0 + 0.06, x1 - 0.06):
        for y in (y0 + 0.06, y1 - 0.06):
            b.log((t(x), t(y), 0), (t(x), t(y), t(0.5 if x < 3.3 else 0.54)), t(0.025), sides=5, stage=0.6, tint=0.45)
    K.plate(b, [(x0, y0, 0.52), (x1, y0, 0.56), (x1, y1, 0.56), (x0, y1, 0.52)], (0, 0, 1), 0.04, "wood", stage=0.62,
            tint=0.55)  # its board, sloping west to the spout
    if b.detail:  # the rim that keeps the whey to the spout
        for (ax, ay), (bx, by) in (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y1), (x1, y1))):
            za, zb = 0.52 + 0.04 * (ax - x0) / (x1 - x0), 0.52 + 0.04 * (bx - x0) / (x1 - x0)
            b.log((t(ax), t(ay), t(za + 0.05)), (t(bx), t(by), t(zb + 0.05)), t(0.015), sides=4, stage=0.63, tint=0.5)
    b.prop("whey bowl", t(x0 - 0.23), t((y0 + y1) / 2 - 0.12), 0, t(x0 - 0.01), t((y0 + y1) / 2 + 0.12), t(0.12))
    b.lathe(t(x0 - 0.12), t((y0 + y1) / 2), 0, [(t(0.07), 0), (t(0.11), t(0.1)), (t(0.1), t(0.1)), (t(0.07), t(0.03))],
            "roof_tile", sides=14 if b.detail else 6, stage=0.95, tint=0.45)
    for k in range(4):  # the baskets, the curd in them
        cx, cy = x0 + 0.2 + k * 0.22, (y0 + y1) / 2 + (0.08 if k % 2 else -0.08)
        z = 0.52 + 0.04 * (cx - x0) / (x1 - x0) + 0.04
        with b.making("reed"):
            b.lathe(t(cx), t(cy), t(z), [(t(0.06), 0), (t(0.08), t(0.1)), (t(0.075), t(0.1)), (t(0.055), t(0.01))],
                    "thatch", sides=12 if b.detail else 5, stage=0.95, tint=0.45 + 0.05 * k)
        with b.making("food"):
            b.lathe(t(cx), t(cy), t(z + 0.01), [(t(0.0), t(0.06)), (t(0.07), t(0.06)), (t(0.074), t(0.085)),
                                                (t(0.0), t(0.1))], "cheese", sides=10 if b.detail else 5, stage=0.96,
                    tint=0.9)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def stock(b, rng):
    """West of the path: a rack of two shelves, a pair of cheese wheels on straw for each load waiting for the cart
    (up to 5: slot 0 loads 1-4 on the lower shelf, slot 1 the fifth on the upper; data/production.json
    storage_loads)."""
    x0, y0, x1, y1 = 0.08, 2.35, 0.76, 2.73
    b.prop("cheese rack", t(x0), t(y0), 0, t(x1), t(y1), t(0.9))
    for x in (x0 + 0.03, x1 - 0.03):
        for y in (y0 + 0.03, y1 - 0.03):
            b.log((t(x), t(y), 0), (t(x), t(y), t(0.88)), t(0.022), sides=5, stage=0.6, tint=0.45)
    for zz in (0.3, 0.68):
        b.box(t(x0), t(y0), t(zz - 0.03), t(x1 - x0), t(y1 - y0), t(0.03), "wood", stage=0.62, tint=0.5)
    code = __import__("bo_goods").code("cheese")
    spots = [(x0 + 0.1 + k * 0.16, 0.3) for k in range(4)] + [((x0 + x1) / 2, 0.68)]
    for k, (cx, zz) in enumerate(spots):
        b.store = (0, code, k + 1) if k < 4 else (1, code, 1)
        cy = (y0 + y1) / 2
        b.lathe(t(cx), t(cy), t(zz), [(t(0.075), 0), (t(0.08), t(0.005)), (t(0.0), t(0.01))], "straw", sides=8, stage=0.96,
                tint=0.5)  # the straw under them
        for j in range(2):  # a pair of wheels, one on the other, rinds a little darker
            z = zz + 0.01 + j * 0.06
            b.lathe(t(cx), t(cy), t(z), [(t(0.06), 0), (t(0.068), t(0.03)), (t(0.06), t(0.058)), (t(0.0), t(0.06))],
                    "cheese", sides=12 if b.detail else 6, stage=0.96, tint=0.55 + 0.15 * j)
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("milk", "food", "reed", "cloth", "plant", "straw")
def story(b, rng, name):
    """The south-east corner (x 3.0-3.9, y 3.05-3.9): "whey" curd hung in cloth bags from a pole over a tub, dripping;
    "pan" a small altar of the god of the herds with his pipes and a bowl of milk; "kids" a low pen of hurdles with
    two kids at a trough."""
    if name == "whey":
        for x in (3.05, 3.85):
            b.prop("bag post %.2f" % x, t(x - 0.03), t(3.47), 0, t(x + 0.03), t(3.53), t(1.0))
            b.log((t(x), t(3.5), 0), (t(x), t(3.5), t(1.0)), t(0.025), sides=6, stage=0.6, tint=0.45)
        b.prop("bag pole", t(3.02), t(3.47), t(1.0), t(3.88), t(3.53), t(1.06))
        b.log((t(3.02), t(3.5), t(1.025)), (t(3.88), t(3.5), t(1.025)), t(0.022), sides=6, stage=0.62, tint=0.5)
        b.prop("whey tub", t(3.1), t(3.3), 0, t(3.8), t(3.7), t(0.3))
        with b.making("milk"):  # the tub of whey under the bags
            b.lathe(t(3.45), t(3.5), 0, [(t(0.3), 0), (t(0.33), t(0.28)), (t(0.31), t(0.28)), (t(0.28), t(0.24))], "wood",
                    sides=18 if b.detail else 6, stage=0.6, tint=0.5, top="milk", shape=lambda a: 1.0 - 0.38 * abs(math.sin(a)))
        for k, x in enumerate((3.25, 3.45, 3.65)):  # three bags of curd in linen, tied to the pole
            b.prop("curd bag %d" % k, t(x - 0.08), t(3.42), t(0.55), t(x + 0.08), t(3.58), t(1.0))
            with b.making("cloth"):
                b.lathe(t(x), t(3.5), t(0.56), [(t(0.0), 0), (t(0.07), t(0.06)), (t(0.075), t(0.2)), (t(0.03), t(0.34)),
                                                (t(0.012), t(0.36)), (t(0.012), t(0.44)), (t(0.0), t(0.44))], "linen",
                        sides=12 if b.detail else 5, stage=0.95, tint=0.6, shape=lambda a: 1.0 + 0.08 * math.sin(3 * a))
    elif name == "pan":
        GR._altar(b, 3.15, 3.2)
        b.prop("pipes and bowl", t(3.2), t(3.25), t(0.78), t(3.62), t(3.52), t(1.0))
        bx, by = 3.27, 3.38  # the pan pipes: seven reeds bound side by side, longest at the left
        with b.making("reed"):
            for k in (range(7) if b.detail else (0, 3, 6)):
                L = 0.17 - 0.017 * k
                xx = bx + 0.022 * k
                b.log((t(xx), t(by), t(0.78)), (t(xx), t(by + 0.012), t(0.78 + L)), t(0.01), sides=6, stage=0.96, tint=0.55)
        if b.detail:
            b.box(t(bx - 0.015), t(by - 0.014), t(0.84), t(0.16), t(0.03), t(0.02), "rope", stage=0.97, tint=0.5)
        with b.making("milk"):
            b.lathe(t(3.5), t(3.38), t(0.78), [(t(0.04), 0), (t(0.09), t(0.05)), (t(0.085), t(0.05)), (t(0.035), t(0.01))],
                    "roof_tile", sides=14 if b.detail else 6, stage=0.96, tint=0.45, top="milk")
        with b.making("plant"):  # a pine branch laid at the altar's foot, the god's tree
            pts = [(t(3.12 + 0.56 * f), t(3.62), t(0.05 + 0.02 * math.sin(math.pi * f * 4))) for f in [i / 10 for i in range(11)]]
            b.tube_path(pts, t(0.03), "leaves", sides=5, stage=0.95, tint=0.25)
            b.prop("pine branch", t(3.08), t(3.58), 0, t(3.72), t(3.66), t(0.09))
    else:  # kids
        g = random.Random(b.name.replace("_lod1", "") + " kids")
        CA.hurdles(b, [((3.02, 3.1), (3.9, 3.1)), ((3.9, 3.1), (3.9, 3.9)), ((3.02, 3.1), (3.02, 3.9))], g, h=0.6,
                   name="kid hurdles")
        b.prop("kids' trough", t(3.12), t(3.2), 0, t(3.8), t(3.38), t(0.18))
        b.box(t(3.12), t(3.2), 0, t(0.68), t(0.18), t(0.16), "wood", stage=0.6, tint=0.45)
        with b.making("straw"):
            b.box(t(3.15), t(3.23), t(0.16), t(0.62), t(0.12), t(0.02), "hay", stage=0.95, tint=0.5)
        for k, (kx, ky, ang, coat) in enumerate(((3.25, 3.71, -1.4, 0.75), (3.65, 3.71, -1.75, 0.3))):
            b.prop("kid %d" % k, t(kx - 0.17), t(ky - 0.31), 0, t(kx + 0.17), t(ky + 0.17), t(0.58))
            goat(b, kx, ky, ang=ang, stage=0, s=0.6, coat=coat)


STORIES = {"whey": "twaróg: płócienne worki ze świeżym serem ociekające serwatką na drągu nad cebrem",
           "pan": "ołtarzyk Pana: ołtarz z fletnią i miską mleka, gałąź sosny u stóp",
           "kids": "koźlęta: niska zagroda z plecionek z dwojgiem koźląt przy korycie z sianem"}


def build(b, rng, story_name, wall):
    room(b, rng, wall)
    pen(b, rng)
    cauldron(b, rng)
    table(b, rng)
    stock(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 16)
    b.scaffold(height=t(3.0))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    px, py, pz = goat_pivot(TIED[0], TIED[1])
    pivot = Vector((t(px), -t(py), t(pz)))
    cx, cy = CAULDRON
    mid = Vector((t(cx), -t(cy), 0.0))

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        nib = 0.18 + 0.12 * (0.5 - 0.5 * math.cos(4 * math.pi * tt))  # the head dips to the rack twice a loop
        head = Matrix.Translation(pivot) @ Matrix.Rotation(-nib, 4, "Y") @ Matrix.Translation(-pivot)
        stir = Matrix.Translation(mid) @ Matrix.Rotation(2 * math.pi * tt, 4, "Z") @ Matrix.Translation(-mid)
        return {1: head, 2: stir}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("tied goat", "hay rack", "cauldron")
