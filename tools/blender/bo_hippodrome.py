"""The hippodrome's stades (P:13-15; docs/gameplay/15-atlantyda.md, 18-domy-i-ekonomia-liczby.md; L-127;
docs/STYL-BUDOWLI.md ch. 66).

Mechanics unchanged (data/buildings.json `hippodrome`, data/building_stats.json: Atlantis, one per city, built of
4x4 pieces, the stades, that must close a loop; core/src/hippodrome.cpp; no workers, no risks): the handler brings
horses from the ranch, the race runs when enough horses stand on a long enough track. A crosswalk (P:14) turns a
row of four tiles across a straight stade into road. Pattern (S-008, eZeus, analysis only): the track drawn piece by
piece, straight and turning. Our own (common knowledge): the Greek hippodrome of Olympia (Pausanias 6.20), a track
of packed earth and sand round a long dividing bank, a turning post (kampter, nyssa) at each end where the chariots
wheeled, the spectators on banks and stone rows along the outside, a finish line before the judges; Atlantis's look
from ch. 6 (white marble, turquoise stone, orichalc, Plato's rings of land and water).

A stade is 8 x 8 m (x east, y south). The track of sand, 4.4 m wide (y 1.8-6.2 on a straight), between two low marble
walls with a turquoise coping; the outside (y 6.4-8 on a straight) carries three rows of blue-grey stone seats with a
marble front row against a back wall; the inside (y 0-1.6) is the infield: grass, box shrubs and a low marble kerb. A
corner turns the track a quarter about the plot's south-west corner (the track's middle at 4 m from it), the rows
outside on the arc, the turning post on the inside. The game turns each piece so that its rows face away from the
loop (boot.gd hippodrome_piece). A finish stade has a white line across the sand and the judges' post with the
three rings; a crosswalk stade carries a stone footbridge over the track in one tile column, the sand and the walls
whole beneath it.
"""
import math
import random

import bo_detail as D
from bo_asset import makes
from bo_detail import t
from bo_gymnasium import arc_solids, sector

S = 8.0  # the stade's side
TRACK = (1.8, 6.2)  # the sand on a straight (y), on a corner (radii about the corner)
SAND = 0.03
WALL_IN, WALL_OUT = (1.6, 1.8), (6.2, 6.4)  # the low walls (y on a straight, radii on a corner)
WALL_Z = 0.42
ROW_D, RISER, ROWS = 0.42, 0.22, 3  # the seats outside
BACK = (WALL_OUT[1] + ROWS * ROW_D, 7.95)  # the back wall (y or radii)
BACK_Z = 1.45
CORNER = (0.0, S)  # a corner turns about the plot's south-west corner
ARC = (-0.5 * math.pi, 0.0)  # from the west edge (north of the corner) to the south edge
POST_R = 0.85  # the turning post's distance from the corner
PIECES = ("straight", "corner", "finish") + tuple("crosswalk_%d" % k for k in range(4))
NOTES = {
    "straight": "prosty kawałek: piasek toru między niskimi marmurowymi murkami z turkusowym gzymsem, na zewnątrz trzy rzędy siedzisk z niebieskoszarego kamienia z marmurowym przednim rzędem pod murem tylnym, wewnątrz murawa z bukszpanem",
    "corner": "łuk toru o ćwierć obrotu: piasek i murki po łuku, rzędy siedzisk na zewnętrznym łuku, w środku słup nawrotu z marmuru z pierścieniami z orichalku",
    "finish": "prosty kawałek z metą: biała linia w poprzek piasku i słup sędziów z trzema pierścieniami Atlantydy po wewnętrznej stronie",
}
for _k in range(4):
    NOTES["crosswalk_%d" % _k] = ("prosty kawałek z kładką w %d. kolumnie kafli: kamienny mostek nad torem (2,15 m), schody z murawy i przez przerwę "
                                  "w siedziskach, balustrady z turkusową nakrywą i niebieskim pasem z meandrem; piasek i murki pod nim ciągłe" % (_k + 1))


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _cuts(lo, hi, gaps):
    """The pieces of lo-hi outside the gaps (each (a, b))."""
    out, x = [], lo
    for a, c in sorted(gaps):
        if c <= lo or a >= hi:
            continue
        if a > x:
            out.append((x, a))
        x = max(x, c)
    if x < hi:
        out.append((x, hi))
    return out


