"""The roadblock (Z:19-20: roaming walkers turn back at it, walkers with a destination pass; data/building_stats.json:
1x1, no workers, no risks). docs/STYL-BUDOWLI.md ch. 17.

Reference (S-008, eZeus buildings/eroad.cpp: a road tile with its roadblock flag takes one texture,
spriteData/roadblock30.h 58 x 30 px at a 30 px tile): a low barrier inside the tile's diamond, no animation, the
road under it. Ours: the road runs on through the tile (west to east in the model; boot.gd turns it across the
road), and at its middle a barrier across it between two stone posts at the road's edges, about 0.9 m high, the
height of a waist: a walker sees it is shut, a cart cannot pass. Stories (ch. 5): "beam" a swing beam on an iron
pin, its short end weighted with a lashed stone; "trestle" two trestles of boards with a red cloth tied on their
rail; "herm" a fixed rail and beside it a herm of Hermes, the god of roads and boundaries, with a laurel wreath
and an offering. In metres; every piece whole (R-019)."""
import math

import bo_detail as D
from bo_detail import finishing, t

MID = 1.0  # the barrier's line across the road (x, m)
POST = 0.22  # a post's side
POST_H = 0.85  # its top (with its cap) above the road
POST_Y = (0.2, 1.8)  # the posts' middles at the road's edges
RAIL_Z = 0.78  # the barrier's top rail


SLAB = 0.11  # the base and cap stones: at least 3/4 of stone's 14 cm, or the builder thickens them (R-019)


def _post(b, y, rng):
    """A post of dressed limestone on its own base slab, a cap stone over it."""
    x0 = MID - POST / 2
    b.solid("post base %d" % int(y * 10), t(x0 - 0.06), t(y - POST / 2 - 0.06), 0, t(x0 + POST + 0.06),
            t(y + POST / 2 + 0.06), t(SLAB), block="post")
    b.cbox(t(x0 - 0.06), t(y - POST / 2 - 0.06), 0, t(POST + 0.12), t(POST + 0.12), t(SLAB), t(0.015), "stone",
           stage=0.1, tint=rng.uniform(0.35, 0.6))
    b.solid("post %d" % int(y * 10), t(x0 - 0.025), t(y - POST / 2 - 0.025), 0, t(x0 + POST + 0.025),
            t(y + POST / 2 + 0.025), t(POST_H), block="post")
    b.cbox(t(x0), t(y - POST / 2), t(SLAB), t(POST), t(POST), t(POST_H - 2 * SLAB), t(0.02), "stone", stage=0.3,
           tint=rng.uniform(0.4, 0.65))
    b.cbox(t(x0 - 0.025), t(y - POST / 2 - 0.025), t(POST_H - SLAB), t(POST + 0.05), t(POST + 0.05), t(SLAB),
           t(0.015), "stone", stage=0.35, tint=0.55)


def _beam(b, y0, y1, z, part="wood", tint=0.5, bands=True):
    """A squared beam along y at height z (its bottom), painted in ochre bands so it reads as shut."""
    w = 0.12
    b.solid("beam", t(MID - w / 2), t(y0), t(z), t(MID + w / 2), t(y1), t(z + w), block="beam")
    b.box(t(MID - w / 2), t(y0), t(z), t(w), t(y1 - y0), t(w), part, stage=0.5, tint=tint)
    if bands and b.detail:
        n = 5
        step = (y1 - y0) / (2 * n)
        for k in range(n):
            ya = y0 + (2 * k + 0.5) * step
            b.box(t(MID - w / 2 - 0.004), t(ya), t(z - 0.004), t(w + 0.008), t(step), t(w + 0.008), "ochre", stage=0.55)


def swing_beam(b, rng):
    """A swing beam: it turns on an iron pin through the north post's cap, lies in a notch on the south post's,
    its short end over the pin weighted with a stone lashed on with rope."""
    top = POST_H
    _beam(b, POST_Y[0] - 0.12, POST_Y[1] + 0.09, top)
    b.lathe(t(MID), t(POST_Y[0]), t(top - 0.03), [(t(0.018), 0), (t(0.018), t(0.18)), (t(0.03), t(0.19)),
                                                   (t(0.03), t(0.21))], "iron", sides=8 if b.detail else 6, stage=0.6)
    _counterweight(b, rng)


