"""The library (Bibliotheke; P:10, docs/gameplay/15-atlantyda.md; docs/STYL-BUDOWLI.md ch. 61).

Mechanics unchanged (data/buildings.json, data/building_stats.json): an Atlantean building, 2x2 by a road, 5
workers, a risk of fire (B 5 to O 25), no risk of falling down; scholars walk the streets from it (science:
scholarship); Apollo sanctifies it. Pattern (S-008, eZeus, analysis only): one image of the building and a work
overlay. Our own (common knowledge, no shapes taken): the libraries of Alexandria and Pergamon kept papyrus rolls
on shelves and in round boxes (capsae), each roll on a rod with knobs (umbilici) and a little hanging title tag
(the sillybos); readers wound a roll from one rod to the other; copyists wrote with ink from a pot; a map of the
inhabited world in bronze (Anaximander, Hecataeus: the land as an island in the round Ocean). Atlantis (ch. 6):
marble, sea turquoise tiles, orichalc on the door, the columns' necks and the gable, waves for ornament, water by
the building.

The library (4 x 4 m, x east, y south, the camera from the south-east): a hall of marble ashlar under turquoise
tiles, its ridge north-south so its gable faces the road; the side walls drawn out as antae to a porch of two
Atlantean columns under a beam with a band of painted waves; an orichalc shell in the gable. Flowering pots on the
porch either side of the door. In the south-west corner the readers' place (owner 2026-12-04, in place of a
basin): a reading desk before the porch, an open roll on it between its two rods, which turn and wind it (the work
loop), a marble bench and the stele of the catalogue; the story in the south-east corner.
"""
import math
import random

import bo_detail as D
import bo_observatory as OB
import bo_refinery as RF
from bo_asset import makes
from bo_detail import t

BASE = 0.3  # the floor of the hall and the porch
HALL = (0.3, 0.32, 3.4, 1.8)  # the hall's walls (m): x, y, w, d
THICK = 0.32
WALL_H = 2.3
TOP = BASE + WALL_H  # the walls' and the beam's top
BEAM = 0.3  # the porch beam's height
FRONT = 2.95  # the porch's front (the beam's face, the gable over it)
COL_Y, COL_R = 2.78, 0.11
COLS = (1.25, 2.75)  # 0.75 m either side of the door's line
DOOR_W, DOOR_H = 0.9, 1.85
RISE = 0.5
OVER = 0.28
FLOOR_Y = 3.05  # the porch floor's south edge
PATH = (1.7, 2.3)
STAND = (0.98, 3.1, 1.36, 3.4)  # the reading desk (x0, y0, x1, y1) on the ground before the porch's west end (on the
# porch a column or an anta hid it from the camera)
STAND_Z = 0.8  # its top's front edge
RODS = (1.04, 1.30)  # the two rods' x
ROLL_R = (0.034, 0.026)  # the west roll fatter: it has taken in more
PERIOD = 8.0
BENCH = (0.55, 3.6, 1.4, 3.94)  # the readers' bench's seat (x0, y0, x1, y1); its back north of it
STORIES = {"scribe": "pisarz: stół kopisty z rozwiniętym zwojem, kałamarzem i rylcami, stołek",
           "papyrus": "papirus: rama z suszącymi się arkuszami papirusu i skrzynka zwojów",
           "map": "mapa: brązowa tarcza zamieszkanego świata w obręczy Okeanosu z orichalku na trójnogu"}


# The writing (owner 2026-12-04: "teksty na zwojach i na znaku z pasków przerób na faktyczny tekst"): Greek of our
# own choosing, the reference game's texts excluded (R-002): the Odyssey's and the Iliad's opening lines (Homer,
# public domain), and on the catalogue stele (the pinakes) the names of nine authors a library of the age held.
ODYSSEY = ("ΑΝΔΡΑ ΜΟΙ ΕΝΝΕΠΕ ΜΟΥΣΑ ΠΟΛΥΤΡΟΠΟΝ ΟΣ ΜΑΛΑ ΠΟΛΛΑ ΠΛΑΓΧΘΗ ΕΠΕΙ ΤΡΟΙΗΣ ΙΕΡΟΝ ΠΤΟΛΙΕΘΡΟΝ ΕΠΕΡΣΕ "
           "ΠΟΛΛΩΝ Δ ΑΝΘΡΩΠΩΝ ΙΔΕΝ ΑΣΤΕΑ ΚΑΙ ΝΟΟΝ ΕΓΝΩ ΠΟΛΛΑ Δ Ο ΓΕΝ ΠΟΝΤΩΙ ΠΑΘΕΝ ΑΛΓΕΑ ΟΝ ΚΑΤΑ ΘΥΜΟΝ")
