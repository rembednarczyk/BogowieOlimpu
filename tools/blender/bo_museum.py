"""The museum (Museum; P:12, docs/gameplay/15-atlantyda.md; docs/STYL-BUDOWLI.md ch. 65).

Mechanics unchanged (data/buildings.json, data/building_stats.json): an Atlantean building, 6x6 by a road, one to a
city, 50 workers, a risk of fire (M 8 to O 10) and of falling down (B 8 to O 20), a good neighbour (appeal +12, -3
every 2 tiles within 4); curators trained at the university come to it, and while it works the whole city gains
culture; Apollo sanctifies it. Pattern (S-008, eZeus, analysis only): one image of the building and a work overlay;
in the reference it is one of the tallest buildings of the science group (ch. 4: 171 px, 5.2 figures). Our own
(common knowledge, no shapes taken): the Museion of Alexandria, a house of the Muses where the learned kept their
collections; the round halls (tholoi) of Greek sanctuaries; the treasuries of Delphi and Olympia full of offerings
and spoils; the bones of sea monsters and "giants" kept in temples (whale bones shown as the beast of Joppa's,
Pliny; Pausanias); bronzes raised from wrecks at sea; the geared calendar raised from the wreck off Antikythera, a bronze
dial whose hands showed the Sun and the Moon in the zodiac, turned by a crank. Atlantis (ch. 6): marble, sea
turquoise tiles, a dome, orichalc on the door, the statues and the dome's top, waves, water by the building.

The museum (12 x 12 m, x east, y south, the camera from the south-east): a round hall of marble ashlar on a round
step at the back, under a dome of turquoise tiles with a little lantern and an orichalc finial; two gallery wings
beside it, their gables to the court, each with an orichalc shell. In the court: two orichalc statues on
pedestals by the path to the door; west of them the great dial of the sea (the work loop: the crank turns the
pinion, the great wheel and the Sun's hand go round once, the Moon's hand four times); east a long basin with two
shells. The story in the south-east corner on the grass, a cypress in the south-west.
"""
import math
import random

import bo_detail as D
import bo_observatory as OB
import bo_palace as P
import bo_refinery as RF
import bo_university as UN
from bo_asset import makes
from bo_detail import t

