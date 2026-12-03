"""The trading post (Z:76-79; docs/gameplay/06-dystrybucja-handel.md, doc 19; docs/STYL-BUDOWLI.md ch. 54).

Mechanics unchanged (data/buildings.json, data/building_stats.json, data/trade.json, core/src/trade.cpp): 4 x 4 by a
road, 24 workers, one partner city over land; its caravans (the `trade_caravan` walker) come from the map's entry
every few days; it keeps 32 loads (8 slots of 4, as the pier, L-105) of whatever it imports or keeps for sale,
food and goods alike. A god's curse stops the caravans.
Pattern (S-008, eZeus, analysis only): the trading post a store with its goods on fields and a working overlay, one
sprite. Common knowledge of ancient trade, no shapes taken: the market's public scales (a steelyard, the Roman
statera, the Greek kampanos: a beam on a hanger, the load on a hook on the short arm, a weight sliding along the
long arm with its marks), stores round a yard where the carts and pack animals unload, a water trough for the
animals, rugs and dyed cloth from the east, Hermes the god of roads and merchants, his herald's staff.

Ours (8 x 8 m, x east, y south; it does not turn, as the storehouse): a stone-paved yard; along its north side a
long store of plastered brick under copper-patina tiles (stores, ch. 2), as the pier's but with no door north, two
doors south to the yard; in the yard before it a handcart with a crate and the great steelyard on its frame,
weighing the crate (the work loop, R-020); south of the yard the pier's eight bays (bo_pier.bays: every good and
food, a quarter of a bay a load, ch. 14); east of the bays the story: "horse" a caravan's horse drinking at a stone
trough, "rugs" rugs hung on a rail, "kerykeion" an altar of Hermes with his bronze herald's staff. In metres.
"""
import math

import bo_detail as D
import bo_pier as PI
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

W = 8.0
TOP = PI.TOP  # the yard's paving
HALL = (0.15, 0.25, 7.7, 1.6)  # the store's walls: x, y, w, d
SOCLE, WALL_H, RISE, OVER = PI.SOCLE, PI.WALL_H, PI.RISE, PI.OVER
PIVOT = (4.55, 3.0)  # the steelyard's fulcrum (x, y)
PZ = TOP + 1.72  # its height
SHORT, LONG = 0.35, 1.35  # the beam's arms: to the hook (west), to the weight's end (east)
POSTS_Y = (2.35, 3.65)  # the frame's two posts, north and south of the beam
FRAME_H = 2.3  # the crossbeam's height over the paving
CART = (3.0, 4.6, 2.55, 3.45)  # the handcart's bed: x from, to; y from, to
CART_ZB = 0.34
CRATE_AT = (PIVOT[0] - SHORT, PIVOT[1])  # the weighed crate under the hook
POISE = (0.3, 1.05)  # the weight's distance from the fulcrum: at rest, at balance
TILT = math.radians(6)  # how far the beam tips when the weight passes the balance (long arm down, the crate up)
PERIOD = 10.0
STORY = (6.45, 4.3)  # the story's strip east of the bays (x 6.45-7.9, y 4.3-7.9): toward the camera
STORIES = {"horse": "koń karawany: koń gniady pijący z kamiennego poidła",
           "rugs": "kobierce: trzy kobierce ze wschodu na drążku na słupkach, czwarty zwinięty u stóp",
           "kerykeion": "ołtarzyk Hermesa: kamienny ołtarz z brązową czarą i brązowy kerykejon w kamiennej podstawie"}


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]


def paving(b, rng):
    """The yard's paving over the whole plot: slabs a metre square, each its own tint."""
    b.solid("yard", 0, 0, 0, t(W), t(W), t(TOP), block="yard")
    n = 8 if b.detail else 1
    s = W / n
    for i in range(n):
        for j in range(n):
            b.cbox(t(i * s + 0.005), t(j * s + 0.005), 0, t(s - 0.01), t(s - 0.01), t(TOP), t(0.015), "stone",
                   stage=0.05, tint=rng.uniform(0.38, 0.58) if b.detail else 0.45)


