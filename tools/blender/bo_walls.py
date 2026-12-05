"""City walls, towers and gatehouses (Wall, Tower, Gatehouse; data/buildings.json, docs/STYL-BUDOWLI.md ch. 69).

Mechanics unchanged (core/src/fortifications.cpp; Z:145-147, P:18; L-117): a wall is one tile of land, laid one by
one or dragged, no road; a second row beside it makes it thicker. A tower stands on a 2x2 block of wall (a wall at
least two thick), needs the palace and a road to it; in Atlantis it may throw Atlantean Fire with orichalc. A
gatehouse (5x3, turned) straddles a road between two walls, open to the city's walkers, closed to enemies.
Pattern (S-008, eZeus, analysis only: the wall's image picked by its neighbours, a tower, a gate in two
orientations). Our own (common knowledge, no shapes taken): the Hellenistic walls of Messene and Eleutherai, ashlar
of grey limestone in even courses, a walk along the top behind crenellations; towers of two storeys with windows
under a tiled gable roof; a gate between two towers, its passage under a round arch, the leaves of oak shod with
iron. Atlantis (ch. 6): the tower's stone blue-grey, its roof turquoise, orichalc on its eaves and its fire siphon.

The wall's pieces (a 2 x 2 m tile each, x east, y south; the game picks one by its neighbours among walls, towers and
gates, and turns it, boot.gd `wall_pick`): each tile a block of ashlar 4 m high, flush with the tile's edge where a
neighbour joins it, its face 0.15 m in where none does; a parapet with merlons stands on every side without a
neighbour, so two rows side by side make one thick wall with a broad walk. Its own layout (a turn by k quarters
takes the model's direction d (0 N, 1 E, 2 S, 3 W) to d - k): "post" no neighbour, "end" one west, "straight" west
and east, "corner" south and west, "tee" east, south and west, "cross" all four.
Stories (ch. 5): "new" clean ashlar and sharp merlons; "patched" blocks of other stone set in, a merlon rebuilt in
brick; "ivy" ivy climbing the faces, grass on the walk.
"""
import math
import random

import bo_detail as D
from bo_asset import makes
from bo_detail import t

WALL_H = 4.0  # the walk's top
INSET = 0.15  # a free face's distance from the tile's edge
COURSE = 0.5  # the ashlar's courses
FACING = 0.24  # the facing blocks' depth
PARAPET_T, PARAPET_H = 0.38, 0.55  # the parapet's thickness and height over the walk
MERLON_W, MERLON_H = 0.5, 0.6  # the merlons on it, one every metre (centred on 0.5 and 1.5 m of a tile)
WALK_T = 0.12
PIECES = {"post": (), "end": (3,), "straight": (1, 3), "corner": (2, 3), "tee": (1, 2, 3), "cross": (0, 1, 2, 3)}
STORIES = {"new": "nowy: czyste ciosy, ostre blanki",
           "patched": "połatany: ciosy z innego kamienia wstawione w mur, blank odbudowany z cegły",
           "ivy": "porośnięty: bluszcz na licach, trawa na chodniku"}
NOTES = {"post": "słupek bez sąsiadów", "end": "koniec muru", "straight": "prosty odcinek", "corner": "narożnik",
         "tee": "trójnik", "cross": "krzyż (środek grubego muru)"}
TOWER = 4.0  # the tower's side (2 x 2 tiles)
TOWER_H = 8.0  # its walls' top under the roof
TOWER_BAND = WALL_H + 2.0  # the band between its storeys, over the doors onto the walk
UPPER = 0.14  # the upper storey's faces from the tile's edge
GATE = (10.0, 6.0)  # the gatehouse: 5 x 3 tiles, the road north-south through its middle tile
GATE_TOWER_H = 6.6
PASSAGE = (4.0, 6.0)  # the passage's sides (x)
ARCH_Z = 2.6  # the arch's springing; its crown 1 m higher