ILIAD = ("ΜΗΝΙΝ ΑΕΙΔΕ ΘΕΑ ΠΗΛΗΙΑΔΕΩ ΑΧΙΛΗΟΣ ΟΥΛΟΜΕΝΗΝ Η ΜΥΡΙ ΑΧΑΙΟΙΣ ΑΛΓΕ ΕΘΗΚΕ ΠΟΛΛΑΣ Δ ΙΦΘΙΜΟΥΣ ΨΥΧΑΣ "
         "ΑΙΔΙ ΠΡΟΙΑΨΕΝ ΗΡΩΩΝ ΑΥΤΟΥΣ ΔΕ ΕΛΩΡΙΑ ΤΕΥΧΕ ΚΥΝΕΣΣΙΝ ΟΙΩΝΟΙΣΙ ΤΕ")
AUTHORS = ("ΟΜΗΡΟΣ", "ΗΣΙΟΔΟΣ", "ΣΑΠΦΩ", "ΠΙΝΔΑΡΟΣ", "ΑΙΣΧΥΛΟΣ", "ΣΟΦΟΚΛΗΣ", "ΕΥΡΙΠΙΔΗΣ", "ΗΡΟΔΟΤΟΣ", "ΠΛΑΤΩΝ")


def _lines(text, width, h):
    """The text broken into lines no wider than `width` (m) at letters `h` high, words kept whole."""
    import bo_letters as LT
    out, cur = [], ""
    for word in text.split():
        nxt = (cur + " " + word).strip()
        if cur and LT.text_width(nxt, h) > width:
            out.append(cur)
            cur = word
        else:
            cur = nxt
    return out + ([cur] if cur else [])


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _roll(b, x, y0, y1, z, r, tint=0.6, sides=12):
    """A roll of papyrus lying along y from y0 to y1 about (x, z)."""
    import bo_sculpt as K
    K.revolve(b, (x, y0, z), (0.0, 1.0, 0.0), [(0.0, 0.0), (r, 0.0), (r, y1 - y0), (0.0, y1 - y0)], "papyrus", sides=sides,
              stage=0.95, tint=tint)


def _waves(b, x0, x1, y, z):
    """A band of painted waves along a face at y (facing south) from x0 to x1: a sea-blue strip 14 cm high, white
    waves running east on it, each curling over at its crest (ch. 6: waves for ornament)."""
    b.box(t(x0), t(y), t(z), t(x1 - x0), t(0.004), t(0.14), "blue_paint", stage=0.52, tint=0.55)
    span = 0.16
    n = int((x1 - x0 - 0.04) / span)
    s0 = x0 + (x1 - x0 - n * span) / 2
    for k in range(n):
        xa = s0 + k * span
        cx, cz, r = xa + span * 0.62, z + 0.075, 0.04
        pts = [(xa, y + 0.006, z + 0.03), (xa + span * 0.3, y + 0.006, z + 0.045), (cx - r * 0.2, y + 0.006, cz + r)]
        for j in range(1, 10):  # over the crest and curling in
            a = math.pi / 2 - j * (1.6 * math.pi / 9)
            rr = r * (1.0 - 0.55 * j / 9)
            pts.append((cx + rr * math.cos(a), y + 0.006, cz + rr * math.sin(a)))
        b.tube_path(_T(pts), t(0.006), "white_paint", sides=4, stage=0.53, caps=False)