def store(b, rng, room):
    """The long store on the yard's north side: plastered brick on a stone socle under copper-patina tiles (stores,
    ch. 2), two doors south to the yard, windows high in the north and south walls and in the gables' middle; a
    painted key under the south eaves, antefixes, palmettes on the gables (ch. 14 point 7a)."""
    x, y, w, d = HALL
    with b.raised(t(TOP)):
        D.footing(b, x, y, w, d, h=SOCLE, rng=rng, group="store")
        room(b, rng, x, y, w, d, SOCLE, WALL_H, thick=0.32, part="brick", plaster="plaster",
             doors=[("s", 1.0, 0.8, 1.85), ("s", 6.0, 0.8, 1.85)],
             windows=[("n", 1.2, 0.45, 1.4, 0.45), ("n", 3.6, 0.45, 1.4, 0.45), ("n", 6.05, 0.45, 1.4, 0.45),
                      ("s", 2.75, 0.45, 1.35, 0.5), ("s", 4.5, 0.45, 1.35, 0.5), ("w", "mid", 0.4, 1.3, 0.45),
                      ("e", "mid", 0.4, 1.3, 0.45)], group="store")
        top = SOCLE + WALL_H
        if b.detail:
            D.meander(b, x + 0.1, y + d + 0.025, w - 0.2, top - 0.25, along_x=True, outward=1, unit=0.07, part="ochre",
                      stage=0.6)
        D.tiled_roof(b, x, y, w, d, top, RISE, rng, along_x=True, overhang=OVER, tiles="roof_patina", antefix=True,
                     group="store")
        if b.detail:
            D.acroteria(b, x, y, w, d, top, RISE * D.ROOF_STEEP, OVER, size=0.3)


# ---- the steelyard (R-020)

def steelyard(b, rng):
    """The great steelyard on its frame in the yard: two posts on stone bases north and south of the beam, a
    crossbeam on them, an iron hanger down to the fulcrum; the beam along x, its short arm west to the hook, its long
    arm east marked with bronze rings, a bronze weight hanging from it; the hook's chains down to a crate on the
    handcart under it. Groups: 1 the beam, 2 the weight, 3 the chains and the crate."""
    from bo_hunt import handcart
    px, py = PIVOT
    for k, yy in enumerate(POSTS_Y):
        b.solid("scale base %d" % k, t(px - 0.15), t(yy - 0.15), t(TOP), t(px + 0.15), t(yy + 0.15), t(TOP + 0.14),
                block="scale")
        b.cbox(t(px - 0.15), t(yy - 0.15), t(TOP), t(0.3), t(0.3), t(0.14), t(0.015), "stone", stage=0.5, tint=0.55)
        b.prop("scale upright %d" % k, t(px - 0.08), t(yy - 0.08), t(TOP + 0.14), t(px + 0.08), t(yy + 0.08),
               t(TOP + FRAME_H - 0.08))
        b.log((t(px), t(yy), t(TOP + 0.14)), (t(px), t(yy), t(TOP + FRAME_H - 0.08)), t(0.07),
              sides=10 if b.detail else 6, stage=0.55, tint=0.45)
    zc = TOP + FRAME_H
    b.prop("scale crossbeam", t(px - 0.08), t(POSTS_Y[0] - 0.12), t(zc - 0.08), t(px + 0.08), t(POSTS_Y[1] + 0.12),
           t(zc + 0.08))
    b.log((t(px), t(POSTS_Y[0] - 0.12), t(zc)), (t(px), t(POSTS_Y[1] + 0.12), t(zc)), t(0.075),
          sides=10 if b.detail else 6, stage=0.56, tint=0.5)
    b.prop("scale hanger", t(px - 0.04), t(py - 0.04), t(PZ + 0.05), t(px + 0.04), t(py + 0.04), t(zc - 0.075))
    b.box(t(px - 0.02), t(py - 0.03), t(PZ + 0.05), t(0.04), t(0.06), t(zc - 0.075 - PZ - 0.05), "iron", stage=0.6)
    # The handcart under the hook (its bed on the paving).
    with b.raised(t(TOP)):
        handcart(b, CART[0], CART[1], CART[2], CART[3], zb=CART_ZB, along="x", shaft_end=1.7, bed=None, name="cart")
    # The beam (group 1): a squared timber, iron at the fulcrum and the hook's end, bronze rings marking the long arm.
    b.loop = 1
    b.cbox(t(px - SHORT - 0.04), t(py - 0.045), t(PZ - 0.045), t(SHORT + LONG + 0.04), t(0.09), t(0.09), t(0.008),
           "dark_wood", stage=0.62, tint=0.45)
    b.box(t(px - 0.05), t(py - 0.055), t(PZ - 0.055), t(0.1), t(0.11), t(0.11), "iron", stage=0.63)  # the fulcrum's strap
    b.box(t(px - SHORT - 0.05), t(py - 0.05), t(PZ - 0.05), t(0.06), t(0.1), t(0.1), "iron", stage=0.63)
    if b.detail:
        for k in range(1, 9):  # the marks
            xx = px + 0.15 * k
            b.box(t(xx - 0.008), t(py - 0.049), t(PZ - 0.049), t(0.016), t(0.098), t(0.098), "bronze", stage=0.63)
    b.loop = 2
    wx = px + POISE[0]
    b.box(t(wx - 0.015), t(py - 0.06), t(PZ - 0.06), t(0.03), t(0.12), t(0.12), "bronze", stage=0.64)  # its ring
    b.log((t(wx), t(py), t(PZ - 0.06)), (t(wx), t(py), t(PZ - 0.16)), t(0.01), sides=5, stage=0.64)
    b.lathe(t(wx), t(py), t(PZ - 0.44), [(t(0.0), 0), (t(0.1), t(0.04)), (t(0.12), t(0.14)), (t(0.1), t(0.22)),
                                         (t(0.04), t(0.28)), (t(0.015), t(0.28))], "bronze",
            sides=14 if b.detail else 6, stage=0.64, tint=0.4, top="bronze")  # the weight, an acorn of bronze
    b.loop = 3
    hx, hy = CRATE_AT
    cz = TOP + CART_ZB + 0.07  # the crate on the cart's floor
    ctop = cz + PI.CRATE * 0.8 + 0.08
    b.log((t(hx), t(hy), t(PZ - 0.05)), (t(hx), t(hy), t(ctop)), t(0.014), sides=5, stage=0.9)  # the hook's chain
    PI._crate(b, hx, hy, cz)
    b.loop = None


