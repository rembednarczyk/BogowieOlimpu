"""The horse ranch and its enclosure (Z:70-71, P:13-18; data/buildings.json, data/production.json; docs/STYL-BUDOWLI.md
ch. 46).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the ranch 4x4 by a road
with an enclosure 3x3 beside it on the side its rotation points to (S-004 "4x4+ 3x3"; its place by the ranch's first
row or column [ZAŁOŻENIE L-106], core/src/placement.cpp place_with_enclosure), 15 workers, a risk of fire; it takes
wheat (never from a granary), 50 units a horse, up to 400 units (L-106), 6 horses a year, up to 6 waiting, a horse
waiting eats 10 units a month; the horses go to a chariot factory, a horse trainer's stall or the hippodrome;
Poseidon sanctifies it. Pattern (S-008, eZeus buildings/ehorseranch.cpp and ehorseranchenclosure.cpp, analysis only):
the ranch with a work overlay and the wheat waiting shown by how much (8 stages by 100 units), the horses in the
enclosure as animals. The ancient stud (common knowledge: Xenophon on horsemanship): a stable of stalls with half
doors, the horses watered at a stone trough, grain in sacks, hay in racks, a paddock of rails.

The ranch (8 x 8 m): a long stable of whitewashed mudbrick under thatch (husbandry, R-018) across the back, its
three stable doors south to the yard; in the yard a stone trough with a bay horse drinking at it (the work loop: its
neck down and up, its tail swishing), the wheat in sacks on a pallet by the west door (slot 0, a sack each 100 units,
1-4), a hay rack, the path from the middle door to the road, the story in the south-east. The enclosure (6 x 6 m),
its own model the game sets beside the ranch with its gate towards it: a fence of posts and two rails, a hay rack
and a trough, the horses waiting (slot 0 horses 1-4, slot 1 horses 5-6).
"""
import math
import random

import bo_corral as CO
import bo_detail as D
import bo_growers as GR
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

# A horse's proportions (m, s = 1): a light Greek horse, some 1.45 m at the withers (common knowledge: the horses of
# the Parthenon frieze, small and fine-legged).
HORSE = dict(bz=1.06, L=0.8, Hu=0.26, Hd=0.33, W=0.27, root=(0.5, 0.12), legs=(0.47, 0.16), face=0.56)
# (owner 2026-11-30 on the cow: "a body as long as a cow's, not a deer's": a horse's chest as deep as its legs are
# long, some 0.65 m each, so it does not stand like an antelope)
STAND = ((0.98, 0.56), 0.95)  # the poll (along, up from the body's centre) and the face's tilt down, head up
GRAZE = ((1.22, -0.42), 1.45)  # the poll and tilt with the muzzle at the grass
COATS = (("horse_bay", "horsehair"), ("horse_grey", "horse_grey"), ("horse_chestnut", "horse_chestnut"))

STABLE = (0.4, 0.4, 7.2, 2.8)  # x, y, w, d of its walls (m)
WALL_Z, WALL_H = 0.3, 2.1
DOORS = (1.2, 3.3, 5.4)  # the stable doors, from the south wall's west end, 1.0 m wide
PATH = (3.75, 4.85)
TROUGH = (1.4, 4.9, 2.9, 5.35)  # x0, y0, x1, y1: a stone trough, the horse at its south side
DRINKER = (2.35, 6.0)  # the drinking horse's body's centre, heading north to the trough
SACKS = (0.55, 3.75)  # the wheat's pallet: its north-west corner
RACK = (6.1, 4.0)  # the hay rack's middle, along x
STORY = (6.55, 6.6)
# The horses being raised in the yard, more as the ranch is better staffed (owner 2026-12-02: "dodaj więcej koni
# zależnie od obłożenia"; slot 1, 1-3: boot.gd ranch_slots by its staffing): a grey mare west of the trough, a
# chestnut mare east of the path, a bay foal by the first. (x, y, heading, coat, graze, scale)
YARD = ((1.0, 6.85, -math.pi / 2, 1, 0.0, 0.9), (6.35, 4.95, math.pi, 2, 0.7, 0.9), (1.75, 7.05, -math.pi / 2 + 0.25, 0, 0.0, 0.58))
PERIOD = 6.0
STORIES = {"poseidon": "ołtarzyk Posejdona: ołtarz z brązowym konikiem i wieńcem, Posejdon uświęca stadninę",
           "chariot": "rydwan: lekki rydwan z dyszlem uniesionym na koźle, koło zdjęte do naprawy",
           "harness": "uprząż: stojak z uzdami, jarzmem i derkami"}


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


@makes("hide", "horn", "dark_flesh")
def horse(b, x, y, z=0.0, ang=0.0, s=1.0, coat="horse_bay", mane="horsehair", graze=0.0, neck_group=None,
          head_group=None, tail_group=None):
    """A horse standing (m; z its hooves, ang its heading from +x, (x, y) its body's centre), one animal
    (Builder.animal: it falls whole and dead in a ruin). Its anatomy (owner 2026-12-02: "popraw konie"; common
    knowledge, the Parthenon frieze's horses): a deep chest with the shoulder's slope, a round barrel, a rounded croup
    higher at the hip, the withers over the shoulders; an arched neck thick at its root, narrowing to the throat, its
    crest of mane falling to the right; a head of a broad flat cheek and jaw, a straight face narrowing to a soft
    muzzle with flared nostrils, small upright ears, a forelock; fine legs with their joints: the forearm and the
    knee, the gaskin and the hock bent back, slim cannons, round fetlocks, the pastern sloping forward to a round
    hoof of dark horn; a long tail of hair from a high dock to the hocks. A figurine of `coat` "bronze" is all
    bronze. `graze` 0 the head up, 1 the muzzle at the grass. The neck and mane in `neck_group`, the head in
    `head_group`, the tail in `tail_group`."""
    with b.animal():
        _horse(b, x, y, z, ang, s, coat, mane, graze, neck_group, head_group, tail_group)


