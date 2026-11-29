"""A farm's fields (docs/STYL-BUDOWLI.md ch. 19). Z:39-40, docs/gameplay/04-zywnosc.md: a wheat, carrot or onion farm
3 x 3 on meadow, 10 workers; the crop grows through the year and is harvested once (carrots and onions in April,
wheat in July); a full harvest only with a full staff from a year before (core/src/logistics.cpp
advance_production: `progress`, its share of a full year's growth is the farm's `growth`, gdext).

Reference (S-008, eZeus buildings/efarmbase.cpp, analysed, not copied): a farmhouse and five plots of the crop,
each in one of six stages of ripeness (0 bare, 5 ripe), the plots sown 1 + 4 x effectiveness (fewer with fewer
workers, the rest bare).

Ours: the fields fill the farm's front (y 2-6 m, toward the camera), five plots side by side, each four ridges of
tilled earth (`soil`) with the crop in rows on them; each plot's plants of each stage are slot props (Builder.store:
slot = the plot, good = the stage 0-5, 6 for fallow, load 1), shown by building.gdshader while boot.gd's `store`
holds that stage for that plot. In metres; the plants are not props (as the goods in a store's bays, ch. 14)."""
import math
import random

import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

FIELD = (0.1, 2.1, 5.9, 5.9)  # x0, y0, x1, y1
PLOTS = 5
ROWS = 4  # ridges a plot
STEP = 0.2  # between plants along a row
FALLOW = 6  # the stage code of a plot not sown


def plots():
    x0, y0, x1, y1 = FIELD
    w = (x1 - x0) / PLOTS
    return [(x0 + k * w + 0.03, y0, x0 + (k + 1) * w - 0.03, y1) for k in range(PLOTS)]
@makes("soil")


def ground(b, rng):
    """The tilled field: a bed of earth over it and four ridges a plot, along y."""
    x0, y0, x1, y1 = FIELD
    b.solid("field", t(x0), t(y0), 0, t(x1), t(y1), t(0.1), block="field")
    b.box(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(0.03), "soil", stage=0.05, tint=0.45)
    for px0, py0, px1, py1 in plots():
        w = (px1 - px0) / ROWS
        for r in range(ROWS):
            cx = px0 + (r + 0.5) * w
            b.cbox(t(cx - w * 0.36), t(py0 + 0.05), t(0.03), t(w * 0.72), t(py1 - py0 - 0.1), t(0.07), t(0.025), "soil",
                   stage=0.06, tint=rng.uniform(0.4, 0.62))


