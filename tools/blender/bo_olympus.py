"""The Atlantean monuments of Olympus (P:26-28; docs/gameplay/12-estetyka.md "Piramidy"; data/building_stats.json,
data/pyramids.json, data/monuments.json `altar_of_olympus`, `temple_of_olympus`, `pyramid_of_the_pantheon`;
docs/STYL-BUDOWLI.md ch. 82-84): the great monuments to all the gods, the altar and the temple 8 x 8 tiles each, the
tomb of all the gods 11 x 9, built like the other monuments by artisans from
marble and orichalc (the temple also from wood; data/pyramids.json).

Mechanics unchanged (core sanctuary.cpp, L-128): the game shows the share of the loads built in as the model's
building phase (boot.gd `sanctuary_build`), the tiers first, then what stands on them. The tiers follow the levels
of data/monuments.json `marble_by_level`: the altar three (l1, l2, l3 and the altar), the temple two (l1, l2 and the
temple).
Pattern (S-008, eZeus, analysis only; STYL-BUDOWLI ch. 8): the Atlantean monuments as stepped platforms of light
stone with a monument on top. Our own (common knowledge, public-domain antiquities as patterns, no shapes taken):
the great altars of the Greek sanctuaries, long and broad on their wide flights of steps, the fire on them never
let out, and the altar of the twelve gods; the peripteral temple, its cella ringed by columns on every side under
a pitched roof with its pediment gilt. The tiers, their stairs, scallops and topiary are the shrines' (bo_shrine.py,
ch. 79), so the family stays one: the altar low and wide, the temple tall.
"""
import math
import random

import bo_atlantis_ae as A
import bo_detail as D
import bo_monuments as MO
import bo_observatory as OB
import bo_palace as P
import bo_pyramid as PY
import bo_sanctuary as SA
import bo_sculpt as K
import bo_sculptor as SC
import bo_shrine as SH
from bo_asset import makes
from bo_detail import t

PAVE = SH.PAVE
W = 16.0  # 8 x 8 tiles


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _tiers(b, key, rects, hs, stairs, shells):
    """The stepped platform: the shrines' tiers (three stones, orichalc edges, waves) one on another, a flight of
    steps on the south axis from each to the next (`stairs` their x spans), scallops on their corners. Returns the
    tiers' tops."""
    g = random.Random(key)
    zs = []
    z = PAVE
    for k, (rect, h) in enumerate(zip(rects, hs)):
        top = h if k == 0 else z + h
        SH.tier(b, g, rect, z, top, "tier %d" % (k + 1), stage=0.05 + 0.05 * k, stair=stairs[k])
        z = top
        zs.append(z)
    SA._stair(b, g, stairs[0][0], stairs[0][1], rects[0][3], W - 0.35, PAVE, zs[0], "stairs 1")
    for k in range(1, len(rects)):
        SA._stair(b, g, stairs[k][0], stairs[k][1], rects[k][3], rects[k - 1][3] - 0.3, zs[k - 1], zs[k], "stairs %d" % (k + 1))
    for k, R in enumerate(shells):
        SH.corner_shells(b, rects[k], zs[k], R=R)
    return zs


# --- the altar of Olympus -----------------------------------------------------------------------------------------

AL_RECTS = ((0.5, 0.5, 15.5, 13.9), (1.7, 1.4, 14.3, 12.2), (3.0, 2.3, 13.0, 10.6))
AL_HS = (1.0, 0.9, 0.8)
AL_STAIRS = ((5.0, 11.0), (5.6, 10.4), (6.2, 9.8))  # wide flights: the altar reads broad
AL_ALTAR = (5.6, 5.0, 10.4, 6.4)  # x0, y0, x1, y1 of its body
AL_ALTAR_H = 1.1
AL_GOD_H = 1.5
AL_DIE = (0.3, 0.6)  # the gods' pedestals: half width, height
# The twelve gods round the altar: four along the north, three down each side, two by the head of the steps.
AL_GODS = (("hera", 5.0, 3.2), ("zeus", 7.0, 3.2), ("poseidon", 9.0, 3.2), ("demeter", 11.0, 3.2),
           ("athena", 3.9, 4.9), ("apollo", 3.9, 6.6), ("artemis", 3.9, 8.3),
           ("ares", 12.1, 4.9), ("aphrodite", 12.1, 6.6), ("hephaestus", 12.1, 8.3),
           ("hermes", 4.9, 9.7), ("dionysus", 11.1, 9.7))