def _ashlar_face(b, rng, axis, at, a0, a1, z0, z1, out, story, stage=(0.1, 0.6), corners=(False, False), part="stone", parity=1):
    """Facing blocks on one face: `axis` "x" (a face along x at y = at) or "y" (along y at x = at), from a0 to a1,
    courses from z0 to z1; `out` +1 when the face looks to +y / +x. Blocks 0.45-0.85 m long, the joints offset
    course to course; at a free corner (`corners` at a0 and a1) the courses take turns to run past it (quoins)."""
    n = max(1, int(round((z1 - z0) / COURSE)))
    ch = (z1 - z0) / n
    for k in range(n):
        zc = z0 + k * ch
        lo, hi = a0, a1
        if corners[0] and k % 2 == parity:
            lo += FACING  # this course leaves the corner to the other face
        if corners[1] and k % 2 == parity:
            hi -= FACING
        a = lo
        first = True
        while a < hi - 0.05:
            ln = rng.uniform(0.45, 0.85) * (0.6 if first and k % 2 else 1.0)
            first = False
            e = min(hi, a + ln)
            if hi - e < 0.3:
                e = hi
            part_k = part
            tint = rng.uniform(0.35, 0.7)
            if story == "patched" and rng.random() < 0.06:  # a block of other stone set in
                part_k = "sandstone" if rng.random() < 0.6 else part
                tint = rng.uniform(0.12, 0.25) if part_k == part else rng.uniform(0.3, 0.55)
            d0 = 0.0 if out > 0 else -FACING
            if axis == "x":
                y0 = at - FACING if out > 0 else at
                b.cbox(t(a + 0.004), t(y0), t(zc + 0.004), t(e - a - 0.008), t(FACING), t(ch - 0.008), t(0.018), part_k,
                       stage=stage[0] + (stage[1] - stage[0]) * k / n, tint=tint)
            else:
                x0 = at - FACING if out > 0 else at
                b.cbox(t(x0), t(a + 0.004), t(zc + 0.004), t(FACING), t(e - a - 0.008), t(ch - 0.008), t(0.018), part_k,
                       stage=stage[0] + (stage[1] - stage[0]) * k / n, tint=tint)
            del d0
            a = e


def _merlons(lo, hi, cut_lo, cut_hi, origin=0.0):
    """The merlons along a parapet from lo to hi (one every metre from `origin`, so they line up tile to tile);
    `cut_lo`/`cut_hi` when another parapet's corner square takes that end (the merlon there runs to the end)."""
    out = []
    m = math.floor(lo - origin)
    while origin + m + 0.25 < hi:
        for c in (0.5,):
            s, e = origin + m + c - MERLON_W / 2, origin + m + c + MERLON_W / 2
            s, e = max(s, lo), min(e, hi)
            if e - s > 0.12:
                out.append([s, e])
        m += 1
    if out and cut_lo and out[0][0] - lo < 0.3:
        out[0][0] = lo
    if out and cut_hi and hi - out[-1][1] < 0.3:
        out[-1][1] = hi
    return out


def block(b, rng, x0, y0, x1, y1, h, free, story, name="wall", part="stone", walk=True, parapet=True, stage=(0.1, 0.6), base=0.0):
    """A block of ashlar from (x0, y0) to (x1, y1), h high, its faces on the sides in `free` ("n", "e", "s", "w")
    dressed, a core of rubble and mortar behind; on top a walk of slabs, a parapet with merlons along every free
    side."""
    b.solid(name, t(x0), t(y0), t(base), t(x1), t(y1), t(h))
    if not b.detail:
        b.box(t(x0), t(y0), t(base), t(x1 - x0), t(y1 - y0), t(h - base), part, stage=stage[0])
    else:
        cx0 = x0 + (FACING - 0.01 if "w" in free else 0)
        cx1 = x1 - (FACING - 0.01 if "e" in free else 0)
        cy0 = y0 + (FACING - 0.01 if "n" in free else 0)
        cy1 = y1 - (FACING - 0.01 if "s" in free else 0)
        b.box(t(cx0), t(cy0), t(base), t(cx1 - cx0), t(cy1 - cy0), t(h - base - 0.01), "mortar", stage=stage[0], tint=0.4)  # the core
        for side in free:
            if side in "ns":
                at = y0 if side == "n" else y1
                _ashlar_face(b, rng, "x", at, x0, x1, base, h, -1 if side == "n" else 1, story,
                             stage=stage, corners=("w" in free, "e" in free), part=part)
            else:
                at = x0 if side == "w" else x1
                lo = y0 + (FACING if "n" in free else 0)
                hi = y1 - (FACING if "s" in free else 0)
                _ashlar_face(b, rng, "y", at, lo - (FACING if "n" in free else 0), hi + (FACING if "s" in free else 0),
                             base, h, -1 if side == "w" else 1, story, stage=stage, corners=("n" in free, "s" in free), part=part,
                             parity=0)
    if walk:
        _walk(b, rng, x0, y0, x1, y1, h, free, story, part, parapet)


@makes("plant")
def _grass(b, rng, x0, y0, x1, y1, h):
    """Grass in the walk's joints (the "ivy" story)."""
    for _ in range(6):
        gx, gy = rng.uniform(x0 + 0.5, x1 - 0.5), rng.uniform(y0 + 0.5, y1 - 0.5)
        for _ in range(5):
            a = rng.uniform(0, 2 * math.pi)
            b.strand((t(gx), t(gy), t(h)), (t(gx + 0.04 * math.cos(a)), t(gy + 0.04 * math.sin(a)), t(h + 0.1)), t(0.03),
                     "grass", stage=0.95, tint=rng.uniform(0.3, 0.7))