def hall(b, rng, room):
    """The hall, its porch in antis with two columns, the roof along y (its gable over the porch)."""
    x, y, w, d = HALL
    hy = y + d
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng)
    room(b, rng, x, y, w, d, BASE, WALL_H, thick=THICK, part="marble", block=(0.45, 0.26),
         doors=[("s", (w - DOOR_W) / 2, DOOR_W, DOOR_H)],
         windows=[("s", 0.5, 0.4, 1.0, 0.6), ("s", w - 0.5 - 0.4, 0.4, 1.0, 0.6),
                  ("e", "mid", 0.4, 1.1, 0.5), ("w", "mid", 0.4, 1.1, 0.5)], wreath=True, ornate=True)
    # The porch floor (a stylobate as high as the hall's floor), its steps at the path, the antae.
    b.solid("porch floor", t(x - 0.05), t(hy + 0.05), 0, t(x + w + 0.05), t(FLOOR_Y), t(BASE), block="porch")
    b.cbox(t(x - 0.05), t(hy + 0.05), 0, t(w + 0.1), t(FLOOR_Y - hy - 0.05), t(BASE), t(0.02), "stone_cool", stage=0.05,
           tint=0.55)
    b.solid("steps", t(PATH[0] - 0.15), t(FLOOR_Y), 0, t(PATH[1] + 0.15), t(FLOOR_Y + 0.22), t(0.15), block="porch")
    b.cbox(t(PATH[0] - 0.15), t(FLOOR_Y), 0, t(PATH[1] - PATH[0] + 0.3), t(0.22), t(0.15), t(0.015), "stone_cool", stage=0.06,
           tint=0.45)
    anta_h = WALL_H - BEAM
    for wall in (D.Wall(x, hy, FRONT - hy, "y", BASE, anta_h, THICK),
                 D.Wall(x + w, hy, FRONT - hy, "y", BASE, anta_h, THICK, outward=-1)):
        D.brick_wall(b, wall, rng, part="marble", stage=(0.08, 0.5), block=(0.45, 0.26), group="porch")
    for ax in (x, x + w - THICK):  # the antae's capitals: an orichalc band at their heads
        b.cbox(t(ax - 0.02), t(FRONT - 0.3), t(TOP - BEAM - 0.07), t(THICK + 0.04), t(0.32), t(0.07), t(0.008), "orichalc",
               stage=0.5, tint=0.55)
    for cx in COLS:
        OB.column(b, cx, COL_Y, BASE, TOP - BEAM - BASE, COL_R, rng)
    # The beam over the columns and the antae, the side beams back to the hall's front, the ceiling.
    inner = (x + THICK, x + w - THICK)
    b.solid("porch beam", t(x), t(COL_Y - 0.17), t(TOP - BEAM), t(x + w), t(FRONT), t(TOP), block="porch")
    b.cbox(t(x), t(COL_Y - 0.17), t(TOP - BEAM), t(w), t(FRONT - COL_Y + 0.17), t(BEAM), t(0.012), "marble", stage=0.5,
           tint=0.6)
    for sx in (x, x + w - THICK):
        b.solid("porch side beam", t(sx), t(hy), t(TOP - BEAM), t(sx + THICK), t(COL_Y - 0.17), t(TOP), block="porch")
        b.box(t(sx), t(hy), t(TOP - BEAM), t(THICK), t(COL_Y - 0.17 - hy), t(BEAM), "marble", stage=0.5, tint=0.55)
    b.solid("porch ceiling", t(inner[0]), t(hy), t(TOP - 0.08), t(inner[1]), t(COL_Y - 0.17), t(TOP), block="porch")
    b.box(t(inner[0]), t(hy), t(TOP - 0.08), t(inner[1] - inner[0]), t(COL_Y - 0.17 - hy), t(0.08), "dark_wood", stage=0.55,
          tint=0.45)
    if b.detail:
        _waves(b, x + 0.06, x + w - 0.06, FRONT, TOP - BEAM + 0.08)
    else:
        b.box(t(x + 0.06), t(FRONT), t(TOP - BEAM + 0.08), t(w - 0.12), t(0.004), t(0.14), "blue_paint", stage=0.52, tint=0.55)
    # The door framed in orichalc (ch. 6): two jambs and a lintel on the wall's face.
    dx0 = x + (w - DOOR_W) / 2
    dx1 = dx0 + DOOR_W
    for jx in (dx0 - 0.06, dx1):
        b.cbox(t(jx), t(hy), t(BASE), t(0.06), t(0.03), t(DOOR_H), t(0.006), "orichalc", stage=0.85, tint=0.55)
    b.cbox(t(dx0 - 0.09), t(hy), t(BASE + DOOR_H), t(DOOR_W + 0.18), t(0.035), t(0.07), t(0.006), "orichalc", stage=0.85,
           tint=0.6)
    D.tiled_roof(b, x, y, w, FRONT - y, TOP, RISE, rng, along_x=False, overhang=OVER, antefix=True, tiles="roof_turquoise",
                 gable="marble")
    # An orichalc shell in the gable over the porch, facing the road.
    RF.shell_fan(b, x + w / 2, FRONT, TOP + 0.08, 0.3, normal=(0, 1), stage=0.88, ribs=9 if b.detail else 5)


