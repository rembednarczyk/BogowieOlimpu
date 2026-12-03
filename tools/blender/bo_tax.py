"""The tax office (Z:96; docs/gameplay/08-administracja-finanse.md; docs/STYL-BUDOWLI.md ch. 50).

Mechanics unchanged (data/buildings.json, data/building_stats.json, data/walkers.json): 2x2 by a road, only with a
palace in the city, 8 workers, a risk of fire, a poor neighbour (appeal -4, range 2); its clerks roam (35 tiles) and
register the houses they pass, which then pay their tax each month; Hades sanctifies it (houses near it pay more).
Pattern (S-008, eZeus buildings/etaxoffice.cpp, analysis only): one image of the office and a work overlay.
Our own (common knowledge of Greek public offices, no shapes taken): the Athenian receivers of public money
weighed and counted it on a balance and a counting board (the Salamis tablet: a marble slab ruled in columns,
pebbles laid on it), kept the lists of who owes on whitened boards (leukomata) and the money in an iron-bound
chest; Plouton, Hades as the giver of wealth, with a horn of plenty.

The office (4 x 4 m, x east, y south, the camera from the south-east): a small house of blue-grey ashlar (public
buildings, ch. 2) under slate-blue tiles, its gable south as a temple's: a porch between the side walls drawn out
as antae, two small Ionic columns (bo_palace.ionic, the palace's order) under a beam with a painted key, a bronze
coin in the pediment, gilt acroteria; under the porch the clerks' table with wax tablets and a bench. In the yard
east of the path the balance of the office, a beam on a wooden frame weighing the coins against bronze weights
(the work loop: it swings and settles), the chest of coins open by it; the story west of the path.
"""
import math
import random

import bo_detail as D
import bo_growers as GR
import bo_letters as L
import bo_palace as P
import bo_sculpt as K
from bo_detail import t