def _horse(b, x, y, z, ang, s, coat, mane, graze, neck_group, head_group, tail_group):
    sh = HORSE
    statue = coat == "bronze"  # a votive figurine: all of bronze, no eyes or hooves of their own
    ca, sa = math.cos(ang), math.sin(ang)
    fwd, up, side = (ca, sa, 0.0), (0.0, 0.0, 1.0), (-sa, ca, 0.0)

    def at(u, v, h):  # along the horse, across it, height: to the plot (m)
        return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s, z + h * s)

    bz, L, W = sh["bz"], sh["L"], sh["W"]
    # The body: one smooth body whose section changes along it (three ellipsoids showed their seams, 2026-12-02): the
    # chest deep and the shoulders' slope in front, the round barrel, the croup rounded and a little higher at the
    # hip, the withers rising over the shoulders, the belly drawn up towards the flank.
    def bump(a, at_, w):
        return math.exp(-((a - at_) / w) ** 2)

    def body(a, e, f):  # a, e, f: the direction along, up, across (unit)
        up_ = 0.25 + 0.05 * bump(a, 0.55, 0.18) + 0.035 * bump(a, -0.62, 0.22)  # the withers, the croup
        down = 0.3 + 0.05 * bump(a, 0.45, 0.35) - 0.04 * bump(a, -0.45, 0.3)  # deep in the chest, drawn up at the flank
        wide = W * (0.9 + 0.12 * bump(a, -0.5, 0.35) + 0.06 * bump(a, 0.4, 0.3))  # the thighs and the shoulders
        hh = up_ if e > 0 else down
        n = 2.3
        return s / ((abs(a) / L) ** n + (abs(e) / hh) ** n + (abs(f) / wide) ** n) ** (1.0 / n)
    K.blob(b, at(0.0, 0.0, bz), fwd, up, side, body, coat, rings=24 if b.detail else 5, segs=32 if b.detail else 7,
           tint=0.5)
    # The legs: a smooth tube through each joint, thick in the forearm and the gaskin, the knee and the hock knobs,
    # the slim cannon, the round fetlock, the pastern sloping forward to the hoof.
    fl, dv0 = sh["legs"]
    lr = 0.05 * s
    for du, dv, hind in ((fl, dv0, False), (fl, -dv0, False), (-fl, dv0, True), (-fl, -dv0, True)):
        if hind:  # the gaskin down and back to the hock, the cannon down and a little forward
            path = [(du + 0.1, bz - 0.02), (du - 0.02, 0.78), (du - 0.1, 0.56), (du - 0.06, 0.32), (du - 0.04, 0.16),
                    (du - 0.02, 0.1), (du + 0.02, 0.05)]
            rad = [lr * 3.0, lr * 1.9, lr * 1.25, lr * 0.85, lr * 0.95, lr * 0.85, lr * 0.85]
        else:  # the forearm straight down to the knee, the cannon, the fetlock, the pastern forward
            path = [(du, bz - 0.04), (du + 0.01, 0.72), (du, 0.5), (du + 0.005, 0.44), (du + 0.01, 0.17),
                    (du + 0.03, 0.1), (du + 0.06, 0.05)]
            rad = [lr * 2.6, lr * 1.55, lr * 1.15, lr * 0.9, lr * 0.98, lr * 0.85, lr * 0.85]
        CO.limb(b, [at(u, dv, h) for u, h in path], rad, coat, tint=0.42, fine=b.detail)
        hx, hy, _ = at(path[-1][0] + 0.015, dv, 0.0)
        b.lathe(t(hx), t(hy), t(z), [(t(0.058 * s), 0), (t(0.052 * s), t(0.04 * s)), (t(0.045 * s), t(0.07 * s)),
                                     (t(0.0), t(0.08 * s))], coat if statue else "horn", sides=10 if b.detail else 4,
                stage=0.9, tint=0.15)
    # The tail: a high dock, the hair falling in a gentle wave to the hocks, full and tapering.
    b.loop = tail_group if b.detail else None
    tl = [at(-L - 0.02, 0.0, bz + 0.2), at(-L - 0.12, 0.0, bz + 0.1), at(-L - 0.17, 0.0, bz - 0.15),
          at(-L - 0.15, 0.02, bz - 0.4), at(-L - 0.13, 0.0, 0.42)]
    b.tube_path([tuple(t(c) for c in p) for p in tl], lambda f: t((0.06 - 0.035 * f) * s), mane,
                sides=8 if b.detail else 4, stage=0.9, tint=0.45)
    # The neck (neck_group): a tube along an arch from deep in the chest to the poll, thick at its root.
    b.loop = neck_group if b.detail else None
    (pu, pz), tilt = [tuple(STAND[0][k] + (GRAZE[0][k] - STAND[0][k]) * graze for k in range(2)),
                      STAND[1] + (GRAZE[1] - STAND[1]) * graze]
    r0 = (0.5, bz + 0.05)  # its root in the chest
    p1 = (pu - 0.05, bz + pz - 0.02)  # the throat under the poll
    mid = ((r0[0] + p1[0]) / 2 + 0.04 * (1 - graze), (r0[1] + p1[1]) / 2 + 0.08)  # the arch: higher, a little forward
    npts = []
    for k in range(7):
        f = k / 6
        u_ = (1 - f) ** 2 * r0[0] + 2 * (1 - f) * f * mid[0] + f * f * p1[0]
        h_ = (1 - f) ** 2 * r0[1] + 2 * (1 - f) * f * mid[1] + f * f * p1[1]
        npts.append(at(u_, 0.0, h_))
    nrad = [0.25 * s, 0.22 * s, 0.18 * s, 0.15 * s, 0.13 * s, 0.115 * s, 0.11 * s]
    CO.limb(b, npts, nrad, coat, tint=0.5, fine=b.detail)
    # The mane: a crest along the neck's top, its hair falling to the right; long strands over the right side.
    crest = [tuple(npts[k][j] + up[j] * nrad[k] * 0.9 + side[j] * 0.03 * s for j in range(3)) for k in range(1, 7)]
    b.tube_path([tuple(t(c) for c in p) for p in crest], lambda f: t((0.045 - 0.02 * f) * s), mane,
                sides=6 if b.detail else 3, stage=0.9, tint=0.4)
    # The head (head_group): the skull and the broad cheek at the top, the face straight down to the muzzle.
    b.loop = head_group if b.detail else None
    fu, fz = math.cos(tilt), -math.sin(tilt)
    hax = (ca * fu, sa * fu, fz)
    hup = (-ca * fz, -sa * fz, fu)
    poll = at(pu, 0.0, bz + pz)
    F = sh["face"]

    def on(along, upv, across):  # a point in the head's frame (m from the poll)
        return tuple(poll[k] + (hax[k] * along + hup[k] * upv + side[k] * across) * s for k in range(3))
    K.blob(b, on(F * 0.24, -0.04, 0.0), hax, hup, side,  # the skull and the jowl: broad, deep at the back
           lambda a, e, f: s / math.sqrt((a / (F * 0.3)) ** 2 + (e / 0.135) ** 2 + (f / 0.1) ** 2), coat,
           rings=10 if b.detail else 4, segs=14 if b.detail else 6, tint=0.5)
    K.blob(b, on(F * 0.7, 0.01, 0.0), hax, hup, side,  # the face and the muzzle: long, narrower, the nose straight
           lambda a, e, f: s / math.sqrt((a / (F * 0.36)) ** 2 + (e / (0.085 - 0.01 * max(a, 0) / F)) ** 2 +
                                         (f / 0.07) ** 2), coat, rings=10 if b.detail else 4, segs=12 if b.detail else 6,
           tint=0.52)
    if b.detail and not statue:
        K.blob(b, on(F * 0.98, 0.0, 0.0), hax, hup, side,
               lambda a, e, f: s / math.sqrt((a / 0.07) ** 2 + (e / 0.075) ** 2 + (f / 0.068) ** 2), "dark_flesh",
               rings=6, segs=10, tint=0.4)  # the soft dark muzzle
        for k in (-1, 1):
            K.blob(b, on(F * 1.02, 0.03, k * 0.035), hax, hup, side, lambda a, e, f: 0.016 * s, "dark_flesh",
                   rings=3, segs=5, tint=0.05)  # a nostril
            K.blob(b, on(F * 0.2, 0.05, k * 0.088), hax, hup, side, lambda a, e, f: 0.02 * s, "dark_flesh",
                   rings=4, segs=6, tint=0.1)  # an eye, on the side of the skull
            eb = on(-0.01, 0.06, k * 0.05)
            ed = _unit((hup[0] * 0.85 - hax[0] * 0.45 + side[0] * k * 0.25, hup[1] * 0.85 - hax[1] * 0.45 + side[1] * k * 0.25,
                        hup[2] * 0.85 - hax[2] * 0.45))
            ec = tuple(eb[j] + ed[j] * 0.065 * s for j in range(3))
            K.blob(b, ec, ed, hax, side, lambda a, e, f: s / math.sqrt((a / 0.075) ** 2 + (e / 0.024) ** 2 + (f / 0.032) ** 2),
                   coat, rings=5, segs=8, tint=0.45)  # an ear, upright and pointed
        K.blob(b, on(F * 0.1, 0.11, 0.0), hax, hup, side,
               lambda a, e, f: s / math.sqrt((a / 0.12) ** 2 + (e / 0.025) ** 2 + (f / 0.05) ** 2), mane,
               rings=4, segs=6, tint=0.4)  # the forelock
    b.loop = None


