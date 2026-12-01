"""The works office (maintenance office; Z:89-90, docs/gameplay/07-higiena-bezpieczenstwo.md: 2 x 2 by a road, 5
workers; its superintendents walk the streets, mend what is cracking and teach the houses to keep fire away, both
risks fall where they pass; data/building_stats.json: a fire risk of its own, no collapse). docs/STYL-BUDOWLI.md
ch. 21.

Reference (S-008, eZeus buildings/emaintenanceoffice.cpp and spriteData/maintenanceOffice30.h, analysed, not
copied): one sprite 118 x 93 px on a 30 px tile (a low house, about 34 px over its diamond, as the fountain) and an
overlay looping 44 frames of 35 x 44 px, the office at work.

Ours (4 x 4 m): at the back a small office of blue-grey dressed stone (public buildings, ch. 2) under slate-blue
tiles, its door in the east half of the front, a laurel wreath over it, antefixes, a painted key on its east gable;
before the door a paved path to the road, free (ch. 3 point 13b). West of the path the work loop (R-020, ch. 15):
a grindstone in its frame over a water trough, turning while the office works, a pot over it dripping water on the
stone. Beside the house, east, the story's big thing (ch. 5): "fire" a rack of leather fire buckets and a great
water jar, a fire hook; "builders" timber on bearers, a ladder against the wall, a trough of lime; "tools" a
workbench with a saw, an adze and a mallet, a barrel of long-handled tools. In metres."""
import math
import random

import bo_detail as D
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

HOUSE = (0.3, 0.3, 2.4, 1.7)  # x, y, w, d of the office's walls
WALL_Z, WALL_H = 0.25, 2.3  # on its socle; 2.3 m so the wreath over the door hangs below the eave's shadow (the eave hides about 0.3 m of wall from the camera)
DOOR = (1.2, 0.8, 1.6)  # along the front from its west end, width, height: 0.4 m of wall left east of it (at
# 1.7 the opening ran into the east wall's 34 cm and left a slit at the corner, B-034); 1.6 m high as a house's, so
# the wreath over it (0.24 m above) hangs clear of the eave's shadow (at 1.8 m it sat under the wall's top)
WHEEL = (0.75, 3.05, 0.62, 0.3)  # the grindstone: its axle's middle (x, y, z) and radius; the axle runs along x
PERIOD = 3.0  # a turn of the stone (s)


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]
@makes("water")