@makes("food", "plant", "grain", "straw")
def _plant(b, crop, stage, x, y, z, g):
    """One plant of `crop` at `stage` (1-5; 6 fallow weeds)."""
    lean = lambda s: (g.uniform(-s, s), g.uniform(-s, s))
    if stage == FALLOW:
        for k in range(2):
            dx, dy = lean(0.05)
            b.strand((t(x), t(y), t(z)), (t(x + dx), t(y + dy), t(z + g.uniform(0.06, 0.14))), t(0.02), "grass",
                     stage=0.95, tint=g.uniform(0.3, 0.7))
        return
    if crop == "wheat":
        h = (0.0, 0.08, 0.28, 0.55, 0.78, 0.86)[stage]
        stalk = "grass" if stage < 5 else "hay"  # ripe: straw
        n = (0, 3, 4, 5, 5, 5)[stage]
        for k in range(n):
            dx, dy = lean(0.04 + 0.02 * stage)
            tip = (x + dx, y + dy, z + h * g.uniform(0.85, 1.05))
            b.strand((t(x), t(y), t(z)), tuple(t(c) for c in tip), t(0.025 if stage < 3 else 0.018), stalk, stage=0.95,
                     tint=g.uniform(0.35, 0.75))
            if stage >= 4 and b.detail:  # the ear, golden as it ripens
                ear = "grain" if stage == 5 or k % 2 else "grass"
                b.strand(tuple(t(c) for c in (tip[0] - dx * 0.15, tip[1] - dy * 0.15, tip[2] - 0.09)),
                         tuple(t(c) for c in (tip[0] + dx * 0.05, tip[1] + dy * 0.05, tip[2] + 0.02)), t(0.03), ear,
                         stage=0.95, tint=g.uniform(0.4, 0.8))
    elif crop == "carrots":
        h = (0.0, 0.05, 0.12, 0.2, 0.27, 0.28)[stage]
        n = (0, 2, 4, 6, 7, 7)[stage] if b.detail else (0, 1, 2, 3, 3, 3)[stage]
        for k in range(n):  # feathery tops fanned out
            a = 2 * math.pi * k / max(n, 1) + g.uniform(-0.3, 0.3)
            r = h * 0.45
            b.strand((t(x), t(y), t(z)), (t(x + math.cos(a) * r), t(y + math.sin(a) * r), t(z + h)), t(0.035), "leaves",
                     stage=0.95, tint=g.uniform(0.35, 0.7))
        if stage == 5:  # the orange shoulders showing at the ground
            b.lathe(t(x), t(y), t(z - 0.01), [(t(0.025), 0), (t(0.022), t(0.03)), (t(0.01), t(0.04))], "carrot",
                    sides=6, stage=0.95, tint=g.uniform(0.4, 0.7))
    else:  # onions: upright hollow leaves, the bulb swelling; ripe, the leaves fall over and yellow
        h = (0.0, 0.07, 0.18, 0.3, 0.35, 0.2)[stage]
        n = (0, 2, 3, 4, 4, 4)[stage] if b.detail else (0, 1, 2, 2, 2, 2)[stage]
        for k in range(n):
            dx, dy = lean(0.03)
            if stage == 5:
                a = g.uniform(0, 2 * math.pi)
                tip = (x + math.cos(a) * 0.22, y + math.sin(a) * 0.22, z + 0.06)
            else:
                tip = (x + dx, y + dy, z + h * g.uniform(0.85, 1.05))
            b.strand((t(x), t(y), t(z + 0.03)), tuple(t(c) for c in tip), t(0.022),
                     "hay" if stage == 5 else "leaves", stage=0.95, tint=g.uniform(0.4, 0.8))  # dry tops: straw
        if stage >= 4:
            r = 0.035 if stage == 4 else 0.048
            b.lathe(t(x), t(y), t(z - 0.01), [(t(r * 0.4), 0), (t(r), t(r * 0.9)), (t(r * 0.3), t(r * 1.8))], "onion",
                    sides=8 if b.detail else 5, stage=0.95, tint=g.uniform(0.4, 0.7))
@makes("plant", "grain", "straw")


def crops(b, crop):
    """Every plot's plants at every stage, each a slot prop of its plot and stage."""
    g = random.Random("crop " + crop)  # the same field in both views
    for slot, (px0, py0, px1, py1) in enumerate(plots()):
        w = (px1 - px0) / ROWS
        for stage in (1, 2, 3, 4, 5, FALLOW):
            b.store, b.store_good = (slot, stage, 1), False  # the slot holds a stage, not a good
            if not b.detail:  # the far view: the crop as a low block over each ridge, its height and colour the stage's
                h = {"wheat": (0, 0.08, 0.28, 0.55, 0.78, 0.86), "carrots": (0, 0.05, 0.12, 0.2, 0.27, 0.28),
                     "onions": (0, 0.07, 0.18, 0.3, 0.35, 0.2)}[crop]
                part = ("hay" if crop == "wheat" and stage == 5 else "grass") if crop == "wheat" else \
                    ("hay" if crop == "onions" and stage == 5 else "leaves")
                if stage == FALLOW:
                    part, hh = "grass", 0.08
                else:
                    hh = h[stage]
                for r in range(ROWS):
                    cx = px0 + (r + 0.5) * w
                    b.box(t(cx - w * 0.3), t(py0 + 0.1), t(0.1), t(w * 0.6), t(py1 - py0 - 0.2), t(max(hh, 0.02)), part,
                          stage=0.95, tint=0.55)
                b.store, b.store_good = None, True
                continue
            for r in range(ROWS):
                cx = px0 + (r + 0.5) * w
                y = py0 + 0.15
                while y < py1 - 0.1:
                    if stage != FALLOW or g.random() < 0.35:
                        _plant(b, crop, stage, cx + g.uniform(-0.03, 0.03), y + g.uniform(-0.03, 0.03), 0.1, g)
                    y += STEP
            b.store, b.store_good = None, True