def path(b):
    """The path of slabs from the steps to the road."""
    y0 = FLOOR_Y + 0.22
    b.solid("path", t(PATH[0]), t(y0), 0, t(PATH[1]), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y0 + 0.02
    while yy < 3.7:
        for k, cx in enumerate((PATH[0] + g.uniform(0.01, 0.03), PATH[0] + 0.3 + g.uniform(0.0, 0.02))):
            b.cbox(t(cx), t(yy), 0, t(0.27), t(0.32), t(0.11), t(0.03), "teal_stone" if k == 1 else "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.36


def _slope():
    """The reading desk's top: its front (south) edge at FRONT_Z, rising north by 12 cm over its depth. Returns the
    point at x and at s metres up the slope from the front edge, offset o along its normal, and the unit vectors up
    the slope and out of it (plot axes, y south)."""
    x0, y0, x1, y1 = STAND
    th = math.atan2(0.12, y1 - y0)
    u = (0.0, -math.cos(th), math.sin(th))
    n = (0.0, math.sin(th), math.cos(th))

    def at(x, s, o=0.0):
        return (x + n[0] * o, y1 - math.cos(th) * s + n[1] * o, STAND_Z + math.sin(th) * s + n[2] * o)
    return at, u, n, (y1 - y0) / math.cos(th)


def stand(b, rng):
    """Before the porch's west end: a reading desk of dark wood, its top sloping up to the north (its sheet to the
    camera), an open roll on it between its two rods, each roll on its rod with an orichalc knob on both
    ends, a title tag hanging from the front end. The rods turn (groups 1 and 2), winding the roll from the east rod
    onto the west one."""
    x0, y0, x1, y1 = STAND
    at, u, n, length = _slope()
    b.solid("lectern", t(x0), t(y0), 0, t(x1), t(y1), t(STAND_Z))
    for lx in (x0 + 0.03, x1 - 0.07):
        for ly, top in ((y1 - 0.07, STAND_Z - 0.03), (y0 + 0.03, STAND_Z + 0.09)):
            b.box(t(lx), t(ly), 0, t(0.04), t(0.04), t(top), "dark_wood", stage=0.9, tint=0.45)
    for ly in (y0 + 0.04, y1 - 0.07):  # stretchers between the legs
        b.box(t(x0 + 0.04), t(ly), t(0.12), t(x1 - x0 - 0.08), t(0.03), t(0.03), "dark_wood", stage=0.9, tint=0.4)
    c = at((x0 + x1) / 2, length / 2, -0.035)
    b.obox(_T([c])[0], (t((x1 - x0) / 2), 0.0, 0.0), tuple(t(v * length / 2) for v in u), tuple(t(v * 0.035) for v in n),
           "dark_wood", stage=0.9, tint=0.5)  # the sloping top: a board of the oak's 7 cm (R-019)
    b.prop("open roll", t(RODS[0] - 0.07), t(y0 - 0.1), t(STAND_Z), t(RODS[1] + 0.07), t(y1 + 0.1), t(STAND_Z + 0.25))
    c = at((RODS[0] + RODS[1]) / 2, length / 2, 0.002)
    b.obox(_T([c])[0], (t((RODS[1] - RODS[0]) / 2), 0.0, 0.0), tuple(t(v * (length / 2 - 0.03)) for v in u),
           tuple(t(v * 0.002) for v in n), "papyrus", stage=0.95, tint=0.75)  # the open sheet
    if b.detail:  # two columns of the Odyssey's first lines on it, the top line at the far (high) end
        import bo_letters as LT
        h = 0.0095
        rows = _lines(ODYSSEY, 0.074, h)
        for col in range(2):  # between the rolls (x 1.074-1.274), a gap of 2 cm between the columns
            for row, line in enumerate(rows[col * 11:(col + 1) * 11]):
                LT.write_on(b, line, at(RODS[0] + 0.042 + col * 0.096, length - 0.06 - row * 0.021, 0.004), (1.0, 0.0, 0.0), u, n,
                            h)
    import bo_sculpt as K
    for k, rx in enumerate(RODS):
        b.loop = k + 1 if b.detail else None
        r = ROLL_R[k]
        base = at(rx, 0.02, r)
        K.revolve(b, base, u, [(0.0, 0.0), (r, 0.0), (r, length - 0.04), (0.0, length - 0.04)], "papyrus",
                  sides=14 if b.detail else 6, stage=0.95, tint=0.6)
        if b.detail:  # the rod's ends and their knobs; the title tag hanging from the front end
            for s0, s1 in ((0.02, -0.06), (length - 0.02, length + 0.05)):
                p0, p1 = at(rx, s0, r), at(rx, s1, r)
                b.tube_path(_T([p0, p1]), t(0.007), "dark_wood", sides=6, stage=0.96)
                d = tuple(p1[i] - p0[i] for i in range(3))
                dl = math.sqrt(sum(v * v for v in d))
                K.revolve(b, p1, tuple(v / dl for v in d), [(0.0, 0.0), (0.016, 0.004), (0.016, 0.02), (0.0, 0.024)],
                          "orichalc", sides=8, stage=0.96)
            tp = at(rx, -0.035, r)
            b.box(t(rx - 0.013), t(tp[1] - 0.0015), t(tp[2] - 0.075), t(0.026), t(0.003), t(0.07), "papyrus", stage=0.97, tint=0.2)
    b.loop = None


def stand_pose(time):
    """Both rods turn once in the loop about their own axes (up the slope), the same way: the roll winds west."""
    from mathutils import Matrix, Vector
    a = 2 * math.pi * ((time % PERIOD) / PERIOD)
    at, u, _n, _l = _slope()
    axis = Vector((u[0], -u[1], u[2]))  # Blender's y is the plot's north
    out = {}
    for k, rx in enumerate(RODS):
        p = at(rx, 0.0, ROLL_R[k])
        pivot = Vector((t(p[0]), -t(p[1]), t(p[2])))
        out[k + 1] = Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, axis) @ Matrix.Translation(-pivot)
    return out


@makes("plant", "cloth")
def court(b, rng):
    """A flowering pot on the porch west of the door; in the south-west corner a marble bench for readers with a
    roll and a cushion on it, a low stele beside it with the catalogue of the library's authors; ivy on the east
    wall."""
    for px, bloom in ((0.88, "flower_red"), (3.12, "flower_yellow")):  # either side of the door, between anta and column
        D.potted_plant(b, px, 2.45, scale=0.5, rng=rng, z=BASE, name="porch flowers %.1f" % px, bloom=bloom)
    x0, y0, x1, y1 = BENCH
    seat = 0.42
    b.solid("reading bench", t(x0), t(y0), 0, t(x1), t(y1), t(seat))
    for lx in (x0 + 0.04, x1 - 0.16):  # its two marble supports carved as scrolls at the front
        b.cbox(t(lx), t(y0 + 0.08), 0, t(0.12), t(y1 - y0 - 0.1), t(seat - 0.06), t(0.012), "marble", stage=0.6, tint=0.55)
    b.cbox(t(x0), t(y0), t(seat - 0.06), t(x1 - x0), t(y1 - y0), t(0.06), t(0.012), "marble", stage=0.62, tint=0.65)
    b.solid("bench back", t(x0), t(y0 - 0.08), 0, t(x1), t(y0), t(0.82))
    b.cbox(t(x0), t(y0 - 0.08), 0, t(x1 - x0), t(0.08), t(0.78), t(0.012), "marble", stage=0.62, tint=0.6)
    b.cbox(t(x0 - 0.02), t(y0 - 0.1), t(0.78), t(x1 - x0 + 0.04), t(0.12), t(0.04), t(0.01), "marble", stage=0.64, tint=0.7)
    if b.detail:  # the arms: a marble scroll at each end
        for ex in (x0 + 0.06, x1 - 0.06):
            b.tube_path(_T([(ex, y0 + 0.02, seat), (ex, y0 + 0.12, seat + 0.1), (ex, y0 + 0.2, seat + 0.07), (ex, y0 + 0.2, seat)]),
                        t(0.04), "marble", sides=8, stage=0.64, caps=True)
    cx0, cx1 = x0 + 0.14, x0 + 0.44  # a cushion of purple cloth with a saffron edge
    b.prop("cushion", t(cx0), t(y0 + 0.03), t(seat), t(cx1), t(y1 - 0.04), t(seat + 0.06))
    b.cbox(t(cx0), t(y0 + 0.03), t(seat), t(cx1 - cx0), t(y1 - y0 - 0.07), t(0.055), t(0.018), "purple_cloth", stage=0.95, tint=0.5)
    if b.detail:
        b.box(t(cx0 - 0.003), t(y1 - 0.045), t(seat), t(cx1 - cx0 + 0.006), t(0.008), t(0.035), "saffron_cloth", stage=0.95,
              tint=0.5)
    b.prop("bench roll", t(x1 - 0.39), t(y0 + 0.08), t(seat), t(x1 - 0.13), t(y0 + 0.24), t(seat + 0.05))
    _roll_x(b, x1 - 0.38, x1 - 0.14, y0 + 0.16, seat + 0.022, 0.022)
    # The stele of the catalogue (the pinakes): a marble slab on a base, lines of names cut and painted on its face.
    sx0, sx1, sy = 0.14, 0.42, 3.74
    b.solid("catalogue stele", t(sx0), t(sy - 0.08), 0, t(sx1), t(sy + 0.08), t(1.05))
    b.cbox(t(sx0 - 0.02), t(sy - 0.1), 0, t(sx1 - sx0 + 0.04), t(0.2), t(0.1), t(0.012), "stone_cool", stage=0.6, tint=0.5)
    b.cbox(t(sx0), t(sy - 0.06), t(0.1), t(sx1 - sx0), t(0.12), t(0.88), t(0.01), "marble", stage=0.62, tint=0.68)
    b.cbox(t(sx0 - 0.015), t(sy - 0.075), t(0.98), t(sx1 - sx0 + 0.03), t(0.15), t(0.07), t(0.01), "marble", stage=0.64, tint=0.72)
    if b.detail:
        import bo_letters as LT
        LT.write(b, "ΠΙΝΑΚΕΣ", sx0 + 0.025, 0.86, 0.035, sy + 0.06, part="red_paint", stage=0.7)
        for row, name in enumerate(AUTHORS):  # the authors' names, cut and painted black
            LT.write(b, name, sx0 + 0.03, 0.77 - row * 0.07, 0.02, sy + 0.06, part="black_paint", stage=0.7)
    if b.detail:
        D.ivy(b, HALL[0] + HALL[2], HALL[1] + 0.15, 0.4, BASE, BASE + 1.7, rng, along_x=False, out=1)


def _roll_x(b, x0, x1, y, z, r):
    """A closed roll of papyrus lying along x."""
    import bo_sculpt as K
    K.revolve(b, (x0, y, z), (1.0, 0.0, 0.0), [(0.0, 0.0), (r, 0.0), (r, x1 - x0), (0.0, x1 - x0)], "papyrus",
              sides=12 if b.detail else 5, stage=0.95, tint=0.6)


@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """In the south-east corner (x 2.6-3.95, y 3.2-3.95), in sight of the camera."""
    if name == "scribe":
        scribe(b, rng)
    elif name == "papyrus":
        papyrus(b, rng)
    else:
        world_map(b, rng)


def scribe(b, rng):
    """A copyist's low table of wood with a roll open on it, an ink pot glazed black, two bronze styluses and a
    round box of rolls; a stool east of it."""
    x0, y0, x1, y1 = 2.7, 3.35, 3.5, 3.8
    zt = 0.55
    b.solid("scribe table", t(x0), t(y0), 0, t(x1), t(y1), t(zt))
    for lx in (x0 + 0.03, x1 - 0.07):
        for ly in (y0 + 0.03, y1 - 0.07):
            b.box(t(lx), t(ly), 0, t(0.04), t(0.04), t(zt - 0.07), "wood", stage=0.9, tint=0.5)
    b.box(t(x0), t(y0), t(zt - 0.07), t(x1 - x0), t(y1 - y0), t(0.07), "wood", stage=0.9, tint=0.6)  # 7 cm (R-019)
    b.prop("scribe roll", t(x0 + 0.05), t(y0 + 0.1), t(zt), t(x0 + 0.5), t(y0 + 0.34), t(zt + 0.06))
    for sx in (x0 + 0.08, x0 + 0.44):
        _roll(b, sx, y0 + 0.11, y0 + 0.33, zt + 0.025, 0.024, sides=10 if b.detail else 5)
    b.box(t(x0 + 0.1), t(y0 + 0.12), t(zt), t(0.32), t(0.2), t(0.004), "papyrus", stage=0.95, tint=0.7)
    if b.detail:  # the Iliad's first lines, the last one half copied
        import bo_letters as LT
        for row, line in enumerate(_lines(ILIAD, 0.27, 0.012)[:8]):  # the first line at the north
            LT.write_on(b, line, (x0 + 0.12, y0 + 0.14 + row * 0.022, zt + 0.004), (1.0, 0.0, 0.0), (0.0, -1.0, 0.0), (0.0, 0.0, 1.0),
                        0.012)
    ix, iy = x0 + 0.6, y0 + 0.14  # the ink pot
    b.prop("ink pot", t(ix - 0.05), t(iy - 0.05), t(zt), t(ix + 0.05), t(iy + 0.05), t(zt + 0.08))
    b.lathe(t(ix), t(iy), t(zt), [(t(0.0), 0), (t(0.04), 0), (t(0.045), t(0.04)), (t(0.025), t(0.065)), (t(0.02), t(0.07)),
                                  (t(0.0), t(0.07))], "black_glaze", sides=14 if b.detail else 6, stage=0.95)
    if b.detail:
        for k in range(2):  # the styluses lying by it
            b.tube_path(_T([(x0 + 0.56 + 0.03 * k, y0 + 0.22 + 0.02 * k, zt + 0.006), (x0 + 0.72 + 0.03 * k, y0 + 0.3 + 0.02 * k,
                                                                                         zt + 0.006)]),
                        t(0.005), "bronze", sides=5, stage=0.96, tint=0.5)
    # A round box of rolls on the table's east end.
    cx, cy, r = x1 - 0.12, y1 - 0.13, 0.08
    b.prop("capsa", t(cx - r - 0.01), t(cy - r - 0.01), t(zt), t(cx + r + 0.01), t(cy + r + 0.01), t(zt + 0.32))
    b.lathe(t(cx), t(cy), t(zt), [(t(r), 0), (t(r), t(0.2)), (t(r - 0.01), t(0.2)), (t(r - 0.01), t(0.02)), (t(0.0), t(0.02))],
            "dark_wood", sides=16 if b.detail else 6, stage=0.92, tint=0.4)
    g = random.Random(b.name.replace("_lod1", "") + " capsa")
    if b.detail:
        for j in range(5):
            a = 2 * math.pi * j / 5 + g.uniform(-0.2, 0.2)
            sx, sy = cx + 0.04 * math.cos(a), cy + 0.04 * math.sin(a)
            h = 0.24 + g.uniform(0.0, 0.06)
            b.lathe(t(sx), t(sy), t(zt + 0.02), [(t(0.02), 0), (t(0.02), t(h)), (t(0.0), t(h))], "papyrus", sides=8, stage=0.94,
                    tint=g.uniform(0.4, 0.75))
    else:
        b.lathe(t(cx), t(cy), t(zt + 0.02), [(t(r - 0.012), 0), (t(r - 0.012), t(0.26)), (t(0.0), t(0.26))], "papyrus", sides=6,
                stage=0.94, tint=0.6)
    # The stool (a diphros): a seat of boards on four legs.
    sx0, sy0 = 3.58, 3.42
    b.solid("stool", t(sx0), t(sy0), 0, t(sx0 + 0.3), t(sy0 + 0.3), t(0.42))
    for lx in (sx0 + 0.02, sx0 + 0.24):
        for ly in (sy0 + 0.02, sy0 + 0.24):
            b.box(t(lx), t(ly), 0, t(0.04), t(0.04), t(0.35), "wood", stage=0.9, tint=0.45)
    b.box(t(sx0), t(sy0), t(0.35), t(0.3), t(0.3), t(0.07), "wood", stage=0.9, tint=0.55)


def papyrus(b, rng):
    """A drying frame of wood: two posts and a bar, fresh sheets of papyrus hung over the bar; a round box of rolls
    on the ground before it."""
    px0, px1, py = 2.75, 3.8, 3.55
    h = 1.05
    for px in (px0, px1):
        b.solid("frame post", t(px - 0.03), t(py - 0.03), 0, t(px + 0.03), t(py + 0.03), t(h + 0.03))
        b.box(t(px - 0.03), t(py - 0.03), 0, t(0.06), t(0.06), t(h + 0.03), "wood", stage=0.9, tint=0.5)
    b.solid("frame bar", t(px0 - 0.035), t(py - 0.035), t(h - 0.04), t(px1 + 0.035), t(py + 0.035), t(h + 0.03))
    b.box(t(px0 - 0.035), t(py - 0.035), t(h - 0.04), t(px1 - px0 + 0.07), t(0.07), t(0.07), "wood", stage=0.9, tint=0.55)
    g = random.Random(b.name.replace("_lod1", "") + " sheets")
    sheets = 4
    span = (px1 - px0 - 0.1) / sheets
    for k in range(sheets):
        sx0 = px0 + 0.05 + k * span + 0.02
        sx1 = sx0 + span - 0.04
        drop = 0.42 + g.uniform(-0.04, 0.04)
        # hung on the bar, touching it (the bar's box covers them, ch. 3 point 6a)

        def sheet(u, v, sx0=sx0, sx1=sx1, drop=drop):  # over the bar, hanging both sides
            side = -1 if v < 0.5 else 1
            f = abs(v - 0.5) * 2
            yy = py + side * (0.036 + 0.012 * f)
            zz = h + 0.031 - drop * f
            return t(sx0 + (sx1 - sx0) * u), t(yy), t(zz)
        b.surface(sheet, 3 if b.detail else 1, 8 if b.detail else 2, "papyrus", stage=0.95, tint=g.uniform(0.55, 0.8))
    cx, cy, r = 3.25, 3.82, 0.09
    b.prop("capsa", t(cx - r - 0.01), t(cy - r - 0.01), 0, t(cx + r + 0.01), t(cy + r + 0.01), t(0.34))
    b.lathe(t(cx), t(cy), 0, [(t(r), 0), (t(r), t(0.22)), (t(r - 0.01), t(0.22)), (t(r - 0.01), t(0.02)), (t(0.0), t(0.02))],
            "dark_wood", sides=16 if b.detail else 6, stage=0.92, tint=0.4)
    b.lathe(t(cx), t(cy), t(0.02), [(t(r - 0.014), 0), (t(r - 0.014), t(0.3)), (t(0.0), t(0.3))], "papyrus",
            sides=12 if b.detail else 6, stage=0.94, tint=0.6)


def world_map(b, rng):
    """A round board of wood on an easel, tilted back to the camera, the inhabited world painted on it: the round
    Ocean a sea-blue ring, the land ochre, the inner sea blue across its middle, the city a red dot (a painted
    pinax, as the Ionian maps were drawn)."""
    cx, cy, cz = 3.3, 3.5, 0.95
    rd = 0.34
    tilt = math.radians(20)
    n = (0.55 * math.cos(tilt), 0.83 * math.cos(tilt), math.sin(tilt))  # out of its face: south-east and up
    nl = math.sqrt(sum(v * v for v in n))
    n = tuple(v / nl for v in n)
    b.prop("map", t(cx - rd - 0.05), t(cy - 0.3), 0, t(cx + rd + 0.05), t(cy + 0.3), t(cz + rd + 0.06))
    # The easel: two front legs and a back one, a ledge the board stands on.
    for lx, ly, top in ((cx - 0.22, cy + 0.12, cz - 0.2), (cx + 0.22, cy - 0.05, cz - 0.2), (cx - 0.05, cy - 0.25, cz + 0.2)):
        b.tube_path(_T([(lx, ly, 0.0), (lx + (cx - lx) * 0.2, ly + (cy - ly) * 0.2, top)]), t(0.018), "wood",
                    sides=6 if b.detail else 4, stage=0.9, tint=0.5)
    import bo_sculpt as K
    back = (cx - n[0] * 0.03, cy - n[1] * 0.03, cz - n[2] * 0.03)
    K.revolve(b, back, n, [(0.0, 0.0), (rd, 0.0), (rd, 0.03), (0.0, 0.03)], "wood", sides=32 if b.detail else 10, stage=0.9,
              tint=0.55)  # the board, 3 cm

    def layer(o, r0, r1, part, centre=(0.0, 0.0), squash=1.0):
        p = (cx + n[0] * o, cy + n[1] * o, cz + n[2] * o)
        if centre != (0.0, 0.0):
            ux, uy, uz = _face_axes(n)
            p = (p[0] + ux[0] * centre[0] + uy[0] * centre[1], p[1] + ux[1] * centre[0] + uy[1] * centre[1],
                 p[2] + ux[2] * centre[0] + uy[2] * centre[1])
        prof = [(r0, 0.0), (r1, 0.0), (r1, 0.003), (r0, 0.003)] if r0 > 0 else [(0.0, 0.0), (r1, 0.0), (r1, 0.003), (0.0, 0.003)]
        faces, _frame = K.revolve(b, p, n, prof, part, sides=32 if b.detail else 10, stage=0.93)
        return faces
    layer(-0.002, 0.27, rd, "blue_paint")  # the Ocean round the world
    layer(-0.002, 0.0, 0.27, "ochre")  # the land
    if b.detail:  # the inner sea across the middle, a smaller one to the north-east, the city a red dot
        for (u, v, r) in ((-0.1, 0.0, 0.07), (-0.02, -0.01, 0.075), (0.06, 0.01, 0.065), (0.12, 0.06, 0.04)):
            layer(0.0005, 0.0, r, "blue_paint", centre=(u, v))
        layer(0.0005, 0.0, 0.035, "blue_paint", centre=(0.07, 0.15))
        layer(0.003, 0.0, 0.014, "red_paint", centre=(-0.03, 0.09))


def _face_axes(n):
    """Two unit vectors on a face with normal n: level along it, and up it."""
    ux = (n[1], -n[0], 0.0)
    ul = math.sqrt(ux[0] ** 2 + ux[1] ** 2)
    ux = (ux[0] / ul, ux[1] / ul, 0.0)
    uy = (n[1] * ux[2] - n[2] * ux[1], n[2] * ux[0] - n[0] * ux[2], n[0] * ux[1] - n[1] * ux[0])
    if uy[2] < 0:
        uy = tuple(-v for v in uy)
    return ux, uy, n


def build(b, rng, story_name, room):
    hall(b, rng, room)
    path(b)
    stand(b, rng)
    court(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 25)
    b.scaffold(height=t(3.6))
    if not b.detail:
        return
    b.loop_anim = (PERIOD, stand_pose)
    b.loop_allow = ("lectern", "open roll")