def steelyard_pose():
    """The loop (10 s): the weight slides out along the long arm (1-3.5 s), the beam tips as it passes the balance,
    lifting the crate off the cart (3-4 s), sways and settles (4-6.5 s: weighed), the weight slides back and the
    crate is set down again (6.5-8 s), rest (8-10 s). Smooth starts and stops (R-020 point 2)."""
    from mathutils import Matrix, Vector
    px, py = PIVOT
    axis = Vector((t(px), -t(py), t(PZ)))

    def ease(a, b_, tt):
        f = min(max((tt - a) / (b_ - a), 0.0), 1.0)
        return f * f * (3 - 2 * f)

    def pose(time):
        tt = time % PERIOD
        slide = (POISE[1] - POISE[0]) * (ease(1.0, 3.5, tt) - ease(6.5, 8.0, tt))
        tilt = TILT * (ease(3.0, 4.0, tt) - ease(6.6, 7.6, tt))
        if 4.0 <= tt < 6.5:  # it sways and settles
            tilt += math.radians(1.5) * math.sin(2 * math.pi * (tt - 4.0) / 1.2) * math.exp(-(tt - 4.0) * 1.3)
        # Blender's frame: y is the plot's -y; the long arm (east, +x) going down is a turn about -y... about +y
        rot = Matrix.Translation(axis) @ Matrix.Rotation(tilt, 4, "Y") @ Matrix.Translation(-axis)
        weight = rot @ Matrix.Translation(Vector((t(slide), 0, 0)))
        lift = SHORT * math.sin(tilt)  # the hook's end rises as the long arm goes down
        crate = Matrix.Translation(Vector((t(SHORT * (1 - math.cos(tilt))), 0, t(lift))))
        return {1: rot, 2: weight, 3: crate}
    return pose


