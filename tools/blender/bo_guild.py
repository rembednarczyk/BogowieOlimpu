"""The artisans' guild (Z:117; docs/gameplay/10-mitologia.md; docs/STYL-BUDOWLI.md ch. 42).

Mechanics unchanged (data/building_stats.json, data/buildings.json, data/walkers.json): the guild 2x2 by a road, 25
workers, a risk of fire, no collapse, a poor neighbour (its artisans are noisy); it sends one artisan to a
sanctuary's or a monument's building site, two while Atlas favours the city; Atlas may curse it.
Pattern (S-008, eZeus buildings/eartisansguild.cpp; analysis only): one image with a work overlay. The ancient
builders (common knowledge: Vitruvius on hoisting machines, the temple building accounts): a guild hall where the
master builders keep their plans and tools; blocks and column drums raised by a crane of two timber legs (shear
legs) with a pulley at its head, its rope wound in on a windlass turned by handspikes; a lewis set into the stone.

The guild (4 x 4 m): its hall of rubble stone under brown tiles (a workshop, R-018) in the north-west, its door south
to a path; east of it the shear legs over the yard, a marble column drum hanging from their pulley, raised and set
down again on its sleepers while the guild is manned (the work loop: the windlass turns, the drum rises and comes
down); west of the path the builders' stock: roof tiles on a pallet, beams on bearers, two column drums; the tool
rack by the door, west of it; the story south-east of the path.
"""
import math
import random

import bmesh

import bo_asset as A
import bo_detail as D
import bo_growers as GR
import bo_sculpt as K
import bo_tools as TL
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

HALL = (0.3, 0.3, 2.3, 1.7)  # x, y, w, d of the hall's walls (m)
WALL_Z, WALL_H = 0.3, 2.0
DOOR = (0.75, 0.8, 1.75)  # from the south wall's west end: x 1.05-1.85
PATH = (1.1, 1.8)
LEGS = ((3.05, 0.75), (3.75, 0.75))  # the shear legs' feet
HEAD = (3.4, 1.75, 3.1)  # the pulley at their head
DRUM = (3.4, 1.75)  # where the drum hangs and rests (on its sleepers)
DRUM_R, DRUM_H = 0.3, 0.38
SLEEPER_H = 0.12
LIFT = 0.9  # how high the drum is raised
WINDLASS = (3.4, 0.95, 0.55)  # its axle's middle, along x
WIND_R = 0.07
PERIOD = 8.0
STORY = (3.05, 3.2)
STORIES = {"plans": "plany: stół na kozłach z planem świątyni, cyrkiel, węgielnica i pion",
           "model": "model świątyni: drewniana makieta z kolumnami i szczytem na kozłach",
           "tools": "narzędzia: stojak z młotami i dłutami, kosz klinów, blok z wilkiem do podnoszenia"}


def hall(b, rng, wall):
    """The hall: rubble stone on its footing under brown tiles, its door south, a window east; a laurel wreath (the
    builders' guild) over the door."""
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="stone", block=(0.42, 0.26),
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("e", "mid", 0.5, 1.0, 0.4)], wreath=True)
    D.tiled_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.7 * D.ROOF_STEEP, rng, along_x=True, overhang=0.25,
                 tiles="roof_brown", gable="mortar")
    px0, px1 = PATH
    b.solid("path", t(px0), t(y + d + 0.05), 0, t(px1), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.75:
        for cx in (px0 + g.uniform(0.02, 0.05), px0 + 0.36 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.28, 0.31)), t(0.38), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.45


def drum_body(b, x, y, z, rng, stage=0.9):
    """A column drum of marble, its flutes begun, the hole for the dowel in its top."""
    b.lathe(t(x), t(y), t(z), [(t(DRUM_R), 0), (t(DRUM_R), t(DRUM_H)), (t(0.0), t(DRUM_H))], "marble",
            sides=24 if b.detail else 8, stage=stage, tint=rng.uniform(0.5, 0.7),
            shape=(lambda a: 1.0 - 0.035 * abs(math.sin(10 * a))) if b.detail else None)


