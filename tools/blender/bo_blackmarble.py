"""The black marble workshop (P:9, P:22; data/buildings.json, data/production.json; docs/STYL-BUDOWLI.md ch. 44).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the workshop 2x2 by a road,
15 workers, a risk of collapse, no fire; its stonecutters quarry black marble within reach of the quarry (P:9: a flat
dark grey rock under the grass); 12 loads a year (L-102), up to 4 loads waiting for the cart (core/logistics.h
kExtractionStock), a cart takes them to a storehouse; the stone builds the step tombs (P:22); Atlas sanctifies it
(data/gods.json). Pattern (S-008, eZeus buildings/eblackmarbleworkshop.cpp, analysis only): the masonry shop's
mechanism, the same block shrinking slab by slab (8 stages by the slabs left) and a work overlay. The ancient stone
yard (common knowledge): a block dragged in on a sledge over rollers; dark stone prized for its polish, ground with a
rubbing stone of sandstone and water on a slab until it shines.

The workshop (4 x 4 m): its hall of rubble stone under brown tiles (a workshop, R-018) across the back, its door south
to a path, the door framed and the front corners quoined in its own black stone (its sign to the street, our own
flourish); east of the hall the block on its sledge over three rollers, sawn into slabs (slot 0 as the masonry
shop's: boot.gd masonry_slots); in front of it the polishing bench, a slab of black marble on it and the rubbing stone
going to and fro (group 1 of the work loop), a jar of water by it; west of the path the polished blocks waiting for
the cart (slot 1, loads 1-4); the tool rack by the door; the story in the south-east corner.
"""
import math
import random

import bo_detail as D
import bo_sculpt as K
import bo_tools as TL
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

HALL = (0.3, 0.3, 2.4, 1.45)  # x, y, w, d of the hall's walls (m)
WALL_Z, WALL_H = 0.3, 2.0
DOOR = (1.15, 0.8, 1.75)  # from the south wall's west end: x 1.45-2.25
PATH = (1.5, 2.2)
BLOCK = (3.0, 0.7, 3.72, 1.5)  # the block's footprint on its sledge
ROLLER_R = 0.05
SLED_Z = 2 * ROLLER_R + 0.1  # the runners' top: on the rollers
SLAB = 0.1
BENCH = (3.1, 2.4)  # the polishing bench's centre
BENCH_H = 0.5
STROKE = 0.17  # the rubbing stone's travel each way along x (m)
STOCK = (0.32, 2.2)  # the polished blocks' skids: their north-west corner
STORY = (3.25, 3.42)
PERIOD = 6.0
STORIES = {"obelisk": "obelisk: niski obelisk z czarnego marmuru na cokole, z brązowym szczytem, świeżo wypolerowany",
           "inlay": "posadzka: próbka posadzki z płytek czarnego i białego marmuru w szachownicę z czarną obwódką",
           "vessels": "naczynia: krater, misy i lampa z czarnego marmuru na ławie, worek piasku do polerowania"}


def hall(b, rng, wall):
    """The hall: rubble stone on its footing under brown tiles, its door south, a window east; the door's jambs and
    lintel and the front corners' quoins of black marble."""
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="stone", block=(0.42, 0.26),
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("e", "mid", 0.5, 1.0, 0.4)])
    D.tiled_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.7 * D.ROOF_STEEP, rng, along_x=True, overhang=0.25,
                 tiles="roof_brown", gable="mortar")
    face = y + d  # the south wall's outer face
    dx0, dx1 = x + DOOR[0], x + DOOR[0] + DOOR[1]
    jw, pr = 0.12, 0.05  # a jamb's width, how far the frame stands proud of the rubble
    top = WALL_Z + DOOR[2]
    # The frame and the quoins are set in the wall (no box of their own: the wall's covers them, ch. 3 point 6a).
    for jx in (dx0 - jw, dx1):  # the jambs, each of three stones
        for k in range(3):
            z0 = WALL_Z + k * DOOR[2] / 3
            b.cbox(t(jx), t(face), t(z0), t(jw), t(pr), t(DOOR[2] / 3 - 0.006), t(0.008), "black_marble", stage=0.4,
                   tint=0.55 + 0.1 * (k % 2))
    b.cbox(t(dx0 - jw - 0.04), t(face), t(top), t(dx1 - dx0 + 2 * jw + 0.08), t(pr + 0.01), t(0.16), t(0.01),
           "black_marble", stage=0.45, tint=0.65)  # the lintel, a little wider than the jambs
    for cx, sx in ((x, 1), (x + w, -1)):  # the front corners' quoins: long and short stones in turn, on both faces
        n = 6
        for k in range(n):
            z0 = WALL_Z + k * (WALL_H - 0.05) / n
            hz = (WALL_H - 0.05) / n - 0.008
            long_ = 0.34 if k % 2 == 0 else 0.22
            fx0 = cx if sx > 0 else cx - long_  # on the south face, from the corner inwards
            b.cbox(t(fx0), t(face), t(z0), t(long_), t(pr), t(hz), t(0.008), "black_marble", stage=0.4,
                   tint=0.5 + 0.12 * (k % 2))
            side = 0.22 if k % 2 == 0 else 0.34  # on the side face, the other length, so they bond
            ox = cx - pr if sx > 0 else cx
            b.cbox(t(ox), t(face - side), t(z0), t(pr), t(side), t(hz), t(0.008), "black_marble", stage=0.4,
                   tint=0.5 + 0.12 * (k % 2))
    px0, px1 = PATH
    b.solid("path", t(px0), t(face + 0.05), 0, t(px1), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = face + 0.1
    while yy < 3.75:
        for cx in (px0 + g.uniform(0.02, 0.05), px0 + 0.36 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.28, 0.31)), t(0.38), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.45