# ---- life by the building

def yard_life(b, rng):
    """West of the west door a jar of water and a pot of herbs; east of the east door a coil of rope; at the yard's
    west end three crates just unloaded; nothing before the doors (ch. 3 point 13b)."""
    D.hydria(b, 0.45, 2.15, scale=0.5, rng=rng, z=TOP)
    D.potted_plant(b, 0.45, 2.75, scale=0.4, rng=rng, z=TOP, name="yard plant")
    PI.coil(b, 7.3, 2.2, TOP, "yard rope")
    PI.crates(b, 0.25, 3.35)


# ---- the stories, on the strip east of the bays (x 6.45-7.9, y 4.3-7.9), toward the camera

@makes("water")
@D.finishing
def horse_story(b, rng):
    """A caravan's bay horse drinking at a stone trough, its head down over the water, a saddle cloth on its back."""
    from bo_ranch import stone_trough, horse
    x0, y0, x1, y1 = 6.6, 4.45, 7.75, 4.85
    hx, hy, s = 7.15, 5.85, 0.85
    with b.raised(t(TOP)):
        stone_trough(b, x0, y0, x1, y1, h=0.5, name="trough")
        b.prop("horse", t(hx - 0.3), t(y1 + 0.02), 0, t(hx + 0.3), t(hy + 0.95 * s), t(1.75 * s))
        horse(b, hx, hy, ang=-math.pi / 2, s=s, graze=0.55)


@makes("cloth")
@D.finishing
def rugs_story(b, rng):
    """Rugs from the east hung over a rail on two posts, their faces to the east (the camera), each with a woven
    border; a fourth rolled at the rail's foot."""
    x, ya, yb, h = 7.3, 4.55, 7.65, 1.75
    for k, yy in enumerate((ya, yb)):
        b.prop("rug pole %d" % k, t(x - 0.05), t(yy - 0.05), t(TOP), t(x + 0.05), t(yy + 0.05), t(TOP + h))
        b.log((t(x), t(yy), t(TOP)), (t(x), t(yy), t(TOP + h)), t(0.04), sides=8 if b.detail else 5, stage=0.6,
              tint=0.45)
    b.prop("rug rail", t(x - 0.04), t(ya + 0.05), t(TOP + h - 0.08), t(x + 0.04), t(yb - 0.05), t(TOP + h))
    b.log((t(x), t(ya + 0.05), t(TOP + h - 0.04)), (t(x), t(yb - 0.05), t(TOP + h - 0.04)), t(0.03),
          sides=8 if b.detail else 5, stage=0.61)
    for k, (part, border) in enumerate((("purple_cloth", "saffron_cloth"), ("cloth", "linen"),
                                        ("sky_cloth", "saffron_cloth"))):
        y0 = ya + 0.12 + k * 0.98
        bottom = TOP + 0.35
        b.prop("rug %d" % k, t(x + 0.04), t(y0), t(bottom), t(x + 0.08), t(y0 + 0.88), t(TOP + h - 0.08))
        b.box(t(x + 0.04), t(y0), t(bottom), t(0.02), t(0.88), t(TOP + h - 0.08 - bottom), part, stage=0.95, tint=0.5)
        if b.detail:  # its border and a lozenge, woven in (a hair proud of the face)
            for zz in (bottom + 0.08, TOP + h - 0.2):
                b.box(t(x + 0.06), t(y0 + 0.05), t(zz), t(0.006), t(0.78), t(0.05), border, stage=0.95)
            cz = (bottom + TOP + h - 0.08) / 2
            pts = [(0.0, 0.25), (0.18, 0.0), (0.0, -0.25), (-0.18, 0.0)]
            f = b.poly([(t(x + 0.0615), t(y0 + 0.44 + u), t(cz + v)) for u, v in pts], border, stage=0.95)
            b.two_sided.update(f)
    # the fourth, rolled, lying at the rail's foot to the west
    b.prop("rolled rug", t(6.55), t(5.0), t(TOP), t(6.85), t(7.2), t(TOP + 0.3))
    b.log((t(6.7), t(5.03), t(TOP + 0.14)), (t(6.7), t(7.17), t(TOP + 0.14)), t(0.13), sides=12 if b.detail else 6,
          stage=0.95, tint=0.55)