def _walk(b, rng, x0, y0, x1, y1, h, free, story, part, parapet):
    """The walk's slabs on the block's top and the parapets with their merlons on its free sides."""
    sides = {s: s in free for s in "nesw"}
    if b.detail:
        n = max(1, int(round((x1 - x0) / 0.66)))
        m = max(1, int(round((y1 - y0) / 0.5)))
        for i in range(n):
            for j in range(m):
                ax0 = x0 + (x1 - x0) * i / n
                ay0 = y0 + (y1 - y0) * j / m
                b.cbox(t(ax0 + 0.005), t(ay0 + 0.005), t(h - WALK_T + 0.002), t((x1 - x0) / n - 0.01), t((y1 - y0) / m - 0.01),
                       t(WALK_T), t(0.012), part, stage=0.62, tint=rng.uniform(0.45, 0.7))
        if story == "ivy":
            _grass(b, rng, x0, y0, x1, y1, h)
    else:
        b.box(t(x0), t(y0), t(h - WALK_T), t(x1 - x0), t(y1 - y0), t(WALK_T), part, stage=0.62)
    if not parapet:
        return
    zt = h
    brick_done = False
    for s in "nesw":
        if not sides[s]:
            continue
        if s in "ns":
            py0 = y0 if s == "n" else y1 - PARAPET_T
            lo, hi = x0, x1
            b.solid("parapet", t(lo), t(py0), t(zt), t(hi), t(py0 + PARAPET_T), t(zt + PARAPET_H + MERLON_H))
            b.cbox(t(lo), t(py0), t(zt), t(hi - lo), t(PARAPET_T), t(PARAPET_H), t(0.02), part, stage=0.7, tint=rng.uniform(0.45, 0.65))
            for s_, e_ in _merlons(lo, hi, sides["w"], sides["e"]):
                p = part
                if story == "patched" and not brick_done and b.detail and rng.random() < 0.2:  # now and then, one rebuilt
                    p, brick_done = "brick", True
                b.cbox(t(s_), t(py0), t(zt + PARAPET_H), t(e_ - s_), t(PARAPET_T), t(MERLON_H), t(0.025), p, stage=0.75,
                       tint=rng.uniform(0.4, 0.7))
        else:
            px0 = x0 if s == "w" else x1 - PARAPET_T
            lo = y0 + (PARAPET_T if sides["n"] else 0)
            hi = y1 - (PARAPET_T if sides["s"] else 0)
            if hi - lo < 0.05:
                continue
            b.solid("parapet", t(px0), t(lo), t(zt), t(px0 + PARAPET_T), t(hi), t(zt + PARAPET_H + MERLON_H))
            b.cbox(t(px0), t(lo), t(zt), t(PARAPET_T), t(hi - lo), t(PARAPET_H), t(0.02), part, stage=0.7, tint=rng.uniform(0.45, 0.65))
            for s_, e_ in _merlons(y0, y1, sides["n"], sides["s"]):
                s_, e_ = max(s_, lo), min(e_, hi)
                if e_ - s_ < 0.12:
                    continue
                b.cbox(t(px0), t(s_), t(zt + PARAPET_H), t(PARAPET_T), t(e_ - s_), t(MERLON_H), t(0.025), part, stage=0.75,
                       tint=rng.uniform(0.4, 0.7))


def _ivy(b, rng, x0, y0, x1, y1, free, h, name="ivy", z0=0.03):
    """Ivy on the free faces seen from the camera (south and east first), from the ground up the face."""
    for s in ("s", "e", "w", "n"):
        if s not in free:
            continue
        if s in "ns":
            length = x1 - x0 - 0.5
            if length < 0.6:
                continue
            a = rng.uniform(0.2, max(0.25, length - 1.2))
            ln = min(1.2, length - a)
            D.ivy(b, x0 + 0.25 + a, y1 - 0.02 if s == "s" else y0 + 0.02, ln, z0, rng.uniform(z0 + 1.6, h - 0.3), rng, along_x=True,
                  out=1 if s == "s" else -1, name="%s %s" % (name, s))
        else:
            length = y1 - y0 - 0.5
            if length < 0.6:
                continue
            a = rng.uniform(0.2, max(0.25, length - 1.2))
            ln = min(1.2, length - a)
            D.ivy(b, x1 - 0.02 if s == "e" else x0 + 0.02, y0 + 0.25 + a, ln, z0, rng.uniform(z0 + 1.6, h - 0.3), rng, along_x=False,
                  out=1 if s == "e" else -1, name="%s %s" % (name, s))
        return  # one patch a piece