@makes("reed")
def crane(b, rng):
    """The shear legs: two timber legs splayed at the foot, lashed at the head round the pulley, held by a back
    stay to a stake; the windlass between their feet on its two posts, its handspikes; the rope from the windlass up
    over the pulley and down to the hook in the drum's lewis (groups 1 the windlass, 2 the drum and its hook, 3 the
    rope that shortens). The drum's sleepers under it."""
    hx, hy, hz = HEAD
    b.prop("crane", t(LEGS[0][0] - 0.12), t(0.3), 0, t(LEGS[1][0] + 0.12), t(DRUM[1] + DRUM_R + 0.05), t(hz + 0.15))
    for fx, fy in LEGS:  # the legs, from their feet in the ground to the head
        b.log((t(fx), t(fy), t(0.075)), (t(hx + (fx - hx) * 0.08), t(hy - 0.05), t(hz + 0.05)), t(0.075),
              sides=10 if b.detail else 5, stage=0.6, tint=rng.uniform(0.35, 0.55))
    b.lathe(t(hx), t(hy), t(hz - 0.12), [(t(0.08), 0), (t(0.08), t(0.04)), (t(0.11), t(0.06)), (t(0.08), t(0.08)), (t(0.08), t(0.12))],
            "wood", sides=12 if b.detail else 6, stage=0.62, tint=0.4)  # the lashed head over the pulley
    b.tube_path([(t(hx), t(hy - 0.04), t(hz + 0.02)), (t(hx), t(0.35), t(0.02))], t(0.012), "rope", sides=5, stage=0.63)  # the back stay
    b.box(t(hx - 0.04), t(0.31), 0, t(0.08), t(0.08), t(0.22), "wood", stage=0.6)  # its stake
    K.revolve(b, (hx, hy - 0.02, hz - 0.18), (1.0, 0.0, 0.0), [(0.0, -0.03), (0.1, -0.03), (0.11, 0.0), (0.1, 0.03), (0.0, 0.03)],
              "wood", sides=14 if b.detail else 6, stage=0.62, tint=0.5)  # the pulley's sheave
    wx, wy, wz = WINDLASS
    for px in (wx - 0.32, wx + 0.32):  # the windlass's posts
        b.box(t(px - 0.04), t(wy - 0.05), 0, t(0.08), t(0.1), t(wz + 0.08), "dark_wood", stage=0.6, tint=0.45)
    b.log((t(wx - 0.36), t(wy), t(wz)), (t(wx - 0.28), t(wy), t(wz)), t(0.02), sides=6, stage=0.6)  # its pins
    b.log((t(wx + 0.28), t(wy), t(wz)), (t(wx + 0.36), t(wy), t(wz)), t(0.02), sides=6, stage=0.6)
    if b.detail:
        b.loop = 1
    b.log((t(wx - 0.28), t(wy), t(wz)), (t(wx + 0.28), t(wy), t(wz)), t(WIND_R), sides=12 if b.detail else 5, stage=0.65,
          tint=0.45)  # the axle with the rope wound on it
    if b.detail:
        b.log((t(wx - 0.18), t(wy), t(wz)), (t(wx + 0.18), t(wy), t(wz)), t(WIND_R + 0.012), sides=12, stage=0.66)
        for k in range(4):  # the handspikes through its ends, crosswise
            a = k * math.pi / 2
            dy, dz = math.cos(a) * 0.32, math.sin(a) * 0.32
            for ex in (wx - 0.24, wx + 0.24):
                b.log((t(ex), t(wy - dy), t(wz - dz)), (t(ex), t(wy + dy), t(wz + dz)), t(0.016), sides=6, stage=0.66)
    b.loop = None
    b.tube_path([(t(wx), t(wy + WIND_R), t(wz)), (t(hx), t(hy - 0.1), t(hz - 0.27))], t(0.01), "rope", sides=5, stage=0.67)
    for k, sy in enumerate((DRUM[1] - 0.18, DRUM[1] + 0.18)):  # the sleepers the drum is set down on
        b.cbox(t(DRUM[0] - 0.34), t(sy - 0.05), 0, t(0.68), t(0.1), t(SLEEPER_H), t(0.015), "wood", stage=0.7,
               tint=rng.uniform(0.35, 0.55))
    z0 = SLEEPER_H
    if b.detail:
        b.loop = 2
    drum_body(b, DRUM[0], DRUM[1], z0, rng, stage=0.9)
    b.lathe(t(DRUM[0]), t(DRUM[1]), t(z0 + DRUM_H), [(t(0.03), 0), (t(0.03), t(0.08)), (t(0.05), t(0.1)), (t(0.0), t(0.12))],
            "iron", sides=8, stage=0.92)  # the lewis's ring
    if b.detail:
        b.loop = 3
    b.tube_path([(t(hx), t(hy - 0.02), t(hz - 0.29)), (t(DRUM[0]), t(DRUM[1]), t(z0 + DRUM_H + 0.12))], t(0.01), "rope",
                sides=5, stage=0.93)
    b.loop = None


