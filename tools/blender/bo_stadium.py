"""The stadium (Z:108-109; docs/gameplay/09-kultura.md; docs/STYL-BUDOWLI.md ch. 60).

Mechanics unchanged (data/buildings.json, data/building_stats.json): 10x5 by a road, one in the city, the player may
turn it (two orientations, as the palace), 45 workers, no risk of fire, a risk of falling down from the medium
level; it sends its competitors (random), takes the competitors trained in the gymnasium, holds the games; Apollo
sanctifies it. Pattern (S-008, eZeus, analysis only): one image a orientation and a work overlay. Our own (common
knowledge, no shapes taken): the running track (dromos) of packed sand, a stade long; a stone starting sill
(balbis) across each end with two grooves for the runners' toes; at the start the hysplex, a gate of posts between
the lanes with a wooden bar across each lane, all bars dropped at once by the starter (Isthmia, Nemea); a stone
channel along the track carrying water to basins for the runners and the crowd (Olympia); the spectators on an
embankment along one side, stone seats in front, the judges (hellanodikai) on a raised stand of their own; the
way in through a gate.

The stadium (20 x 10 m, x east, y south, the camera from the south-east): along the middle the track of sand with a
sill at each end, the hysplex of six posts and five bars at the east one; north of it the seats in five rows of
blue-grey stone (culture, ch. 2) against a back wall, the front row of marble, two stepped aisles, the judges' stand
of marble with four thrones in the middle; along both long sides a stone water channel, basins on its south side;
to the south a lawn, low, so the camera sees the track and the seats over it, the gate of two marble pillars and a
lintel with ΣΤΑΔΙΟΝ on it, a path of slabs to the track, cypresses in the corners, laurels by the gate. The stories
on the lawn east of the gate or (the judges) over their stand.
"""
import math
import random

import bo_detail as D
from bo_asset import makes
from bo_detail import t