def wall(b, rng, piece, story):
    """One tile of wall (2 x 2 m): flush with the tile's edge toward its neighbours, its free faces 0.15 m in."""
    near = PIECES[piece]
    free = "".join(s for d, s in enumerate("nesw") if d not in near)
    x0 = 0.0 if 3 in near else INSET
    x1 = 2.0 if 1 in near else 2.0 - INSET
    y0 = 0.0 if 0 in near else INSET
    y1 = 2.0 if 2 in near else 2.0 - INSET
    block(b, rng, x0, y0, x1, y1, WALL_H, free, story)
    if story == "ivy" and b.detail:
        _ivy(b, rng, x0, y0, x1, y1, free, WALL_H)
    b.scaffold(height=t(WALL_H + PARAPET_H + MERLON_H + 0.3))


def _windows(b, rng, x0, y0, x1, y1, z, w, h, faces, atlantean):
    """Windows in the tower's free faces: a dark opening a hand deep, a stone sill and lintel, wooden shutters open
    to its sides (Messene's towers: windows in the upper storey)."""
    for s in faces:
        along = (x0, x1) if s in "ns" else (y0, y1)
        mid = (along[0] + along[1]) / 2
        for c in ((mid - 0.75, mid + 0.75) if along[1] - along[0] > 3 else (mid,)):
            if s in "ns":
                fy = y0 if s == "n" else y1
                o = -1 if s == "n" else 1
                b.prop("window %s %.2f" % (s, c), t(c - w / 2 - 0.34), t(min(fy, fy + o * 0.06)), t(z - 0.08), t(c + w / 2 + 0.34),
                       t(max(fy, fy + o * 0.06)), t(z + h + 0.12))
                b.box(t(c - w / 2), t(fy - 0.004 if o > 0 else fy - 0.002), t(z), t(w), t(0.006), t(h), "dark_wood", stage=0.6, tint=0.08)
                b.cbox(t(c - w / 2 - 0.08), t(min(fy, fy + o * 0.06)), t(z - 0.08), t(w + 0.16), t(0.06), t(0.08), t(0.01),
                       "marble" if atlantean else "stone", stage=0.6, tint=0.7)  # the sill
                b.cbox(t(c - w / 2 - 0.1), t(min(fy, fy + o * 0.06)), t(z + h), t(w + 0.2), t(0.06), t(0.12), t(0.01),
                       "marble" if atlantean else "stone", stage=0.6, tint=0.7)  # the lintel
                for k in (-1, 1):  # the shutters, open flat to the wall
                    sx = c + k * (w / 2 + 0.02) - (w / 2 if k < 0 else 0)
                    b.box(t(sx + (0.0 if k > 0 else 0.0)), t(min(fy, fy + o * 0.03)), t(z + 0.02), t(w / 2), t(0.03), t(h - 0.04),
                          "painted_wood_blue" if atlantean else "wood", stage=0.96, tint=0.5)
            else:
                fx = x0 if s == "w" else x1
                o = -1 if s == "w" else 1
                b.prop("window %s %.2f" % (s, c), t(min(fx, fx + o * 0.06)), t(c - w / 2 - 0.34), t(z - 0.08), t(max(fx, fx + o * 0.06)),
                       t(c + w / 2 + 0.34), t(z + h + 0.12))
                b.box(t(fx - 0.004 if o > 0 else fx - 0.002), t(c - w / 2), t(z), t(0.006), t(w), t(h), "dark_wood", stage=0.6, tint=0.08)
                b.cbox(t(min(fx, fx + o * 0.06)), t(c - w / 2 - 0.08), t(z - 0.08), t(0.06), t(w + 0.16), t(0.08), t(0.01),
                       "marble" if atlantean else "stone", stage=0.6, tint=0.7)
                b.cbox(t(min(fx, fx + o * 0.06)), t(c - w / 2 - 0.1), t(z + h), t(0.06), t(w + 0.2), t(0.12), t(0.01),
                       "marble" if atlantean else "stone", stage=0.6, tint=0.7)
                for k in (-1, 1):
                    sy = c + k * (w / 2 + 0.02) - (w / 2 if k < 0 else 0)
                    b.box(t(min(fx, fx + o * 0.03)), t(sy), t(z + 0.02), t(0.03), t(w / 2), t(h - 0.04),
                          "painted_wood_blue" if atlantean else "wood", stage=0.96, tint=0.5)


