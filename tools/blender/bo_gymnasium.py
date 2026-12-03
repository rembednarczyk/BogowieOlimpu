"""The gymnasium (Z:85-86; docs/gameplay/09-kultura.md; docs/STYL-BUDOWLI.md ch. 57).

Mechanics unchanged (data/buildings.json, data/building_stats.json): 3x3 by a road, 7 workers, no risk of fire, a
risk of falling down (from medium difficulty), no appeal; it sends athletes walking at random who train the people,
and, when the city has a stadium, trains competitors who walk to it. Pattern (S-008, eZeus, analysis only): one
image and a work overlay. Our own (common knowledge, no shapes taken): the palaestra, a court of sand with a
colonnade on one side and the changing room (apodyterion) behind it; the wrestling ground (skamma) of loosened sand
dug with a pick; the punching sack (korykos), a leather sack filled with sand or meal hung from a beam, which the
boxers struck and which swung back at them; the athletes oiled themselves from a flask (aryballos) and scraped the
oil and dust off with a bronze strigil; they washed at a basin on a stand (louterion).

The palaestra (6 x 6 m, x east, y south, the camera from the south-east): a changing room of blue-grey ashlar
(culture, ch. 2) under slate-blue tiles, its ridge east-west, its side walls drawn out as antae to a porch of four
Doric columns; in the court south of it, east of the path, the wrestling ground in a stone kerb; west of the path a
wooden frame with the punching sack, swinging as a damped pendulum (the work loop). The story in the south-east
corner.
"""
import math
import random

import bo_detail as D
from bo_asset import makes
from bo_detail import t

