"""The watch post (Watchpost; docs/gameplay/07-higiena-bezpieczenstwo.md: 2 x 2 by a road, 6 workers; its
watchmen walk the streets and lower the chance that a criminal comes out of a house they pass; the only ones
besides an elite house's noble who can stop a criminal on the street; data/building_stats.json: collapse risk,
no fire risk). docs/STYL-BUDOWLI.md ch. 22.

Reference (S-008, eZeus buildings/ewatchpost.cpp, spriteData/watchpost30.h and watchPostOverlay30.h, analysed,
not copied): one sprite 118 x 108 px on a 30 px tile, 15 px taller than the works office's (93 px): a low tower;
and an overlay looping 54 frames, tall and narrow (57 x 92 px): something moving high up.

Ours (4 x 4 m): a square tower of blue-grey dressed stone (public buildings, ch. 2), its door in the south wall
with a laurel wreath over it, a lookout gallery on its top: a plank floor on joists out over the walls, a closed
parapet of boards with a painted key, four posts under a slate-blue roof with antefixes and acroteria. By the
tower, north-east, a mast whose pennant flies in the wind while the post is manned (the work loop, R-020, ch. 15:
the overlay's tall movement). A stone bench by the door, a water jar, ivy on the east wall, a potted plant; a
paved path to the road (south), free (ch. 3 point 13b). East of the tower the story's big thing (ch. 5): "arms"
a rack of spears and three bronze shields; "watchfire" an iron brazier on its tripod with embers, a woodpile;
"stocks" the stocks for wrongdoers on a low platform and a whitewashed notice board. In metres."""
import math
import random

import bo_detail as D
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

TOWER = (0.45, 0.5, 2.1, 1.9)  # x, y, w, d of the tower's walls
THICK = 0.36
WALL_Z, WALL_H = 0.25, 2.9  # on its socle: the gallery's floor at 3.15 m
DOOR = (0.75, 0.75, 1.6)  # along the south wall from its west end, width, height (clear of both corners, B-034)
FLOOR = 0.12  # the gallery's floor: joists and planks
OUT = 0.15  # how far the gallery stands out over the walls
POST_H = 1.1  # the gallery's posts, the floor to the roof's plates
MAST = (3.45, 0.45, 5.85)  # the pennant's mast: x, y, its top
FLAG = (5.3, 0.42, 4, 0.22)  # the pennant: its foot's height, its height at the mast, segments, a segment's length
PERIOD = 2.25  # a flap of the pennant (s)


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]