# The old farm's well sweep (owner, 2026-11-29: "the sweep turns and waters the field, tipping its bucket and
# splashing water"; patterned on the storehouse's crane, R-020): a pole on a swivel head over a post, a stone
# lashed to its short end, its long end over the well with a bucket on a rope. Its work loop: the long end dips,
# the bucket goes into the well and fills, the pole rises and swings half round over the yard's west to the
# field, the bucket tips and pours (a stream in free flight as a fountain's, bo_fountain.flight, splashing where
# it lands), rights itself, the pole swings back. In metres; the loop in Blender's frame (y = -y).
WELL = (5.35, 0.55)  # the well's middle
WELL_R, WELL_H = 0.34, 0.55  # its ring of stone
SWEEP = (5.35, 1.6)  # the post
PIVOT_Z = 2.15  # the pole's pin over the post
LONG, SHORT = 1.15, 0.55  # the pole's arms from the pin
BUCKET_R, BUCKET_H, BAIL = 0.11, 0.2, 0.08  # the bucket, its bail over its rim
REST_Z = 0.8  # the bucket's bottom at rest, over the well's rim (0.6)
DIP_Z = 0.45  # in the water
POUR_TH = math.radians(36)  # the pole's pitch as it pours (the bucket's bottom over ripe wheat, 0.96 m)
UP_TH = math.radians(64)  # as it swings over the yard's east: the long end drawn in (0.5 m out), inside the plot
TILT = math.radians(75)
PERIOD = 12.0


def _tip(th, phi):
    """The long end at pitch `th`, yaw `phi` (0 toward the well, north; -pi/2 east; -pi south, over the field)."""
    r = LONG * math.cos(th)
    return (SWEEP[0] - r * math.sin(phi), SWEEP[1] - r * math.cos(phi), PIVOT_Z + LONG * math.sin(th))


TH0 = math.acos((SWEEP[1] - WELL[1]) / LONG)  # at rest the long end right over the well
ROPE = _tip(TH0, 0.0)[2] - (REST_Z + BUCKET_H + BAIL)  # from the long end to the bail
TH_DIP = math.asin((DIP_Z + BUCKET_H + BAIL + ROPE - PIVOT_Z) / LONG)


def _ease(f):
    f = min(max(f, 0.0), 1.0)
    return f * f * (3 - 2 * f)


def _span(tt, a, b_):
    return _ease((tt - a) / (b_ - a))


def _motion(tt):
    """The pole's pitch and yaw, the bucket's tilt, at a second of the loop. It swings by the east (owner,
    2026-11-29: by the west it went through the haystack), its long end raised steep while it turns so the
    bucket stays inside the plot, lowered over the field to pour, raised again to turn back."""
    if tt < 0.8:
        th = TH0
    elif tt < 2.8:
        th = TH0 + (TH_DIP - TH0) * _span(tt, 0.8, 2.3)
    elif tt < 4.3:
        th = TH_DIP + (UP_TH - TH_DIP) * _span(tt, 2.8, 4.3)
    elif tt < 9.1:
        th = UP_TH + (POUR_TH - UP_TH) * _span(tt, 6.3, 7.0)
    elif tt < 11.0:
        th = POUR_TH + (UP_TH - POUR_TH) * _span(tt, 9.1, 9.6)
    else:
        th = UP_TH + (TH0 - UP_TH) * _span(tt, 11.0, 11.9)
    phi = -math.pi * (_span(tt, 4.3, 6.3) if tt < 9.6 else 1.0 - _span(tt, 9.6, 11.4))
    tilt = TILT * (_span(tt, 7.0, 7.4) if tt < 8.7 else 1.0 - _span(tt, 8.7, 9.1))
    return th, phi, tilt


POUR = (7.25, 8.75)  # the stream runs while the bucket is tipped past half


def _pour_lip():
    """Where the water leaves the tipped bucket's rim over the field (its south side, tipped down)."""
    x, y, z = _tip(POUR_TH, -math.pi)
    ez = z - ROPE - BAIL
    return (x, y + BUCKET_R * math.cos(TILT), ez - BUCKET_R * math.sin(TILT))


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]
@makes("water")