BASE = 0.3
HALL = (0.4, 0.4, 5.2, 1.6)  # the changing room's walls (m): x, y, w, d
THICK = 0.36
WALL_H = 2.6
TOP = BASE + WALL_H
BEAM = 0.32
FRONT = 2.75  # the porch's front (the beam's face)
COL_Y, COL_R = 2.55, 0.15
DOOR_W, DOOR_H = 1.0, 2.0
RISE = 0.55
OVER = 0.34
FLOOR_Y = 2.83  # the porch floor's south edge
PATH = (2.7, 3.3)
SKAMMA = (3.45, 3.25, 5.6, 4.55)  # the wrestling ground's kerb (x0, y0, x1, y1)
FRAME = (0.95, 2.15, 4.3)  # the sack frame's posts (x west, x east) and their line (y)
BEAM_Z = 2.2  # the frame beam's underside: the rope's knot
LENGTH = 0.99  # from the knot to the sack's middle: a pendulum of period 2 s (T = 2 pi sqrt(L / g))
SACK = (0.15, 0.24)  # the sack's half width and half height
PERIOD = 8.0  # the loop: four swings of 2 s
AMPLITUDE = math.radians(24)  # the swing just after the blow
DAMPING = math.log(4.0) / PERIOD  # its amplitude falls to a quarter by the next blow [ZAŁOŻENIE: air and rope]
STORY = (5.0, 5.3)
STORIES = {"loutron": "louterion: marmurowa misa z wodą na żłobkowanej stopie, brązowy aryballos u jej stóp",
           "discus": "dysk: kamienny blok z brązowym dyskiem, para kamiennych hantli do skoku, stojak z trzema oszczepami",
           "oil": "oliwa: słup z kołkami, na nich aryballosy na rzemieniach i brązowe strigile, amfora oliwy na podstawie"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def hall(b, rng, room):
    """The changing room, its porch in antis with four Doric columns, the roof along x."""
    x, y, w, d = HALL
    hy = y + d
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="stone_cool", block=(0.5, 0.28),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)],
         windows=[("s", 0.75, 0.5, 1.0, 0.75), ("s", w - 0.75 - 0.5, 0.5, 1.0, 0.75),
                  ("e", "mid", 0.4, 1.2, 0.5), ("w", "mid", 0.4, 1.2, 0.5)], wreath=True, ornate=True)
    b.solid("porch floor", t(x - 0.05), t(hy + 0.05), 0, t(x + w + 0.05), t(FLOOR_Y), t(BASE), block="porch")
    b.cbox(t(x - 0.05), t(hy + 0.05), 0, t(w + 0.1), t(FLOOR_Y - hy - 0.05), t(BASE), t(0.02), "stone", stage=0.05, tint=0.55)
    b.solid("steps", t(PATH[0] - 0.15), t(FLOOR_Y), 0, t(PATH[1] + 0.15), t(FLOOR_Y + 0.22), t(0.15), block="porch")
    b.cbox(t(PATH[0] - 0.15), t(FLOOR_Y), 0, t(PATH[1] - PATH[0] + 0.3), t(0.22), t(0.15), t(0.015), "stone", stage=0.06,
           tint=0.45)
    anta_h = WALL_H - BEAM
    for wall in (D.Wall(x, hy, FRONT - hy, "y", BASE, anta_h, THICK),
                 D.Wall(x + w, hy, FRONT - hy, "y", BASE, anta_h, THICK, outward=-1)):
        D.brick_wall(b, wall, rng, part="stone_cool", stage=(0.08, 0.5), block=(0.5, 0.28), group="porch")
    for ax in (x, x + w - THICK):
        b.cbox(t(ax - 0.02), t(FRONT - 0.3), t(TOP - BEAM - 0.08), t(THICK + 0.04), t(0.32), t(0.08), t(0.01), "marble",
               stage=0.5, tint=0.65)
    inner = (x + THICK, x + w - THICK)
    bay = (inner[1] - inner[0]) / 5
    for k in range(1, 5):
        D.doric_column(b, inner[0] + k * bay, COL_Y, BASE, TOP - BEAM - BASE, radius=COL_R, stage=0.45)
    b.solid("porch beam", t(x), t(COL_Y - 0.2), t(TOP - BEAM), t(x + w), t(FRONT), t(TOP), block="porch")
    b.cbox(t(x), t(COL_Y - 0.2), t(TOP - BEAM), t(w), t(FRONT - COL_Y + 0.2), t(BEAM), t(0.015), "stone_cool", stage=0.5,
           tint=0.55)
    b.box(t(x - 0.03), t(FRONT - 0.02), t(TOP - 0.07), t(w + 0.06), t(0.07), t(0.07), "marble", stage=0.52, tint=0.7)
    for sx in (x, x + w - THICK):
        b.solid("porch side beam", t(sx), t(hy), t(TOP - BEAM), t(sx + THICK), t(COL_Y - 0.2), t(TOP), block="porch")
        b.box(t(sx), t(hy), t(TOP - BEAM), t(THICK), t(COL_Y - 0.2 - hy), t(BEAM), "stone_cool", stage=0.5, tint=0.5)
    b.solid("porch ceiling", t(inner[0]), t(hy), t(TOP - 0.08), t(inner[1]), t(COL_Y - 0.2), t(TOP), block="porch")
    b.box(t(inner[0]), t(hy), t(TOP - 0.08), t(inner[1] - inner[0]), t(COL_Y - 0.2 - hy), t(0.08), "dark_wood", stage=0.55,
          tint=0.45)
    if b.detail:  # triglyphs and metopes along the beam's face: dark bars and painted panels (a Doric frieze)
        n = 14
        for k in range(n + 1):
            gx = x + 0.08 + (w - 0.16 - 0.1) * k / n
            b.box(t(gx), t(FRONT), t(TOP - BEAM + 0.05), t(0.1), t(0.012), t(0.2), "blue_paint", stage=0.52)
            if k < n:
                b.box(t(gx + 0.12), t(FRONT), t(TOP - BEAM + 0.08), t((w - 0.26) / n - 0.14), t(0.006), t(0.14), "ochre",
                      stage=0.52)
    D.tiled_roof(b, x, y, w, FRONT - y, TOP, RISE, rng, along_x=True, overhang=OVER, antefix=True, tiles="roof_slate",
                 gable="stone_cool")
    if b.detail:
        D.acroteria(b, x, y, w, FRONT - y, TOP, RISE * D.ROOF_STEEP, OVER, size=0.32)