W, H = 20.0, 10.0
TRACK = (1.0, 3.65, 19.0, 6.35)  # the sand (x0, y0, x1, y1)
SAND = 0.03
SILLS = ((1.5, 1.82), (18.18, 18.5))  # the starting sills across the track (x0, x1)
SILL_TOP = 0.036
LANES = 5
LANE = (TRACK[3] - TRACK[1]) / LANES
GUTTERS = ((3.35, 3.65), (6.35, 6.65))  # the water channels along the track (y0, y1)
BASINS = (4.0, 8.0, 12.0, 16.0)  # x of the basins south of the south channel
ROW_D, RISER, ROWS = 0.5, 0.3, 5  # the seats: depth, rise, rows (the front row's front at GUTTERS[0][0])
SEATS = (0.8, 19.2)  # their ends
AISLES = (4.6, 15.4)
AISLE_W = 0.5
STAND = (8.6, 11.4)  # the judges' stand (x0, x1), in place of the two front rows
STAND_TOP = 0.45
BACK = (0.4, 0.85, 1.85)  # the back wall: y0, y1, top
GATE = (9.2, 10.8, 9.1, 9.4, 2.3)  # the gate's pillars from x 9.2 and to 10.8, y 9.1-9.4, their height
POST_X = (18.305, 18.375)  # the hysplex's posts on the east sill
ARM_X = (18.24, 18.29)  # its bars, on the posts' west faces
ARM_Z = 0.92  # their pivots
PERIOD = 8.0
STORIES = {"apollo": "ołtarzyk Apolla na trawniku na wschód od bramy: ołtarz z lirą i wieńcem laurowym",
           "prizes": "stół nagród: marmurowy stół z wieńcami oliwnymi i gałązkami palmy, obok dwie amfory z oliwą dla zwycięzców",
           "judges": "trybuna sędziów pod purpurowym baldachimem na czterech słupach z frędzlami"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _row(i):
    """The i-th row of seats from the front: y0, y1, its seat's top."""
    y1 = GUTTERS[0][0] - ROW_D * i
    return y1 - ROW_D, y1, RISER * (i + 1)


def track(b, rng):
    """The track of sand between the channels, the two starting sills of marble across it with two grooves each
    (where the runners set their toes), the sand cut at them."""
    x0, y0, x1, y1 = TRACK
    g = random.Random(b.name.replace("_lod1", "") + " track")
    b.solid("track", t(x0), t(y0), 0, t(x1), t(y1), t(SAND), block="track")
    edges = [x0] + [v for s in SILLS for v in s] + [x1]
    for k in range(0, len(edges), 2):
        b.box(t(edges[k]), t(y0), 0, t(edges[k + 1] - edges[k]), t(y1 - y0), t(SAND), "sand", stage=0.3, tint=0.55)
    if b.detail:  # the lanes' lines scratched in the sand, a little darker
        for k in range(1, LANES):
            yy = y0 + LANE * k
            b.box(t(SILLS[0][1] + 0.05), t(yy - 0.006), t(SAND), t(SILLS[1][0] - SILLS[0][1] - 0.1), t(0.012), t(0.004),
                  "sand", stage=0.31, tint=0.25)
    for s0, s1 in SILLS:
        b.solid("sill", t(s0), t(y0), 0, t(s1), t(y1), t(SILL_TOP), block="track")
        w = s1 - s0
        strips = [(0.0, 0.3), (0.36, 0.64), (0.7, 1.0)]  # three strips, a groove of 6 % between each
        if not b.detail:  # the strips without their chamfers (one slab 32 cm wide, 3.6 cm thin, would grow to 12 cm)
            for a, c in strips + [(0.3, 0.7)]:
                b.box(t(s0 + w * a), t(y0), 0, t(w * (c - a)), t(y1 - y0), t(SILL_TOP if c - a < 0.4 else 0.018),
                      "marble", stage=0.25, tint=0.6)
            continue
        for a, c in strips:
            b.cbox(t(s0 + w * a), t(y0), 0, t(w * (c - a)), t(y1 - y0), t(SILL_TOP), t(0.006), "marble", stage=0.25,
                   tint=g.uniform(0.5, 0.65))
        for a, c in ((0.3, 0.36), (0.64, 0.7)):  # the grooves' floors
            b.box(t(s0 + w * a), t(y0), 0, t(w * (c - a)), t(y1 - y0), t(0.018), "marble", stage=0.25, tint=0.4)


@makes("water")
def channels(b, rng):
    """A water channel of stone along each long side of the track: two kerbs, water between them; basins of stone
    on the south channel's lawn side, each with water."""
    det = b.detail
    for y0, y1 in GUTTERS:
        b.solid("channel", t(TRACK[0]), t(y0), 0, t(TRACK[2]), t(y1), t(0.12), block="channel")
        if det:
            n = 12
            for k in range(n):  # kerbs in lengths, a hair apart
                xa = TRACK[0] + (TRACK[2] - TRACK[0]) * k / n + 0.003
                xb = TRACK[0] + (TRACK[2] - TRACK[0]) * (k + 1) / n - 0.003
                for ya, yb in ((y0, y0 + 0.07), (y1 - 0.07, y1)):
                    b.cbox(t(xa), t(ya), 0, t(xb - xa), t(yb - ya), t(0.12), t(0.008), "stone", stage=0.21, tint=0.55)
            # the water from the ground up (a floor of stone 4 cm thin would grow to its 14 cm slab, half under the ground)
            b.box(t(TRACK[0] + 0.01), t(y0 + 0.07), 0, t(TRACK[2] - TRACK[0] - 0.02), t(y1 - y0 - 0.14), t(0.09), "water",
                  stage=0.9)
        else:
            b.box(t(TRACK[0]), t(y0), 0, t(TRACK[2] - TRACK[0]), t(y1 - y0), t(0.12), "stone", stage=0.2, tint=0.5)
    y = GUTTERS[1][1]
    for x in BASINS:
        b.solid("basin", t(x - 0.28), t(y), 0, t(x + 0.28), t(y + 0.5), t(0.32), block="channel")
        b.cbox(t(x - 0.28), t(y), 0, t(0.56), t(0.5), t(0.32), t(0.015), "stone", stage=0.22, tint=0.5)
        b.box(t(x - 0.22), t(y + 0.06), t(0.28), t(0.44), t(0.38), t(0.02), "water", stage=0.9)


def _block_row(b, g, xa, xb, y0, y1, zt, part):
    """Seats between xa and xb in one row: blocks about 0.6 m long of blue-grey stone, a seat slab on each reaching
    3 cm over the row in front."""
    if not b.detail:
        b.box(t(xa), t(y0), 0, t(xb - xa), t(y1 - y0), t(zt), "stone", stage=0.1, tint=0.5)
        return
    m = max(1, round((xb - xa) / 0.6))
    for j in range(m):
        s0 = xa + (xb - xa) * j / m + (0.003 if j else 0.0)
        s1 = xa + (xb - xa) * (j + 1) / m - (0.003 if j < m - 1 else 0.0)
        b.box(t(s0), t(y0), 0, t(s1 - s0), t(y1 - y0), t(zt - 0.05), "stone_cool", stage=0.1, tint=g.uniform(0.4, 0.6))
        b.cbox(t(s0), t(y0), t(zt - 0.05), t(s1 - s0), t(y1 - y0 + 0.03), t(0.05), t(0.006), part, stage=0.14,
               tint=g.uniform(0.45, 0.7))


def seats(b, rng):
    """The seats north of the track: five rows against a back wall of ashlar with a coping, the front row of marble
    (seats of honour), two aisles of half steps, the judges' stand of marble in the middle in place of the two front
    rows with four thrones on it, an end wall at each end, its top stepping down with the rows."""
    g = random.Random(b.name.replace("_lod1", "") + " seats")
    det = b.detail
    x0, x1 = SEATS
    for i in range(ROWS):
        y0, y1, zt = _row(i)
        b.solid("seat row", t(x0), t(y0), 0, t(x1), t(y1), t(zt), block="seats")
        cuts = [x0]
        for a in AISLES:
            cuts += [a - AISLE_W / 2, a + AISLE_W / 2]
        if i < 2:
            cuts += [STAND[0], STAND[1]]
        cuts = sorted(cuts) + [x1]
        for k in range(0, len(cuts), 2):
            xa, xb = cuts[k], cuts[k + 1]
            if i < 2 and xa >= STAND[0] - 1e-6 and xb <= STAND[1] + 1e-6:
                continue
            _block_row(b, g, xa, xb, y0, y1, zt, "marble" if i == 0 else "stone")
        for a in AISLES:  # two half steps a row
            ym = (y0 + y1) / 2
            b.box(t(a - AISLE_W / 2), t(ym), 0, t(AISLE_W), t(y1 - ym), t(zt - RISER / 2), "stone", stage=0.12, tint=0.62)
            b.box(t(a - AISLE_W / 2), t(y0), 0, t(AISLE_W), t(ym - y0), t(zt), "stone", stage=0.12, tint=0.62)
    # The judges' stand: a marble block over the two front rows, four thrones with backs on it.
    sy0, sy1 = _row(1)[0], _row(0)[1]
    b.solid("judges' stand", t(STAND[0]), t(sy0), 0, t(STAND[1]), t(sy1), t(STAND_TOP), block="seats")
    b.cbox(t(STAND[0]), t(sy0), 0, t(STAND[1] - STAND[0]), t(sy1 - sy0), t(STAND_TOP), t(0.015), "marble", stage=0.15, tint=0.6)
    for k in range(4):
        cx = STAND[0] + 0.45 + (STAND[1] - STAND[0] - 0.9) * k / 3
        cy = sy1 - 0.45
        b.solid("throne", t(cx - 0.27), t(cy - 0.25), t(STAND_TOP), t(cx + 0.27), t(cy + 0.25), t(STAND_TOP + 0.95), block="seats")
        b.cbox(t(cx - 0.26), t(cy - 0.22), t(STAND_TOP), t(0.52), t(0.46), t(0.42), t(0.012), "marble", stage=0.16, tint=0.65)
        b.cbox(t(cx - 0.27), t(cy - 0.25), t(STAND_TOP + 0.42), t(0.54), t(0.12), t(0.53), t(0.012), "marble", stage=0.17, tint=0.6)
        if det:
            for s in (-1, 1):  # its arms
                b.cbox(t(cx + s * 0.22 - 0.04), t(cy - 0.13), t(STAND_TOP + 0.42), t(0.08), t(0.33), t(0.2), t(0.01), "marble",
                       stage=0.17, tint=0.66)
    # The back wall, in courses of ashlar, a coping on it.
    wy0, wy1, top = BACK
    b.solid("seat back wall", t(x0 - 0.2), t(wy0), 0, t(x1 + 0.2), t(wy1), t(top + 0.05), block="seats")
    if det:
        z, row = 0.0, 0
        while z < top - 0.01:
            z1 = min(z + 0.31, top)
            step = 0.62
            xs = [x0 - 0.2] + [x0 - 0.2 + step * (k + 0.5 * (row % 2)) for k in range(1, 40)
                              if x0 - 0.2 + step * (k + 0.5 * (row % 2)) < x1 + 0.2 - 0.1] + [x1 + 0.2]
            for xa, xb in zip(xs, xs[1:]):
                b.box(t(xa + 0.002), t(wy0), t(z), t(xb - xa - 0.004), t(wy1 - wy0), t(z1 - z - 0.004), "stone_cool", stage=0.1,
                      tint=g.uniform(0.4, 0.6))
            z, row = z1, row + 1
    else:
        b.box(t(x0 - 0.2), t(wy0), 0, t(x1 - x0 + 0.4), t(wy1 - wy0), t(top), "stone_cool", stage=0.1, tint=0.5)
    b.cbox(t(x0 - 0.22), t(wy0 - 0.02), t(top), t(x1 - x0 + 0.44), t(wy1 - wy0 + 0.04), t(0.05), t(0.01), "stone_cool",
           stage=0.16, tint=0.7)
    # The end walls: from the back wall to the channel, their top falling with the rows.
    for xa, xb in ((x0 - 0.2, x0), (x1, x1 + 0.2)):
        b.solid("seat end wall", t(xa), t(wy1), 0, t(xb), t(GUTTERS[0][0]), t(top), block="seats")
        b.hexa(_T([(xx, yy, (top if yy == wy1 else RISER + 0.08) if up else 0.0) for up in (False, True)
                   for yy in (wy1, GUTTERS[0][0]) for xx in (xa, xb)]), "stone_cool", stage=0.1, tint=0.55)


def gate(b, rng):
    """The way in from the south: two marble pillars on a stone step, a lintel over them with ΣΤΑΔΙΟΝ cut and
    painted in it; a path of slabs from the plot's edge through the gate to the track, a slab over the channel."""
    import bo_watch as WT
    xa, xb, y0, y1, h = GATE
    det = b.detail
    b.solid("gate step", t(xa - 0.1), t(y0 - 0.1), 0, t(xb + 0.1), t(y1 + 0.1), t(0.12), block="gate")
    b.cbox(t(xa - 0.1), t(y0 - 0.1), 0, t(xb - xa + 0.2), t(y1 - y0 + 0.2), t(0.12), t(0.015), "stone", stage=0.2, tint=0.5)
    for px in (xa, xb - 0.3):
        b.solid("gate pillar", t(px), t(y0), t(0.12), t(px + 0.3), t(y1), t(h), block="gate")
        b.cbox(t(px), t(y0), t(0.12), t(0.3), t(y1 - y0), t(h - 0.12), t(0.015), "marble", stage=0.3, tint=0.6)
        if det:  # a capital: a wider slab
            b.cbox(t(px - 0.03), t(y0 - 0.03), t(h - 0.1), t(0.36), t(y1 - y0 + 0.06), t(0.1), t(0.012), "marble", stage=0.32,
                   tint=0.68)
    b.solid("gate lintel", t(xa - 0.1), t(y0 - 0.03), t(h), t(xb + 0.1), t(y1 + 0.03), t(h + 0.34), block="gate")
    b.cbox(t(xa - 0.1), t(y0 - 0.03), t(h), t(xb - xa + 0.2), t(y1 - y0 + 0.06), t(0.3), t(0.015), "marble", stage=0.4, tint=0.62)
    b.cbox(t(xa - 0.13), t(y0 - 0.05), t(h + 0.3), t(xb - xa + 0.26), t(y1 - y0 + 0.1), t(0.05), t(0.01), "marble", stage=0.42,
           tint=0.7)
    if det:
        WT.inscription(b, xa, xb, y1 + 0.03, h + 0.24, ["ΣΤΑΔΙΟΝ"], height=0.13, stroke=0.009)
    # The path: slabs from the plot's south edge to the channel, a long slab over it.
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    k, y = 0, H - 0.02
    while y > GUTTERS[1][1] + 0.2:
        sw = g.uniform(0.36, 0.42)
        yy = max(GUTTERS[1][1] + 0.02, y - sw)
        if yy > y1 + 0.1 or y < y0 - 0.1:  # not where the gate's step lies
            for xx in (9.62, 10.02):
                b.solid("path %d" % k, t(xx), t(yy), 0, t(xx + 0.36), t(y), t(0.11), block="path")
                b.cbox(t(xx), t(yy), 0, t(0.36), t(y - yy), t(0.11), t(0.02), "stone", stage=0.1, tint=g.uniform(0.35, 0.65))
                k += 1
        y = yy - 0.02
    b.solid("channel slab", t(9.6), t(GUTTERS[1][0] - 0.02), t(0.12), t(10.4), t(GUTTERS[1][1] + 0.02), t(0.2), block="path")
    b.cbox(t(9.6), t(GUTTERS[1][0] - 0.02), t(0.12), t(0.8), t(GUTTERS[1][1] - GUTTERS[1][0] + 0.04), t(0.08), t(0.012), "stone",
           stage=0.25, tint=0.55)


def drop_angle(time):
    """The hysplex's bars (radians down from level) at `time`: shut until 2.5 s; let go, each falls about its pivot
    in 0.45 s (gravity: the angle grows with the time squared), checks at the post's foot and settles with a small
    swing; hanging until 5.5 s; the starter raises them again by 7.0 s, eased; shut to the loop's end."""
    tt = time % PERIOD
    full = math.pi / 2
    if tt < 2.5:
        return 0.0
    if tt < 2.95:
        f = (tt - 2.5) / 0.45
        return full * f * f
    if tt < 5.5:
        s = tt - 2.95
        return full - math.radians(7) * math.exp(-3.0 * s) * abs(math.sin(6.0 * s))
    if tt < 7.0:
        f = (tt - 5.5) / 1.5
        return full * (1 - f * f * (3 - 2 * f))
    return 0.0


def hysplex(b, rng):
    """The starting gate on the east sill: six posts at the lanes' edges, socketed in the sill, a bar across each
    lane pivoted on a bronze pin in the post on its north, a cord from each bar's pin along the posts' tops to the
    starter at the south end. The bars are the work loop's groups 1-5."""
    det = b.detail
    py = [TRACK[1] + LANE * k for k in range(LANES + 1)]
    for k, y in enumerate(py):
        ya, yb = max(TRACK[1], y - 0.035), min(TRACK[3], y + 0.035)
        b.solid("hysplex post %d" % k, t(POST_X[0]), t(ya), 0, t(POST_X[1]), t(yb), t(1.02))
        b.box(t(POST_X[0]), t(ya), t(SILL_TOP - 0.02), t(POST_X[1] - POST_X[0]), t(yb - ya), t(1.02 - SILL_TOP + 0.02), "wood",
              stage=0.6, tint=0.5)
        if det:  # a bronze cap
            b.cbox(t(POST_X[0] - 0.005), t(ya - 0.005), t(1.0), t(POST_X[1] - POST_X[0] + 0.01), t(yb - ya + 0.01), t(0.03),
                   t(0.004), "bronze", stage=0.62, tint=0.5)
    if det:  # the cord over the posts' tops to the starter's peg south of the track
        b.prop("hysplex cord", t(POST_X[0]), t(TRACK[1]), t(1.032), t(POST_X[1]), t(GUTTERS[1][1] + 0.4), t(1.052))
        b.tube_path(_T([(sum(POST_X) / 2, y, 1.04) for y in py] + [(sum(POST_X) / 2, GUTTERS[1][1] + 0.35, 1.04)]), t(0.006),
                    "rope", sides=4, stage=0.7)
    b.solid("starter's peg", t(18.28), t(GUTTERS[1][1] + 0.3), 0, t(18.4), t(GUTTERS[1][1] + 0.42), t(1.03))
    b.box(t(18.30), t(GUTTERS[1][1] + 0.32), 0, t(0.08), t(0.08), t(1.03), "wood", stage=0.6, tint=0.45)
    for k in range(LANES):  # the bars
        y0, y1 = py[k] + 0.035, py[k + 1] - 0.045
        b.loop = k + 1 if det else None
        b.box(t(ARM_X[0]), t(y0), t(ARM_Z - 0.025), t(ARM_X[1] - ARM_X[0]), t(y1 - y0), t(0.05), "wood", stage=0.65, tint=0.55)
        if det:
            b.log((t(ARM_X[0] + 0.01), t(y0 + 0.025), t(ARM_Z)), (t(POST_X[0] + 0.03), t(y0 + 0.025), t(ARM_Z)), t(0.01), sides=6,
                  stage=0.66, tint=0.5)
        b.loop = None
    b.loop_allow = tuple("hysplex post %d" % k for k in range(LANES + 1))


@makes("plant")
def court(b, rng):
    """Cypresses in the lawn's two south corners, laurels in pots either side of the gate, clipped box shrubs
    along the lawn."""
    import bo_palace as P
    P.cypress(b, rng, 0.85, 9.05, z=0.02, h=3.0)
    P.cypress(b, rng, 19.15, 9.05, z=0.02, h=2.8)
    D.potted_plant(b, GATE[0] - 0.55, GATE[3] - 0.1, scale=0.6, rng=rng, name="laurel west", bloom=None)
    D.potted_plant(b, GATE[1] + 0.55, GATE[3] - 0.1, scale=0.6, rng=rng, name="laurel east", bloom=None)
    import bo_garden as G  # clipped box shrubs along the lawn, clear of the stories' place (x 12.6-15.9): one ball each,
    # the same in both views (the far view of a myrtle or an oleander has fewer balls)
    for k, (x, y, size) in enumerate(((2.6, 8.7, 0.9), (4.7, 8.9, 0.7), (6.6, 8.6, 0.9), (17.0, 8.7, 0.9), (11.9, 9.3, 0.6))):
        name = "lawn shrub %d" % (k + 1)
        G.shrub(b, x, y, 0.0, size, "box", random.Random(b.name.replace("_lod1", "") + name), name=name)


def _apollo(b, rng, sx, sy):
    """An altar of Apollo with a lyre and a laurel wreath laid on it (the observatory's, ch. 41)."""
    import bo_growers as GR
    GR._altar(b, sx - 0.25, sy - 0.18)
    b.prop("lyre", t(sx - 0.2), t(sy - 0.1), t(0.78), t(sx + 0.2), t(sy + 0.08), t(1.2))
    for s in (-1, 1):  # its arms curving up from the sound box, the cross bar, the strings
        b.tube_path([(t(sx + s * 0.06), t(sy - 0.02), t(0.84)), (t(sx + s * 0.13), t(sy - 0.02), t(1.0)),
                     (t(sx + s * 0.1), t(sy - 0.02), t(1.16))], t(0.012), "bronze", sides=6, stage=0.95)
    b.lathe(t(sx), t(sy - 0.02), t(0.78), [(t(0.09), 0), (t(0.1), t(0.04)), (t(0.08), t(0.07)), (t(0.0), t(0.07))],
            "dark_wood", sides=10 if b.detail else 6, stage=0.95, tint=0.5)
    b.box(t(sx - 0.11), t(sy - 0.03), t(1.12), t(0.22), t(0.02), t(0.02), "dark_wood", stage=0.95)
    if b.detail:
        for k in range(5):
            b.box(t(sx - 0.045 + k * 0.022), t(sy - 0.022), t(0.85), t(0.003), t(0.003), t(0.28), "rope", stage=0.96)
    pts = [(t(sx + 0.12 * math.cos(2 * math.pi * i / 16)), t(sy + 0.1 + 0.06 * math.sin(2 * math.pi * i / 16)), t(0.8))
           for i in range(17)]
    b.tube_path(pts, t(0.02), "leaves", sides=6 if b.detail else 4, stage=0.97, caps=False)
    D.potted_plant(b, sx + 0.65, sy + 0.05, scale=0.55, rng=rng, name="altar laurel", bloom=None)


def _prizes(b, rng, sx, sy):
    """The prize table: a marble table on four legs, three olive wreaths and two palm fronds on it; two amphorae of
    oil beside it, a victor's prize."""
    tx0, ty0, tw, td, th = sx - 0.8, sy - 0.3, 1.6, 0.6, 0.8
    b.solid("prize table", t(tx0), t(ty0), 0, t(tx0 + tw), t(ty0 + td), t(th))
    for lx in (tx0 + 0.08, tx0 + tw - 0.16):
        for ly in (ty0 + 0.08, ty0 + td - 0.16):
            b.cbox(t(lx), t(ly), 0, t(0.08), t(0.08), t(th - 0.06), t(0.01), "marble", stage=0.9, tint=0.6)
    b.cbox(t(tx0), t(ty0), t(th - 0.06), t(tw), t(td), t(0.06), t(0.01), "marble", stage=0.9, tint=0.68)
    b.prop("wreaths", t(tx0 + 0.1), t(ty0 + 0.05), t(th), t(tx0 + tw - 0.1), t(ty0 + td - 0.05), t(th + 0.06))
    for k in range(3):
        cx = tx0 + 0.3 + 0.5 * k
        pts = [(t(cx + 0.13 * math.cos(2 * math.pi * i / 18)), t(sy + 0.1 * math.sin(2 * math.pi * i / 18)), t(th + 0.02))
               for i in range(19)]
        b.tube_path(pts, t(0.022), "olive_leaves", sides=6 if b.detail else 4, stage=0.96, caps=False)
    if b.detail:
        for k, cx in enumerate((tx0 + 0.55, tx0 + 1.05)):  # palm fronds between the wreaths
            for j in range(7):
                f = j / 6
                px, py = cx - 0.12 + 0.24 * f, sy - 0.06 + 0.02 * k
                b.strand((t(px), t(py), t(th + 0.004)), (t(px + 0.03), t(py + 0.12 - 0.04 * abs(f - 0.5)), t(th + 0.01)), t(0.02),
                         "leaves", stage=0.97, tint=0.3)
    D.amphora(b, sx + 1.15, sy - 0.05, scale=0.85, rng=rng, name="prize amphora 1")
    D.amphora(b, sx + 1.15, sy + 0.55, scale=0.8, rng=rng, name="prize amphora 2")


def _canopy(b, rng):
    """The judges' canopy: four posts on the stand's corners, a purple cloth over them sagging between them, a
    valance along its front and sides with a saffron fringe. The cloth is the stand's roof (STYL-BUDOWLI 3.4a)."""
    det = b.detail
    sy0, sy1 = _row(1)[0], _row(0)[1]
    xa, xb, ya, yb = STAND[0] + 0.08, STAND[1] - 0.08, sy0 + 0.08, sy1 - 0.08
    top = STAND_TOP + 2.05
    for px in (xa, xb):
        for py in (ya, yb):
            b.solid("canopy post", t(px - 0.045), t(py - 0.045), t(STAND_TOP), t(px + 0.045), t(py + 0.045), t(top + 0.035))
            b.log((t(px), t(py), t(STAND_TOP)), (t(px), t(py), t(top)), t(0.04), sides=8 if det else 5, stage=0.92, tint=0.45)
            if det:
                b.lathe(t(px), t(py), t(top), [(t(0.045), 0), (t(0.045), t(0.015)), (t(0.0), t(0.035))], "bronze", sides=8,
                        stage=0.93)
    sag = 0.12
    cx0, cx1, cy0, cy1 = xa - 0.06, xb + 0.06, ya - 0.06, yb + 0.06

    def z_at(u, v):
        return top + 0.05 - sag * math.sin(math.pi * u) * math.sin(math.pi * v)
    first, before = b.mark(), len(b.roofs)
    b.surface(lambda u, v: (t(cx0 + (cx1 - cx0) * u), t(cy0 + (cy1 - cy0) * v), t(z_at(u, v))), 14 if det else 4,
              6 if det else 2, "purple_cloth", stage=0.94, tint=0.5)
    # The valance: hanging from the cloth's front and side edges.
    for side in range(3):
        n = 18 if (det and side == 0) else (8 if det else 2)

        def val(u, v, side=side):
            if side == 0:
                x, y = cx0 + (cx1 - cx0) * u, cy1
            else:
                x, y = (cx0 if side == 1 else cx1), cy0 + (cy1 - cy0) * u
            return t(x), t(y), t(top + 0.05 - 0.22 * v - (0.02 * math.sin(u * 9) * v if det else 0.0))
        b.surface(val, n, 2 if det else 1, "purple_cloth", stage=0.94, tint=0.35)
    if det:
        for j in range(20):
            fx = cx0 + 0.02 + (cx1 - cx0 - 0.04) * j / 19
            b.strand((t(fx), t(cy1 + 0.005), t(top - 0.16)), (t(fx), t(cy1 + 0.01), t(top - 0.26)), t(0.012), "saffron_cloth",
                     stage=0.95, tint=0.5)
    b.roof_points("canopy", [(t(cx0 + (cx1 - cx0) * i / 14), t(cy0 + (cy1 - cy0) * j / 6), t(z_at(i / 14, j / 6) + 0.03))
                             for i in range(15) for j in range(7)])
    b.roof_span(first, before)


@makes("plant", "cloth")
@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """The altar or the prize table on the lawn east of the gate, or the judges' canopy over their stand."""
    if name == "apollo":
        _apollo(b, rng, 13.6, 8.1)
    elif name == "prizes":
        _prizes(b, rng, 13.6, 8.0)
    else:
        _canopy(b, rng)


def build(b, rng, story_name):
    b.wonk = 0.25  # the hand-made swell grows with the distance from the middle (bo_asset._wonk): 10 tiles long,
    # as the palace
    track(b, rng)
    channels(b, rng)
    seats(b, rng)
    gate(b, rng)
    hysplex(b, rng)
    court(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 60)
    b.scaffold(height=t(3.2))
    if not b.detail:
        return
    from mathutils import Matrix, Vector

    def pose(time):  # every bar about its pin, along x (a tile's south is Blender's -y: a bar along +y swings down
        # for a positive turn about x)
        a = drop_angle(time)
        out = {}
        for k in range(LANES):
            pivot = Vector((t(ARM_X[0]), -t(TRACK[1] + LANE * k + 0.035 + 0.025), t(ARM_Z)))
            out[k + 1] = Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation(-pivot)
        return out
    b.loop_anim = (PERIOD, pose)