def _drop(b, c, r):
    """A drop of the splash: a tiny closed body at c (metres), white water (Builder.water drop)."""
    p = (t(c[0]), -t(c[1]), t(c[2]))
    rr = t(r)
    vs = [b.bm.verts.new((p[0] + dx * rr, p[1] + dy * rr, p[2] + dz * rr))
          for dx, dy, dz in ((1, 0, -0.4), (-0.5, 0.87, -0.4), (-0.5, -0.87, -0.4), (0, 0, 1))]
    fs = [b.bm.faces.new((vs[0], vs[1], vs[2])), b.bm.faces.new((vs[0], vs[3], vs[1])),
          b.bm.faces.new((vs[1], vs[3], vs[2])), b.bm.faces.new((vs[2], vs[3], vs[0]))]
    b._tag(fs, "water", 0.99, False, False, 0.0, (0, 0))
    b.water(fs, drop=True)
@makes("water")


def well_sweep(b, rng):
    """The well, the post and the sweep (its work loop in the close view; at rest in the far one)."""
    from mathutils import Matrix, Vector
    import bo_fountain as F
    wx, wy = WELL
    sx, sy = SWEEP
    b.prop("well", t(wx - WELL_R - 0.02), t(wy - WELL_R - 0.02), t(0.0), t(wx + WELL_R + 0.02), t(wy + WELL_R + 0.02),
           t(WELL_H + 0.05))
    b.lathe(t(wx), t(wy), t(0.0), [(t(WELL_R), 0), (t(WELL_R), t(WELL_H)), (t(WELL_R + 0.02), t(WELL_H + 0.05))],
            "stone", sides=14 if b.detail else 7, stage=0.3, tint=0.5, top="water")
    if b.detail:  # the ring's coping: rough stones round its lip
        for k in range(9):
            a = 2 * math.pi * k / 9 + rng.uniform(-0.1, 0.1)
            b.cbox(t(wx + (WELL_R - 0.04) * math.cos(a) - 0.06), t(wy + (WELL_R - 0.04) * math.sin(a) - 0.05),
                   t(WELL_H - 0.02), t(0.12), t(0.1), t(0.06), t(0.015), "stone", stage=0.32, tint=rng.uniform(0.3, 0.6))
    # The post, its foot in a ring of stones; the swivel head and its pin turn on it.
    b.prop("sweep post", t(sx - 0.1), t(sy - 0.1), t(0.0), t(sx + 0.1), t(sy + 0.1), t(PIVOT_Z - 0.12))
    b.log((t(sx), t(sy), t(0.0)), (t(sx), t(sy), t(PIVOT_Z - 0.12)), t(0.08), sides=8 if b.detail else 5, stage=0.4,
          tint=0.45)
    anim = b.detail
    b.loop = 1 if anim else None  # 1: the swivel head (it yaws)
    b.lathe(t(sx), t(sy), t(PIVOT_Z - 0.14), [(t(0.09), 0), (t(0.09), t(0.05))], "iron", sides=8, stage=0.42)
    for side in (-1, 1):  # the fork's cheeks either side of the pole, the pin through them
        b.box(t(sx + side * 0.07 - 0.02), t(sy - 0.07), t(PIVOT_Z - 0.09), t(0.04), t(0.14), t(0.15), "dark_wood",
              stage=0.42, tint=0.5)
    b.log((t(sx - 0.1), t(sy), t(PIVOT_Z)), (t(sx + 0.1), t(sy), t(PIVOT_Z)), t(0.015), sides=6, stage=0.43)
    b.loop = 2 if anim else None  # 2: the pole and its stone (it pitches and yaws)
    c, s_ = math.cos(TH0), math.sin(TH0)
    tip0 = _tip(TH0, 0.0)
    short = (sx, sy + SHORT * c, PIVOT_Z - SHORT * s_)
    b.tube_path(_T([short, (sx, sy, PIVOT_Z), tip0]), t(0.04), "wood", sides=7 if b.detail else 5, stage=0.45)
    stone = (sx, sy + (SHORT - 0.12) * c, PIVOT_Z - (SHORT - 0.12) * s_ - 0.16)
    b.cbox(t(stone[0] - 0.11), t(stone[1] - 0.1), t(stone[2] - 0.1), t(0.22), t(0.2), t(0.2), t(0.04), "stone",
           stage=0.46, tint=0.4)
    if b.detail:  # lashed on: two turns of rope over the pole
        for dy in (-0.05, 0.05):
            ring = [(sx + 0.12 * math.cos(2 * math.pi * k / 10), stone[1] + dy,
                     stone[2] + 0.06 + 0.16 * math.sin(2 * math.pi * k / 10)) for k in range(11)]
            b.tube_path(_T(ring), t(0.008), "rope", sides=4, stage=0.47, caps=False)
    b.loop = 3 if anim else None  # 3: the rope (it hangs straight down from the long end)
    ears0 = (tip0[0], tip0[1], tip0[2] - ROPE - BAIL)
    b.tube_path(_T([tip0, (tip0[0], tip0[1], tip0[2] - ROPE)]), t(0.008), "rope", sides=4, stage=0.48)
    b.loop = 4 if anim else None  # 4: the bucket (it tips to pour)
    bx, by, rim = ears0
    b.lathe(t(bx), t(by), t(rim - BUCKET_H), [(t(BUCKET_R * 0.85), 0), (t(BUCKET_R), t(BUCKET_H)),
                                             (t(BUCKET_R - 0.014), t(BUCKET_H)), (t(BUCKET_R * 0.85 - 0.014), t(0.03))],
            "wood", sides=10 if b.detail else 6, stage=0.48, tint=0.5, top="dark_wood")  # open, its floor inside
    if b.detail:
        for zz in (0.04, 0.15):  # iron hoops
            r = BUCKET_R * (0.85 + 0.15 * zz / BUCKET_H) + 0.004
            b.lathe(t(bx), t(by), t(rim - BUCKET_H + zz), [(t(r), 0), (t(r), t(0.02))], "iron", sides=10, stage=0.49)
        bail = [(bx + BUCKET_R * math.cos(math.pi * k / 8), by, rim + BAIL * math.sin(math.pi * k / 8))
                for k in range(9)]
        b.tube_path(_T(bail), t(0.006), "iron", sides=4, stage=0.49)
    if not anim:
        b.loop = None
        return
    b.loop = 5  # 5: the water it carries
    face = rim - 0.02
    b.lathe(t(bx), t(by), t(face - 0.01), [(t(BUCKET_R - 0.008), 0), (t(BUCKET_R - 0.008), t(0.01))], "water",
            sides=10, stage=0.99, top="water")
    # 6: the stream over the field, built where the bucket pours; 7, 8: the splash where it lands.
    b.loop = 6
    lip = _pour_lip()
    pts, times, speeds, T = F.flight(lip, (0.0, 0.55, -0.1), 0.1, 10)
    faces = b.tube_path(_T(pts), lambda f: t(0.042 * min(1.6, max(0.5, math.sqrt(speeds[0] / max(
        speeds[min(int(f * 10), 10)], 1e-3))))), "water", sides=6, stage=0.99, caps=False)
    b.water(faces, along=F._along_time(pts, times), total=T)
    b.smooth.update(faces)
    land = pts[-1]
    g = random.Random(b.name.replace("_lod1", "") + " splash")
    for grp in (7, 8):
        b.loop = grp
        for k in range(12):
            a = 2 * math.pi * k / 12 + g.uniform(-0.3, 0.3)
            rr = g.uniform(0.04, 0.13)
            _drop(b, (land[0] + rr * math.cos(a), land[1] + rr * math.sin(a), land[2] + g.uniform(0.01, 0.08)),
                  g.uniform(0.011, 0.018))
    # 9, 10: drops torn from the stream as it falls, each cluster riding the stream's flight down from the lip.
    for grp in (9, 10):
        b.loop = grp
        for k in range(5):
            a = g.uniform(0, 2 * math.pi)
            rr = g.uniform(0.03, 0.07)
            _drop(b, (lip[0] + rr * math.cos(a), lip[1] + rr * math.sin(a), lip[2] - g.uniform(0.0, 0.08)),
                  g.uniform(0.009, 0.015))
    b.loop = None

    def V(p):
        return Vector((t(p[0]), -t(p[1]), t(p[2])))

    pv = V((sx, sy, PIVOT_Z))
    E0 = V(ears0)
    T0 = V(tip0)
    LIP, LAND = V(lip), V(land)

    def about(c_, m):
        return Matrix.Translation(c_) @ m @ Matrix.Translation(-c_)

    def scale(k):
        k = max(k, 0.001)
        return Matrix.Diagonal((k, k, k, 1.0))

    def pose(time):
        tt = time % PERIOD
        th, phi, tilt = _motion(tt)
        yaw = about(pv, Matrix.Rotation(phi, 4, "Z"))
        pole = about(pv, Matrix.Rotation(phi, 4, "Z") @ Matrix.Rotation(th - TH0, 4, "X"))
        tip = V(_tip(th, phi))
        rope = Matrix.Translation(tip - T0)
        E = tip - (T0 - E0)
        bucket = Matrix.Translation(E) @ Matrix.Rotation(tilt, 4, "X") @ Matrix.Rotation(phi, 4, "Z") @ \
            Matrix.Translation(-E0)
        full = 1.0 if 2.5 <= tt < 7.2 else (1.0 - _span(tt, 7.2, 7.9) if 7.2 <= tt < 7.9 else 0.0)
        water = bucket @ about(E0 - Vector((0, 0, t(0.02))), scale(full))
        a, e = POUR
        flow = 0.0 if not a <= tt < e else 1.0
        if flow:
            grow = _span(tt, a, a + 0.25)
            fall = _span(tt, e - 0.35, e)
            stream = about(LAND, scale(1.0 - fall)) @ about(LIP, scale(grow)) if fall > 0 else about(LIP, scale(grow))
        else:
            stream = scale(0.001)
        splash = {}
        for grp, off in ((7, 0.0), (8, 0.22)):
            u = ((tt - a - 0.2 - off) / 0.44) % 1.0
            on = a + 0.2 + off <= tt < e
            k = (0.35 + 1.3 * u) if on else 0.001
            lift = Matrix.Translation((0, 0, t(0.24) * 4 * u * (1 - u))) if on else Matrix()
            splash[grp] = lift @ about(LAND, scale(k))
        for grp, off in ((9, 0.0), (10, 0.5 * T)):
            on = a + 0.15 <= tt < e
            u = ((tt - a - off) / T) % 1.0
            if on:  # along the flight from the lip, falling a little faster apart than the stream itself
                tau = u * T * 0.8  # torn off and gone into the crop before it reaches the ground
                at = (lip[0], lip[1] + 0.55 * tau * 1.15, lip[2] - 0.1 * tau - 0.5 * F.G_ACC * tau * tau)
                splash[grp] = Matrix.Translation(V(at) - LIP)
            else:
                splash[grp] = about(LIP, scale(0.001))
        return {1: yaw, 2: pole, 3: rope, 4: bucket, 5: water, 6: stream, **splash}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("well", "sweep post")  # the bucket dips into its well, the head turns on its post
