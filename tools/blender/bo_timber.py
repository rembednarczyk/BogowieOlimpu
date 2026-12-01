"""The timber mill (Z:54, P:18; docs/gameplay/05-przemysl-praca.md; docs/STYL-BUDOWLI.md ch. 36).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the mill 2x2 by a road,
12 workers, a risk of fire, no collapse; three lumberjacks fell trees in the forest within reach and bring 25 units
of timber a trip (core/extraction.cpp: a load at every 100 units); up to 4 loads wait (core/logistics.h
kExtractionStock) for the cart, which takes them to a trireme or frigate wharf or a chariot factory that needs wood,
a trading post exporting it or a storehouse, never straight to a building site.
Pattern (S-008, eZeus buildings/etimbermill.cpp and eresourcecollectbuilding.cpp, analysis only): one image of the
mill, the raw timber the lumberjacks bring counted in it (collected again at 4 or fewer), a work overlay while it
has raw timber, the wood waiting by count. The ancient sawyard (common knowledge: Greek and Roman carpentry): logs
brought in with their bark, laid on bearers; a log on high trestles ripped into boards with a frame saw, the frame
straddling the log, worked up and down along it; the sawn boards and beams stacked crosswise to dry; chips and
sawdust under the trestles; the carpenter's axe in a chopping block.

The mill (4 x 4 m): a hut of plastered mudbrick under brown tiles (a workshop, R-018) in the north-east, its door
south to a path to the road; in the north-west the logs the lumberjacks brought on two bearers, two a trip (slot 0,
trips 1-3: the units under a load, 25 a trip; gdext fruit_units["wood"]); in the middle a log on two trestles, the
west half ripped into three boards, the frame saw in it working up and down (group 1 of the work loop); south of it
the sawn timber waiting for the cart, a stack of beams laid crosswise a load (slot 1, loads 1-4; gdext
output_loads); east of the path firewood and a chopping block with its axe; the story in the south-west corner.
"""
import math
import random

import bo_corral as CO
import bo_detail as D
import bo_growers as GR
import bo_market as M
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

WALL_Z, WALL_H = 0.3, 1.9
HUT = (2.05, 0.35, 1.7, 1.5)  # the hut's walls (m): x, y, w, d
DOOR = (0.45, 0.8, 1.75)  # from its front's west end: x 2.5-3.3 m
PATH = (2.55, 3.25)  # the path from the door to the road
LOGS = (0.3, 1.8, 0.45, 1.55)  # the log pile: x0, x1, y0, y1
LOG_R = 0.12
TRESTLE_Y = 2.45  # the sawn log's axis
LOG_X = (0.35, 2.35)  # the sawn log's ends
LOG_Z = 1.05  # its axis' height
SAW_R = 0.13  # its radius
TRESTLES = (0.6, 2.1)
SAW_X = 1.45  # the frame saw's plane: the log ripped west of it
FRAME = (0.55, 1.6, 0.3)  # the frame's bottom and top bars, its stiles' half spacing
STROKE = 0.17  # the saw's travel each way (m)
STOCK = (1.5, 2.95)  # the sawn timber: its north-west corner (2 x 2 loads of 0.5 m)
PERIOD = 4.0
STORIES = {"wheel": "koło: koło wozu złożone na pniu u kołodzieja, zapasowe szprychy obok",
           "rib": "wręga: dębowa wręga statku ciosana na niskich kozłach, ciosło obok",
           "artemis": "ołtarzyk Artemidy: ołtarz ze zrzuconym porożem jelenia, gałązka sosny u stóp"}