def path(b):
    """The path of slabs from the steps to the road."""
    y0 = FLOOR_Y + 0.22
    b.solid("path", t(PATH[0]), t(y0), 0, t(PATH[1]), t(5.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y0 + 0.02
    while yy < 5.6:
        for cx in (PATH[0] + g.uniform(0.02, 0.05), PATH[0] + 0.3 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.26, 0.28)), t(0.36), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.4


def skamma(b, rng):
    """East of the path: the wrestling ground, loosened sand in a kerb of stone, raked in furrows, a pick (the
    athletes dug the ground soft before they wrestled) lying on it."""
    x0, y0, x1, y1 = SKAMMA
    k = 0.12  # the kerb's width
    b.solid("skamma", t(x0), t(y0), 0, t(x1), t(y1), t(0.09))  # to the sand (the kerb stands 3 cm over it)
    g = random.Random(b.name.replace("_lod1", "") + " skamma")
    for (bx, by, sx, sy) in ((x0, y0, x1 - x0, k), (x0, y1 - k, x1 - x0, k), (x0, y0 + k, k, y1 - y0 - 2 * k),
                             (x1 - k, y0 + k, k, y1 - y0 - 2 * k)):
        if b.detail:  # the kerb in blocks
            n = max(1, round(max(sx, sy) / 0.55))
            for i in range(n):
                if sx >= sy:
                    b.cbox(t(bx + sx * i / n + 0.003), t(by), 0, t(sx / n - 0.006), t(sy), t(0.12), t(0.012), "stone",
                           stage=0.2, tint=g.uniform(0.4, 0.6))
                else:
                    b.cbox(t(bx), t(by + sy * i / n + 0.003), 0, t(sx), t(sy / n - 0.006), t(0.12), t(0.012), "stone",
                           stage=0.2, tint=g.uniform(0.4, 0.6))
        else:
            b.box(t(bx), t(by), 0, t(sx), t(sy), t(0.12), "stone", stage=0.2, tint=0.5)
    b.box(t(x0 + k), t(y0 + k), 0, t(x1 - x0 - 2 * k), t(y1 - y0 - 2 * k), t(0.09), "sand", stage=0.3, tint=0.55)
    if not b.detail:
        return
    for i in range(9):  # the furrows of the rake, darker
        fy = y0 + k + 0.12 + i * (y1 - y0 - 2 * k - 0.24) / 8
        pts = [(x0 + k + 0.08 + (x1 - x0 - 2 * k - 0.16) * f, fy + 0.012 * math.sin(f * 9 + i), 0.092) for f in [j / 10 for j in range(11)]]
        b.tube_path(_T(pts), t(0.008), "sand", sides=4, stage=0.9, tint=0.2)
    # The pick: an ash handle, an iron head across its end, lying on the sand.
    px, py = x1 - 0.55, y1 - 0.45
    b.prop("pick", t(px - 0.42), t(py - 0.14), t(0.09), t(px + 0.1), t(py + 0.14), t(0.15))
    b.log((t(px - 0.4), t(py + 0.05), t(0.11)), (t(px), t(py), t(0.11)), t(0.018), sides=8, stage=0.95, tint=0.6)
    b.tube_path(_T([(px - 0.02, py - 0.12, 0.112), (px + 0.03, py, 0.118), (px - 0.01, py + 0.12, 0.112)]), t(0.016), "iron",
                sides=6, stage=0.95)


@makes("hide")
def korykos(b, rng):
    """West of the path (clear of the door's south-east, ch. 3 point 13b): two posts and a beam, the punching sack of leather hanging from it on a rope (group 1)."""
    xw, xe, fy = FRAME
    for px in (xw, xe):
        b.solid("korykos post", t(px - 0.06), t(fy - 0.06), 0, t(px + 0.06), t(fy + 0.06), t(BEAM_Z + 0.14))
        b.box(t(px - 0.06), t(fy - 0.06), 0, t(0.12), t(0.12), t(BEAM_Z + 0.14), "wood", stage=0.5, tint=0.5)
        b.lathe(t(px), t(fy), 0, [(t(0.13), 0), (t(0.11), t(0.12)), (t(0.0), t(0.13))], "stone", sides=10 if b.detail else 6,
                stage=0.45, tint=0.45)  # a stone set round its foot
    b.solid("korykos beam", t(xw - 0.1), t(fy - 0.06), t(BEAM_Z), t(xe + 0.1), t(fy + 0.06), t(BEAM_Z + 0.14))
    b.box(t(xw - 0.1), t(fy - 0.06), t(BEAM_Z), t(xe - xw + 0.2), t(0.12), t(0.14), "wood", stage=0.55, tint=0.55)
    cx = (xw + xe) / 2
    b.loop = 1 if b.detail else None
    top = BEAM_Z - LENGTH + SACK[1]  # the sack's top
    b.tube_path(_T([(cx, fy, BEAM_Z + 0.01), (cx, fy, top + 0.03)]), t(0.012), "rope", sides=6, stage=0.9, tint=0.5)
    import bo_sculpt as K
    hw, hh = SACK
    K.blob(b, (cx, fy, BEAM_Z - LENGTH), (1, 0, 0), (0, 1, 0), (0, 0, 1),
           lambda u, v, w: 1.0 / math.sqrt((u / hw) ** 2 + (v / hw) ** 2 + (w / hh) ** 2) * (1.0 + 0.04 * math.sin(6 * math.atan2(v, u))),
           "hide", rings=12 if b.detail else 5, segs=14 if b.detail else 6, stage=0.92, tint=0.5)
    if b.detail:  # its neck tied with a cord
        b.lathe(t(cx), t(fy), t(top - 0.02), [(t(0.035), 0), (t(0.04), t(0.03)), (t(0.025), t(0.06)), (t(0.0), t(0.06))], "hide",
                sides=10, stage=0.93, tint=0.4)
        b.lathe(t(cx), t(fy), t(top + 0.005), [(t(0.044), 0), (t(0.044), t(0.012)), (t(0.0), t(0.012))], "rope", sides=10,
                stage=0.93, tint=0.4)
    else:
        b.prop("korykos sack", t(cx - hw), t(fy - hw), t(BEAM_Z - LENGTH - hh), t(cx + hw), t(fy + hw), t(BEAM_Z - 0.02))
    b.loop = None


def sack_angle(time):
    """The sack's swing (radians, its bottom to the south) at `time`: struck at the bottom as the loop starts, then
    a damped pendulum, theta = A exp(-gamma t) sin(omega t), omega = sqrt(g / L)."""
    omega = math.sqrt(9.81 / LENGTH)
    tt = time % PERIOD
    return AMPLITUDE * math.exp(-DAMPING * tt) * math.sin(omega * tt)


@makes("plant")
def court(b, rng):
    """Laurels in pots on the porch beside the door's line, ivy on the west wall, a cypress in the south-west corner."""
    import bo_palace as P
    P.cypress(b, rng, 0.5, 5.45, z=0.02, h=2.4)
    for px in (2.05, 3.95):
        D.potted_plant(b, px, 2.25, scale=0.55, rng=rng, z=BASE, name="porch laurel %.1f" % px, bloom=None)
    if b.detail:
        D.ivy(b, HALL[0], 0.55, 0.45, BASE, BASE + 1.9, rng, along_x=False, out=-1)


@makes("hide", "water")
@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """In the south-east corner (x 4.1-5.9, y 4.65-5.95), in sight of the camera."""
    sx, sy = STORY
    sides = 24 if b.detail else 8
    if name == "loutron":  # a marble basin on a fluted stem, water in it
        b.prop("louterion", t(sx - 0.42), t(sy - 0.42), 0, t(sx + 0.42), t(sy + 0.42), t(1.02))
        b.cbox(t(sx - 0.24), t(sy - 0.24), 0, t(0.48), t(0.48), t(0.12), t(0.015), "marble", stage=0.9, tint=0.6)
        b.lathe(t(sx), t(sy), t(0.12), [(t(0.12), 0), (t(0.09), t(0.08)), (t(0.07), t(0.6)), (t(0.1), t(0.68)), (t(0.0), t(0.7))],
                "marble", sides=sides, stage=0.9, tint=0.7, shape=(lambda a: 1.0 - 0.07 * abs(math.sin(10 * a))) if b.detail else None)
        b.lathe(t(sx), t(sy), t(0.8), [(t(0.0), 0), (t(0.12), 0), (t(0.3), t(0.12)), (t(0.4), t(0.2)), (t(0.41), t(0.22)),
                                       (t(0.38), t(0.22)), (t(0.28), t(0.13)), (t(0.0), t(0.12))], "marble", sides=sides + 8,
                stage=0.9, tint=0.72)
        b.lathe(t(sx), t(sy), t(0.985), [(t(0.0), 0), (t(0.355), 0), (t(0.355), t(0.004)), (t(0.0), t(0.004))], "water",
                sides=sides + 8, stage=0.95)
        if b.detail:  # an oil flask on the ground at its foot
            b.prop("aryballos", t(sx + 0.45), t(sy + 0.24), 0, t(sx + 0.59), t(sy + 0.36), t(0.12))
            b.lathe(t(sx + 0.52), t(sy + 0.3), 0, [(t(0.0), 0), (t(0.035), t(0.01)), (t(0.055), t(0.05)), (t(0.04), t(0.085)),
                                                     (t(0.015), t(0.095)), (t(0.025), t(0.11)), (t(0.0), t(0.112))], "bronze",
                    sides=12, stage=0.95, tint=0.55)
    elif name == "discus":
        # A stone block with a bronze discus on it, a pair of stone jumping weights beside, a rack of three javelins.
        b.prop("discus block", t(sx - 0.25), t(sy - 0.05), 0, t(sx + 0.25), t(sy + 0.35), t(0.55))
        b.cbox(t(sx - 0.22), t(sy - 0.02), 0, t(0.44), t(0.34), t(0.45), t(0.015), "stone", stage=0.9, tint=0.5)
        b.lathe(t(sx), t(sy + 0.15), t(0.45), [(t(0.0), 0), (t(0.11), 0), (t(0.12), t(0.012)), (t(0.11), t(0.024)),
                                              (t(0.0), t(0.03))], "bronze", sides=sides, stage=0.95, tint=0.6)
        b.prop("halteres", t(sx + 0.32), t(sy + 0.12), 0, t(sx + 0.78), t(sy + 0.45), t(0.12))
        for k, hx in enumerate((sx + 0.42, sx + 0.66)):
            b.obox((t(hx), t(sy + 0.28), t(0.05)), (t(0.08), 0.0, 0.0), (0.0, t(0.12), 0.0), (0.0, 0.0, t(0.05)), "stone",
                   stage=0.95, tint=0.35 + 0.1 * k)
        # The rack: two posts, two rails, the javelins leaning on the upper rail with their bronze points up.
        rx0, rx1, ry = sx - 0.6, sx + 0.6, sy - 0.45
        b.prop("javelin rack", t(rx0 - 0.04), t(ry - 0.04), 0, t(rx1 + 0.04), t(ry + 0.28), t(1.95))
        for px in (rx0, rx1):
            b.box(t(px - 0.03), t(ry - 0.03), 0, t(0.06), t(0.06), t(1.1), "wood", stage=0.9, tint=0.5)
        for rz in (0.35, 1.0):
            b.box(t(rx0 - 0.03), t(ry - 0.03), t(rz), t(rx1 - rx0 + 0.06), t(0.06), t(0.06), "wood", stage=0.9, tint=0.55)
        for k in range(3):
            jx = rx0 + 0.3 + 0.3 * k
            b.log((t(jx), t(ry + 0.25), t(0.0)), (t(jx + 0.04), t(ry + 0.02), t(1.85)), t(0.012), sides=6 if b.detail else 4,
                  stage=0.95, tint=0.6)
            if b.detail:
                b.tube_path(_T([(jx + 0.04, ry + 0.02, 1.85), (jx + 0.042, ry + 0.012, 1.93)]), t(0.014), "bronze", sides=6,
                            stage=0.96)
    else:  # a post with pegs: oil flasks on straps and strigils; an amphora of oil on a ring stand
        px, py = sx + 0.15, sy - 0.1
        b.prop("strigil post", t(px - 0.24), t(py - 0.1), 0, t(px + 0.24), t(py + 0.2), t(1.65))
        b.cbox(t(px - 0.06), t(py - 0.06), 0, t(0.12), t(0.12), t(1.6), t(0.01), "wood", stage=0.9, tint=0.5)
        for k, (pz, side) in enumerate(((1.35, -1), (1.35, 1), (1.0, -1), (1.0, 1))):
            hx = px + side * 0.06
            b.tube_path(_T([(hx, py + 0.06, pz), (hx + side * 0.1, py + 0.08, pz + 0.02)]), t(0.01), "wood", sides=5, stage=0.92)
            if not b.detail:
                continue
            hang = hx + side * 0.09
            if k < 2:  # an aryballos on its strap
                b.tube_path(_T([(hang, py + 0.08, pz + 0.01), (hang, py + 0.09, pz - 0.1)]), t(0.004), "hide", sides=4, stage=0.95)
                b.lathe(t(hang), t(py + 0.09), t(pz - 0.2), [(t(0.0), 0), (t(0.03), t(0.01)), (t(0.045), t(0.045)), (t(0.03), t(0.08)),
                                                             (t(0.012), t(0.09)), (t(0.0), t(0.1))], "bronze", sides=10, stage=0.95,
                        tint=0.55)
            else:  # a strigil: a bronze blade curved into a hook, hanging by its handle
                pts = [(hang, py + 0.09, pz), (hang, py + 0.09, pz - 0.12), (hang + side * 0.02, py + 0.1, pz - 0.2),
                       (hang + side * 0.06, py + 0.1, pz - 0.24), (hang + side * 0.08, py + 0.1, pz - 0.2)]
                b.tube_path(_T(pts), t(0.008), "bronze", sides=5, stage=0.95, tint=0.5)
        D.amphora(b, sx - 0.4, sy + 0.25, scale=0.75, rng=rng, name="oil jar")


def build(b, rng, story_name, room):
    hall(b, rng, room)
    path(b)
    skamma(b, rng)
    korykos(b, rng)
    court(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 35)
    b.scaffold(height=t(4.0))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    xw, xe, fy = FRAME
    pivot = Vector((t((xw + xe) / 2), -t(fy), t(BEAM_Z)))

    def pose(time):  # about the beam's line (x): positive swings the sack's bottom north in Blender's frame, so -
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(-sack_angle(time), 4, "X") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("korykos beam",)