RC = (6.0, 2.9)  # the round hall's middle
BASE = 0.3  # its floor: the top of the round step
POD_R = 2.75
DRUM_R, DRUM_T, DRUM_TOP = 2.3, 0.4, 5.6
DOOR_W, DOOR_H = 1.3, 2.8
EAVE = (2.62, 5.35)  # the dome's eaves (radius, height)
CROWN = (0.62, 8.0)  # its top edge round the lantern
BOW = -0.5  # the dome swells up from the cone between them
LANTERN_R, LANTERN_H = 0.36, 0.62
WINGS = {"w": (0.3, 0.6, 2.65, 4.3), "e": (9.05, 0.6, 2.65, 4.3)}  # x, y, w, d
WING_H = 3.4
WING_TOP = BASE + WING_H
WING_RISE = 0.95
FRONT = 4.9  # the wings' front faces
PAVE = 0.14
COURT = (1.0, 5.7, 10.9, 8.8)  # x0, y0, x1, y1
STRIPS = ((1.0, 4.1), (7.9, 10.9))  # the paving in front of the wings, beside the round step
PATH = (5.6, 6.4)
STATUES = ((4.3, 6.55), (7.7, 6.55))
PED = (0.5, 1.15)  # the pedestals' half width and top
STATUE_SCALE = 5.0
DIAL = (2.6, 7.6, 1.75)  # the dial's middle: x, its front face's y, z
DIAL_R = 0.5
GEAR_R, PINION_R = 0.62, 0.62 / 3
GEAR_Y = (7.46, 7.51)
PINION_A = math.radians(-35)
PINION = (DIAL[0] + (GEAR_R + PINION_R) * math.cos(PINION_A), DIAL[2] + (GEAR_R + PINION_R) * math.sin(PINION_A))
CRANK_R = 0.16
PIER = (2.3, 7.25, 2.9, 7.65, 1.0)
POOL = (8.4, 6.2, 10.6, 8.1)
PERIOD = 12.0
STORIES = {"ketos": "kości potwora morskiego: łuk z dwóch kości szczęki nad marmurową podstawą z czterema kręgami i napisem ΚΗΤΟΣ",
           "wreck": "znaleziska z morza: brązowa głowa boga na kozłach, kamienna kotwica i amfory z pąklami",
           "trophy": "trofeum: dębowy słup w zbroi, z hełmem z grzebieniem, tarczą i włócznią, na kamiennej podstawie"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _ring_solids(b, name, cx, cy, r0, r1, z0, z1, n=16, block="main"):
    """A ring as n boxes round its arcs (OB.ring_solids about any middle)."""
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        xs = [r * math.cos(a) for r in (r0, r1) for a in (a0, a1, (a0 + a1) / 2)]
        ys = [r * math.sin(a) for r in (r0, r1) for a in (a0, a1, (a0 + a1) / 2)]
        b.solid(name, t(cx + min(xs)), t(cy + min(ys)), t(z0), t(cx + max(xs)), t(cy + max(ys)), t(z1), block=block)


def _disc_solids(b, name, cx, cy, r, z0, z1, block="main"):
    h = r * 0.7
    b.solid(name, t(cx - h), t(cy - h), t(z0), t(cx + h), t(cy + h), t(z1), block=block)
    _ring_solids(b, name, cx, cy, h * 0.95, r, z0, z1, block=block)


def step(b, rng):
    """The round step under the hall: a ring of slabs of blue-grey stone on a core."""
    cx, cy = RC
    _disc_solids(b, "round step", cx, cy, POD_R, 0.0, BASE)
    if not b.detail:
        b.lathe(t(cx), t(cy), 0, [(t(POD_R), 0), (t(POD_R), t(BASE)), (t(0.0), t(BASE))], "stone_cool", sides=24, stage=0.05)
        return
    b.lathe(t(cx), t(cy), 0, [(t(POD_R - 0.45), 0), (t(POD_R - 0.45), t(BASE - 0.004)), (t(0.0), t(BASE - 0.004))], "stone_cool",
            sides=48, stage=0.05, tint=0.4)
    n = int(2 * math.pi * POD_R / 0.85)
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        gap = 0.006 / POD_R
        _sector(b, cx, cy, POD_R - 0.45, POD_R, a0 + gap, a1 - gap, 0.0, BASE, "stone_cool", 0.06, rng.uniform(0.35, 0.65))


def _sector(b, cx, cy, r0, r1, a0, a1, z0, z1, part, stage, tint, segs=2):
    saved = OB.C
    OB.C = (cx, cy)
    try:
        OB.sector(b, r0, r1, a0, a1, z0, z1, part, stage=stage, tint=tint, segs=segs)
    finally:
        OB.C = saved


def drum(b, rng):
    """The round hall: marble ashlar course on course with the joints offset, a mortar core behind; the door to the
    south with marble jambs and lintel and two orichalc leaves with panels; a wreath over it; under the dome a band
    of painted waves and an orichalc coping."""
    cx, cy = RC
    _disc_solids(b, "round hall", cx, cy, DRUM_R, BASE, DRUM_TOP)
    r_out, r_in = DRUM_R, DRUM_R - DRUM_T
    door_half = (DOOR_W / 2) / r_out
    if not b.detail:
        b.lathe(t(cx), t(cy), t(BASE), [(t(r_out), 0), (t(r_out), t(DRUM_TOP - BASE)), (t(0.0), t(DRUM_TOP - BASE))], "marble",
                sides=24, stage=0.3, tint=0.55)
    else:
        b.lathe(t(cx), t(cy), t(BASE), [(t(r_in + 0.03), 0), (t(r_in + 0.03), t(DRUM_TOP - BASE)), (t(0.0), t(DRUM_TOP - BASE))],
                "mortar", sides=48, stage=0.3, tint=0.45)
        courses = 18
        ch = (DRUM_TOP - BASE) / courses
        n = 26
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
                       "marble", stage=0.2 + 0.4 * k / courses, tint=rng.uniform(0.45, 0.75))
    jw = 0.16
    for s in (-1, 1):  # the jambs
        b.box(t(cx + s * (DOOR_W / 2 + jw / 2) - jw / 2), t(cy + r_in - 0.02), t(BASE), t(jw), t(DRUM_T + 0.07), t(DOOR_H), "marble",
              stage=0.3, tint=0.7)
    b.box(t(cx - DOOR_W / 2 - jw), t(cy + r_in - 0.02), t(BASE + DOOR_H), t(DOOR_W + 2 * jw), t(DRUM_T + 0.07), t(0.3), "marble",
          stage=0.4, tint=0.7)  # the lintel
    for s in (-1, 1):  # the two orichalc leaves, set back in the wall
        b.box(t(cx + (s - 1) * DOOR_W / 4 + 0.006), t(cy + r_in + 0.1), t(BASE + 0.03), t(DOOR_W / 2 - 0.012), t(0.05),
              t(DOOR_H - 0.03), "orichalc", stage=0.85, tint=0.5)
        if b.detail:
            for zz, hh in ((0.45, 0.85), (1.45, 0.75), (2.35, 0.3)):
                b.box(t(cx + (s - 1) * DOOR_W / 4 + 0.09), t(cy + r_in + 0.15), t(BASE + zz), t(DOOR_W / 2 - 0.18), t(0.015), t(hh),
                      "orichalc", stage=0.86, tint=0.75)
            b.lathe(t(cx + s * 0.07), t(cy + r_in + 0.165), t(BASE + 1.3), [(t(0.03), 0), (t(0.03), t(0.02)), (t(0.0), t(0.02))],
                    "orichalc", sides=10, stage=0.87, tint=0.9)  # a knob
    b.box(t(cx - DOOR_W / 2), t(cy + r_in - 0.02), t(BASE), t(DOOR_W), t(DRUM_T + 0.07), t(0.03), "marble", stage=0.3)
    if b.detail:
        b.prop("door wreath", t(cx - 0.22), t(cy + r_out - 0.1 + 0.1), t(BASE + DOOR_H + 0.4), t(cx + 0.22), t(cy + r_out + 0.14),
               t(BASE + DOOR_H + 0.86))
        D.wreath(b, D.Wall(cx - 1.0, cy + r_out + 0.06, 2.0, "x", BASE, DRUM_TOP - BASE, 0.1, outward=-1), 1.0,
                 DOOR_H + 0.62, radius=0.17, rng=rng)
    # Under the dome: a sea-blue band with waves curling on it, the orichalc coping over it.
    zb = DRUM_TOP - 0.5
    sides = 96 if b.detail else 24
    if b.detail:
        OB.band(b, t(cx), t(cy), t(zb), [(t(r_out + 0.003), 0), (t(r_out + 0.003), t(0.18))], "blue_paint", sides=sides, stage=0.62,
                tint=0.55)
        n = 64
        for i in range(n):
            a = 2 * math.pi * i / n
            pts = []
            for j in range(9):
                f = j / 8
                ang = a + (2 * math.pi / n) * (0.1 + 0.7 * f)
                zz = zb + 0.03 + 0.1 * math.sin(math.pi * min(1.0, f * 1.25))
                if f > 0.8:
                    zz -= 0.05 * (f - 0.8) / 0.2
                rr = r_out + 0.008
                pts.append((t(cx + rr * math.cos(ang)), t(cy + rr * math.sin(ang)), t(zz)))
            b.tube_path(pts, t(0.008), "white_paint", sides=4, stage=0.63, caps=False)
    OB.band(b, t(cx), t(cy), t(DRUM_TOP - 0.08), [(t(r_out - 0.02), 0), (t(r_out + 0.06), 0), (t(r_out + 0.07), t(0.08)),
                                                  (t(r_out - 0.02), t(0.08)), (t(r_out - 0.02), 0)], "orichalc", sides=sides,
            stage=0.64, tint=0.6)