def block(b, rng):
    """East of the hall: the block on its sledge over three rollers, sawn into slabs: four always, the other four by
    the slabs left (slot 0, loads 1-4: a slab more for each)."""
    bx0, by0, bx1, by1 = BLOCK
    r = ROLLER_R
    rx0, rx1 = bx0 - 0.06, bx1 + 0.06
    for k, ry in enumerate((by0 + 0.08, (by0 + by1) / 2, by1 - 0.08)):  # the rollers, across the sledge's run
        b.prop("roller %d" % k, t(rx0), t(ry - r), 0, t(rx1), t(ry + r), t(2 * r))
        b.log((t(rx0), t(ry), t(r)), (t(rx1), t(ry), t(r)), t(r), sides=8 if b.detail else 4, stage=0.5)
    for k, sx in enumerate((bx0 + 0.07, bx1 - 0.07)):  # the runners, their front ends turned up towards the road
        b.prop("runner %d" % k, t(sx - 0.05), t(by0 - 0.12), t(2 * r), t(sx + 0.05), t(by1 + 0.005), t(SLED_Z))
        b.prop("runner nose %d" % k, t(sx - 0.05), t(by1 + 0.005), t(2 * r), t(sx + 0.05), t(by1 + 0.2), t(SLED_Z + 0.08))
        b.box(t(sx - 0.045), t(by0 - 0.1), t(2 * r), t(0.09), t(by1 - by0 + 0.1), t(0.1), "wood", stage=0.5, tint=0.4)
        b.obox((t(sx), t(by1 + 0.07), t(SLED_Z + 0.0)), (t(0.045), 0, 0), (0, t(0.09), t(0.05)), (0, -t(0.025), t(0.045)),
               "wood", stage=0.5, tint=0.4)
    b.prop("block", t(bx0), t(by0), t(SLED_Z), t(bx1), t(by1), t(SLED_Z + 8 * SLAB))
    code = __import__("bo_goods").code("black_marble")
    g = random.Random(b.name.replace("_lod1", "") + " block")
    for k in range(8):
        z = SLED_Z + k * SLAB
        b.store = (0, code, k - 3) if k >= 4 else None  # the slabs over four, while they are left
        inset = 0.004 * (k % 2)  # each sawn slab a hair off the next: the cuts show
        b.cbox(t(bx0 + inset), t(by0 + inset), t(z), t(bx1 - bx0 - 2 * inset), t(by1 - by0 - 2 * inset), t(SLAB - 0.004),
               t(0.01), "black_marble", stage=0.9, tint=g.uniform(0.35, 0.6))
    b.store = None