@D.finishing  # what is brought in comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def stock(b, rng):
    """West of the path: roof tiles stacked on a pallet, beams on two bearers, two column drums lying."""
    b.prop("tile pallet", t(0.35), t(2.42), 0, t(0.95), t(2.92), t(0.42))
    b.box(t(0.38), t(2.45), 0, t(0.54), t(0.44), t(0.08), "wood", stage=0.9, tint=0.45)
    for r in range(4):  # the tiles laid on edge in rows, each row a lathe of half tubes
        for c in range(5 if b.detail else 1):
            x0 = 0.42 + c * 0.1 if b.detail else 0.42
            b.box(t(x0), t(2.49 + r * 0.1), t(0.08), t(0.08 if b.detail else 0.46), t(0.08), t(0.3), "roof_tile", stage=0.9,
                  tint=rng.uniform(0.3, 0.7))
    b.prop("beams", t(0.3), t(3.05), 0, t(1.05), t(3.95), t(0.4))
    for by in (3.15, 3.85):
        b.box(t(0.32), t(by - 0.05), 0, t(0.7), t(0.1), t(0.12), "dark_wood", stage=0.9)
    for k in range(3):
        b.box(t(0.36 + k * 0.21), t(3.07), t(0.12), t(0.16), t(0.86), t(0.14), "wood", stage=0.9, tint=rng.uniform(0.35, 0.6))
    b.box(t(0.46), t(3.07), t(0.26), t(0.16), t(0.86), t(0.12), "wood", stage=0.9, tint=0.5)
    for k, cx in enumerate((2.3, 2.95)):  # two drums lying on their sides east of the path, by the crane
        b.prop("lying drum %d" % k, t(cx - 0.2), t(2.15), 0, t(cx + 0.2), t(2.55), t(0.6))
        K.revolve(b, (cx, 2.17, DRUM_R - 0.02), (0.0, 1.0, 0.0), [(0.0, 0.0), (DRUM_R - 0.02, 0.0), (DRUM_R - 0.02, 0.36), (0.0, 0.36)],
                  "marble", sides=20 if b.detail else 8, stage=0.9, tint=rng.uniform(0.5, 0.7))  # marble, not a log


@D.finishing  # what is brought in comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def tools(b, rng):
    """The tool rack against the hall's south wall, west of the door: a saw, an adze, a plumb line, a chisel, a set
    square (ch. 43)."""
    TL.tool_rack(b, 0.675, HALL[1] + HALL[3] + 0.08, 0.0, "x", 1, "builder", width=0.55)

def _gable(b, x, y, hw, z0, rise, depth, part, stage, tint):
    """A triangular block across the roof's end (a pediment or its blue field): `x` its face, `depth` back from it (plot
    metres; negative depth runs west), `hw` half its base along y, `rise` its peak over `z0`."""
    tri = [(-hw, z0), (hw, z0), (0.0, z0 + rise)]
    a = [b.bm.verts.new((t(x), -t(y + yy), t(zz))) for yy, zz in tri]
    c = [b.bm.verts.new((t(x + depth), -t(y + yy), t(zz))) for yy, zz in tri]
    faces = [b.bm.faces.new(a), b.bm.faces.new(list(reversed(c)))]
    for k in range(3):
        faces.append(b.bm.faces.new((a[(k + 1) % 3], a[k], c[k], c[(k + 1) % 3])))
    bmesh.ops.recalc_face_normals(b.bm, faces=faces)
    b._tag(faces, part, stage, False, False, A.STILL, (0, 0), tint)