def dome(b, rng):
    """The dome of turquoise tiles (OB.ring_roof swelling up), a marble lantern on its top with round windows
    under an orichalc cap, an orichalc ball and spike on that."""
    cx, cy = RC
    OB.ring_roof(b, rng, cx, cy, EAVE[0], EAVE[1], CROWN[0], CROWN[1], bow=BOW, dome=True)
    z0, z1 = CROWN[1] - 0.15, CROWN[1] + LANTERN_H
    b.solid("lantern", t(cx - LANTERN_R), t(cy - LANTERN_R), t(DRUM_TOP), t(cx + LANTERN_R), t(cy + LANTERN_R), t(z1 + 0.97))
    sides = 24 if b.detail else 10
    b.lathe(t(cx), t(cy), t(z0), [(t(LANTERN_R), 0), (t(LANTERN_R), t(z1 - z0)), (t(0.0), t(z1 - z0))], "marble", sides=sides,
            stage=0.9, tint=0.65)
    if b.detail:
        for k in range(6):  # round windows, dark glass of the lantern's shadow (dark wood shutters behind)
            a = 2 * math.pi * (k + 0.5) / 6
            p = (cx + (LANTERN_R + 0.004) * math.cos(a), cy + (LANTERN_R + 0.004) * math.sin(a), CROWN[1] + 0.3)
            q = (cx + (LANTERN_R + 0.02) * math.cos(a), cy + (LANTERN_R + 0.02) * math.sin(a), CROWN[1] + 0.3)
            b.tube_path(_T([p, q]), t(0.1), "orichalc", sides=12, stage=0.91, tint=0.55)
            q2 = (cx + (LANTERN_R + 0.024) * math.cos(a), cy + (LANTERN_R + 0.024) * math.sin(a), CROWN[1] + 0.3)
            b.tube_path(_T([q, q2]), t(0.075), "dark_wood", sides=12, stage=0.91, tint=0.2)
    b.lathe(t(cx), t(cy), t(z1), [(t(LANTERN_R + 0.08), 0), (t(LANTERN_R + 0.08), t(0.05)), (t(LANTERN_R - 0.02), t(0.12)),
                                  (t(0.24), t(0.26)), (t(0.1), t(0.36)), (t(0.0), t(0.38))], "orichalc", sides=sides, stage=0.92,
            tint=0.6, smooth=b.detail)  # the cap
    import bo_sculpt as K
    K.blob(b, (cx, cy, z1 + 0.47), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.1, "orichalc",
           rings=8 if b.detail else 4, segs=10 if b.detail else 6, stage=0.93, tint=0.75)
    b.lathe(t(cx), t(cy), t(z1 + 0.55), [(t(0.035), 0), (t(0.0), t(0.42))], "orichalc", sides=8 if b.detail else 4, stage=0.93,
            tint=0.8)  # the spike


def wing(b, rng, room, side):
    """A gallery wing: marble ashlar on a footing, a door to the court with a wreath, a window in each end wall's
    middle; a gable roof of turquoise tiles along y, its gable to the court with an orichalc shell and a band of
    waves under it."""
    x, y, w, d = WINGS[side]
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=BASE, rng=rng, group="wing " + side)
    room(b, rng, x, y, w, d, BASE, WING_H, thick=0.34, part="marble", block=(0.5, 0.28),
         doors=[("s", (w - 0.9) / 2, 0.9, 2.0)], windows=[("e", "mid", 0.45, 1.3, 0.75), ("w", "mid", 0.45, 1.3, 0.75)],
         wreath=True, ornate=True, group="wing " + side)
    dx0 = x + (w - 0.9) / 2
    for jx in (dx0 - 0.06, dx0 + 0.9):  # the door's orichalc frame
        b.cbox(t(jx), t(y + d), t(BASE), t(0.06), t(0.03), t(2.0), t(0.006), "orichalc", stage=0.85, tint=0.55)
    b.cbox(t(dx0 - 0.09), t(y + d), t(BASE + 2.0), t(1.08), t(0.035), t(0.07), t(0.006), "orichalc", stage=0.85, tint=0.6)
    D.tiled_roof(b, x, y, w, d, WING_TOP, WING_RISE, rng, along_x=False, overhang=0.3, antefix=True, tiles="roof_turquoise",
                 gable="marble", group="wing " + side)
    RF.shell_fan(b, x + w / 2, y + d, WING_TOP + 0.1, 0.36, normal=(0, 1), stage=0.88, ribs=9 if b.detail else 5)
    UN.waves(b, (x + 0.15, y + d), w - 0.3, "x", (0, 1), BASE + 2.95)


def court(b, rng):
    """The court's paving of marble slabs, every third a turquoise stone; strips in front of the wings beside the
    round step; the path of slabs to the road."""
    x0, y0, x1, y1 = COURT
    g = random.Random(b.name.replace("_lod1", "") + " court")
    b.solid("court paving", t(x0), t(y0), 0, t(x1), t(y1), t(PAVE), block="court")
    for sx0, sx1 in STRIPS:
        b.solid("court paving", t(sx0), t(FRONT + 0.05), 0, t(sx1), t(y0), t(PAVE), block="court")
    if b.detail:
        rows = [(y0, y1, x0, x1)] + [(FRONT + 0.05, y0, sx0, sx1) for sx0, sx1 in STRIPS]
        for ya, yb, xa, xb in rows:
            nx = max(1, int(round((xb - xa) / 0.62)))
            sx = (xb - xa) / nx
            yy, row = ya, 0
            while yy < yb - 0.01:
                dy = min(0.45, yb - yy)
                for i in range(nx):
                    part = "teal_stone" if (i + row) % 3 == 0 else "marble"
                    b.cbox(t(xa + i * sx + 0.004), t(yy + 0.004), 0, t(sx - 0.008), t(dy - 0.008), t(PAVE), t(0.008), part,
                           stage=0.07, tint=g.uniform(0.4, 0.7))
                yy += 0.45
                row += 1
    else:
        b.box(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(PAVE), "marble", stage=0.07, tint=0.55)
        for sx0, sx1 in STRIPS:
            b.box(t(sx0), t(FRONT + 0.05), 0, t(sx1 - sx0), t(y0 - FRONT - 0.05), t(PAVE), "marble", stage=0.07, tint=0.55)
    b.solid("path", t(PATH[0]), t(y1), 0, t(PATH[1]), t(11.98), t(PAVE), block="path")
    yy = y1 + 0.02
    while yy < 11.9:
        for k, px in enumerate((PATH[0] + g.uniform(0.0, 0.02), PATH[0] + 0.4 + g.uniform(0.0, 0.01))):
            b.cbox(t(px), t(yy), 0, t(0.38), t(min(0.36, 11.97 - yy)), t(PAVE), t(0.015), "teal_stone" if k == 1 else "stone_cool",
                   stage=0.1, tint=g.uniform(0.35, 0.65))
        yy += 0.39