@makes("water")
def bench(b, rng):
    """In front of the block: the polishing bench, a stone bench with a slab of black marble on it, polished to a
    shine at one end; the rubbing stone of sandstone with its wooden handle (group 1: to and fro); a jar of water."""
    kx, ky = BENCH
    b.prop("polishing bench", t(kx - 0.36), t(ky - 0.23), 0, t(kx + 0.36), t(ky + 0.23), t(BENCH_H + 0.05))
    b.cbox(t(kx - 0.34), t(ky - 0.21), 0, t(0.68), t(0.42), t(BENCH_H), t(0.03), "stone", stage=0.5, tint=0.45)
    b.cbox(t(kx - 0.31), t(ky - 0.18), t(BENCH_H), t(0.62), t(0.36), t(0.05), t(0.008), "black_marble", stage=0.9,
           tint=0.45)
    z0 = BENCH_H + 0.05
    b.prop("rubbing stone", t(kx - STROKE - 0.09), t(ky - 0.13), t(z0), t(kx + STROKE + 0.09), t(ky + 0.13), t(z0 + 0.22))
    b.loop = 1 if b.detail else None
    b.cbox(t(kx - 0.08), t(ky - 0.06), t(z0), t(0.16), t(0.12), t(0.07), t(0.012), "sandstone", stage=0.95, tint=0.5)
    b.log((t(kx), t(ky), t(z0 + 0.07)), (t(kx), t(ky), t(z0 + 0.17)), t(0.014), sides=6 if b.detail else 4, stage=0.95)
    b.log((t(kx), t(ky - 0.12), t(z0 + 0.185)), (t(kx), t(ky + 0.12), t(z0 + 0.185)), t(0.016), sides=6 if b.detail else 4,
          stage=0.95)  # the cross handle the polisher's two hands push
    b.loop = None
    with b.making("water"):  # the jar of water: the slab is ground wet
        D.amphora(b, 3.68, 2.38, scale=0.6, stage=0.9, rng=rng, name="water jar")


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def stock(b, rng):
    """West of the path: polished blocks on two skids waiting for the cart, two below one above a load (up to 4:
    slot 1 loads 1-4)."""
    x0, y0 = STOCK
    code = __import__("bo_goods").code("black_marble")
    for k, sy in enumerate((y0 + 0.1, y0 + 1.3)):
        b.prop("skid %d" % k, t(x0), t(sy - 0.05), 0, t(x0 + 1.15), t(sy + 0.05), t(0.08))
        b.box(t(x0), t(sy - 0.04), 0, t(1.15), t(0.08), t(0.08), "wood", stage=0.5, tint=0.4)
    g = random.Random(b.name.replace("_lod1", "") + " stock")
    for k in range(4):
        cx, cy = x0 + 0.3 + (k % 2) * 0.55, y0 + 0.4 + (k // 2) * 0.68
        b.store = (1, code, k + 1)
        b.prop("black marble load %d" % k, t(cx - 0.26), t(cy - 0.3), t(0.08), t(cx + 0.26), t(cy + 0.3), t(0.62))
        for dx, dz in ((-0.13, 0.0), (0.13, 0.0), (0.0, 0.27)):
            b.cbox(t(cx + dx - 0.12), t(cy - 0.28), t(0.08 + dz), t(0.24), t(0.56), t(0.26), t(0.012), "black_marble",
                   stage=0.96, tint=g.uniform(0.6, 0.85))
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def rack(b, rng):
    """The stonecutters' irons and square on a rack against the hall's south wall, west of the door (ch. 43)."""
    TL.tool_rack(b, 0.95, HALL[1] + HALL[3] + 0.08, 0.0, "x", 1, "mason", width=0.5,
                 kinds=("point", "claw", "chisel", "square"))


def _shaft(b, cx, cy, z0, h, w0, w1, part, tint, stage=0.95):
    """A square shaft tapering from `w0` to `w1` (half widths) over `h`."""
    rings = []
    for zz, w in ((z0, w0), (z0 + h, w1)):
        rings.append([(cx + su * w, cy + sv * w, zz) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    TL._prism(b, rings, part, stage, tint)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth")
def story(b, rng, name):
    """The south-east corner (x 2.55-3.95, y 2.85-3.95)."""
    sx, sy = STORY
    if name == "obelisk":  # a small obelisk of black marble on its plinth, its tip bronze, just polished
        b.prop("obelisk", t(sx - 0.3), t(sy - 0.3), 0, t(sx + 0.3), t(sy + 0.3), t(1.72))
        b.cbox(t(sx - 0.28), t(sy - 0.28), 0, t(0.56), t(0.56), t(0.12), t(0.015), "stone", stage=0.9, tint=0.5)
        b.cbox(t(sx - 0.2), t(sy - 0.2), t(0.12), t(0.4), t(0.4), t(0.18), t(0.012), "black_marble", stage=0.92, tint=0.6)
        _shaft(b, sx, sy, 0.3, 1.2, 0.13, 0.08, "black_marble", 0.75)
        rings = [[(sx + su * 0.08, sy + sv * 0.08, 1.5) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))],
                 [(sx + su * 0.002, sy + sv * 0.002, 1.7) for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))]]
        TL._prism(b, rings, "bronze", 0.95, 0.6)  # the pyramidion, bronze to catch the sun
    elif name == "inlay":  # a sample of pavement laid on the ground: a chequer of black and white marble tiles in a
        # black border (tiles 11 cm deep: a stone thinner than 3/4 of its thickness is built to it, R-019)
        n, m, q = 9, 6, 0.12
        ox, oy = sx - n * q / 2, sy - m * q / 2
        b.prop("pavement sample", t(ox), t(oy), 0, t(ox + n * q), t(oy + m * q), t(0.11))
        if b.detail:
            for i in range(n):
                for j in range(m):
                    edge = i in (0, n - 1) or j in (0, m - 1)
                    part = "black_marble" if edge or (i + j) % 2 == 0 else "marble"
                    b.cbox(t(ox + i * q + 0.004), t(oy + j * q + 0.004), 0, t(q - 0.008), t(q - 0.008), t(0.11), t(0.006),
                           part, stage=0.93, tint=0.75 if part == "marble" else (0.5 if edge else 0.8))
        else:
            b.box(t(ox), t(oy), 0, t(n * q), t(m * q), t(0.11), "black_marble", stage=0.93, tint=0.6)
    else:  # vessels: a crater and bowls of black marble, hollowed, on a bench, a sack of polishing sand by it
        b.prop("vessel bench", t(sx - 0.55), t(sy - 0.22), 0, t(sx + 0.55), t(sy + 0.22), t(0.4))
        for xx in (sx - 0.42, sx + 0.42):
            b.cbox(t(xx - 0.1), t(sy - 0.2), 0, t(0.2), t(0.4), t(0.34), t(0.015), "stone", stage=0.5, tint=0.45)
        b.box(t(sx - 0.55), t(sy - 0.22), t(0.34), t(1.1), t(0.44), t(0.06), "wood", stage=0.6, tint=0.5)
        sides = 18 if b.detail else 6
        b.prop("crater", t(sx - 0.38), t(sy - 0.17), t(0.4), t(sx - 0.04), t(sy + 0.17), t(0.82))
        b.lathe(t(sx - 0.21), t(sy), t(0.4), [(t(0.08), 0), (t(0.08), t(0.03)), (t(0.04), t(0.06)), (t(0.05), t(0.12)),
                                             (t(0.14), t(0.26)), (t(0.16), t(0.36)), (t(0.17), t(0.42)), (t(0.17), t(0.435)),
                                             (t(0.15), t(0.435)), (t(0.14), t(0.37)), (t(0.12), t(0.27)), (t(0.07), t(0.19)),
                                             (t(0.0), t(0.17))],  # hollowed (owner 2026-12-01): a 2 cm wall, the
                # bowl 26 cm deep down to the stem
                "black_marble", sides=sides, stage=0.95, tint=0.8)
        for k, (bx, br) in enumerate(((sx + 0.1, 0.1), (sx + 0.32, 0.08))):  # the bowls
            b.prop("bowl %d" % k, t(bx - br), t(sy - br), t(0.4), t(bx + br), t(sy + br), t(0.47))
            b.lathe(t(bx), t(sy), t(0.4), [(t(br * 0.4), 0), (t(br * 0.85), t(0.035)), (t(br), t(0.07)), (t(br - 0.012), t(0.07)),
                                                  (t(br * 0.78), t(0.036)), (t(br * 0.35), t(0.02)), (t(0.0), t(0.018))],
                    "black_marble", sides=sides, stage=0.95, tint=0.75)
        with b.making("cloth"):  # a linen sack of sand for the polishing, by the bench
            b.prop("sand sack", t(sx - 0.2), t(sy + 0.24), 0, t(sx + 0.1), t(sy + 0.52), t(0.3))
            K.blob(b, (sx - 0.05, sy + 0.38, 0.13), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda x, y, z: 0.13 * (1.0 - 0.18 * max(0.0, y)) * (1.0 - 0.15 * max(0.0, -y)), "linen",
                   rings=8 if b.detail else 4, segs=10 if b.detail else 6, tint=0.6)


def build(b, rng, story_name, wall):
    hall(b, rng, wall)
    block(b, rng)
    bench(b, rng)
    stock(b, rng)
    rack(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 14)
    b.scaffold(height=t(3.2))
    if not b.detail:
        return
    from mathutils import Matrix

    def pose(time):  # three strokes a loop, each out east and back west, easing at the ends
        u = (time % PERIOD) / PERIOD
        dx = STROKE * math.sin(2 * math.pi * 3 * u)
        return {1: Matrix.Translation((t(dx), 0.0, 0.0))}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("polishing bench", "rubbing stone")