def hut(b, rng, wall):
    """The hut in the north-east: plastered mudbrick under brown tiles, its door south to the path."""
    x, y, w, d = HUT
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.3, plaster="plaster", doors=[("s", DOOR[0], DOOR[1], DOOR[2])],
         windows=[("e", "mid", 0.4, 1.1, 0.35)])
    D.tiled_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.7 * D.ROOF_STEEP, rng, along_x=True, overhang=0.25,
                 tiles="roof_brown")
    dx0, dx1 = PATH
    b.solid("path", t(dx0), t(y + d + 0.05), 0, t(dx1), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.75:
        for cx in (dx0 + g.uniform(0.02, 0.06), dx0 + 0.36 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.3, 0.33)), t(0.38), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.45


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def log_pile(b, rng):
    """The logs the lumberjacks brought, with their bark, along x on two bearers: four below, three on them; two a
    trip of 25 units (slot 0 trips 1-2 the lower ones), the third trip the three above."""
    x0, x1, y0, y1 = LOGS
    for k, bx in enumerate((x0 + 0.25, x1 - 0.25)):
        b.prop("bearer %d" % k, t(bx - 0.06), t(y0), 0, t(bx + 0.06), t(y1), t(0.1))
        b.log((t(bx), t(y0 + 0.02), t(0.05)), (t(bx), t(y1 - 0.02), t(0.05)), t(0.05), sides=8 if b.detail else 4,
              stage=0.5, tint=0.3)
    code = __import__("bo_goods").code("wood")
    g = random.Random(b.name.replace("_lod1", "") + " logs")
    b.prop("log pile", t(x0), t(y0), t(0.1), t(x1), t(y1), t(0.1 + 2 * LOG_R + math.sqrt((2 * LOG_R) ** 2 - 0.1325 ** 2)))
    ys = [y0 + 0.15 + k * 0.265 for k in range(4)]
    z0 = 0.1 + LOG_R
    rise = math.sqrt((2 * LOG_R) ** 2 - (0.265 / 2) ** 2)
    pieces = [(ys[k], z0, 1 + k // 2) for k in range(4)] + [((ys[k] + ys[k + 1]) / 2, z0 + rise, 3) for k in range(3)]
    for k, (cy, cz, trip) in enumerate(pieces):
        b.store = (0, code, trip)
        r = LOG_R - g.uniform(0.0, 0.015)
        b.log((t(x0 + g.uniform(0.0, 0.06)), t(cy), t(cz - LOG_R + r)), (t(x1 - g.uniform(0.0, 0.06)), t(cy), t(cz - LOG_R + r)),
              t(r), sides=12 if b.detail else 6, stage=0.97, tint=g.uniform(0.65, 0.95), grain_tint=g.uniform(0.4, 0.8))
    b.store = None


def saw_bench(b, rng):
    """The log on two trestles, ripped from the west: three boards west of the saw, the bark on east of it; the
    frame saw straddling it (group 1); chips and sawdust under it."""
    ty = TRESTLE_Y
    top = LOG_Z - SAW_R
    for k, tx in enumerate(TRESTLES):
        b.prop("trestle %d" % k, t(tx - 0.06), t(ty - 0.4), 0, t(tx + 0.06), t(ty + 0.4), t(top))
        for side in (-1, 1):  # the legs splayed out across the log; the foot's cut square to the leg, so lifted
            b.log((t(tx), t(ty + side * 0.36), t(0.012)), (t(tx), t(ty + side * 0.14), t(top - 0.06)), t(0.04),
                  sides=7 if b.detail else 4, stage=0.5, tint=0.35)
        b.cbox(t(tx - 0.05), t(ty - 0.26), t(top - 0.1), t(0.1), t(0.52), t(0.1), t(0.01), "wood", stage=0.52, tint=0.45)
    lx0, lx1 = LOG_X
    b.prop("sawn log", t(lx0), t(ty - SAW_R), t(top), t(lx1), t(ty + SAW_R), t(LOG_Z + SAW_R))
    b.log((t(SAW_X - 0.01), t(ty), t(LOG_Z)), (t(lx1), t(ty), t(LOG_Z)), t(SAW_R), sides=14 if b.detail else 6,
          stage=0.6, tint=0.8, grain_tint=0.7)
    for off in (-0.087, 0.0, 0.087):  # the boards ripped off it, a saw's kerf between them
        half = math.sqrt(SAW_R ** 2 - (abs(off) + (0.037 if off else 0.0)) ** 2) if off else SAW_R
        b.cbox(t(lx0), t(ty + off - 0.0385), t(LOG_Z - half), t(SAW_X - lx0), t(0.077), t(2 * half), t(0.006), "wood",
               stage=0.6, tint=0.62)
    # The frame saw (group 1, a part of the work loop: no box of its own, ch. 3 point 6a): two stiles, a bar below the log and one above it, the blade between them through
    # the cut; the top bar runs out past the stiles as handles.
    fz0, fz1, fh = FRAME
    b.loop = 1 if b.detail else None
    for side in (-1, 1):
        b.box(t(SAW_X - 0.02), t(ty + side * fh - 0.02), t(fz0), t(0.04), t(0.04), t(fz1 - fz0), "wood", stage=0.95, tint=0.5)
    b.box(t(SAW_X - 0.025), t(ty - fh - 0.02), t(fz0 - 0.03), t(0.05), t(2 * fh + 0.04), t(0.04), "wood", stage=0.95, tint=0.45)
    b.box(t(SAW_X - 0.025), t(ty - fh - 0.18), t(fz1), t(0.05), t(2 * fh + 0.36), t(0.04), "wood", stage=0.95, tint=0.45)
    b.box(t(SAW_X - 0.03), t(ty - 0.002), t(fz0 + 0.01), t(0.06), t(0.004), t(fz1 - fz0 - 0.02), "iron", stage=0.96, tint=0.5)
    b.loop = None
    with b.making("wood"):  # chips and sawdust under the saw
        b.prop("chips", t(SAW_X - 0.45), t(ty - 0.3), 0, t(SAW_X + 0.45), t(ty + 0.3), t(0.02))
        g = random.Random(b.name.replace("_lod1", "") + " chips")
        for k in range(18 if b.detail else 0):
            cx, cy = g.uniform(SAW_X - 0.4, SAW_X + 0.35), g.uniform(ty - 0.26, ty + 0.22)
            s = g.uniform(0.025, 0.05)
            b.cbox(t(cx), t(cy), 0, t(s), t(s * 0.6), t(0.012), t(0.003), "lath", stage=0.96, tint=g.uniform(0.4, 0.8))


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("wood")
def stock(b, rng):
    """The sawn timber waiting for the cart south of the trestles: a load a stack of three beams on three across,
    two by two (slot 1, loads 1-4)."""
    x0, y0 = STOCK
    code = __import__("bo_goods").code("wood")
    g = random.Random(b.name.replace("_lod1", "") + " stock")
    for k in range(4):
        cx, cy = x0 + 0.25 + (k % 2) * 0.5, y0 + 0.25 + (k // 2) * 0.5
        b.store = (1, code, k + 1)
        b.prop("wood load %d" % k, t(cx - 0.22), t(cy - 0.22), 0, t(cx + 0.22), t(cy + 0.22), t(0.25))
        for o in (-0.15, 0.0, 0.15):
            b.cbox(t(cx + o - 0.055), t(cy - 0.21), 0, t(0.11), t(0.42), t(0.11), t(0.008), "wood", stage=0.97,
                   tint=g.uniform(0.5, 0.75))
            b.cbox(t(cx - 0.21), t(cy + o - 0.055), t(0.12), t(0.42), t(0.11), t(0.11), t(0.008), "wood", stage=0.97,
                   tint=g.uniform(0.5, 0.75))
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def firewood(b, rng):
    """East of the path, along the east edge: firewood split from the offcuts, the chopping block and its axe."""
    D.woodpile(b, 3.4, 2.05, rng, along_x=False, length=0.95, depth=0.42, height=0.5, name="firewood")


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("plant")
def story(b, rng, name):
    """The south-west corner (x 0.1-1.45, y 2.95-3.95)."""
    if name == "wheel":  # a cart's wheel laid on a stump, spare spokes by it
        b.prop("stump", t(0.6), t(3.29), 0, t(0.92), t(3.61), t(0.4))
        b.log((t(0.76), t(3.45), 0), (t(0.76), t(3.45), t(0.4)), t(0.16), sides=14 if b.detail else 6, stage=0.9, tint=0.5)
        b.prop("wheel", t(0.33), t(3.02), t(0.4), t(1.19), t(3.88), t(0.57))
        M._wheel(b, 0.76, 3.45, 0.48, (0.0, 0.0, 1.0), r=0.4)
        b.prop("spokes", t(1.25), t(3.05), 0, t(1.43), t(3.9), t(0.04))
        for k in range(3):
            b.box(t(1.27 + k * 0.05), t(3.1), 0, t(0.035), t(0.75), t(0.035), "wood", stage=0.92, tint=0.55 + 0.1 * k)
    elif name == "rib":  # an oak frame of a ship roughed out on two low trestles, the adze beside it
        for k, tx in enumerate((0.35, 1.15)):
            b.prop("low trestle %d" % k, t(tx - 0.05), t(3.05), 0, t(tx + 0.05), t(3.85), t(0.32))
            b.box(t(tx - 0.04), t(3.1), 0, t(0.08), t(0.7), t(0.32), "wood", stage=0.5, tint=0.45)
        b.prop("rib", t(0.2), t(3.1), t(0.32), t(1.35), t(3.8), t(0.46))
        pts = [(0.25 + 1.05 * f, 3.15 + 0.6 * math.sin(math.pi * f) * (1 - 0.3 * f), 0.39) for f in [i / 10 for i in range(11)]]
        b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in pts], t(0.065), "dark_wood", sides=6 if b.detail else 4,
                    stage=0.9, caps=True)
        b.prop("adze", t(0.55), t(3.85), 0, t(1.0), t(3.95), t(0.04))
        b.box(t(0.6), t(3.88), 0, t(0.36), t(0.025), t(0.025), "wood", stage=0.95, tint=0.5)
        b.box(t(0.55), t(3.87), 0, t(0.06), t(0.07), t(0.015), "iron", stage=0.95)
    else:  # artemis: an altar, a stag's shed antlers on it, a sprig of pine at its foot
        GR._altar(b, 0.45, 3.25)
        b.prop("antlers", t(0.43), t(3.19), t(0.78), t(0.99), t(3.63), t(0.9))
        for k, (ax, ay) in enumerate(((0.5, 3.37), (0.45, 3.57))):  # the pair laid side by side, tines to the north
            antler(b, ax, ay, 0.78, 0.42 - 0.02 * k, seed=k)
        with b.making("plant"):
            b.prop("pine sprig", t(0.45), t(3.72), 0, t(0.95), t(3.86), t(0.04))
            b.log((t(0.48), t(3.79), t(0.012)), (t(0.92), t(3.79), t(0.012)), t(0.01), sides=4, stage=0.95, tint=0.4)
            for k in range(8 if b.detail else 2):
                lx = 0.52 + k * 0.05
                b.obox((t(lx), t(3.79), t(0.02)), (t(0.02), 0, 0), (0, t(0.045), 0), (0, 0, t(0.004)), "leaves",
                       stage=0.95, tint=0.25)


def antler(b, x, y, z0, length, seed=0):
    """A red deer's shed antler lying on its side on a flat top, its base (x, y) to the west, the beam east: the
    burr, a ring of knobs where it parted from the skull; the beam thick and rough at the base, bowed and thinning
    to the crown; the brow and bez tines low on it, the trez tine halfway, the crown a fork; each tine curving up
    out of the beam and tapering to a pale polished point (the beam darker). The beam rests at its base and its
    crown, lifted a little between them; it lies rolled a little, so its tines point north (-y), away from the
    camera, and rise slantwise off the top (owner 2026-11-30: "popraw poroże"). Beam and tines smooth tapering
    tubes (bo_corral.limb, as the cattle's horns)."""
    g = random.Random(b.name.replace("_lod1", "") + " antler %d" % seed)
    n = 12 if b.detail else 5

    def r_at(f):  # the beam's radius: 2.4 cm over the burr to 1.2 cm at the crown
        return 0.024 - 0.012 * f

    def beam_pt(f):
        cy = 0.025 * math.sin(math.pi * f) - 0.03 * f ** 3  # bowed away from the tines, the crown turning back
        return (x + length * f, y + cy, z0 + r_at(f) + 0.022 * math.sin(math.pi * f))

    pts = [beam_pt(i / n) for i in range(n + 1)]
    CO.limb(b, pts, [r_at(i / n) for i in range(n + 1)], "antler", tint=0.35, fine=b.detail)  # one smooth tapering beam
    if b.detail:  # the burr: a knobbly ring round the base
        bx, by, bz = pts[0]
        for k in range(9):
            a = 2 * math.pi * k / 9
            K.blob(b, (bx + 0.004, by + 0.028 * math.cos(a), bz + 0.028 * math.sin(a)), (1, 0, 0), (0, 0, 1),
                   (0, 1, 0), lambda a_, e, f: 0.008, "antler", rings=3, segs=5, tint=0.25)
        K.blob(b, (bx - 0.002, by, bz), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda a_, e, f: 0.024, "antler", rings=4,
               segs=8, tint=0.35)  # the pedicle's scar
    # The tines: (where on the beam, length, angle off the beam, rise); the crown's fork at the end.
    tines = [(0.08, 0.14, 1.1, 0.09), (0.2, 0.1, 1.0, 0.07), (0.52, 0.11, 1.15, 0.08), (0.84, 0.08, 0.8, 0.06),
             (0.93, 0.07, -0.35, 0.05)]  # brow, bez, trez, the crown's fork (the last off the beam's far side)
    if not b.detail:
        tines = tines[:1] + tines[2:3]
    for f, ln, ang, rise in tines:
        ln *= g.uniform(0.9, 1.1)
        bx, by, bz = beam_pt(f)
        m = 5 if b.detail else 2
        tp = []
        for i in range(m + 1):  # out of the beam nearly level, then curving up and forward to its point
            u = i / m
            a = ang * (1.0 - 0.3 * u)
            tp.append((bx + ln * u * math.cos(a), by - ln * u * math.sin(a), bz + rise * u ** 1.8))
        CO.limb(b, tp, [r_at(f) * 0.8 * (1.0 - 0.85 * (i / m) ** 1.3) for i in range(m + 1)], "antler", tint=0.75,
                fine=b.detail)


def build(b, rng, story_name, wall):
    hut(b, rng, wall)
    log_pile(b, rng)
    saw_bench(b, rng)
    stock(b, rng)
    firewood(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 14)
    b.scaffold(height=t(3.0))
    if not b.detail:
        return
    from mathutils import Matrix

    def pose(time):
        f = math.sin(2 * math.pi * 2 * (time % PERIOD) / PERIOD)  # two strokes a loop, easing at each end
        return {1: Matrix.Translation((0.0, 0.0, t(STROKE * f)))}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("sawn log",)
