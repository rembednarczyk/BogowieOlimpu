"""The Hero's Hall (Z:130, P:24-25; docs/gameplay/10-mitologia.md, 21-mitologia-liczby.md; docs/STYL-BUDOWLI.md
ch. 77).

Mechanics unchanged (data/buildings.json, data/building_stats.json): 4x4 by a road, built only while a monster or a
quest gives a hero a reason to come; one hall for each hero; its panel lists the hero's demands, and once they are
met the hero moves in (HeroState.hall) and walks out to slay the monster or to carry out the quest; a good neighbour
(appeal +15, -2 every 2 tiles within 6). Pattern (S-008, eZeus, analysis only): one image of the hall for each hero.
Our own (common knowledge, public-domain antiquities as patterns, no shapes taken): the heroa of the Greek cities, a
small temple-like hall over a hero's tomb with a court in front, where the city honoured him with a statue, an
offering table and libations of wine; the bronze statues of heroes and gods with their attributes (the club and
the lion's skin, the hoplite's spear and shield, the traveller's felt cap and the oar, the golden fleece, the sword
and the thread, the Gorgon's head and the sickle sword, the huntress's bow and the golden apples, the golden
bridle); the tripod cauldron, the prize set up to wait for a victor.

The hall (8 x 8 m, x east, y south, the camera from the south-east): on a footing of blue-grey ashlar a cella with
its gable to the south, under gold tiles (a building of the gods' tab, ch. 2), the side walls drawn out as antae to
a porch of two Doric columns (distyle in antis) under a beam with a painted meander; a gilt laurel wreath in the
pediment, acroteria; two marble steps across the front. In the court, paved with irregular slabs, on the hall's
axis a pedestal with the hero's bronze statue (the story: one for each hero, `heros_hall_<hero>`) or, while the
hall waits for its hero, a gilt tripod on it (`heros_hall`); east of it a marble offering table with a kantharos
and a phiale, an amphora of wine by it; cypresses behind the hall's corners, a laurel at the south-west, potted
laurels in the porch, ivy on the east wall.
"""
import math
import random

import bo_detail as D
import bo_garden as G
import bo_market as MK
import bo_monuments as MO
import bo_palace as P
import bo_sculpt as K
import bo_sculptor as SC
from bo_asset import makes
from bo_detail import t

