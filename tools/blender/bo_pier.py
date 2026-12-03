"""The trade pier (Z:76-79; docs/gameplay/06-dystrybucja-handel.md, doc 19, doc 20; docs/STYL-BUDOWLI.md ch. 53).

Mechanics unchanged (data/buildings.json, data/building_stats.json, data/trade.json): 4 x 4 on land on a straight
coast and a dock of 2 x 2 on the water before the middle of its water side (core placement.cpp place_pier, L-105),
by a road, 24 workers, at most 10 in a city; one partner city over the sea; its ships moor at the dock every 30 days,
its two deliverymen carry 4 loads each; it keeps 32 loads (8 slots of 4, as a storehouse, L-105) of whatever it
imports or keeps for sale, food and goods alike. Poseidon's curse stops the ships and breaks the pier.
Pattern (S-008, eZeus buildings/epier.cpp, analysis only): the pier on land with its storage and the dock over the
water, a sprite for each way the water lies. Common knowledge of ancient harbours, no shapes taken: moles of
ashlar blocks with stone mooring bollards, wooden cranes slewing on a post (the Roman polyspastos is later; a
plain jib on a mast with a pulley), warehouses behind the quay (the Piraeus deigma and its stoas), transport
amphorae, a herm or a statue of Hermes of the market, public measures and a steelyard.

Ours (8 x 8 m on land, x east, y south, the water to the north as the fishery's: boot.gd turns the model as it):
a stone quay along the whole shore; the mole of ashlar, 3.8 x 3.95 m, out over the water from the middle of the
quay, with four bollards and a slewing crane on its east side that lifts a crate off a ship's deck, swings it over
the mole and sets it down (the work loop, R-020). Behind the quay a long store of plastered brick under copper-
patina tiles (stores, ch. 2), its door north to the quay and two south to a walk; south of the walk the eight bays
of the slots in two rows of four, open to the sky (ch. 14): every good and food the pier may hold, a quarter of a
bay a load. East of the mole's root on the quay the story: "hermes" a bronze Hermes on a marble pedestal (the god
of trade, bo_hermes.py), "amphorae" a row of transport amphorae in their stone rings and a rack, "measures" a
marble table of bronze measures and a steelyard on a tripod weighing a sack. In metres.
"""
import math

import bo_detail as D
import bo_fishery as FI
import bo_food as F
import bo_goods as GD
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

W = 8.0
WATER = FI.WATER  # the water's face under the ground
BED = WATER - 0.15  # the mole's and the quay's foot
TOP = 0.12  # the yard's, the quay's and the mole's top
QUAY = 0.5  # the quay's stones along the shore, y 0-0.5
MOLE = (2.1, 5.9, -3.9)  # the mole's x from, to; how far it runs out (y)
HALL = (0.15, 2.0, 7.7, 1.6)  # the store's walls: x, y, w, d
SOCLE = 0.3
WALL_H = 2.5
RISE = 0.6
OVER = 0.2
WALK = (HALL[1] + HALL[3], 4.2)  # the walk between the store and the bays (y)
BAY_Y = (4.2, 6.1, 8.0)  # the bays' rows
BAY_W = 1.6  # a bay's width (x): four of them west of the story's strip
CRANE = (5.35, -2.4)  # the crane's post on the mole
POST_H = 2.7
JIB = 1.35  # the jib's reach from the post
LIFT = 1.25  # the crate's bottom, hoisted
PERIOD = 12.0
CRATE = 0.42
STORY = (6.45, 4.3)  # the story's strip east of the bays (x 6.45-7.9, y 4.3-7.9): toward the camera
STORIES = {"hermes": "Hermes: brązowy posąg boga handlu w locie na marmurowym cokole z napisem, wieniec",
           "amphorae": "amfory: rząd amfor transportowych w kamiennych pierścieniach, stojak z leżącymi amforami",
           "measures": "miary: marmurowy stół z brązowymi miarami i bezmian na trójnogu ważący worek"}
FOODS = ["wheat", "carrots", "onions", "cheese", "fish", "urchins", "pork", "meat", "oranges"]


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]


# ---- the quay and the mole

def quay(b, rng):
    """The stones of the quay along the whole shore, from the water's bed to the yard's top; the yard behind it."""
    b.solid("quay", 0, 0, t(BED), t(W), t(QUAY), t(TOP), block="quay")
    n = 10 if b.detail else 1
    for k in range(n):
        w = W / n
        b.cbox(t(k * w + 0.005), 0, t(BED), t(w - 0.01), t(QUAY), t(TOP - BED), t(0.02), "stone", stage=0.04,
               tint=rng.uniform(0.35, 0.6))
    b.box(t(0.02), t(QUAY), 0, t(W - 0.04), t(W - QUAY - 0.02), t(TOP), "stone", stage=0.05, tint=0.45)
    b.solid("yard", t(0.02), t(QUAY), 0, t(W - 0.02), t(W - 0.02), t(TOP), block="yard")


