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
    """A herm by the south post, on the camera's side of the barrier (east of it): a square marble pillar narrowing
    to its foot, a bearded head of Hermes on it, stubs for arms; a laurel wreath on its shoulders and a bowl of
    offerings at its foot."""
    import bo_sculpt as K
    x, y = 1.42, 1.72
    b.prop("herm", t(x - 0.15), t(y - 0.27), 0, t(x + 0.15), t(y + 0.15), t(1.42))
    b.cbox(t(x - 0.15), t(y - 0.15), 0, t(0.3), t(0.3), t(0.1), t(0.015), "marble", stage=0.9, tint=0.5)
    # The pillar: a square shaft, 0.18 m wide, with a wider block at the shoulders.
    b.cbox(t(x - 0.09), t(y - 0.09), t(0.1), t(0.18), t(0.18), t(0.82), t(0.015), "marble", stage=0.9, tint=0.65)
    b.cbox(t(x - 0.1), t(y - 0.125), t(0.92), t(0.2), t(0.25), t(0.1), t(0.02), "marble", stage=0.9, tint=0.62)
    # The neck and the head of Hermes, bearded as the old herms had him, facing the road's east (the camera's
    # side): an ellipsoid with its beard, nose, brows and hair as bumps (bo_sculpt).
    b.lathe(t(x), t(y), t(1.0), [(t(0.055), 0), (t(0.05), t(0.16))], "marble", sides=10 if b.detail else 6,
            stage=0.9, tint=0.68)
    hz = 1.23

    def head(a, e, f):
        r = 0.1 / math.sqrt(a * a + (e / 1.18) ** 2 + (f / 1.05) ** 2)
        if b.detail:
            r += 0.08 * K.bump3(a, e, f, 0, -0.6, 0.55, 0.35, 0.2, 0.25)  # the beard, wedge-shaped, down the chin
            r += 0.03 * K.bump3(a, e, f, 0, 0.05, 1.0, 0.015, 0.06, 0.05)  # the nose
            r += 0.012 * K.bump3(a, e, f, 0, 0.32, 0.92, 0.25, 0.01, 0.04)  # the brows
            r += 0.015 * K.bump3(a, e, f, 0, 0.55, -0.35, 0.6, 0.25, 0.4)  # the hair, bound at the back
        return r
    K.blob(b, (x, y, hz), (0, 1, 0), (0, 0, 1), (1, 0, 0), head, "marble", rings=14 if b.detail else 4,
           segs=16 if b.detail else 6, tint=0.7)
    if b.detail:
        for s in (-1, 1):  # the arm stubs, square, out of the shoulders
            b.box(t(x - 0.0475), t(y + (0.125 if s > 0 else -0.22)), t(0.925), t(0.095), t(0.095), t(0.095),
                  "marble", stage=0.9, tint=0.6)
        ring = [(t(x + 0.102 * math.cos(2 * math.pi * k / 20)), t(y + 0.102 * math.sin(2 * math.pi * k / 20)),
                 t(hz + 0.05 - 0.02 * math.cos(2 * math.pi * k / 20))) for k in range(21)]
        b.tube_path(ring, t(0.02), "leaves", sides=6, stage=0.95, caps=False)  # a laurel crown, low on the brow
        b.lathe(t(x), t(y - 0.18), t(0.1), [(t(0.06), 0), (t(0.09), t(0.04)), (t(0.085), t(0.045))],
                "roof_tile", sides=12, stage=0.95, tint=0.5, top="olive")  # a bowl of olives at its foot


STORIES = {"beam": ("szlaban: belka na żelaznym czopie z kamieniem przywiązanym na krótszym końcu", swing_beam),
           "trestle": ("kozły: dwa kozły z desek między słupkami, czerwona chusta na żerdzi", trestles),
           "herm": ("herma: stała żerdź na słupkach i herma Hermesa z wieńcem i miską oliwek przy drodze", fixed_rail)}


def build(b, rng, story=None):
    for y in POST_Y:
        _post(b, y, rng)
    STORIES[story or "beam"][1](b, rng)