BASE = 0.45  # the hall's and the porch's floor
HALL = (1.6, 0.5, 4.8, 3.0)  # the cella's walls: x, y, w, d
THICK = 0.36
WALL_H = 2.9
TOP = BASE + WALL_H
BEAM = 0.36
FRONT = 4.9  # the porch beam's face, the south gable
COL_Y, COL_R = 4.68, 0.2
DOOR_W, DOOR_H = 1.1, 2.2
RISE = 0.62
OVER = 0.34
FLOOR_Y = 5.15  # the porch floor's south edge
STEP = 0.3  # each of the two steps' tread
PAVE = 0.12  # the court's paving (its slabs 12 cm deep, bo_garden.irregular_paving)
STATUE = (4.0, 6.85)  # the pedestal's middle
DIE_W, DIE_H = 0.44, 1.15
FIG_H = 2.1  # the hero's height on the pedestal
TABLE = (5.55, 6.55, 6.65, 7.05)  # the offering table (x0, y0, x1, y1)
TABLE_Z = 0.86
HEROES = ("hercules", "achilles", "odysseus", "jason", "theseus", "perseus", "atalanta", "bellerophon")
STORIES = {"hercules": "Herakles: maczuga oparta o cokół, lwia skóra na lewym ramieniu i przedramieniu",
           "achilles": "Achilles: podniesiona włócznia, okrągła tarcza na lewym ramieniu, hełm koryncki z grzebieniem",
           "odysseus": "Odyseusz: filcowa czapka pilos, wiosło piórem w górę przy prawej dłoni",
           "jason": "Jazon: złote runo zwisające z podniesionej prawej dłoni",
           "theseus": "Tezeusz: miecz w podniesionej dłoni, kłębek nici w lewej, nić do stóp, labirynt na cokole",
           "perseus": "Perseusz: głowa Gorgony z wężami w podniesionej dłoni, harpe w lewej, skrzydełka przy czapce",
           "atalanta": "Atalanta: łowczyni w długiej szacie, łuk w lewej dłoni, kołczan na plecach, trzy złote jabłka u stóp",
           "bellerophon": "Bellerofont: podniesiona włócznia, złota uzda w lewej dłoni, złote skrzydła Pegaza na cokole"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def hall(b, rng, room):
    """The cella, its porch in antis with two Doric columns, the roof along y with its gable to the south."""
    x, y, w, d = HALL
    hy = y + d
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="stone_cool", block=(0.5, 0.28),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)],
         windows=[("e", "mid", 0.4, 1.4, 0.55), ("w", "mid", 0.4, 1.4, 0.55)], wreath=True, ornate=True)
    # The porch floor as high as the cella's, two steps down across the front, the antae.
    b.solid("porch floor", t(x - 0.05), t(hy + 0.05), 0, t(x + w + 0.05), t(FLOOR_Y), t(BASE), block="porch")
    b.cbox(t(x - 0.05), t(hy + 0.05), 0, t(w + 0.1), t(FLOOR_Y - hy - 0.05), t(BASE), t(0.02), "stone_cool", stage=0.05,
           tint=0.55)
    for k in range(2):
        y0, z1 = FLOOR_Y + k * STEP, BASE - (k + 1) * BASE / 3
        b.solid("step %d" % (k + 1), t(x - 0.05), t(y0), 0, t(x + w + 0.05), t(y0 + STEP), t(z1), block="porch")
        b.cbox(t(x - 0.05), t(y0), 0, t(w + 0.1), t(STEP), t(z1), t(0.015), "marble", stage=0.06, tint=0.55 + 0.05 * k)
    anta_h = WALL_H - BEAM
    for wall in (D.Wall(x, hy, FRONT - hy, "y", BASE, anta_h, THICK),
                 D.Wall(x + w, hy, FRONT - hy, "y", BASE, anta_h, THICK, outward=-1)):
        D.brick_wall(b, wall, rng, part="stone_cool", stage=(0.08, 0.5), block=(0.5, 0.28), group="porch")
    for ax in (x, x + w - THICK):  # the antae's capitals
        b.cbox(t(ax - 0.02), t(FRONT - 0.3), t(TOP - BEAM - 0.08), t(THICK + 0.04), t(0.32), t(0.08), t(0.01), "marble",
               stage=0.5, tint=0.65)
    inner = (x + THICK, x + w - THICK)
    for k in (1, 2):
        D.doric_column(b, inner[0] + k * (inner[1] - inner[0]) / 3, COL_Y, BASE, TOP - BEAM - BASE, COL_R)
    # The beam over the columns and the antae, the side beams back to the cella's front, the ceiling.
    b.solid("porch beam", t(x), t(COL_Y - 0.22), t(TOP - BEAM), t(x + w), t(FRONT), t(TOP), block="porch")
    b.cbox(t(x), t(COL_Y - 0.22), t(TOP - BEAM), t(w), t(FRONT - COL_Y + 0.22), t(BEAM), t(0.015), "stone_cool", stage=0.5,
           tint=0.55)
    b.box(t(x - 0.03), t(FRONT - 0.02), t(TOP - 0.07), t(w + 0.06), t(0.07), t(0.07), "marble", stage=0.52, tint=0.7)
    for sx in (x, x + w - THICK):
        b.solid("porch side beam", t(sx), t(hy), t(TOP - BEAM), t(sx + THICK), t(COL_Y - 0.22), t(TOP), block="porch")
        b.box(t(sx), t(hy), t(TOP - BEAM), t(THICK), t(COL_Y - 0.22 - hy), t(BEAM), "stone_cool", stage=0.5, tint=0.5)
    b.solid("porch ceiling", t(inner[0]), t(hy), t(TOP - 0.08), t(inner[1]), t(COL_Y - 0.22), t(TOP), block="porch")
    b.box(t(inner[0]), t(hy), t(TOP - 0.08), t(inner[1] - inner[0]), t(COL_Y - 0.22 - hy), t(0.08), "dark_wood", stage=0.55,
          tint=0.45)
    if b.detail:  # a painted key along the beam's face and its east side (ch. 2 point 3)
        D.meander(b, x + 0.1, FRONT + 0.005, w - 0.2, TOP - BEAM + 0.07, along_x=True, outward=1, unit=0.07, part="red_paint",
                  stage=0.52)
    D.tiled_roof(b, x, y, w, FRONT - y, TOP, RISE, rng, along_x=False, overhang=OVER, antefix=True, tiles="roof_gold",
                 gable="stone_cool")
    if b.detail:
        D.acroteria(b, x, y, w, FRONT - y, TOP, RISE * D.ROOF_STEEP, OVER, size=0.34, along_x=False)
    # The gilt wreath in the pediment, toward the camera.
    wz = TOP + 0.5  # its ribbons' ends just over the beam
    b.solid("tympanum", t(x + w / 2 - 0.35), t(FRONT - 0.2), t(TOP), t(x + w / 2 + 0.35), t(FRONT), t(TOP + 0.72), block="porch")
    b.prop("pediment wreath", t(x + w / 2 - 0.3), t(FRONT), t(wz - 0.47), t(x + w / 2 + 0.3), t(FRONT + 0.1), t(wz + 0.22))
    MO.wreath(b, (x + w / 2, FRONT, wz), (0, 1), 0.17, part="gilt_bronze", leaves=16)