def mole(b, rng):
    """The mole of ashlar: two courses of blocks over the water's bed, the upper one its paving, staggered; its
    edges a little rough (each block its own tint)."""
    x0, x1, y0 = MOLE
    b.solid("mole", t(x0), t(y0), t(BED), t(x1), 0, t(TOP), block="mole")
    if not b.detail:
        b.box(t(x0), t(y0), t(BED), t(x1 - x0), t(-y0), t(TOP - BED), "stone", stage=0.06, tint=0.5)
        return
    mid = -0.12
    for course, (za, zb) in enumerate(((BED, mid), (mid, TOP))):
        rows = 5
        dy = -y0 / rows
        for r in range(rows):
            ya = y0 + r * dy
            cols = 4
            dx = (x1 - x0) / cols
            off = (0.5 * dx if (r + course) % 2 else 0.0)
            xs = [x0] + [x0 + off + k * dx for k in range(1, cols + (1 if off else 0)) if x0 < x0 + off + k * dx < x1] + [x1]
            for xa, xb in zip(xs, xs[1:]):
                b.cbox(t(xa + 0.006), t(ya + 0.006), t(za), t(xb - xa - 0.012), t(dy - 0.012), t(zb - za - 0.004),
                       t(0.025), "stone", stage=0.06 + 0.02 * course, tint=rng.uniform(0.3, 0.62))


def bollards(b):
    """Four stone bollards on the mole's edges, where the ships' lines are made fast."""
    for k, (x, y) in enumerate(((MOLE[0] + 0.25, -3.55), (MOLE[0] + 0.25, -1.2), (MOLE[1] - 0.25, -3.55),
                                (MOLE[1] - 0.25, -1.0))):
        b.prop("bollard %d" % k, t(x - 0.15), t(y - 0.15), t(TOP), t(x + 0.15), t(y + 0.15), t(TOP + 0.48))
        prof = [(0.13, 0), (0.13, 0.06), (0.1, 0.1), (0.09, 0.3), (0.12, 0.36), (0.14, 0.42), (0.11, 0.47),
                (0.0, 0.48)]
        b.lathe(t(x), t(y), t(TOP), [(t(r), t(z)) for r, z in prof], "stone", sides=14 if b.detail else 6,
                stage=0.4, tint=0.4)


# ---- the store

def store(b, rng, room):
    """The long store behind the quay: plastered brick on a stone socle under copper-patina tiles (stores, ch. 2),
    a door north to the quay at the mole's root, two south to the walk; windows high in the north wall and in the
    gables' middle; a painted key under the south eaves, antefixes, palmettes on the gables (ch. 14 point 7a)."""
    x, y, w, d = HALL
    D.footing(b, x, y, w, d, h=SOCLE, rng=rng, group="store")
    room(b, rng, x, y, w, d, SOCLE, WALL_H, thick=0.32, part="brick", plaster="plaster",
         doors=[("n", 3.4, 0.9, 1.95), ("s", 0.9, 0.8, 1.85), ("s", 6.0, 0.8, 1.85)],
         windows=[("n", 1.2, 0.45, 1.4, 0.45), ("n", 6.05, 0.45, 1.4, 0.45), ("s", 2.6, 0.45, 1.35, 0.5),
                  ("s", 4.65, 0.45, 1.35, 0.5), ("w", "mid", 0.4, 1.3, 0.45),
                  ("e", "mid", 0.4, 1.3, 0.45)], group="store")
    top = SOCLE + WALL_H
    if b.detail:
        D.meander(b, x + 0.1, y + d + 0.025, w - 0.2, top - 0.25, along_x=True, outward=1, unit=0.07, part="ochre",
                  stage=0.6)
    D.tiled_roof(b, x, y, w, d, top, RISE, rng, along_x=True, overhang=OVER, tiles="roof_patina", antefix=True,
                 group="store")
    if b.detail:
        D.acroteria(b, x, y, w, d, top, RISE * D.ROOF_STEEP, OVER, size=0.3)


def walk(b, rng):
    """The walk before the store's south doors: a jar of water and a pot of herbs west of the west door, a coil of
    rope east of the east door; nothing before the doors."""
    D.hydria(b, 0.42, WALK[0] + 0.3, scale=0.5, rng=rng, z=TOP)
    D.potted_plant(b, 1.95, WALK[0] + 0.3, scale=0.4, rng=rng, z=TOP, name="walk plant")
    coil(b, 7.3, WALK[0] + 0.3, TOP, "walk rope")


@D.finishing
def coil(b, x, y, z, name, r=0.2):
    """A coil of rope lying flat: turns of rope one on another."""
    b.prop(name, t(x - r - 0.04), t(y - r - 0.04), t(z), t(x + r + 0.04), t(y + r + 0.04), t(z + 0.12))
    for k in range(3 if b.detail else 1):
        rr = r - 0.035 * k
        pts = [(x + rr * math.cos(2 * math.pi * i / 16), y + rr * math.sin(2 * math.pi * i / 16), z + 0.025 + 0.035 * k)
               for i in range(17)]
        b.tube_path(_T(pts), t(0.024), "rope", sides=6 if b.detail else 4, stage=0.92)


# ---- the bays (ch. 14): what the pier keeps, a quarter of a bay a load