BASE = 0.3  # the floor of the house and the porch
HALL = (0.45, 0.3, 3.1, 1.4)  # the house's walls (m): x, y, w, d
THICK = 0.34
WALL_H = 2.2
TOP = BASE + WALL_H  # the walls' and the beam's top
BEAM = 0.3  # the porch beam's height
FRONT = 2.6  # the porch's front (the beam's face, the gable over it)
COL_Y, COL_R = 2.42, 0.12
DOOR_W, DOOR_H = 0.8, 1.75
RISE = 0.55
OVER = 0.25
PATH = (1.7, 2.3)
FLOOR_Y = 2.68  # the porch floor's south edge
BAL = (3.2, 3.15)  # the balance's pivot (x, y); its beam along x
BAL_Z = 1.4
ARM = 0.42
PAN_DROP = 0.6
POSTS = (2.52, 3.88)
CHEST = (2.55, 3.5, 3.1, 3.86)
PERIOD = 4.0
STORIES = {"abacus": "liczydło: kamienny stół rachunkowy z liniami i kamykami, miska żetonów",
           "boards": "tablice: bielone deski z rejestrem domów pod daszkiem z deski",
           "plouton": "ołtarzyk Hadesa-Plutona: ołtarz z brązowym rogiem obfitości, z którego sypią się monety, cyprys"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def roof_shape():
    """The span, the actual rise and the bow of the roof (bo_palace.roof_shape with this roof's eaves)."""
    x, y, w, d = HALL
    room = min(x, y, 4.0 - (x + w), 4.0 - FRONT) - 0.02
    ov = max(OVER, min(D.EAVE, room))
    span = (w + 2 * ov) / 2
    rr = RISE * D.ROOF_STEEP
    return ov, span, rr, 0.075 * math.hypot(span, rr)


def gable_z(dist):
    """The height of the walled gable's edge `dist` (m) from the ridge's line."""
    ov, span, rr, curve = roof_shape()
    return P._gable_z(span, rr, curve, TOP + D.ROOF_BED, dist)


def house(b, rng, room):
    """The house, its porch in antis and the roof with its pediment south."""
    x, y, w, d = HALL
    hy = y + d
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="stone_cool", block=(0.45, 0.26),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)],
         windows=[("e", "mid", 0.32, 1.05, 0.42), ("w", "mid", 0.32, 1.05, 0.42)], wreath=True, ornate=True)
    # The porch floor, its steps and the antae: the side walls drawn out to the front.
    b.solid("porch floor", t(x - 0.05), t(hy + 0.05), 0, t(x + w + 0.05), t(FLOOR_Y), t(BASE), block="porch")
    b.cbox(t(x - 0.05), t(hy + 0.05), 0, t(w + 0.1), t(FLOOR_Y - hy - 0.05), t(BASE), t(0.02), "stone", stage=0.05, tint=0.55)
    b.solid("steps", t(PATH[0] - 0.1), t(FLOOR_Y), 0, t(PATH[1] + 0.1), t(FLOOR_Y + 0.2), t(0.15), block="porch")
    b.cbox(t(PATH[0] - 0.1), t(FLOOR_Y), 0, t(PATH[1] - PATH[0] + 0.2), t(0.2), t(0.15), t(0.015), "stone", stage=0.06,
           tint=0.45)
    anta_h = WALL_H - BEAM
    for wall in (D.Wall(x, hy, FRONT - hy, "y", BASE, anta_h, THICK),
                 D.Wall(x + w, hy, FRONT - hy, "y", BASE, anta_h, THICK, outward=-1)):
        D.brick_wall(b, wall, rng, part="stone_cool", stage=(0.08, 0.5), block=(0.45, 0.26), group="porch")
    for ax in (x, x + w - THICK):  # the antae's capitals: a marble band at their heads
        b.cbox(t(ax - 0.02), t(FRONT - 0.3), t(TOP - BEAM - 0.08), t(THICK + 0.04), t(0.32), t(0.08), t(0.01), "marble",
               stage=0.5, tint=0.65)
    inner = (x + THICK, x + w - THICK)
    bay = (inner[1] - inner[0]) / 3
    for cx in (inner[0] + bay, inner[1] - bay):
        P.ionic(b, cx, COL_Y, BASE, TOP - BEAM - BASE, COL_R, rng)
    # The beam over the columns and the antae, the side beams back to the house's front, the ceiling.
    b.solid("porch beam", t(x), t(COL_Y - 0.16), t(TOP - BEAM), t(x + w), t(FRONT), t(TOP), block="porch")
    b.cbox(t(x), t(COL_Y - 0.16), t(TOP - BEAM), t(w), t(FRONT - COL_Y + 0.16), t(BEAM), t(0.015), "stone_cool", stage=0.5,
           tint=0.55)
    b.box(t(x - 0.03), t(FRONT - 0.02), t(TOP - 0.07), t(w + 0.06), t(0.07), t(0.07), "marble", stage=0.52, tint=0.7)
    for sx in (x, x + w - THICK):
        b.solid("porch side beam", t(sx), t(hy), t(TOP - BEAM), t(sx + THICK), t(COL_Y - 0.16), t(TOP), block="porch")
        b.box(t(sx), t(hy), t(TOP - BEAM), t(THICK), t(COL_Y - 0.16 - hy), t(BEAM), "stone_cool", stage=0.5, tint=0.5)
    b.solid("porch ceiling", t(inner[0]), t(hy), t(TOP - 0.08), t(inner[1]), t(COL_Y - 0.16), t(TOP), block="porch")
    b.box(t(inner[0]), t(hy), t(TOP - 0.08), t(inner[1] - inner[0]), t(COL_Y - 0.16 - hy), t(0.08), "dark_wood", stage=0.55,
          tint=0.45)
    if b.detail:  # a painted key along the beam's face (ch. 2 point 3)
        D.meander(b, x + 0.1, FRONT + 0.005, w - 0.2, TOP - BEAM + 0.05, along_x=True, outward=1, unit=0.05, part="ochre",
                  stage=0.52)
    ov = roof_shape()[0]
    ridge = D.tiled_roof(b, x, y, w, FRONT - y, TOP, RISE, rng, along_x=False, overhang=OVER, antefix=True,
                         tiles="roof_slate", gable="stone_cool")
    pediment_coin(b, x + w / 2, FRONT)
    cx = x + w / 2
    P.gilt_palmette(b, (cx, FRONT + ov + 0.02, ridge(FRONT + ov) - 0.02), 0.42)
    P.gilt_palmette(b, (cx, y - ov - 0.02, ridge(y - ov) - 0.02), 0.32, side=-1)
    for cxp in (x - ov + 0.08, x + w + ov - 0.08):
        P.gilt_palmette(b, (cxp, FRONT + ov + 0.02, TOP + D.ROOF_BED + 0.02), 0.2)