def court(b, rng):
    """The court in front of the steps paved with irregular slabs; grass to the sides of the hall."""
    G.irregular_paving(b, 0.2, FLOOR_Y + 2 * STEP, 7.8, 7.85, PAVE, rng)


def pedestal(b, story):
    """The pedestal on the hall's axis: a marble foot, a body of blue-grey stone, a marble cornice, a painted
    meander under it; Theseus's carries his labyrinth, Bellerophon's the wings of his horse. Returns its top."""
    cx, cy = STATUE
    top = MO.die(b, cx, cy, PAVE, DIE_W, DIE_H, meander=story != "theseus")
    if not b.detail:
        return top
    face = cy + DIE_W  # the south face
    if story == "theseus":  # a labyrinth of red lines inlaid in the south face: a square spiral to its middle
        pts, half, z0 = [], 0.3, PAVE + 0.2 + 0.36
        for k in range(6):
            r = half - k * 0.05
            pts += [(cx - r, face + 0.004, z0 + 0.32 - r), (cx + r, face + 0.004, z0 + 0.32 - r),
                    (cx + r, face + 0.004, z0 + 0.32 + r - 0.05), (cx - r + 0.05, face + 0.004, z0 + 0.32 + r - 0.05)]
        b.tube_path(_T(pts), t(0.012), "red_paint", sides=4, stage=0.36, caps=True)
        D.meander(b, cx + DIE_W, cy - DIE_W + 0.06, 2 * DIE_W - 0.12, PAVE + DIE_H - 0.3, along_x=False, outward=1, unit=0.07,
                  part="red_paint", stage=0.35)
    if story == "bellerophon":  # the winged horse's wings in gilt relief on the south face
        zc = PAVE + DIE_H * 0.55
        for sd in (-1, 1):
            feathers = []
            for k in range(6):
                a = math.radians(15 + 12 * k)
                ln = 0.34 - 0.035 * k
                root = (cx + sd * 0.03, face + 0.006, zc - 0.02 * k)
                tip = (cx + sd * ln * math.cos(a), face + 0.006, zc + ln * math.sin(a) - 0.05)
                feathers.append((root, tip))
            for root, tip in feathers:
                mid = tuple((root[i] + tip[i]) / 2 for i in range(3))
                K.plate(b, [root, (mid[0], mid[1], mid[2] + 0.03), tip, (mid[0], mid[1], mid[2] - 0.03)], (0, 1, 0), 0.008,
                        "gilt_bronze", stage=0.4, tint=0.55)
    return top


