"""The olive press (Z:55-56; docs/gameplay/05-przemysl-praca.md; docs/STYL-BUDOWLI.md ch. 30).

Mechanics unchanged (data/production.json, data/building_stats.json): 2x2 by a road, 12 workers, damage risk (it can
collapse; no fire), takes olives (from a growers' lodge, a storehouse or an import) and holds up to 3 loads of them,
makes 6 loads of oil a year at full staffing, one olive load to one oil load; its cart takes the oil away. Pattern
(S-008, eZeus buildings/eolivepress.cpp, eprocessingbuilding.cpp; analysis only): one image with a work overlay,
the raw count up to its maximum. The ancient press (common knowledge of Greek olive mills): olives crushed in a
stone basin by two stones turning on an upright (the trapetum), the paste in reed frails stacked on a stone bed
under a long beam weighted at its end, the oil running to a vat.

Here: the workshop at the back under brown tiles (production, ch. 2); east of it a lean-to over the beam press;
in front the crushing mill (group 1 of the work loop: its stones turn, half a turn in 4 s; the beam's end dips,
group 2); west of the path the olives waiting (a basket a load, up to 3: slot 0) and the oil (an amphora a load, up
to 4: slot 1; boot.gd press_slots); the story in the south-east corner.
"""
import math
import random

import bo_detail as D
import bo_goods as GD
import bo_growers as GR
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

HALL = (0.3, 0.3, 2.0, 1.7)  # the workshop's walls (m)
WALL_Z, WALL_H = 0.25, 2.0
DOOR = (0.6, 0.8, 1.7)  # from its front's west end: x 0.9-1.7 m
MILL = (2.35, 3.05)  # the crushing mill's middle (m)
BEAM_X = 3.12  # the press beam's line (m)
ANCHOR = (BEAM_X, 0.55, 1.25)  # where the beam's end sits in the pier (m)
PERIOD = 8.0  # the work loop: the mill's rollers go round once, the press works twice (4 s each)
PRESS_CYCLES = 2
ROLLER_R, ROLLER_D, ROLLER_W = 0.2, 0.2, 0.16  # the mill's rollers: radius, their middle's distance from the upright,
# their width (m); rolling without slipping each turns once on its own axle per turn round the upright (D = R)
AXLE_Z = 0.44