def pediment_coin(b, cx, y_face):
    """A big bronze coin set in the pediment's middle, a gilt rim and boss on it: the office's sign."""
    r = 0.17
    zc = TOP + 0.36
    assert gable_z(r) > zc + r + 0.05, "the coin stands out of the gable"
    K.revolve(b, (cx, y_face, zc), (0.0, 1.0, 0.0), [(0.0, 0.0), (r, 0.0), (r, 0.025), (r * 0.9, 0.035), (0.0, 0.04)],
              "bronze", sides=24 if b.detail else 8, stage=0.6, tint=0.5)
    if b.detail:
        K.revolve(b, (cx, y_face + 0.03, zc), (0.0, 1.0, 0.0), [(r * 0.78, 0.0), (r * 0.86, 0.0), (r * 0.84, 0.012),
                                                                (r * 0.8, 0.012)], "gilt_bronze", sides=24, stage=0.62)
        K.revolve(b, (cx, y_face + 0.03, zc), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.05, 0.0), (0.04, 0.012), (0.0, 0.015)],
                  "gilt_bronze", sides=12, stage=0.62)


@D.finishing  # what is used comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def porch(b, rng):
    """Under the porch, west of the door: the clerks' table with wax tablets and a stylus; east of it a stone bench
    against the east anta."""
    x0 = HALL[0] + THICK + 0.05
    y0, y1 = HALL[1] + HALL[3] + 0.06, COL_Y - 0.22
    z0 = BASE
    b.prop("clerks table", t(x0), t(y0), t(z0), t(x0 + 0.48), t(y1), t(z0 + 0.74))
    for lx in (x0 + 0.03, x0 + 0.41):
        for ly in (y0 + 0.03, y1 - 0.07):
            b.box(t(lx), t(ly), t(z0), t(0.04), t(0.04), t(0.66), "wood", stage=0.6, tint=0.45)
    b.cbox(t(x0), t(y0), t(z0 + 0.66), t(0.48), t(y1 - y0), t(0.04), t(0.006), "wood", stage=0.62, tint=0.55)
    g = random.Random(b.name.replace("_lod1", "") + " tablets")
    for k in range(3):  # wax tablets: a wooden frame, the dark wax in it
        tx, ty = x0 + 0.06 + k * 0.13, y0 + 0.08 + g.uniform(0.0, 0.1)
        b.box(t(tx), t(ty), t(z0 + 0.7), t(0.11), t(0.15), t(0.012), "wood", stage=0.95, tint=0.6)
        if b.detail:
            b.box(t(tx + 0.012), t(ty + 0.012), t(z0 + 0.712), t(0.086), t(0.126), t(0.002), "black_glaze", stage=0.96,
                  tint=0.3)
    if b.detail:  # a bronze stylus on the last
        b.tube_path(_T([(x0 + 0.08, y1 - 0.08, z0 + 0.705), (x0 + 0.24, y1 - 0.12, z0 + 0.705)]), t(0.004), "bronze",
                    sides=5, stage=0.97)
    bx1 = HALL[0] + HALL[2] - THICK - 0.03
    b.prop("bench", t(bx1 - 0.32), t(y0 + 0.02), t(z0), t(bx1), t(y1), t(z0 + 0.42))
    for ly in (y0 + 0.06, y1 - 0.1):
        b.box(t(bx1 - 0.3), t(ly), t(z0), t(0.28), t(0.06), t(0.36), "stone", stage=0.6, tint=0.4)
    b.cbox(t(bx1 - 0.32), t(y0 + 0.02), t(z0 + 0.36), t(0.32), t(y1 - y0 - 0.02), t(0.06), t(0.01), "marble", stage=0.62,
           tint=0.6)