@finishing
def _counterweight(b, rng):
    top = POST_H + 0.12
    y = POST_Y[0] - 0.02
    b.prop("counterweight", t(MID - 0.11), t(y - 0.11), t(top), t(MID + 0.11), t(y + 0.11), t(top + 0.17))
    b.cbox(t(MID - 0.1), t(y - 0.1), t(top), t(0.2), t(0.2), t(0.16), t(0.04), "stone", stage=0.9,
           tint=rng.uniform(0.3, 0.6))
    if b.detail:
        for dx in (-0.05, 0.05):  # two turns of rope over it and round the beam
            ring = [(t(MID + dx), t(y + 0.105 * math.cos(2 * math.pi * k / 10)),
                     t(top - 0.06 + 0.11 + 0.115 * math.sin(2 * math.pi * k / 10))) for k in range(11)]
            b.tube_path(ring, t(0.01), "rope", sides=4, stage=0.9, caps=False)


def trestles(b, rng):
    """Two trestles of boards between the posts: each a pair of crossed legs at each end and a rail over them; a
    red cloth tied on the rails where they meet."""
    for y0, y1 in ((POST_Y[0] + 0.14, 0.97), (1.03, POST_Y[1] - 0.14)):
        for yy in (y0 + 0.05, y1 - 0.05):
            for s in (-1, 1):  # crossed legs: from the road up past each other to the rail
                b.log((t(MID + s * 0.3), t(yy), t(0.03)), (t(MID - s * 0.08), t(yy), t(RAIL_Z + 0.02)), t(0.035),
                      sides=6, stage=0.4, tint=rng.uniform(0.35, 0.6))
        b.solid("trestle %d" % int(y0 * 10), t(MID - 0.05), t(y0), 0, t(MID + 0.05), t(y1), t(RAIL_Z + 0.09),
                block="trestle")  # its legs carry its rail to the road
        b.box(t(MID - 0.05), t(y0), t(RAIL_Z), t(0.1), t(y1 - y0), t(0.09), "wood", stage=0.5, tint=0.5)
        b.box(t(MID - 0.03), t(y0), t(0.32), t(0.06), t(y1 - y0), t(0.08), "wood", stage=0.45, tint=0.45)
    _red_cloth(b)


@finishing
def _red_cloth(b):
    """A red cloth knotted over the two rails where they meet, its ends hanging: shut, seen from afar."""
    top = RAIL_Z + 0.09
    b.prop("cloth", t(MID - 0.06), t(0.92), t(top), t(MID + 0.075), t(1.08), t(top + 0.02))
    b.box(t(MID - 0.06), t(0.92), t(top), t(0.135), t(0.16), t(0.02), "cloth", stage=0.9, tint=0.7)
    # Its ends hang down the rails' east face, toward the camera.
    b.prop("cloth ends", t(MID + 0.055), t(0.94), t(top - 0.36), t(MID + 0.075), t(1.06), t(top))
    for dy in (0.0, 0.07):
        b.box(t(MID + 0.055), t(0.94 + dy), t(top - 0.36 + dy), t(0.02), t(0.05), t(0.36 - dy), "cloth", stage=0.9,
              tint=0.7)


def fixed_rail(b, rng):
    """A rail laid across the posts' caps, held by iron straps."""
    top = POST_H
    _beam(b, POST_Y[0] - 0.09, POST_Y[1] + 0.09, top)
    if b.detail:
        for y in POST_Y:
            b.box(t(MID - 0.075), t(y - 0.03), t(top - 0.06), t(0.15), t(0.06), t(0.19), "iron", stage=0.6)
    _herm(b, rng)


@finishing
def _herm(b, rng):
    """A herm by the south post, on the camera's side of the barrier (east of it), as the archaic herms stood at
    roads and boundaries: a square marble pillar, shoulders with square tenons for arms, the bearded head of
    Hermes facing the road's east (the camera); his hair bound in a band of curls over the brow, two locks down
    each side to the shoulders; a laurel wreath of single leaves; at his foot, on the road, a terracotta bowl
    heaped with olives."""
    x, y = 1.42, 1.72
    b.prop("herm", t(x - 0.15), t(y - 0.27), 0, t(x + 0.35), t(y + 0.15), t(1.42))
    b.cbox(t(x - 0.15), t(y - 0.15), 0, t(0.3), t(0.3), t(0.1), t(0.015), "marble", stage=0.9, tint=0.5)
    # The pillar: a square shaft, 0.18 m wide, with a wider block at the shoulders.
    b.cbox(t(x - 0.09), t(y - 0.09), t(0.1), t(0.18), t(0.18), t(0.82), t(0.015), "marble", stage=0.9, tint=0.65)
    b.cbox(t(x - 0.1), t(y - 0.125), t(0.92), t(0.2), t(0.25), t(0.1), t(0.02), "marble", stage=0.9, tint=0.62)
    for s in (-1, 1):  # the arm tenons, square, out of the shoulders
        b.box(t(x - 0.0475), t(y + (0.125 if s > 0 else -0.22)), t(0.925), t(0.095), t(0.095), t(0.095),
              "marble", stage=0.9, tint=0.6)
    b.lathe(t(x), t(y), t(1.0), [(t(0.052), 0), (t(0.046), t(0.16))], "marble", sides=10 if b.detail else 6,
            stage=0.9, tint=0.68)
    _head(b, (x, y, 1.23))
    _offering(b, x + 0.24, y + 0.02)