def bays(b, rng, story):
    """Eight bays of 1.6 x 1.9 m in two rows of four south of the walk, open to the sky, low stone curbs round each, a
    boarded floor; slot k in the order the game fills them (boot.gd PIER_ORDER: the foods, then the goods). Each
    quarter of a bay is a load of whatever the slot holds (Builder.store; the far view a block in its colour)."""
    curb, ch = 0.12, 0.38
    z0 = TOP
    edges = set()
    cells = [(c, r) for r in range(2) for c in range(4)]
    for c, r in cells:
        x0, ya, yb = c * BAY_W, BAY_Y[r], BAY_Y[r + 1]
        edges |= {("x", x0, ya, BAY_W), ("x", x0, yb, BAY_W), ("y", x0, ya, yb - ya), ("y", x0 + BAY_W, ya, yb - ya)}
    lo, hi = 0.05, W - 0.05
    for axis, ex, ey, n in sorted(edges):
        if axis == "x":
            yy = min(max(ey - curb / 2, lo), hi - curb)
            xa, xb = max(ex, lo), min(ex + n, hi)
            b.cbox(t(xa), t(yy), t(z0), t(xb - xa), t(curb), t(ch), t(0.02), "stone", stage=0.3,
                   tint=rng.uniform(0.35, 0.6))
            b.solid("curb", t(xa), t(yy), t(z0), t(xb), t(yy + curb), t(z0 + ch), block="curb")
        else:
            xx = min(max(ex - curb / 2, lo), hi - curb)
            ya, yb = ey, min(ey + n, hi)
            b.cbox(t(xx), t(ya), t(z0), t(curb), t(yb - ya), t(ch), t(0.02), "stone", stage=0.3,
                   tint=rng.uniform(0.35, 0.6))
            b.solid("curb", t(xx), t(ya), t(z0), t(xx + curb), t(yb), t(z0 + ch), block="curb")
    for slot, (c, r) in enumerate(cells):
        x0, ya, yb = c * BAY_W, BAY_Y[r], BAY_Y[r + 1]
        ix, iy = x0 + 0.06 + (0.05 if c == 0 else 0), ya + 0.06
        iw = x0 + BAY_W - 0.06 - ix
        idp = yb - 0.06 - (0.05 if r == 1 else 0) - iy
        b.box(t(ix), t(iy), t(z0), t(iw), t(idp), t(0.03), "dark_wood", stage=0.32, tint=0.45)
        z = z0 + 0.03
        for q in range(4):  # one quarter a load: north-west, north-east, south-west, south-east
            cx0, cy0 = ix + (q % 2) * iw / 2, iy + (q // 2) * idp / 2
            if not b.detail:
                b.store = (slot, 99, q + 1)
                b.box(t(cx0 + 0.04), t(cy0 + 0.04), t(z), t(iw / 2 - 0.08), t(idp / 2 - 0.08), t(0.22), "grain",
                      stage=0.99)
                b.store = None
                continue
            for food in FOODS:
                b.store = (slot, GD.code(food), q + 1)
                F.strip(b, food, cx0 + 0.02, cy0 + 0.02, z, iw / 2 - 0.04, idp / 2 - 0.04, rng)
                b.store = None
            for good in GD.GOODS:
                if good in ("sculpture", "wheat"):
                    continue
                b.store = (slot, GD.code(good), q + 1)
                GD.cell(b, good, cx0, cy0, z, iw / 2, idp / 2, rng)
                b.store = None
        if b.detail:  # a sculpture: the whole bay, one to a bay
            b.store = (slot, GD.code("sculpture"), 1)
            GD.sculpture(b, ix + iw / 2, iy + idp / 2, z, rng)
            b.store = None


# ---- the crane (R-020)

def crane(b, rng):
    """A slewing crane on the mole's east side: a mast on a stone block with two braces, a head turning on it, the
    jib out from the head with a pulley at its end, the rope down from it, a crate on its hook. At rest the jib
    points east over the water, where a ship's deck lies; groups 1 the head and jib, 2 the rope, 3 the crate."""
    px, py = CRANE
    blk = 0.22
    b.solid("crane block", t(px - blk), t(py - blk), t(TOP), t(px + blk), t(py + blk), t(TOP + 0.25), block="crane")
    b.cbox(t(px - blk), t(py - blk), t(TOP), t(2 * blk), t(2 * blk), t(0.25), t(0.02), "stone", stage=0.5, tint=0.55)
    zb = TOP + 0.25
    b.prop("crane post", t(px - 0.1), t(py - 0.1), t(zb), t(px + 0.1), t(py + 0.1), t(TOP + POST_H))
    b.log((t(px), t(py), t(zb)), (t(px), t(py), t(TOP + POST_H)), t(0.08), sides=10 if b.detail else 6, stage=0.55,
          tint=0.45)
    for sx, sy in ((0, -1), (-1, 0)):  # two braces from the block up the mast, north and west (the windlass south)
        b.log((t(px + sx * (blk - 0.03)), t(py + sy * (blk - 0.03)), t(zb)), (t(px + sx * 0.06), t(py + sy * 0.06), t(zb + 0.9)),
              t(0.035), sides=6, stage=0.56)
    head = TOP + POST_H - 0.1
    windlass(b)
    if b.detail:  # the hauling rope from the drum up the mast to the head (it runs into the mast's axis: the head turns)
        b.tube_path(_T([(px, WIND[1], WIND[2] + WIND_R), (px, py + 0.09, head - 0.2)]), t(0.012), "rope", sides=4,
                    stage=0.62)
    b.loop = 1
    b.log((t(px - 0.3), t(py), t(head)), (t(px + JIB + 0.08), t(py), t(head)), t(0.07), sides=8 if b.detail else 5,
          stage=0.6, tint=0.5)  # the jib, its tail over the mast for the balance
    b.cbox(t(px - 0.45), t(py - 0.15), t(head - 0.12), t(0.22), t(0.3), t(0.22), t(0.02), "stone", stage=0.6,
           tint=0.45)  # a counterweight stone on its tail
    b.log((t(px + JIB), t(py - 0.06), t(head - 0.08)), (t(px + JIB), t(py + 0.06), t(head - 0.08)), t(0.07),
          sides=12 if b.detail else 6, stage=0.62)  # the pulley
    if b.detail:
        b.tube_path(_T([(px, py, head + 0.45), (px + JIB, py, head + 0.03)]), t(0.012), "rope", sides=4, stage=0.62)
        b.tube_path(_T([(px - 0.3, py, head + 0.03), (px, py, head + 0.45)]), t(0.012), "rope", sides=4, stage=0.62)
        b.log((t(px), t(py), t(head)), (t(px), t(py), t(head + 0.48)), t(0.04), sides=6, stage=0.61)  # the king post
    b.loop = 2
    b.tube_path(_T([(px + JIB, py, head - 0.15), (px + JIB, py, head - 1.15)]), t(0.014), "rope", sides=5, stage=0.9)
    b.loop = 3
    cz = head - 1.15 - 0.08 - CRATE  # the crate hangs under the rope's end (rope 1 m long at rest)
    _crate(b, px + JIB, py, cz)
    b.loop = None
    return cz


WIND = (CRANE[0], CRANE[1] + 0.42, TOP + 0.5)  # the windlass's drum: its middle (x, y, z), along x
WIND_R = 0.075


def windlass(b):
    """The windlass south of the mast: two plank cheeks on the paving, the drum between them with the rope wound on
    it, a crank at each end (group 4: turns as the rope pays out and is hauled in)."""
    x, y, z = WIND
    b.prop("windlass", t(x - 0.3), t(y - 0.12), t(TOP), t(x + 0.3), t(y + 0.12), t(z + 0.12))
    for s_ in (-1, 1):
        b.box(t(x + s_ * 0.2 - 0.03), t(y - 0.1), t(TOP), t(0.06), t(0.2), t(z - TOP + 0.08), "wood", stage=0.55,
              tint=0.45)
    b.loop = 4
    b.log((t(x - 0.17), t(y), t(z)), (t(x + 0.17), t(y), t(z)), t(WIND_R), sides=10 if b.detail else 6, stage=0.6)
    if b.detail:
        for k in range(4):  # the rope wound on it
            xx = x - 0.12 + 0.08 * k
            pts = [(xx, y + (WIND_R + 0.01) * math.sin(2 * math.pi * i / 12), z + (WIND_R + 0.01) * math.cos(2 * math.pi * i / 12))
                   for i in range(13)]
            b.tube_path(_T(pts), t(0.012), "rope", sides=4, stage=0.61)
    for s_ in (-1, 1):  # the cranks: an arm out of the drum's axle beyond the cheek, a handle
        ex = x + s_ * 0.27
        b.box(t(ex - 0.015), t(y - 0.02), t(z - 0.02), t(0.03), t(0.04), t(0.2), "dark_wood", stage=0.62)
        b.log((t(ex), t(y), t(z + 0.16)), (t(ex + s_ * 0.1), t(y), t(z + 0.16)), t(0.016), sides=6, stage=0.62)
    b.loop = None


def _crate(b, x, y, z, sling=True):
    s = CRATE
    b.cbox(t(x - s / 2), t(y - s / 2), t(z), t(s), t(s), t(s * 0.8), t(0.015), "wood", stage=0.9, tint=0.55)
    if b.detail:
        for zz in (0.05, s * 0.8 - 0.09):  # its bands
            b.box(t(x - s / 2 - 0.006), t(y - s / 2 - 0.006), t(z + zz), t(s + 0.012), t(s + 0.012), t(0.04), "dark_wood",
                  stage=0.9)
        for ox in ((-0.1, 0.1) if sling else ()):  # the sling over it to the hook
            b.tube_path(_T([(x + ox * 1.6, y, z + s * 0.8), (x, y, z + s * 0.8 + 0.08)]), t(0.008), "rope", sides=4,
                        stage=0.9)


def crane_pose(cz):
    """The loop (12 s): the rope runs down to a ship's deck by the mole (0-2 s), the crate is hooked and lifted
    (2.4-4.4 s), the jib swings half round over the mole (4.4-6.6 s), the crate is let down onto the paving
    (6.6-8.2 s), unhooked and carried off (8.4 s), the empty rope is hauled up (8.4-9.6 s) and the jib swings back
    (9.6-11.8 s). Smooth starts and stops (R-020 point 2)."""
    from mathutils import Matrix, Vector
    px, py = CRANE
    head = TOP + POST_H - 0.1
    top = head - 0.15  # the rope's top at the pulley
    axis = Vector((t(px), -t(py), 0))
    pulley = Vector((t(px + JIB), -t(py), t(top)))
    rest_bottom = cz  # the crate's bottom at rest
    ship = WATER + 0.65  # a merchantman's deck by the mole
    deck = TOP + 0.01

    def ease(a, b_, tt):
        f = min(max((tt - a) / (b_ - a), 0.0), 1.0)
        return f * f * (3 - 2 * f)

    def bottom(tt):  # the crate's (or the empty hook's) height
        down_ship = rest_bottom + (ship - rest_bottom) * ease(0.0, 2.0, tt)
        up = down_ship + (LIFT - ship) * ease(2.4, 4.4, tt)
        down_deck = up + (deck - LIFT) * ease(6.6, 8.2, tt)
        return down_deck + (rest_bottom - deck) * ease(8.4, 9.6, tt)

    def pose(time):
        tt = time % PERIOD
        ang = math.pi * (ease(4.4, 6.6, tt) - ease(9.6, 11.8, tt))
        rot = Matrix.Translation(axis) @ Matrix.Rotation(ang, 4, "Z") @ Matrix.Translation(-axis)
        z = bottom(tt)
        drop = rest_bottom - z  # how much lower than at rest
        length = (top - (rest_bottom + CRATE * 0.8 + 0.08) + drop) / (top - (rest_bottom + CRATE * 0.8 + 0.08))
        rope = rot @ Matrix.Translation(pulley) @ Matrix.Diagonal((1, 1, length, 1)) @ Matrix.Translation(-pulley)
        shown = 1.0 if 2.2 <= tt < 8.3 else 0.0  # the crate: hooked from the ship's deck, gone once set down
        centre = Vector((t(px + JIB), -t(py), t(rest_bottom)))
        crate = rot @ Matrix.Translation(Vector((0, 0, t(z - rest_bottom)))) @ Matrix.Translation(centre) @ \
            Matrix.Diagonal((shown, shown, shown, 1)) @ Matrix.Translation(-centre)
        wx, wy, wz = WIND
        drum = Vector((0, -t(wy), t(wz)))
        turn = -(t(z - rest_bottom)) / t(WIND_R)  # the drum pays out what the hook goes down
        wind = Matrix.Translation(drum) @ Matrix.Rotation(turn, 4, "X") @ Matrix.Translation(-drum)
        return {1: rot, 2: rope, 3: crate, 4: wind}
    return pose


# ---- the stories, on the strip east of the bays (x 6.45-7.9, y 4.3-7.9), toward the camera

@makes("plant")
@D.finishing
def hermes_story(b, rng):
    """A bronze Hermes in flight (bo_hermes.py, the god of trade and of the harbour's merchants) on a marble pedestal
    with a moulded foot and cornice, his name cut in its face toward the land, a laurel wreath hung on it."""
    import bo_hermes as HE
    sx, sy = 7.15, 6.1
    ph = 0.85
    b.solid("pedestal", t(sx - 0.38), t(sy - 0.38), t(TOP), t(sx + 0.38), t(sy + 0.38), t(TOP + ph))
    b.cbox(t(sx - 0.38), t(sy - 0.38), t(TOP), t(0.76), t(0.76), t(0.1), t(0.015), "marble", stage=0.55, tint=0.5)
    b.cbox(t(sx - 0.32), t(sy - 0.32), t(TOP + 0.1), t(0.64), t(0.64), t(ph - 0.2), t(0.01), "marble", stage=0.56,
           tint=0.55)
    b.cbox(t(sx - 0.37), t(sy - 0.37), t(TOP + ph - 0.1), t(0.74), t(0.74), t(0.1), t(0.015), "marble", stage=0.57,
           tint=0.5)
    if b.detail:  # the wreath on its south face
        for k in range(14):
            a = 2 * math.pi * k / 14
            cx, cz = sx + 0.13 * math.cos(a), TOP + 0.45 + 0.13 * math.sin(a)
            b.obox((t(cx), t(sy + 0.325), t(cz)), (t(0.035 * -math.sin(a)), 0, t(0.035 * math.cos(a))),
                   (t(0.02 * math.cos(a)), 0, t(0.02 * math.sin(a))), (0, t(0.008), 0), "leaves", stage=0.96,
                   tint=0.5)
    first = b.mark()
    HE.hermes(b, sx, sy, TOP + ph, s=0.72, yaw=-0.4)
    b.solid_since("statue", first)


@makes("oil", "wine")
@D.finishing
def amphorae_story(b, rng):
    """Transport amphorae just off a ship: five standing in their rings of stones, and a rack of two rails on posts
    with three more lying in it, their toes to the west."""
    for k, (x, y) in enumerate(((6.8, 4.7), (7.4, 4.7), (6.8, 5.3), (7.4, 5.3), (7.1, 5.9))):
        D.amphora(b, x, y, scale=0.62, rng=rng, z=TOP, name="amphora %d" % k)
    y0, y1, x = 6.3, 7.85, 7.15
    b.prop("amphora rack", t(x - 0.16), t(y0), t(TOP), t(x + 0.16), t(y1), t(TOP + 0.62))
    for y in (y0 + 0.04, (y0 + y1) / 2, y1 - 0.04):
        for ox in (-0.12, 0.12):
            b.box(t(x + ox - 0.03), t(y - 0.03), t(TOP), t(0.06), t(0.06), t(0.4), "wood", stage=0.6, tint=0.45)
    for ox in (-0.12, 0.12):
        b.box(t(x + ox - 0.025), t(y0 + 0.01), t(TOP + 0.36), t(0.05), t(y1 - y0 - 0.02), t(0.05), "wood", stage=0.61)
    import bo_market as M
    for k in range(3):
        ay = y0 + 0.08 + k * 0.5
        M.amphora(b, "wine" if k % 2 else "olive_oil", (x, ay, TOP + 0.44), (0.0, 1.0, 0.08), 0.44, 0.4 + 0.15 * k)


@makes("grain", "cloth")
@D.finishing
def measures_story(b, rng):
    """The harbour's measures: a marble table on two slabs with three bronze measures of grain and oil, the largest
    full of wheat; by it a steelyard hung from a wooden tripod, a sack on its hook, a bronze weight on its arm."""
    x0, y0, x1, y1, h = 6.6, 4.6, 7.75, 5.15, 0.78
    b.solid("measures table", t(x0), t(y0), t(TOP), t(x1), t(y1), t(TOP + h))
    for x in (x0 + 0.08, x1 - 0.2):
        b.cbox(t(x), t(y0 + 0.08), t(TOP), t(0.12), t(y1 - y0 - 0.16), t(h - 0.08), t(0.01), "marble", stage=0.55,
               tint=0.5)
    b.cbox(t(x0), t(y0), t(TOP + h - 0.08), t(x1 - x0), t(y1 - y0), t(0.08), t(0.012), "marble", stage=0.56, tint=0.55)
    zt = TOP + h
    for k, (x, r, hh) in enumerate(((x0 + 0.22, 0.12, 0.2), (x0 + 0.53, 0.09, 0.15), (x0 + 0.8, 0.065, 0.11))):
        y = (y0 + y1) / 2
        b.prop("measure %d" % k, t(x - r - 0.01), t(y - r - 0.01), t(zt), t(x + r + 0.01), t(y + r + 0.01), t(zt + hh + 0.01))
        prof = [(r, 0), (r, hh * 0.1), (r * 0.92, hh * 0.15), (r * 0.92, hh * 0.85), (r, hh * 0.9), (r * 1.02, hh)]
        b.lathe(t(x), t(y), t(zt), [(t(a), t(c)) for a, c in prof], "bronze", sides=18 if b.detail else 6,
                stage=0.95, tint=0.5, top="grain" if k == 0 else None)
    # The steelyard on its tripod east of the table.
    sx, sy, top = 7.15, 6.2, TOP + 1.55
    b.prop("steelyard", t(sx - 0.3), t(sy - 0.3), t(TOP), t(sx + 0.3), t(sy + 0.3), t(top + 0.06))
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.4
        b.log((t(sx + 0.27 * math.cos(a)), t(sy + 0.27 * math.sin(a)), t(TOP)), (t(sx), t(sy), t(top)), t(0.025),
              sides=6, stage=0.6, tint=0.45)
    if not b.detail:
        return
    hook = top - 0.25
    b.tube_path(_T([(sx, sy, top), (sx, sy, hook)]), t(0.008), "iron", sides=4, stage=0.95)
    b.tube_path(_T([(sx - 0.08, sy, hook), (sx + 0.24, sy, hook + 0.02)]), t(0.012), "bronze", sides=6,
                stage=0.95)  # the arm, the weight's side to the east
    b.lathe(t(sx + 0.2), t(sy), t(hook - 0.12), [(0, 0), (t(0.03), t(0.02)), (t(0.035), t(0.06)), (0, t(0.1))],
            "bronze", sides=10, stage=0.95)  # the weight
    b.tube_path(_T([(sx + 0.2, sy, hook), (sx + 0.2, sy, hook - 0.02)]), t(0.005), "iron", sides=4, stage=0.95)
    b.tube_path(_T([(sx - 0.06, sy, hook), (sx - 0.06, sy, hook - 0.25)]), t(0.006), "iron", sides=4, stage=0.95)
    zs = hook - 0.25 - 0.42  # the sack hanging on the hook, clear of the ground
    b.lathe(t(sx - 0.06), t(sy), t(zs), [(0, 0), (t(0.12), t(0.03)), (t(0.15), t(0.18)), (t(0.11), t(0.36)),
                                          (t(0.04), t(0.42)), (0, t(0.42))], "linen", sides=12, stage=0.95, tint=0.5)


def story(b, rng, name):
    {"hermes": hermes_story, "amphorae": amphorae_story, "measures": measures_story}[name](b, rng)


def quay_life(b, rng):
    """On the quay: west of the mole a coil of rope, an amphora and a pot of flowers at its west end; east of it
    three crates just landed, two side by side and one on them."""
    coil(b, 0.75, 1.0, TOP, "quay rope", r=0.24)
    D.potted_plant(b, 0.3, 1.65, scale=0.4, rng=rng, z=TOP, name="quay plant")
    D.amphora(b, 1.45, 1.05, scale=0.6, rng=rng, z=TOP, name="quay amphora")
    crates(b, 6.5, 0.9)


@D.finishing
def crates(b, x, y):
    s = CRATE
    b.prop("quay crates", t(x - 0.02), t(y - 0.02), t(TOP), t(x + 2 * s + 0.07), t(y + s + 0.02), t(TOP + 1.6 * s + 0.02))
    for k, (cx, cz) in enumerate(((x + s / 2, TOP), (x + 1.5 * s + 0.05, TOP), (x + s + 0.03, TOP + 0.8 * s))):
        _crate(b, cx, y + s / 2, cz, sling=False)


def build(b, rng, story_name, room):
    b.water_north = t(-MOLE[2] + 0.05)  # the mole over the water (check_models.py WATER_SIDE)
    quay(b, rng)
    mole(b, rng)
    bollards(b)
    store(b, rng, room)
    walk(b, rng)
    bays(b, rng, story_name)
    quay_life(b, rng)
    story(b, rng, story_name)
    cz = crane(b, rng)
    if b.detail:
        D.ivy(b, HALL[0], HALL[1] + 0.2, 1.1, SOCLE, SOCLE + WALL_H - 0.5, rng, along_x=False, out=-1)
    D.grass(b, rng, 10)
    b.scaffold(height=t(SOCLE + WALL_H + RISE + 0.6))
    if b.detail:
        b.loop_anim = (PERIOD, crane_pose(cz))
        b.loop_allow = ("crane post", "crane block", "mole", "windlass")


# ---- the merchant ship (the `trade_ship` walker, boot.gd BOAT_WALKERS; docs/STYL-BUDOWLI.md ch. 53a)
# A round merchantman (common knowledge of the Greek holkas and the Kyrenia wreck, no shapes taken): broad and
# deep against the trireme (beam to length about 1:3), no ram, a short foredeck and afterdeck over an open hold,
# one mast amidships with a broad square sail, the stern post curling up and forward, two steering oars on the
# quarters, an eye on each side of the bow. Her hold full of amphorae of wine and oil and crates. In metres on
# the pier's plot (8 x 8), her middle on the plot's middle, her bow east.
SHIP_X = (1.8, 6.2)  # her stern and bow (x)
SHIP_YC = 4.0
SHIP_W, SHIP_D = 1.6, 0.95  # her beam and her depth amidships
SHIP_ZK = FI.WATER - 0.15  # her keel amidships (check_models.py: the water side reaches 0.5 m down, as the trireme's)
SHIP_SHEER = (0.55, 0.35)  # her sheer's rise to the stern and to the bow
SHIP_RIG = 1.4  # her rig against the fishing boat's


def _ship_half(f):
    return 0.5 * SHIP_W * math.sin(math.pi * min(max(f, 0.0), 1.0)) ** 0.7


def _ship_top(f):
    return SHIP_ZK + SHIP_D + SHIP_SHEER[1 if f > 0.5 else 0] * (2 * f - 1) ** 2


def _ship_f(x):
    return (x - SHIP_X[0]) / (SHIP_X[1] - SHIP_X[0])


def _ship_deck(b, xa, xb, steps):
    """A deck of planks from xa to xb, flat, a hand under the gunwale at its inner (lower) end, each step as wide
    as the hull is at its narrower end."""
    fa, fb = _ship_f(xa), _ship_f(xb)
    inner = fb if abs(fb - 0.5) < abs(fa - 0.5) else fa
    z = _ship_top(inner) - 0.12
    w = (xb - xa) / steps
    for k in range(steps):
        x = xa + k * w
        hw = min(_ship_half(_ship_f(x)), _ship_half(_ship_f(x + w))) * 0.9
        b.box(t(x), t(SHIP_YC - hw), t(z - 0.04), t(w), t(2 * hw), t(0.04), "wood", stage=0.94, tint=0.6)
    return z


@makes("oil", "wine", "cloth")
def trade_ship(b, rng):
    """The merchant ship at sea (the `trade_ship` walker): she comes whole, her sail set; her work loop is the
    sail filling and slackening in the gusts (as the fishing boat's)."""
    from mathutils import Matrix, Vector
    import bo_corral
    import bo_market as M
    limb = bo_corral.limb
    b.water_north = 0.0  # she lies within the plot
    x0, x1 = SHIP_X
    yc, zk = SHIP_YC, SHIP_ZK
    zt = zk + SHIP_D  # the gunwale amidships
    z_top = _ship_top(0.0) + 0.72  # the stern post's head
    b.prop("ship", t(x0 - 0.3), t(yc - 0.85), t(zk - 0.05), t(x1 + 0.2), t(yc + 0.85), t(z_top))
    # Her hull: pitched below, bare wood above, a red wale along the gunwale.
    if b.detail:
        FI.hull(b, x0, x1, yc, zk, SHIP_W, SHIP_D, "pitched_wood", tint=0.5, sections=36, around=24, sheer=SHIP_SHEER,
                paint=lambda f, s: "wood" if s < 0.4 else None, levels=lambda f: [(0.4, 6)])
        FI.hull(b, x0, x1, yc, zk, SHIP_W, SHIP_D, "pitched_wood", frame="keel", sheer=SHIP_SHEER)
        for s_ in (-1, 1):
            pts = [(x0 + (x1 - x0) * f, yc + s_ * (_ship_half(f) + 0.008), _ship_top(f) - 0.08)
                   for f in [i / 24 for i in range(2, 23)]]
            b.tube_path(_T(pts), t(0.028), "red_paint", sides=6, stage=0.95, caps=False)
            FI.boat_eye(b, x0, x1, yc, zt, s_, half=0.5 * SHIP_W, depth=SHIP_D, sheer=SHIP_SHEER[1], back=0.5, scale=1.7,
                        iris="red_paint")
    else:
        FI.hull(b, x0, x1, yc, zk, SHIP_W, SHIP_D, "pitched_wood", tint=0.5, sections=10, around=6, sheer=SHIP_SHEER,
                paint=lambda f, s: "wood" if s < 0.4 else None)
    # The stem, straight and raked, and the stern post curling up and forward over the afterdeck.
    tb, ts = _ship_top(1.0), _ship_top(0.0)
    for pts, radii in (([(x1 - 0.06, yc, tb - 0.55), (x1 + 0.05, yc, tb - 0.05), (x1 + 0.1, yc, tb + 0.18)],
                        [0.06, 0.055, 0.04]),
                       ([(x0 + 0.06, yc, ts - 0.5), (x0 - 0.08, yc, ts), (x0 - 0.1, yc, ts + 0.42), (x0, yc, ts + 0.64),
                         (x0 + 0.16, yc, ts + 0.68), (x0 + 0.24, yc, ts + 0.58)], [0.07, 0.065, 0.055, 0.045, 0.036, 0.03])):
        before = set(b.bm.verts)
        limb(b, pts, radii, "pitched_wood", fine=b.detail)
        for v in [v for v in b.bm.verts if v not in before]:
            v.co.y = -t(yc) + (v.co.y + t(yc)) * 0.55
    # The decks fore and aft and the hold's floor between them.
    _ship_deck(b, x0 + 0.3, x0 + 1.05, 4 if b.detail else 1)
    _ship_deck(b, x1 - 0.95, x1 - 0.25, 4 if b.detail else 1)
    zf = zt - 0.55
    for xa, xb in ((x0 + 1.05, 4.0), (4.0, x1 - 0.95)):
        hw = min(_ship_half(_ship_f(xa)), _ship_half(_ship_f(xb))) * 0.66
        b.box(t(xa), t(yc - hw), t(zf - 0.04), t(xb - xa), t(2 * hw), t(0.04), "wood", stage=0.93, tint=0.45)
    # The cargo: amphorae of wine and oil standing in three rows aft of the mast, crates forward of it.
    n = 0
    for i, x in enumerate((3.1, 3.42, 3.74, 4.06)):
        for j, dy in enumerate((-0.31, 0.0, 0.31)):
            M.amphora(b, "wine" if (i + j) % 2 else "olive_oil", (x, yc + dy, zf), (0.0, 0.0, 1.0), 0.55,
                      0.35 + 0.3 * rng.random())
            n += 1
    for cx, cy, cz in ((4.85, yc - 0.23, zf), (4.85, yc + 0.23, zf), (4.85, yc, zf + CRATE * 0.8)):
        _crate(b, cx, cy, cz, sling=False)
    # The steering oars on her quarters, their looms through the gunwale, their blades in the water astern.
    for s_ in (-1, 1):
        f = 0.13
        a = (x0 + f * (x1 - x0), yc + s_ * (_ship_half(f) + 0.04), _ship_top(f) + 0.08)
        e = (x0 - 0.2, yc + s_ * (_ship_half(f) + 0.18), FI.WATER - 0.08)
        b.log(tuple(t(c) for c in a), tuple(t(c) for c in e), t(0.03), sides=6 if b.detail else 3, stage=0.95,
              tint=0.5)
        before = set(b.bm.verts)
        m_ = tuple(a[c] + (e[c] - a[c]) * 0.6 for c in range(3))
        limb(b, [m_, e], [0.03, 0.1], "wood", fine=b.detail)
        c_ = -t(e[1])
        for v in [v for v in b.bm.verts if v not in before]:
            v.co.y = c_ + (v.co.y - c_) * 0.3
    # Her rig: the mast amidships, the yard, the broad sail set with a band across it.
    mx0 = x0 + 0.58 * (x1 - x0)
    half = 0.95 * SHIP_RIG
    b.prop("mast", t(mx0 - 0.06), t(yc - half * 1.03), t(z_top), t(mx0 + 0.06), t(yc + half * 1.03),
           t(zt + 1.95 * SHIP_RIG))
    mx, yz = FI.rig(b, x0, x1, yc, zt, rng, furled=False, scale=SHIP_RIG, band="cloth")
    if not b.detail:
        return
    pivot = Vector((t(mx), 0.0, t(yz - 0.05 * SHIP_RIG)))

    def pose(time):
        out = {}
        for k in range(FI.SAIL_STAGES):
            a = math.radians(3 + 2 * k) * (0.55 + 0.45 * math.sin(2 * math.pi * time / FI.SAIL_PERIOD - 0.5 * k))
            out[k + 1] = Matrix.Translation(pivot) @ Matrix.Rotation(-a, 4, "Y") @ Matrix.Translation(-pivot)
        return out
    b.loop_anim = (FI.SAIL_PERIOD, pose)
    b.loop_allow = ("mast", "ship")