def _row(i):
    """The i-th row of seats from the track: its y (or radii) and its top."""
    r0 = WALL_OUT[1] + ROW_D * i
    return r0, r0 + ROW_D, WALL_Z + RISER * (i + 1)


# ---- a straight ---------------------------------------------------------------------------------------------------

def _straight_band(b, g, xa, xb, y0, y1, zt, part, seat, piece=0.6, stage=0.1, name="seats"):
    """Stone along the straight between xa and xb, y0-y1, up to zt: blue-grey blocks, each under a slab of `part`
    (a seat reaching 3 cm toward the track, or flush)."""
    b.solid(name, t(xa), t(y0), 0, t(xb), t(y1), t(zt), block="stands")
    if not b.detail:
        b.box(t(xa), t(y0), 0, t(xb - xa), t(y1 - y0), t(zt), "stone_cool", stage=stage, tint=0.5)
        return
    m = max(1, round((xb - xa) / piece))
    over = 0.03 if seat else 0.0
    for j in range(m):
        s0 = xa + (xb - xa) * j / m + (0.003 if j else 0.0)
        s1 = xa + (xb - xa) * (j + 1) / m - (0.003 if j < m - 1 else 0.0)
        b.box(t(s0), t(y0), 0, t(s1 - s0), t(y1 - y0), t(zt - 0.06), "stone_cool", stage=stage, tint=g.uniform(0.4, 0.6))
        b.cbox(t(s0), t(y0 - over), t(zt - 0.06), t(s1 - s0), t(y1 - y0 + over), t(0.06), t(0.006), part, stage=stage + 0.04,
               tint=g.uniform(0.45, 0.7))


def _wall_x(b, g, xa, xb, y0, y1, name):
    """A low marble wall along x with a turquoise coping, a painted band of sea blue on its track side."""
    b.solid(name, t(xa), t(y0), 0, t(xb), t(y1), t(WALL_Z), block="walls")
    if not b.detail:
        b.box(t(xa), t(y0), 0, t(xb - xa), t(y1 - y0), t(WALL_Z), "marble", stage=0.1, tint=0.55)
        return
    m = max(1, round((xb - xa) / 0.8))
    for j in range(m):
        s0 = xa + (xb - xa) * j / m + (0.003 if j else 0.0)
        s1 = xa + (xb - xa) * (j + 1) / m - (0.003 if j < m - 1 else 0.0)
        b.cbox(t(s0), t(y0), 0, t(s1 - s0), t(y1 - y0), t(WALL_Z - 0.06), t(0.008), "marble", stage=0.1, tint=g.uniform(0.5, 0.7))
        b.cbox(t(s0 - 0.002), t(y0 - 0.02), t(WALL_Z - 0.06), t(s1 - s0 + 0.004), t(y1 - y0 + 0.04), t(0.06), t(0.008), "teal_stone",
               stage=0.12, tint=g.uniform(0.45, 0.65))


def _sand_x(b, xa, xb):
    b.solid("track", t(xa), t(TRACK[0]), 0, t(xb), t(TRACK[1]), t(SAND), block="track")
    b.box(t(xa), t(TRACK[0]), 0, t(xb - xa), t(TRACK[1] - TRACK[0]), t(SAND), "sand", stage=0.05, tint=0.5)
    if b.detail:  # the wheels' ruts along the track: darker sand in three pairs of lines
        for y in (2.7, 3.0, 3.85, 4.15, 5.0, 5.3):
            b.box(t(xa), t(y - 0.04), t(SAND), t(xb - xa), t(0.08), t(0.004), "sand", stage=0.06, tint=0.25)