def statues(b, rng):
    """Two orichalc statues on marble pedestals by the path (ch. 6: orichalc on statues): the reveller with the
    raised cup and the staff of the automaton's shrine (bo_inventors), five times its size, on a pedestal with a
    band of waves; the west one looks east, the east one west, both toward the path."""
    import bo_inventors as IW
    import bo_sculpt as K
    hw, top = PED
    for k, (sx, sy) in enumerate(STATUES):
        b.solid("pedestal", t(sx - hw), t(sy - hw), t(PAVE), t(sx + hw), t(sy + hw), t(top))
        b.cbox(t(sx - hw), t(sy - hw), t(PAVE), t(2 * hw), t(2 * hw), t(0.14), t(0.012), "marble", stage=0.3, tint=0.5)
        b.cbox(t(sx - hw + 0.06), t(sy - hw + 0.06), t(PAVE + 0.14), t(2 * hw - 0.12), t(2 * hw - 0.12), t(top - PAVE - 0.26),
               t(0.01), "marble", stage=0.32, tint=0.65)
        b.cbox(t(sx - hw), t(sy - hw), t(top - 0.12), t(2 * hw), t(2 * hw), t(0.12), t(0.012), "marble", stage=0.34, tint=0.55)
        UN.waves(b, (sx - hw + 0.1, sy + hw - 0.06), 2 * hw - 0.2, "x", (0, 1), top - 0.48)
        UN.waves(b, (sx + hw - 0.06, sy - hw + 0.1), 2 * hw - 0.2, "y", (1, 0), top - 0.48)
        m = b.mark()
        IW._statuette(b, 0.0, 0.0, 0.0, K)
        turn = math.pi / 2 if k == 0 else -math.pi / 2  # the figure faced south (+y); now east or west
        c, s = math.cos(turn), math.sin(turn)
        b.bm.faces.ensure_lookup_table()
        b.bm.verts.index_update()
        seen = set()
        for i in range(m, len(b.bm.faces)):
            for v in b.bm.faces[i].verts:
                if v.index in seen:
                    continue
                seen.add(v.index)
                px, py, pz = v.co.x, -v.co.y, v.co.z  # tiles, plot y
                rx, ry = px * c - py * s, px * s + py * c
                v.co.x = t(sx) + rx * STATUE_SCALE
                v.co.y = -(t(sy) + ry * STATUE_SCALE)
                v.co.z = t(top) + pz * STATUE_SCALE
        b.solid_since("statue", m)