def gallery(b, rng):
    """The lookout on the tower's top: joists out over the walls, a plank floor, a closed parapet of boards with a
    painted key along its south face, four corner posts, plates round their heads; returns the plates' top (the
    roof's eaves) and the gallery's outline."""
    x, y, w, d = TOWER
    z0 = WALL_Z + WALL_H
    gx0, gy0, gx1, gy1 = x - OUT, y - OUT, x + w + OUT, y + d + OUT
    b.solid("gallery", t(gx0), t(gy0), t(z0), t(gx1), t(gy1), t(z0 + FLOOR), block="gallery")
    for k in range(5 if b.detail else 2):  # the joists, their ends out of the walls
        jx = gx0 + 0.08 + k * (gx1 - gx0 - 0.24) / (4 if b.detail else 1)
        b.box(t(jx), t(gy0), t(z0), t(0.08), t(gy1 - gy0), t(0.07), "dark_wood", stage=0.55, tint=0.45)
    n = 10 if b.detail else 1
    for k in range(n):  # the planks
        b.box(t(gx0 + k * (gx1 - gx0) / n + 0.003), t(gy0), t(z0 + 0.07), t((gx1 - gx0) / n - 0.006), t(gy1 - gy0),
              t(FLOOR - 0.07), "wood", stage=0.56, tint=rng.uniform(0.35, 0.7))
    fz = z0 + FLOOR
    top = fz + POST_H
    rail = fz + 0.8
    # The parapet: boards on all four sides, a capping rail over them (each side a solid).
    for name, (rx0, ry0, rx1, ry1) in (("s", (gx0, gy1 - 0.06, gx1, gy1)), ("n", (gx0, gy0, gx1, gy0 + 0.06)),
                                       ("w", (gx0, gy0 + 0.06, gx0 + 0.06, gy1 - 0.06)),
                                       ("e", (gx1 - 0.06, gy0 + 0.06, gx1, gy1 - 0.06))):
        b.solid("parapet " + name, t(rx0), t(ry0), t(fz), t(rx1), t(ry1), t(rail + 0.05), block="gallery")
        along_x = name in ("s", "n")
        length = (rx1 - rx0) if along_x else (ry1 - ry0)
        m = max(1, int(length / 0.16)) if b.detail else 1
        for k in range(m):  # upright boards, a hair apart
            if along_x:
                b.box(t(rx0 + k * length / m + 0.003), t(ry0 + 0.01), t(fz), t(length / m - 0.006), t(0.04),
                      t(rail - fz), "wood", stage=0.6, tint=rng.uniform(0.35, 0.7))
            else:
                b.box(t(rx0 + 0.01), t(ry0 + k * length / m + 0.003), t(fz), t(0.04), t(length / m - 0.006),
                      t(rail - fz), "wood", stage=0.6, tint=rng.uniform(0.35, 0.7))
        b.cbox(t(rx0), t(ry0), t(rail), t(rx1 - rx0), t(ry1 - ry0), t(0.05), t(0.01), "dark_wood", stage=0.61)
    if b.detail:  # a painted key along the parapet's south face (ch. 2 point 3)
        D.meander(b, gx0 + 0.08, gy1 + 0.005, gx1 - gx0 - 0.16, fz + 0.32, along_x=True, outward=1, unit=0.06,
                  part="ochre", stage=0.62)
    for px, py in ((gx0 + 0.03, gy0 + 0.03), (gx1 - 0.13, gy0 + 0.03), (gx0 + 0.03, gy1 - 0.13),
                   (gx1 - 0.13, gy1 - 0.13)):  # the corner posts, on the parapet's corners
        b.solid("gallery post", t(px), t(py), t(rail + 0.05), t(px + 0.1), t(py + 0.1), t(top), block="gallery")
        b.cbox(t(px), t(py), t(rail + 0.05), t(0.1), t(0.1), t(top - rail - 0.05), t(0.012), "dark_wood", stage=0.62)
    for py in (gy0, gy1 - 0.1):  # the plates under the eaves (along the ridge), on the posts
        b.solid("plate", t(gx0), t(py), t(top), t(gx1), t(py + 0.1), t(top + 0.1), block="gallery")
        b.cbox(t(gx0), t(py), t(top), t(gx1 - gx0), t(0.1), t(0.1), t(0.012), "dark_wood", stage=0.63)
    for px in (gx0, gx1 - 0.1):  # the tie beams under the gables
        b.solid("tie beam", t(px), t(gy0 + 0.1), t(top), t(px + 0.1), t(gy1 - 0.1), t(top + 0.1), block="gallery")
        b.cbox(t(px), t(gy0 + 0.1), t(top), t(0.1), t(gy1 - gy0 - 0.2), t(0.1), t(0.012), "dark_wood", stage=0.63)
    return top + 0.1, (gx0, gy0, gx1, gy1)
@makes("cloth")