@makes("plant")
def _infield_x(b, rng, xa, xb, gaps=()):
    """The infield along a straight (y 0-1.6): grass and box shrubs."""
    for x0, x1 in _cuts(xa, xb, gaps):
        for x in (2.0, 6.0):
            if x0 + 0.6 <= x <= x1 - 0.6:
                import bo_garden as G
                G.shrub(b, x, 0.8, 0.0, 0.7, "box", random.Random(b.name.replace("_lod1", "") + " box %.1f" % x), name="box %.1f" % x)


def straight(b, rng, gaps=(), whole=False):
    """A straight stade along x: sand, the two low walls, the rows outside (south), the infield (north); `gaps` are
    x ranges left free across the rows and the infield (a crosswalk's stairs); `whole` keeps the sand and the walls
    unbroken under them (the footbridge)."""
    g = random.Random(b.name.replace("_lod1", "") + " straight")
    for xa, xb in ([(0.0, S)] if whole else _cuts(0.0, S, gaps)):
        _sand_x(b, xa, xb)
        _wall_x(b, g, xa, xb, WALL_IN[0], WALL_IN[1], "inner wall")
        _wall_x(b, g, xa, xb, WALL_OUT[0], WALL_OUT[1], "outer wall")
    for xa, xb in _cuts(0.0, S, gaps):
        for i in range(ROWS):
            y0, y1, zt = _row(i)
            _straight_band(b, g, xa, xb, y0, y1, zt, "marble" if i == 0 else "stone_cool", True, name="row %d" % i)
        _straight_band(b, g, xa, xb, BACK[0], BACK[1], BACK_Z, "marble", False, piece=0.8, stage=0.12, name="back wall")
    _infield_x(b, rng, 0.0, S, gaps)
    for xa, xb in _cuts(0.0, S, gaps):  # the band stops short of the piers at a gap (R-022)
        _outside_x(b, xa + (PIER_OUT + 0.05 if xa > 0.0 else 0.0), xb - (PIER_OUT + 0.05 if xb < S else 0.0))


BAND = (0.82, 1.2)  # the painted band on the back wall's outside