def dial(b, rng):
    """The great dial of the sea on a marble pier: a bronze plate facing south with an orichalc rim, the twelve
    signs as orichalc studs and the days as black ticks; behind it the great bronze wheel with 36 teeth on the
    axle (group 1, with the Sun's hand of orichalc and its disc); the pinion of 12 teeth on its own post meshing with
    it, a crank on its axle at the front (group 2); the Moon's hand with a silver ball (group 3)."""
    import bo_inventors as IW
    import bo_sculpt as K
    dx, dy, dz = DIAL
    det = b.detail
    x0, y0, x1, y1, ztop = PIER
    b.solid("dial pier", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(ztop))
    b.cbox(t(x0), t(y0), t(PAVE), t(x1 - x0), t(y1 - y0), t(ztop - PAVE - 0.08), t(0.012), "marble", stage=0.3, tint=0.6)
    b.cbox(t(x0 - 0.04), t(y0 - 0.04), t(ztop - 0.08), t(x1 - x0 + 0.08), t(y1 - y0 + 0.08), t(0.08), t(0.01), "marble",
           stage=0.32, tint=0.7)
    UN.waves(b, (x0 + 0.06, y1), x1 - x0 - 0.12, "x", (0, 1), ztop - 0.4)
    px, pz = PINION
    b.prop("dial", t(dx - GEAR_R - 0.05), t(GEAR_Y[0] - 0.22), t(ztop), t(px + PINION_R + 0.05), t(dy + 0.29),
           t(dz + GEAR_R + 0.05))
    b.prop("dial post", t(px - 0.04), t(GEAR_Y[0] - 0.22), t(PAVE), t(px + 0.04), t(GEAR_Y[0] - 0.1), t(ztop))
    sides = 40 if det else 14
    # The fixed axle from the hands to its upright behind the wheel; the upright on the pier.
    IW._y_disc(b, dx, GEAR_Y[0] - 0.18, dy + 0.12, dz, 0.022, "bronze", 8 if det else 4, 0.9)
    b.box(t(dx - 0.04), t(GEAR_Y[0] - 0.18), t(ztop), t(0.08), t(0.08), t(dz - ztop + 0.05), "bronze", stage=0.9, tint=0.45)
    # The plate, its rim, the signs and the days.
    IW._y_disc(b, dx, dy - 0.04, dy, dz, DIAL_R, "bronze", sides, 0.9, tint=0.55)
    rim = [(dx + DIAL_R * math.cos(2 * math.pi * i / sides), dy + 0.005, dz + DIAL_R * math.sin(2 * math.pi * i / sides))
           for i in range(sides + 1)]
    b.tube_path(_T(rim), t(0.018), "orichalc", sides=6 if det else 4, stage=0.91, tint=0.6, caps=False)
    if det:
        for k in range(12):
            a = 2 * math.pi * k / 12
            p = (dx + 0.43 * math.cos(a), dy + 0.006, dz + 0.43 * math.sin(a))
            b.obox(_T([p])[0], (t(0.018 * math.cos(a)), 0, t(0.018 * math.sin(a))), (0, t(0.006), 0),
                   (t(-0.012 * math.sin(a)), 0, t(0.012 * math.cos(a))), "orichalc", stage=0.92, tint=0.7)
        for k in range(36):
            a = 2 * math.pi * (k + 0.5) / 36
            p = (dx + 0.34 * math.cos(a), dy + 0.001, dz + 0.34 * math.sin(a))
            b.obox(_T([p])[0], (t(0.03 * math.cos(a)), 0, t(0.03 * math.sin(a))), (0, t(0.0015), 0),
                   (t(-0.004 * math.sin(a)), 0, t(0.004 * math.cos(a))), "black_paint", stage=0.93)
        ring = [(dx + 0.25 * math.cos(2 * math.pi * i / 32), dy + 0.002, dz + 0.25 * math.sin(2 * math.pi * i / 32)) for i in range(33)]
        b.tube_path(_T(ring), t(0.006), "orichalc", sides=4, stage=0.92, tint=0.6, caps=False)
    # Group 1: the great wheel behind the plate, its spokes and teeth; the Sun's hand at the front.
    b.loop = 1 if det else None
    IW._y_disc(b, dx, GEAR_Y[0], GEAR_Y[1], dz, GEAR_R - 0.03, "bronze", sides, 0.9, tint=0.45)
    if det:
        IW._teeth_y(b, dx, (GEAR_Y[0] + GEAR_Y[1]) / 2, dz, GEAR_R, 36, GEAR_Y[1] - GEAR_Y[0], tooth=0.05)
        for k in range(4):  # windows cut between the spokes (dark wood behind)
            a = 2 * math.pi * (k + 0.5) / 4
            p = (dx + 0.38 * math.cos(a), GEAR_Y[0] - 0.001, dz + 0.38 * math.sin(a))
            b.obox(_T([p])[0], (t(0.1 * math.cos(a)), 0, t(0.1 * math.sin(a))), (0, t(0.002), 0),
                   (t(-0.07 * math.sin(a)), 0, t(0.07 * math.cos(a))), "black_paint", stage=0.91)
    IW._y_disc(b, dx, dy + 0.02, dy + 0.06, dz, 0.045, "orichalc", 12 if det else 5, 0.93, tint=0.7)  # the hub
    b.obox((t(dx + 0.2), t(dy + 0.04), t(dz)), (t(0.25), 0, 0), (0, t(0.01), 0), (0, 0, t(0.018)), "orichalc", stage=0.93, tint=0.65)
    IW._y_disc(b, dx + 0.36, dy + 0.03, dy + 0.055, dz, 0.06, "orichalc", 14 if det else 6, 0.94, tint=0.85)  # the Sun
    if det:
        for k in range(8):  # its rays
            a = 2 * math.pi * k / 8
            p = (dx + 0.36 + 0.075 * math.cos(a), dy + 0.042, dz + 0.075 * math.sin(a))
            b.obox(_T([p])[0], (t(0.02 * math.cos(a)), 0, t(0.02 * math.sin(a))), (0, t(0.008), 0),
                   (t(-0.008 * math.sin(a)), 0, t(0.008 * math.cos(a))), "orichalc", stage=0.94, tint=0.9)
    # Group 3: the Moon's hand in front of the Sun's.
    b.loop = 3 if det else None
    b.obox((t(dx - 0.13), t(dy + 0.075), t(dz)), (t(0.15), 0, 0), (0, t(0.008), 0), (0, 0, t(0.014)), "bronze", stage=0.94, tint=0.6)
    K.blob(b, (dx - 0.27, dy + 0.085, dz), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.045, "silver",
           rings=8 if det else 4, segs=10 if det else 6, stage=0.95, tint=0.6)
    IW._y_disc(b, dx, dy + 0.07, dy + 0.1, dz, 0.03, "bronze", 10 if det else 5, 0.95, tint=0.5)
    # Group 2: the pinion, its axle, the crank at the front.
    b.loop = 2 if det else None
    IW._y_disc(b, px, GEAR_Y[0], GEAR_Y[1], pz, PINION_R - 0.03, "bronze", 20 if det else 8, 0.9, tint=0.5)
    if det:
        IW._teeth_y(b, px, (GEAR_Y[0] + GEAR_Y[1]) / 2, pz, PINION_R, 12, GEAR_Y[1] - GEAR_Y[0], tooth=0.05)
    IW._y_disc(b, px, GEAR_Y[0] - 0.12, dy + 0.14, pz, 0.018, "bronze", 8 if det else 4, 0.9)
    b.obox((t(px), t(dy + 0.13), t(pz - CRANK_R / 2)), (t(0.02), 0, 0), (0, t(0.012), 0), (0, 0, t(CRANK_R / 2 + 0.02)), "bronze",
           stage=0.92, tint=0.5)  # the crank's arm, pointing down at rest
    IW._y_disc(b, px, dy + 0.13, dy + 0.26, pz - CRANK_R, 0.022, "dark_wood", 8 if det else 4, 0.93, tint=0.5)  # its handle
    b.loop = None
    # The pinion's post from the paving to its axle, behind the wheels.
    b.box(t(px - 0.035), t(GEAR_Y[0] - 0.18), t(PAVE), t(0.07), t(0.07), t(pz - PAVE + 0.04), "bronze", stage=0.9, tint=0.45)


def dial_pose(time):
    """The crank and pinion turn three times, the great wheel and the Sun once the other way, the Moon four
    times (12 s)."""
    from mathutils import Matrix, Vector
    a = 2 * math.pi * (time % PERIOD) / PERIOD

    def about(px, pz, ang):
        p = Vector((t(px), 0.0, t(pz)))
        return Matrix.Translation(p) @ Matrix.Rotation(ang, 4, "Y") @ Matrix.Translation(-p)
    dx, _dy, dz = DIAL
    return {1: about(dx, dz, a), 2: about(PINION[0], PINION[1], -3 * a), 3: about(dx, dz, 4 * a)}


@makes("water")
def pool(b, rng):
    """East of the path: a long basin of blue-grey stone with water in it, two orichalc shells on marble posts at
    its north rim (ch. 6: water by the building)."""
    import bo_sculpt as K
    x0, y0, x1, y1 = POOL
    h, wall = 0.42, 0.12
    b.solid("basin", t(x0), t(y0), t(PAVE), t(x1), t(y1), t(PAVE + h))
    b.cbox(t(x0), t(y0), t(PAVE), t(x1 - x0), t(y1 - y0), t(0.1), t(0.01), "stone_cool", stage=0.3, tint=0.45)
    for (ax, ay, w, d) in ((x0, y0, x1 - x0, wall), (x0, y1 - wall, x1 - x0, wall), (x0, y0 + wall, wall, y1 - y0 - 2 * wall),
                           (x1 - wall, y0 + wall, wall, y1 - y0 - 2 * wall)):
        b.cbox(t(ax), t(ay), t(PAVE + 0.1), t(w), t(d), t(h - 0.1), t(0.012), "stone_cool", stage=0.31, tint=0.55)
    b.box(t(x0 + wall), t(y0 + wall), t(PAVE + 0.1), t(x1 - x0 - 2 * wall), t(y1 - y0 - 2 * wall), t(0.24), "water", stage=0.95)
    for k, sx in enumerate((x0 + 0.65, x1 - 0.65)):
        b.prop("shell spout %d" % k, t(sx - 0.13), t(y0 + 0.02), t(PAVE + h), t(sx + 0.13), t(y0 + 0.26), t(PAVE + h + 0.56))
        b.lathe(t(sx), t(y0 + 0.07), t(PAVE + h), [(t(0.05), 0), (t(0.05), t(0.36)), (t(0.0), t(0.36))], "marble",
                sides=10 if b.detail else 5, stage=0.9)
        K.revolve(b, (sx, y0 + 0.11, PAVE + h + 0.42), (0.0, 1.0, -0.5), [(0.0, 0.0), (0.1, 0.02), (0.11, 0.05), (0.0, 0.06)],
                  "orichalc", sides=12 if b.detail else 6, stage=0.92, tint=0.6)