def _head(b, c):
    """The bearded head (bo_sculpt.blob in the frame: side +y, up, forward +x), about 0.17 m wide and 0.23 m from
    the crown to the beard's point; the face, the beard and the hair as bumps on an ellipsoid."""
    import bo_sculpt as K
    B = K.bump3

    def r(a, e, f):
        v = 1.0 / math.sqrt((a / 0.085) ** 2 + (e / 0.106) ** 2 + (f / 0.09) ** 2)
        beard = 0.05 * B(a, e, f, 0, -0.75, 0.45, 0.2, 0.09, 0.12) + 0.045 * B(a, e, f, 0, -0.98, 0.15, 0.1, 0.05, 0.1)
        if b.detail:  # the beard in tresses: grooves down it
            beard *= 1.0 + 0.12 * math.cos(46 * a)
        v += beard
        if b.detail:  # the features at least two of the face's vertex spacings wide (rings and segs below)
            v += 0.026 * B(a, e, f, 0, 0.02, 0.99, 0.02, 0.06, 0.03)  # the nose, straight from the brow
            v += 0.01 * B(a, e, f, 0, 0.27, 0.93, 0.2, 0.006, 0.03)  # the brows' ridge
            v += 0.009 * B(a, e, f, 0, -0.26, 0.94, 0.1, 0.006, 0.03)  # the moustache
            v -= 0.008 * B(a, e, f, 0, -0.36, 0.93, 0.04, 0.003, 0.03)  # the mouth between it and the beard
            for s in (-1, 1):
                v -= 0.016 * B(a, e, f, s * 0.34, 0.15, 0.9, 0.025, 0.015, 0.03)  # the eye's socket
                v += 0.014 * B(a, e, f, s * 0.97, 0.05, -0.05, 0.02, 0.04, 0.03)  # the ear
            v += 0.012 * B(a, e, f, 0, 0.6, -0.3, 0.8, 0.3, 0.5)  # the hair over the crown and the back
        return v

    def surface(d):
        n = math.sqrt(sum(q * q for q in d))
        d = (d[0] / n, d[1] / n, d[2] / n)  # (a, e, f)
        k = r(*d)
        return (c[0] + d[2] * k, c[1] + d[0] * k, c[2] + d[1] * k)  # forward x, side y, up z

    K.blob(b, c, (0, 1, 0), (0, 0, 1), (1, 0, 0), r, "marble", rings=44 if b.detail else 5,
           segs=56 if b.detail else 7, tint=0.7)  # 4 degrees a ring: 7 mm on the face
    if not b.detail:
        return
    for s in (-1, 1):  # the eyes, cut in the marble as on the herms (white stone, a dark iris), lids of marble
        p = surface((s * 0.34, 0.15, 0.9))
        K.eye(b, (p[0] - 0.002, p[1], p[2]), (1, 0, 0), (0, 0, 1), 0.016, iris="dark_wood", lid="marble")
    # The band of curls over the brow, ear to ear.
    for k in range(11):
        th = -1.15 + 2.3 * k / 10
        p = surface((math.sin(th), 0.56, math.cos(th)))
        K.blob(b, p, (0, 1, 0), (0, 0, 1), (1, 0, 0), lambda a, e, f: 0.013, "marble", rings=4, segs=6, tint=0.66)
    # Two locks down each side, from behind the ear to the shoulder, each a wavy tress narrowing to its end.
    for s in (-1, 1):
        for n, dx in enumerate((-0.014, 0.012)):
            top = surface((s * 0.92, 0.1, -0.3 + 0.2 * n))
            end = (c[0] + dx - 0.005, c[1] + s * 0.088, 1.024)
            pts = []
            for k in range(9):
                q = k / 8
                wave = 0.006 * math.sin(q * 3 * math.pi + n)
                pts.append(K._tiles((top[0] + (end[0] - top[0]) * q + wave, top[1] + (end[1] - top[1]) * q,
                                     top[2] + (end[2] - top[2]) * q)))
            fs = b.tube_path(pts, lambda q: t(0.011 * (1.0 - 0.45 * q)), "marble", sides=6, stage=0.9, tint=0.64)
            b.smooth.update(fs)
    _wreath(b, surface)