# How each stands (bo_sculptor.figure): robed, the right arm raised, holding a spear.
AL_POSE = {"hera": (True, True, False), "demeter": (True, False, False), "athena": (True, True, True),
           "apollo": (False, False, False), "artemis": (True, True, False), "ares": (False, True, True),
           "aphrodite": (True, False, False), "hephaestus": (False, True, False), "hermes": (False, False, False),
           "dionysus": (True, True, False)}


def olympian(b, god, x, y, z, h):
    """One of the twelve gods in gilt bronze facing south on his pedestal: Zeus with the thunderbolt raised,
    Poseidon with his trident (bo_shrine.god), Athena and Ares with their spears, the others robed or bare, an arm
    raised or down. A solid of its own vertices."""
    if god == "poseidon":
        SH.god(b, x, y, z, h, part="gilt_bronze", tint=0.55, trident=0.8)  # its own solid
        return
    s = h / 1.7
    m = b.mark()
    if god == "zeus":
        SC.figure(b, x, y, z, h, part="gilt_bronze", robed=False, raised=True, spear=False, tint=0.55)
        K.blob(b, (x, y + 0.13 * s, z + 1.52 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),  # the beard
               lambda u, v, w: 1.0 / math.sqrt((u / (0.075 * s)) ** 2 + (v / (0.05 * s)) ** 2 + (w / (0.11 * s)) ** 2), "gilt_bronze",
               rings=5 if b.detail else 3, segs=7 if b.detail else 4, stage=0.92, tint=0.5)
        SA._bolt(b, (x + 0.33 * s, y, z + 1.86 * s), (0.0, 0.0, 1.0), (1.0, 0.0, 0.0), 0.7, part="orichalc")
    else:
        robed, raised, spear = AL_POSE[god]
        SC.figure(b, x, y, z, h, part="gilt_bronze", robed=robed, raised=raised, spear=spear, tint=0.5 + 0.04 * (len(god) % 3))
    b.solid_since("god " + god, m)


@makes("fire")
def eternal_fire(b, rng, x0, y0, x1, y1, top):
    """The fire that is never let out along the altar's top: a long heap of glowing coals and ash, tongues of flame
    rising off it all along (the game keeps the altar working, boot.gd ALWAYS_WORKING, so it always burns)."""
    cx, cy = (x0 + x1) / 2, (y0 + y1) / 2
    hl, hw = (x1 - x0) / 2 - 0.45, (y1 - y0) / 2 - 0.18
    b.prop("altar fire", t(cx - hl - 0.05), t(cy - hw - 0.05), t(top), t(cx + hl + 0.05), t(cy + hw + 0.05), t(top + 1.0))
    ratio = hw / hl
    b.lathe(t(cx), t(cy), t(top), [(t(hl), 0), (t(0.8 * hl), t(0.1)), (t(0.4 * hl), t(0.2)), (t(0.0), t(0.24))], "embers",
            sides=28 if b.detail else 8, stage=0.95, tint=0.6,
            shape=lambda a: 1.0 / math.sqrt(math.cos(a) ** 2 + (math.sin(a) / ratio) ** 2))
    SA._fire(b, cx, cy, top + 0.14, hl - 0.25, 0.6 * hw, (0.45, 0.9), 14, "olympus altar")


def altar_body(b, rng, z):
    """The long altar on its two marble steps: the sanctuaries' altar (bo_sanctuary.altar, a marble foot, a body of
    blue-grey stone, a marble top with rolled ends) drawn out to 4.8 m, a band of white waves along its south and
    east faces, the eternal fire on its top. Returns its top."""
    x0, y0, x1, y1 = AL_ALTAR
    g = random.Random("olympus altar steps")
    zb = PY._crepis(b, g, AL_ALTAR, z, 2)
    with SA._level(PAVE=zb, ALTAR=AL_ALTAR, ALTAR_H=AL_ALTAR_H):
        SA.altar(b, rng, offering=eternal_fire, ivy=False)
    wz = zb + 0.42
    SH._waves(b, x0 + 0.15, x1 - 0.15, y1 + 0.003, wz, 0.2, 9 if b.detail else 0, True, 1)
    SH._waves(b, y0 + 0.15, y1 - 0.15, x1 + 0.003, wz, 0.2, 3 if b.detail else 0, False, 1)
    return zb + AL_ALTAR_H