def neck_root(x, y, z=0.0, s=1.0):
    """The neck's root of a horse heading +x (m): the neck turns about it as it drinks."""
    return x + HORSE["root"][0] * s, y, z + (HORSE["bz"] + HORSE["root"][1]) * s


def drink_matrices(x, y, z, s, down):
    """The neck's and the head's matrices (Blender: y = -plot y) of a horse heading +x lowering its head to drink:
    the neck turns down about its root, the head follows."""
    from mathutils import Matrix, Vector
    px, py, pz = neck_root(x, y, z, s)
    root = Vector((t(px), -t(py), t(pz)))
    neck = Matrix.Translation(root) @ Matrix.Rotation(-0.7 * down, 4, "Y") @ Matrix.Translation(-root)
    qx, qz = x + STAND[0][0] * s, z + (HORSE["bz"] + STAND[0][1]) * s
    poll = neck @ Vector((t(qx), -t(y), t(qz)))
    head = Matrix.Translation(poll) @ Matrix.Rotation(0.35 * down, 4, "Y") @ Matrix.Translation(-poll) @ neck
    return neck, head


def stable(b, rng, wall):
    """The stable across the back: whitewashed mudbrick on its footing under thatch, three stable doors south, a
    window east; the path from the middle door to the road."""
    x, y, w, d = STABLE
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.38, plaster="plaster",
         doors=[("s", at, 1.0, 1.9) for at in DOORS], windows=[("e", "mid", 0.5, 0.8, 0.5)])
    D.thatch_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.9 * D.ROOF_STEEP, rng, hip=0.3, overhang=0.3)
    px0, px1 = PATH
    b.solid("path", t(px0), t(y + d + 0.05), 0, t(px1), t(7.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 7.75:
        for cx in (px0 + g.uniform(0.03, 0.08), px0 + 0.55 + g.uniform(0.0, 0.04)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.44, 0.48)), t(0.4), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.48


def stone_trough(b, x0, y0, x1, y1, h=0.5, name="trough"):
    """A trough of stone slabs, water in it."""
    b.prop(name, t(x0), t(y0), 0, t(x1), t(y1), t(h))
    T = 0.14
    b.cbox(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(0.14), t(0.01), "stone", stage=0.6, tint=0.5)  # its bottom
    for (bx, by, bw, bd) in ((x0, y0, x1 - x0, T), (x0, y1 - T, x1 - x0, T), (x0, y0 + T, T, y1 - y0 - 2 * T),
                             (x1 - T, y0 + T, T, y1 - y0 - 2 * T)):
        b.cbox(t(bx), t(by), t(0.14), t(bw), t(bd), t(h - 0.14), t(0.01), "stone", stage=0.6, tint=0.45)
    with b.making("water"):
        b.box(t(x0 + T), t(y0 + T), t(0.14), t(x1 - x0 - 2 * T), t(y1 - y0 - 2 * T), t(h - 0.22), "water", stage=0.95)


@makes("water")
def yard(b, rng):
    """The trough with the bay horse drinking at it (the work loop: groups 1 the neck, 2 the head, 3 the tail)."""
    stone_trough(b, *TROUGH)
    hx, hy = DRINKER
    b.prop("horse", t(hx - 0.32), t(TROUGH[3] + 0.02), 0, t(hx + 0.32), t(hy + 0.95), t(1.75))
    b.prop("horse's head", t(hx - 0.2), t(hy - 1.3), t(0.85), t(hx + 0.2), t(TROUGH[3] + 0.02), t(1.75))  # over the
    # trough's water (its top at 0.5 m)
    horse(b, hx, hy, ang=-math.pi / 2, s=0.95, neck_group=1, head_group=2, tail_group=3)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def yard_horses(b, rng):
    """The mares and the foal in the yard, by the staffing (slot 1, 1-3)."""
    code = __import__("bo_goods").code("wheat")
    for k, (hx, hy, ang, coat, graze, sc) in enumerate(YARD):
        b.store = (1, code, k + 1)
        c, m = COATS[coat]
        horse(b, hx, hy, ang=ang, s=sc, coat=c, mane=m, graze=graze)
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth")
def wheat(b, rng):
    """The wheat by the west door: sacks on a pallet, a sack each 100 units (slot 0, 1-4; eZeus shows the wheat
    waiting by the 100 units)."""
    x0, y0 = SACKS
    b.prop("pallet", t(x0), t(y0), 0, t(x0 + 1.3), t(y0 + 0.95), t(0.1))
    for k in range(3):
        b.box(t(x0), t(y0 + 0.05 + k * 0.4), 0, t(1.3), t(0.1), t(0.06), "wood", stage=0.5, tint=0.4)
    b.box(t(x0), t(y0), t(0.06), t(1.3), t(0.95), t(0.04), "wood", stage=0.52, tint=0.5)
    code = __import__("bo_goods").code("wheat")
    for k, (cx, cy) in enumerate(((x0 + 0.33, y0 + 0.25), (x0 + 0.97, y0 + 0.25), (x0 + 0.33, y0 + 0.7),
                                  (x0 + 0.97, y0 + 0.7))):
        b.store = (0, code, k + 1)  # four sacks standing on the pallet, two by two
        D.sack(b, cx, cy, scale=0.95, stage=0.95, rng=random.Random("sack %d" % k), name="wheat sack %d" % k, z=0.1)
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("straw")
def hay_rack(b, rng, x=None, y=None, name="hay rack", along="x"):
    """A hay rack: two trestle legs at each end, slats in a V, hay heaped in it."""
    x = RACK[0] if x is None else x
    y = RACK[1] if y is None else y
    L = 1.3
    ux, uy = (1.0, 0.0) if along == "x" else (0.0, 1.0)
    vx, vy = uy, ux
    b.prop(name, t(x - ux * L / 2 - vx * 0.32), t(y - uy * L / 2 - vy * 0.32), 0, t(x + ux * L / 2 + vx * 0.32),
           t(y + uy * L / 2 + vy * 0.32), t(1.2))
    for e in (-1, 1):  # the legs
        ex, ey = x + ux * e * (L / 2 - 0.05), y + uy * e * (L / 2 - 0.05)
        for s_ in (-1, 1):
            b.log((t(ex + vx * s_ * 0.25), t(ey + vy * s_ * 0.25), t(0.02)), (t(ex), t(ey), t(1.1)), t(0.03),
                  sides=6 if b.detail else 3, stage=0.5)
    for s_ in (-1, 1):  # the V of slats: two rails, slats between
        for zz, off in ((1.0, 0.28), (0.55, 0.06)):
            b.log((t(x - ux * L / 2 + vx * s_ * off), t(y - uy * L / 2 + vy * s_ * off), t(zz)),
                  (t(x + ux * L / 2 + vx * s_ * off), t(y + uy * L / 2 + vy * s_ * off), t(zz)), t(0.025),
                  sides=6 if b.detail else 3, stage=0.55)
    # The hay (owner 2026-12-02: "popraw siano w koźle"; as the horse stall's, 2026-11-29: loose and stalky): a lumpy
    # mound filling the V and heaped over its rails, straws sticking out all over it, ends hanging through the slats,
    # a little pulled out and dropped under the rack.
    g = random.Random(b.name.replace("_lod1", "") + " " + name)
    ph = g.uniform(0, 6.28)
    cz = 0.92

    def hay(a, e, f):  # a, e, f: along, up, across (unit)
        lump = 1.0 + 0.09 * math.sin(6 * a + ph) * math.cos(4 * f) + 0.06 * math.sin(9 * f + 3 * a + ph)
        v_ = 1.0 - 0.35 * max(0.0, -e)  # narrower to the bottom of the V
        return lump / math.sqrt((a / (L / 2 - 0.03)) ** 2 + (e / 0.24) ** 2 + (f / (0.27 * v_)) ** 2)
    K.blob(b, (x, y, cz), (ux, uy, 0.0), (0.0, 0.0, 1.0), (vx, vy, 0.0), hay, "hay", rings=10 if b.detail else 3,
           segs=16 if b.detail else 5, tint=0.6)
    if not b.detail:
        return
    for k in range(70):  # straws over the mound, their ends lifting from it
        a = g.uniform(-1.0, 1.0)
        e = g.uniform(-0.2, 1.0)
        f = g.choice((-1, 1)) * math.sqrt(max(0.0, 1.0 - a * a * 0.5 - e * e * 0.5))
        rr = hay(a, e, f) * 0.98
        n_ = math.sqrt(a * a + e * e + f * f) or 1.0
        da, de, df = a / n_, e / n_, f / n_
        px = x + ux * da * rr + vx * df * rr
        py = y + uy * da * rr + vy * df * rr
        pz = cz + de * rr
        ln = g.uniform(0.07, 0.16)
        tip = (px + (ux * g.uniform(-1, 1) + vx * df) * ln, py + (uy * g.uniform(-1, 1) + vy * df) * ln,
               pz + (de * 0.6 + g.uniform(-0.2, 0.4)) * ln)
        b.strand(K._tiles((px, py, pz)), K._tiles(tip), t(0.012), "hay", stage=0.95, tint=g.uniform(0.6, 0.95))
    for k in range(18):  # ends hanging down through the slats on both sides
        e_ = g.choice((-1, 1))
        along = g.uniform(-L / 2 + 0.1, L / 2 - 0.1)
        px, py = x + ux * along + vx * e_ * 0.2, y + uy * along + vy * e_ * 0.2
        b.strand(K._tiles((px, py, 0.8)), K._tiles((px + vx * e_ * 0.06, py + vy * e_ * 0.06, g.uniform(0.55, 0.68))),
                 t(0.012), "hay", stage=0.95, tint=g.uniform(0.6, 0.9))
    for k in range(22):  # pulled out and dropped under it
        a = g.uniform(0, 2 * math.pi)
        rx, ry = x + ux * g.uniform(-L / 2, L / 2) + vx * g.uniform(-0.25, 0.25), y + uy * g.uniform(-L / 2, L / 2) + \
            vy * g.uniform(-0.25, 0.25)
        ln = g.uniform(0.1, 0.22)
        b.strand(K._tiles((rx, ry, 0.012)), K._tiles((rx + math.cos(a) * ln, ry + math.sin(a) * ln, 0.012)), t(0.012),
                 "hay", stage=0.95, tint=g.uniform(0.6, 0.9))


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth", "hide")
def story(b, rng, name):
    """The south-east corner (x 5.4-7.9, y 5.6-7.9)."""
    sx, sy = STORY
    if name == "poseidon":  # Poseidon's altar, a bronze horse on it and a wreath
        GR._altar(b, sx - 0.25, sy - 0.18)
        b.prop("bronze horse", t(sx - 0.28), t(sy - 0.1), t(0.78), t(sx + 0.3), t(sy + 0.1), t(1.25))
        horse(b, sx + 0.02, sy, z=0.78, s=0.25, coat="bronze", mane="bronze")
    elif name == "chariot":  # a Greek chariot unhitched, its pole resting on a trestle
        chariot(b, sx - 0.95, sy + 0.1)
    else:  # harness: a rack with bridles, a yoke and horse cloths
        b.prop("harness rack", t(sx - 0.7), t(sy - 0.15), 0, t(sx + 0.7), t(sy + 0.3), t(1.5))
        for e in (-1, 1):
            b.box(t(sx + e * 0.6 - 0.04), t(sy - 0.04), 0, t(0.08), t(0.08), t(1.45), "wood", stage=0.6, tint=0.45)
        b.log((t(sx - 0.62), t(sy), t(1.35)), (t(sx + 0.62), t(sy), t(1.35)), t(0.03), sides=6, stage=0.62)
        b.log((t(sx - 0.62), t(sy), t(0.85)), (t(sx + 0.62), t(sy), t(0.85)), t(0.03), sides=6, stage=0.62)
        for k, bx in enumerate((sx - 0.35, sx - 0.05)):  # bridles hung over the top bar: a loop of strap and its bit
            pts = [(bx + 0.12 * math.sin(a), sy + 0.04, 1.35 - 0.3 * (1 - math.cos(a))) for a in
                   [math.pi * i / 8 for i in range(-8, 9)]]
            b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in pts], t(0.008), "hide", sides=4, stage=0.95)
            b.box(t(bx - 0.06), t(sy + 0.03), t(0.73), t(0.12), t(0.02), t(0.02), "iron", stage=0.95)
        b.tube_path([(t(sx + 0.15), t(sy + 0.06), t(0.88)),  # the yoke over the lower bar, bent (t(sx + 0.3), t(sy + 0.06), t(0.95)),
                     (t(sx + 0.45), t(sy + 0.06), t(0.88))], t(0.035), "wood", sides=6, stage=0.95, tint=0.4)
        b.cbox(t(sx + 0.1), t(sy - 0.1), t(1.15), t(0.45), t(0.25), t(0.22), t(0.04), "scarlet_cloth", stage=0.95)  # a cloth