def grindstone(b, rng):
    """A round stone on an axle in a wooden frame, a crank at its east end, a trough of water under it (the stone
    runs through the water); a pot on a post north of it drips onto the stone. Group 1 of the work loop: the
    stone, its axle, the crank; the drip runs only while the office works (FLOW)."""
    from mathutils import Matrix, Vector
    wx, wy, wz, r = WHEEL
    x0, x1 = wx - 0.4, wx + 0.4  # the frame
    b.prop("grindstone", t(x0 - 0.02), t(wy - 0.3), 0, t(x1 + 0.2), t(wy + 0.3), t(wz + r + 0.04))
    for x in (x0, x1 - 0.08):  # the frame's two trestle ends, the bearings on top
        for dy in (-0.22, 0.22):
            b.log((t(x + 0.04), t(wy + dy), t(0.03)), (t(x + 0.04), t(wy), t(wz + 0.02)), t(0.03), sides=6, stage=0.9,
                  tint=rng.uniform(0.35, 0.6))
        b.box(t(x), t(wy - 0.05), t(wz - 0.05), t(0.08), t(0.1), t(0.05), "dark_wood", stage=0.9)
    # The trough under the stone, its water face just under the stone's lowest point.
    b.box(t(wx - 0.18), t(wy - 0.24), 0, t(0.36), t(0.48), t(0.07), "wood", stage=0.9, tint=0.4)  # a board 7 cm
    for sx in (wx - 0.18, wx + 0.11):  # its sides of 7 cm boards
        b.box(t(sx), t(wy - 0.24), t(0.07), t(0.07), t(0.48), t(0.26), "wood", stage=0.9, tint=0.45)
    for sy in (wy - 0.24, wy + 0.17):
        b.box(t(wx - 0.11), t(sy), t(0.07), t(0.22), t(0.07), t(0.26), "wood", stage=0.9, tint=0.45)
    b.box(t(wx - 0.11), t(wy - 0.17), t(0.07), t(0.22), t(0.34), t(0.2), "water", stage=0.95)
    anim = b.detail
    b.loop = 1 if anim else None
    sides = 24 if b.detail else 10
    # The stone: a disc along x (a short cylinder lying on its axle), drawn as a tube of two rings.
    ring = [(wx - 0.06, wy, wz), (wx + 0.06, wy, wz)]
    b.tube_path(_T(ring), t(r), "sandstone", sides=sides, stage=0.92, tint=0.4)  # grey sandstone, worn to the wheel
    for side in (-1, 1):  # the hub on each face, its four wedges holding the stone on the axle: they show the turn
        hx = wx + side * 0.065
        b.tube_path(_T([(hx - 0.01, wy, wz), (hx + 0.01, wy, wz)]), t(0.07), "dark_wood", sides=10 if b.detail else 6,
                    stage=0.92)
        for k in range(4 if b.detail else 0):
            a = k * math.pi / 2
            b.box(t(hx - 0.012), t(wy + 0.06 * math.cos(a) - 0.02), t(wz + 0.06 * math.sin(a) - 0.02), t(0.024),
                  t(0.04), t(0.04), "iron", stage=0.92)
    b.log((t(x0 + 0.04), t(wy), t(wz)), (t(x1 + 0.12), t(wy), t(wz)), t(0.025), sides=6, stage=0.92)  # the axle
    crank = [(x1 + 0.12, wy, wz), (x1 + 0.12, wy, wz + 0.16), (x1 + 0.2, wy, wz + 0.16)]
    b.tube_path(_T(crank), t(0.015), "iron", sides=5, stage=0.92)
    b.loop = None
    # The drip: a pot on a post north of the stone, its spout over the stone's top.
    px, py = wx, wy - 0.42
    b.prop("drip post", t(px - 0.07), t(py - 0.07), 0, t(px + 0.07), t(py + 0.07), t(wz + r + 0.5))
    b.prop("drip pot", t(px - 0.1), t(py + 0.07), t(wz + r + 0.06), t(px + 0.1), t(py + 0.4), t(wz + r + 0.42))
    b.log((t(px), t(py), 0), (t(px), t(py), t(wz + r + 0.4)), t(0.03), sides=6, stage=0.9, tint=0.5)
    b.log((t(px), t(py), t(wz + r + 0.35)), (t(px), t(py + 0.3), t(wz + r + 0.35)), t(0.018), sides=5, stage=0.9)
    b.lathe(t(px), t(py + 0.3), t(wz + r + 0.22), [(t(0.04), 0), (t(0.08), t(0.07)), (t(0.07), t(0.14)),
                                                   (t(0.04), t(0.17))], "roof_tile", sides=10 if b.detail else 6,
            stage=0.9, tint=0.5)
    if b.detail:  # a black-glazed band round its belly (ch. 2 point 3)
        D._painted_band(b, px, py + 0.3, wz + r + 0.22, 0.17, 0.08, [(0.5, 0.0), (1.0, 0.41), (0.875, 0.82), (0.5, 1.0)],
                        0.35, 0.6, "black_glaze", 0.9)
        import bo_fountain as F
        lip = (px, py + 0.3, wz + r + 0.22)
        pts, times, speeds, T = F.flight(lip, (0.0, 0.08, 0.0), wz + r + 0.005, 6)
        faces = b.tube_path(_T(pts), t(0.006), "water", sides=5, stage=0.99, caps=False)
        b.water(faces, along=F._along_time(pts, times), total=T)
    if not anim:
        return
    c = Vector((t(wx), -t(wy), t(wz)))

    def pose(time):
        a = 2 * math.pi * (time % PERIOD) / PERIOD
        return {1: Matrix.Translation(c) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation(-c)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("grindstone",)  # the stone turns in its own frame
@makes("hide")


def _bucket(b, x, y, z, rng):
    """A leather fire bucket hung by its rope handle (z its bottom)."""
    b.lathe(t(x), t(y), t(z), [(t(0.07), 0), (t(0.09), t(0.22)), (t(0.095), t(0.24))], "hide",
            sides=10 if b.detail else 6, stage=0.95, tint=rng.uniform(0.3, 0.6), top="dark_wood")
    if b.detail:
        b.lathe(t(x), t(y), t(z + 0.2), [(t(0.094), 0), (t(0.094), t(0.025))], "dark_wood", sides=10, stage=0.95)
        b.tube_path(_T([(x - 0.09, y, z + 0.23), (x, y, z + 0.33), (x + 0.09, y, z + 0.23)]), t(0.006), "rope",
                    sides=4, stage=0.95)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """The story's big thing beside the office's east wall (x 2.85-3.9, y 0.25-1.95)."""
    if name == "fire":  # a rack of leather buckets, a great jar of water, a fire hook leaning on the rack; all of
        # it under the east window's sill (1.25 m), the window clear (ch. 21 point 4)
        b.prop("bucket rack", t(2.85), t(0.35), 0, t(3.25), t(1.85), t(1.2))
        for y in (0.42, 1.78):
            b.box(t(3.0), t(y - 0.04), 0, t(0.08), t(0.08), t(1.1), "dark_wood", stage=0.9, tint=0.5)
        b.box(t(3.0), t(0.38), t(1.0), t(0.08), t(1.44), t(0.08), "dark_wood", stage=0.9, tint=0.5)
        for k in range(4):
            y = 0.62 + k * 0.33
            b.box(t(3.01), t(y - 0.01), t(0.9), t(0.06), t(0.02), t(0.1), "wood", stage=0.95)  # its peg
            _bucket(b, 3.13 if k % 2 else 3.1, y, 0.55 - 0.02 * k, rng)
        b.tube_path(_T([(2.95, 0.5, 0.02), (2.98, 0.95, 1.04), (2.99, 1.05, 1.12)]), t(0.02), "wood", sides=6,
                    stage=0.95)  # the hook's pole, leaning on the rack's beam
        b.tube_path(_T([(2.99, 1.05, 1.12), (3.02, 1.12, 1.18), (3.0, 1.18, 1.12)]), t(0.012), "iron", sides=5,
                    stage=0.95)
        D.pithos(b, 3.6, 1.1, scale=0.9, rng=rng, name="water jar")
    elif name == "builders":  # timber on two bearers, a ladder against the wall, a trough of lime
        b.prop("timber", t(3.2), t(0.3), 0, t(3.9), t(1.95), t(0.62))
        for y in (0.45, 1.75):
            b.box(t(3.2), t(y - 0.05), 0, t(0.7), t(0.1), t(0.1), "dark_wood", stage=0.9, tint=0.4)
        for row, n in enumerate((4, 3, 2)):  # squared beams, each course on the one under it
            for k in range(n):
                x = 3.24 + (row * 0.08) + k * 0.16
                b.cbox(t(x), t(0.32), t(0.1 + row * 0.15), t(0.14), t(1.6), t(0.14), t(0.01), "wood", stage=0.9,
                       tint=rng.uniform(0.35, 0.7))
        b.prop("ladder", t(2.77), t(0.5), 0, t(3.15), t(1.0), t(2.0))  # its top on the wall; north of the window (y 1.04 m)
        for dy in (0.0, 0.4):  # its rails, leaning from the ground to the wall's top
            b.log((t(3.08), t(0.55 + dy), t(0.025)), (t(2.8), t(0.55 + dy), t(1.95)), t(0.025), sides=6, stage=0.9,
                  tint=0.55)
        for k in range(6):
            f = (k + 0.7) / 6.5
            b.log((t(3.08 - 0.28 * f), t(0.55), t(1.95 * f)), (t(3.08 - 0.28 * f), t(0.95), t(1.95 * f)), t(0.014),
                  sides=5, stage=0.9, tint=0.5)
        b.prop("lime trough", t(2.82), t(1.3), 0, t(3.16), t(1.9), t(0.3))
        b.box(t(2.84), t(1.32), 0, t(0.3), t(0.56), t(0.26), "wood", stage=0.9, tint=0.35)
        b.box(t(2.87), t(1.35), t(0.26), t(0.24), t(0.5), t(0.02), "plaster", stage=0.9, plaster=True)
    else:  # tools: a workbench with a saw, an adze and a mallet on it, a barrel of tools
        b.prop("workbench", t(2.9), t(0.4), 0, t(3.75), t(1.8), t(1.05))
        for x in (2.95, 3.63):
            for y in (0.45, 1.68):
                b.box(t(x), t(y), 0, t(0.07), t(0.07), t(0.78), "dark_wood", stage=0.9, tint=0.45)
        b.cbox(t(2.92), t(0.42), t(0.78), t(0.8), t(1.36), t(0.08), t(0.01), "wood", stage=0.9, tint=0.6)
        b.box(t(3.0), t(0.6), t(0.86), t(0.5), t(0.02), t(0.1), "iron", stage=0.95)  # the saw's blade
        b.box(t(3.48), t(0.58), t(0.86), t(0.14), t(0.05), t(0.05), "wood", stage=0.95)  # its handle
        b.log((t(3.2), t(1.0), t(0.89)), (t(3.2), t(1.4), t(0.89)), t(0.018), sides=5, stage=0.95)  # the adze
        b.box(t(3.16), t(1.4), t(0.87), t(0.08), t(0.04), t(0.05), "iron", stage=0.95)
        b.cbox(t(3.45), t(1.2), t(0.86), t(0.16), t(0.1), t(0.1), t(0.01), "dark_wood", stage=0.95)  # the mallet
        b.log((t(3.53), t(1.25), t(0.91)), (t(3.53), t(1.55), t(0.91)), t(0.015), sides=5, stage=0.95)
        if b.detail:
            for k in range(4):  # shavings on the bench
                b.box(t(3.0 + 0.1 * k), t(1.6 - 0.05 * k), t(0.86), t(0.06), t(0.03), t(0.01), "end_grain", stage=0.95)
        # A barrel of long-handled tools north of the bench (the east wall keeps its window clear).
        b.prop("tool barrel", t(3.13), t(0.06), 0, t(3.47), t(0.39), t(1.25))
        b.lathe(t(3.3), t(0.22), 0, [(t(0.13), 0), (t(0.15), t(0.25)), (t(0.13), t(0.5))], "wood",
                sides=12 if b.detail else 6, stage=0.9, tint=0.45, top="dark_wood")
        for k, (dx, dy, part) in enumerate(((-0.05, -0.03, "iron"), (0.04, 0.02, "wood"), (0.0, 0.06, "iron"))):
            b.log((t(3.3 + dx), t(0.22 + dy), t(0.3)), (t(3.3 + dx * 2.5), t(0.22 + dy * 2.5), t(1.2 - 0.06 * k)),
                  t(0.015), sides=5, stage=0.95, tint=0.5)
            b.box(t(3.3 + dx * 2.5 - 0.04), t(0.22 + dy * 2.5 - 0.015), t(1.12 - 0.06 * k), t(0.08), t(0.03), t(0.1),
                  part, stage=0.95)  # its head: a spade, a rake, a pick

STORIES = {"fire": "strażacki: stojak ze skórzanymi wiadrami, dzban wody i bosak",
           "builders": "budowlany: belki na legarach, drabina przy ścianie, koryto z wapnem",
           "tools": "warsztatowy: stół ciesielski z piłą, ciosłem i pobijakiem, beczka z narzędziami"}


def build(b, rng, story_name, room):
    """`room` lays four walls as every house's (models._room)."""
    x, y, w, d = HOUSE
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    room(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="stone_cool", block=(0.5, 0.27),
          doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("s", 0.45, 0.4, 1.0, 0.4), ("e", "mid", 0.4, 1.0, 0.4)],
          wreath=True)
    eave = WALL_Z + WALL_H
    ridge = D.tiled_roof(b, x, y, w, d, eave, 0.6, rng, along_x=True, overhang=0.25, antefix=True,
                         tiles="roof_slate", gable="stone_cool")
    if b.detail:  # a painted key on the east gable wall, under the roof; palmettes on both gables (ch. 2 point 3)
        D.meander(b, x + w + 0.025, y, d, eave - 0.3, along_x=False, outward=1, unit=0.05, part="ochre",
                  stage=0.67)
        ov = max(0.25, min(D.EAVE, min(x, y, 4.0 - (x + w), 4.0 - (y + d)) - 0.02))  # tiled_roof's eaves
        D.acroteria(b, x, y, w, d, eave, ridge(x) - eave, ov, size=0.24)
    # Ivy on the east wall south of its window (x 2.7 m face, the window at y 1.04-1.44 m), clear of the story's
    # things (from x 2.77 m).
    D.ivy(b, x + w, 1.5, 0.45, WALL_Z, eave - 0.15, rng, along_x=False, out=1)
    # The paved path from the door to the road (south), the door's way free: slabs 11 cm thick (3/4 of a stone's
    # 14 cm, R-019; thinner ones are built to 14 cm about their middle and go under the ground).
    dx = x + DOOR[0]
    b.solid("path", t(dx - 0.1), t(y + d + 0.02), 0, t(dx + DOOR[1] + 0.1), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.04
    while yy < 3.95:
        h = min(g.uniform(0.28, 0.4), 3.96 - yy)
        b.cbox(t(dx - 0.08), t(yy), 0, t(DOOR[1] + 0.16), t(h - 0.02), t(0.11), t(0.01), "stone", stage=0.1,
               tint=g.uniform(0.35, 0.65))
        yy += h
    grindstone(b, rng)
    story(b, rng, story_name)
    D.potted_plant(b, 0.45, 2.35, scale=0.45, rng=rng, name="door plant")
    D.grass(b, rng, 14)
    b.scaffold(height=t(3.4))
