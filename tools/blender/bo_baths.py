"""The baths (Baths; data/buildings.json `baths`, docs/STYL-BUDOWLI.md ch. 68).

Mechanics unchanged (data/building_stats.json): an Atlantean ornament of the aesthetics tab, 4x4 tiles, no road, no
workers, no risk of fire or of falling down, a good neighbour (appeal +15, -1 a tile within 6). Pattern (S-004:
appeal and size only; S-008, eZeus, analysis only: one image of an aesthetic building, no overlay). Our own
(common knowledge, no shapes taken): the Greek round bath halls (tholoi of the balaneia at Olympia and Gela, the
hot room under a dome), the Roman thermae (a cold pool open to the sky, the labrum, a basin on a stem in the hot
room, the furnace (praefurnium) fed from outside), the strigil, the oil flask and the sponge of the bathers.
Atlantis (ch. 6): water by the building, a dome of turquoise tiles, orichalc on the door, the lantern and the
spouts, shells and waves.

The baths (8 x 8 m, x east, y south, the camera from the south-east), paved all over with irregular slabs: at the
back a round hall of blue-grey ashlar on a round step under a dome of turquoise tiles with a lantern, its door of
orichalc to the south; west of it the furnace of brick with its fire and a chimney, firewood before it. In front
the pool open to the sky: a basin of blue-grey stone under a marble coping, rings of Atlantis painted on its
floor under the water, fed by an orichalc shell spout on a marble post at its north-west corner. The story in the
south-east corner; potted cypresses at the back corners, laurels and flowers by the door.
"""
import math
import random

import bo_detail as D
import bo_laboratory as LA
import bo_observatory as OB
import bo_palace as P
from bo_asset import makes
from bo_detail import t