def wheel(b, cx, wy, cz, r, out):
    """A chariot wheel standing in the plane y = `wy` (m), its axle at height `cz` (owner 2026-12-02, a picture of a
    chariot: "popraw rydwan"): ten spokes swelling towards a big nave, a broad felloe with a band of bronze round
    its face and bronze studs, the nave with a bronze cap and a ring of petals, its outer end `out` (+1 or -1)."""
    def ring(rad, y_, part, th, sides, tint):
        pts = [(cx + rad * math.cos(2 * math.pi * i / 40), y_, cz + rad * math.sin(2 * math.pi * i / 40)) for i in range(41)]
        b.tube_path([tuple(t(c) for c in p) for p in pts], t(th), part, sides=sides, stage=0.95, tint=tint)
    ring(r - 0.035, wy, "wood", 0.04, 8 if b.detail else 4, 0.4)  # the felloe, broad
    if b.detail:
        for e in (-1, 1):  # the bronze band on each face of the felloe
            ring(r - 0.035, wy + e * 0.032, "bronze", 0.012, 5, 0.55)
        wave = [(cx + (r - 0.035 + 0.012 * math.sin(2 * math.pi * 16 * k / 160)) * math.cos(2 * math.pi * k / 160),
                 wy + out * 0.041, cz + (r - 0.035 + 0.012 * math.sin(2 * math.pi * 16 * k / 160)) * math.sin(2 * math.pi * k / 160))
                for k in range(161)]  # a running wave of gilt round the felloe's face
        b.tube_path([tuple(t(c) for c in p) for p in wave], t(0.005), "bronze", sides=4, stage=0.96, tint=0.6)
        for k in range(20):  # studs round it
            a = 2 * math.pi * (k + 0.5) / 20
            px, pz = cx + (r - 0.035) * math.cos(a), cz + (r - 0.035) * math.sin(a)
            K.blob(b, (px, wy + out * 0.042, pz), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.011, "bronze",
                   rings=3, segs=5, tint=0.6)
    for k in range(10 if b.detail else 4):  # the spokes, swelling to the nave
        a = 2 * math.pi * k / (10 if b.detail else 4)
        b.tube_path([(t(cx + 0.09 * math.cos(a)), t(wy), t(cz + 0.09 * math.sin(a))),
                     (t(cx + (r - 0.07) * math.cos(a)), t(wy), t(cz + (r - 0.07) * math.sin(a)))],
                    lambda f: t(0.026 - 0.012 * f), "wood", sides=6 if b.detail else 3, stage=0.95, tint=0.45)
    K.revolve(b, (cx, wy - 0.15, cz), (0.0, 1.0, 0.0), [(0.04, 0.0), (0.08, 0.06), (0.1, 0.15), (0.08, 0.24),
                                                       (0.04, 0.3)], "wood", sides=14 if b.detail else 5, stage=0.95,
              tint=0.3)  # the nave
    K.revolve(b, (cx, wy + out * 0.15, cz), (0.0, float(out), 0.0), [(0.045, 0.0), (0.05, 0.03), (0.0, 0.07)],
              "bronze", sides=12 if b.detail else 4, stage=0.96, tint=0.55)  # its bronze cap
    if b.detail:
        for k in range(12):  # a rosette of petals round the cap, on the nave's face, out over the spokes' roots
            a = 2 * math.pi * k / 12
            c0 = (cx + 0.1 * math.cos(a), wy + out * 0.09, cz + 0.1 * math.sin(a))
            K.blob(b, c0, (math.cos(a), 0, math.sin(a)), (0, float(out), 0), (-math.sin(a), 0, math.cos(a)),
                   lambda u, v, w: 1.0 / math.sqrt((u / 0.06) ** 2 + (v / 0.012) ** 2 + (w / 0.022) ** 2), "bronze",
                   rings=3, segs=6, tint=0.5)
        b.tube_path([(t(cx), t(wy + out * 0.2), t(cz + 0.06)), (t(cx), t(wy + out * 0.2), t(cz - 0.06))], t(0.008),
                    "bronze", sides=4, stage=0.96)  # the linchpin


