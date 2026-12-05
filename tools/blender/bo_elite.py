"""The elite house (Z:29, Z:32; docs/gameplay/03-mieszkancy.md; docs/STYL-BUDOWLI.md ch. 67).

Mechanics unchanged (data/housing.json, data/buildings.json): 4 x 4 tiles by a road; a vacant plot until a
family moves in, then four levels: the residence (6 people; food, fleece, olive oil), the mansion (10; + armour,
two hoplites), the manor (16; + wine), the estate (20; + a horse, horsemen). A house left by its family stands
abandoned. Pattern (S-008, eZeus, analysis only; S-011 screenshots): one image a level, the house in a fenced
garden. Our own (R-018 ch. 2 and 8): walls of blue-grey stone (`stone_cool`), terracotta roofs, a low white marble
balustrade round the plot with a gate to the road, a row of cypresses; the richer, the denser the ornament.

The plot (8 x 8 m, x east, y south, the door south to the road; the game turns it to the road):
- the balustrade on a line 0.22 m in from the plot's edge, piers with finials at its corners, mid-sides and the
  gate (x 3.35-4.65 on the south);
- the house x 1.25-6.75, y 0.65-4.15 on a socle 0.4 m high, the door in the middle of its south wall;
- level 1: one storey under a roof along x, the goods on the ground before it;
- level 2: one storey and a porch of four Doric columns under the same roof turned along y, its gable a pediment
  to the road (a temple's front); the goods and a stand with a hoplite's armour on the porch;
- level 3: two storeys, a red frieze with a meander between them, the porch under a lean-to roof; a vine on a
  pergola over the path; wine amphorae on the porch;
- level 4: as level 3 with a taller upper storey, and a stable in the south-east corner with a horse in it;
- the story in the south-west corner (ch. 5): the athlete's sand palaestra, the sea merchant's sail over his
  amphorae, the priestly family's altar and a herm by the gate.
"""
import math
import random

import bo_detail as D
from bo_asset import makes
from bo_detail import t

FOOT = 0.4  # the socle: the ground floor's level
HOUSE = (1.25, 0.65, 5.5, 3.5)  # x, y, w, d of the walls
THICK = 0.42
FACE = HOUSE[1] + HOUSE[3]  # the house's south face (4.15)
G_H = 3.3  # the ground storey's walls
DOOR = (3.5, 4.5)
DOOR_H = 2.25
PORCH = 5.5  # the porch's front
COLS = (1.6, 3.15, 4.85, 6.4)  # its columns' x
COL_Y, COL_R = 5.2, 0.17
STEPS = (3.2, 4.8)  # the porch steps' x, before the door
PATH = (3.5, 4.5)
RAIL = 0.22  # the balustrade's line, in from the plot's edge
RAIL_W = 0.14
PLINTH = 0.14
BAL_H = 0.5
RAIL_TOP = PLINTH + BAL_H + 0.07
PIER = 0.32
PIER_H = 1.0
GATE = (3.35, 4.65)
STORY = (0.5, 5.9, 2.9, 7.55)  # the story's corner (x0, y0, x1, y1)
STABLE = (4.95, 5.75, 7.6, 7.6)  # the estate's stable (x0, y0, x1, y1), its walls north and west
PERGOLA = (3.3, 6.0, 4.7, 7.45)
HORSE_GATE = (6.4, 8 - RAIL - PIER / 2)  # the horse's gate (x0, x1) in the south balustrade, before the stable's bay
STORIES = {"athlete": "rodzina atlety: mała palestra z piaskiem, dyski na progu do rzutu, oszczepy wbite w piasek, hantle do skoku, stojak z strigilem i aryballosem",
           "merchant": "kupiec morski: żagiel rozpięty na czterech masztach jako markiza nad amforami transportowymi w pierścieniach z kamieni i na stojaku, kamienna kotwica",
           "priest": "kapłańska rodzina: ołtarzyk z żarem i misą z brązu, kadzielnica na wysokiej nóżce, wawrzyn w donicy, herma z brodatą głową przy bramie"}