def pennant(b, rng):
    """A mast in a stone foot north-east of the tower; on its top a red pennant in four segments flying west over
    the roof. Groups 1-4 of the work loop: each segment hinged on the one before, waving with a lag (a travelling
    wave), more towards the tip; the pennant flies only while the post is manned (R-020)."""
    from mathutils import Matrix, Vector
    mx, my, mtop = MAST
    z0, h0, n, seg = FLAG
    b.prop("mast", t(mx - 0.17), t(my - 0.17), 0, t(mx + 0.17), t(my + 0.17), t(mtop + 0.1))
    b.cbox(t(mx - 0.16), t(my - 0.16), 0, t(0.32), t(0.32), t(0.28), t(0.03), "stone", stage=0.3, tint=0.45)
    # The mast in three lengths spliced with iron bands: each length falls on its own in a collapse and lies on the
    # rubble (a single 5.6 m pole could not lie inside the plot and stood slanted in the ruin).
    joints = (0.28, 2.15, 4.0, mtop)
    for k in range(3):
        b.log((t(mx), t(my), t(joints[k])), (t(mx), t(my), t(joints[k + 1])), t(0.04 - 0.004 * k), sides=8,
              stage=0.5, tint=0.5 + 0.05 * k)
        if k:
            b.lathe(t(mx), t(my), t(joints[k] - 0.06), [(t(0.047), 0), (t(0.047), t(0.12))], "iron", sides=8,
                    stage=0.55)
    b.lathe(t(mx), t(my), t(mtop), [(t(0.05), 0), (t(0.06), t(0.04)), (t(0.0), t(0.1))], "bronze",
            sides=10 if b.detail else 5, stage=0.9)  # its bronze finial
    anim = b.detail
    hinges = []
    for k in range(n):  # the segments, from the mast westwards, narrowing to the tip
        b.loop = k + 1 if anim else None
        xa = mx - 0.04 - k * seg
        ha = h0 * (1.0 - 0.55 * k / n)
        hb = h0 * (1.0 - 0.55 * (k + 1) / n)
        za = z0 + (h0 - ha) / 2
        hinges.append(xa)
        if b.detail:  # a slim prism, its height falling along it (two boxes would step)
            b.tube_path(_T([(xa, my, za + ha / 2), (xa - seg, my, z0 + (h0 - hb) / 2 + hb / 2)]), t(0.004), "cloth",
                        sides=4, stage=0.95)  # its hem
            b.box(t(xa - seg), t(my - 0.006), t(za + (ha - hb) / 2), t(seg), t(0.012), t(hb), "cloth", stage=0.95,
                  tint=0.45 + 0.05 * k)
            b.box(t(xa - seg * 0.5), t(my - 0.006), t(za), t(seg * 0.5), t(0.012), t(ha), "cloth", stage=0.95,
                  tint=0.45 + 0.05 * k)
        else:
            b.box(t(xa - seg), t(my - 0.006), t(za), t(seg), t(0.012), t(ha), "cloth", stage=0.95)
    b.loop = None
    if not anim:
        return

    def turn(x_hinge, a):
        p = Vector((t(x_hinge), -t(my), 0.0))
        return Matrix.Translation(p) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation(-p)

    def pose(time):
        out, m, prev = {}, Matrix.Identity(4), 0.0
        for k, xh in enumerate(hinges):
            a = math.radians(9 + 5 * k) * math.sin(2 * math.pi * time / PERIOD - 0.9 * k)
            m = m @ turn(xh, a - prev)
            prev = a
            out[k + 1] = m.copy()
        return out
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("mast",)  # the pennant on its own mast


def _shield(b, c, r, rng, lean):
    """A round bronze shield leaning back against a wall to its west by `lean` radians: a dished disc of 3 cm, its
    rim, a painted boss; c its back face's middle."""
    n = (math.cos(lean), 0.0, math.sin(lean))  # its face's normal: east, a little up
    v = (-math.sin(lean), 0.0, math.cos(lean))  # up along the disc, its top towards the wall
    def at(p, k):
        return tuple(p[i] + k * n[i] for i in range(3))
    b.tube_path(_T([c, at(c, 0.03)]), t(r), "bronze", sides=20 if b.detail else 8, stage=0.95,
                tint=rng.uniform(0.35, 0.65))
    if b.detail:
        rim = []
        for k in range(21):
            a = 2 * math.pi * k / 20
            rim.append(at(tuple(c[i] + r * (math.cos(a) * (0, 1, 0)[i] + math.sin(a) * v[i]) for i in range(3)), 0.034))
        b.tube_path(_T(rim), t(0.014), "bronze", sides=5, stage=0.95, caps=False, tint=0.7)
        b.tube_path(_T([at(c, 0.03), at(c, 0.06)]), t(0.07), "bronze", sides=10, stage=0.95, tint=0.9)  # the boss