def _door(b, side, x0, y0, x1, y1, c, z, w, h, atlantean, name):
    """A door in a face of the block (x0, y0)-(x1, y1) on its `side` ("n", "e", "s", "w"), centred on c along the face,
    its sill at z: a leaf of boards with two straps (iron; orichalc in Atlantis) in a frame of stone (marble) jambs
    and a lintel standing 1.5 cm off the face, so a face at the plot's edge needs 2 cm."""
    frame = "marble" if atlantean else "stone"
    strap = "orichalc" if atlantean else "iron"
    leaf = "painted_wood_blue" if atlantean else "dark_wood"
    jamb, lint, off = 0.1, 0.16, 0.015

    def put(a0, a1, z0, z1, d0, d1, part, tint, cham=0.0):  # a box from a0 to a1 along the face, d0 to d1 out of it
        if side in "ns":
            fy, o = (y0, -1) if side == "n" else (y1, 1)
            ya, yb = sorted((fy + o * d0, fy + o * d1))
            args = (t(a0), t(ya), t(z0), t(a1 - a0), t(yb - ya), t(z1 - z0))
        else:
            fx, o = (x0, -1) if side == "w" else (x1, 1)
            xa, xb = sorted((fx + o * d0, fx + o * d1))
            args = (t(xa), t(a0), t(z0), t(xb - xa), t(a1 - a0), t(z1 - z0))
        if cham:
            b.cbox(*args, t(cham), part, stage=0.6, tint=tint)
        else:
            b.box(*args, part, stage=0.6, tint=tint)

    lo, hi = c - w / 2 - jamb, c + w / 2 + jamb
    if side in "ns":
        fy, o = (y0, -1) if side == "n" else (y1, 1)
        b.prop(name, t(lo), t(min(fy, fy + o * off)), t(z), t(hi), t(max(fy, fy + o * off)), t(z + h + lint))
    else:
        fx, o = (x0, -1) if side == "w" else (x1, 1)
        b.prop(name, t(min(fx, fx + o * off)), t(lo), t(z), t(max(fx, fx + o * off)), t(hi), t(z + h + lint))
    put(c - w / 2, c + w / 2, z, z + h, -0.004, 0.003, leaf, 0.35)  # the leaf
    put(lo, c - w / 2, z, z + h, 0.0, off, frame, 0.7, 0.008)  # the jambs and the lintel
    put(c + w / 2, hi, z, z + h, 0.0, off, frame, 0.7, 0.008)
    put(lo, hi, z + h, z + h + lint, 0.0, off, frame, 0.7, 0.008)
    if b.detail:
        for zz in (z + 0.3, z + h - 0.4):
            put(c - w / 2 + 0.03, c + w / 2 - 0.03, zz, zz + 0.07, 0.003, 0.009, strap, 0.5)
        put(c + w / 4 - 0.03, c + w / 4 + 0.03, z + h * 0.48, z + h * 0.48 + 0.06, 0.003, 0.012, strap, 0.6)  # the ring


def _slits(b, x0, y0, x1, y1, z, faces):
    """Arrow slits in the lower storey: a dark slot with a stone frame."""
    for s in faces:
        along = (x0, x1) if s in "ns" else (y0, y1)
        c = (along[0] + along[1]) / 2
        if s in "ns":
            fy = y0 if s == "n" else y1
            o = -1 if s == "n" else 1
            b.box(t(c - 0.06), t(fy - 0.004 if o > 0 else fy - 0.002), t(z), t(0.12), t(0.006), t(0.7), "dark_wood", stage=0.5, tint=0.06)
        else:
            fx = x0 if s == "w" else x1
            o = -1 if s == "w" else 1
            b.box(t(fx - 0.004 if o > 0 else fx - 0.002), t(c - 0.06), t(z), t(0.006), t(0.12), t(0.7), "dark_wood", stage=0.5, tint=0.06)