def build_altar(b, rng):
    """The altar of Olympus (8 x 8 tiles, 16 x 16 m; three levels): three low wide tiers (1.0, 0.9 and 0.8 m) with wide
    flights of steps up the south face; on the top the long altar on two marble steps with the eternal fire along
    it, round it the twelve gods of Olympus in gilt bronze on turquoise pedestals; gilt tripods either side of the
    top flight, bronze fire bowls either side of the middle one; scallops on every tier's corners, topiary."""
    b.wonk = 0.25
    SH.ground(b, rng, W)
    zs = _tiers(b, "olympus altar", AL_RECTS, AL_HS, AL_STAIRS, (0.36, 0.38, 0.4))
    z3 = zs[-1]
    top = altar_body(b, rng, z3)
    for god, x, y in AL_GODS:
        zt = MO.die(b, x, y, z3, AL_DIE[0], AL_DIE[1], meander=False, body="teal_stone")
        olympian(b, god, x, y, zt, AL_GOD_H)
    yt = (AL_RECTS[2][3] + AL_RECTS[1][3]) / 2  # the tripods on the middle tier by the top flight
    for k, x in enumerate((AL_STAIRS[2][0] - 1.0, AL_STAIRS[2][1] + 1.0)):
        m = b.mark()
        P.tripod(b, x, yt, zs[1])
        b.solid_since("tripod %d" % (k + 1), m)
    yb = (AL_RECTS[1][3] + AL_RECTS[0][3]) / 2
    for x in (AL_STAIRS[1][0] - 0.8, AL_STAIRS[1][1] + 0.8):
        PY.brazier(b, x, yb, zs[0], h=1.1, r=0.28)
    SH.topiary_pots(b, rng, ((3.6, 15.0), (12.4, 15.0)), h=1.5, r=0.38)
    SH.topiary_pots(b, rng, ((2.8, 13.05), (13.2, 13.05)), z=zs[0], h=1.4, r=0.35)
    b.scaffold(height=t(top + 1.2), area=(t(AL_ALTAR[0] - 0.5), t(AL_ALTAR[1] - 0.5), t(AL_ALTAR[2] + 0.5), t(AL_ALTAR[3] + 0.5)),
               base=t(z3))
    D.grass(b, rng, n=50)


# --- the temple of Olympus ----------------------------------------------------------------------------------------

TE_RECTS = ((0.5, 0.4, 15.5, 13.6), (1.8, 0.8, 14.2, 11.7))
TE_HS = (1.7, 1.6)
TE_STAIRS = ((6.0, 10.0), (6.4, 9.6))
TE_STYL = (4.8, 2.0, 11.2, 10.4)  # the stylobate: x0, y0, x1, y1
TE_CREPIS = (3, 0.22, 0.3)  # steps, rise, out
TE_COLS = (6, 8, 0.45, 0.25, 4.4)  # across, along, inset from the stylobate's edge, radius, height
TE_CELLA = (6.0, 3.4, 10.0, 9.0)
TE_ENT = 0.9  # the entablature's height
TE_RISE = 1.5
OVERHANG = P.OVERHANG  # pediment_field and _raking read the palace's eaves
TE_DOOR = (1.5, 2.8)
TE_NIKAI = ((4.6, 12.65), (11.4, 12.65))  # on the lower tier, either side of the upper flight
TE_TRIPODS = ((2.95, 10.4), (13.05, 10.4))  # on the upper tier, either side of the temple's front


def _door(b, cx, y, z, dw, dh):
    """The cella's door on its south face (y): a marble frame, two leaves of cedar (the temple's wood) studded with
    orichalc in rows, an orichalc scallop over the lintel."""
    R = 0.28 * dw
    b.prop("temple door", t(cx - dw / 2 - 0.16), t(y + 0.004), t(z), t(cx + dw / 2 + 0.16), t(y + 0.12), t(z + dh + 0.2 + R * 1.1))
    for sx in (-1, 1):  # the jambs
        b.cbox(t(cx + sx * (dw / 2 + 0.07) - 0.07), t(y + 0.005), t(z), t(0.14), t(0.07), t(dh), t(0.01), "marble", stage=0.6, tint=0.68)
    b.cbox(t(cx - dw / 2 - 0.15), t(y + 0.005), t(z + dh), t(dw + 0.3), t(0.08), t(0.16), t(0.01), "marble", stage=0.6, tint=0.7)
    for sx in (-1, 1):  # the leaves
        x0 = cx if sx > 0 else cx - dw / 2
        b.box(t(x0 + 0.004), t(y + 0.005), t(z), t(dw / 2 - 0.008), t(0.07), t(dh), "dark_wood", stage=0.965, tint=0.42)
        if b.detail:  # the studs, five rows of three
            for i in range(3):
                for j in range(5):
                    sx0 = x0 + dw / 2 * (i + 0.5) / 3 - 0.025
                    sz = z + dh * (j + 0.6) / 5.4
                    b.cbox(t(sx0), t(y + 0.073), t(sz), t(0.05), t(0.022), t(0.05), t(0.008), "orichalc", stage=0.965, tint=0.66)
    A.scallop(b, (cx, y + 0.03, z + dh + 0.17), R, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), part="orichalc", tint=0.6,
              amax=70, stage=0.965)