LEVELS = {1: "rezydencja", 2: "dwór", 3: "posiadłość", 4: "majątek"}
LEVEL_NOTES = {1: "parter z niebiesko-szarego kamienia pod dachem z terakoty, czerwony fryz z meandrem pod okapem, akroteria; dobra na ziemi przed domem",
               2: "parter i portyk z czterema kolumnami doryckimi pod jednym dachem z frontonem do drogi, fryz z tryglifami; dobra i zbroja hoplity na stojaku w portyku",
               3: "piętro nad czerwonym fryzem z meandrem, portyk pod dachem pulpitowym, gzyms, skrzynki z kwiatami; winorośl na pergoli nad ścieżką, amfory wina w portyku",
               4: "jak posiadłość z wyższym piętrem; stajnia w narożniku z siwym koniem i paśnikiem, dwuskrzydłowa brama dla konia w balustradzie przed stajnią"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _key(b):
    return b.name.replace("_lod1", "").replace("_ruin", "")


# --- the plot -----------------------------------------------------------------------------------------------

PIERS = ((RAIL, RAIL), (4.0, RAIL), (8 - RAIL, RAIL), (RAIL, 4.0), (8 - RAIL, 4.0), (RAIL, 8 - RAIL),
         (GATE[0] - PIER / 2, 8 - RAIL), (GATE[1] + PIER / 2, 8 - RAIL), (8 - RAIL, 8 - RAIL))
RUNS = (((RAIL, RAIL), (4.0, RAIL)), ((4.0, RAIL), (8 - RAIL, RAIL)), ((RAIL, RAIL), (RAIL, 4.0)),
        ((RAIL, 4.0), (RAIL, 8 - RAIL)), ((8 - RAIL, RAIL), (8 - RAIL, 4.0)), ((8 - RAIL, 4.0), (8 - RAIL, 8 - RAIL)),
        ((RAIL, 8 - RAIL), (GATE[0] - PIER / 2, 8 - RAIL)), ((GATE[1] + PIER / 2, 8 - RAIL), (8 - RAIL, 8 - RAIL)))


def rail(b, a, c):
    """A run of the balustrade between two piers' centres (plot metres): a marble plinth, turned balusters about
    17 cm apart, a moulded handrail; the far view a plain screen."""
    (xa, ya), (xc, yc) = a, c
    along_x = abs(xc - xa) > abs(yc - ya)
    h = PIER / 2
    if along_x:
        s0, s1, q = min(xa, xc) + h, max(xa, xc) - h, ya
    else:
        s0, s1, q = min(ya, yc) + h, max(ya, yc) - h, xa

    def box(lo, hi, w, z0, z1):  # (x0, y0, x1, y1) of a band along the run
        return (lo, q - w / 2, hi, q + w / 2) if along_x else (q - w / 2, lo, q + w / 2, hi)
    x0, y0, x1, y1 = box(s0, s1, RAIL_W, 0, RAIL_TOP)
    b.solid("balustrade %.2f %.2f" % (s0, q), t(x0), t(y0), 0, t(x1), t(y1), t(RAIL_TOP), block="rail")
    x0, y0, x1, y1 = box(s0, s1, RAIL_W, 0, PLINTH)
    b.cbox(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(PLINTH), t(0.012), "marble", stage=0.3, tint=0.45)
    if b.detail:
        n = max(2, int(round((s1 - s0) / 0.17)))
        for k in range(n):
            f = s0 + (s1 - s0) * (k + 0.5) / n
            bx, by = (f, q) if along_x else (q, f)
            hh = BAL_H
            b.lathe(t(bx), t(by), t(PLINTH), [(t(0.04), 0), (t(0.04), t(hh * 0.1)), (t(0.023), t(hh * 0.22)),
                                              (t(0.046), t(hh * 0.5)), (t(0.022), t(hh * 0.78)), (t(0.036), t(hh * 0.92)),
                                              (t(0.04), t(hh))], "marble", sides=10, stage=0.32, tint=0.62, smooth=2)
    else:
        x0, y0, x1, y1 = box(s0, s1, 0.07, 0, 0)
        b.box(t(x0), t(y0), t(PLINTH), t(x1 - x0), t(y1 - y0), t(BAL_H), "marble", stage=0.32, tint=0.6)
    x0, y0, x1, y1 = box(s0, s1, RAIL_W - 0.01, 0, 0)
    b.cbox(t(x0), t(y0), t(PLINTH + BAL_H), t(x1 - x0), t(y1 - y0), t(0.07), t(0.012), "marble", stage=0.33, tint=0.66)


def pier(b, x, y):
    """A pier of the balustrade: a marble block, a cap standing out over it, a pine-cone finial."""
    h = PIER / 2
    b.solid("pier %.2f %.2f" % (x, y), t(x - h - 0.03), t(y - h - 0.03), 0, t(x + h + 0.03), t(y + h + 0.03), t(PIER_H + 0.3),
            block="rail")
    b.cbox(t(x - h), t(y - h), 0, t(PIER), t(PIER), t(PIER_H - 0.07), t(0.015), "marble", stage=0.3, tint=0.5)
    b.cbox(t(x - h - 0.03), t(y - h - 0.03), t(PIER_H - 0.07), t(PIER + 0.06), t(PIER + 0.06), t(0.07), t(0.012), "marble",
           stage=0.34, tint=0.65)
    prof = [(0.07, 0.0), (0.07, 0.03), (0.04, 0.05), (0.075, 0.1), (0.085, 0.15), (0.07, 0.21), (0.04, 0.26), (0.0, 0.29)]
    b.lathe(t(x), t(y), t(PIER_H), [(t(r), t(z)) for r, z in prof], "marble", sides=14 if b.detail else 6, stage=0.35,
            tint=0.6, smooth=1 if b.detail else 0,
            shape=(lambda a: 1.0 + 0.06 * abs(math.sin(4 * a))) if b.detail else None)


def enclosure(b, rng, horse_gate=False):
    """The balustrade round the plot, its piers, the threshold of the gate; with `horse_gate` (the estate's stable)
    a second gate in the south run, before the stable's bay, the corner pier its east post."""
    runs, piers = RUNS, PIERS
    if horse_gate:
        runs = RUNS[:-1] + (((GATE[1] + PIER / 2, 8 - RAIL), (HORSE_GATE[0] - PIER / 2, 8 - RAIL)),)
        piers = PIERS + ((HORSE_GATE[0] - PIER / 2, 8 - RAIL),)
        horse_gate_leaves(b)
    for a, c in runs:
        rail(b, a, c)
    for x, y in piers:
        pier(b, x, y)
    b.solid("threshold", t(GATE[0]), t(8 - RAIL - 0.12), 0, t(GATE[1]), t(8 - RAIL + 0.12), t(0.1), block="path")
    b.cbox(t(GATE[0]), t(8 - RAIL - 0.12), 0, t(GATE[1] - GATE[0]), t(0.24), t(0.1), t(0.01), "marble", stage=0.31, tint=0.5)


def horse_gate_leaves(b):
    """The gate the horse goes out by (owner 2026-12-05: "koń w stajni nie ma jak wyjść z działki"): a marble
    threshold, two leaves of boards in a frame meeting in the middle, iron strap hinges toward the piers, a latch
    bar across the meeting stiles."""
    x0, x1 = HORSE_GATE
    q = 8 - RAIL
    b.solid("horse threshold", t(x0), t(q - 0.12), 0, t(x1), t(q + 0.12), t(0.1), block="path")
    b.cbox(t(x0), t(q - 0.12), 0, t(x1 - x0), t(0.24), t(0.1), t(0.01), "marble", stage=0.31, tint=0.5)
    a0, a1 = x0 + 0.04, x1 - 0.04  # clear of the piers' caps
    z0, z1 = 0.12, 0.88
    b.prop("horse gate", t(a0), t(q - 0.04), t(z0), t(a1), t(q + 0.04), t(z1))
    w = (a1 - a0 - 0.02) / 2
    for k, lx in enumerate((a0, a0 + w + 0.02)):
        if not b.detail:
            b.box(t(lx), t(q - 0.025), t(z0), t(w), t(0.05), t(z1 - z0), "dark_wood", stage=0.36, tint=0.5)
            continue
        for sx in (lx, lx + w - 0.06):  # the stiles
            b.box(t(sx), t(q - 0.025), t(z0), t(0.06), t(0.05), t(z1 - z0), "dark_wood", stage=0.36, tint=0.45)
        for rz in (z0, (z0 + z1) / 2 - 0.035, z1 - 0.07):  # the rails
            b.box(t(lx + 0.06), t(q - 0.025), t(rz), t(w - 0.12), t(0.05), t(0.07), "dark_wood", stage=0.36, tint=0.5)
        n = 4
        bw = (w - 0.12) / n
        for j in range(n):  # the boards between, set back from the frame's faces
            for bz0, bz1 in ((z0 + 0.07, (z0 + z1) / 2 - 0.035), ((z0 + z1) / 2 + 0.035, z1 - 0.07)):
                b.box(t(lx + 0.06 + j * bw + 0.004), t(q - 0.015), t(bz0), t(bw - 0.008), t(0.03), t(bz1 - bz0), "wood",
                      stage=0.37, tint=0.4 + 0.07 * j)
        hx = lx if k == 0 else lx + w - 0.3  # the strap hinges from the hinge side
        for hz in (z0 + 0.12, z1 - 0.16):
            b.box(t(hx), t(q + 0.025), t(hz), t(0.3), t(0.008), t(0.04), "iron", stage=0.38, tint=0.4)
    if b.detail:  # the latch bar across the meeting stiles
        b.box(t(a0 + w - 0.12), t(q + 0.025), t((z0 + z1) / 2 - 0.02), t(0.26), t(0.012), t(0.035), "iron", stage=0.38,
              tint=0.5)


def path(b, y0):
    """Slabs from the house's steps (y0) to the gate."""
    y1 = 8 - RAIL - 0.12
    b.solid("path", t(PATH[0]), t(y0), 0, t(PATH[1]), t(y1), t(0.11), block="path")
    g = random.Random(_key(b) + " path")
    yy = y0 + 0.02
    while yy < y1 - 0.2:
        step = min(0.42, y1 - yy - 0.02)
        for k, cx in enumerate((PATH[0] + g.uniform(0.01, 0.03), PATH[0] + 0.5 + g.uniform(0.0, 0.02))):
            b.cbox(t(cx), t(yy), 0, t(0.47), t(step - 0.03), t(0.11), t(0.02), "stone_cool" if k else "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += step


@makes("plant", "soil")
def cypresses(b, rng):
    """The row of cypresses along the west edge, under the eaves' reach."""
    import bo_palace as P
    for y in (1.0, 2.15, 3.3):
        P.cypress(b, rng, 0.76, y, z=0.02, h=3.0)


@makes("plant", "soil")
def east_garden(b, rng, stable):
    """Clipped box and myrtle along the east wall; in the south-east corner (the stable's place at the estate) a
    bed of myrtle and a bay laurel in its pot."""
    import bo_garden as G
    for k, y in enumerate((1.0, 2.2, 3.4)):
        G.shrub(b, 7.27, y, 0.0, 0.66, "box" if k != 1 else "myrtle", rng, name="shrub %d" % k)
    if stable:
        return
    import bo_palace as P
    x0, y0, x1, y1 = 5.3, 6.3, 7.4, 7.4
    b.solid("bed", t(x0), t(y0), 0, t(x1), t(y1), t(0.13))
    for (bx, by, sx, sy) in ((x0, y0, x1 - x0, 0.1), (x0, y1 - 0.1, x1 - x0, 0.1), (x0, y0 + 0.1, 0.1, y1 - y0 - 0.2),
                             (x1 - 0.1, y0 + 0.1, 0.1, y1 - y0 - 0.2)):
        b.solid("bed curb", t(bx), t(by), 0, t(bx + sx), t(by + sy), t(0.16))
        b.cbox(t(bx), t(by), 0, t(sx), t(sy), t(0.16), t(0.01), "stone_cool", stage=0.3, tint=0.5)
    with b.making("soil"):
        b.box(t(x0 + 0.1), t(y0 + 0.1), 0, t(x1 - x0 - 0.2), t(y1 - y0 - 0.2), t(0.13), "soil", stage=0.32, tint=0.5)
    for k, x in enumerate((5.65, 7.05)):
        G.shrub(b, x, 6.85, 0.13, 0.5, "myrtle", rng, name="bed myrtle %d" % k)
    P.bay(b, rng, 6.35, 6.85, z=0.13, h=1.7, name="bed laurel")


# --- the house ----------------------------------------------------------------------------------------------

def _windows_ground():
    x, _, w, _ = HOUSE
    return [("s", 0.75, 0.6, 1.0, 1.05), ("s", w - 0.75 - 0.6, 0.6, 1.0, 1.05), ("e", "mid", 0.6, 1.0, 1.05),
            ("w", "mid", 0.6, 1.0, 1.05), ("n", 1.2, 0.5, 1.3, 0.6), ("n", w - 1.2 - 0.5, 0.5, 1.3, 0.6)]


def ground(b, rng, room):
    x, y, w, d = HOUSE
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=FOOT, rng=rng)
    room(b, rng, x, y, w, d, FOOT, G_H, thick=THICK, part="stone_cool", block=(0.6, 0.3),
         doors=[("s", DOOR[0] - x, DOOR[1] - DOOR[0], DOOR_H)], windows=_windows_ground(), ornate=True, wreath=True)


def door_steps(b):
    """Two steps up to the door (level 1, no porch)."""
    b.solid("steps", t(STEPS[0]), t(FACE + 0.05), 0, t(STEPS[1]), t(FACE + 0.5), t(0.2), block="porch")
    b.cbox(t(STEPS[0]), t(FACE + 0.05), 0, t(STEPS[1] - STEPS[0]), t(0.45), t(0.2), t(0.015), "stone_cool", stage=0.06,
           tint=0.45)
    b.cbox(t(STEPS[0] + 0.05), t(FACE + 0.05), t(0.2), t(STEPS[1] - STEPS[0] - 0.1), t(0.2), t(0.2), t(0.015), "stone_cool",
           stage=0.07, tint=0.5)
    b.solid("upper step", t(STEPS[0] + 0.05), t(FACE + 0.05), t(0.2), t(STEPS[1] - 0.05), t(FACE + 0.25), t(FOOT),
            block="porch")


def frieze(b, z, meander=True):
    """A red band round the house at z (16 cm), a key in ochre on its south face."""
    x, y, w, d = HOUSE
    b.box(t(x - 0.03), t(y - 0.03), t(z), t(w + 0.06), t(d + 0.06), t(0.16), "stone_cool", stage=0.5, tint=0.6)  # a course
    # standing out 3 cm, painted red on its faces
    o, p = 0.03, 0.004
    for bx, by, sx, sy in ((x - o, y + d + o, w + 2 * o, p), (x - o, y - o - p, w + 2 * o, p), (x - o - p, y - o, p, d + 2 * o),
                           (x + w + o, y - o, p, d + 2 * o)):
        b.box(t(bx), t(by), t(z + 0.01), t(sx), t(sy), t(0.14), "red_paint", stage=0.51)
    if b.detail and meander:
        D.meander(b, x + 0.05, y + d + o + p + 0.011, w - 0.1, z + 0.025, along_x=True, outward=1, unit=0.06, part="ochre",
                  stage=0.52)


def porch_floor(b):
    x, _, w, _ = HOUSE
    b.solid("porch floor", t(x - 0.15), t(FACE), 0, t(x + w + 0.15), t(PORCH + 0.05), t(FOOT), block="porch")
    b.cbox(t(x - 0.15), t(FACE), 0, t(w + 0.3), t(PORCH + 0.05 - FACE), t(FOOT), t(0.02), "stone_cool", stage=0.05, tint=0.55)
    b.solid("steps", t(STEPS[0]), t(PORCH + 0.05), 0, t(STEPS[1]), t(PORCH + 0.3), t(0.2), block="porch")
    b.cbox(t(STEPS[0]), t(PORCH + 0.05), 0, t(STEPS[1] - STEPS[0]), t(0.25), t(0.2), t(0.015), "stone_cool", stage=0.06,
           tint=0.45)


def entablature(b, z_col, z_top, rng):
    """The Doric columns on the porch to z_col, the architrave and the frieze of triglyphs over them to z_top, the
    side beams back to the wall, the ceiling."""
    x, _, w, _ = HOUSE
    for cx in COLS:
        D.doric_column(b, cx, COL_Y, FOOT, z_col - FOOT, radius=COL_R, stage=0.45)
    za = z_col + 0.2  # the architrave's top
    yb = COL_Y - 0.25
    b.solid("architrave", t(x), t(yb), t(z_col), t(x + w), t(PORCH), t(z_top), block="porch")
    b.box(t(x), t(yb), t(z_col), t(w), t(PORCH - yb), t(0.2), "stone_cool", stage=0.5, tint=0.6)
    if b.detail:
        n = 9
        span = (w - 0.2) / (n - 1)
        for i in range(n):
            fx = x + 0.1 + i * span - 0.09
            for g in range(3):
                b.box(t(fx + g * 0.065), t(PORCH - 0.04), t(za), t(0.05), t(0.04), t(z_top - za - 0.05), "stone_cool",
                      stage=0.52, tint=0.5)
            if i < n - 1:
                b.box(t(fx + 0.2), t(PORCH - 0.02), t(za + 0.02), t(span - 0.22), t(0.02), t(z_top - za - 0.09), "blue_paint",
                      stage=0.52, tint=0.4)
        b.box(t(x), t(yb), t(za), t(w), t(PORCH - 0.04 - yb), t(z_top - za - 0.05), "stone_cool", stage=0.51, tint=0.55)
        b.box(t(x - 0.03), t(yb - 0.03), t(z_top - 0.05), t(w + 0.06), t(PORCH + 0.03 - yb + 0.03), t(0.05), "stone_cool",
              stage=0.53, tint=0.62)
    else:
        b.box(t(x), t(yb), t(za), t(w), t(PORCH - yb), t(z_top - za), "stone_cool", stage=0.52, tint=0.55)
    for sx in (x, x + w - THICK):
        b.solid("porch side beam", t(sx), t(FACE), t(z_col), t(sx + THICK), t(yb), t(z_top), block="porch")
        b.box(t(sx), t(FACE), t(z_col), t(THICK), t(yb - FACE), t(z_top - z_col), "stone_cool", stage=0.5, tint=0.55)
    b.solid("porch ceiling", t(x + THICK), t(FACE), t(z_top - 0.1), t(x + w - THICK), t(yb), t(z_top), block="porch")
    b.box(t(x + THICK), t(FACE), t(z_top - 0.1), t(w - 2 * THICK), t(yb - FACE), t(0.1), "dark_wood", stage=0.55, tint=0.45)


def residence(b, rng, room):
    """Level 1: one storey under a roof along x, a red frieze under the eaves."""
    x, y, w, d = HOUSE
    ground(b, rng, room)
    door_steps(b)
    frieze(b, FOOT + G_H - 0.3)
    ridge = D.tiled_roof(b, x, y, w, d, FOOT + G_H, 1.25, rng, along_x=True, overhang=0.34, antefix=True, gable="stone_cool")
    D.chimney_pot(b, x + w - 1.0, y + d / 2, ridge(x + w - 1.0), rng, scale=1.2)
    if b.detail:
        D.acroteria(b, x, y, w, d, FOOT + G_H, 1.25 * D.ROOF_STEEP, 0.34, size=0.45)
    return FACE + 0.5, ridge(x + w / 2)


def mansion(b, rng, room):
    """Level 2: one storey and its porch under one roof along y, the gable over the porch a pediment."""
    x, y, w, d = HOUSE
    ground(b, rng, room)
    porch_floor(b)
    z_top = FOOT + G_H
    entablature(b, z_top - 0.45, z_top, rng)
    frieze(b, z_top - 0.3, meander=False)
    rise = 2.0
    ridge = D.tiled_roof(b, x, y, w, PORCH - y, z_top, rise, rng, along_x=False, overhang=0.34, antefix=True,
                         gable="stone_cool")
    D.chimney_pot(b, x + w / 2, y + 1.0, ridge(y + 1.0), rng, scale=1.2)
    if b.detail:  # palmettes on the pediment's apex and corners, front and back
        apex = z_top + rise * D.ROOF_STEEP + 0.06
        for gy, side in ((PORCH + 0.34 + 0.02, 1), (y - 0.34 - 0.02, -1)):
            D.palmette(b, (x + w / 2, gy, apex), True, side, 0.5)
            for gx in (x - 0.34, x + w + 0.34):
                D.palmette(b, (gx, gy, z_top + 0.02), True, side, 0.3)
    return PORCH + 0.3, ridge(y + d / 2)


def manor(b, rng, room, upper_h):
    """Levels 3 and 4: two storeys, the red frieze with its key between them, the porch under a lean-to roof
    below the upper windows, a cornice under the eaves."""
    x, y, w, d = HOUSE
    ground(b, rng, room)
    zu = FOOT + G_H
    room(b, rng, x, y, w, d, zu, upper_h, thick=0.36, part="stone_cool", block=(0.5, 0.28), stage=(0.5, 0.68), ornate=True,
         windows=[("s", 0.9, 0.55, 0.95, 1.05), ("s", (w - 0.55) / 2, 0.55, 0.95, 1.05), ("s", w - 0.9 - 0.55, 0.55, 0.95, 1.05),
                  ("e", "mid", 0.55, 0.95, 1.0), ("w", "mid", 0.55, 0.95, 1.0), ("n", (w - 0.55) / 2, 0.55, 0.95, 1.0)])
    frieze(b, zu - 0.08)
    porch_floor(b)
    entablature(b, 3.0, 3.42, rng)
    D.shed_roof(b, x, FACE, w, PORCH - FACE, 3.47, 4.05, rng, falls="s", overhang=0.12, gable="stone_cool",
                stage=(0.62, 0.7), antefix=True, group="porch")
    zr = zu + upper_h
    if b.detail:
        D.cornice(b, x, y, w, d, zr - 0.15, part="stone_cool", stage=0.66)
    ridge = D.tiled_roof(b, x, y, w, d, zr, 1.25, rng, along_x=True, overhang=0.34, antefix=True, gable="stone_cool")
    D.chimney_pot(b, x + w - 1.0, y + d / 2, ridge(x + w - 1.0), rng, scale=1.25)
    if b.detail:
        D.acroteria(b, x, y, w, d, zr, 1.25 * D.ROOF_STEEP, 0.34, size=0.5)
        for i, at in enumerate((0.9, (w - 0.55) / 2, w - 0.9 - 0.55)):
            D.flower_box(b, x + at - 0.03, FACE, zu + 0.93, 0.61, rng, name="flower box %d" % (i + 1))
    return PORCH + 0.3, ridge(x + w / 2)


# --- the goods ----------------------------------------------------------------------------------------------

@D.finishing  # goods come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def goods(b, rng, level):
    """The goods the family keeps, west of the door (they hide nothing of it from the camera): on the porch from
    the mansion up, before the house at the residence; armour on a stand at the porch's east end, wine amphorae."""
    z = FOOT if level >= 2 else 0.0
    yb, yf = (4.5, 4.92) if level >= 2 else (4.6, 5.0)
    with D.goods(b, "olive_oil"):
        D.pithos(b, 1.6, yb, scale=0.55, rng=rng, z=z, lid=True)
    with D.goods(b, "food"):
        D.basket(b, 2.15, yf, "figs", scale=0.55, rng=rng, z=z)
    with D.goods(b, "fleece"):
        D.wool_bale(b, 2.6, yf, scale=0.55, rng=rng, z=z)
    if level >= 3:
        with D.goods(b, "wine"):
            D.amphora(b, 2.1, yb, scale=0.6, rng=rng, z=z, name="wine 1")
            D.amphora(b, 2.55, yb, scale=0.6, rng=rng, z=z, name="wine 2")
    if level >= 2:
        armour(b, 6.05, 4.62)


def armour(b, x, y):
    """A hoplite's panoply on a stand: a post on a cross foot, the cuirass on its bar, the crested helmet over it,
    the round shield leaning against its foot."""
    import bo_market as M
    z = FOOT
    with D.goods(b, "armor"):
        b.prop("armour stand", t(x - 0.42), t(y - 0.2), t(z), t(x + 0.42), t(y + 0.32), t(z + 2.1))
        b.box(t(x - 0.25), t(y - 0.04), t(z), t(0.5), t(0.08), t(0.06), "dark_wood", stage=0.95)
        b.box(t(x - 0.04), t(y - 0.2), t(z), t(0.08), t(0.4), t(0.06), "dark_wood", stage=0.95)
        b.box(t(x - 0.03), t(y - 0.03), t(z), t(0.06), t(0.06), t(1.55), "dark_wood", stage=0.95)
        b.box(t(x - 0.13), t(y - 0.025), t(z + 1.28), t(0.26), t(0.05), t(0.05), "dark_wood", stage=0.95)
        M._cuirass(b, x, y, z + 0.84, 0.55)
        M._helmet(b, x, y, z + 1.38, 0.5, crest="scarlet_cloth")
        M._shield(b, (x + 0.05, y + 0.2, z + 0.36), (0.1, 1.0, 0.3), 0.45)


# --- the estate's stable ------------------------------------------------------------------------------------

def stable(b, rng):
    """A stable in the south-east corner: walls of stone north and west, a lean-to roof of tiles falling south on
    two posts, open to the south and the east (the camera); a stone floor; a hay rack along its back wall; the
    family's horse in it, its head to the east."""
    import bo_ranch as RA
    x0, y0, x1, y1 = STABLE
    th = 0.24
    D.footing(b, x0, y0, x1 - x0, th, h=0.2, rng=rng, group="stable")
    D.footing(b, x0, y0 + th, th, y1 - y0 - th, h=0.2, rng=rng, group="stable")
    wh = 3.0
    D.brick_wall(b, D.Wall(x0, y0, x1 - x0, "x", 0.2, wh, th), rng, part="stone_cool", block=(0.5, 0.28), stage=(0.08, 0.5),
                 both=True, group="stable")
    D.brick_wall(b, D.Wall(x0, y0 + th, y1 - y0 - th, "y", 0.2, 2.25, th), rng, part="stone_cool", block=(0.5, 0.28),
                 stage=(0.08, 0.5), both=True, group="stable")
    b.cbox(t(x0 - 0.02), t(y0 - 0.02), t(0.2 + wh), t(x1 - x0 + 0.04), t(th + 0.04), t(0.06), t(0.01), "marble", stage=0.5,
           tint=0.55)  # the back wall's coping
    D.workshop_floor(b, x0 + th, y0 + th, x1, y1, rng)
    for i, (px, py) in enumerate(((6.25, 7.42), (7.42, 7.42), (7.42, 6.6))):
        b.solid("post %d" % i, t(px - 0.08), t(py - 0.08), 0, t(px + 0.08), t(py + 0.08), t(2.55), block="stable")
        b.cbox(t(px - 0.12), t(py - 0.12), 0, t(0.24), t(0.24), t(0.14), t(0.01), "stone_cool", stage=0.3, tint=0.45)
        b.log((t(px), t(py), t(0.14)), (t(px), t(py), t(2.55)), t(0.07), sides=10 if b.detail else 5, stage=0.5)
    b.box(t(x0 + th), t(7.42 - 0.07), t(2.4), t(7.5 - x0 - th), t(0.14), t(0.16), "dark_wood", stage=0.55)  # the beams
    b.box(t(7.42 - 0.07), t(y0 + th), t(2.4), t(0.14), t(7.42 - y0 - th), t(0.16), "dark_wood", stage=0.55)
    b.solid("stable beams", t(x0 + th), t(y0 + th), t(2.4), t(7.5), t(7.5), t(2.56), block="stable")
    D.shed_roof(b, x0, y0 + th, x1 - x0, y1 - y0 - th, 2.56, 2.98, rng, falls="s", overhang=0.1, gable="stone_cool",
                stage=(0.62, 0.7), antefix=True, group="stable")
    with b.raised(t(D.FLOOR)):
        RA.hay_rack(b, rng, x=6.2, y=y0 + th + 0.36, name="hay rack", along="x")
        with D.goods(b, "horses"):
            hx, hy = 6.2, 6.98
            b.prop("horse", t(5.35), t(hy - 0.3), 0, t(7.25), t(hy + 0.3), t(1.75))
            RA.horse(b, hx, hy, ang=0.0, s=0.95, coat="horse_grey", mane="horse_grey")


# --- the pergola --------------------------------------------------------------------------------------------

@makes("plant", "food")
@D.finishing
def pergola(b, rng):
    """A vine on a frame over the path from the porch to the gate: four posts, two beams along the path, rafters
    across, the vine twisting up the north-west post, its leaves over the top, bunches of grapes hanging through."""
    x0, y0, x1, y1 = PERGOLA
    z = 2.35
    posts = [(x0, y0), (x1, y0), (x0, y1), (x1, y1)]
    for i, (px, py) in enumerate(posts):
        b.prop("pergola post %d" % i, t(px - 0.06), t(py - 0.06), 0, t(px + 0.06), t(py + 0.06), t(z))
        b.log((t(px), t(py), 0), (t(px), t(py), t(z)), t(0.05), sides=10 if b.detail else 5, stage=0.85)
    b.prop("pergola", t(x0 - 0.06), t(y0 - 0.12), t(z), t(x1 + 0.06), t(y1 + 0.12), t(z + 0.25))
    for px in (x0, x1):
        b.log((t(px), t(y0 - 0.1), t(z + 0.04)), (t(px), t(y1 + 0.1), t(z + 0.04)), t(0.045), sides=8 if b.detail else 4,
              stage=0.86)
    n = 6
    for i in range(n):
        py = y0 + (y1 - y0) * i / (n - 1)
        b.log((t(x0 - 0.05), t(py), t(z + 0.1)), (t(x1 + 0.05), t(py), t(z + 0.1)), t(0.025), sides=6 if b.detail else 3,
              stage=0.87)
    if not b.detail:
        b.box(t(x0), t(y0 - 0.05), t(z + 0.13), t(x1 - x0), t(y1 - y0 + 0.1), t(0.08), "leaves", stage=0.9)
        return
    trunk = [(x0 + 0.06 * math.cos(k * 1.3), y0 + 0.06 * math.sin(k * 1.3), 0.02 + (z - 0.02) * k / 9) for k in range(10)]
    b.tube_path(_T(trunk), t(0.022), "bark", sides=6, stage=0.88)
    for _ in range(170):
        lx, ly = rng.uniform(x0 + 0.02, x1 - 0.02), rng.uniform(y0, y1)
        lz = z + rng.uniform(0.14, 0.2)
        tip = (lx + rng.uniform(-0.08, 0.08), ly + rng.uniform(-0.08, 0.08), lz + rng.uniform(-0.02, 0.03))
        b.strand((t(lx), t(ly), t(lz)), tuple(t(v) for v in tip), t(rng.uniform(0.08, 0.11)), "leaves", stage=0.92,
                 tint=rng.uniform(0.2, 0.9))
    for _ in range(9):
        gx, gy = rng.choice((rng.uniform(x0 + 0.1, x0 + 0.3), rng.uniform(x1 - 0.3, x1 - 0.1))), rng.uniform(y0 + 0.1, y1 - 0.1)
        b.lathe(t(gx), t(gy), t(z - 0.02), [(t(0.005), 0), (t(0.035), t(0.03)), (t(0.045), t(0.08)), (t(0.01), t(0.11))],
                "grape", sides=8, stage=0.92, tint=0.3, smooth=2, shape=lambda a: 1.0 + 0.15 * abs(math.sin(3 * a)))


# --- the stories --------------------------------------------------------------------------------------------

@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    {"athlete": palaestra, "merchant": sail, "priest": shrine}[name](b, rng)


@makes("hide")
def palaestra(b, rng):
    """The athlete's family: a little palaestra of sand in a stone curb; a marble threshold to throw from with a
    bronze discus on it and another leaning on its end; two javelins stuck slanting in the sand; a pair of
    jumping weights; a stand with a strigil and an oil flask hung from its bar."""
    x0, y0, x1, y1 = STORY
    x0 += 0.1
    b.solid("palaestra", t(x0), t(y0), 0, t(x1), t(y1), t(0.1))
    for (bx, by, sx, sy) in ((x0, y0, x1 - x0, 0.12), (x0, y1 - 0.12, x1 - x0, 0.12), (x0, y0 + 0.12, 0.12, y1 - y0 - 0.24),
                             (x1 - 0.12, y0 + 0.12, 0.12, y1 - y0 - 0.24)):
        b.solid("curb", t(bx), t(by), 0, t(bx + sx), t(by + sy), t(0.12))
        b.cbox(t(bx), t(by), 0, t(sx), t(sy), t(0.12), t(0.012), "stone_cool", stage=0.3, tint=0.5)
    b.box(t(x0 + 0.12), t(y0 + 0.12), 0, t(x1 - x0 - 0.24), t(y1 - y0 - 0.24), t(0.1), "sand", stage=0.32, tint=0.55)
    zs = 0.1
    # The throwing threshold (the balbis), a discus lying on it.
    tx0, ty0 = 0.85, 7.0
    b.prop("balbis", t(tx0), t(ty0), t(zs), t(tx0 + 0.7), t(ty0 + 0.3), t(zs + 0.08))
    b.cbox(t(tx0), t(ty0), t(zs), t(0.7), t(0.3), t(0.05), t(0.01), "marble", stage=0.9, tint=0.6)
    sides = 20 if b.detail else 8
    b.lathe(t(tx0 + 0.25), t(ty0 + 0.15), t(zs + 0.05), [(t(0.11), 0), (t(0.105), t(0.012)), (t(0.06), t(0.025)),
                                                          (t(0.0), t(0.028))], "bronze", sides=sides, stage=0.93, tint=0.6)
    # A second discus on a small stone stand by the threshold.
    sx, sy = 1.85, 7.15
    b.prop("discus stand", t(sx - 0.15), t(sy - 0.12), t(zs), t(sx + 0.15), t(sy + 0.12), t(zs + 0.62))
    b.cbox(t(sx - 0.1), t(sy - 0.08), t(zs), t(0.2), t(0.16), t(0.38), t(0.01), "marble", stage=0.9, tint=0.5)
    import bo_sculpt as K
    K.revolve(b, (sx, sy, zs + 0.38 + 0.115), (0.0, 1.0, 0.0), [(0.0, -0.014), (0.06, -0.012), (0.11, -0.003), (0.11, 0.003),
                                                               (0.06, 0.012), (0.0, 0.014)], "bronze", sides=sides,
              stage=0.93, tint=0.5)
    # Two javelins stuck slanting in the sand, their bronze points in it.
    for k, (jx, jy, lean) in enumerate(((2.1, 6.45, 0.25), (2.5, 6.5, 0.15))):
        top = (jx + lean, jy - 0.35, zs + 1.85)
        b.prop("javelin %d" % k, t(min(jx, top[0]) - 0.04), t(top[1] - 0.04), t(zs), t(max(jx, top[0]) + 0.04),
               t(jy + 0.04), t(top[2] + 0.03))
        b.log((t(jx), t(jy), t(zs - 0.04)), tuple(t(v) for v in top), t(0.012), sides=6 if b.detail else 3, stage=0.93,
              tint=0.6)
        if b.detail:  # the thong for the fingers, a third up the shaft
            f = 0.55
            b.tube_path(_T([(jx + (top[0] - jx) * f, jy + (top[1] - jy) * f, zs + (top[2] - zs) * f + dz) for dz in (0, 0.05)]),
                        t(0.017), "hide", sides=6, stage=0.94, tint=0.4)
    # The jumping weights (halteres): two curved stones lying side by side.
    for k, hy in enumerate((6.35, 6.55)):
        hx = 1.2
        b.prop("weight %d" % k, t(hx - 0.13), t(hy - 0.06), t(zs), t(hx + 0.13), t(hy + 0.06), t(zs + 0.08))
        K.blob(b, (hx, hy, zs + 0.04), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda u, v, w: 1.0 / math.sqrt((u / 0.12) ** 2 + (v / 0.04) ** 2 + (w / 0.05) ** 2) *
               (1.0 - 0.25 * math.exp(-(u / 0.04) ** 2)), "stone", rings=6 if b.detail else 3, segs=10 if b.detail else 5,
               stage=0.93, tint=0.4 + 0.1 * k)
    # The stand: two posts and a bar, a bronze strigil and a little oil flask on cords from it.
    px0, px1, py = 0.8, 1.55, 6.12
    b.prop("strigil stand", t(px0 - 0.04), t(py - 0.05), t(zs), t(px1 + 0.04), t(py + 0.05), t(zs + 1.45))
    for px in (px0, px1):
        b.log((t(px), t(py), t(zs)), (t(px), t(py), t(zs + 1.4)), t(0.03), sides=8 if b.detail else 4, stage=0.9)
    b.log((t(px0 - 0.03), t(py), t(zs + 1.37)), (t(px1 + 0.03), t(py), t(zs + 1.37)), t(0.025), sides=8 if b.detail else 4,
          stage=0.9)
    if b.detail:
        for cx, drop in ((1.0, 0.25), (1.3, 0.2)):
            b.tube_path(_T([(cx, py, zs + 1.345), (cx, py, zs + 1.35 - drop)]), t(0.004), "rope", sides=4, stage=0.94)
        b.tube_path(_T([(1.0, py, zs + 1.1), (1.0, py + 0.03, zs + 0.98), (1.02, py + 0.05, zs + 0.9), (1.05, py + 0.04, zs + 0.86)]),
                    t(0.012), "bronze", sides=6, stage=0.94, tint=0.55)  # the strigil's handle and curved blade
        b.lathe(t(1.3), t(py), t(zs + 1.03), [(t(0.0), 0), (t(0.045), t(0.02)), (t(0.05), t(0.06)), (t(0.02), t(0.1)),
                                                (t(0.012), t(0.13)), (t(0.025), t(0.14))], "roof_tile", sides=12, stage=0.94,
                tint=0.4, smooth=1)  # the aryballos


@makes("cloth", "oil", "wine")
def sail(b, rng):
    """The sea merchant's family: an old sail spread on four masts as an awning, linen with a saffron band and a
    yard along its north edge; under it transport amphorae standing in rings of stones and lying on a rack; a
    stone anchor with its rope against a mast."""
    x0, y0, x1, y1 = 0.7, 6.05, 2.75, 7.4
    zn, zs = 2.6, 2.15  # the masts' tops, north and south; the sail lies on them
    masts = ((x0, y0, zn), (x1, y0, zn), (x0, y1, zs), (x1, y1, zs))
    for i, (mx, my, mz) in enumerate(masts):
        b.prop("mast %d" % i, t(mx - 0.06), t(my - 0.06), 0, t(mx + 0.06), t(my + 0.06), t(zs - 0.15))
        b.log((t(mx), t(my), 0), (t(mx), t(my), t(mz)), t(0.045), sides=10 if b.detail else 5, stage=0.86)
    b.log((t(x0 - 0.1), t(y0), t(zn + 0.04)), (t(x1 + 0.1), t(y0), t(zn + 0.04)), t(0.04), sides=8 if b.detail else 4,
          stage=0.87)  # the yard
    b.log((t(x0), t(y1), t(zs + 0.03)), (t(x1), t(y1), t(zs + 0.03)), t(0.025), sides=6 if b.detail else 3, stage=0.87)
    b.prop("sail", t(x0), t(y0), t(zs - 0.15), t(x1), t(y1), t(zn + 0.1))
    nu = 10 if b.detail else 3
    bands = ((0.0, 0.42, "linen"), (0.42, 0.58, "saffron_cloth"), (0.58, 1.0, "linen"))
    for a0, a1, part in bands:
        def fn(u, v, a0=a0, a1=a1):
            f = a0 + (a1 - a0) * v
            px = x0 + (x1 - x0) * u
            py = y0 + (y1 - y0) * f
            sag = 0.14 * math.sin(math.pi * f) * (0.6 + 0.4 * math.sin(math.pi * u))
            return (t(px), t(py), t(zn + 0.1 + (zs + 0.08 - zn - 0.1) * f - sag))
        b.roof_surface(fn, nu, 3 if b.detail else 1, part, block="sail", stage=0.92, tint=0.6)
    # Transport amphorae standing in their rings of stones.
    for k, (ax, ay) in enumerate(((1.0, 6.4), (1.45, 6.4), (1.0, 6.8), (1.45, 6.8))):
        D.amphora(b, ax, ay, scale=0.6, rng=rng, name="amphora %d" % k)
    # A rack of two rails on posts, three lying in it, their toes to the west.
    import bo_market as M
    rx0, rx1, ry = 1.85, 2.6, 6.75
    b.prop("amphora rack", t(rx0), t(ry - 0.3), 0, t(rx1), t(ry + 0.3), t(0.62))
    for x in (rx0 + 0.04, rx1 - 0.04):
        for oy in (-0.12, 0.12):
            b.box(t(x - 0.03), t(ry + oy - 0.03), 0, t(0.06), t(0.06), t(0.4), "wood", stage=0.6, tint=0.45)
    for oy in (-0.12, 0.12):
        b.box(t(rx0), t(ry + oy - 0.025), t(0.36), t(rx1 - rx0), t(0.05), t(0.05), "wood", stage=0.61)
    for k in range(2):
        M.amphora(b, "wine" if k else "olive_oil", (rx1 - 0.08, ry - 0.11 + 0.22 * k, 0.44), (-1.0, 0.0, 0.08), 0.44,
                  0.45 + 0.15 * k)
    # The stone anchor: a slab with a hole for its rope, leaning on the south-west mast.
    ax, ay = x0 + 0.08, y1 - 0.25
    b.prop("anchor", t(ax - 0.02), t(ay - 0.2), 0, t(ax + 0.16), t(ay + 0.2), t(0.6))
    b.obox((t(ax + 0.07), t(ay), t(0.27)), (0, t(0.17), 0), (t(0.02), 0, t(0.26)), (t(0.05), 0, 0), "stone", stage=0.93,
           tint=0.4)
    if b.detail:
        b.tube_path(_T([(ax + 0.12, ay, 0.45), (ax + 0.1, ay, 0.62), (x0 + 0.04, ay + 0.2, 0.9)]), t(0.012), "rope", sides=5,
                    stage=0.94)


@makes("fire", "plant", "soil")
def shrine(b, rng):
    """The priestly family: a little altar of stone with a marble top, a bronze bowl and embers on it, a wreath
    round it; a tall bronze incense burner; a bay laurel in its pot; by the gate a herm, a marble pillar with a
    bearded head facing the road."""
    import bo_growers as GR
    import bo_palace as P
    ax, ay = 1.35, 6.85  # before the laurel, seen from the camera
    GR._altar(b, ax, ay)
    b.prop("offering bowl", t(ax + 0.06), t(ay + 0.06), t(0.78), t(ax + 0.3), t(ay + 0.3), t(0.9))
    b.lathe(t(ax + 0.18), t(ay + 0.18), t(0.78), [(t(0.04), 0), (t(0.11), t(0.05)), (t(0.12), t(0.07)), (t(0.1), t(0.07))],
            "bronze", sides=18 if b.detail else 6, stage=0.95)
    if b.detail:
        with b.making("fire"):
            for k in range(4):
                b.cbox(t(ax + 0.35 + 0.03 * (k % 2)), t(ay + 0.08 + 0.06 * k), t(0.78), t(0.04), t(0.04), t(0.02), t(0.006),
                       "embers", stage=0.96, tint=(0.3, 0.7)[k % 2])
        pts = [(ax - 0.035 + 0.57 * f, ay + 0.395, 0.66 + 0.03 * math.sin(math.pi * f * 4)) for f in [i / 12 for i in range(13)]]
        b.tube_path(_T(pts), t(0.02), "leaves", sides=5, stage=0.95, tint=0.5)  # the wreath on its south face
    # The incense burner: a tripod foot, a slender stem, a little bowl with a lid.
    ix, iy = 2.2, 6.65
    b.prop("incense burner", t(ix - 0.14), t(iy - 0.14), 0, t(ix + 0.14), t(iy + 0.14), t(1.15))
    b.lathe(t(ix), t(iy), 0, [(t(0.13), 0), (t(0.12), t(0.03)), (t(0.05), t(0.07)), (t(0.018), t(0.12)), (t(0.016), t(0.95)),
                              (t(0.07), t(0.99)), (t(0.08), t(1.05)), (t(0.06), t(1.08)), (t(0.03), t(1.12)), (t(0.0), t(1.14))],
            "bronze", sides=14 if b.detail else 5, stage=0.94, tint=0.5, smooth=1)
    P.bay(b, rng, 0.95, 6.35, z=0.0, h=1.7, name="laurel")
    herm(b, 2.72, 7.28)


def herm(b, x, y, z=0.0, yaw=0.55):
    """A bearded head of marble (common knowledge: the herms at the doors and crossroads of Athens) on a pedestal
    built as the altars are (bo_growers._altar; owner 2026-12-05: "zastąpić cały blok takim jakiego używaliśmy do
    ołtarzy"): a stone base, a die of blue-grey stone, a marble top; on it a round foot and the neck rising into the
    head (owner 2026-12-05: "popraw połączenie szyi z popiersiem"), the head facing the road."""
    zt = z + 1.02  # the pedestal's top
    c, s = math.cos(yaw), math.sin(yaw)
    hz = zt + 0.24  # the head's middle
    b.prop("herm", t(x - 0.25), t(y - 0.25), t(z), t(x + 0.25), t(y + 0.25), t(hz + 0.18))
    b.cbox(t(x - 0.24), t(y - 0.24), t(z), t(0.48), t(0.48), t(0.14), t(0.015), "stone", stage=0.88, tint=0.5)
    b.cbox(t(x - 0.2), t(y - 0.2), t(z + 0.14), t(0.4), t(0.4), t(zt - z - 0.22), t(0.015), "stone_cool", stage=0.89, tint=0.55)
    b.cbox(t(x - 0.23), t(y - 0.23), t(zt - 0.08), t(0.46), t(0.46), t(0.08), t(0.012), "marble", stage=0.9, tint=0.6)
    nx, ny = x - 0.02 * s, y - 0.02 * c  # the neck a little behind the head's middle, clear of the beard
    b.lathe(t(nx), t(ny), t(zt), [(t(0.085), 0), (t(0.085), t(0.025)), (t(0.068), t(0.04)), (t(0.056), t(0.07)),
                                  (t(0.052), t(hz - zt - 0.04)), (t(0.0), t(hz - zt - 0.03))], "marble",
            sides=16 if b.detail else 6, stage=0.9, tint=0.6)
    if not b.detail:
        b.lathe(t(x), t(y), t(hz - 0.13), [(t(0.05), 0), (t(0.1), t(0.06)), (t(0.11), t(0.15)), (t(0.08), t(0.24)),
                                            (t(0.0), t(0.27))], "marble", sides=8, stage=0.9, tint=0.6)
        return
    import bo_hermes as HE
    import bo_palace as P
    hs = 0.92
    fr = HE.Frame(x, y, hz - 1.685 * hs, hs, yaw)
    face = fr.vec(HE._norm((0.0, 0.97, 0.12)))
    hf = HE.HeadFrame(fr, fr((0.0, 0.0, 1.685)), face, (0.0, 0.0, 1.0))
    P.head_mesh(b, hf(0.0, 0.0, 0.0), hf.ra, hf.ua, hf.fa, lambda u_, v_, w_: P.founder_head(u_, v_, w_, hs), "marble", 0.62)


# --- the vacant plot ----------------------------------------------------------------------------------------

@makes("plant", "soil")
def vacant(b, rng):
    """The plot waiting for a family: the balustrade and the cypresses already there, the house's socle laid,
    ashlars of blue-grey stone stacked by it, each on two below; the gate and the path."""
    x, y, w, d = HOUSE
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=FOOT, rng=rng)
    path(b, FACE + 0.1)
    # The stack of ashlars in the south-east corner: three courses, each block on two under it.
    g = random.Random(_key(b) + " stack")
    sx0, sy0 = 5.3, 6.2
    bw, bd, bh = 0.6, 0.38, 0.3
    b.solid("ashlars", t(sx0), t(sy0), 0, t(sx0 + 4 * bw + 0.06), t(sy0 + 2 * bd + 0.04), t(3 * bh))
    for course, n in enumerate((4, 3, 2)):
        for row in range(2 if course < 2 else 1):
            for k in range(n):
                bx = sx0 + course * bw / 2 + k * bw + g.uniform(-0.01, 0.01)
                by = sy0 + row * (bd + 0.02) + (bd / 2 if course == 2 else 0) + g.uniform(-0.01, 0.01)
                b.cbox(t(bx + 0.01), t(by), t(course * bh), t(bw - 0.02), t(bd), t(bh), t(0.015), "stone_cool", stage=0.5,
                       tint=g.uniform(0.4, 0.65))
    # Two more ashlars on the socle, set out where the wall will rise.
    for k, bx in enumerate((2.0, 4.9)):
        b.prop("ashlar %d" % k, t(bx), t(1.0), t(FOOT), t(bx + bw), t(1.0 + bd), t(FOOT + bh))
        b.cbox(t(bx), t(1.0), t(FOOT), t(bw), t(bd), t(bh), t(0.015), "stone_cool", stage=0.5, tint=0.5)


# --- the whole ----------------------------------------------------------------------------------------------

def build(b, rng, level, story_name, room):
    enclosure(b, rng, horse_gate=level == 4)
    cypresses(b, rng)
    if level == 0:
        vacant(b, rng)
        east_garden(b, rng, True)  # the stack of ashlars in the bed's place
        D.grass(b, rng, 70)
        b.scaffold(height=t(1.0))
        return
    if level == 1:
        y_path, top = residence(b, rng, room)
    elif level == 2:
        y_path, top = mansion(b, rng, room)
    else:
        y_path, top = manor(b, rng, room, 2.7 if level == 3 else 3.0)
    path(b, y_path)
    if level >= 3:
        pergola(b, rng)
    if level == 4:
        stable(b, rng)
    east_garden(b, rng, level == 4)
    goods(b, rng, level)
    story(b, rng, story_name)
    D.grass(b, rng, 60)
    b.scaffold(height=t(top + 0.3))