def tower(b, rng, story, atlantean=False):
    """A tower on the wall (2 x 2 tiles, 4 x 4 m): ashlar to 7.2 m, a band between its storeys, arrow slits below,
    windows with shutters above, a gable roof (terracotta; in Atlantis turquoise with orichalc on its eaves and a
    siphon of orichalc for the Atlantean Fire out of its south and east windows)."""
    part = "stone_cool" if atlantean else "stone"
    zb = TOWER_BAND
    e0, e1 = 0.02, TOWER - 0.02
    block(b, rng, e0, e0, e1, e1, zb, "nesw", story, name="tower", part=part, walk=False)
    _slits(b, e0, e0, e1, e1, 1.8, "new")
    # The way up: a door to the road on the south (the game turns the tower so it looks at the road, boot.gd
    # DOOR_TO_ROAD), the stairs inside, a door onto the walk on every side (the model does not know which sides a wall
    # joins; on a side without one the door stays shut).
    _door(b, "s", e0, e0, e1, e1, TOWER / 2, 0.0, 1.0, 2.1, atlantean, "tower door")
    for side in "nesw":
        _door(b, side, e0, e0, e1, e1, TOWER / 2, WALL_H, 0.8, 1.8, atlantean, "walk door " + side)
    x0, y0, x1, y1 = UPPER, UPPER, TOWER - UPPER, TOWER - UPPER  # the upper storey steps in over the band
    block(b, rng, x0, y0, x1, y1, TOWER_H, "nesw", story, name="tower top", part=part, walk=False, base=zb)
    b.cbox(t(0.02), t(0.02), t(zb - 0.02), t(TOWER - 0.04), t(TOWER - 0.04), t(0.16), t(0.02),
           "orichalc" if atlantean else part, stage=0.6, tint=0.6)
    _windows(b, rng, x0, y0, x1, y1, zb + 0.45, 0.55, 0.8, "nesw", atlantean)
    # The cornice and the roof, its gables south and north (ridge along y: a gable toward the camera).
    b.cbox(t(x0 - 0.08), t(y0 - 0.08), t(TOWER_H - 0.02), t(x1 - x0 + 0.16), t(y1 - y0 + 0.16), t(0.14), t(0.02),
           "marble" if atlantean else part, stage=0.62, tint=0.6)
    D.tiled_roof(b, x0 - 0.08, y0 - 0.08, x1 - x0 + 0.16, y1 - y0 + 0.16, TOWER_H + 0.12, 1.3, rng, along_x=False, overhang=0.25,
                 gable=part, antefix=atlantean, tiles="roof_turquoise" if atlantean else "roof_tile")
    if atlantean and b.detail:  # the fire siphon: an orichalc nozzle on a swivel out of the south and east windows
        zs = zb + 0.45 + 0.25
        for s in ("s", "e"):
            c = (x0 + x1) / 2  # between the two windows, out of a round port
            if s == "s":
                p0, p1 = (c, y1 - 0.02, zs), (c, y1 + 0.09, zs - 0.01)
                box = (c - 0.08, y1, zs - 0.09, c + 0.08, y1 + 0.11, zs + 0.08)
            else:
                p0, p1 = (x1 - 0.02, c, zs), (x1 + 0.09, c, zs - 0.01)
                box = (x1, c - 0.08, zs - 0.09, x1 + 0.11, c + 0.08, zs + 0.08)
            b.prop("siphon " + s, *[t(v) for v in box])
            b.tube_path([tuple(t(v) for v in p0), tuple(t(v) for v in p1)], t(0.045), "orichalc", sides=10, stage=0.97, tint=0.6)
            tip = tuple(p1[i] + (p1[i] - p0[i]) * 0.15 for i in range(3))
            b.tube_path([tuple(t(v) for v in p1), tuple(t(v) for v in tip)], t(0.07), "orichalc", sides=10, stage=0.97, tint=0.8)
    if story == "ivy" and b.detail:
        zi = zb + 0.16  # up the south-east corner of the upper storey, clear of the windows
        D.ivy(b, TOWER - UPPER - 0.46, TOWER - UPPER - 0.02, 0.42, zi, TOWER_H - 0.5, rng, along_x=True, out=1, name="tower ivy s")
        D.ivy(b, TOWER - UPPER - 0.02, TOWER - UPPER - 0.46, 0.42, zi, TOWER_H - 0.9, rng, along_x=False, out=1, name="tower ivy e")
    b.scaffold(height=t(TOWER_H + 2.0))