def _gilt_field(b, cx, w, z_wall, rise, y_face, inset=0.3):
    """The pediment's field set a hair before the gable's face, gilt, following its bowed edges `inset` under them
    (as bo_palace.pediment_field draws its blue one)."""
    span, rr, curve = P.roof_shape(w, rise)
    z_cov = z_wall + D.ROOF_BED
    z_b = z_wall + 0.1
    half = w / 2 - inset * 0.9
    pts = []
    for k in range(17):
        xo = -half + 2 * half * k / 16
        z_e = P._gable_z(span, rr, curve, z_cov, abs(xo)) - inset
        pts.append((cx + xo, max(z_b + 0.02, z_e)))
    P.fan(b, [(px, y_face + 0.012, pz) for px, pz in [(cx, z_b + 0.001)] + [(cx - half, z_b)] + pts + [(cx + half, z_b)]],
          "gilt_bronze", stage=0.88, tint=0.62)
    return z_b


@D.finishing
def olympus_relief(b, cx, y, zb):
    """On the gilt field in orichalc: the thunderbolt of the king of the gods across its middle, an eagle either side
    of it with its wings raised."""
    b.prop("pediment thunderbolt", t(cx - 0.95), t(y), t(zb + 0.3), t(cx + 0.95), t(y + 0.16), t(zb + 1.05))
    SA._bolt(b, (cx, y + 0.08, zb + 0.68), (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), 1.8, part="orichalc", tint=0.6)
    if b.detail:
        for e in (-1, 1):
            b.prop("pediment eagle %d" % (e + 2), t(min(cx + 0.95 * e, cx + 1.85 * e)), t(y), t(zb + 0.04),
                   t(max(cx + 0.95 * e, cx + 1.85 * e)), t(y + 0.2), t(zb + 0.5))
            SA._eagle(b, cx + 1.4 * e, y + 0.06, zb + 0.06, 0.42, part="orichalc", tint=0.6)