@makes("hide")
def chariot(b, ax, ay, r=0.45, wheels=True, pole=True, trestle=True, props=True, cz=None):
    """A chariot (owner 2026-12-02: "popraw rydwan na faktyczny rydwan grecki - szczegółowy", then a picture): two
    wheels of ten spokes on an axle under the car; the car a D in plan, its body closed, painted sea blue with a vine
    of gilt bronze along it, high and rounded in front and falling along the sides to the open back, its edge bound
    in bronze, a hand hoop rising at each back corner; a floor of woven thongs; a long straight pole from under the
    car's front, ringed with bronze, to the yoke with its two rings for the reins and a ram's head finial, resting on
    a trestle. (ax, ay) the axle's middle (m), heading +x. A car being built (the chariot works, ch. 47): no
    `wheels`, no `pole`, its axle at `cz`; `props` False: the caller boxes it (a chariot tipped up)."""
    cz = r + 0.04 if cz is None else cz  # the axle's height: the felloe clear of the ground
    track = 0.66
    depth, half = 0.62, 0.48
    fz = cz + 0.08  # the floor's top
    if props:
        b.prop("chariot", t(ax - r - 0.06), t(ay - track - 0.25), 0, t(ax + 0.66), t(ay + track + 0.25), t(1.22))
    if wheels:
        b.log((t(ax), t(ay - track - 0.22), t(cz)), (t(ax), t(ay + track + 0.22), t(cz)), t(0.035),
              sides=8 if b.detail else 4, stage=0.6, tint=0.4)  # the axle
        for e in (-1, 1):
            wheel(b, ax, ay + e * track, cz, r, e)
    x0 = ax - 0.18  # the car's open back

    def edge(f):  # the D's outline from the back left (f 0) round the front to the back right (f 1)
        a = -math.pi / 2 + math.pi * f
        return x0 + depth * math.cos(a), ay + half * math.sin(a)

    def top(f):  # the body's top: high and rounded in front, falling along the sides
        return fz + 0.18 + 0.5 * math.sin(math.pi * f) ** 1.3
    n = 24 if b.detail else 8
    rim = [edge(i / n) for i in range(n + 1)]
    # The floor: a frame and woven thongs.
    b.tube_path([(t(px), t(py), t(fz)) for px, py in rim], t(0.022), "wood", sides=6 if b.detail else 3, stage=0.62,
                tint=0.45)
    b.log((t(x0), t(ay - half), t(fz)), (t(x0), t(ay + half), t(fz)), t(0.022), sides=6, stage=0.62)
    for k in range(9 if b.detail else 2):
        yy = ay - half + 0.08 + k * (2 * half - 0.16) / 8
        xm = x0 + depth * math.sqrt(max(0.0, 1 - ((yy - ay) / half) ** 2))
        b.box(t(x0), t(yy - 0.014), t(fz - 0.012), t(xm - x0 - 0.02), t(0.028), t(0.012), "hide", stage=0.63, tint=0.35)
    # The body: painted boards round the D from the floor to its top line.
    for i in range(n):
        (xa, ya), (xb, yb) = rim[i], rim[i + 1]
        za, zb = top(i / n), top((i + 1) / n)
        mx, my = (xa + xb) / 2, (ya + yb) / 2
        h = (za + zb) / 2 - fz
        ln = math.hypot(xb - xa, yb - ya) or 1e-6
        nx, ny = (yb - ya) / ln, -(xb - xa) / ln  # outward
        b.obox((t(mx), t(my), t(fz + h / 2)), (t((xb - xa) / 2 * 1.04), t((yb - ya) / 2 * 1.04), 0), (0, 0, t(h / 2)),
               (t(nx * 0.012), t(ny * 0.012), 0), "painted_wood", stage=0.65, tint=0.5)
    # The bronze edge along the body's top and round its foot.
    toppts = [(rim[i][0], rim[i][1], top(i / n)) for i in range(n + 1)]
    b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in toppts], t(0.024), "bronze", sides=6 if b.detail else 3,
                stage=0.66, tint=0.55)
    if b.detail:
        b.tube_path([(t(px), t(py), t(fz + 0.04)) for px, py in rim], t(0.016), "bronze", sides=5, stage=0.66, tint=0.5)
        # The ornament (owner 2026-12-02: "więcej zdobień jak na zdjęciu"): gilt bronze laid on the blue body, two
        # running vines with tendrils curling into spirals and leaves, rosettes on the front, volutes at the top.
        def on(f, hfrac, out=0.017):  # a point on the body's outside: along the D (f 0-1), up it (0 floor, 1 top)
            a = -math.pi / 2 + math.pi * f
            px, py = x0 + depth * math.cos(a), ay + half * math.sin(a)
            nx, ny = math.cos(a) * half, math.sin(a) * depth  # the outward normal of the ellipse
            nn = math.hypot(nx, ny) or 1.0
            return (px + nx / nn * out, py + ny / nn * out, fz + 0.03 + (top(f) - fz - 0.06) * hfrac)

        def scroll(f0, h0, size, turn, way):  # a spiral curling from (f0, h0) on the body
            pts = []
            for k in range(13):
                u = k / 12
                rr = size * (1 - 0.85 * u)
                a = way * 2 * math.pi * turn * u
                pts.append(on(f0 + rr * math.cos(a) / 2.2, h0 + rr * math.sin(a) * 2.2))
            b.tube_path([tuple(t(c) for c in p) for p in pts], t(0.0055), "bronze", sides=4, stage=0.67, tint=0.6)
        for row, (h0, amp, ph) in enumerate(((0.33, 0.1, 0.0), (0.7, 0.08, math.pi))):
            m = 72
            vine = [on(0.04 + 0.92 * k / m, h0 + amp * math.sin(2 * math.pi * 7 * k / m + ph)) for k in range(m + 1)]
            b.tube_path([tuple(t(c) for c in p) for p in vine], t(0.0075), "bronze", sides=4, stage=0.67, tint=0.55)
            for k in range(14):  # a tendril at every crest and trough, curling away from the stem
                f0 = 0.04 + 0.92 * (k + 0.5) / 14
                up_ = 1 if k % 2 == 0 else -1
                scroll(f0, h0 + up_ * (amp + 0.05), 0.045, 1.25, up_)
                lf = on(f0 + 0.02, h0 - up_ * 0.02, 0.02)  # a leaf against the stem
                a = -math.pi / 2 + math.pi * f0
                K.blob(b, lf, (math.cos(a + math.pi / 2), math.sin(a + math.pi / 2), 0.4 * up_), (0, 0, 1),
                       (math.cos(a), math.sin(a), 0), lambda u, v, w: 1.0 / math.sqrt((u / 0.03) ** 2 + (v / 0.014) ** 2 +
                                                                                   (w / 0.006) ** 2), "bronze",
                       rings=3, segs=6, tint=0.6)
        for f0, size in ((0.5, 0.075), (0.3, 0.05), (0.7, 0.05)):  # rosettes on the front
            c = on(f0, 0.52, 0.02)
            a = -math.pi / 2 + math.pi * f0
            nrm, tng = (math.cos(a), math.sin(a), 0.0), (-math.sin(a), math.cos(a), 0.0)
            K.blob(b, c, tng, (0, 0, 1), nrm, lambda u, v, w: size * 0.3, "bronze", rings=4, segs=8, tint=0.65)
            for k in range(8):
                q = 2 * math.pi * k / 8
                pc = tuple(c[j] + (tng[j] * math.cos(q) + (0, 0, 1)[j] * math.sin(q)) * size * 0.62 for j in range(3))
                K.blob(b, pc, tuple(tng[j] * math.cos(q) + (0, 0, 1)[j] * math.sin(q) for j in range(3)), nrm,
                       tuple(tng[j] * -math.sin(q) + (0, 0, 1)[j] * math.cos(q) for j in range(3)),
                       lambda u, v, w: 1.0 / math.sqrt((u / (size * 0.38)) ** 2 + (v / 0.008) ** 2 + (w / (size * 0.17)) ** 2),
                       "bronze", rings=3, segs=6, tint=0.55)
        for f0, way in ((0.03, 1), (0.97, -1), (0.5, 1)):  # volutes curling over the top edge
            scroll(f0, 0.96, 0.06, 1.5, way)
    for e in (0, n):  # the hand hoops rising at the back corners
        px, py = rim[e]
        side = -1 if e == 0 else 1
        hp = [(px, py, top(e / n)), (px - 0.08, py + side * 0.02, top(e / n) + 0.22),
              (px + 0.12, py + side * 0.03, top(e / n) + 0.3), (px + 0.28, py + side * 0.01, top(0.25) - 0.02)]
        b.tube_path([tuple(t(c) for c in p) for p in hp], t(0.018), "bronze", sides=6 if b.detail else 3, stage=0.66,
                    tint=0.5)
    if not pole:
        return
    # The pole: straight from under the car's front to the yoke, a little up, bronze rings along it.
    p0 = (x0 + depth - 0.05, ay, fz - 0.04)
    p1 = (ax + 2.1, ay, fz + 0.16)
    if props:
        b.prop("chariot pole", t(ax + 0.66), t(ay - 0.3), 0, t(ax + 2.25), t(ay + 0.3), t(fz + 0.4))  # with the yoke and
    # the trestle it rests on
    b.tube_path([tuple(t(c) for c in p0), tuple(t(c) for c in p1)], lambda f: t(0.035 - 0.008 * f), "wood",
                sides=8 if b.detail else 4, stage=0.66, tint=0.45)
    for f in ((0.3, 0.55, 0.8) if b.detail else ()):
        c = tuple(p0[k] + (p1[k] - p0[k]) * f for k in range(3))
        K.revolve(b, (c[0] - 0.02, c[1], c[2]), (1.0, 0.0, (p1[2] - p0[2]) / (p1[0] - p0[0])),
                  [(0.042, 0.0), (0.042, 0.04)], "bronze", sides=10, stage=0.67, tint=0.55)
    if b.detail:  # a gilt band wound round the pole between its rings
        hel = []
        for k in range(121):
            f = 0.08 + 0.8 * k / 120
            c = [p0[j] + (p1[j] - p0[j]) * f for j in range(3)]
            a_ = 2 * math.pi * 9 * k / 120
            rr = 0.036 - 0.008 * f
            hel.append((c[0], c[1] + rr * math.cos(a_), c[2] + rr * math.sin(a_)))
        b.tube_path([tuple(t(q) for q in p) for p in hel], t(0.005), "bronze", sides=4, stage=0.67, tint=0.6)
    yx = p1[0] - 0.12
    yz = p0[2] + (p1[2] - p0[2]) * (yx - p0[0]) / (p1[0] - p0[0])
    b.tube_path([(t(yx), t(ay - 0.26), t(yz + 0.03)), (t(yx), t(ay), t(yz + 0.04)), (t(yx), t(ay + 0.26), t(yz + 0.03))],
                t(0.022), "wood", sides=6 if b.detail else 3, stage=0.67, tint=0.35)  # the yoke across it
    if b.detail:
        for e in (-1, 1):  # the rings for the reins on the yoke
            c = (yx, ay + e * 0.15, yz + 0.1)
            pts = [(c[0] + 0.05 * math.cos(2 * math.pi * k / 12), c[1], c[2] + 0.05 * math.sin(2 * math.pi * k / 12))
                   for k in range(13)]
            b.tube_path([tuple(t(q) for q in p) for p in pts], t(0.007), "bronze", sides=4, stage=0.68)
        # The finial: a ram's head of bronze at the pole's end, its horns curling back.
        K.blob(b, (p1[0] + 0.05, ay, p1[2] + 0.02), (1, 0, 0.3), (0, 0, 1), (0, 1, 0),
               lambda u, v, w: 1.0 / math.sqrt((u / 0.07) ** 2 + (v / 0.045) ** 2 + (w / 0.04) ** 2), "bronze", rings=5,
               segs=8, tint=0.6)
        for e in (-1, 1):
            hp = [(p1[0] + 0.03 + 0.04 * math.cos(a), ay + e * (0.035 + 0.01 * a), p1[2] + 0.05 + 0.035 * math.sin(a))
                  for a in [k * 0.7 for k in range(9)]]
            b.tube_path([tuple(t(q) for q in p) for p in hp], t(0.009), "bronze", sides=4, stage=0.68)
    if not trestle:
        return
    tx = ax + 1.65  # the trestle under the pole
    tz = p0[2] + (p1[2] - p0[2]) * (tx - p0[0]) / (p1[0] - p0[0]) - 0.035
    for k in (-1, 1):
        b.log((t(tx - 0.12), t(ay + k * 0.17), t(0.02)), (t(tx), t(ay), t(tz)), t(0.022), sides=5, stage=0.6)
        b.log((t(tx + 0.12), t(ay + k * 0.17), t(0.02)), (t(tx), t(ay), t(tz)), t(0.022), sides=5, stage=0.6)