def gatehouse(b, rng, story, atlantean=False):
    """The gate (5 x 3 tiles, 10 x 6 m): two towers either side of the road, the passage between them under a round
    arch at both faces and a vault, a walk with parapets over it; the two oak leaves, iron-shod, stand open against
    the passage's sides. Walls join its west and east ends. In Atlantis (ch. 6, as its tower and bridge): blue-grey
    stone, an orichalc band, marble cornices, turquoise roofs with antefixes, blue shutters, the arch's stones in turns
    of marble and turquoise round an orichalc keystone, the leaves shod with orichalc."""
    W, Dp = GATE
    part = "stone_cool" if atlantean else "stone"
    trim = "marble" if atlantean else "stone"
    px0, px1 = PASSAGE
    y0, y1 = 0.12, Dp - 0.12
    gx0, gx1 = 0.02, W - 0.02  # the outer faces 2 cm in: room for the doors' frames in the plot
    for tx0, tx1, free in ((gx0, px0, "nsew"), (px1, gx1, "nsew")):
        block(b, rng, tx0, y0, tx1, y1, GATE_TOWER_H, free, story, name="gate tower", part=part, walk=False)
        # The way up: a door from the passage (south of the open leaves), the stairs inside, doors onto the walk over
        # the passage and onto the wall joining the gate's end.
        inner, outer = ("e", "w") if tx0 == gx0 else ("w", "e")
        _door(b, inner, tx0, y0, tx1, y1, 4.85, 0.0, 0.8, 2.0, atlantean, "gate door " + inner)
        _door(b, inner, tx0, y0, tx1, y1, Dp / 2, WALL_H, 0.8, 1.8, atlantean, "gate walk door " + inner)
        _door(b, outer, tx0, y0, tx1, y1, Dp / 2, WALL_H, 0.8, 1.8, atlantean, "gate walk door " + outer)
        _slits(b, tx0, y0, tx1, y1, 1.8, "ns")
        _windows(b, rng, tx0, y0, tx1, y1, 4.7, 0.5, 0.75, "s", atlantean)
        if atlantean and b.detail:  # the orichalc band at the walk's height, on the faces to north and south
            for fy, o in ((y0, -1), (y1, 1)):
                b.box(t(tx0 + 0.02), t(fy if o > 0 else fy - 0.03), t(WALL_H + 0.1), t(tx1 - tx0 - 0.04), t(0.03), t(0.12), "orichalc",
                      stage=0.9, tint=0.6)
        b.cbox(t(tx0 - (0.0 if tx0 == gx0 else 0.08)), t(y0 - 0.08), t(GATE_TOWER_H - 0.02), t(tx1 - tx0 + 0.08), t(y1 - y0 + 0.16), t(0.14),
               t(0.02), trim, stage=0.62, tint=0.6)
        D.tiled_roof(b, tx0 + (0.0 if tx0 == gx0 else -0.08), y0 - 0.08, tx1 - tx0 + 0.08, y1 - y0 + 0.16, GATE_TOWER_H + 0.12, 1.25, rng,
                     along_x=False, overhang=0.25, gable=part, antefix=atlantean, tiles="roof_turquoise" if atlantean else "roof_tile")
    # The passage's top: from the arch's crown to the walk, the walk and its parapets (north and south).
    zc = ARCH_Z + (px1 - px0) / 2
    b.solid("gate bridge", t(px0 - 0.04), t(y0), t(zc), t(px1 + 0.04), t(y1), t(WALL_H))  # its ends in the towers
    if b.detail:
        b.box(t(px0), t(y0 + FACING), t(zc + 0.15), t(px1 - px0), t(y1 - y0 - 2 * FACING), t(WALL_H - zc - 0.16), "mortar", stage=0.5)
    for fy, out in ((y0, 1), (y1, -1)):
        _arch_face(b, rng, px0, px1, fy, out, story, part, atlantean)
    _walk(b, rng, px0, y0, px1, y1, WALL_H, "ns", story, part, True)
    # The vault: a half barrel of stone under the bridge.
    r = (px1 - px0) / 2
    cx = (px0 + px1) / 2
    n = 12 if b.detail else 4
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        p = [(cx + r * math.cos(a0), y0 + FACING, ARCH_Z + r * math.sin(a0)), (cx + r * math.cos(a1), y0 + FACING, ARCH_Z + r * math.sin(a1)),
             (cx + r * math.cos(a1), y1 - FACING, ARCH_Z + r * math.sin(a1)), (cx + r * math.cos(a0), y1 - FACING, ARCH_Z + r * math.sin(a0))]
        b.poly([tuple(t(v) for v in q) for q in p], part, stage=0.45, tint=0.35)
    # The leaves: oak boards on a frame, iron straps and studs, open flat against the passage's sides at mid depth.
    ym = Dp / 2
    for side in (-1, 1):
        lx = px0 + 0.02 if side < 0 else px1 - 0.12
        b.prop("gate leaf %d" % side, t(lx), t(ym), 0, t(lx + 0.1), t(ym + 0.98), t(2.55))
        b.cbox(t(lx), t(ym), 0.0, t(0.1), t(0.98), t(2.5), t(0.01), "dark_wood", stage=0.96, tint=0.45)
        if b.detail:
            fx = lx + 0.1 if side < 0 else lx - 0.006
            for zz in (0.35, 1.2, 2.05):
                b.box(t(fx), t(ym + 0.03), t(zz), t(0.006), t(0.92), t(0.08), "orichalc" if atlantean else "iron", stage=0.97, tint=0.4)
                for k in range(5):
                    b.box(t(fx + (0.004 if side < 0 else -0.004)), t(ym + 0.1 + 0.19 * k), t(zz + 0.02), t(0.008), t(0.04), t(0.04),
                          "orichalc" if atlantean else "iron", stage=0.97, tint=0.6)
    if story == "ivy" and b.detail:
        _ivy(b, rng, gx0, y0, px0, y1, "s", 4.5, name="gate ivy west")  # under the windows
        _ivy(b, rng, px1, y0, gx1, y1, "s", 4.5, name="gate ivy east")
    b.scaffold(height=t(GATE_TOWER_H + 1.9))