def peripteros(b, rng, z):
    """The temple on the upper tier: three marble steps, the cella of marble ashlar (its lowest course black) with
    its cedar door south, a ring of Atlantean columns round it (six across, eight along), the entablature with the
    band of waves and the orichalc edge, the roof of turquoise tiles with its gable south, the gilt pediment with
    the thunderbolt and eagles in orichalc, gilt palmettes on its apexes and corners. Returns the ridge's top."""
    g = random.Random("olympus temple")
    x0, y0, x1, y1 = TE_STYL
    steps, rise, out = TE_CREPIS
    zs = z
    for k in range(steps):  # the crepis, each step `out` wider than the one over it
        e = out * (steps - 1 - k)
        b.solid("crepis %d" % (k + 1), t(x0 - e), t(y0 - e), t(z), t(x1 + e), t(y1 + e), t(z + (k + 1) * rise), block="temple")
        zz = z + k * rise
        if b.detail:
            b.cbox(t(x0 - e), t(y0 - e), t(zz), t(x1 - x0 + 2 * e), t(y1 - y0 + 2 * e), t(rise), t(0.012), "marble", stage=0.3 + 0.01 * k,
                   tint=g.uniform(0.55, 0.68))
        else:
            b.box(t(x0 - e), t(y0 - e), t(zz), t(x1 - x0 + 2 * e), t(y1 - y0 + 2 * e), t(rise), "marble", stage=0.3, tint=0.62)
    zs = z + steps * rise
    na, nl, ins, cr, ch = TE_COLS
    zw = zs + ch
    cx0, cy0, cx1, cy1 = TE_CELLA
    PY._ashlar(b, g, TE_CELLA, zs, zw, "cella", 0.36)
    for i in range(na):  # the ring of columns: the front and back rows, then the sides between them
        x = x0 + ins + (x1 - x0 - 2 * ins) * i / (na - 1)
        for y in (y0 + ins, y1 - ins):
            OB.column(b, x, y, zs, ch, cr, rng)
    for j in range(1, nl - 1):
        y = y0 + ins + (y1 - y0 - 2 * ins) * j / (nl - 1)
        for x in (x0 + ins, x1 - ins):
            OB.column(b, x, y, zs, ch, cr, rng)
    _door(b, (cx0 + cx1) / 2, cy1, zs, *TE_DOOR)
    zr = PY._frieze(b, TE_STYL, zw, TE_ENT, stage=0.55)
    # the cornice's 8 cm projection as a solid: the orichalc edges on its faces rest on it (the tomb's lie under its roof)
    b.solid("cornice", t(x0 - 0.08), t(y0 - 0.08), t(zw + 0.8 * TE_ENT), t(x1 + 0.08), t(y1 + 0.08), t(zr), block="temple")
    w, d = x1 - x0, y1 - y0
    ridge = D.tiled_roof(b, x0, y0, w, d, zr, TE_RISE, rng, along_x=False, overhang=OVERHANG, antefix=True, tiles="roof_turquoise",
                         gable="marble", stage=(0.66, 0.94))
    cx = (x0 + x1) / 2
    b.solid("tympanum", t(cx - 0.6), t(y1 - 0.2), t(zr), t(cx + 0.6), t(y1), t(zr + 1.1), block="pediment")
    if b.detail:
        zb = _gilt_field(b, cx, w, zr, TE_RISE, y1)
        P._raking(b, cx, w, zr, TE_RISE, y1)
    else:
        zb = zr + 0.1
    olympus_relief(b, cx, y1 + 0.012, zb)
    top = ridge(y1 + OVERHANG)
    P.gilt_palmette(b, (cx, y1 + OVERHANG + 0.02, top - 0.02), 1.0)
    P.gilt_palmette(b, (cx, y0 - OVERHANG - 0.02, ridge(y0 - OVERHANG) - 0.02), 0.7, side=-1)
    for cxp in (x0 - OVERHANG + 0.12, x1 + OVERHANG - 0.12):
        P.gilt_palmette(b, (cxp, y1 + OVERHANG + 0.02, zr + D.ROOF_BED + 0.02), 0.42)
    return top + 1.0


def build_temple(b, rng):
    """The temple of Olympus (8 x 8 tiles, 16 x 16 m; two levels): two high tiers (1.7 and 1.6 m) with their steps up
    the south face; on the upper one the peripteral temple: three marble steps, the cella with its cedar door, 24
    Atlantean columns round it, the entablature with the band of waves, the turquoise roof with its gilt pediment;
    gilt winged Victories on Atlantean columns either side of the upper flight, gilt tripods either side of the
    temple's front; scallops on the tiers' corners, topiary."""
    b.wonk = 0.2
    SH.ground(b, rng, W)
    zs = _tiers(b, "olympus temple", TE_RECTS, TE_HS, TE_STAIRS, (0.36, 0.4))
    top = peripteros(b, rng, zs[-1])
    for k, (x, y) in enumerate(TE_NIKAI):
        zd = MO.die(b, x, y, zs[0], 0.34, 0.5, meander=False, body="teal_stone")
        OB.column(b, x, y, zd, 1.6, 0.2, random.Random("olympus victory column %d" % k))
        m = b.mark()
        SA._nike(b, x, y, zd + 1.6, 1.4)
        b.solid_since("victory %d" % (k + 1), m)
    for k, (x, y) in enumerate(TE_TRIPODS):
        zd = MO.die(b, x, y, zs[1], 0.46, 0.4, meander=False, body="teal_stone")
        m = b.mark()
        P.tripod(b, x, y, zd)
        b.solid_since("tripod %d" % (k + 1), m)
    SH.topiary_pots(b, rng, ((4.0, 14.9), (12.0, 14.9)), h=1.5, r=0.38)
    SH.topiary_pots(b, rng, ((2.4, 12.8), (13.6, 12.8)), z=zs[0], h=1.5, r=0.38)
    x0, y0, x1, y1 = TE_STYL
    b.scaffold(height=t(top + 0.3), area=(t(x0 - 0.9), t(y0 - 0.9), t(x1 + 0.9), t(y1 + 0.9)), base=t(zs[-1]))
    D.grass(b, rng, n=50)