def _outside_x(b, xa, xb):
    """The back wall's outside (south, to the street and mostly to the camera): a band of sea blue with a white
    meander, and pennants on bronze poles along its top, sky blue and saffron by turns."""
    if b.detail:
        b.box(t(xa + 0.02), t(BACK[1]), t(BAND[0]), t(xb - xa - 0.04), t(0.012), t(BAND[1] - BAND[0]), "blue_paint", stage=0.3)
        D.meander(b, xa + 0.06, BACK[1] + 0.012, xb - xa - 0.12, BAND[0] + 0.09, along_x=True, outward=1, unit=0.1, part="white_paint",
                  stage=0.32)
    for k in range(int(xb - xa) // 2):
        _pennant(b, xa + 1.0 + 2.0 * k, BACK[1] - 0.15, k)


@makes("cloth")
def _pennant(b, x, y, k, d=(1.0, 0.0)):
    """A pennant on a bronze pole standing on the back wall, its cloth along d (a unit vector), cut to a point."""
    top, L = BACK_Z + 1.3, 0.55
    ex, ey = x + d[0] * (L + 0.05), y + d[1] * (L + 0.05)
    b.prop("pennant %.1f %.1f" % (x, y), t(min(x, ex) - 0.05), t(min(y, ey) - 0.05), t(BACK_Z), t(max(x, ex) + 0.05), t(max(y, ey) + 0.05),
           t(top + 0.06))
    b.lathe(t(x), t(y), t(BACK_Z), [(t(0.018), 0), (t(0.014), t(1.3)), (t(0.03), t(1.33)), (t(0.0), t(1.36))], "bronze",
            sides=6 if b.detail else 4, stage=0.6, tint=0.55)

    def cloth(u, v):
        dz = 0.17 * u  # it narrows to its point
        zz = top - 0.05 - (0.34 - dz) * v - dz * 0.5
        wave = 0.03 * math.sin(math.pi * 2 * u) * u if b.detail else 0.0
        s_ = 0.02 + L * u
        return t(x + d[0] * s_ - d[1] * wave), t(y + d[1] * s_ + d[0] * wave), t(zz)
    b.surface(cloth, 6 if b.detail else 2, 3 if b.detail else 1, "sky_cloth" if k % 2 == 0 else "saffron_cloth", stage=0.62, tint=0.5)


# ---- a corner -----------------------------------------------------------------------------------------------------

def _ring(b, g, r0, r1, zt, part, under="stone_cool", piece=0.6, stage=0.1, name="ring", seat=False, slab=0.06, block="stands"):
    """A quarter ring about the corner (ARC), r0-r1, up to zt: blocks of `under` under slabs of `part`."""
    a0, a1 = ARC
    arc_solids(b, name, CORNER, r0, r1, a0, a1, 0.0, zt, max(2, round((a1 - a0) * r1 / 1.2)), block=block)
    rm = (r0 + r1) / 2
    if not b.detail:
        sector(b, CORNER, r0, r1, a0, a1, 0.0, zt, zt, under, stage=stage, tint=0.5, segs=max(2, math.ceil((a1 - a0) * r1 / 0.35)))
        return
    m = max(1, round((a1 - a0) * rm / piece))
    for j in range(m):
        s0, s1 = a0 + (a1 - a0) * j / m, a0 + (a1 - a0) * (j + 1) / m
        gap = 0.003 / rm
        s0, s1 = s0 + (gap if j else 0.0), s1 - (gap if j < m - 1 else 0.0)
        segs = max(2, math.ceil((s1 - s0) * r1 / 0.15))
        sector(b, CORNER, r0, r1, s0, s1, 0.0, zt - slab, zt - slab, under, stage=stage, tint=g.uniform(0.4, 0.6), segs=segs)
        sector(b, CORNER, r0 - (0.03 if seat else 0.0), r1, s0, s1, zt - slab, zt, zt, part, stage=stage + 0.04,
               tint=g.uniform(0.45, 0.7), segs=segs)


def corner(b, rng):
    """A quarter turn about the plot's south-west corner: sand and walls on the arc, the rows outside, the turning
    post inside, a cypress in the far corner."""
    g = random.Random(b.name.replace("_lod1", "") + " corner")
    a0, a1 = ARC
    arc_solids(b, "track", CORNER, TRACK[0], TRACK[1], a0, a1, 0.0, SAND, 6, block="track")
    sector(b, CORNER, TRACK[0], TRACK[1], a0, a1, 0.0, SAND, SAND, "sand", stage=0.05, tint=0.5, segs=24 if b.detail else 8)
    if b.detail:
        for r in (2.7, 3.0, 3.85, 4.15, 5.0, 5.3):
            sector(b, CORNER, 8.0 - r - 0.04, 8.0 - r + 0.04, a0, a1, SAND, SAND + 0.004, SAND + 0.004, "sand", stage=0.06, tint=0.25, segs=24)
    _ring(b, g, WALL_IN[0], WALL_IN[1], WALL_Z, "teal_stone", under="marble", piece=0.8, name="inner wall", slab=0.06, block="walls")
    _ring(b, g, WALL_OUT[0], WALL_OUT[1], WALL_Z, "teal_stone", under="marble", piece=0.8, name="outer wall", slab=0.06, block="walls")
    for i in range(ROWS):
        r0, r1, zt = _row(i)
        _ring(b, g, r0, r1, zt, "marble" if i == 0 else "stone_cool", name="row %d" % i, seat=True)
    _ring(b, g, BACK[0], BACK[1], BACK_Z, "marble", piece=0.8, stage=0.12, name="back wall")
    if b.detail:  # the blue band on the back wall's outside, without the meander on the curve
        sector(b, CORNER, BACK[1], BACK[1] + 0.012, a0 + 0.004, a1 - 0.004, BAND[0], BAND[1], BAND[1], "blue_paint", stage=0.3, segs=24)
        for r_ in (BAND[0] + 0.05, BAND[1] - 0.07):  # two white lines along it
            sector(b, CORNER, BACK[1] + 0.012, BACK[1] + 0.02, a0 + 0.004, a1 - 0.004, r_, r_ + 0.02, r_ + 0.02, "white_paint", stage=0.32, segs=24)
    for k in range(4):
        a = a0 + (a1 - a0) * (k + 0.5) / 4
        rr = BACK[1] - 0.15
        _pennant(b, CORNER[0] + rr * math.cos(a), CORNER[1] + rr * math.sin(a), k, d=(-math.sin(a), math.cos(a)))
    turning_post(b, rng)
    _cypress(b, rng)


@makes("plant")
def _cypress(b, rng):
    """A cypress in the plot's far corner, outside the rows."""
    import bo_palace as P
    P.cypress(b, rng, 6.9, 1.1, z=0.02, h=2.8)  # its stem from the ground (it starts 2 cm under z)


def turning_post(b, rng):
    """The turning post at the inside of the turn (Olympia's nyssa): on a round marble step a slim marble column
    with three orichalc rings round it near the top and an orichalc ball on a turquoise cap."""
    a = 0.5 * (ARC[0] + ARC[1])
    x, y = CORNER[0] + POST_R * math.cos(a), CORNER[1] + POST_R * math.sin(a)
    sd = 20 if b.detail else 8
    b.solid("post step", t(x - 0.4), t(y - 0.4), 0, t(x + 0.4), t(y + 0.4), t(0.2))
    b.lathe(t(x), t(y), 0, [(t(0.4), 0), (t(0.4), t(0.2)), (t(0.0), t(0.2))], "marble", sides=sd, stage=0.3, tint=0.55)
    b.prop("turning post", t(x - 0.2), t(y - 0.2), t(0.2), t(x + 0.2), t(y + 0.2), t(2.45))
    b.lathe(t(x), t(y), t(0.2), [(t(0.17), 0), (t(0.14), t(0.12)), (t(0.12), t(0.2)), (t(0.1), t(1.95)), (t(0.15), t(2.0)),
                                  (t(0.15), t(2.1)), (t(0.0), t(2.1))], "marble", sides=sd, stage=0.6, tint=0.62)
    for k, z in enumerate((1.55, 1.7, 1.85)):  # the three rings of Atlantis
        ring = [(x + 0.112 * math.cos(2 * math.pi * i / 16), y + 0.112 * math.sin(2 * math.pi * i / 16), 0.2 + z) for i in range(17)]
        b.tube_path(_T(ring), t(0.022), "orichalc", sides=6 if b.detail else 4, stage=0.7, tint=0.6 + 0.05 * k, caps=False)
    b.lathe(t(x), t(y), t(2.3), [(t(0.06), 0), (t(0.08), t(0.04)), (t(0.0), t(0.05))], "teal_stone", sides=sd, stage=0.7, tint=0.55)
    b.lathe(t(x), t(y), t(2.34), [(t(0.0), 0), (t(0.05), t(0.01)), (t(0.07), t(0.05)), (t(0.05), t(0.1)), (t(0.0), t(0.11))],
            "orichalc", sides=sd, stage=0.75, tint=0.7)


# ---- the finish and the crosswalk ---------------------------------------------------------------------------------

def finish(b, rng):
    """A straight with the finish: a white line across the sand at x 4 and the judges' post in the infield."""
    straight(b, rng)
    b.box(t(3.9), t(TRACK[0]), t(SAND + 0.004), t(0.2), t(TRACK[1] - TRACK[0]), t(0.004), "white_paint", stage=0.08)  # over the ruts
    x, y = 4.0, 0.8
    sd = 20 if b.detail else 8
    b.solid("judges' post step", t(x - 0.45), t(y - 0.45), 0, t(x + 0.45), t(y + 0.45), t(0.25))
    b.cbox(t(x - 0.45), t(y - 0.45), 0, t(0.9), t(0.9), t(0.25), t(0.01), "marble", stage=0.3, tint=0.55)
    b.prop("judges' post", t(x - 0.6), t(y - 0.2), t(0.25), t(x + 0.6), t(y + 0.2), t(2.95))
    b.box(t(x - 0.15), t(y - 0.15), t(0.25), t(0.3), t(0.3), t(2.0), "marble", stage=0.6, tint=0.62)
    b.cbox(t(x - 0.2), t(y - 0.2), t(2.25), t(0.4), t(0.4), t(0.12), t(0.01), "teal_stone", stage=0.62, tint=0.55)
    # On the cap the three rings of Atlantis standing upright facing the track (south): a disc of turquoise stone,
    # two orichalc rings about an orichalc boss.
    import bo_inventors as IW
    cz = 2.37 + 0.33
    IW._y_disc(b, x, y - 0.03, y + 0.03, cz, 0.3, "teal_stone", 24 if b.detail else 10, 0.7, tint=0.55)
    if b.detail:
        for r in (0.24, 0.15):
            ring = [(x + r * math.cos(2 * math.pi * i / 24), y + 0.035, cz + r * math.sin(2 * math.pi * i / 24)) for i in range(25)]
            b.tube_path(_T(ring), t(0.018), "orichalc", sides=5, stage=0.72, tint=0.65, caps=False)
        IW._y_disc(b, x, y + 0.03, y + 0.05, cz, 0.06, "orichalc", 12, 0.74, tint=0.7)


# The crosswalk: a footbridge over the stade (the owner 2026-12-04: "a deck over the hippodrome, the track under it
# untouched and unbroken"). Stairs up from the infield, a deck over both walls and the sand, stairs down through a
# gap in the rows; the sand, the walls and the infield run on beneath it.
BRIDGE_W = 1.5  # its width (x), about the tile's middle
DECK_Z = 2.15  # the deck's top: 1.97 m clear over the sand
DECK_T = 0.18
STAIR = 1.43  # each flight's run (y), from the plot's edge
N_STEP = 11  # risers up to the deck's underside; the deck's edge is the last step
PARAPET = 0.9
NEWEL = 1.45  # the posts at the north stairs' feet, over the sloping parapet's start
PIER_OUT = 0.17  # the back wall's piers at the south stairs' feet reach this far over its end (R-022)


def deck_z(y):
    """The walking height (m) at y (m) across the crosswalk: up the stairs, along the deck, down the stairs; the game's
    walkers follow it (boot.gd crosswalk_deck)."""
    run = min(y - 0.02, S - 0.02 - y)
    return DECK_Z if run >= STAIR else max(0.0, DECK_Z * run / STAIR)


def _flight(b, g, xa, xb, south):
    """A flight of N_STEP stone steps, each a block from the ground up to its tread: from the plot's north edge up
    southward (the infield), or from the south edge up northward (through the rows)."""
    tread = STAIR / N_STEP
    riser = (DECK_Z - DECK_T) / N_STEP
    for i in range(N_STEP):  # i = 0 the lowest
        ya = (S - 0.02 - (i + 1) * tread) if south else (0.02 + i * tread)
        z1 = (i + 1) * riser
        b.solid("stairs", t(xa), t(ya), 0, t(xb), t(ya + tread), t(z1), block="bridge")
        if not b.detail:
            b.box(t(xa), t(ya), 0, t(xb - xa), t(tread), t(z1), "stone_cool", stage=0.2, tint=0.5)
            continue
        b.box(t(xa + 0.01), t(ya), 0, t(xb - xa - 0.02), t(tread), t(z1 - 0.06), "mortar", stage=0.2, tint=0.4)
        b.cbox(t(xa + 0.005), t(ya + 0.002), t(z1 - 0.06), t(xb - xa - 0.01), t(tread - 0.004), t(0.06), t(0.006),
               "marble", stage=0.22, tint=g.uniform(0.5, 0.72))


def _side(b, g, x0, x1, ya, yb, za, zb, h, name):
    """A parapet from ya to yb, its top from za + h to zb + h, on the ground under the stairs (za = 0 at the foot)
    or on the deck: marble with a turquoise coping."""
    lo_a, lo_b = (0.0, 0.0) if za < DECK_Z or zb < DECK_Z else (DECK_Z, DECK_Z)
    n = max(1, round((yb - ya) / 0.4))
    for i in range(n):
        y0, y1 = ya + (yb - ya) * i / n, ya + (yb - ya) * (i + 1) / n
        z0, z1 = za + (zb - za) * i / n, za + (zb - za) * (i + 1) / n
        b.solid(name, t(x0), t(y0), t(lo_a), t(x1), t(y1), t(max(z0, z1) + h), block="bridge")
    if not b.detail:
        _hexa(b, x0, x1, ya, yb, lo_a, za + h, lo_b, zb + h, "marble", 0.3, 0.6)
        return
    _hexa(b, x0, x1, ya, yb, lo_a, za + h - 0.06, lo_b, zb + h - 0.06, "marble", 0.3, g.uniform(0.55, 0.7))
    _hexa(b, x0 - 0.02, x1 + 0.02, ya, yb, za + h - 0.06, za + h, zb + h - 0.06, zb + h, "teal_stone", 0.32, g.uniform(0.45, 0.6))


def _hexa(b, x0, x1, y0, y1, z00, z01, z10, z11, part, stage, tint):
    """A block from x0 to x1 and y0 to y1 (m): its bottom at z00 (y0) and z10 (y1), its top at z01 (y0) and z11 (y1)."""
    c = []
    for zb in ((z00, z10), (z01, z11)):
        for y, z in ((y0, zb[0]), (y1, zb[1])):
            for x in (x0, x1):
                c.append((t(x), t(y), t(z)))
    b.hexa(c, part, stage=stage, tint=tint)


def crosswalk(b, rng, k):
    """A straight with a footbridge over it in the k-th tile column (x 2k-2k+2): the sand, the walls and the infield
    whole beneath it, the rows broken for its southern stairs."""
    cx = 2.0 * k + 1.0
    xa, xb = cx - BRIDGE_W / 2, cx + BRIDGE_W / 2
    straight(b, rng, gaps=((xa - 0.05, xb + 0.05),), whole=True)
    g = random.Random(b.name.replace("_lod1", "") + " crosswalk")
    p = 0.12  # the parapets' thickness
    for south in (False, True):
        _flight(b, g, xa + p, xb - p, south)
    y0, y1 = STAIR + 0.02 - STAIR / N_STEP, S - STAIR - 0.02 + STAIR / N_STEP  # the deck lies on the top steps
    b.solid("deck", t(xa), t(y0), t(DECK_Z - DECK_T), t(xb), t(y1), t(DECK_Z), block="bridge")
    if b.detail:
        yy = y0
        while yy < y1 - 0.01:
            d = min(0.5, y1 - yy)
            b.cbox(t(xa), t(yy + 0.002), t(DECK_Z - DECK_T), t(xb - xa), t(d - 0.004), t(DECK_T), t(0.008),
                   "teal_stone" if int(round((yy - y0) / 0.5)) % 3 == 1 else "marble", stage=0.25, tint=g.uniform(0.45, 0.7))
            yy += 0.5
    else:
        b.box(t(xa), t(y0), t(DECK_Z - DECK_T), t(xb - xa), t(y1 - y0), t(DECK_T), "marble", stage=0.25, tint=0.55)
    nw = 0.24  # the newel post at each stair's foot, the sloping parapet from it
    zn = DECK_Z * (nw - 0.02) / STAIR
    for x0 in (xa, xb - p):  # the parapets: up the north stairs, along the deck, down the south stairs
        _side(b, g, x0, x0 + p, nw, y0, zn, DECK_Z, PARAPET, "parapet")
        _side(b, g, x0, x0 + p, y0, y1, DECK_Z, DECK_Z, PARAPET, "parapet")
        _side(b, g, x0, x0 + p, y1, BACK[0] - 0.02, DECK_Z, deck_z(BACK[0] - 0.02), PARAPET, "parapet")  # into the pier
        ya = 0.02  # the newel at the north stairs' foot (the infield)
        b.solid("newel", t(x0 - 0.02), t(ya), 0, t(x0 + p + 0.02), t(ya + nw - 0.02), t(NEWEL), block="bridge")
        b.cbox(t(x0 - 0.02), t(ya), 0, t(p + 0.04), t(nw - 0.02), t(NEWEL - 0.06), t(0.01), "marble", stage=0.3, tint=0.62)
        b.cbox(t(x0 - 0.04), t(ya), t(NEWEL - 0.06), t(p + 0.08), t(nw - 0.02), t(0.06), t(0.01), "teal_stone", stage=0.32,
               tint=0.55)
        # R-022: at the south stairs' foot the back wall ends; a marble pier closes it and the stairs' parapet, a
        # turquoise cornice and an orichalc pine cone on top.
        px = x0 - PIER_OUT if x0 < cx else x0
        D.wall_end(b, px, BACK[0] - 0.02, p + PIER_OUT, S - 0.02 - BACK[0], 0.0, BACK_Z + 0.3, finial="pine",
                   name="back wall pier %d" % (x0 > cx), part="marble", stage=0.3, tint=0.6, cap="teal_stone", metal="orichalc")
    if b.detail:  # the parapets' outsides over the track: a band of sea blue with a white meander
        for x, out in ((xa, -1), (xb, 1)):
            bx = x - 0.012 if out < 0 else x
            b.box(t(bx), t(y0 + 0.3), t(DECK_Z + 0.2), t(0.012), t(y1 - y0 - 0.6), t(0.38), "blue_paint", stage=0.34)
            D.meander(b, x if out < 0 else x + 0.012, y0 + 0.36, y1 - y0 - 0.72, DECK_Z + 0.31, along_x=False, outward=out,
                      unit=0.1, part="white_paint", stage=0.36)
    sd = 16 if b.detail else 6
    for px in (xa + p / 2, xb - p / 2):  # orichalc balls on the newels and on the deck's parapets
        for py, z in ((0.13, NEWEL), (S / 2 - 1.2, DECK_Z + PARAPET), (S / 2 + 1.2, DECK_Z + PARAPET)):
            b.prop("finial", t(px - 0.08), t(py - 0.08), t(z), t(px + 0.08), t(py + 0.08), t(z + 0.16))
            b.lathe(t(px), t(py), t(z), [(t(0.03), 0), (t(0.05), t(0.03)), (t(0.075), t(0.08)), (t(0.05), t(0.14)), (t(0.0), t(0.16))],
                    "orichalc", sides=sd, stage=0.7, tint=0.65)


def build(b, rng, piece):
    b.wonk = 0.25  # long rows across the plot: a quarter of the hand-made swell (the stadium's)
    if piece == "straight":
        straight(b, rng)
    elif piece == "corner":
        corner(b, rng)
    elif piece == "finish":
        finish(b, rng)
    else:
        crosswalk(b, rng, int(piece.rsplit("_", 1)[1]))
    D.grass(b, rng, 30)
    b.scaffold(height=t(3.2 if piece.startswith("crosswalk") else 2.2))