def _kerykeion(b, x, y, z, h):
    """Hermes's herald's staff in bronze: a rod, two snakes twined about it facing each other at the top, a pair of
    small wings over them."""
    b.log((t(x), t(y), t(z)), (t(x), t(y), t(z + h)), t(0.026), sides=8 if b.detail else 4, stage=0.95)
    if not b.detail:
        return
    for turn in (1, -1):  # the two snakes wound opposite ways, crossing in front and behind
        pts = []
        for i in range(37):
            f = i / 36
            a = -math.pi / 2 + turn * 2.0 * 2 * math.pi * f
            r = 0.05 + 0.035 * math.sin(math.pi * f)
            pts.append((x + r * math.cos(a), y + r * math.sin(a), z + 0.35 * h + 0.55 * h * f))
        b.tube_path(_T(pts), t(0.018), "bronze", sides=6, stage=0.96, tint=0.4)
    for s_ in (-1, 1):  # the wings: flat feathers fanning up and out
        for k in range(3):
            a = math.radians(25 + 22 * k)
            L = 0.2 - 0.04 * k
            c = (x, y + s_ * 0.5 * L * math.cos(a), z + h - 0.04 + 0.5 * L * math.sin(a))
            b.obox(tuple(t(v) for v in c), (0, t(s_ * 0.5 * L * math.cos(a)), t(0.5 * L * math.sin(a))), (t(0.003), 0, 0),
                   (0, t(-s_ * 0.02 * math.sin(a)), t(0.02 * math.cos(a))), "bronze", stage=0.96, tint=0.5)


@D.finishing
def kerykeion_story(b, rng):
    """An altar of Hermes, god of roads and merchants: a stone altar with a marble top and a bronze bowl on it, his
    bronze herald's staff standing before it in a stone socket."""
    from bo_growers import _altar
    ax, ay = 6.9, 5.7
    with b.raised(t(TOP)):
        _altar(b, ax, ay)
    b.prop("bowl", t(ax + 0.1), t(ay + 0.03), t(TOP + 0.78), t(ax + 0.4), t(ay + 0.33), t(TOP + 0.84))
    b.lathe(t(ax + 0.25), t(ay + 0.18), t(TOP + 0.78), [(t(0.04), 0), (t(0.13), t(0.04)), (t(0.145), t(0.06)),
                                                        (t(0.13), t(0.06))], "bronze", sides=16 if b.detail else 6,
            stage=0.95, tint=0.45)
    sx, sy = 7.15, 6.55
    b.solid("socket", t(sx - 0.16), t(sy - 0.16), t(TOP), t(sx + 0.16), t(sy + 0.16), t(TOP + 0.2))
    b.cbox(t(sx - 0.16), t(sy - 0.16), t(TOP), t(0.32), t(0.32), t(0.2), t(0.015), "stone", stage=0.55, tint=0.5)
    b.prop("kerykeion", t(sx - 0.2), t(sy - 0.2), t(TOP + 0.2), t(sx + 0.2), t(sy + 0.2), t(TOP + 1.72))
    _kerykeion(b, sx, sy, TOP + 0.2, 1.4)


def story(b, rng, name):
    {"horse": horse_story, "rugs": rugs_story, "kerykeion": kerykeion_story}[name](b, rng)


def build(b, rng, story_name, room):
    paving(b, rng)
    store(b, rng, room)
    PI.bays(b, rng, story_name)
    steelyard(b, rng)
    yard_life(b, rng)
    story(b, rng, story_name)
    if b.detail:
        D.ivy(b, HALL[0], HALL[1] + 0.2, 1.1, TOP + SOCLE, TOP + SOCLE + WALL_H - 0.5, rng, along_x=False, out=-1)
    D.grass(b, rng, 10)
    b.scaffold(height=t(TOP + SOCLE + WALL_H + RISE + 0.6))
    if b.detail:
        b.loop_anim = (PERIOD, steelyard_pose())
        b.loop_allow = ("cart", "cart sides", "scale hanger")