# Our own notice in Greek capitals (ch. 22): "the law of the city", "the guards". Each letter as strokes in a box
# 0.6 wide and 1 high.
NOTICE = ("ΝΟΜΟΣ", "ΤΗΣ ΠΟΛΕΩΣ", "ΦΥΛΑΚΕΣ")
_RING = [(0.3 + 0.3 * math.cos(2 * math.pi * k / 12), 0.5 + 0.5 * math.sin(2 * math.pi * k / 12)) for k in range(13)]
GLYPHS = {
    "Α": [[(0, 0), (0.3, 1), (0.6, 0)], [(0.13, 0.42), (0.47, 0.42)]],
    "Δ": [[(0, 0), (0.3, 1), (0.6, 0), (0, 0)]],
    "Ε": [[(0.55, 1), (0, 1), (0, 0), (0.55, 0)], [(0, 0.5), (0.42, 0.5)]],
    "Η": [[(0, 0), (0, 1)], [(0.55, 0), (0.55, 1)], [(0, 0.5), (0.55, 0.5)]],
    "Ι": [[(0.15, 0), (0.15, 1)]],
    "Κ": [[(0, 0), (0, 1)], [(0.55, 1), (0, 0.45), (0.55, 0)]],
    "Λ": [[(0, 0), (0.3, 1), (0.6, 0)]],
    "Μ": [[(0, 0), (0, 1), (0.3, 0.45), (0.6, 1), (0.6, 0)]],
    "Ν": [[(0, 0), (0, 1), (0.55, 0), (0.55, 1)]],
    "Ο": [_RING],
    "Π": [[(0, 0), (0, 1), (0.55, 1), (0.55, 0)]],
    "Σ": [[(0.55, 1), (0, 1), (0.28, 0.5), (0, 0), (0.55, 0)]],
    "Τ": [[(0, 1), (0.6, 1)], [(0.3, 1), (0.3, 0)]],
    "Υ": [[(0, 1), (0.3, 0.5), (0.6, 1)], [(0.3, 0.5), (0.3, 0)]],
    "Φ": [[(0.3, 0), (0.3, 1)], [(0.3 + 0.27 * math.cos(2 * math.pi * k / 12), 0.55 + 0.25 * math.sin(2 * math.pi * k / 12))
                                 for k in range(13)]],
    "Ω": [[(0, 0), (0.18, 0), (0.06, 0.35), (0.1, 0.75), (0.3, 1), (0.5, 0.75), (0.54, 0.35), (0.42, 0), (0.6, 0)]],
}


def inscription(b, x0, x1, y, z_top, lines, height=0.07, stroke=0.005):
    """Lines of Greek capitals painted on a face looking south (+y) at y, centred between x0 and x1, the first
    line's top at z_top; each stroke a thin tube in black glaze standing a hair off the face."""
    adv = height * 0.72
    for row, text in enumerate(lines):
        width = adv * len(text) - adv * 0.28
        left = (x0 + x1) / 2 - width / 2
        zb = z_top - height - row * height * 1.75
        for k, ch in enumerate(text):
            for stroke_pts in GLYPHS.get(ch, []):
                pts = [(left + k * adv + px * height, y + stroke, zb + pz * height) for px, pz in stroke_pts]
                b.tube_path(_T(pts), t(stroke), "black_glaze", sides=4, stage=0.96, caps=False)