def tripod(b, z):
    """The hall waiting for its hero: a gilt tripod on the pedestal, the prize set up for the one who comes."""
    m = b.mark()
    P.tripod(b, STATUE[0], STATUE[1], z)
    b.solid_since("tripod", m)


def _hand(x, y, z, s, side, raised=False):
    """Where a hand of SC.figure is (its wrist): side 1 the right, -1 the left."""
    if raised:
        return (x + 0.33 * s, y, z + 1.84 * s)
    return (x + side * 0.245 * s, y + 0.05 * s, z + 0.9 * s)


def _hang(b, top, length, half_w, half_d, part, tint, wave=0.0, n=8):
    """A soft thing hanging from `top` straight down (a skin, the fleece): a flat body, wavy at its edges."""
    spine = [(top[0], top[1], top[2] - length * k / (n - 1)) for k in range(n)]
    spine.reverse()  # from its lower end up to the hand
    K.loft(b, spine, (1.0, 0.0, 0.0), lambda f: half_w * (0.75 + 0.25 * f) * (1.0 + wave * math.sin(9 * f)),
           lambda f: half_d, lambda f: 0.0, part, sides=10 if b.detail else 5, stage=0.95, tint=tint)


def hero(b, rng, story, z):
    """The hero's bronze statue on the pedestal, facing south, with his attributes."""
    x, y = STATUE
    s = FIG_H / 1.7
    fine = b.detail
    sd = 8 if fine else 4
    m = b.mark()
    raised = story in ("achilles", "jason", "theseus", "perseus", "bellerophon")
    spear = story in ("achilles", "bellerophon")
    SC.figure(b, x, y, z, FIG_H, raised=raised, robed=story == "atalanta", spear=spear, tint=0.38)
    rh, lh = _hand(x, y, z, s, 1, raised), _hand(x, y, z, s, -1)
    if story == "hercules":
        # The club in the right hand, its knotted head resting on the pedestal.
        foot, grip = (x + 0.37 * s, y + 0.16 * s, z + 0.02), (rh[0], rh[1], rh[2] + 0.06)
        for k in range(4):  # thick below, thin at the grip
            f0, f1 = k / 4, (k + 1) / 4
            p0 = tuple(foot[i] + (grip[i] - foot[i]) * f0 for i in range(3))
            p1 = tuple(foot[i] + (grip[i] - foot[i]) * f1 for i in range(3))
            b.tube_path(_T([p0, p1]), t(0.085 - 0.012 * k), "bronze", sides=sd, stage=0.95, tint=0.32)
        if fine:
            for k in range(5):  # its knots
                f = 0.1 + 0.15 * k
                p = tuple(foot[i] + (grip[i] - foot[i]) * f for i in range(3))
                a = 2.1 * k
                K.blob(b, (p[0] + 0.07 * math.cos(a), p[1] + 0.07 * math.sin(a), p[2]), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                       lambda u, v, w: 0.03, "bronze", rings=4, segs=6, tint=0.3)
        # The lion's skin: its head over the left shoulder, the skin down over the forearm to the knee, its paws.
        K.blob(b, (x - 0.17 * s, y - 0.01 * s, z + 1.46 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda u, v, w: 0.1 * s * (1.0 + 0.15 * max(0.0, w)), "bronze", rings=6 if fine else 3, segs=8 if fine else 4,
               tint=0.25)
        _hang(b, (lh[0] - 0.02, lh[1] + 0.03, lh[2] + 0.18), 0.85 * s, 0.11 * s, 0.035 * s, "bronze", 0.25, wave=0.08)
        if fine:
            for dx in (-0.06, 0.06):
                K.blob(b, (lh[0] - 0.02 + dx, lh[1] + 0.04, lh[2] + 0.18 - 0.85 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                       lambda u, v, w: 0.035, "bronze", rings=4, segs=6, tint=0.25)
    elif story == "achilles":
        MK._shield(b, (lh[0] - 0.08, lh[1] + 0.1, lh[2] + 0.12), (-0.25, 1.0, 0.0), 0.4, deco=fine)
        MK._helmet(b, x, y + 0.012 * s, z + 1.5 * s, 0.42, crest="gilt_bronze", lining="bronze")
    elif story == "odysseus":
        b.lathe(t(x), t(y - 0.005 * s), t(z + 1.62 * s), [(t(0.112 * s), 0), (t(0.108 * s), t(0.05 * s)), (t(0.08 * s), t(0.16 * s)),
                                                          (t(0.035 * s), t(0.24 * s)), (t(0.0), t(0.26 * s))],
                "bronze", sides=14 if fine else 6, stage=0.95, tint=0.3)  # the felt cap (pilos)
        ox, oy = rh[0] + 0.03, rh[1] + 0.02
        b.tube_path(_T([(ox, oy, z + 0.02), (ox, oy, z + 1.85 * s)]), t(0.028), "bronze", sides=sd, stage=0.95, tint=0.4)
        bz0, bz1 = z + 1.8 * s, z + 2.35 * s  # the blade
        K.plate(b, [(ox, oy, bz0), (ox + 0.08, oy, bz0 + 0.12), (ox + 0.085, oy, bz1 - 0.04), (ox, oy, bz1),
                    (ox - 0.085, oy, bz1 - 0.04), (ox - 0.08, oy, bz0 + 0.12)], (0, 1, 0), 0.02, "bronze", stage=0.95, tint=0.4)
    elif story == "jason":
        _hang(b, (rh[0] + 0.02, rh[1] + 0.03, rh[2] + 0.02), 0.75 * s, 0.15 * s, 0.05 * s, "gilt_bronze", 0.6, wave=0.12)
        if fine:  # the fleece's legs hanging at its lower corners
            for dx in (-0.14, 0.14):
                bot = (rh[0] + 0.02 + dx * s * 0.8, rh[1] + 0.03, rh[2] + 0.02 - 0.72 * s)
                b.tube_path(_T([bot, (bot[0] + dx * 0.2, bot[1], bot[2] - 0.16)]), t(0.022), "gilt_bronze", sides=6, stage=0.95)
    elif story == "theseus":
        g0 = (rh[0], rh[1], rh[2] + 0.04)  # the sword's grip in the raised hand, its blade up
        b.tube_path(_T([(g0[0], g0[1], g0[2] - 0.08), (g0[0], g0[1], g0[2] + 0.06)]), t(0.02), "bronze", sides=sd, stage=0.95)
        b.tube_path(_T([(g0[0] - 0.09, g0[1], g0[2] + 0.07), (g0[0] + 0.09, g0[1], g0[2] + 0.07)]), t(0.018), "gilt_bronze",
                    sides=sd, stage=0.95)
        K.plate(b, [(g0[0] - 0.035, g0[1], g0[2] + 0.08), (g0[0] - 0.045, g0[1], g0[2] + 0.38), (g0[0], g0[1], g0[2] + 0.62),
                    (g0[0] + 0.045, g0[1], g0[2] + 0.38), (g0[0] + 0.035, g0[1], g0[2] + 0.08)], (0, 1, 0), 0.016, "bronze",
                stage=0.95, tint=0.55)
        ball = (lh[0], lh[1] + 0.06, lh[2] - 0.02)  # the ball of thread in the left hand, its thread to the feet
        K.blob(b, ball, (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.065, "gilt_bronze", rings=6 if fine else 3,
               segs=8 if fine else 4, tint=0.55)
        if fine:
            b.tube_path(_T([ball, (ball[0] - 0.05, ball[1] + 0.08, ball[2] - 0.5), (x - 0.2, y + 0.32, z + 0.01)]), t(0.007),
                        "gilt_bronze", sides=4, stage=0.95)
    elif story == "perseus":
        hd = (rh[0] + 0.01, rh[1] + 0.03, rh[2] - 0.13)  # the Gorgon's head held up by its hair
        K.blob(b, hd, (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.1 * (1.0 + 0.08 * w), "bronze",
               rings=6 if fine else 3, segs=8 if fine else 4, tint=0.3)
        if fine:
            for k in range(9):  # the snakes of her hair writhing out
                a = 2 * math.pi * k / 9
                p0 = (hd[0] + 0.07 * math.cos(a), hd[1] + 0.07 * math.sin(a), hd[2] + 0.04)
                p1 = (hd[0] + 0.14 * math.cos(a + 0.4), hd[1] + 0.14 * math.sin(a + 0.4), hd[2] - 0.02)
                p2 = (hd[0] + 0.17 * math.cos(a - 0.2), hd[1] + 0.17 * math.sin(a - 0.2), hd[2] - 0.12)
                b.tube_path(_T([p0, p1, p2]), t(0.012), "bronze", sides=5, stage=0.95, tint=0.3)
            for sdd in (-1, 1):  # the little wings at his cap
                w0 = (x + sdd * 0.1 * s, y, z + 1.66 * s)
                K.plate(b, [w0, (w0[0] + sdd * 0.1, w0[1] + 0.02, w0[2] + 0.1), (w0[0] + sdd * 0.13, w0[1], w0[2] + 0.02)],
                        (0, 1, 0), 0.008, "gilt_bronze", stage=0.95, tint=0.55)
        # The sickle sword (harpe) in the left hand: a straight blade down, its hook bent forward.
        hk = [(lh[0], lh[1] + 0.04, lh[2] + 0.04), (lh[0], lh[1] + 0.05, lh[2] - 0.35), (lh[0], lh[1] + 0.12, lh[2] - 0.52),
              (lh[0], lh[1] + 0.22, lh[2] - 0.5), (lh[0], lh[1] + 0.24, lh[2] - 0.4)]
        b.tube_path(_T(hk), t(0.02), "bronze", sides=sd, stage=0.95, tint=0.55)
    elif story == "atalanta":
        bw = [(lh[0] - 0.04, lh[1] + 0.06 + 0.16 * math.sin(math.pi * k / 10), lh[2] - 0.6 + 1.2 * k / 10) for k in range(11)]
        b.tube_path(_T(bw), t(0.018), "bronze", sides=sd, stage=0.95, tint=0.35)  # the bow, its string
        if fine:
            b.tube_path(_T([bw[0], bw[-1]]), t(0.004), "bronze", sides=4, stage=0.95, tint=0.5)
        b.tube_path(_T([(x + 0.12 * s, y - 0.14 * s, z + 0.98 * s), (x - 0.06 * s, y - 0.15 * s, z + 1.5 * s)]), t(0.06),
                    "bronze", sides=sd, stage=0.95, tint=0.3)  # the quiver on her back
        for k, (ax, ay) in enumerate(((x + 0.18, y + 0.36), (x + 0.28, y + 0.3), (x + 0.24, y + 0.4))):
            K.blob(b, (ax, ay, z + 0.06), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.06, "gilt_bronze",
                   rings=6 if fine else 3, segs=8 if fine else 4, tint=0.6)  # the golden apples at her feet
    elif story == "bellerophon":
        if fine:  # the golden bridle hanging from the left hand: the headstall's ring, its reins
            ring = [(lh[0] + 0.1 * math.cos(2 * math.pi * k / 16), lh[1] + 0.06, lh[2] - 0.2 + 0.12 * math.sin(2 * math.pi * k / 16))
                    for k in range(17)]
            b.tube_path(_T(ring), t(0.012), "gilt_bronze", sides=5, stage=0.95)
            for dx in (-0.08, 0.08):
                b.tube_path(_T([(lh[0], lh[1] + 0.05, lh[2]), (lh[0] + dx, lh[1] + 0.06, lh[2] - 0.12)]), t(0.01), "gilt_bronze",
                            sides=4, stage=0.95)
        else:
            b.tube_path(_T([(lh[0], lh[1] + 0.06, lh[2]), (lh[0], lh[1] + 0.06, lh[2] - 0.3)]), t(0.05), "gilt_bronze", sides=4,
                        stage=0.95)
    b.solid_since("statue", m)


@D.finishing  # the offerings come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def offerings(b, rng):
    """East of the pedestal a marble offering table on two legs, a gilt kantharos and a bronze phiale on it, an
    amphora of wine by its east end."""
    x0, y0, x1, y1 = TABLE
    b.solid("offering table", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(TABLE_Z))
    for lx in (x0 + 0.08, x1 - 0.2):
        b.cbox(t(lx), t(y0 + 0.08), t(PAVE), t(0.12), t(y1 - y0 - 0.16), t(TABLE_Z - 0.08 - PAVE), t(0.01), "marble", stage=0.9,
               tint=0.55)
    b.cbox(t(x0), t(y0), t(TABLE_Z - 0.08), t(x1 - x0), t(y1 - y0), t(0.08), t(0.01), "marble", stage=0.9, tint=0.65)
    kx, ky = x0 + 0.3, (y0 + y1) / 2
    b.prop("kantharos", t(kx - 0.12), t(ky - 0.1), t(TABLE_Z), t(kx + 0.12), t(ky + 0.1), t(TABLE_Z + 0.22))
    b.lathe(t(kx), t(ky), t(TABLE_Z), [(t(0.05), 0), (t(0.03), t(0.04)), (t(0.02), t(0.07)), (t(0.07), t(0.1)), (t(0.08), t(0.18)),
                                       (t(0.075), t(0.2))], "gilt_bronze", sides=14 if b.detail else 6, stage=0.95, tint=0.55)
    if b.detail:
        for sd in (-1, 1):  # its two tall handles
            b.tube_path(_T([(kx + sd * 0.07, ky, TABLE_Z + 0.17), (kx + sd * 0.11, ky, TABLE_Z + 0.21),
                            (kx + sd * 0.1, ky, TABLE_Z + 0.12), (kx + sd * 0.05, ky, TABLE_Z + 0.09)]), t(0.008), "gilt_bronze",
                        sides=5, stage=0.95)
    px = x1 - 0.32
    b.prop("phiale", t(px - 0.14), t(ky - 0.14), t(TABLE_Z), t(px + 0.14), t(ky + 0.14), t(TABLE_Z + 0.05))
    b.lathe(t(px), t(ky), t(TABLE_Z), [(t(0.03), 0), (t(0.1), t(0.015)), (t(0.13), t(0.04)), (t(0.125), t(0.045))], "bronze",
            sides=16 if b.detail else 6, stage=0.95, tint=0.5)
    D.amphora(b, 7.15, 6.85, scale=0.75, rng=rng, name="wine amphora", z=PAVE)


@makes("plant")
def greens(b, rng):
    """Cypresses behind the hall's corners, a laurel in the court's south-west corner, potted laurels in the porch
    by the antae, ivy on the east wall."""
    crng = random.Random(11)  # the cypresses' own draws, the same in both views
    for cx in (0.7, 7.3):
        P.cypress(b, crng, cx, 1.2, z=0.02, h=3.4 + crng.uniform(-0.2, 0.3))
    G.shrub(b, 1.0, 7.1, PAVE, 0.8, "myrtle", rng, name="laurel")
    for px in (2.45, 5.55):
        D.potted_plant(b, px, 4.15, scale=0.55, rng=rng, z=BASE, name="porch laurel %.1f" % px, bloom=None)
    if b.detail:
        D.ivy(b, HALL[0] + HALL[2], 0.65, 0.55, BASE, BASE + 2.0, rng, along_x=False, out=1)


def build(b, rng, story, room):
    hall(b, rng, room)
    court(b, rng)
    z = pedestal(b, story)
    if story in HEROES:
        hero(b, rng, story, z)
    else:
        tripod(b, z)
    offerings(b, rng)
    greens(b, rng)
    D.grass(b, rng, 30)
    b.scaffold(height=t(4.5))