@makes("plant")
def green(b, rng):
    """A cypress in the south-west corner and one east of the court, laurels in pots by the path's south end,
    flowers in pots by the hall's door, ivy on the west wing's west wall."""
    P.cypress(b, rng, 0.8, 11.1, z=0.02, h=3.0)
    P.cypress(b, rng, 11.45, 6.6, z=0.02, h=2.8)
    for px in (5.05, 6.95):
        D.potted_plant(b, px, 11.35, scale=0.55, rng=rng, z=0.0, name="laurel %.1f" % px, bloom=None)
    for px in (5.05, 6.95):
        D.potted_plant(b, px, 5.86, scale=0.45, rng=rng, z=PAVE, name="flowers %.1f" % px)
    if b.detail:
        D.ivy(b, WINGS["w"][0], 1.4, 0.5, BASE, BASE + 2.4, rng, along_x=False, out=-1)


@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth")
def story(b, rng, name):
    """In the south-east corner (x 8.7-11.2, y 9.3-11.7), on the grass, in sight of the camera."""
    if name == "ketos":
        ketos(b, rng)
    elif name == "wreck":
        wreck(b, rng)
    else:
        trophy(b, rng)


def _ellipsoid(a, h, d):
    return lambda x, y, z: 1.0 / math.sqrt((x / a) ** 2 + (y / h) ** 2 + (z / d) ** 2)


def ketos(b, rng):
    """The bones of a sea monster (the great bones of a whale, which were shown as the monster's: Pausanias, Pliny on
    the bones of the beast of Joppa): an arch of its two jawbones over a marble base, their feet in marble blocks,
    their tips meeting overhead; on the base four of its vertebrae in a row and ΚΗΤΟΣ cut on its front."""
    import bo_corral as C
    import bo_sculpt as K
    det = b.detail
    up, side, fwd = (0, 0, 1), (1, 0, 0), (0, 1, 0)
    x0, y0, x1, y1, h = 9.35, 10.05, 10.85, 10.55, 0.42  # the base under the arch
    b.solid("ketos base", t(x0), t(y0), 0, t(x1), t(y1), t(h))
    b.cbox(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(h - 0.06), t(0.012), "marble", stage=0.6, tint=0.55)
    b.cbox(t(x0 - 0.03), t(y0 - 0.03), t(h - 0.06), t(x1 - x0 + 0.06), t(y1 - y0 + 0.06), t(0.06), t(0.01), "marble", stage=0.62, tint=0.7)
    if det:
        import bo_letters as LT
        word = "ΚΗΤΟΣ"
        LT.write(b, word, (x0 + x1) / 2 - LT.text_width(word, 0.11) / 2, 0.12, 0.11, y1, part="black_paint", stage=0.9)
    ay = (y0 + y1) / 2
    for k, fx in enumerate((x0 - 0.3, x1 + 0.3)):  # the jawbones' feet in marble blocks beside the base
        b.solid("jaw block", t(fx - 0.17), t(ay - 0.17), 0, t(fx + 0.17), t(ay + 0.17), t(0.22))
        b.cbox(t(fx - 0.17), t(ay - 0.17), 0, t(0.34), t(0.34), t(0.22), t(0.012), "marble", stage=0.6, tint=0.6)
    top = h + 0.35  # over the vertebrae the arch's box spans the base; under it, a box round each jawbone's foot
    b.prop("jaw arch", t(x0 - 0.5), t(ay - 0.12), t(top), t(x1 + 0.5), t(ay + 0.12), t(2.32))
    for k, fx in enumerate((x0 - 0.3, x1 + 0.3)):
        b.prop("jaw foot %d" % k, t(fx - 0.14), t(ay - 0.12), t(0.22), t(fx + 0.14), t(ay + 0.12), t(top))
    mid = (x0 + x1) / 2
    for s_ in (-1, 1):  # each jawbone: up from its foot, bowing out, curving in to meet the other overhead
        fx = mid + s_ * ((x1 - x0) / 2 + 0.3)
        pts = []
        for i in range(9):  # a smooth bow: a quarter ellipse from the foot to the crown
            g = math.pi / 2 * i / 8
            pts.append((mid + (fx - mid) * math.cos(g) + s_ * 0.06 * math.sin(2 * g), ay, 0.2 + 2.0 * math.sin(g)))
        C.limb(b, pts, [0.13 - 0.07 * i / 8 for i in range(9)], "antler", tint=0.7, fine=det)
    for i in range(4):  # the vertebrae on the base: a round body, a spine up, two wings out
        vx = x0 + 0.3 + i * 0.3
        b.prop("vertebra %d" % i, t(vx - 0.14), t(ay - 0.11), t(h), t(vx + 0.14), t(ay + 0.11), t(h + 0.34))
        b.tube_path(_T([(vx - 0.06, ay, h + 0.1), (vx + 0.06, ay, h + 0.1)]), t(0.1), "antler", sides=14 if det else 6, stage=0.9,
                    tint=0.55 + 0.05 * i)
        b.tube_path(_T([(vx, ay, h + 0.18), (vx, ay - 0.01, h + 0.33)]), t(0.03), "antler", sides=6 if det else 4, stage=0.9, tint=0.65)
        for s_ in (-1, 1):
            b.obox(_T([(vx, ay + s_ * 0.06, h + 0.1)])[0], (t(0.03), 0, 0), (0, t(s_ * 0.045), 0), (0, 0, t(0.025)), "antler",
                   stage=0.9, tint=0.6)