def temple_model(b, mx, my, z):
    """A Doric temple at 1:40 on the table: three steps, a peristyle of six by nine columns round the cella, the
    architrave, a frieze of blue triglyphs, the cornice, the pediments with blue fields, a terracotta roof with its ridge
    and acroteria. Wood whitened with gesso (plaster, a coat: thin mouldings keep their size, B-036/R-019), the triglyphs and
    the pediments' fields painted blue."""
    b.prop("temple model", t(mx - 0.4), t(my - 0.26), t(z), t(mx + 0.4), t(my + 0.26), t(z + 0.42))
    zz = z
    for k, (hl, hw) in enumerate(((0.39, 0.25), (0.37, 0.23), (0.35, 0.21))):  # the steps
        b.box(t(mx - hl), t(my - hw), t(zz), t(2 * hl), t(2 * hw), t(0.02), "plaster", stage=0.92, tint=0.5 + 0.05 * k)
        zz += 0.02
    col_h, cx, cy = 0.17, 0.31, 0.18
    xs = [-cx + 2 * cx * i / 8 for i in range(9)]
    ys = [-cy + 2 * cy * i / 5 for i in range(6)]
    ring = [(x, -cy) for x in xs] + [(x, cy) for x in xs] + [(xs[0], y) for y in ys[1:-1]] + [(xs[-1], y) for y in ys[1:-1]]
    if not b.detail:
        ring = [(x, y) for x, y in ring if (x in (xs[0], xs[4], xs[-1])) or (y in (ys[0], ys[-1]) and x in (xs[0], xs[-1]))]
    for x, y in ring:  # the shafts, the capitals' abaci
        b.column(t(mx + x), t(my + y), t(zz), t(0.016), t(col_h - 0.01), "plaster", sides=10 if b.detail else 4, stage=0.92,
                 tint=0.6)
        if b.detail:
            b.box(t(mx + x - 0.022), t(my + y - 0.022), t(zz + col_h - 0.01), t(0.044), t(0.044), t(0.01), "plaster",
                  stage=0.93, tint=0.55)
    b.box(t(mx - 0.22), t(my - 0.11), t(zz), t(0.44), t(0.22), t(col_h), "plaster", stage=0.92, tint=0.45)  # the cella
    zz += col_h
    b.box(t(mx - 0.33), t(my - 0.2), t(zz), t(0.66), t(0.4), t(0.024), "plaster", stage=0.93, tint=0.55)  # the architrave
    zz += 0.024
    b.box(t(mx - 0.325), t(my - 0.195), t(zz), t(0.65), t(0.39), t(0.026), "plaster", stage=0.93, tint=0.6)  # the frieze
    if b.detail:  # the triglyphs: one over each column, one between
        for i in range(17):
            x = -cx + cx * i / 8
            for s in (-1, 1):
                b.box(t(mx + x - 0.006), t(my + s * 0.195 - 0.002), t(zz + 0.002), t(0.012), t(0.004), t(0.022), "blue_paint",
                      stage=0.94)
        for i in range(11):
            y = -cy + cy * i / 5
            for s in (-1, 1):
                b.box(t(mx + s * 0.325 - 0.002), t(my + y - 0.006), t(zz + 0.002), t(0.004), t(0.012), t(0.022), "blue_paint",
                      stage=0.94)
    zz += 0.026
    b.box(t(mx - 0.345), t(my - 0.215), t(zz), t(0.69), t(0.43), t(0.012), "plaster", stage=0.93, tint=0.65)  # the cornice
    zz += 0.012
    rise, hw = 0.055, 0.215
    for s in (-1, 1):  # the pediments: the white raking frame and the blue field set back in it
        _gable(b, mx + s * 0.335, my, hw - 0.005, zz, rise, -s * 0.012, "plaster", 0.94, 0.6)
        if b.detail:
            _gable(b, mx + s * 0.337, my, hw - 0.03, zz + 0.006, rise - 0.025, -s * 0.004, "blue_paint", 0.95, 0.5)
    slope = math.hypot(hw + 0.01, rise)
    for s in (-1, 1):  # the roof's two slopes of terracotta, a little over the pediments' ends
        b.obox((t(mx), t(my + s * (hw + 0.01) / 2), t(zz + rise / 2 + 0.006)), (t(0.355), 0, 0),
               (0, t(-s * (hw + 0.01) / 2), t(rise / 2)), (0, t(s * 0.006 * rise / slope), t(0.006 * (hw + 0.01) / slope)),
               "roof_tile", stage=0.95, tint=0.5)
    b.box(t(mx - 0.355), t(my - 0.008), t(zz + rise - 0.002), t(0.71), t(0.016), t(0.012), "roof_tile", stage=0.95,
          tint=0.35)  # the ridge
    if b.detail:  # the acroteria: a palmette at the peaks, a block at the corners
        for s in (-1, 1):
            b.box(t(mx + s * 0.34 - 0.006), t(my - 0.014), t(zz + rise + 0.008), t(0.012), t(0.028), t(0.03), "plaster",
                  stage=0.95, tint=0.7)
            for e in (-1, 1):
                b.box(t(mx + s * 0.34 - 0.008), t(my + e * 0.205 - 0.008), t(zz), t(0.016), t(0.016), t(0.018), "plaster",
                      stage=0.95, tint=0.7)