# --- the tomb of all the gods (pyramid of the pantheon) -------------------------------------------------------------

PA_W, PA_D = 22.0, 18.0  # 11 x 9 tiles
PA_RECTS = ((0.5, 0.4, 21.5, 15.6), (3.0, 1.4, 19.0, 11.4))
PA_HS = (1.3, 1.3)
PA_STAIR = (9.4, 12.6)
PA_TOMB = (11.0, 2.4, 9.0, 6.4)  # cx, its north face, width, depth (with the porch)
PA_GOD_H = 1.8
# The fourteen gods (data/pyramids.json: 14 sculptures), each his sanctuary's colossus on a turquoise pedestal: the
# king and queen either side of the tomb's porch on the upper tier, six along the lower tier's front either side of
# the steps, three down each of its sides.
PA_GODS = (("zeus", 7.6, 10.1, 1), ("hera", 14.4, 10.1, 1),
           ("poseidon", 7.2, 14.2, 0), ("athena", 4.6, 14.2, 0), ("apollo", 2.0, 14.2, 0),
           ("hades", 14.8, 14.2, 0), ("demeter", 17.4, 14.2, 0), ("artemis", 20.0, 14.2, 0),
           ("ares", 1.75, 10.6, 0), ("hephaestus", 1.75, 7.0, 0), ("atlas", 1.75, 3.4, 0),
           ("aphrodite", 20.25, 10.6, 0), ("hermes", 20.25, 7.0, 0), ("dionysus", 20.25, 3.4, 0))


def build_pantheon(b, rng):
    """The tomb of all the gods (11 x 9 tiles, 22 x 18 m; two levels): two tiers (1.3 m each) with one flight up the
    south face; on the upper the broad tomb house of the stepped tombs (bo_pyramid.tomb) with a porch of two
    columns, the orichalc door, the frieze of waves, the stepped turquoise roof and the orichalc flame; round it the
    fourteen gods, each the colossus of his sanctuary scaled to 1.8 m (bo_shrine.statue), on turquoise pedestals:
    Zeus and Hera by the porch, twelve on the lower tier's front and sides; scallops, topiary."""
    b.wonk = 0.2
    g = random.Random("olympus pantheon")
    import bo_garden as G
    G.irregular_paving(b, 0.0, 0.0, PA_W, PA_D, PAVE, rng, parts=A.PARTS)
    zs = []
    z = PAVE
    for k, (rect, h) in enumerate(zip(PA_RECTS, PA_HS)):
        top = h if k == 0 else z + h
        SH.tier(b, g, rect, z, top, "tier %d" % (k + 1), stage=0.05 + 0.05 * k, stair=PA_STAIR)
        z = top
        zs.append(z)
    SA._stair(b, g, PA_STAIR[0], PA_STAIR[1], PA_RECTS[0][3], PA_D - 0.35, PAVE, zs[0], "stairs 1")
    SA._stair(b, g, PA_STAIR[0], PA_STAIR[1], PA_RECTS[1][3], PA_RECTS[0][3] - 0.3, zs[0], zs[1], "stairs 2")
    for k, R in enumerate((0.4, 0.42)):
        SH.corner_shells(b, PA_RECTS[k], zs[k], R=R)
    cx, yn, w, d = PA_TOMB
    top = PY.tomb(b, random.Random("olympus pantheon tomb"), rng, cx, yn, w, d, zs[1], 2, 3.6, 0.6, 3.0, 10, 1.4, porch=1.6,
                  col_r=0.22)
    for god, x, y, k in PA_GODS:
        zt = MO.die(b, x, y, zs[k], 0.32, 0.6, meander=False, body="teal_stone")
        SH.statue(b, random.Random("pantheon god " + god), god, x, y, zt, PA_GOD_H, 0.85, None)
    SH.topiary_pots(b, rng, ((2.0, 16.9), (20.0, 16.9)), h=1.5, r=0.38)
    b.scaffold(height=t(top + 0.5), area=(t(cx - w / 2 - 0.6), t(yn - 0.6), t(cx + w / 2 + 0.6), t(yn + d + 0.6)), base=t(zs[1]))
    D.grass(b, rng, n=70)


BUILD = {"altar_of_olympus": build_altar, "temple_of_olympus": build_temple, "pyramid_of_the_pantheon": build_pantheon}