def path(b):
    """The path of slabs from the steps to the road."""
    b.solid("path", t(PATH[0]), t(FLOOR_Y + 0.2), 0, t(PATH[1]), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = FLOOR_Y + 0.22
    while yy < 3.6:
        for cx in (PATH[0] + g.uniform(0.02, 0.05), PATH[0] + 0.3 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.26, 0.28)), t(0.34), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.38


def balance(b, rng):
    """East of the path: the office's balance, its beam on a hanger from the bar of a wooden frame (group 1), a pan
    hanging from each end on three cords (groups 2 and 3): coins in the west pan, bronze weights in the east."""
    bx, by = BAL
    top = 1.6
    for k, px in enumerate(POSTS):
        b.prop("balance post %d" % k, t(px - 0.04), t(by - 0.05), 0, t(px + 0.04), t(by + 0.05), t(top))
        b.box(t(px - 0.04), t(by - 0.04), 0, t(0.08), t(0.08), t(top), "wood", stage=0.6, tint=0.45)
        b.box(t(px - 0.09), t(by - 0.12), 0, t(0.18), t(0.24), t(0.08), "wood", stage=0.58, tint=0.35)  # its foot (a
        # board at least as thick as wood, 7 cm: thinner, Builder thickens it into the ground)
    b.prop("balance bar", t(POSTS[0] + 0.04), t(by - 0.05), t(top - 0.1), t(POSTS[1] - 0.04), t(by + 0.05), t(top))
    b.box(t(POSTS[0] - 0.06), t(by - 0.04), t(top - 0.09), t(POSTS[1] - POSTS[0] + 0.12), t(0.08), t(0.09), "wood",
          stage=0.62, tint=0.5)
    b.loop = 1 if b.detail else None
    b.box(t(bx - 0.012), t(by - 0.012), t(BAL_Z), t(0.024), t(0.024), t(top - 0.09 - BAL_Z), "bronze", stage=0.9, tint=0.45)
    b.box(t(bx - ARM), t(by - 0.015), t(BAL_Z - 0.02), t(2 * ARM), t(0.03), t(0.035), "bronze", stage=0.9, tint=0.5)
    b.lathe(t(bx), t(by), t(BAL_Z + 0.015), [(t(0.0), 0), (t(0.012), t(0.0)), (t(0.012), t(0.12)), (t(0.0), t(0.13))],
            "bronze", sides=6, stage=0.9, tint=0.6)  # the pointer
    for ex in (bx - ARM, bx + ARM):
        b.lathe(t(ex), t(by), t(BAL_Z - 0.03), [(t(0.0), 0), (t(0.022), t(0.01)), (t(0.022), t(0.045)), (t(0.0), t(0.055))],
                "bronze", sides=8, stage=0.9, tint=0.4)  # the end knobs
    pz = BAL_Z - PAN_DROP
    for k, ex in enumerate((bx - ARM, bx + ARM)):
        b.loop = 2 + k if b.detail else None
        if b.detail:
            for a in (0.3, 2.4, 4.5):
                b.tube_path(_T([(ex, by, BAL_Z - 0.03), (ex + 0.1 * math.cos(a), by + 0.1 * math.sin(a), pz + 0.03)]),
                            t(0.003), "rope", sides=3, stage=0.92)
        b.lathe(t(ex), t(by), t(pz), [(t(0.0), 0), (t(0.08), t(0.012)), (t(0.11), t(0.03)), (t(0.115), t(0.04)),
                                      (t(0.105), t(0.04)), (t(0.07), t(0.02)), (t(0.0), t(0.018))], "bronze",
                sides=16 if b.detail else 6, stage=0.92, tint=0.55)  # the pan
        if k == 0:  # a heap of coins in the west pan
            b.lathe(t(ex), t(by), t(pz + 0.018), [(t(0.07), 0), (t(0.05), t(0.025)), (t(0.0), t(0.035))], "silver",
                    sides=12 if b.detail else 5, stage=0.96, tint=0.6)
        else:  # stacked weights in the east pan
            for j, (rw, hw) in enumerate(((0.045, 0.03), (0.032, 0.025), (0.022, 0.02))):
                zz = pz + 0.018 + sum(h for _r, h in ((0.045, 0.03), (0.032, 0.025))[:j])
                b.lathe(t(ex), t(by), t(zz), [(t(rw), 0), (t(rw * 0.92), t(hw)), (t(0.0), t(hw))], "bronze", sides=10 if b.detail else 5,
                        stage=0.96, tint=0.35 + 0.1 * j)
    b.loop = None