def wreck(b, rng):
    """Finds from the sea: a colossal bronze head of a god with a curly beard and inlaid stone eyes on an oak cradle;
    a stone anchor with its rope hole; two amphorae with barnacles on them."""
    import bo_sculpt as K
    det = b.detail
    up, side, fwd = (0, 0, 1), (1, 0, 0), (0, 1, 0)
    cx0, cy0, cx1, cy1, ch = 9.1, 9.85, 10.1, 10.5, 0.36  # the cradle: two trestles and boards
    b.solid("cradle", t(cx0), t(cy0), 0, t(cx1), t(cy1), t(ch))
    for tx in (cx0 + 0.06, cx1 - 0.14):
        b.box(t(tx), t(cy0 + 0.04), 0, t(0.08), t(cy1 - cy0 - 0.08), t(ch - 0.07), "wood", stage=0.88, tint=0.45)
    b.box(t(cx0), t(cy0), t(ch - 0.07), t(cx1 - cx0), t(cy1 - cy0), t(0.07), "wood", stage=0.88, tint=0.6)
    hx, hy, hz = 9.6, 10.15, ch + 0.5
    b.prop("bronze head", t(hx - 0.34), t(hy - 0.33), t(ch), t(hx + 0.34), t(hy + 0.36), t(hz + 0.48))
    b.lathe(t(hx), t(hy), t(ch), [(t(0.17), 0), (t(0.16), t(0.18)), (t(0.0), t(0.18))], "bronze", sides=16 if det else 6,
            stage=0.9, tint=0.35)  # the broken neck it stands on
    K.blob(b, (hx, hy, hz), side, up, fwd, _ellipsoid(0.27, 0.37, 0.29), "bronze", rings=12 if det else 5, segs=16 if det else 7,
           stage=0.9, tint=0.4)
    K.blob(b, (hx, hy + 0.13, hz - 0.25), side, up, fwd, _ellipsoid(0.23, 0.2, 0.16), "bronze", rings=8 if det else 4,
           segs=12 if det else 6, stage=0.9, tint=0.33)  # the beard
    K.blob(b, (hx, hy + 0.28, hz - 0.01), side, up, fwd, _ellipsoid(0.045, 0.09, 0.06), "bronze", rings=5 if det else 3,
           segs=6 if det else 4, stage=0.91, tint=0.45)  # the nose
    if det:
        K.blob(b, (hx, hy + 0.23, hz + 0.13), side, up, fwd, _ellipsoid(0.21, 0.035, 0.05), "bronze", rings=5, segs=10, stage=0.91,
               tint=0.45)  # the brows
        K.blob(b, (hx, hy + 0.255, hz - 0.13), side, up, fwd, _ellipsoid(0.1, 0.025, 0.035), "bronze", rings=4, segs=8, stage=0.91,
               tint=0.5)  # the moustache over the mouth
        for s in (-1, 1):  # the inlaid eyes of white stone, dark pupils
            K.blob(b, (hx + s * 0.1, hy + 0.235, hz + 0.065), side, up, fwd, _ellipsoid(0.055, 0.03, 0.025), "marble",
                   rings=5, segs=8, stage=0.92, tint=0.85)
            K.blob(b, (hx + s * 0.1, hy + 0.258, hz + 0.065), side, up, fwd, _ellipsoid(0.018, 0.018, 0.006), "black_paint",
                   rings=4, segs=6, stage=0.93)
        g = random.Random(b.name + " curls")
        for i in range(15):  # curls of hair round the crown and of the beard
            a = math.pi * (0.0 + i / 14)
            p = (hx + 0.25 * math.cos(a), hy - 0.02 + 0.14 * math.sin(a), hz + 0.2 + 0.1 * math.sin(a))
            K.blob(b, p, side, up, fwd, _ellipsoid(0.05, 0.05, 0.05), "bronze", rings=4, segs=6, stage=0.92, tint=g.uniform(0.3, 0.5))
        for i in range(7):
            a = math.pi * (0.15 + 0.7 * i / 6)
            p = (hx + 0.17 * math.cos(a), hy + 0.24, hz - 0.33 + 0.07 * math.sin(a * 2))
            K.blob(b, p, side, up, fwd, _ellipsoid(0.045, 0.045, 0.045), "bronze", rings=4, segs=6, stage=0.92, tint=g.uniform(0.25, 0.45))
    ax, ay = 10.55, 10.1  # the stone anchor standing: a flat stone with a hole near its top
    b.prop("anchor", t(ax - 0.24), t(ay - 0.07), 0, t(ax + 0.24), t(ay + 0.07), t(0.72))
    b.cbox(t(ax - 0.22), t(ay - 0.06), 0, t(0.44), t(0.12), t(0.42), t(0.02), "stone", stage=0.9, tint=0.45)
    for s in (-1, 1):
        b.cbox(t(ax + s * 0.105 - 0.065), t(ay - 0.06), t(0.42), t(0.13), t(0.12), t(0.18), t(0.02), "stone", stage=0.9, tint=0.5)
    b.cbox(t(ax - 0.17), t(ay - 0.06), t(0.6), t(0.34), t(0.12), t(0.12), t(0.02), "stone", stage=0.9, tint=0.5)
    for k, (px, py) in enumerate(((10.95, 10.35), (10.6, 10.75))):  # the amphorae, barnacles on their bellies
        b.prop("sea amphora %d" % k, t(px - 0.16), t(py - 0.16), 0, t(px + 0.16), t(py + 0.16), t(0.66))
        b.lathe(t(px), t(py), 0, [(t(0.06), 0), (t(0.07), t(0.04)), (t(0.13), t(0.16)), (t(0.14), t(0.34)), (t(0.11), t(0.46)),
                                  (t(0.05), t(0.54)), (t(0.04), t(0.64)), (t(0.05), t(0.65)), (t(0.0), t(0.65))], "orange_clay",
                sides=16 if det else 6, stage=0.92, tint=0.4 + 0.15 * k)
        if det:
            for s in (-1, 1):
                b.tube_path(_T([(px + s * 0.04, py, 0.6), (px + s * 0.1, py, 0.58), (px + s * 0.11, py, 0.47)]), t(0.012), "orange_clay",
                            sides=5, stage=0.93)
            g = random.Random(b.name + " barnacles %d" % k)
            for i in range(9):
                a, z = g.uniform(0, 2 * math.pi), g.uniform(0.12, 0.4)
                r = 0.14 if 0.16 < z < 0.34 else 0.12
                K.blob(b, (px + r * math.cos(a), py + r * math.sin(a), z), side, up, fwd, _ellipsoid(0.02, 0.016, 0.02), "marble",
                       rings=4, segs=6, stage=0.94, tint=g.uniform(0.5, 0.8))