PAVE = 0.12  # the paving's top (12 cm: thinner stone would grow to 14 cm, R-019)
RC = (4.1, 3.0)  # the round hall's middle
PODIUM = ((2.75, PAVE + 0.15), (2.55, PAVE + 0.3), (2.35, PAVE + 0.45))  # the round steps: radius, top (the observatory's)
BASE = PODIUM[-1][1]  # the colonnade's floor
COLS_R, COLS_N, COL_R = 2.12, 10, 0.12  # the ring of columns (none on the door's line: one every 36 degrees from the east)
COL_TOP = BASE + 2.45
ARCH = (1.9, 2.33, COL_TOP, COL_TOP + 0.22)  # the architrave ring: r0, r1, z0, z1
DRUM_R, DRUM_T, DRUM_TOP = 1.5, 0.3, 4.95  # the hall's drum rises over the ring roof as an upper storey
DOOR_W, DOOR_H = 0.9, 2.0
EAVE = (2.59, ARCH[3] + 0.07)  # the ring roof's eaves (radius, height): from the architrave up to the drum
RING_TOP = (DRUM_R + 0.26, EAVE[1] + 0.55)  # its upper edge, short of the drum
WINDOWS_Z = (RING_TOP[1] + DRUM_TOP - 0.45) / 2  # the round windows of the upper storey
CAP = (DRUM_R + 0.27, DRUM_TOP + 0.1)  # the conical roof over the drum: its eaves
CROWN = (0.45, DRUM_TOP + 1.05)  # its top edge round the lantern
LANTERN_R, LANTERN_H = 0.3, 0.5
FURNACE = (0.15, 2.1, 1.3, 3.7)  # x0, y0, x1, y1: against the podium's west side, its mouth to the south
FURNACE_H = 1.15
FLUE = (2.78, 3.22, 1.55)  # the flue from its east cheek into the podium: y0, y1, its east end (x)
BOILER = (0.82, 2.95)  # the bronze boiler on its slab
PIPE_END = (2.62, 2.62, PAVE + FURNACE_H + 0.3)  # the boiler's pipe into the hall's wall (between two columns)
CHIMNEY = (0.42, 2.38)  # the chimney at its north-west corner
CHIMNEY_TOP = PAVE + FURNACE_H + 1.25
SMOKE_PUFFS, PERIOD = 6, 6.0  # pale wood smoke over the chimney (owner 2026-12-05: "ma iść dym, jaśniejszy")
POOL = (0.7, 5.9, 4.9, 7.8)  # x0, y0, x1, y1
POOL_H, POOL_WALL = 0.5, 0.16  # the rim's height over the paving, the walls' thickness
WATER_Z = PAVE + POOL_H - 0.07
SPOUT = (1.25, 5.6)  # the shell spout's post, by the pool's north rim
STORY = (6.45, 6.65)  # the story's middle (x 5.3-7.8, y 5.6-7.85)
STORIES = {"labrum": "labrum: wielka marmurowa misa na żłobkowanej nóżce, woda bije z guza z orichalku na środku i opada w misę",
           "shell": "muszla: wielka muszla z orichalku stojąca na marmurowym cokole, u jej nasady delfin z brązu, z którego pyska woda spływa do półokrągłego basenu",
           "towels": "kąpiący się: ręczniki na sznurze między dwoma słupkami, marmurowa ława ze złożonymi ręcznikami, kosz gąbek, flaszka oliwy i strigile"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _ring_solids(b, name, cx, cy, r0, r1, z0, z1, n=16, block="main"):
    """A ring as n boxes round its arcs."""
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        xs = [r * math.cos(a) for r in (r0, r1) for a in (a0, a1, (a0 + a1) / 2)]
        ys = [r * math.sin(a) for r in (r0, r1) for a in (a0, a1, (a0 + a1) / 2)]
        b.solid(name, t(cx + min(xs)), t(cy + min(ys)), t(z0), t(cx + max(xs)), t(cy + max(ys)), t(z1), block=block)


def _disc_solids(b, name, cx, cy, r, z0, z1, block="main", n=16):
    h = r * 0.7
    b.solid(name, t(cx - h), t(cy - h), t(z0), t(cx + h), t(cy + h), t(z1), block=block)
    _ring_solids(b, name, cx, cy, h * 0.95, r, z0, z1, n=n, block=block)


def _sector(b, cx, cy, r0, r1, a0, a1, z0, z1, part, stage, tint, segs=2):
    saved = OB.C
    OB.C = (cx, cy)
    try:
        OB.sector(b, r0, r1, a0, a1, z0, z1, part, stage=stage, tint=tint, segs=segs)
    finally:
        OB.C = saved


def _in_pool(x, y, pad=0.0):
    x0, y0, x1, y1 = POOL
    return x0 - pad <= x <= x1 + pad and y0 - pad <= y <= y1 + pad


def paving(b, rng):
    """Irregular slabs over the whole plot (bo_garden.irregular_paving), none under the podium, the pool and the
    furnace."""
    import bo_garden as G
    fx0, fy0, fx1, fy1 = FURNACE

    def skip(x, y):
        return (math.hypot(x - RC[0], y - RC[1]) < PODIUM[0][0] - 0.2 or _in_pool(x, y, -0.2)
                or (fx0 + 0.2 < x < fx1 - 0.2 and fy0 + 0.2 < y < fy1 - 0.2))
    G.irregular_paving(b, 0.04, 0.04, 7.96, 7.96, PAVE, rng, skip=skip)


def podium(b, rng):
    """Three round steps of blue-grey stone on the paving, each a ring of slabs on a core (the observatory's podium,
    STYL-BUDOWLI ch. 41); the top paved in marble in two rings."""
    cx, cy = RC
    for k, (r, z1) in enumerate(PODIUM):
        _disc_solids(b, "podium", cx, cy, r, PAVE, z1, n=40)
        if not b.detail:
            b.lathe(t(cx), t(cy), t(PAVE), [(t(r), 0), (t(r), t(z1 - PAVE)), (t(0.0), t(z1 - PAVE))], "stone_cool", sides=24,
                    stage=0.05 + 0.02 * k, tint=0.5)
            continue
        z0 = PODIUM[k - 1][1] if k else PAVE
        b.lathe(t(cx), t(cy), t(PAVE), [(t(r - 0.2), 0), (t(r - 0.2), t(z1 - PAVE - 0.004)), (t(0.0), t(z1 - PAVE - 0.004))],
                "stone_cool", sides=48, stage=0.05 + 0.02 * k, tint=0.4)  # the core under the slabs
        n = int(2 * math.pi * r / 0.8)
        for i in range(n):
            a0, a1 = 2 * math.pi * (i + 0.5 * (k % 2)) / n, 2 * math.pi * (i + 1 + 0.5 * (k % 2)) / n
            gap = 0.006 / r
            _sector(b, cx, cy, r - 0.2, r, a0 + gap, a1 - gap, z0, z1, "stone_cool", 0.05 + 0.02 * k, rng.uniform(0.35, 0.65))
    if b.detail:  # the marble paving of the colonnade's floor, in two rings
        for k, (r0, r1) in enumerate(((DRUM_R - 0.05, 1.95), (1.95, PODIUM[-1][0] - 0.2))):
            n = int(2 * math.pi * r1 / 0.6)
            for i in range(n):
                a0, a1 = 2 * math.pi * (i + 0.5 * k) / n, 2 * math.pi * (i + 1 + 0.5 * k) / n
                gap = 0.005 / r1
                _sector(b, cx, cy, r0 + 0.005, r1 - 0.005, a0 + gap, a1 - gap, BASE - 0.004, BASE + 0.012, "marble", 0.12,
                        rng.uniform(0.45, 0.75))


def colonnade(b, rng):
    """Ten marble columns round the hall (OB.column: an orichalc ring at the neck), a ring architrave on them with a
    sea-blue band of white waves and a cornice, a ceiling of dark boards from it to the drum (the observatory)."""
    cx, cy = RC
    for k in range(COLS_N):
        a = 2 * math.pi * k / COLS_N  # the door's line (south, 90 degrees) between two of them
        OB.column(b, cx + COLS_R * math.cos(a), cy + COLS_R * math.sin(a), BASE, COL_TOP - BASE, COL_R, rng)
    r0, r1, z0, z1 = ARCH
    _ring_solids(b, "architrave", cx, cy, r0, r1, z0, z1)
    sides = 96 if b.detail else 24
    OB.band(b, t(cx), t(cy), t(z0), [(t(r0), 0), (t(r1), 0), (t(r1), t(z1 - z0)), (t(r0), t(z1 - z0)), (t(r0), 0)], "marble",
            sides=sides, stage=0.5, tint=0.6)
    if b.detail:
        OB.band(b, t(cx), t(cy), t(z0 + 0.05), [(t(r1 + 0.003), 0), (t(r1 + 0.003), t(0.11))], "blue_paint", sides=sides,
                stage=0.52, tint=0.55)
        _waves(b, r1, z0 + 0.06, 0.065, 64)
        OB.band(b, t(cx), t(cy), t(z1 - 0.05), [(t(r1), 0), (t(r1 + 0.06), t(0.025)), (t(r1 + 0.06), t(0.05)), (t(r1), t(0.05)),
                                                (t(r1), 0)], "marble", sides=sides, stage=0.54, tint=0.65)  # the cornice's lip
    disc = [(t(DRUM_R - 0.02), 0), (t(r0 + 0.02), 0), (t(r0 + 0.02), t(0.06)), (t(DRUM_R - 0.02), t(0.06)), (t(DRUM_R - 0.02), 0)]
    OB.band(b, t(cx), t(cy), t(z1 - 0.12), disc, "dark_wood", sides=sides, stage=0.55, tint=0.45)  # the ceiling
    _ring_solids(b, "ceiling", cx, cy, DRUM_R, r0, z1 - 0.12, z1 - 0.06)


def _waves(b, r, z, h, n):
    """White waves curling on a sea-blue band round the hall (radius r, the band's foot z, the crests h over it)."""
    cx, cy = RC
    for i in range(n):
        a = 2 * math.pi * i / n
        pts = []
        for j in range(9):
            f = j / 8
            ang = a + (2 * math.pi / n) * (0.1 + 0.7 * f)
            zz = z + h * math.sin(math.pi * min(1.0, f * 1.25))
            if f > 0.8:
                zz -= h * 0.5 * (f - 0.8) / 0.2
            rr = r + 0.008
            pts.append((t(cx + rr * math.cos(ang)), t(cy + rr * math.sin(ang)), t(zz)))
        b.tube_path(pts, t(0.007), "white_paint", sides=4, stage=0.63, caps=False)


def drum(b, rng):
    """The round hall: blue-grey ashlar course on course with the joints offset, a mortar core behind, from the
    colonnade's floor through the ring roof to an upper storey with round windows; the door to the south with
    marble jambs and lintel and two orichalc leaves with panels; a wreath over it; under the cap a band of painted
    waves and an orichalc coping."""
    cx, cy = RC
    _disc_solids(b, "round hall", cx, cy, DRUM_R, BASE, DRUM_TOP, n=48)
    r_out, r_in = DRUM_R, DRUM_R - DRUM_T
    door_half = (DOOR_W / 2) / r_out
    if not b.detail:
        b.lathe(t(cx), t(cy), t(BASE), [(t(r_out), 0), (t(r_out), t(DRUM_TOP - BASE)), (t(0.0), t(DRUM_TOP - BASE))], "stone_cool",
                sides=24, stage=0.3, tint=0.55)
    else:
        b.lathe(t(cx), t(cy), t(BASE), [(t(r_in + 0.03), 0), (t(r_in + 0.03), t(DRUM_TOP - BASE)), (t(0.0), t(DRUM_TOP - BASE))],
                "mortar", sides=48, stage=0.3, tint=0.45)
        courses = 16
        ch = (DRUM_TOP - BASE) / courses
        n = 18
        for k in range(courses):
            z0 = BASE + k * ch
            for i in range(n):
                a0 = 2 * math.pi * (i + 0.5 * (k % 2)) / n + math.pi / 2
                a1 = a0 + 2 * math.pi / n
                am = (a0 + a1) / 2
                da = math.atan2(math.sin(am - math.pi / 2), math.cos(am - math.pi / 2))
                if z0 < BASE + DOOR_H + 0.26 and abs(da) < door_half + math.pi / n:
                    continue  # the door's opening and its lintel
                half = r_out * math.sin((a1 - a0) / 2) - 0.005
                rm = r_out - DRUM_T / 2
                bx, by = cx + math.cos(am) * rm, cy + math.sin(am) * rm
                b.obox((t(bx), t(by), t(z0 + ch / 2)), (t(-math.sin(am) * half), t(math.cos(am) * half), 0),
                       (t(math.cos(am) * DRUM_T / 2), t(math.sin(am) * DRUM_T / 2), 0), (0, 0, t(ch / 2 - 0.004)),
                       "stone_cool", stage=0.2 + 0.4 * k / courses, tint=rng.uniform(0.4, 0.7))
        for k in range(8):  # the upper storey's round windows: an orichalc ring, dark behind
            a = 2 * math.pi * (k + 0.5) / 8
            p = (cx + (r_out + 0.004) * math.cos(a), cy + (r_out + 0.004) * math.sin(a), WINDOWS_Z)
            q = (cx + (r_out + 0.025) * math.cos(a), cy + (r_out + 0.025) * math.sin(a), WINDOWS_Z)
            b.tube_path(_T([p, q]), t(0.15), "orichalc", sides=16, stage=0.61, tint=0.55)
            q2 = (cx + (r_out + 0.029) * math.cos(a), cy + (r_out + 0.029) * math.sin(a), WINDOWS_Z)
            b.tube_path(_T([q, q2]), t(0.12), "dark_wood", sides=16, stage=0.61, tint=0.2)
    jw = 0.13
    for s in (-1, 1):  # the jambs
        b.box(t(cx + s * (DOOR_W / 2 + jw / 2) - jw / 2), t(cy + r_in - 0.02), t(BASE), t(jw), t(DRUM_T + 0.07), t(DOOR_H), "marble",
              stage=0.3, tint=0.7)
    b.box(t(cx - DOOR_W / 2 - jw), t(cy + r_in - 0.02), t(BASE + DOOR_H), t(DOOR_W + 2 * jw), t(DRUM_T + 0.07), t(0.24), "marble",
          stage=0.4, tint=0.7)  # the lintel
    for s in (-1, 1):  # the two orichalc leaves, set back in the wall
        b.box(t(cx + (s - 1) * DOOR_W / 4 + 0.006), t(cy + r_in + 0.1), t(BASE + 0.03), t(DOOR_W / 2 - 0.012), t(0.05),
              t(DOOR_H - 0.03), "orichalc", stage=0.85, tint=0.5)
        if b.detail:
            for zz, hh in ((0.3, 0.65), (1.1, 0.6), (1.78, 0.17)):
                b.box(t(cx + (s - 1) * DOOR_W / 4 + 0.07), t(cy + r_in + 0.15), t(BASE + zz), t(DOOR_W / 2 - 0.14), t(0.015), t(hh),
                      "orichalc", stage=0.86, tint=0.75)
            b.lathe(t(cx + s * 0.06), t(cy + r_in + 0.165), t(BASE + 0.98), [(t(0.026), 0), (t(0.026), t(0.02)), (t(0.0), t(0.02))],
                    "orichalc", sides=10, stage=0.87, tint=0.9)  # a knob
    b.box(t(cx - DOOR_W / 2), t(cy + r_in - 0.02), t(BASE), t(DOOR_W), t(DRUM_T + 0.07), t(0.03), "marble", stage=0.3)
    if b.detail:  # the wreath over the door, under the ceiling
        b.prop("door wreath", t(cx - 0.14), t(cy + r_out), t(BASE + DOOR_H + 0.26), t(cx + 0.14), t(cy + r_out + 0.12),
               t(BASE + DOOR_H + 0.52))
        D.wreath(b, D.Wall(cx - 1.0, cy + r_out + 0.06, 2.0, "x", BASE, DRUM_TOP - BASE, 0.1, outward=-1), 1.0,
                 DOOR_H + 0.39, radius=0.1, rng=rng)
    zb = DRUM_TOP - 0.4
    sides = 96 if b.detail else 24
    if b.detail:
        OB.band(b, t(cx), t(cy), t(zb), [(t(r_out + 0.003), 0), (t(r_out + 0.003), t(0.16))], "blue_paint", sides=sides, stage=0.62,
                tint=0.55)
        _waves(b, r_out, zb + 0.03, 0.09, 44)
    OB.band(b, t(cx), t(cy), t(DRUM_TOP - 0.08), [(t(r_out - 0.02), 0), (t(r_out + 0.06), 0), (t(r_out + 0.07), t(0.08)),
                                                  (t(r_out - 0.02), t(0.08)), (t(r_out - 0.02), 0)], "orichalc", sides=sides,
            stage=0.64, tint=0.6)


def roofs(b, rng):
    """The ring roof of turquoise tiles from the architrave up to the drum (OB.ring_roof, the observatory's), the
    conical roof over the drum the same, a marble lantern on its top with round windows under an orichalc cap,
    an orichalc ball and spike on that."""
    import bo_sculpt as K
    cx, cy = RC
    OB.ring_roof(b, rng, cx, cy, EAVE[0], EAVE[1], RING_TOP[0], RING_TOP[1])
    OB.ring_roof(b, rng, cx, cy, CAP[0], CAP[1], CROWN[0], CROWN[1], stage=(0.9, 0.95))
    z0, z1 = CROWN[1] - 0.15, CROWN[1] + LANTERN_H
    b.solid("lantern", t(cx - LANTERN_R), t(cy - LANTERN_R), t(DRUM_TOP), t(cx + LANTERN_R), t(cy + LANTERN_R), t(z1 + 0.85))
    sides = 24 if b.detail else 10
    b.lathe(t(cx), t(cy), t(z0), [(t(LANTERN_R), 0), (t(LANTERN_R), t(z1 - z0)), (t(0.0), t(z1 - z0))], "marble", sides=sides,
            stage=0.95, tint=0.65)
    if b.detail:
        for k in range(6):  # round windows, dark behind
            a = 2 * math.pi * (k + 0.5) / 6
            zw = CROWN[1] + 0.24
            p = (cx + (LANTERN_R + 0.004) * math.cos(a), cy + (LANTERN_R + 0.004) * math.sin(a), zw)
            q = (cx + (LANTERN_R + 0.02) * math.cos(a), cy + (LANTERN_R + 0.02) * math.sin(a), zw)
            b.tube_path(_T([p, q]), t(0.085), "orichalc", sides=12, stage=0.95, tint=0.55)
            q2 = (cx + (LANTERN_R + 0.024) * math.cos(a), cy + (LANTERN_R + 0.024) * math.sin(a), zw)
            b.tube_path(_T([q, q2]), t(0.064), "dark_wood", sides=12, stage=0.95, tint=0.2)
    b.lathe(t(cx), t(cy), t(z1), [(t(LANTERN_R + 0.07), 0), (t(LANTERN_R + 0.07), t(0.045)), (t(LANTERN_R - 0.02), t(0.1)),
                                  (t(0.2), t(0.22)), (t(0.08), t(0.3)), (t(0.0), t(0.32))], "orichalc", sides=sides, stage=0.96,
            tint=0.6, smooth=b.detail)  # the cap
    K.blob(b, (cx, cy, z1 + 0.4), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.085, "orichalc",
           rings=8 if b.detail else 4, segs=10 if b.detail else 6, stage=0.96, tint=0.75)
    b.lathe(t(cx), t(cy), t(z1 + 0.47), [(t(0.03), 0), (t(0.0), t(0.36))], "orichalc", sides=8 if b.detail else 4, stage=0.96,
            tint=0.8)  # the spike


@makes("fire")
def furnace(b, rng):
    """The furnace that heats the baths (a Roman praefurnium, fed from outside; owner 2026-12-05: "Powinien być
    połączony z budowlą?"): built against the podium's west side, its fire drawn east through a brick flue under
    the hall's floor (the hypocaust: the floor and the walls warm); a bronze boiler on its slab heats the water,
    a bronze pipe takes it into the hall. Brick cheeks and back under a stone slab, its mouth to the south (the
    stoker's side) with logs burning on a bed of embers, three rows of flames licking up (owner 2026-12-05: "narazie
    to jedna warstewka ognistych języków"); a terracotta chimney at its back corner, firewood stacked before it."""
    import bo_foundry as FO
    import bo_sculpt as K
    x0, y0, x1, y1 = FURNACE
    h = FURNACE_H
    cheek = 0.28
    mx0, mx1 = x0 + cheek, x1 - cheek  # the mouth
    for nm, (ax0, ay0, ax1, ay1, az0) in (("furnace west", (x0, y0, mx0, y1, PAVE)), ("furnace east", (mx1, y0, x1, y1, PAVE)),
                                          ("furnace back", (mx0, y0, mx1, y0 + 0.25, PAVE)),
                                          ("furnace slab", (x0, y0, x1, y1, PAVE + h - 0.16)), ("hearth", (mx0, y0 + 0.25, mx1, y1, PAVE))):
        b.solid(nm, t(ax0), t(ay0), t(az0), t(ax1), t(ay1), t(az0 + 0.12 if nm == "hearth" else PAVE + h))
    for ax, w in ((x0, cheek), (mx1, cheek)):  # the cheeks
        b.cbox(t(ax), t(y0), t(PAVE), t(w), t(y1 - y0), t(h - 0.16), t(0.015), "brick", stage=0.2, tint=rng.uniform(0.4, 0.6))
    b.cbox(t(mx0), t(y0), t(PAVE), t(mx1 - mx0), t(0.25), t(h - 0.16), t(0.015), "brick", stage=0.2, tint=0.5)  # the back
    b.cbox(t(x0 - 0.03), t(y0 - 0.03), t(PAVE + h - 0.16), t(x1 - x0 + 0.06), t(y1 - y0 + 0.06), t(0.16), t(0.015), "stone",
           stage=0.3, tint=0.5)  # the slab
    b.cbox(t(mx0), t(y0 + 0.25), t(PAVE), t(mx1 - mx0), t(y1 - y0 - 0.25), t(0.12), t(0.01), "stone", stage=0.2, tint=0.35)  # hearth
    # The flue: a brick channel from the furnace's east cheek into the podium under the hall, a stone lintel on it.
    fy = (FLUE[0] + FLUE[1]) / 2
    b.cbox(t(x1 - 0.02), t(FLUE[0]), t(PAVE), t(FLUE[2] - x1 + 0.02), t(FLUE[1] - FLUE[0]), t(0.3), t(0.012), "brick", stage=0.2,
           tint=0.55)
    b.cbox(t(x1 - 0.02), t(FLUE[0] - 0.03), t(PAVE + 0.3), t(FLUE[2] - x1 + 0.02), t(FLUE[1] - FLUE[0] + 0.06), t(0.12), t(0.012),
           "stone", stage=0.22, tint=0.45)
    # The fire: a bed of embers, three logs burning across it, three rows of flames (groups 7-8 of the work loop).
    zh = PAVE + 0.12
    cxm = (mx0 + mx1) / 2
    hw = (mx1 - mx0) / 2 - 0.05
    b.prop("fire", t(mx0 + 0.02), t(y0 + 0.27), t(zh), t(mx1 - 0.02), t(y1 - 0.02), t(zh + 0.7))
    for k, yy in enumerate((y1 - 0.3, y1 - 0.65, y1 - 1.0)):
        b.lathe(t(cxm), t(yy), t(zh), [(t(hw + 0.02), 0), (t(hw - 0.06), t(0.04)), (t(0.0), t(0.06))], "embers",
                sides=14 if b.detail else 6, stage=0.96, tint=0.5)
    g = random.Random(b.name.replace("_lod1", "") + " logs")
    for k in range(3 if b.detail else 1):  # the logs, charred, crossing a little
        yy = y1 - 0.35 - 0.3 * k
        tilt = g.uniform(-0.25, 0.25)
        ln = 2 * hw - 0.04
        p = (cxm - ln / 2 * math.cos(tilt), yy - ln / 2 * math.sin(tilt), zh + 0.07)
        q = (cxm + ln / 2 * math.cos(tilt), yy + ln / 2 * math.sin(tilt), zh + 0.07)
        b.tube_path(_T([p, q]), t(0.045), "charcoal", sides=8 if b.detail else 4, stage=0.96, tint=g.uniform(0.3, 0.6))
    for k, (yy, hg) in enumerate(((y1 - 0.3, (0.3, 0.55)), (y1 - 0.62, (0.25, 0.5)), (y1 - 0.95, (0.2, 0.42)))):
        FO.flames(b, cxm, yy, zh + 0.06, hw, 0.08, hg, 6, (7, 8), "row %d" % k)
    # The boiler: a bronze drum on the slab with hoops and a domed lid; its pipe east into the hall's wall.
    bx, by = BOILER
    zs = PAVE + h
    b.solid("boiler", t(bx - 0.28), t(by - 0.28), t(zs), t(bx + 0.28), t(by + 0.28), t(zs + 0.72))
    sides = 20 if b.detail else 8
    b.lathe(t(bx), t(by), t(zs), [(t(0.24), 0), (t(0.26), t(0.04)), (t(0.26), t(0.5)), (t(0.22), t(0.56)), (t(0.12), t(0.62)),
                                  (t(0.05), t(0.64)), (t(0.05), t(0.69)), (t(0.0), t(0.7))], "bronze", sides=sides, stage=0.8, tint=0.5,
            smooth=b.detail)
    if b.detail:
        for zz in (0.1, 0.42):  # the hoops
            OB.band(b, t(bx), t(by), t(zs + zz), [(t(0.262), 0), (t(0.275), t(0.01)), (t(0.275), t(0.04)), (t(0.262), t(0.05))],
                    "bronze", sides=sides, stage=0.81, tint=0.3)
    pa = (bx + 0.29, by - 0.05, zs + 0.3)
    pb = PIPE_END
    n = 12
    for k in range(n):  # its collision: a box round each short length of it
        q0 = [pa[i] + (pb[i] - pa[i]) * k / n for i in range(3)]
        q1 = [pa[i] + (pb[i] - pa[i]) * (k + 1) / n for i in range(3)]
        b.prop("boiler pipe", t(min(q0[0], q1[0])), t(min(q0[1], q1[1]) - 0.035), t(q0[2] - 0.035), t(max(q0[0], q1[0])),
               t(max(q0[1], q1[1]) + 0.035), t(q0[2] + 0.035))
    b.tube_path(_T([(bx + 0.2, pa[1], pa[2]), pb]), t(0.03), "bronze", sides=8 if b.detail else 4, stage=0.82, tint=0.45)
    # The chimney: a terracotta pipe on the slab at the back corner, a cap over its mouth.
    px, py = CHIMNEY
    ztop = CHIMNEY_TOP
    b.solid("chimney", t(px - 0.14), t(py - 0.14), t(PAVE + h), t(px + 0.14), t(py + 0.14), t(ztop + 0.12))
    b.lathe(t(px), t(py), t(PAVE + h), [(t(0.13), 0), (t(0.13), t(0.08)), (t(0.1), t(0.12)), (t(0.1), t(ztop - PAVE - h)),
                                        (t(0.07), t(ztop - PAVE - h)), (t(0.07), t(0.2)), (t(0.0), t(0.2))], "roof_tile",
            sides=14 if b.detail else 6, stage=0.6, tint=0.5)
    for k in range(4):  # the cap on four little posts
        a = math.pi / 4 + k * math.pi / 2
        b.box(t(px + 0.07 * math.cos(a) - 0.015), t(py + 0.07 * math.sin(a) - 0.015), t(ztop), t(0.03), t(0.03), t(0.07), "roof_tile",
              stage=0.61, tint=0.45)
    b.lathe(t(px), t(py), t(ztop + 0.07), [(t(0.16), 0), (t(0.0), t(0.05))], "roof_tile", sides=14 if b.detail else 6, stage=0.62,
            tint=0.55)
    if b.detail:  # pale wood smoke over the chimney (groups 1-6 of the work loop): the shader thins it as it rises
        for k in range(SMOKE_PUFFS):
            b.loop = 1 + k
            K.blob(b, (px, py, ztop + 0.38), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda u, v, w, k=k: 0.13 * (1.0 + 0.15 * math.sin(4 * u + k) * math.cos(3 * w + k)), "light_smoke",
                   rings=5, segs=8, tint=0.5)
        b.loop = None
    with b.raised(t(PAVE)):
        D.woodpile(b, x0 + 0.02, y1 + 0.25, rng, along_x=True, length=0.95, depth=0.4, height=0.5, block=False)


@makes("water")
def pool(b, rng):
    """The pool open to the sky: walls of blue-grey stone under a marble coping on a floor slab, the three rings of
    Atlantis painted on the floor under the water, a band of blue round it; the orichalc shell spout on its post at
    the north-west pours into it (it runs while the baths stand: no workers)."""
    import bo_sculpt as K
    x0, y0, x1, y1 = POOL
    w = POOL_WALL
    top = PAVE + POOL_H
    b.solid("pool", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(top))
    b.cbox(t(x0), t(y0), t(PAVE), t(x1 - x0), t(y1 - y0), t(0.14), t(0.01), "stone_cool", stage=0.3, tint=0.45)  # the floor
    zf = PAVE + 0.14
    for (ax, ay, aw, ad) in ((x0, y0, x1 - x0, w), (x0, y1 - w, x1 - x0, w), (x0, y0 + w, w, y1 - y0 - 2 * w),
                             (x1 - w, y0 + w, w, y1 - y0 - 2 * w)):
        b.cbox(t(ax), t(ay), t(zf), t(aw), t(ad), t(top - zf - 0.08), t(0.012), "stone_cool", stage=0.31, tint=0.55)
    for (ax, ay, aw, ad) in ((x0 - 0.03, y0 - 0.03, x1 - x0 + 0.06, w + 0.06), (x0 - 0.03, y1 - w - 0.03, x1 - x0 + 0.06, w + 0.06),
                             (x0 - 0.03, y0 + w + 0.03, w + 0.06, y1 - y0 - 2 * w - 0.06),
                             (x1 - w - 0.03, y0 + w + 0.03, w + 0.06, y1 - y0 - 2 * w - 0.06)):
        b.cbox(t(ax), t(ay), t(top - 0.08), t(aw), t(ad), t(0.08), t(0.012), "marble", stage=0.33, tint=0.65)  # the coping
    ix0, iy0, ix1, iy1 = x0 + w, y0 + w, x1 - w, y1 - w
    if b.detail:  # the floor's paint: a blue band along the walls, the rings of Atlantis in the middle
        zp = zf + 0.003
        for (ax, ay, aw, ad) in ((ix0, iy0, ix1 - ix0, 0.14), (ix0, iy1 - 0.14, ix1 - ix0, 0.14), (ix0, iy0 + 0.14, 0.14, iy1 - iy0 - 0.28),
                                 (ix1 - 0.14, iy0 + 0.14, 0.14, iy1 - iy0 - 0.28)):
            b.box(t(ax), t(ay), t(zf), t(aw), t(ad), t(0.003), "blue_paint", stage=0.34, tint=0.5)
        mx, my = (ix0 + ix1) / 2, (iy0 + iy1) / 2
        for r0, r1, part in ((0.72, 0.8, "blue_paint"), (0.47, 0.55, "blue_paint"), (0.22, 0.3, "blue_paint"), (0.0, 0.08, "white_paint")):
            OB.band(b, t(mx), t(my), t(zp), [(t(r0), 0), (t(r1), 0)] if r0 else [(t(0.0), 0), (t(r1), 0)], part, sides=48, stage=0.34,
                    tint=0.5)
    # The shell spout: a marble post, an orichalc scallop on it opening south over the rim, the water pouring out.
    sx, sy = SPOUT
    zs = top + 0.38
    b.prop("spout", t(sx - 0.14), t(sy - 0.1), t(PAVE), t(sx + 0.14), t(sy + 0.25), t(zs + 0.2))
    b.cbox(t(sx - 0.09), t(sy - 0.08), t(PAVE), t(0.18), t(0.16), t(zs - PAVE - 0.02), t(0.01), "marble", stage=0.88, tint=0.6)
    K.revolve(b, (sx, sy + 0.08, zs + 0.03), (0.0, 1.0, -0.5), [(0.0, 0.0), (0.1, 0.02), (0.11, 0.05), (0.0, 0.06)],
              "orichalc", sides=12 if b.detail else 6, stage=0.92, tint=0.6)
    mouth = (sx, sy + 0.2, zs - 0.02)
    land = LA._pour(b, mouth, (0.0, 0.55, 0.05), WATER_Z, 0.025, spray=14)
    LA._sheet(b, ix0, iy0, ix1, iy1, WATER_Z, ((land[0], land[1]), 1, 0.0, 0.0))


@makes("plant", "soil")
def green(b, rng):
    """Potted cypresses at the back corners, laurels by the furnace's east and the hall's east, flowers in pots by the
    hall's door."""
    P.cypress(b, rng, 0.75, 0.75, z=PAVE, h=2.8, potted=True)
    P.cypress(b, rng, 7.25, 0.75, z=PAVE, h=2.8, potted=True)
    D.potted_plant(b, 7.35, 3.3, scale=0.6, rng=rng, z=PAVE, name="laurel east", bloom=None)
    D.potted_plant(b, 7.35, 4.75, scale=0.5, rng=rng, z=PAVE, name="oleander east", bloom="flower_red")
    for k, (px, py) in enumerate(((2.2, 5.6), (6.0, 5.5))):  # either side of the steps to the door
        D.potted_plant(b, px, py, scale=0.42, rng=rng, z=PAVE, name="flowers %d" % k)


@makes("water", "cloth", "oil", "sponge")
@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """In the south-east corner (x 5.3-7.8, y 5.4-7.85), in sight of the camera."""
    if name == "labrum":
        labrum(b, rng)
    elif name == "shell":
        shell(b, rng)
    else:
        towels(b, rng)


def labrum(b, rng):
    """A great marble basin on a fluted stem (the labrum of the hot rooms), full: from an orichalc boss in its
    middle a jet rises a hand high and falls back into it."""
    sx, sy = STORY
    sides = 28 if b.detail else 16
    R = 0.62
    zr = PAVE + 1.05  # the rim
    b.prop("labrum", t(sx - R - 0.04), t(sy - R - 0.04), t(PAVE), t(sx + R + 0.04), t(sy + R + 0.04), t(zr + 0.04))
    b.cbox(t(sx - 0.32), t(sy - 0.32), t(PAVE), t(0.64), t(0.64), t(0.14), t(0.015), "marble", stage=0.9, tint=0.6)
    b.lathe(t(sx), t(sy), t(PAVE + 0.14), [(t(0.17), 0), (t(0.13), t(0.08)), (t(0.1), t(0.62)), (t(0.14), t(0.7)), (t(0.0), t(0.72))],
            "marble", sides=sides, stage=0.9, tint=0.7, shape=(lambda a: 1.0 - 0.07 * abs(math.sin(10 * a))) if b.detail else None)
    zb = PAVE + 0.86
    b.lathe(t(sx), t(sy), t(zb), [(t(0.0), 0), (t(0.15), 0), (t(0.42), t(0.12)), (t(R - 0.02), t(zr - zb - 0.02)),
                                  (t(R), t(zr - zb)), (t(R - 0.04), t(zr - zb)), (t(0.36), t(0.15)), (t(0.0), t(0.14))], "marble",
            sides=sides + 8, stage=0.9, tint=0.72)
    zw = zr - 0.03
    b.lathe(t(sx), t(sy), t(zb + 0.14), [(t(0.08), 0), (t(0.06), t(0.03)), (t(0.0), t(0.05))], "orichalc", sides=12 if b.detail else 6,
            stage=0.92, tint=0.6)  # the boss
    land = LA._pour(b, (sx, sy, zb + 0.19), (0.05, 0.03, 2.0), zw, 0.018, spray=10)
    LA._round_sheet(b, sx, sy, R - 0.06, zw, ((land[0], land[1]), 1, 0.0, 0.0), sides + 8)


def dolphin(b, p0, p1, p2, sc=0.55, part="bronze", prop=True):
    """A small bronze dolphin (the fountain's, bo_fountain.dolphin, at 0.55 of its size): its body lofted along an
    arched spine from the flukes at p0 over p1 to the beak's tip at p2, a hooked dorsal fin, two flippers, the
    flukes notched, inlaid eyes. Returns its mouth and the way the beak points. `sc` its size (0.55 the baths'),
    `part` its material, `prop` False when the caller boxes it (bo_atlantis_ae.py)."""
    import bo_sculpt as K
    from bo_fountain import _table, _norm3, _cross3
    n = 22 if b.detail else 8
    spine = [tuple((1 - f) ** 2 * p0[i] + 2 * f * (1 - f) * p1[i] + f * f * p2[i] for i in range(3))
             for f in (k / (n - 1) for k in range(n))]
    W = [(f, v * sc) for f, v in [(0.0, 0.012), (0.06, 0.02), (0.3, 0.06), (0.55, 0.12), (0.72, 0.11), (0.82, 0.085), (0.88, 0.06),
                                  (0.92, 0.032), (1.0, 0.012)]]
    H = [(f, v * sc) for f, v in [(0.0, 0.02), (0.06, 0.035), (0.3, 0.1), (0.55, 0.14), (0.72, 0.12), (0.82, 0.1), (0.88, 0.075),
                                  (0.92, 0.03), (1.0, 0.012)]]

    def lift(f):
        return sc * (0.028 * math.exp(-((f - 0.83) / 0.045) ** 2) - 0.018 * max(0.0, min(1.0, (f - 0.88) / 0.05)))
    if prop:
        b.prop("dolphin", t(p0[0] - 0.14), t(p0[1] - 0.04), t(p2[2] - 0.08), t(p0[0] + 0.14), t(p2[1] + 0.06), t(p1[2] + 0.06))
    dx, dy = p2[0] - p0[0], p2[1] - p0[1]
    dl = math.hypot(dx, dy)
    side = (dy / dl, -dx / dl, 0.0) if dl > 1e-6 else (1.0, 0.0, 0.0)  # square to its run (the baths': (1, 0, 0))
    _, fr = K.loft(b, spine, side, lambda f: _table(W, f), lambda f: _table(H, f), lift, part,
                   sides=16 if b.detail else 7, tint=0.5)

    def at_f(f):
        k = min(int(f * (n - 1)), n - 2)
        g = f * (n - 1) - k
        return tuple(spine[k][i] + (spine[k + 1][i] - spine[k][i]) * g for i in range(3)), fr[k]
    p, (tg, d, sd) = at_f(0.5)
    top = tuple(p[i] + d[i] * (_table(H, 0.5) - 0.004) for i in range(3))
    fin = [(-0.08, 0.0), (0.07, 0.0), (0.03, 0.04), (-0.04, 0.1), (-0.1, 0.125), (-0.075, 0.07)]
    K.plate(b, [tuple(top[i] + (tg[i] * a + d[i] * e) * sc for i in range(3)) for a, e in fin], sd, 0.01, part, tint=0.45)
    p, (tg, d, sd) = at_f(0.72)
    for s_ in (-1, 1):
        root = tuple(p[i] + sd[i] * s_ * _table(W, 0.72) * 0.85 - d[i] * _table(H, 0.72) * 0.45 for i in range(3))
        out = _norm3(tuple(sd[i] * s_ * 0.6 - d[i] * 0.8 for i in range(3)))
        nrm = _norm3(_cross3(out, tg))
        shape = [(0.0, 0.0), (0.06, 0.0), (0.02, 0.06), (-0.06, 0.11), (-0.04, 0.05)]
        K.plate(b, [tuple(root[i] + (tg[i] * a + out[i] * e) * sc for i in range(3)) for a, e in shape], nrm, 0.008, part,
                tint=0.45)
    p, (tg, d, sd) = at_f(0.02)
    half = [(0.0, -0.02), (0.05, 0.0), (0.12, 0.05), (0.15, 0.09), (0.11, 0.085), (0.04, 0.055), (0.0, 0.07)]
    outline = [(a, e) for a, e in half] + [(-a, e) for a, e in reversed(half[1:-1])]
    K.plate(b, [tuple(p[i] + (sd[i] * a - tg[i] * e) * sc for i in range(3)) for a, e in outline], d, 0.012, part, tint=0.45)
    if b.detail:
        p, (tg, d, sd) = at_f(0.855)
        for s_ in (-1, 1):
            e = tuple(p[i] + sd[i] * s_ * _table(W, 0.855) * 0.97 - d[i] * 0.007 for i in range(3))
            look = _norm3(tuple(sd[i] * s_ + tg[i] * 0.35 for i in range(3)))
            K.eye(b, e, look, d, 0.011 if sc == 0.55 else 0.02 * sc, iris="ochre", lid=part)
    tip, (tg, d, sd) = at_f(1.0)
    return tuple(tip[i] - tg[i] * 0.004 for i in range(3)), tg


def _scallop_pt(hinge, R, a, f, lean):
    """A point of the standing scallop: angle a from upright (radians, - west, + east), f of the radius out, the
    ribs' waves across it and the bowl curving forward (south) to its rim."""
    hx, hy, hz = hinge
    r = R * f
    rib = 0.035 * R * f * abs(math.cos(6.5 * a))
    fwd = 0.18 * R * f * f + rib
    return (hx + r * math.sin(a), hy - lean * r * math.cos(a) + fwd, hz + r * math.cos(a) * math.cos(lean))


def shell(b, rng):
    """A great orichalc scallop standing on a marble plinth, its ribs fanned up from the hinge, bowing forward; from
    a bronze pipe at its hinge the water runs down into a half-round basin of marble before it."""
    sx, sy = STORY
    py0, py1 = sy - 0.75, sy - 0.42  # the plinth
    zp = PAVE + 0.55
    b.prop("shell plinth", t(sx - 0.5), t(py0), t(PAVE), t(sx + 0.5), t(py1), t(zp))
    b.cbox(t(sx - 0.5), t(py0), t(PAVE), t(1.0), t(py1 - py0), t(zp - PAVE), t(0.015), "marble", stage=0.88, tint=0.6)
    R = 0.85
    hinge = (sx, (py0 + py1) / 2, zp + 0.02)
    lean = 0.15
    b.prop("shell", t(sx - R - 0.02), t(py0 - 0.15), t(zp), t(sx + R + 0.02), t(py1 + 0.025), t(zp + R + 0.04))
    na, nf = (40, 10) if b.detail else (12, 3)
    amax = math.radians(80)
    grid = [[_scallop_pt(hinge, R, -amax + 2 * amax * i / na, 0.06 + 0.94 * j / nf, lean) for j in range(nf + 1)] for i in range(na + 1)]
    faces = []
    for i in range(na):
        for j in range(nf):
            q = [grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]
            faces += b.poly(_T(q), "orichalc", stage=0.92, tint=0.6)
    th = 0.014  # its back (owner 2026-12-05: "Muszla od tyłu jest przezroczysta"): the same face 14 mm behind, turned
    back = [[(p[0], p[1] - th, p[2]) for p in col] for col in grid]
    for i in range(na):
        for j in range(nf):
            q = [back[i][j], back[i][j + 1], back[i + 1][j + 1], back[i + 1][j]]
            faces += b.poly(_T(q), "orichalc", stage=0.92, tint=0.5)
    for i, s_ in ((0, 1), (na, -1)):  # its two straight edges closed
        for j in range(nf):
            q = [grid[i][j], grid[i][j + 1], back[i][j + 1], back[i][j]]
            faces += b.poly(_T(q if s_ > 0 else list(reversed(q))), "orichalc", stage=0.92, tint=0.6)
    if not b.detail:  # the far view: its rim closed too (the close view's rim tube covers it)
        for i in range(na):
            q = [grid[i][nf], grid[i + 1][nf], back[i + 1][nf], back[i][nf]]
            faces += b.poly(_T(q), "orichalc", stage=0.92, tint=0.6)
    b.two_sided.update(faces)
    if b.detail:  # the rim, rolled
        b.tube_path(_T([grid[i][nf] for i in range(na + 1)]), t(0.014), "orichalc", sides=6, stage=0.92, tint=0.7)
    # The basin before it: a half ring of marble round the water, on the paving.
    br = 0.6
    by = py1 + 0.02
    zt = PAVE + 0.4
    b.prop("shell basin", t(sx - br - 0.03), t(by), t(PAVE), t(sx + br + 0.03), t(by + br + 0.03), t(zt))
    n = 12 if b.detail else 5
    b.cbox(t(sx - br), t(by), t(PAVE), t(2 * br), t(0.08), t(zt - PAVE), t(0.01), "marble", stage=0.88, tint=0.55)
    for k in range(n):
        a0, a1 = math.pi * k / n, math.pi * (k + 1) / n
        _sector(b, sx, by, br - 0.1, br, a0, a1, PAVE, zt, "marble", 0.88, rng.uniform(0.5, 0.7))
    _sector(b, sx, by, 0.0, br - 0.1, 0.0, math.pi, PAVE, PAVE + 0.14, "stone_cool", 0.87, 0.45)  # its floor
    zw = zt - 0.06
    pts = [(sx, by + 0.08, zw)] + [(sx + (br - 0.1) * math.cos(math.pi * k / 16), by + 0.08 + (br - 0.18) * math.sin(math.pi * k / 16), zw)
                                   for k in range(17)]
    # A bronze dolphin on the plinth's face under the shell (owner 2026-12-05: "Delfinią"), the water from its mouth.
    mouth, tg = dolphin(b, (sx, py1 + 0.07, zp - 0.05), (sx, py1 + 0.22, zp + 0.2), (sx, py1 + 0.42, zp - 0.04))
    land = LA._pour(b, mouth, tuple(0.35 * v for v in tg), zw, 0.018, spray=10)
    faces = b.poly(list(reversed(_T(pts))), "water", stage=0.99)
    b.two_sided.update(faces)
    b.water(faces, pool=((t(land[0]), t(land[1])), 1, 0.0, 0.0))


@makes("cloth")
def towels(b, rng):
    """The bathers' things: towels drying on a line between two posts, a marble bench with towels folded on it, a
    basket of sponges and an oil flask on it, two strigils hanging from a peg on the east post."""
    sx, sy = STORY
    with b.raised(t(PAVE)):
        D.laundry_line(b, (5.55, sy + 0.85), (7.6, sy + 0.85), 1.55, random.Random(b.name + " towels"), name="towel line")
    bx0, bx1, by0, by1 = 5.5, 7.2, sy - 0.85, sy - 0.45
    zt = PAVE + 0.45
    b.prop("bench", t(bx0), t(by0), t(PAVE), t(bx1), t(by1), t(zt))
    for lx in (bx0 + 0.08, bx1 - 0.3):  # two legs, a slab on them
        b.cbox(t(lx), t(by0 + 0.04), t(PAVE), t(0.22), t(by1 - by0 - 0.08), t(zt - PAVE - 0.08), t(0.01), "marble", stage=0.88, tint=0.55)
    b.cbox(t(bx0), t(by0), t(zt - 0.08), t(bx1 - bx0), t(by1 - by0), t(0.08), t(0.012), "marble", stage=0.89, tint=0.65)
    # Towels folded in a pile on its west end.
    b.prop("folded towels", t(bx0 + 0.1), t(by0 + 0.05), t(zt), t(bx0 + 0.5), t(by1 - 0.05), t(zt + 0.16))
    for k, colour in enumerate(("linen", "sky_cloth", "linen")):
        b.cbox(t(bx0 + 0.12 + 0.01 * k), t(by0 + 0.07), t(zt + 0.05 * k), t(0.36), t(by1 - by0 - 0.14), t(0.05), t(0.012), colour,
               stage=0.96, tint=0.5)
    # A basket of sponges in the middle.
    kx, ky = (bx0 + bx1) / 2 + 0.05, (by0 + by1) / 2
    b.prop("sponge basket", t(kx - 0.17), t(ky - 0.17), t(zt), t(kx + 0.17), t(ky + 0.17), t(zt + 0.3))
    with b.making("reed"):
        b.lathe(t(kx), t(ky), t(zt), [(t(0.12), 0), (t(0.15), t(0.18)), (t(0.14), t(0.2)), (t(0.12), t(0.04))], "thatch",
                sides=14 if b.detail else 6, stage=0.95, tint=0.45)
    if b.detail:
        for i in range(4):
            a = 2 * math.pi * i / 4
            with b.making("sponge"):
                b.lathe(t(kx + 0.06 * math.cos(a)), t(ky + 0.06 * math.sin(a)), t(zt + 0.16), [(t(0.0), 0), (t(0.055), t(0.03)),
                                                                                             (t(0.0), t(0.1))], "sponge", sides=10,
                        stage=0.96, tint=0.5)
        # An oil flask (aryballos) on the east end.
        b.prop("aryballos", t(bx1 - 0.3), t(ky - 0.07), t(zt), t(bx1 - 0.16), t(ky + 0.07), t(zt + 0.12))
        b.lathe(t(bx1 - 0.23), t(ky), t(zt), [(t(0.0), 0), (t(0.035), t(0.01)), (t(0.055), t(0.05)), (t(0.04), t(0.085)),
                                              (t(0.015), t(0.095)), (t(0.025), t(0.11)), (t(0.0), t(0.112))], "bronze", sides=12,
                stage=0.95, tint=0.55)
    # Two strigils on a peg on the line's east post.
    px, py = 7.6, sy + 0.85
    b.prop("strigils", t(px + 0.045), t(py - 0.05), t(PAVE + 0.9), t(px + 0.21), t(py + 0.05), t(PAVE + 1.3))
    b.tube_path(_T([(px + 0.03, py, PAVE + 1.25), (px + 0.13, py, PAVE + 1.27)]), t(0.01), "wood", sides=5, stage=0.92)
    if b.detail:
        for k in range(2):
            hx = px + 0.08 + 0.04 * k
            pts = [(hx, py, PAVE + 1.26), (hx, py, PAVE + 1.14), (hx + 0.02, py + 0.01, PAVE + 1.06), (hx + 0.06, py + 0.01, PAVE + 1.02), (hx + 0.08, py + 0.01, PAVE + 1.06)]
            b.tube_path(_T(pts), t(0.008), "bronze", sides=5, stage=0.95, tint=0.5)


def build(b, rng, story_name, room):
    paving(b, rng)
    podium(b, rng)
    drum(b, rng)
    colonnade(b, rng)
    roofs(b, rng)
    furnace(b, rng)
    pool(b, rng)
    green(b, rng)
    story(b, rng, story_name)
    b.scaffold(height=t(7.8))
    smoke_loop(b)


def smoke_loop(b):
    """The smoke's loop: a puff every second, rising 2.2 m from the chimney, swelling and drifting east with the
    wind (the foundry's smoke, ch. 37); the baths are always open (no workers), so it always runs."""
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    px, py = CHIMNEY
    z = CHIMNEY_TOP + 0.38
    fx, fy = (FURNACE[0] + FURNACE[2]) / 2, FURNACE[3] - 0.6

    def pose(time):
        tt = time % PERIOD
        out = {}
        for k in range(SMOKE_PUFFS):
            u = (tt / PERIOD + k / SMOKE_PUFFS) % 1.0
            grow = (0.6 + 2.0 * u) * min(1.0, (1.0 - u) / 0.12) * min(1.0, u / 0.08 + 0.3)
            p = Vector((t(px), -t(py), t(z)))
            about = Matrix.Translation(p) @ Matrix.Diagonal((grow, grow, grow, 1.0)) @ Matrix.Translation(-p)
            out[1 + k] = Matrix.Translation(Vector((t(0.5 * u * u), 0.0, t(2.2 * u)))) @ about
        for grp, k in ((7, 9), (8, 13)):  # the flames flicker by turns, licking up and falling back
            c = 0.5 + 0.5 * math.sin(2 * math.pi * k * tt / PERIOD + grp)
            p = Vector((t(fx), -t(fy), t(PAVE + 0.18)))
            out[grp] = Matrix.Translation(p) @ Matrix.Diagonal((0.92 + 0.12 * c, 0.92 + 0.12 * c, 0.75 + 0.5 * c, 1.0)) @ \
                Matrix.Translation(-p)
        return out
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("fire",)