def chest(b, rng):
    """By the balance, south of it: the office's chest of oak bound with iron, its lid standing open, the coins heaped
    in it."""
    x0, y0, x1, y1 = CHEST
    h = 0.4
    b.prop("strongbox", t(x0 - 0.02), t(y0 - 0.1), 0, t(x1 + 0.02), t(y1 + 0.02), t(h + 0.42))
    b.cbox(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(h), t(0.01), "dark_wood", stage=0.7, tint=0.45)
    for bx in (x0 + 0.06, x1 - 0.1):  # iron bands round it
        b.box(t(bx), t(y0 - 0.006), t(0.0), t(0.04), t(y1 - y0 + 0.012), t(h + 0.004), "iron", stage=0.72, tint=0.3)
    b.box(t((x0 + x1) / 2 - 0.04), t(y1 - 0.004), t(h - 0.12), t(0.08), t(0.01), t(0.1), "iron", stage=0.72, tint=0.35)  # the lock
    # The coins heaped in it, over its rim.
    b.lathe(t((x0 + x1) / 2), t((y0 + y1) / 2), t(h - 0.06), [(t(0.24), 0), (t(0.17), t(0.08)), (t(0.0), t(0.12))], "silver",
            sides=14 if b.detail else 6, stage=0.96, tint=0.55,
            shape=lambda a, e=(y1 - y0 - 0.04) / 0.48: 1.0 / math.sqrt(math.cos(a) ** 2 + (math.sin(a) / e) ** 2))
    # The lid, hinged at the north edge, standing up.
    lean = 0.12
    b.box(t(x0), t(y0 - 0.05), t(h), t(x1 - x0), t(0.05), t(0.36), "dark_wood", stage=0.72, tint=0.5)
    for bx in (x0 + 0.06, x1 - 0.1):
        b.box(t(bx), t(y0 - 0.056), t(h), t(0.04), t(0.062), t(0.36), "iron", stage=0.73, tint=0.3)


# The list of dues on the boards (owner 2026-12-03: "na tablicy jakiś spis podatków po grecku z ilością drachm"):
# names of house-holders of our own choosing, each with the drachmas it paid in Attic numerals; the second board
# ends with the sum of both in red (ΣΥΜΠΑΝ). The headings: "the dues of the houses", "the first month".
LEDGER = (("ΤΕΛΗ ΟΙΚΙΩΝ", (("ΚΛΕΩΝ", 36), ("ΔΑΜΩΝ", 12), ("ΝΙΚΙΑΣ", 55), ("ΦΙΛΩΝ", 20), ("ΛΥΚΟΣ", 8),
                           ("ΜΕΝΩΝ", 27), ("ΘΕΩΝ", 15), ("ΓΛΑΥΚΟΣ", 41))),
          ("ΜΗΝ ΠΡΩΤΟΣ", (("ΤΙΜΩΝ", 30), ("ΑΡΙΣΤΩΝ", 62), ("ΒΙΩΝ", 11), ("ΧΑΡΗΣ", 25), ("ΔΙΩΝ", 16),
                          ("ΕΥΠΟΛΙΣ", 50), ("ΙΩΝ", 7))))


