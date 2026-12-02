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
HORSE = dict(bz=1.06, L=0.72, Hu=0.26, Hd=0.33, W=0.27, root=(0.5, 0.12), legs=(0.47, 0.16), face=0.56)
# (owner 2026-11-30 on the cow: "a body as long as a cow's, not a deer's": a horse's chest as deep as its legs are
# long, some 0.65 m each, so it does not stand like an antelope)
STAND = ((0.98, 0.56), 0.95)  # the poll (along, up from the body's centre) and the face's tilt down, head up
GRAZE = ((1.22, -0.46), 1.45)  # the poll and tilt with the muzzle at the grass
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
PERIOD = 6.0
STORIES = {"poseidon": "ołtarzyk Posejdona: ołtarz z brązowym konikiem i wieńcem, Posejdon uświęca stadninę",
           "chariot": "rydwan: lekki rydwan z dyszlem uniesionym na koźle, koło zdjęte do naprawy",
           "harness": "uprząż: stojak z uzdami, jarzmem i derkami"}


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


@makes("hide", "horn", "dark_flesh")
def horse(b, x, y, z=0.0, ang=0.0, s=1.0, coat="horse_bay", mane="horsehair", graze=0.0, neck_group=None,
          head_group=None, tail_group=None):  # noqa: C901
    """A horse standing (m; z its hooves, ang its heading from +x, (x, y) its body's centre): a slim deep-chested body
    of short hair in `coat` on long fine legs, the forelegs straight with a knee, the hind ones bent at the hock, on
    round single hooves of dark horn; an arched neck rising high to the poll, a crest of mane along it in `mane`
    (falling to one side), a long narrow head, a forelock, small upright ears, dark eyes, a dark soft muzzle; a long
    tail of hair from a high root to the hocks. `graze` 0 the head up, 1 the muzzle at the grass. The neck (with its
    mane) in `neck_group`, the head in `head_group`, the tail in `tail_group`."""
    sh = HORSE
    statue = coat == "bronze"  # a votive figurine: all of bronze, no eyes or hooves of their own
    ca, sa = math.cos(ang), math.sin(ang)
    fwd, up, side = (ca, sa, 0.0), (0.0, 0.0, 1.0), (-sa, ca, 0.0)

    def at(u, v, h):  # along the horse, across it, height: to the plot (m)
        return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s, z + h * s)
    bz, L, Hu, Hd, W = sh["bz"], sh["L"], sh["Hu"], sh["Hd"], sh["W"]
    rings, segs = (20, 30) if b.detail else (5, 7)

    def body(a, e, f):  # the chest deep and the barrel round, the loins a little higher, the rump rounded
        chest = 0.5 + 0.5 * a
        deep = Hu * (1.0 + 0.08 * (1 - chest)) if e > 0 else Hd * (0.85 + 0.22 * chest)
        wide = W * (0.9 + 0.12 * (1.0 - abs(a)))
        n = 2.4
        return s / ((abs(a) / L) ** n + (abs(e) / deep) ** n + (abs(f) / wide) ** n) ** (1.0 / n)
    K.blob(b, at(0.0, 0.0, bz), fwd, up, side, body, coat, rings=rings, segs=segs, tint=0.5)
    # The legs: long and fine, the forearm and the gaskin muscled, slim cannons, the fetlock, a round hoof.
    fl, dv0 = sh["legs"]
    lr = 0.05 * s
    for du, dv, hind in ((fl, dv0, False), (fl, -dv0, False), (-fl, dv0, True), (-fl, -dv0, True)):
        if hind:
            path = [(du + 0.08, bz - 0.04), (du - 0.08, 0.6), (du - 0.12, 0.5), (du - 0.06, 0.16), (du - 0.03, 0.08)]
        else:
            path = [(du, bz - 0.06), (du + 0.02, 0.5), (du, 0.42), (du + 0.02, 0.16), (du + 0.04, 0.08)]
        pts = [at(u, dv, h) for u, h in path]
        CO.limb(b, pts, [lr * 2.6, lr * 1.3, lr * 1.15, lr * 0.85, lr * 1.05], coat, tint=0.42, fine=b.detail)
        hx, hy, _ = at(path[-1][0] + 0.015, dv, 0.0)
        b.lathe(t(hx), t(hy), t(z), [(t(0.055 * s), 0), (t(0.05 * s), t(0.06 * s)), (t(0.0), t(0.075 * s))],
                coat if statue else "horn",
                sides=8 if b.detail else 4, stage=0.9, tint=0.15)
    # The tail: a high root, arched out a little, falling to the hocks; long hair, thick and tapering.
    b.loop = tail_group if b.detail else None
    tl = [at(-L + 0.03, 0.0, bz + Hu * 0.7), at(-L - 0.1, 0.0, bz + Hu * 0.45), at(-L - 0.14, 0.0, bz - 0.2),
          at(-L - 0.12, 0.0, 0.5)]
    b.tube_path([tuple(t(c) for c in p) for p in tl], lambda f: t((0.045 - 0.025 * f) * s), mane,
                sides=8 if b.detail else 4, stage=0.9, tint=0.45)
    # The neck: from deep in the chest up and forward to the poll, arched, its crest of mane (neck_group).
    b.loop = neck_group if b.detail else None
    (pu, pz), tilt = [tuple(STAND[0][k] + (GRAZE[0][k] - STAND[0][k]) * graze for k in range(2)),
                      STAND[1] + (GRAZE[1] - STAND[1]) * graze]
    nr = at(sh["root"][0] - 0.2, 0.0, bz + sh["root"][1] - 0.06)
    pl = at(pu - 0.06, 0.0, bz + pz - 0.04)
    nax = _unit(tuple(pl[k] - nr[k] for k in range(3)))
    nup = _unit((-nax[0] * nax[2], -nax[1] * nax[2], nax[0] ** 2 + nax[1] ** 2))
    dn = math.sqrt(sum((pl[k] - nr[k]) ** 2 for k in range(3)))
    K.blob(b, tuple((nr[k] + pl[k]) / 2 for k in range(3)), nax, nup, side,
           lambda a, e, f: 1.0 / math.sqrt((a / (dn * 0.62)) ** 2 + (e / ((0.2 - 0.07 * a) * s)) ** 2 +
                                           (f / ((0.13 - 0.03 * a) * s)) ** 2), coat, rings=10 if b.detail else 4,
           segs=14 if b.detail else 6, tint=0.5)
    # The mane: a crest along the neck's top from the poll to the withers, its hair falling to the right side.
    m0 = tuple(pl[k] + nup[k] * 0.06 * s for k in range(3))
    m1 = at(sh["root"][0] - 0.28, 0.0, bz + Hu * 0.9 + 0.04)
    mc = tuple((m0[k] + m1[k]) / 2 for k in range(3))
    max_ = _unit(tuple(m0[k] - m1[k] for k in range(3)))
    mup = _unit((-max_[0] * max_[2], -max_[1] * max_[2], max_[0] ** 2 + max_[1] ** 2))
    ml = math.sqrt(sum((m0[k] - m1[k]) ** 2 for k in range(3)))
    K.blob(b, tuple(mc[k] + side[k] * 0.03 * s for k in range(3)), max_, mup, side,
           lambda a, e, f: 1.0 / math.sqrt((a / (ml * 0.55)) ** 2 + (e / (0.06 * s)) ** 2 + (f / (0.05 * s)) ** 2),
           mane, rings=6 if b.detail else 3, segs=10 if b.detail else 4, tint=0.4)
    # The head: from the poll down, long and narrow, a broad flat cheek, a slim dark muzzle (head_group).
    b.loop = head_group if b.detail else None
    fu, fz = math.cos(tilt), -math.sin(tilt)
    hax = (ca * fu, sa * fu, fz)
    hup = (-ca * fz, -sa * fz, fu)
    poll = at(pu, 0.0, bz + pz)
    F = sh["face"]
    hc = tuple(poll[k] + hax[k] * F * 0.5 * s for k in range(3))

    def face(a, e, f):  # the cheek and forehead broad at the top, the face narrowing to the muzzle
        taper = 1.0 - 0.38 * max(a, 0.0)
        return s / math.sqrt((a / (F * 0.5)) ** 2 + (e / (0.1 * taper)) ** 2 + (f / (0.085 * taper)) ** 2)
    K.blob(b, hc, hax, hup, side, face, coat, rings=12 if b.detail else 4, segs=14 if b.detail else 6, tint=0.5)

    def on_face(along, upv, across):
        return tuple(hc[k] + (hax[k] * along + hup[k] * upv + side[k] * across) * s for k in range(3))
    if b.detail and not statue:
        K.blob(b, on_face(F * 0.45, -0.005, 0.0), hax, hup, side,
               lambda a, e, f: s / math.sqrt((a / 0.06) ** 2 + (e / 0.06) ** 2 + (f / 0.06) ** 2), "dark_flesh",
               rings=5, segs=10, tint=0.4)  # the muzzle, soft and dark
        for k in (-1, 1):
            K.blob(b, on_face(-F * 0.18, 0.045, k * 0.078), hax, hup, side, lambda a, e, f: 0.018 * s, "dark_flesh",
                   rings=4, segs=6, tint=0.1)  # an eye
            eb = on_face(-F * 0.46, 0.02, k * 0.045)
            ed = _unit((hup[0] * 0.9 - hax[0] * 0.35 + side[0] * k * 0.2, hup[1] * 0.9 - hax[1] * 0.35 + side[1] * k * 0.2,
                        hup[2] * 0.9 - hax[2] * 0.35))
            ec = tuple(eb[j] + ed[j] * 0.06 * s for j in range(3))
            K.blob(b, ec, ed, hax, side, lambda a, e, f: s / math.sqrt((a / 0.07) ** 2 + (e / 0.025) ** 2 + (f / 0.03) ** 2),
                   coat, rings=5, segs=8, tint=0.45)  # an ear, upright and pointed
        K.blob(b, on_face(-F * 0.36, 0.08, 0.0), hax, hup, side,
               lambda a, e, f: s / math.sqrt((a / 0.11) ** 2 + (e / 0.025) ** 2 + (f / 0.05) ** 2), mane,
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
    K.blob(b, (x, y, 0.88), (ux, uy, 0.0), (0.0, 0.0, 1.0), (vx, vy, 0.0),  # heaped in the V, ragged on top
           lambda a, e, f: (1.0 + (0.12 * math.sin(9 * a + 3 * f) if b.detail else 0.0)) /
           math.sqrt((a / (L / 2 - 0.04)) ** 2 + (e / 0.2) ** 2 + (f / 0.25) ** 2), "hay",
           rings=8 if b.detail else 3, segs=12 if b.detail else 5, tint=0.55)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth", "hide")
def story(b, rng, name):
    """The south-east corner (x 5.4-7.9, y 5.6-7.9)."""
    sx, sy = STORY
    if name == "poseidon":  # Poseidon's altar, a bronze horse on it and a wreath
        GR._altar(b, sx - 0.25, sy - 0.18)
        b.prop("bronze horse", t(sx - 0.2), t(sy - 0.1), t(0.78), t(sx + 0.24), t(sy + 0.1), t(1.2))
        horse(b, sx + 0.02, sy, z=0.78, s=0.25, coat="bronze", mane="bronze")
    elif name == "chariot":  # a light chariot, its pole on a trestle, a wheel off for mending
        cx, cy = sx, sy
        b.prop("chariot", t(cx - 0.9), t(cy - 0.6), 0, t(cx + 0.95), t(cy + 0.65), t(1.15))
        _wheel(b, cx - 0.2, cy - 0.5, 0.45, "y")  # on its axle
        b.log((t(cx - 0.2), t(cy - 0.55), t(0.476)), (t(cx - 0.2), t(cy + 0.4), t(0.476)), t(0.03), sides=6, stage=0.6)  # axle
        b.box(t(cx - 0.45), t(cy - 0.35), t(0.45), t(0.5), t(0.7), t(0.05), "wood", stage=0.62, tint=0.5)  # floor
        for e in (-1, 1):  # the car's sides: a light rail on posts
            b.log((t(cx - 0.42), t(cy + e * 0.33), t(0.5)), (t(cx - 0.42), t(cy + e * 0.33), t(1.05)), t(0.02),
                  sides=6, stage=0.62)
            b.log((t(cx - 0.42), t(cy + e * 0.33), t(1.05)), (t(cx), t(cy + e * 0.33), t(0.72)), t(0.02), sides=6,
                  stage=0.62)
        b.log((t(cx - 0.42), t(cy - 0.33), t(1.05)), (t(cx - 0.42), t(cy + 0.33), t(1.05)), t(0.022), sides=6, stage=0.62)
        b.log((t(cx), t(cy), t(0.47)), (t(cx + 0.8), t(cy), t(0.62)), t(0.03), sides=6, stage=0.62)  # the pole
        b.box(t(cx + 0.72), t(cy - 0.12), 0, t(0.08), t(0.24), t(0.6), "wood", stage=0.6, tint=0.45)  # its trestle
        _wheel(b, cx + 0.1, cy + 0.55, 0.45, "y", lean=0.25)  # the wheel off, leant on the car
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


def _wheel(b, cx, cy, r, axis, lean=0.0):
    """A chariot wheel of six spokes: the felloe a ring of wood, the hub; its axle along `axis` ("y")."""
    pts = []
    for i in range(25):
        a = 2 * math.pi * i / 24
        u, w = r * math.cos(a), r * math.sin(a)
        pts.append((cx + u, cy - w * math.sin(lean), r + 0.026 + w * math.cos(lean)))  # in the x-z plane, leant by `lean`
    b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in pts], t(0.025), "wood", sides=6 if b.detail else 3, stage=0.95,
                tint=0.45)
    hub = (cx, cy, r + 0.026)  # the felloe's tube clear of the ground
    for i in range(6):
        a = 2 * math.pi * i / 6
        u, w = r * math.cos(a), r * math.sin(a)
        b.log((t(hub[0]), t(hub[1]), t(hub[2])), (t(cx + u), t(cy - w * math.sin(lean)), t(r + 0.026 + w * math.cos(lean))),
              t(0.015), sides=4, stage=0.95)


def build(b, rng, story_name, wall):
    stable(b, rng, wall)
    yard(b, rng)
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