def build(b, rng, story_name, wall):
    stable(b, rng, wall)
    yard(b, rng)
    yard_horses(b, rng)
    wheat(b, rng)
    hay_rack(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 30)
    b.scaffold(height=t(3.6))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    hx, hy = DRINKER
    s = 0.95
    side = Vector((1.0, 0.0, 0.0))  # heading north: the horse's left is west, its right east; the neck bows about x
    root = Vector((t(hx), -t(hy - HORSE["root"][0] * s), t((HORSE["bz"] + HORSE["root"][1]) * s)))
    poll0 = Vector((t(hx), -t(hy - STAND[0][0] * s), t((HORSE["bz"] + STAND[0][1]) * s)))
    tail = Vector((t(hx), -t(hy + (HORSE["L"] - 0.03) * s), t((HORSE["bz"] + HORSE["Hu"] * 0.7) * s)))

    def pose(time):  # down to the water in 1.5 s, drinks 2.5 s, up in 1.2 s, looks about 0.8 s
        u = time % PERIOD
        ease = lambda v: v * v * (3 - 2 * v)
        down = ease(min(1.0, u / 1.5)) if u < 4.0 else (1.0 - ease(min(1.0, (u - 4.0) / 1.2)))
        if 1.5 < u < 4.0:
            down += 0.04 * math.sin((u - 1.5) * 9.0)
        neck = Matrix.Translation(root) @ Matrix.Rotation(-0.75 * down, 4, side) @ Matrix.Translation(-root)
        p2 = neck @ poll0
        head = Matrix.Translation(p2) @ Matrix.Rotation(-0.25 * down, 4, side) @ Matrix.Translation(-p2) @ neck
        sw = 0.35 * math.sin(2 * math.pi * 2 * u / PERIOD)
        tl = Matrix.Translation(tail) @ Matrix.Rotation(sw, 4, "Z") @ Matrix.Translation(-tail)
        return {1: neck, 2: head, 3: tl}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("horse", "horse's head", "trough")