@makes("reed")
@D.finishing  # what is brought in comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """South-east of the path (x 2.4-3.8, y 2.7-3.9)."""
    sx, sy = STORY
    if name in ("plans", "model"):  # a table of boards on two trestles
        b.prop("table", t(sx - 0.55), t(sy - 0.35), 0, t(sx + 0.55), t(sy + 0.35), t(0.76))
        for xx in (sx - 0.4, sx + 0.4):
            for s in (-1, 1):
                b.log((t(xx), t(sy - 0.25 * s), t(0.025)), (t(xx), t(sy), t(0.72)), t(0.025), sides=6 if b.detail else 3, stage=0.9)
            b.box(t(xx - 0.04), t(sy - 0.3), t(0.68), t(0.08), t(0.6), t(0.04), "wood", stage=0.9)
        b.cbox(t(sx - 0.55), t(sy - 0.35), t(0.72), t(1.1), t(0.7), t(0.04), t(0.01), "wood", stage=0.9, tint=0.55)
        z = 0.76
    if name == "plans":  # the temple's plan scratched on a whitened board, a compass, a set square, a plumb bob
        b.prop("plan", t(sx - 0.4), t(sy - 0.28), t(z), t(sx + 0.45), t(sy + 0.28), t(z + 0.05))
        b.box(t(sx - 0.38), t(sy - 0.26), t(z), t(0.6), t(0.44), t(0.015), "plaster", stage=0.92, tint=0.6)
        if b.detail:  # the outline and the columns' dots in black paint
            for x0, y0, w, d in ((-0.3, -0.18, 0.44, 0.012), (-0.3, 0.17, 0.44, 0.012), (-0.3, -0.18, 0.012, 0.36), (0.13, -0.18, 0.012, 0.36),
                                 (-0.2, -0.1, 0.24, 0.008), (-0.2, 0.09, 0.24, 0.008)):
                b.box(t(sx + x0), t(sy + y0), t(z + 0.015), t(w), t(d), t(0.002), "black_paint", stage=0.93)
            for i in range(6):
                for yy in (-0.15, 0.14):
                    b.box(t(sx - 0.28 + i * 0.08), t(sy + yy), t(z + 0.015), t(0.012), t(0.012), t(0.002), "black_paint", stage=0.93)
        for s in (-1, 1):  # the compass's legs
            b.log((t(sx + 0.3), t(sy), t(z + 0.03)), (t(sx + 0.3 + s * 0.06), t(sy + 0.12), t(z + 0.005)), t(0.006), sides=5,
                  stage=0.94)
        b.box(t(sx + 0.25), t(sy - 0.22), t(z), t(0.18), t(0.02), t(0.012), "wood", stage=0.94)  # the set square
        b.box(t(sx + 0.25), t(sy - 0.22), t(z), t(0.02), t(0.12), t(0.012), "wood", stage=0.94)
    elif name == "model":  # a painted model of a Doric temple (owner 2026-12-01: "popraw model świątyni w 41")
        temple_model(b, sx, sy, z)
    else:  # tools: a block of stone with a lewis in its top, a basket of wedges, a mallet laid on the block
        b.prop("block", t(sx - 0.35), t(sy - 0.3), 0, t(sx + 0.35), t(sy + 0.3), t(0.62))
        b.cbox(t(sx - 0.33), t(sy - 0.28), 0, t(0.66), t(0.56), t(0.5), t(0.02), "marble", stage=0.9, tint=0.6)
        b.lathe(t(sx), t(sy), t(0.5), [(t(0.03), 0), (t(0.03), t(0.06)), (t(0.05), t(0.08)), (t(0.0), t(0.1))], "iron", sides=8,
                stage=0.92)
        b.log((t(sx + 0.08), t(sy + 0.1), t(0.53)), (t(sx + 0.3), t(sy + 0.12), t(0.53)), t(0.012), sides=6, stage=0.93)
        b.lathe(t(sx + 0.08), t(sy + 0.1), t(0.5), [(t(0.0), 0), (t(0.04), t(0.005)), (t(0.045), t(0.05)), (t(0.0), t(0.06))],
                "wood", sides=8, stage=0.93, tint=0.4)
        with b.making("reed"):
            b.prop("wedge basket", t(sx + 0.42), t(sy - 0.2), 0, t(sx + 0.72), t(sy + 0.1), t(0.3))
            b.lathe(t(sx + 0.57), t(sy - 0.05), 0, [(t(0.11), 0), (t(0.14), t(0.22)), (t(0.12), t(0.22)), (t(0.1), t(0.04))], "thatch",
                    sides=12 if b.detail else 6, stage=0.95, tint=0.45)
            b.lathe(t(sx + 0.57), t(sy - 0.05), t(0.04), [(t(0.1), 0), (t(0.12), t(0.17)), (t(0.0), t(0.2))], "iron", sides=10 if b.detail else 5,
                    stage=0.96, tint=0.35)