def hall(b, rng, room):
    x, y, w, d = HALL
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    room(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="mudbrick", plaster="plaster",
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("w", "mid", 0.4, 1.0, 0.4)])
    D.tiled_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.75 * D.ROOF_STEEP, rng, along_x=True, overhang=0.22, tiles="roof_brown")
    dx = x + DOOR[0]  # stepping stones to the road (south)
    b.solid("path", t(dx - 0.05), t(y + d + 0.05), 0, t(dx + DOOR[1] + 0.05), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.8:
        b.cbox(t(dx + g.uniform(0.05, 0.25)), t(yy), 0, t(g.uniform(0.4, 0.5)), t(0.32), t(0.11), t(0.03), "stone",
               stage=0.1, tint=g.uniform(0.35, 0.65))
        yy += 0.42


LEAN_LOW, LEAN_HIGH = 1.66, 1.88  # the lean-to roof's eave and its high edge at the workshop's gable (m)


def lean_to(b, rng):
    """The lean-to east of the workshop over the press: three posts on its east side, its roof falling east from the
    workshop's gable."""
    x0 = HALL[0] + HALL[2]
    # The floor under the lean-to (owner 2026-12-01: every open workshop has one), from the workshop's wall out to
    # the posts; the posts and what works under the lean-to stand on it (build: b.raised).
    D.workshop_floor(b, x0, 0.3, 3.92, 2.36, rng)
    F = D.FLOOR
    for py in (0.4, 1.35, 2.25):
        b.prop("post %.2f" % py, t(3.74), t(py - 0.06), t(F), t(3.86), t(py + 0.06), t(LEAN_LOW - 0.1))
        b.log((t(3.8), t(py), t(F)), (t(3.8), t(py), t(LEAN_LOW - 0.08)), t(0.05), sides=8, stage=0.5, tint=0.45)
    b.prop("eave beam", t(3.74), t(0.34), t(LEAN_LOW - 0.1), t(3.86), t(2.31), t(LEAN_LOW))
    b.log((t(3.8), t(0.34), t(LEAN_LOW - 0.05)), (t(3.8), t(2.31), t(LEAN_LOW - 0.05)), t(0.045), sides=8, stage=0.55,
          tint=0.5)
    # its high edge tucked under the workshop's gable eaves (owner 2026-11-30: the lean-to cut into the roof): the
    # workshop's eaves fall to about 2 m at its corners, over the lean-to's first 0.22 m
    D.shed_roof(b, x0 + 0.03, 0.28, 3.95 - x0 - 0.03, 2.1, LEAN_LOW, LEAN_HIGH, rng, falls="e", overhang=0.0,
                tiles="roof_brown")


STACK_Z, STACK_TOP = 0.32, 0.98  # the press bed's top, the block's top (under the beam)
BEAM_END = (2.18, 0.0)  # the beam's south end (y, z): set below so the beam lies on the block
SQUEEZE = 0.7  # the stack pressed to this share of its height, the oil run out
BULGE = 0.4  # the frails spread out as they are squeezed: width share per share of height lost


def _beam_drop(top):
    """The beam's angle (rad, down) lying on a block whose top is at `top`: the beam (radius 0.08) bears on the
    block's middle (y 1.28), bedded 2 cm into its top so that it reads as pressing from the camera."""
    ax_, ay_, az_ = ANCHOR
    a = 0.0
    for _ in range(20):
        a = math.atan2(az_ - (top + 0.08 / math.cos(a) - 0.02), 1.28 - ay_)
    return a


def press_pose(tt):
    """The press through the loop (share 0-1 of it): the stack's height share and the beam's dip from lying on the
    full stack. The wound-up beam drops onto the stack (0-0.2), the weight squeezes it (0.2-0.7, slowing as the
    paste gives), the beam is wound up off it and the frails restacked (0.7-1)."""
    ease = lambda u: u * u * (3 - 2 * u)
    lift = -0.07
    rest = _beam_drop(STACK_TOP)
    contact = lambda s: _beam_drop(STACK_Z + (STACK_TOP - STACK_Z) * s) - rest
    if tt < 0.2:
        return 1.0, lift * (1 - (tt / 0.2) ** 2)  # falling, faster as it goes
    if tt < 0.7:
        u = (tt - 0.2) / 0.5
        s = 1 - (1 - SQUEEZE) * (1 - (1 - u) ** 3)
        return s, contact(s)
    u = ease((tt - 0.7) / 0.3)
    return SQUEEZE + (1 - SQUEEZE) * u, contact(SQUEEZE) + (lift - contact(SQUEEZE)) * u


BEAM_END = (2.18, ANCHOR[2] - (2.18 - ANCHOR[1]) * math.tan(_beam_drop(STACK_TOP)))


def press_matrices(tt):
    """The press's loop groups at share `tt` of the loop (Blender's frame): 2 the beam turning on its anchor, 3 the
    stack squeezed down onto the bed and spreading, 4 the rope and weight hanging straight from the beam's end."""
    from mathutils import Matrix, Vector
    s, dip = press_pose(tt)
    pivot = Vector((t(ANCHOR[0]), -t(ANCHOR[1]), t(ANCHOR[2])))
    beam = Matrix.Translation(pivot) @ Matrix.Rotation(dip, 4, "X") @ Matrix.Translation(-pivot)
    end = Vector((t(ANCHOR[0]), -t(BEAM_END[0]), t(BEAM_END[1])))
    mid = Vector((t(ANCHOR[0]), -t(1.28), t(STACK_Z)))
    w = 1 + BULGE * (1 - s)
    squeeze = Matrix.Translation(mid) @ Matrix.Diagonal((w, w, s, 1.0)) @ Matrix.Translation(-mid)
    return {2: beam, 3: squeeze, 4: Matrix.Translation(beam @ end - end)}


@makes("food", "reed", "oil")
def press(b, rng):
    """The beam press under the lean-to: a stone pier at the north holding the beam's end, a stone bed with a
    groove round it and a spout to a vat of oil, frails of olive paste stacked on it under a block, the beam over
    them, a stone weight hung at its south end (group 2 of the work loop: the beam dips and rises)."""
    from mathutils import Matrix
    ax, ay, az = ANCHOR
    ph = 1.55 - D.FLOOR  # the pier on the lean-to's floor, its top under the low roof as before
    b.solid("pier", t(ax - 0.2), t(0.34), 0, t(ax + 0.2), t(0.72), t(ph))
    b.cbox(t(ax - 0.2), t(0.34), 0, t(0.4), t(0.38), t(ph), t(0.02), "stone", stage=0.3, tint=0.45)
    b.box(t(ax - 0.1), t(0.68), t(az - 0.12), t(0.2), t(0.06), t(0.22), "dark_wood", stage=0.35)  # the niche's lintel
    b.solid("press bed", t(ax - 0.3), t(1.0), 0, t(ax + 0.3), t(1.56), t(0.32))
    b.cbox(t(ax - 0.3), t(1.0), 0, t(0.6), t(0.56), t(0.32), t(0.02), "stone", stage=0.3, tint=0.55)
    b.lathe(t(ax), t(1.28), t(0.32), [(t(0.25), 0), (t(0.25), t(0.02)), (t(0.21), t(0.02)), (t(0.21), t(0.005))], "stone",
            sides=20 if b.detail else 8, stage=0.32, tint=0.6)  # the groove's lip
    b.lathe(t(ax), t(1.28), t(0.32), [(t(0.245), 0), (t(0.212), t(0.004))], "oil", sides=20 if b.detail else 8,
            stage=0.96)  # oil pressed out, run into the groove
    vx, vy = 3.58, 1.2  # the vat east of the bed, towards the camera under the lean-to
    b.prop("spout", t(ax + 0.3), t(vy - 0.04), t(0.24), t(3.5), t(vy + 0.04), t(0.3))
    b.box(t(ax + 0.3), t(vy - 0.03), t(0.24), t(3.5 - ax - 0.3), t(0.06), t(0.04), "stone", stage=0.33, tint=0.5)  # over the vat's mouth
    b.box(t(ax + 0.3), t(vy - 0.01), t(0.28), t(3.49 - ax - 0.3), t(0.02), t(0.004), "oil", stage=0.96)  # oil running down it
    b.prop("oil vat", t(vx - 0.15), t(vy - 0.15), 0, t(vx + 0.15), t(vy + 0.15), t(0.24))
    b.lathe(t(vx), t(vy), 0, [(t(0.12), 0), (t(0.145), t(0.22)), (t(0.135), t(0.24)), (t(0.12), t(0.215))], "stone",
            sides=18 if b.detail else 6, stage=0.33, tint=0.4, top="oil")  # full to the brim
    b.prop("press stack", t(ax - 0.22), t(1.06), t(0.32), t(ax + 0.22), t(1.5), t(0.98))
    b.loop = 3 if b.detail else None  # the stack, squeezed under the beam
    for k in range(4):  # frails of reed, the paste pressed between them
        z = 0.32 + k * 0.08
        b.lathe(t(ax), t(1.28), t(z), [(t(0.0), 0), (t(0.2), t(0.005)), (t(0.21), t(0.03)), (t(0.2), t(0.055)), (t(0.0), t(0.06))],
                "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.4 + 0.08 * k)
        b.lathe(t(ax), t(1.28), t(z + 0.055), [(t(0.19), 0), (t(0.0), t(0.012))], "olive_ripe", sides=14, stage=0.96)
    b.box(t(ax - 0.21), t(1.07), t(0.64), t(0.42), t(0.42), t(0.07), "wood", stage=0.9, tint=0.5)  # the board on top
    b.box(t(ax - 0.08), t(1.2), t(0.71), t(0.16), t(0.16), t(0.27), "wood", stage=0.9, tint=0.4)  # a block under the beam
    b.loop = 2 if b.detail else None
    end_y, end_z = BEAM_END
    b.prop("press beam", t(ax - 0.1), t(0.72), t(STACK_TOP), t(ax + 0.1), t(1.5), t(az + 0.1))  # over the stack
    b.prop("press beam end", t(ax - 0.1), t(1.5), t(end_z - 0.09), t(ax + 0.1), t(end_y + 0.08), t(STACK_TOP + 0.04))
    b.log((t(ax), t(ay), t(az)), (t(ax), t(end_y), t(end_z)), t(0.08), sides=10 if b.detail else 6, stage=0.6,
          tint=0.35)  # lying on the block
    b.loop = 4 if b.detail else None  # the rope and weight hang straight from the beam's end, the weight 6 cm
    # shorter on its rope since the floor (2026-12-01): at the beam's lowest it stops 4 cm over the flags
    b.tube_path([(t(ax), t(end_y - 0.05), t(end_z)), (t(ax), t(end_y - 0.05), t(0.72))], t(0.012), "rope", sides=5,
                stage=0.6)
    b.prop("weight", t(ax - 0.18), t(end_y - 0.23), t(0.36), t(ax + 0.18), t(end_y + 0.13), t(end_z - 0.09))  # with its rope, hung from the beam
    b.lathe(t(ax), t(end_y - 0.05), t(0.38), [(t(0.0), 0), (t(0.15), t(0.03)), (t(0.17), t(0.18)), (t(0.13), t(0.32)),
                                              (t(0.0), t(0.34))], "stone", sides=14 if b.detail else 6, stage=0.6, tint=0.45)
    b.loop = None


def mill(b, rng):
    """The crushing mill (trapetum) in front: a round stone basin heaped with olives, an upright in its middle, two
    stone rollers on a wooden axle across it. They go round the upright once in the loop (8 s: a whole turn, so the
    loop joins without a jump) and roll on the paste, each turning on the axle (groups 1 the axle, 5 and 6 the
    rollers; an iron cross on each one's outer face shows it turning)."""
    from mathutils import Matrix
    cx, cy = MILL
    b.prop("mill", t(cx - 0.55), t(cy - 0.55), 0, t(cx + 0.55), t(cy + 0.55), t(0.86))
    b.lathe(t(cx), t(cy), 0, [(t(0.5), 0), (t(0.55), t(0.35)), (t(0.52), t(0.4)), (t(0.46), t(0.4)), (t(0.42), t(0.22)),
                              (t(0.12), t(0.2)), (t(0.1), t(0.2))], "stone", sides=28 if b.detail else 10, stage=0.3, tint=0.5)
    b.lathe(t(cx), t(cy), t(0.2), [(t(0.09), 0), (t(0.08), t(0.55)), (t(0.1), t(0.6)), (t(0.06), t(0.62))], "stone",
            sides=12 if b.detail else 6, stage=0.32, tint=0.6)  # the upright
    with b.making("oil"):  # the oil crushed out, standing in the basin round the paste
        b.lathe(t(cx), t(cy), t(0.2), [(t(0.45), 0), (t(0.45), t(0.06)), (t(0.11), t(0.06)), (t(0.11), 0)], "oil",
                sides=28 if b.detail else 10, stage=0.96)
    with b.making("food"):  # olives in the basin, round the stones' path
        b.lathe(t(cx), t(cy), t(0.2), [(t(0.42), 0), (t(0.4), t(0.04)), (t(0.3), t(0.07)), (t(0.14), t(0.04)), (t(0.12), t(0.0))],
                "olive_ripe", sides=24 if b.detail else 8, stage=0.96, tint=0.45, shape=lambda a: 1.0 + 0.03 * math.sin(9 * a))
        if b.detail:
            g = random.Random(b.name + " mill")
            for k in range(30):
                a, r = g.uniform(0, 2 * math.pi), g.uniform(0.16, 0.4)
                GR.berry(b, cx + r * math.cos(a), cy + r * math.sin(a), 0.25, 0.013, ("olive_ripe", "olive")[k % 4 == 0],
                         tint=g.uniform(0.3, 0.7))
    b.loop = 1 if b.detail else None
    az_ = AXLE_Z
    b.log((t(cx - 0.36), t(cy), t(az_)), (t(cx + 0.36), t(cy), t(az_)), t(0.03), sides=8, stage=0.6, tint=0.45)  # the axle
    r, d, w = ROLLER_R, ROLLER_D, ROLLER_W
    for side, group in ((-1, 5), (1, 6)):  # the two rollers, bevelled cylinders of stone
        b.loop = group if b.detail else None
        K.revolve(b, (cx + side * (d - w / 2), cy, az_), (side, 0.0, 0.0),
                  [(0.0, 0.0), (r - 0.03, 0.0), (r - 0.005, 0.012), (r, 0.035), (r, w - 0.035), (r - 0.005, w - 0.012),
                   (r - 0.03, w), (0.0, w)], "stone", sides=20 if b.detail else 8, stage=0.6, tint=0.62)
        if b.detail:
            fx = cx + side * (d + w / 2 + 0.004)
            for dy, dz in ((1, 0), (0, 1)):  # an iron cross clamped on the outer face
                b.tube_path([(t(fx), t(cy - dy * 0.15), t(az_ - dz * 0.15)), (t(fx), t(cy + dy * 0.15), t(az_ + dz * 0.15))],
                            t(0.012), "iron", sides=5, stage=0.62)
    b.loop = None
    if not b.detail:
        return
    from mathutils import Vector
    mid = (t(cx), -t(cy), 0.0)
    hub = Vector((0.0, -t(cy), t(az_)))

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        a = 2 * math.pi * tt
        turn = Matrix.Translation(mid) @ Matrix.Rotation(a, 4, "Z") @ Matrix.Translation((-mid[0], -mid[1], 0.0))
        lift = Matrix.Translation((0.0, 0.0, t(D.FLOOR)))  # the press stands on the lean-to's floor
        out = {1: turn, **{g: lift @ m @ lift.inverted() for g, m in press_matrices((PRESS_CYCLES * tt) % 1.0).items()}}
        for side, group in ((-1, 5), (1, 6)):  # rolling: the roller on +x moving +y turns backwards round x
            out[group] = turn @ Matrix.Translation(hub) @ Matrix.Rotation(-side * a * ROLLER_D / ROLLER_R, 4, "X") \
                @ Matrix.Translation(-hub)
        return out
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("mill", "press beam", "press beam end", "weight", "press stack", "pier")


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def stock(b, rng):
    """West of the path: a basket of olives for each load waiting to be pressed (up to 3, data/production.json
    input_capacity: slot 0) and an amphora of oil for each load waiting for the cart (up to 4: slot 1)."""
    olives, oil = GD.code("olives"), GD.code("olive_oil")
    for k, (cx, cy) in enumerate(((0.28, 2.44), (0.64, 2.46), (0.34, 2.8))):
        b.store = (0, olives, k + 1)
        GR.basket(b, cx, cy, rng, "olive basket %d" % k, "olives")
    for k, (cx, cy) in enumerate(((0.29, 3.2), (0.66, 3.22), (0.3, 3.6), (0.65, 3.62))):
        b.store = (1, oil, k + 1)
        D.amphora(b, cx, cy, scale=0.7, rng=rng, name="oil amphora %d" % k)
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """The south-east corner (x 2.95-3.85, y 2.5-3.9): "vats" three stepped stone basins where the oil settles, a
    ladle; "pithoi" two big storage jars, one lidded, a scoop; "pomace" the pressed paste heaped to dry, cakes of it
    stacked for fuel, an empty frail."""
    if name == "vats":
        for k in range(3):  # round stone basins stepping down, each a little lower
            cx, cy = 3.18 + k * 0.24, 2.75 + k * 0.4
            h = 0.42 - k * 0.1
            b.solid("vat %d" % k, t(cx - 0.18), t(cy - 0.18), 0, t(cx + 0.18), t(cy + 0.18), t(h))
            with b.making("oil"):
                b.lathe(t(cx), t(cy), 0, [(t(0.18), 0), (t(0.18), t(h)), (t(0.14), t(h)), (t(0.14), t(h - 0.06))], "stone",
                        sides=18 if b.detail else 6, stage=0.3, tint=0.45 + 0.05 * k, top="oil")
        b.prop("ladle", t(3.0), t(2.66), t(0.42), t(3.3), t(2.74), t(0.5))  # laid across the first basin
        b.log((t(3.02), t(2.7), t(0.45)), (t(3.26), t(2.7), t(0.47)), t(0.01), sides=5, stage=0.95, tint=0.5)
        b.lathe(t(3.26), t(2.7), t(0.43), [(t(0.0), 0), (t(0.035), t(0.01)), (t(0.04), t(0.03))], "bronze", sides=10, stage=0.95)
    elif name == "pithoi":
        D.pithos(b, 3.2, 2.85, scale=0.75, rng=rng, name="pithos 0", lid=True)
        D.pithos(b, 3.55, 3.45, scale=0.7, rng=rng, name="pithos 1")
        b.prop("scoop", t(3.0), t(3.6), 0, t(3.25), t(3.85), t(0.12))
        b.lathe(t(3.12), t(3.72), 0, [(t(0.0), 0), (t(0.1), t(0.02)), (t(0.11), t(0.08)), (t(0.1), t(0.08))], "wood",
                sides=12, stage=0.95, tint=0.5)
    else:  # pomace
        with b.making("food"):
            b.prop("pomace heap", t(2.98), t(2.6), 0, t(3.62), t(3.2), t(0.3))
            b.lathe(t(3.3), t(2.9), 0, [(t(0.3), 0), (t(0.22), t(0.12)), (t(0.1), t(0.24)), (t(0.0), t(0.27))], "olive_ripe",
                    sides=16 if b.detail else 6, stage=0.95, tint=0.25, shape=lambda a: 1.0 + 0.07 * math.sin(5 * a))
            b.prop("pomace cakes", t(3.3), t(3.35), 0, t(3.8), t(3.75), t(0.3))
            for k in range(6):  # cakes of it stacked for fuel
                cx, cy = 3.43 + (k % 2) * 0.23, 3.55
                b.lathe(t(cx), t(cy), t((k // 2) * 0.07), [(t(0.0), 0), (t(0.1), t(0.005)), (t(0.105), t(0.05)), (t(0.0), t(0.06))],
                        "olive_ripe", sides=12, stage=0.95, tint=0.15 + 0.05 * k)
        with b.making("reed"):
            b.prop("empty frail", t(2.98), t(3.4), 0, t(3.28), t(3.7), t(0.08))
            b.lathe(t(3.13), t(3.55), 0, [(t(0.0), 0), (t(0.14), t(0.005)), (t(0.15), t(0.03)), (t(0.14), t(0.055)), (t(0.0), t(0.06))],
                    "thatch", sides=14, stage=0.95, tint=0.5)


STORIES = {"vats": "kadzie: trzy kamienne kadzie stopniami, w których oliwa się odstaje, chochla",
           "pithoi": "pitosy: dwa duże pitosy na oliwę, jeden przykryty, drewniany czerpak",
           "pomace": "wytłoki: kopiec wytłoków suszący się na słońcu, placki wytłoków na opał, pusty kosz prasy"}


def build(b, rng, story_name, room):
    hall(b, rng, room)
    lean_to(b, rng)
    with b.raised(t(D.FLOOR)):  # the press on the lean-to's floor
        press(b, rng)
    mill(b, rng)
    stock(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 18)
    b.scaffold(height=t(3.3))