def _slab(b, xa, xb, y0, depth, lo_a, lo_b, hi_a, hi_b, part, tint):
    """A closed piece from xa to xb whose foot and top run straight from (lo_a, hi_a) at xa to (lo_b, hi_b) at xb:
    a slice of a board following a curve (metres)."""
    from bo_asset import STILL
    y1 = y0 + depth
    corners = [(xa, y0, lo_a), (xb, y0, lo_b), (xb, y0, hi_b), (xa, y0, hi_a),
               (xa, y1, lo_a), (xb, y1, lo_b), (xb, y1, hi_b), (xa, y1, hi_a)]
    v = [b.bm.verts.new((t(x), -t(y), t(z))) for x, y, z in corners]
    faces = [b.bm.faces.new([v[i] for i in f]) for f in
             ((0, 1, 2, 3), (5, 4, 7, 6), (3, 2, 6, 7), (4, 5, 1, 0), (4, 0, 3, 7), (1, 5, 6, 2))]
    b._tag(faces, part, 0.9, False, False, STILL, (0, 0), tint)


def _board_half(b, x0, x1, y0, depth, z0, z1, holes, cut_top, tint):
    """Half of the stocks' board, x0-x1 by z0-z1, its semicircles cut out of its top (cut_top) or its foot: the
    holes are (x, z, r); plain between the holes, in 12 slanted slices across each (a smooth round edge)."""
    def cut(x):
        c = 0.0
        for hx, hz, r in holes:
            if abs(x - hx) < r:
                c = max(c, math.sqrt(max(r * r - (x - hx) ** 2, 0.0)))
        return c
    xs = {x0, x1}
    for hx, hz, r in holes:
        for k in range(13 if b.detail else 5):
            xs.add(hx - r + 2 * r * k / (12 if b.detail else 4))
    xs = sorted(x for x in xs if x0 <= x <= x1)
    for xa, xb in zip(xs, xs[1:]):
        ca, cb = cut(xa), cut(xb)
        if cut_top:
            _slab(b, xa, xb, y0, depth, z0, z0, z1 - ca, z1 - cb, "wood", tint)
        else:
            _slab(b, xa, xb, y0, depth, z0 + ca, z0 + cb, z1, z1, "wood", tint)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """The story's big thing east of the tower (x 2.75-3.95, y 0.75-2.45), the east window (in the wall's middle,
    y 1.28-1.63 m, from 1.25 m up) clear."""
    if name == "arms":  # a rack of spears north of the window, three shields on their rims south of it
        b.prop("spear rack", t(2.8), t(0.76), 0, t(3.25), t(1.24), t(2.4))
        for y in (0.82, 1.18):
            b.box(t(2.98), t(y - 0.04), 0, t(0.08), t(0.08), t(1.5), "dark_wood", stage=0.9, tint=0.5)
        b.box(t(2.98), t(0.78), t(1.42), t(0.08), t(0.44), t(0.07), "dark_wood", stage=0.9, tint=0.5)  # its bar
        for k in range(4):  # spears leaning on the bar, their butts on the ground east of it
            y = 0.86 + k * 0.1
            foot, head = (3.18, y, 0.02), (2.86, y + 0.02, 2.28)
            b.log(_T([foot])[0], _T([head])[0], t(0.014), sides=5, stage=0.95, tint=rng.uniform(0.4, 0.65))
            b.lathe(t(head[0]), t(head[1]), t(head[2]), [(t(0.02), 0), (t(0.022), t(0.04)), (t(0.0), t(0.13))],
                    "iron", sides=6, stage=0.95)
        # Three shields leaning on the east wall south of the window (below its sill), each on the one behind
        # it, a little south of it: the first one's top 5 cm off the wall's face (2.55 m; owner 2026-11-29).
        r, lean = 0.3, math.radians(14)
        b.prop("shields", t(2.61), t(1.67), 0, t(3.02), t(2.53), t(0.66))
        for k in range(3):
            cx = 2.62 + r * math.sin(lean) + 0.075 * k
            _shield(b, (cx, 1.98 + 0.11 * k, r * math.cos(lean) + 0.016), r, rng, lean)
    elif name == "watchfire":  # an iron brazier on its tripod south of the window, a woodpile north of it
        bx, by = 3.35, 2.1
        b.prop("brazier", t(bx - 0.34), t(by - 0.34), 0, t(bx + 0.34), t(by + 0.34), t(0.98))
        for k in range(3):  # the tripod's legs
            a = 2 * math.pi * k / 3 + 0.3
            b.log((t(bx + 0.3 * math.cos(a)), t(by + 0.3 * math.sin(a)), t(0.01)), (t(bx), t(by), t(0.62)),
                  t(0.016), sides=5, stage=0.9)
        b.lathe(t(bx), t(by), t(0.6), [(t(0.08), 0), (t(0.25), t(0.14)), (t(0.3), t(0.2))], "iron",
                sides=16 if b.detail else 6, stage=0.92, top="iron")
        for k in range(7 if b.detail else 2):  # embers and the logs' burnt ends heaped in the bowl
            a = rng.uniform(0, 2 * math.pi)
            rr = rng.uniform(0.0, 0.17)
            part = ("embers", "embers", "dark_wood")[k % 3]
            with b.making("fire"):
                b.cbox(t(bx + rr * math.cos(a) - 0.04), t(by + rr * math.sin(a) - 0.04), t(0.76), t(0.08), t(0.08),
                       t(rng.uniform(0.04, 0.1)), t(0.012), part, stage=0.95)
        D.woodpile(b, 2.78, 0.82, rng, along_x=True, length=0.55, depth=0.4, height=0.6, name="woodpile")  # its block east
    else:  # stocks for wrongdoers on a low platform south of the window, a whitewashed notice board north of it
        b.prop("notice board", t(2.78), t(1.0), 0, t(3.5), t(1.2), t(1.95))  # north of the window, facing south
        for x in (2.82, 3.4):
            b.box(t(x), t(1.04), 0, t(0.06), t(0.06), t(1.9), "dark_wood", stage=0.9, tint=0.45)
        b.cbox(t(2.8), t(1.1), t(1.05), t(0.68), t(0.05), t(0.8), t(0.01), "wood", stage=0.9)  # the board
        b.box(t(2.86), t(1.15), t(1.1), t(0.56), t(0.02), t(0.7), "plaster", stage=0.95, plaster=True)  # its whitewash
        if b.detail:  # our notice in Greek capitals
            inscription(b, 2.86, 3.42, 1.17, 1.74, NOTICE, height=0.075)
        # The pillory south-east of the tower on a low platform (owner 2026-11-29: holes for the head and the
        # hands): two posts, a board in two halves, the upper one lifted off on its hinge when it opens.
        b.solid("stocks floor", t(2.75), t(2.6), 0, t(3.85), t(3.15), t(0.12), block="stocks")
        b.cbox(t(2.75), t(2.6), 0, t(1.1), t(0.55), t(0.12), t(0.015), "wood", stage=0.85, tint=0.4)
        b.prop("stocks", t(2.83), t(2.8), t(0.12), t(3.77), t(2.94), t(1.4))
        for x in (2.85, 3.67):
            b.cbox(t(x), t(2.82), t(0.12), t(0.08), t(0.1), t(1.24), t(0.01), "dark_wood", stage=0.9, tint=0.45)
        zm = 1.0  # the halves' joint: low, the wrongdoer kneels (owner 2026-11-29: lower)
        holes = [(3.3, zm, 0.1), (3.04, zm, 0.045), (3.56, zm, 0.045)]  # the head, the hands
        _board_half(b, 2.93, 3.67, 2.83, 0.08, zm - 0.15, zm, holes, True, 0.6)
        _board_half(b, 2.93, 3.67, 2.83, 0.08, zm, zm + 0.15, holes, False, 0.55)
        b.box(t(2.87), t(2.815), t(zm + 0.17), t(0.86), t(0.11), t(0.06), "dark_wood", stage=0.9)  # the cap
        b.box(t(3.6), t(2.81), t(zm - 0.05), t(0.03), t(0.02), t(0.1), "iron", stage=0.92)  # the hasp