def _arch_face(b, rng, px0, px1, fy, out, story, body="stone", atlantean=False):
    """One face of the passage's top: the arch's voussoirs round the opening, ashlar from them up to the walk."""
    r = (px1 - px0) / 2
    cx = (px0 + px1) / 2
    n = 9
    for k in range(n):  # the voussoirs: wedges round the arch, a keystone at its crown
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        ri, ro = r, r + 0.42
        pts = [(cx + ri * math.cos(a0), ARCH_Z + ri * math.sin(a0)), (cx + ro * math.cos(a0), ARCH_Z + ro * math.sin(a0)),
               (cx + ro * math.cos(a1), ARCH_Z + ro * math.sin(a1)), (cx + ri * math.cos(a1), ARCH_Z + ri * math.sin(a1))]
        ya, yb = (fy, fy + FACING) if out > 0 else (fy - FACING, fy)
        if atlantean:  # marble and turquoise in turns, the keystone orichalc (as Atlantis's bridge, ch. 58)
            part = "orichalc" if k == n // 2 and b.detail else ("marble", "teal_stone")[k % 2] if b.detail else "marble"
        else:
            part = "marble" if k == n // 2 and b.detail else "stone"
        _prism(b, pts, ya - (0.03 if out > 0 else 0), yb + (0.03 if out < 0 else 0), part, 0.5, rng.uniform(0.45, 0.7))
    # The spandrels: blocks from the arch up to the walk, both sides of it.
    zc = ARCH_Z + r
    zt = WALL_H - WALK_T
    ya = fy if out > 0 else fy - FACING
    if b.detail:
        for k, (z0, z1) in enumerate(((ARCH_Z, ARCH_Z + 0.5), (ARCH_Z + 0.5, zc), (zc, zc + 0.42), (zc + 0.42, zt))):
            zm = (z0 + z1) / 2
            dx = math.sqrt(max(0.0, (r + 0.42) ** 2 - (min(zm, zc + 0.42) - ARCH_Z) ** 2)) if zm < zc + 0.42 else -1
            if dx < 0:
                b.cbox(t(px0), t(ya), t(z0 + 0.004), t(px1 - px0), t(FACING), t(z1 - z0 - 0.008), t(0.018), body, stage=0.55,
                       tint=rng.uniform(0.4, 0.65))
            else:
                for s0, s1 in ((px0, cx - dx), (cx + dx, px1)):
                    if s1 - s0 > 0.05:
                        b.cbox(t(s0), t(ya), t(z0 + 0.004), t(s1 - s0), t(FACING), t(z1 - z0 - 0.008), t(0.018), body, stage=0.55,
                               tint=rng.uniform(0.4, 0.65))
    else:
        b.box(t(px0), t(ya), t(zc + 0.3), t(px1 - px0), t(FACING), t(zt - zc - 0.3), body, stage=0.55)
        for s0, s1 in ((px0, px0 + 0.2), (px1 - 0.2, px1)):
            b.box(t(s0), t(ya), t(ARCH_Z), t(s1 - s0), t(FACING), t(zc + 0.3 - ARCH_Z), body, stage=0.55)


def _prism(b, pts, y0, y1, part, stage, tint):
    """A block whose face is the polygon `pts` (x, z), from y0 to y1."""
    front = [(t(x), t(y0), t(z)) for x, z in pts]
    back = [(t(x), t(y1), t(z)) for x, z in pts]
    b.poly(list(reversed(front)), part, stage=stage, tint=tint)
    b.poly(back, part, stage=stage, tint=tint)
    n = len(pts)
    for i in range(n):
        j = (i + 1) % n
        b.poly([front[i], front[j], back[j], back[i]], part, stage=stage, tint=tint)


def build_wall(b, rng, piece, story):
    wall(b, rng, piece, story)


def build_tower(b, rng, story, atlantean):
    tower(b, rng, story, atlantean)


def build_gate(b, rng, story, atlantean=False):
    gatehouse(b, rng, story, atlantean)