# The enclosure (6 x 6 m): its gate west (towards the ranch when the enclosure is east of it; the game turns it so
# the gate faces the ranch), a fence of posts and two rails, a hay rack, a trough, up to six horses waiting.
PADDOCK = ((1.75, 1.45, 0.25, 0, 0.0), (4.35, 1.35, 3.0, 1, 1.0), (1.8, 4.6, -0.35, 2, 1.0), (4.45, 4.4, 3.45, 0, 0.0),
           (3.25, 3.0, 1.75, 1, 0.6), (3.0, 5.35, 0.05, 2, 0.0))  # x, y, heading, coat, graze; the 5th and 6th slot 1


def enclosure(b, rng):
    """The fence: posts every 1.5 m inset 10 cm from the edge, two rails; a gap for the gate in the west side, its
    two gate posts taller; a hay rack and a stone trough inside."""
    x0, y0, x1, y1 = 0.1, 0.1, 5.9, 5.9
    gate = (2.35, 3.65)
    sides = (((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x1, y1), (x0, y1)), ((x0, y1), (x0, y0)))
    for (ax, ay), (bx, by) in sides:
        n = 4
        for k in range(n):  # the corner at its end is the next side's first
            px, py = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
            if abs(px - x0) < 0.01 and gate[0] < py < gate[1]:
                continue
            b.prop("rail post %.1f %.1f" % (px, py), t(px - 0.07), t(py - 0.07), 0, t(px + 0.07), t(py + 0.07), t(1.25))
            b.log((t(px), t(py), 0), (t(px), t(py), t(1.2)), t(0.06), sides=7 if b.detail else 4, stage=0.5, tint=0.4)
        for zz in (0.55, 1.05):
            if abs(ax - x0) < 0.01 and abs(bx - x0) < 0.01:  # the west side: two runs either side of the gate
                for ya, yb in ((y0, gate[0]), (gate[1], y1)):
                    b.log((t(x0), t(ya), t(zz)), (t(x0), t(yb), t(zz)), t(0.035), sides=6 if b.detail else 3,
                          stage=0.55, tint=0.45)
            else:
                b.log((t(ax), t(ay), t(zz)), (t(bx), t(by), t(zz)), t(0.035), sides=6 if b.detail else 3, stage=0.55,
                      tint=0.45)
    for gy in gate:  # the gate posts
        b.prop("gate post %.1f" % gy, t(x0 - 0.08), t(gy - 0.08), 0, t(x0 + 0.08), t(gy + 0.08), t(1.45))
        b.log((t(x0), t(gy), 0), (t(x0), t(gy), t(1.4)), t(0.07), sides=7 if b.detail else 4, stage=0.5, tint=0.35)
    stone_trough(b, 5.1, 2.4, 5.6, 3.6, h=0.45)
    hay_rack(b, rng, 3.0, 0.75, "hay rack", "x")


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def horses(b, rng):
    """The horses waiting (slot 0 horses 1-4, slot 1 horses 5-6), in their coats, some grazing."""
    code = __import__("bo_goods").code("wheat")
    for k, (hx, hy, ang, coat, graze) in enumerate(PADDOCK):
        b.store = (0, code, k + 1) if k < 4 else (1, code, k - 3)
        c, m = COATS[coat]
        horse(b, hx, hy, ang=ang, s=0.9, coat=c, mane=m, graze=graze)
    b.store = None


def build_enclosure(b, rng):
    with b.making("water"):
        enclosure(b, rng)
    horses(b, rng)
    D.grass(b, rng, 40)