def _wreath(b, surface):
    """A laurel wreath: a thin withy round the head over the curls, leaves on it in pairs, from the back to the
    front on each side, where the two halves meet over the brow."""
    import bo_sculpt as K
    ring = []
    for k in range(25):
        th = 2 * math.pi * k / 24
        ring.append(surface((math.sin(th), 0.66, math.cos(th))))
    b.tube_path([K._tiles(q) for q in ring], t(0.004), "bark", sides=4, stage=0.95, caps=False)
    for s in (-1, 1):
        for k in range(9):
            th = s * (math.pi - 0.2 - (math.pi - 0.45) * k / 8)  # from the back toward the brow
            base = surface((math.sin(th), 0.66, math.cos(th)))
            out = (math.cos(th), math.sin(th), 0.0)  # outward from the head (x forward, y side)
            along = (s * math.sin(th), -s * math.cos(th), 0.0)  # round the head, toward the brow on this side
            for lift in (0.6, -0.15):  # a pair: one leaf tilted up, one down, both lying on the head
                d = K._norm((along[0], along[1], lift))
                w = K._norm(K._cross(out, d))  # the leaf's width, in the plane against the head
                pts = [tuple(base[i] + out[i] * 0.004 + d[i] * u + w[i] * v for i in range(3))
                       for u, v in ((0.0, 0.0), (0.012, 0.006), (0.026, 0.008), (0.04, 0.005), (0.05, 0.0),
                                    (0.04, -0.005), (0.026, -0.008), (0.012, -0.006))]
                K.plate(b, pts, out, 0.003, "leaves", stage=0.95, tint=0.35 + 0.15 * ((k + (lift > 0)) % 3))


def _offering(b, x, y):
    """A terracotta bowl on its low foot, set on the road at the herm's foot, heaped with olives."""
    import bo_sculpt as K
    prof = [(0.036, 0.0), (0.04, 0.012), (0.052, 0.014), (0.085, 0.042), (0.1, 0.06), (0.099, 0.066), (0.091, 0.064),
            (0.076, 0.046), (0.046, 0.024), (0.0, 0.021)]
    if not b.detail:  # the far view: the bowl, its heap of olives as a dome
        b.lathe(t(x), t(y), 0, [(t(0.04), 0), (t(0.1), t(0.06)), (t(0.07), t(0.08)), (t(0.0), t(0.09))], "roof_tile",
                sides=6, stage=0.95, tint=0.5, top="olive")
        return
    b.lathe(t(x), t(y), 0, [(t(r_), t(h)) for r_, h in prof], "roof_tile", sides=16, stage=0.95, tint=0.45)
    import random
    rng = random.Random("olives")
    for k in range(64):  # a heap: the olives on a dome inside the bowl
        rho = 0.072 * math.sqrt(rng.random())
        ang = rng.uniform(0, 2 * math.pi)
        z = 0.03 + 0.04 * (1 - (rho / 0.078) ** 2) + rng.uniform(-0.004, 0.004)
        lean = rng.uniform(0, math.pi)
        u = (math.cos(lean), math.sin(lean), 0.0)
        K.blob(b, (x + rho * math.cos(ang), y + rho * math.sin(ang), z), u, (0, 0, 1), K._cross(u, (0, 0, 1)),
               lambda a, e, f: 1.0 / math.sqrt((a / 0.012) ** 2 + (e / 0.0085) ** 2 + (f / 0.0085) ** 2), "olive",
               rings=4, segs=6, tint=rng.uniform(0.2, 0.7))


STORIES = {"beam": ("szlaban: belka na żelaznym czopie z kamieniem przywiązanym na krótszym końcu", swing_beam),
           "trestle": ("kozły: dwa kozły z desek między słupkami, czerwona chusta na żerdzi", trestles),
           "herm": ("herma: stała żerdź na słupkach i herma Hermesa z wieńcem i miską oliwek przy drodze", fixed_rail)}


def build(b, rng, story=None):
    for y in POST_Y:
        _post(b, y, rng)
    STORIES[story or "beam"][1](b, rng)