def trophy(b, rng):
    """A trophy as raised on a battlefield: on a stone base an oak post with a crossbar, a bronze cuirass on it, a
    helmet with a black crest on its top, a round shield hung on the crossbar's west arm, a spear leaning on its
    east arm."""
    import bo_corral as C
    import bo_inventors as IW
    import bo_sculpt as K
    det = b.detail
    up, side, fwd = (0, 0, 1), (1, 0, 0), (0, 1, 0)
    tx, ty = 10.1, 10.25
    b.solid("trophy base", t(tx - 0.35), t(ty - 0.35), 0, t(tx + 0.35), t(ty + 0.35), t(0.25))
    b.cbox(t(tx - 0.35), t(ty - 0.35), 0, t(0.7), t(0.7), t(0.25), t(0.015), "stone", stage=0.6, tint=0.5)
    b.prop("trophy", t(tx - 0.72), t(ty - 0.2), t(0.25), t(tx + 0.72), t(ty + 0.3), t(2.35))
    b.box(t(tx - 0.05), t(ty - 0.05), t(0.25), t(0.1), t(0.1), t(1.75), "wood", stage=0.88, tint=0.45)  # the post
    b.box(t(tx - 0.62), t(ty - 0.04), t(1.5), t(1.24), t(0.08), t(0.08), "wood", stage=0.88, tint=0.5)  # the crossbar
    K.blob(b, (tx, ty + 0.02, 1.28), side, up, fwd, _ellipsoid(0.22, 0.3, 0.14), "bronze", rings=10 if det else 5,
           segs=14 if det else 7, stage=0.9, tint=0.55)  # the cuirass
    if det:
        for s in (-1, 1):  # the chest's two curves and the belly's line
            b.tube_path(_T([(tx + s * 0.02, ty + 0.15, 1.42), (tx + s * 0.1, ty + 0.15, 1.44), (tx + s * 0.17, ty + 0.11, 1.38)]),
                        t(0.01), "bronze", sides=5, stage=0.91, tint=0.75)
        for k in range(6):  # the leather strips under it
            a = math.radians(-60 + 24 * k)
            b.box(t(tx + 0.17 * math.sin(a) - 0.025), t(ty + 0.02 + 0.1 * math.cos(a) - 0.01), t(0.88), t(0.05), t(0.02), t(0.14),
                  "dark_wood", stage=0.9, tint=0.4)
    # The helmet on the post's top: a bowl, cheek pieces, a nose guard, the black crest from front to back.
    b.lathe(t(tx), t(ty), t(1.98), [(t(0.13), 0), (t(0.14), t(0.08)), (t(0.12), t(0.17)), (t(0.07), t(0.23)), (t(0.0), t(0.25))],
            "bronze", sides=16 if det else 6, stage=0.92, tint=0.6, smooth=det)
    for s in (-1, 1):
        b.box(t(tx + s * 0.1 - 0.035), t(ty + 0.02), t(1.86), t(0.07), t(0.1), t(0.14), "bronze", stage=0.92, tint=0.55)
    b.box(t(tx - 0.015), t(ty + 0.12), t(1.88), t(0.03), t(0.02), t(0.12), "bronze", stage=0.92, tint=0.55)
    b.box(t(tx - 0.015), t(ty - 0.1), t(2.2), t(0.03), t(0.24), t(0.04), "bronze", stage=0.92, tint=0.5)  # the crest's holder
    crest = [(tx, ty + 0.14 - 0.3 * i / 8, 2.26 + 0.07 * math.sin(math.pi * i / 8)) for i in range(9)]
    for i in range(8):
        p0, p1 = crest[i], crest[i + 1]
        b.obox(_T([((p0[0] + p1[0]) / 2, (p0[1] + p1[1]) / 2, (p0[2] + p1[2]) / 2 - 0.02)])[0], (0, t((p1[1] - p0[1]) / 2 + 0.005), 0),
               (t(0.02), 0, 0), (0, 0, t(0.045)), "black_cloth", stage=0.93, tint=0.4)
    # The shield on the west arm, its face south: a bronze disc, a rim, an orichalc wave in the middle.
    sx, sz = tx - 0.42, 1.2
    IW._y_disc(b, sx, ty + 0.05, ty + 0.1, sz, 0.3, "bronze", 28 if det else 10, 0.93, tint=0.5)
    rim = [(sx + 0.3 * math.cos(2 * math.pi * i / 28), ty + 0.105, sz + 0.3 * math.sin(2 * math.pi * i / 28)) for i in range(29)]
    if det:
        b.tube_path(_T(rim), t(0.018), "bronze", sides=5, stage=0.94, tint=0.7, caps=False)
        IW._y_disc(b, sx, ty + 0.1, ty + 0.115, sz, 0.08, "orichalc", 14, 0.94, tint=0.75)
    b.box(t(sx - 0.02), t(ty + 0.0), t(sz + 0.25), t(0.04), t(0.05), t(0.07), "dark_wood", stage=0.93)  # its strap to the bar
    # The spear leaning on the east arm: an ash shaft, a bronze head.
    sp0, sp1 = (tx + 0.66, ty + 0.25, 0.02), (tx + 0.56, ty + 0.0, 2.15)
    C.limb(b, [sp0, sp1], [0.018, 0.016], "wood", tint=0.55, fine=det)
    d = [sp1[i] - sp0[i] for i in range(3)]
    n = math.sqrt(sum(v * v for v in d))
    tip = tuple(sp1[i] + d[i] / n * 0.18 for i in range(3))
    C.limb(b, [sp1, tip], [0.028, 0.004], "bronze", tint=0.7, fine=det)


def build(b, rng, story_name, room):
    b.wonk = 0.33  # the hand-made swell grows with the distance from the middle (bo_asset._wonk): 6 tiles wide, a
    # third of it bends the wings' ends as far as a 2-tile building's (some 5 cm), not 15 cm (the far view's eaves)
    step(b, rng)
    drum(b, rng)
    dome(b, rng)
    wing(b, rng, room, "w")
    wing(b, rng, room, "e")
    court(b, rng)
    statues(b, rng)
    dial(b, rng)
    pool(b, rng)
    green(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 40)
    b.scaffold(height=t(9.9))
    if not b.detail:
        return
    b.loop_anim = (PERIOD, dial_pose)
    b.loop_allow = ("dial", "dial post", "dial pier")