def ledger(b, k, x0, x1, y):
    """Board `k`'s heading in red, then a row a house-holder: the name at the left, the drachmas at the right."""
    head, rows = LEDGER[k]
    L.write(b, head, (x0 + x1) / 2 - L.text_width(head, 0.034) / 2, 1.42, 0.034, y, part="red_paint")
    b.box(t(x0), t(y), t(1.405), t(x1 - x0), t(0.0015), t(0.004), "red_paint", stage=0.74)  # a rule under it
    lines = list(rows)
    if k == 1:  # the sum of both boards
        lines.append(("ΣΥΜΠΑΝ", sum(n for _h, rs in LEDGER for _nm, n in rs)))
    for r, (name, n) in enumerate(lines):
        z = 1.33 - r * 0.074
        part = "red_paint" if name == "ΣΥΜΠΑΝ" else "black_paint"
        num = L.attic_drachmas(n)
        h = 0.026
        while L.text_width(name, h) + L.text_width(num, h) + 0.03 > x1 - x0:
            h *= 0.95  # a long row set smaller
        L.write(b, name, x0, z, h, y, part=part)
        L.write(b, num, x1, z, h, y, part=part, align="right")


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """West of the path (x 0.15-1.55, y 3.0-3.95), in sight of the camera."""
    if name == "abacus":  # a marble counting board on two stone trestles, ruled, pebbles in its columns
        x0, y0, x1, y1 = 0.25, 3.2, 1.4, 3.7
        TOP_AB = 0.844  # over the slab's top (0.82) and its hand-made swell
        b.solid("counting board", t(x0), t(y0), 0, t(x1), t(y1), t(0.82))
        for lx in (x0 + 0.08, x1 - 0.22):
            b.cbox(t(lx), t(y0 + 0.05), 0, t(0.14), t(y1 - y0 - 0.1), t(0.74), t(0.015), "stone", stage=0.55, tint=0.45)
        b.cbox(t(x0), t(y0), t(0.74), t(x1 - x0), t(y1 - y0), t(0.08), t(0.012), "marble", stage=0.6, tint=0.65)
        g = random.Random(b.name.replace("_lod1", "") + " pebbles")
        if b.detail:
            for k in range(7):  # the ruled columns, across the board
                lx = x0 + 0.12 + k * (x1 - x0 - 0.24) / 6
                b.box(t(lx - 0.005), t(y0 + 0.06), t(TOP_AB + 0.004), t(0.01), t(y1 - y0 - 0.12), t(0.002), "black_paint", stage=0.62)
            b.box(t(x0 + 0.08), t((y0 + y1) / 2 - 0.005), t(TOP_AB + 0.004), t(x1 - x0 - 0.16), t(0.01), t(0.002), "black_paint",
                  stage=0.62)
            for k in range(6):  # pebbles laid in the columns
                lx = x0 + 0.12 + (k + 0.5) * (x1 - x0 - 0.24) / 6
                for j in range(g.randint(1, 4)):
                    py = y0 + 0.1 + j * 0.06 + (0.22 if g.random() < 0.4 else 0.0)
                    b.lathe(t(lx), t(py), t(TOP_AB), [(t(0.024), 0), (t(0.021), t(0.016)), (t(0.0), t(0.022))],
                            "black_marble" if g.random() < 0.6 else "rose_stone", sides=8, stage=0.97, tint=g.uniform(0.3, 0.7))
        b.prop("counter bowl", t(x1 - 0.2), t(y1 + 0.02), 0, t(x1 + 0.08), t(y1 + 0.24), t(0.12))
        b.lathe(t(x1 - 0.06), t(y1 + 0.13), 0, [(t(0.06), 0), (t(0.11), t(0.07)), (t(0.12), t(0.1)), (t(0.1), t(0.1)),
                                                 (t(0.05), t(0.03))], "bronze", sides=14 if b.detail else 6, stage=0.95,
                tint=0.45, top="stone")
    elif name == "boards":  # whitened boards with the list of the registered houses, on two posts under a plank roof
        x0, x1, y = 0.3, 1.45, 3.4
        b.prop("notice boards", t(x0 - 0.06), t(y - 0.06), 0, t(x1 + 0.06), t(y + 0.12), t(1.72))
        for px in (x0, x1 - 0.07):
            b.box(t(px), t(y - 0.035), 0, t(0.07), t(0.07), t(1.62), "wood", stage=0.6, tint=0.4)
        b.box(t(x0 - 0.06), t(y - 0.06), t(1.62), t(x1 - x0 + 0.12), t(0.18), t(0.04), "wood", stage=0.65, tint=0.5)
        bw = (x1 - x0 - 0.14 - 0.03) / 2
        for k in range(2):
            bx = x0 + 0.07 + k * (bw + 0.03)
            b.box(t(bx), t(y + 0.035), t(0.7), t(bw), t(0.03), t(0.82), "painted_wood", stage=0.7, tint=0.5)
            if b.detail:
                b.box(t(bx + 0.02), t(y + 0.065), t(0.72), t(bw - 0.04), t(0.002), t(0.78), "plaster", stage=0.72, tint=0.8)
                ledger(b, k, bx + 0.045, bx + bw - 0.045, y + 0.067)
    else:  # plouton: an altar, a bronze horn of plenty on it spilling coins, a cypress in a pot by it
        ax, ay = 0.35, 3.25
        GR._altar(b, ax, ay)
        b.prop("horn of plenty", t(ax + 0.02), t(ay + 0.02), t(0.78), t(ax + 0.48), t(ay + 0.34), t(1.2))
        pts = []
        for k in range(9):  # the horn's spine: its tip curled up at the west, its mouth raised and open to the east
            u = k / 8
            pts.append((ax + 0.07 + 0.3 * u, ay + 0.16 + 0.03 * u,
                        0.79 + 0.035 + 0.14 * (1 - u) ** 3 + 0.17 * u ** 2 - 0.06 * math.sin(math.pi * u)))
        for k in range(8):
            r = 0.014 + 0.066 * (k / 7) ** 1.4
            b.tube_path(_T([pts[k], pts[k + 1]]), t(r), "bronze", sides=10 if b.detail else 5, stage=0.95,
                        tint=0.4 + 0.03 * k, caps=k == 0)
        mx, my, mz = pts[-1]
        K.revolve(b, (mx, my, mz), (0.8, 0.0, 0.6), [(0.068, 0.0), (0.086, 0.01), (0.08, 0.022), (0.062, 0.014)],
                  "gilt_bronze", sides=14 if b.detail else 6, stage=0.96)  # the gilt rim of its mouth
        K.revolve(b, (mx, my, mz), (0.8, 0.0, 0.6), [(0.064, 0.0), (0.04, 0.03), (0.0, 0.045)], "silver",
                  sides=12 if b.detail else 5, stage=0.97, tint=0.65)  # the coins heaped in its mouth
        if b.detail:
            g = random.Random(b.name + " coins")
            for k in range(7):  # coins spilled from its mouth on the altar
                cx, cy = mx + g.uniform(-0.12, 0.0), my + g.uniform(-0.1, 0.12)
                cx = min(cx, ax + 0.45)
                b.lathe(t(cx), t(cy), t(0.8), [(t(0.016), 0), (t(0.016), t(0.006)), (t(0.0), t(0.006))], "silver",
                        sides=8, stage=0.97, tint=g.uniform(0.5, 0.85))
        D.potted_plant(b, 1.25, 3.6, scale=0.5, rng=rng, name="cypress pot")


def build(b, rng, story_name, room):
    house(b, rng, room)
    porch(b, rng)
    path(b)
    balance(b, rng)
    chest(b, rng)
    story(b, rng, story_name)
    if b.detail:
        D.ivy(b, HALL[0] + HALL[2], 1.22, 0.4, BASE, BASE + 1.6, rng, along_x=False, out=1)
    D.potted_plant(b, 3.75, 2.85, scale=0.55, rng=rng, name="flower pot")
    D.grass(b, rng, 10)
    b.scaffold(height=t(3.4))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    bx, by = BAL
    pivot = Vector((t(bx), -t(by), t(BAL_Z)))
    ends = [Vector((t(bx + s * ARM), -t(by), t(BAL_Z))) for s in (-1, 1)]

    def pose(time):
        f = (time % PERIOD) / PERIOD
        a = math.radians(9) * math.sin(2 * math.pi * 3 * f) * (1 - f) ** 2  # coins dropped: it swings and settles
        rot = Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation(-pivot)
        out = {1: rot}
        for k, e in enumerate(ends):
            out[2 + k] = Matrix.Translation(rot @ e - e)
        return out
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("balance bar", "balance post 0", "balance post 1")