@makes("grain", "straw")


def sheaf(b, x, y):
    """A sheaf of wheat stood by the door (metres): straw bound at its waist, the ears fanned at its head."""
    b.prop("sheaf", t(x - 0.14), t(y - 0.12), t(0.0), t(x + 0.14), t(y + 0.12), t(0.95))
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " sheaf")
    n = 14 if b.detail else 5
    for k in range(n):
        a = 2 * math.pi * k / n + g.uniform(-0.2, 0.2)
        r0, r1 = g.uniform(0.04, 0.1), g.uniform(0.07, 0.12)
        foot = (x + r0 * math.cos(a), y + r0 * math.sin(a) * 0.8, 0.013)
        waist = (x + 0.02 * math.cos(a), y + 0.02 * math.sin(a), 0.4)
        head = (x + r1 * math.cos(a), y + r1 * math.sin(a) * 0.8, g.uniform(0.75, 0.85))
        b.tube_path(_T([foot, waist, head]), t(0.012), "hay", sides=4, stage=0.95, tint=g.uniform(0.5, 0.8))  # the stalks: straw
        if b.detail:
            b.strand(tuple(t(c) for c in head), (t(head[0] + 0.01 * math.cos(a)), t(head[1] + 0.01 * math.sin(a)),
                     t(head[2] + 0.09)), t(0.022), "grain", stage=0.95, tint=g.uniform(0.4, 0.8))
    b.lathe(t(x), t(y), t(0.37), [(t(0.04), 0), (t(0.04), t(0.05))], "rope", sides=8 if b.detail else 5, stage=0.95)