def build(b, rng, story_name, wall):
    hall(b, rng, wall)
    crane(b, rng)
    stock(b, rng)
    tools(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 14)
    b.scaffold(height=t(3.3))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    wx, wy, wz = WINDLASS
    axle = Vector((t(wx), -t(wy), t(wz)))
    hx, hy, hz = HEAD
    top = Vector((t(DRUM[0]), -t(hy - 0.02), t(hz - 0.29)))
    rope_len = (hz - 0.29) - (SLEEPER_H + DRUM_H + 0.12)

    def lift(time):  # up in 3 s, held 1 s, down in 3 s, resting 1 s on the sleepers
        u = (time % PERIOD)
        ease = lambda v: v * v * (3 - 2 * v)
        if u < 3.0:
            return LIFT * ease(u / 3.0)
        if u < 4.0:
            return LIFT
        if u < 7.0:
            return LIFT * (1.0 - ease((u - 4.0) / 3.0))
        return 0.0

    def pose(time):
        h = lift(time)
        a = h / WIND_R  # the rope wound on the axle turns it
        s = max(0.02, (rope_len - h) / rope_len)
        return {1: Matrix.Translation(axle) @ Matrix.Rotation(-a, 4, "X") @ Matrix.Translation(-axle),
                2: Matrix.Translation((0.0, 0.0, t(h))),
                3: Matrix.Translation(top) @ Matrix.Diagonal((1.0, 1.0, s, 1.0)) @ Matrix.Translation(-top)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("crane",)