STORIES = {"arms": "zbrojny: stojak z włóczniami i trzy tarcze z brązu",
           "watchfire": "ognisko straży: żelazny kosz z żarem na trójnogu, sąg drewna",
           "stocks": "dyby: pręgierz z otworami na głowę i ręce na pomoście, bielona tablica z greckim napisem"}


def build(b, rng, story_name, room):
    """`room` lays four walls as every house's (models._room)."""
    x, y, w, d = TOWER
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    room(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=THICK, part="stone_cool", block=(0.5, 0.27),
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])],
         windows=[("s", 0.4, 0.25, 2.0, 0.45), ("e", "mid", 0.35, 1.0, 0.4), ("w", "mid", 0.25, 2.0, 0.45)],
         wreath=True)
    eave, (gx0, gy0, gx1, gy1) = gallery(b, rng)
    ridge = D.tiled_roof(b, gx0, gy0, gx1 - gx0, gy1 - gy0, eave, 0.45, rng, along_x=True, overhang=0.2,
                         antefix=True, tiles="roof_slate", gable="wood")
    if b.detail:  # palmettes on both gables (ch. 2 point 3)
        ov = max(0.2, min(D.EAVE, min(gx0, gy0, 4.0 - gx1, 4.0 - gy1) - 0.02))  # tiled_roof's eaves
        D.acroteria(b, gx0, gy0, gx1 - gx0, gy1 - gy0, eave, ridge(gx0) - eave, ov, size=0.22)
    pennant(b, rng)
    # The paved path from the door to the road (south), slabs 11 cm (R-019), the door's way free.
    dx = x + DOOR[0]
    b.solid("path", t(dx - 0.1), t(y + d + 0.02), 0, t(dx + DOOR[1] + 0.1), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.04
    while yy < 3.95:
        h = min(g.uniform(0.28, 0.4), 3.96 - yy)
        b.cbox(t(dx - 0.08), t(yy), 0, t(DOOR[1] + 0.16), t(h - 0.02), t(0.11), t(0.01), "stone", stage=0.1,
               tint=g.uniform(0.35, 0.65))
        yy += h
    # Life by the door (ch. 2): a stone bench against the wall west of it, a water jar, a potted plant at the corner.
    b.solid("bench", t(0.55), t(y + d + 0.04), 0, t(1.1), t(y + d + 0.4), t(0.45), block="bench")
    for bx in (0.58, 0.98):
        b.cbox(t(bx), t(y + d + 0.08), 0, t(0.1), t(0.28), t(0.37), t(0.01), "stone", stage=0.4, tint=0.4)
    b.cbox(t(0.55), t(y + d + 0.05), t(0.37), t(0.55), t(0.34), t(0.08), t(0.015), "stone", stage=0.4, tint=0.55)
    D.hydria(b, 0.3, y + d + 0.75, scale=0.7, rng=rng, name="water jar")
    D.potted_plant(b, 0.85, y + d + 0.75, scale=0.45, rng=rng, name="door plant")
    # Ivy on the south wall east of the door (x 2.08-2.46 m, clear of the path), the east wall for the story.
    D.ivy(b, x + DOOR[0] + DOOR[1] + 0.13, y + d, 0.36, WALL_Z, WALL_Z + WALL_H - 0.2, rng, along_x=True, out=1)
    story(b, rng, story_name)
    D.grass(b, rng, 14)
    b.scaffold(height=t(eave + 0.2))
