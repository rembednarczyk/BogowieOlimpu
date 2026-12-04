"""The growers' lodge, the olive tree and the grapevine (Z:41-43; docs/gameplay/04-zywnosc.md "Sady: oliwki i
winorośl"; docs/STYL-BUDOWLI.md ch. 29).

Mechanics unchanged (data/production.json, data/buildings.json): the lodge (2x2, road, 12 workers, fire risk) sends
its cultivator to the olive trees and vines on the meadow round it (each 1x1, no road); a plant ripens from his
visits (core husbandry.cpp OrchardState), the harvesters pick olives in months 1-3 and grapes in 10-12, the lodge
keeps up to 5 loads of each until its cart takes them (olives to the press, grapes to the winery). Pattern (S-008,
eZeus buildings/egrowerslodge.cpp, eresourcebuilding.cpp; analysis only): the lodge one image with a work overlay,
the waiting grapes and the waiting olives each by count; the olive tree and the vine six images each (ripe 0-5).

Here: the house of the orange tenders' lodge (bo_orchard.house); baskets of olives west of the path and of grapes
east of it, one for each load waiting (olives slots 0-1, grapes slots 2-3; boot.gd growers_slots); in the yard's
south-east a sieve of olives hung from a tripod, swung to shake the leaves out (the work loop, 4 s); the story north
of it. The olive tree a twisted trunk and an open silver crown; the vine a trellis of two posts and two cords, its
gnarled stock, its arms along the cord, its bunches under it; both their fruit by ripeness (slot 0, stage 0-5:
boot.gd tree_slots).
"""
import math
import random

import bo_detail as D
import bo_goods as GD
import bo_orchard as OR
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

SIEVE = (3.32, 3.3, 1.62)  # the tripod's apex over the sieve (m)
PERIOD = 4.0
STAGES = 6


def berry(b, x, y, z, r, part, tint=0.5, sides=6, rings=3):
    """An olive or a grape: a small ball a little long, its foot at z (m)."""
    prof = [(math.sin(math.pi * k / rings) * r * (1.0 if 0 < k < rings else 0.0),
             r * 1.15 * (1 - math.cos(math.pi * k / rings))) for k in range(rings + 1)]
    b.lathe(t(x), t(y), t(z), [(t(a), t(c)) for a, c in prof], part, sides=sides if b.detail else 4, stage=0.97,
            tint=tint)


def bunch(b, x, y, z_top, h, part, rng, tint=None):
    """A bunch of grapes hanging from z_top (m): its berries in rings, wide at the top, one at the tip, and its short
    stalk (from afar one bumpy cone)."""
    w = h * 0.45
    tint = tint if tint is not None else rng.uniform(0.3, 0.7)
    if not b.detail:
        b.lathe(t(x), t(y), t(z_top - h), [(t(0.0), 0), (t(w * 0.8), t(h * 0.45)), (t(w), t(h * 0.75)), (t(0.0), t(h))],
                part, sides=5, stage=0.97, tint=tint)
        return
    r = max(0.009, h * 0.11)
    layers = max(2, int(round(h / (1.7 * r))))
    for i in range(layers):
        f = i / max(layers - 1, 1)
        ring = w * (1.0 - 0.85 * f) - r * 0.6
        n = 1 if ring < r * 0.6 else max(3, int(round(2 * math.pi * ring / (1.9 * r))))
        a0 = rng.uniform(0, 6.28)
        for k in range(n):
            a = a0 + 2 * math.pi * k / n
            rr = 0.0 if n == 1 else ring
            berry(b, x + rr * math.cos(a), y + rr * math.sin(a), z_top - r * 1.15 - f * (h - 2.3 * r) - r * 1.15, r,
                  part, tint=min(1.0, max(0.0, tint + rng.uniform(-0.15, 0.15))), sides=5, rings=2)
    b.tube_path([(t(x), t(y), t(z_top - 0.01)), (t(x), t(y), t(z_top + 0.04))], t(0.004), "bark", sides=3, stage=0.96)


@makes("food", "reed")
def basket(b, cx, cy, rng, name, fruit):
    """A round basket of reed, full of olives (a heap of them) or of bunches of grapes (m)."""
    b.prop(name, t(cx - 0.17), t(cy - 0.17), 0, t(cx + 0.17), t(cy + 0.17), t(0.3))
    b.lathe(t(cx), t(cy), 0, [(t(0.12), 0), (t(0.15), t(0.17)), (t(0.16), t(0.2)), (t(0.14), t(0.2)), (t(0.12), t(0.05))],
            "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.45)
    g = random.Random(name)
    if fruit == "olives":  # a heap, and loose olives on it
        b.lathe(t(cx), t(cy), t(0.17), [(t(0.135), 0), (t(0.1), t(0.04)), (t(0.0), t(0.06))], "olive_ripe",
                sides=14 if b.detail else 6, stage=0.97, tint=0.45, shape=lambda a: 1.0 + 0.05 * math.sin(7 * a))
        for k in range(14 if b.detail else 0):
            a, r = g.uniform(0, 2 * math.pi), 0.11 * math.sqrt(g.random())
            z = 0.17 + 0.06 * (1 - (r / 0.135) ** 2)
            berry(b, cx + r * math.cos(a), cy + r * math.sin(a), z - 0.006, 0.012, ("olive_ripe", "olive")[k % 3 == 0],
                  tint=g.uniform(0.3, 0.7))
    else:  # bunches of grapes laid in it
        for k, (a, r) in enumerate(((0.3, 0.06), (2.4, 0.07), (4.4, 0.065), (1.3, 0.0))):
            bx, by = cx + r * math.cos(a), cy + r * math.sin(a)
            bunch(b, bx, by, 0.24 + (0.04 if r == 0 else 0.0), 0.12, "grape", g)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def baskets(b, rng):
    """One basket for each load waiting (up to 5 of each, data/production.json storage_loads_each): olives west of
    the path (slot 0 loads 1-4, slot 1 the fifth), grapes east of it (slot 2 loads 1-4, slot 3 the fifth)."""
    for fruit, slots, spots in (("olives", (0, 1), ((0.28, 2.78), (0.63, 2.8), (0.3, 3.14), (0.66, 3.17), (0.33, 3.52))),
                                ("grapes", (2, 3), ((2.6, 2.76), (2.95, 2.72), (2.62, 3.11), (2.6, 3.46), (2.62, 3.8)))):
        code = GD.code(fruit)
        for k, (cx, cy) in enumerate(spots):
            b.store = (slots[0], code, k + 1) if k < 4 else (slots[1], code, 1)
            basket(b, cx, cy, rng, "%s basket %d" % (fruit, k), fruit)
    b.store = None


def sieve(b, rng):
    """A tripod of poles in the yard's south-east, a round sieve of olives hung from its apex on three cords; the
    sieve swings in a small circle as it is shaken, the leaves falling out (group 1 of the work loop, 4 s)."""
    from mathutils import Matrix
    ax, ay, az = SIEVE
    feet = [(ax + 0.55 * math.cos(a), ay + 0.5 * math.sin(a), 0.0) for a in (math.pi / 2, 7 * math.pi / 6, 11 * math.pi / 6)]
    b.prop("tripod", t(min(f[0] for f in feet) - 0.04), t(min(f[1] for f in feet) - 0.04), 0,
           t(max(f[0] for f in feet) + 0.04), t(max(f[1] for f in feet) + 0.04), t(az + 0.08))
    for f in feet:
        top = (ax + (f[0] - ax) * 0.06, ay + (f[1] - ay) * 0.06, az + 0.06)
        b.log((t(f[0]), t(f[1]), t(0.02)), (t(top[0]), t(top[1]), t(top[2])), t(0.03), sides=6, stage=0.5, tint=0.45)
    b.tube_path([(t(ax), t(ay), t(az)), (t(ax), t(ay), t(az + 0.04))], t(0.04), "rope", sides=6, stage=0.6)  # the lashing
    b.loop = 1 if b.detail else None
    sz, sr = 0.72, 0.18  # the sieve's rim, its radius
    for k in range(3):
        a = 2 * math.pi * k / 3 + 0.3
        b.tube_path([(t(ax), t(ay), t(az)), (t(ax + sr * math.cos(a)), t(ay + sr * math.sin(a)), t(sz + 0.06))], t(0.004),
                    "rope", sides=3, stage=0.95)
    with b.making("reed"):
        b.lathe(t(ax), t(ay), t(sz), [(t(sr * 0.8), 0), (t(sr), t(0.05)), (t(sr * 1.02), t(0.07)), (t(sr * 0.95), t(0.07)),
                                      (t(sr * 0.78), t(0.02))], "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.5)
    if b.detail:
        g = random.Random(b.name + " sieve")
        with b.making("food"):
            for k in range(26):
                a, r = g.uniform(0, 2 * math.pi), (sr - 0.03) * math.sqrt(g.random())
                berry(b, ax + r * math.cos(a), ay + r * math.sin(a), sz + 0.015, 0.012, ("olive_ripe", "olive")[k % 4 == 0],
                      tint=g.uniform(0.3, 0.7))
        with b.making("plant"):
            for k in range(5):  # leaves among them
                a, r = g.uniform(0, 2 * math.pi), (sr - 0.05) * math.sqrt(g.random())
                lx, ly = ax + r * math.cos(a), ay + r * math.sin(a)
                b.poly([(t(lx), t(ly), t(sz + 0.04)), (t(lx + 0.03), t(ly + 0.008), t(sz + 0.042)),
                        (t(lx + 0.005), t(ly + 0.03), t(sz + 0.041))], "olive_leaves", stage=0.97)
    b.loop = None
    if not b.detail:
        return
    apex = (t(ax), -t(ay), t(az))

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        a = 0.07 * math.sin(2 * math.pi * tt * 2)
        c = 0.07 * math.cos(2 * math.pi * tt * 2)
        m = Matrix.Translation(apex) @ Matrix.Rotation(a, 4, "X") @ Matrix.Rotation(c, 4, "Y") @ \
            Matrix.Translation((-apex[0], -apex[1], -apex[2]))
        return {1: m}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("tripod",)


def _altar(b, x, y, top_part="marble"):
    b.solid("altar", t(x), t(y), 0, t(x + 0.5), t(y + 0.36), t(0.78))
    b.cbox(t(x - 0.04), t(y - 0.04), 0, t(0.58), t(0.44), t(0.14), t(0.015), "stone", stage=0.55, tint=0.5)
    b.cbox(t(x), t(y), t(0.14), t(0.5), t(0.36), t(0.56), t(0.015), "stone_cool", stage=0.6, tint=0.55)
    b.cbox(t(x - 0.03), t(y - 0.03), t(0.7), t(0.56), t(0.42), t(0.08), t(0.012), top_part, stage=0.62, tint=0.6)


def owl(b, x, y, z, s=1.0):
    """Athena's little owl in bronze, a votive statuette (owner 2026-11-30: "popraw to zwierzę"; the owl of the
    Athenian coins: no ear tufts, a broad round head grown into the body, big eyes looking ahead): a round plinth,
    the body an upright egg, the wings folded on its sides over a short tail, the facial discs ringed, inlaid eyes
    (white marble, black pupils) under stern brows, a hooked beak, rows of scale-like feathers on the breast,
    the talons gripping the plinth. Facing south (+y); m, z the plinth's foot."""
    def ell(cx, cy, cz, rx, ry, rz, tint):  # an ellipsoid: rx across, ry up, rz forward
        K.blob(b, (cx, cy, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda a, e, f: 1.0 / math.sqrt((a / rx) ** 2 + (e / ry) ** 2 + (f / rz) ** 2), "bronze",
               rings=10, segs=14, tint=tint)
    zp = z + 0.022 * s  # the plinth's top
    b.lathe(t(x), t(y), t(z), [(t(0.072 * s), 0), (t(0.075 * s), t(0.006 * s)), (t(0.07 * s), t(0.016 * s)),
                               (t(0.066 * s), t(0.022 * s))], "bronze", sides=20, stage=0.95, tint=0.35, top="bronze")
    zb = zp + 0.08 * s  # the body's middle
    ell(x, y, zb, 0.058 * s, 0.082 * s, 0.054 * s, 0.6)
    zh = zp + 0.178 * s  # the head's middle
    ell(x, y + 0.004 * s, zh, 0.066 * s, 0.05 * s, 0.056 * s, 0.62)
    for side in (-1, 1):
        # a folded wing: a flat oval on the body's side, its tip reaching back over the tail
        K.blob(b, (x + side * 0.047 * s, y - 0.012 * s, zb + 0.008 * s), (1, 0, 0), (0, -0.35, 0.94), (0, 0.94, 0.35),
               lambda a, e, f: 1.0 / math.sqrt((a / (0.016 * s)) ** 2 + (e / (0.078 * s)) ** 2 + (f / (0.042 * s)) ** 2),
               "bronze", rings=8, segs=12, tint=0.48)
        ex, ey, ez = x + side * 0.026 * s, y + 0.045 * s, zh + 0.002 * s  # the eye
        K.revolve(b, (ex, ey - 0.004 * s, ez), (side * 0.25, 1.0, 0.0), [(0.031 * s, 0.0), (0.033 * s, 0.006 * s),
                                                                        (0.028 * s, 0.009 * s)],
                  "bronze", sides=16, tint=0.4)  # the facial disc's rim
        K.revolve(b, (ex, ey, ez), (side * 0.25, 1.0, 0.0), [(0.0, 0.0), (0.019 * s, 0.002 * s), (0.017 * s, 0.009 * s),
                                                             (0.0, 0.011 * s)], "marble", sides=16, tint=0.6)
        K.revolve(b, (ex + side * 0.0015 * s, ey + 0.009 * s, ez + 0.001 * s), (side * 0.25, 1.0, 0.0),
                  [(0.0, 0.0), (0.0095 * s, 0.001 * s), (0.0085 * s, 0.004 * s), (0.0, 0.005 * s)], "black_marble",
                  sides=12, tint=0.5)
        b.tube_path([(t(x + side * 0.05 * s), t(y + 0.04 * s), t(zh + 0.028 * s)),
                     (t(x + side * 0.004 * s), t(y + 0.06 * s), t(zh + 0.012 * s))], t(0.005 * s), "bronze", sides=5,
                    stage=0.96, tint=0.3)  # a stern brow, down to the beak
        for k in range(3):  # the talons over the plinth's edge
            a = side * 0.25 + (k - 1) * 0.35
            fx, fy = x + side * 0.022 * s, y + 0.032 * s
            b.tube_path([(t(fx), t(fy), t(zp + 0.008 * s)), (t(fx + 0.02 * s * math.sin(a)), t(fy + 0.022 * s * math.cos(a)),
                                                               t(zp + 0.002 * s))], t(0.0045 * s), "bronze", sides=4,
                        stage=0.96, tint=0.35)
    K.revolve(b, (x, y + 0.055 * s, zh - 0.008 * s), (0.0, 0.55, -0.83), [(0.008 * s, 0.0), (0.006 * s, 0.01 * s),
                                                                          (0.0, 0.022 * s)], "bronze", sides=8,
              tint=0.3)  # the hooked beak
    K.blob(b, (x, y - 0.05 * s, zp + 0.03 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),  # the short tail, back and down
           lambda a, e, f: 1.0 / math.sqrt((a / (0.028 * s)) ** 2 + (e / (0.014 * s)) ** 2 + (f / (0.03 * s)) ** 2),
           "bronze", rings=6, segs=10, tint=0.45)
    for row in range(4):  # the breast's feathers: rows of small chevrons, offset row by row
        zr = zb + 0.035 * s - row * 0.022 * s
        n = 3 if row % 2 == 0 else 2
        for k in range(n):
            cx = x + (k - (n - 1) / 2) * 0.022 * s
            cy = y + 0.054 * s * math.sqrt(max(0.0, 1 - ((cx - x) / (0.058 * s)) ** 2 - ((zr - zb) / (0.082 * s)) ** 2))
            b.tube_path([(t(cx - 0.008 * s), t(cy - 0.002 * s), t(zr + 0.006 * s)), (t(cx), t(cy + 0.002 * s), t(zr)),
                         (t(cx + 0.008 * s), t(cy - 0.002 * s), t(zr + 0.006 * s))], t(0.0028 * s), "bronze", sides=4,
                        stage=0.96, tint=0.3)


def kantharos(b, x, y, z, s=1.0):
    """Dionysus' cup: a deep bowl on a stem and foot, two high handles (bronze)."""
    b.lathe(t(x), t(y), t(z), [(t(0.04 * s), 0), (t(0.012 * s), t(0.02 * s)), (t(0.012 * s), t(0.05 * s)),
                               (t(0.05 * s), t(0.07 * s)), (t(0.065 * s), t(0.13 * s)), (t(0.06 * s), t(0.13 * s))],
            "bronze", sides=16, stage=0.95, top="wine")
    for side in (-1, 1):
        b.tube_path([(t(x + side * 0.055 * s), t(y), t(z + 0.12 * s)), (t(x + side * 0.1 * s), t(y), t(z + 0.18 * s)),
                     (t(x + side * 0.06 * s), t(y), t(z + 0.07 * s))], t(0.006 * s), "bronze", sides=5, stage=0.95)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """North of the sieve (x 2.8-3.85, y 0.4-2.4): "athena" her altar with her owl and a wreath of olive leaves, a jar
    of oil; "dionysus" his altar with his cup, grapes, ivy, his staff leant on it, a water jar; "pruning" a rack of pruning hooks,
    bundles of vine cuttings, a stack of olive logs."""
    if name == "athena":
        _altar(b, 3.1, 0.8)
        b.prop("owl", t(3.18), t(0.9), t(0.78), t(3.52), t(1.1), t(1.15))
        owl(b, 3.35, 1.0, 0.78)
        with b.making("plant"):
            pts = [(t(3.07 + 0.56 * f), t(0.77), t(0.66 + 0.025 * math.sin(math.pi * f * 5))) for f in [i / 14 for i in range(15)]]
            b.tube_path(pts, t(0.022), "olive_leaves", sides=5, stage=0.95, tint=0.5)
        D.amphora(b, 3.35, 1.85, scale=0.75, rng=rng, name="oil jar")
    elif name == "dionysus":
        _altar(b, 3.1, 0.8)
        b.prop("cup and grapes", t(3.12), t(0.84), t(0.78), t(3.58), t(1.14), t(1.0))
        with b.making("wine"):  # wine in it
            kantharos(b, 3.24, 0.98, 0.78)
        with b.making("food"):
            g = random.Random(b.name + " altar")
            for k, bx in enumerate((3.42, 3.5)):  # two bunches laid on the altar's top
                bunch(b, bx, 0.92 + 0.08 * k, 0.86, 0.1, "grape", g)
        with b.making("plant"):  # ivy round its top
            pts = [(t(3.07 + 0.56 * f), t(0.77), t(0.66 + 0.03 * math.sin(math.pi * f * 4))) for f in [i / 14 for i in range(15)]]
            b.tube_path(pts, t(0.02), "leaves", sides=5, stage=0.95, tint=0.3)
        b.prop("thyrsus", t(3.62), t(0.86), 0, t(3.78), t(1.0), t(1.5))  # his staff, a pine cone on its top, leant
        b.log((t(3.74), t(0.93), t(0.02)), (t(3.65), t(0.93), t(1.36)), t(0.015), sides=6, stage=0.9, tint=0.5)
        b.lathe(t(3.645), t(0.93), t(1.34), [(t(0.0), 0), (t(0.03), t(0.04)), (t(0.025), t(0.1)), (t(0.0), t(0.13))],
                "bark", sides=10, stage=0.95, tint=0.7, shape=lambda a: 1.0 + 0.1 * abs(math.sin(4 * a)))
        D.hydria(b, 3.35, 1.85, scale=0.75, rng=rng, name="water jar")  # water to mix the wine
    else:  # pruning
        b.prop("hook rack", t(2.85), t(0.55), 0, t(3.75), t(0.7), t(1.5))
        for px in (2.9, 3.7):
            b.log((t(px), t(0.62), 0), (t(px), t(0.62), t(1.45)), t(0.03), sides=6, stage=0.9, tint=0.45)
        b.log((t(2.88), t(0.62), t(1.35)), (t(3.72), t(0.62), t(1.35)), t(0.025), sides=6, stage=0.9, tint=0.5)
        for k, hx in enumerate((3.1, 3.3, 3.5)):  # pruning hooks hung on it
            b.log((t(hx), t(0.64), t(1.33)), (t(hx), t(0.64), t(1.05)), t(0.014), sides=5, stage=0.92, tint=0.55)
            b.tube_path([(t(hx), t(0.65), t(1.05)), (t(hx + 0.03), t(0.65), t(0.96)), (t(hx + 0.08), t(0.65), t(0.98)),
                         (t(hx + 0.1), t(0.65), t(1.04))], t(0.007), "iron", sides=4, stage=0.93)
        g = random.Random(b.name + " cuttings")
        for k, (cx, cy) in enumerate(((3.05, 1.2), (3.52, 1.36), (3.2, 1.64))):  # bundles of vine cuttings
            b.prop("cuttings %d" % k, t(cx - 0.22), t(cy - 0.1), 0, t(cx + 0.22), t(cy + 0.1), t(0.16 + 0.12 * (k == 2)))
            z0 = 0.0
            for i in range(9 if b.detail else 2):
                dy, dz = g.uniform(-0.05, 0.05), g.uniform(0.02, 0.12)
                b.tube_path([(t(cx - 0.2), t(cy + dy), t(z0 + dz)), (t(cx), t(cy + dy * 0.6), t(z0 + dz + 0.01)),
                             (t(cx + 0.2), t(cy + dy), t(z0 + dz - 0.01))], t(0.007), "bark", sides=4, stage=0.93,
                            tint=g.uniform(0.4, 0.7))
            for ex in (-0.1, 0.1):  # two ties
                b.lathe(t(cx + ex), t(cy), t(0.02), [(t(0.0), 0), (t(0.012), t(0.03)), (t(0.012), t(0.1)), (t(0.0), t(0.13))],
                        "rope", sides=6, stage=0.95)
        D.woodpile(b, 3.0, 2.0, rng, along_x=True, length=0.7, depth=0.38, height=0.45, name="olive logs", block=False)


STORIES = {"athena": "ołtarzyk Ateny: ołtarz z brązową sową i wieńcem z liści oliwnych, amfora oliwy",
           "dionysus": "ołtarzyk Dionizosa: ołtarz z kantarosem i kiściami winogron, bluszcz, tyrs oparty o ołtarz, hydria wina",
           "pruning": "przycinanie: wieszak z sierpami do przycinania, wiązki pędów winorośli, stos polan oliwnych"}


def build(b, rng, story_name, room):
    OR.house(b, rng, room)
    baskets(b, rng)
    sieve(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 22)
    b.scaffold(height=t(3.3))


def _crown_points(lobes, x, y, s, count, seed, out=1.0, low=-0.6, high=0.6):
    gg = random.Random(seed)
    pts = []
    while len(pts) < count:
        cx, cy, cz, r = gg.choice(lobes)
        th, el = gg.uniform(0, 2 * math.pi), gg.uniform(low, high)
        rr = r * out
        pts.append((cx + rr * math.cos(el) * math.cos(th), cy + rr * math.cos(el) * math.sin(th), cz + rr * 0.75 * math.sin(el)))
    return pts


@makes("plant", "food", "soil")
def olive_tree(b, rng):
    """The olive tree (1x1 tile on meadow): a short trunk of two stems twisted round each other, four limbs out, an
    open crown of grey-green lobes, flatter than an orange tree's; its olives by ripeness: none, blossom, small green,
    green, green and black, black and some fallen."""
    x = y = 1.0
    g = random.Random(b.name.replace("_lod1", "") + " olive")
    b.lathe(t(x), t(y), 0, [(t(0.44), 0), (t(0.42), t(0.025)), (t(0.0), t(0.02))], "soil", sides=20, stage=0.05, tint=0.5)
    crown_z = 1.05
    limbs = [(0.42 * math.cos(a), 0.42 * math.sin(a)) for a in (0.4, 1.9, 3.3, 4.9)]
    lobes = [(x + lx * 1.05, y + ly * 1.05, crown_z + g.uniform(-0.05, 0.1), g.uniform(0.21, 0.26)) for lx, ly in limbs]
    lobes += [(x + 0.55 * math.cos(a), y + 0.55 * math.sin(a), crown_z + g.uniform(-0.02, 0.16), g.uniform(0.17, 0.22))
              for a in (1.15, 2.6, 4.1, 5.6)]  # smaller tufts between the limbs: an open crown
    lobes += [(x + 0.08, y - 0.06, crown_z + 0.3, 0.26), (x - 0.18, y + 0.18, crown_z + 0.24, 0.22)]
    reach = max(math.hypot(cx - x, cy - y) + r for cx, cy, _, r in lobes) * 1.08 + 0.04
    b.prop("olive trunk", t(x - 0.16), t(y - 0.16), 0, t(x + 0.16), t(y + 0.16), t(crown_z - 0.25))
    b.prop("olive crown", t(x - reach), t(y - reach), t(crown_z - 0.25), t(x + reach), t(y + reach), t(crown_z + 0.65))
    for k in range(2 if b.detail else 1):  # two stems twisting round each other
        ph = k * math.pi
        pts = [(t(x + 0.06 * math.cos(ph + 2.2 * f)), t(y + 0.06 * math.sin(ph + 2.2 * f)), t(0.08 + 0.67 * f)) for f in [i / 8 for i in range(9)]]
        pts = [(pts[0][0], pts[0][1], 0.0)] + pts  # straight up from the ground
        b.tube_path(pts, t(0.075 if b.detail else 0.11), "bark", sides=8 if b.detail else 5, stage=0.9, tint=0.4 + 0.15 * k)
    for k, (lx, ly) in enumerate(limbs if b.detail else limbs[::2]):
        b.tube_path([(t(x), t(y), t(0.7)), (t(x + lx * 0.5), t(y + ly * 0.5), t(0.88 + 0.03 * k)), (t(x + lx), t(y + ly), t(crown_z))],
                    t(0.035), "bark", sides=6, stage=0.9, tint=0.5)
    for k, (cx, cy, cz, r) in enumerate(lobes):  # all of them far too: the crown's outline (B-042)
        ph = g.uniform(0, 6)
        K.blob(b, (cx, cy, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda a, e, f, r=r, ph=ph: r / math.sqrt(a * a + (e / 0.75) ** 2 + f * f) * (1.0 + 0.16 * math.sin(7 * a + ph) * math.cos(5 * f + ph)),
               "olive_leaves", rings=9 if b.detail else 4, segs=14 if b.detail else 6, tint=g.uniform(0.3, 0.7))
    dense = 1.0 if b.detail else 0.2
    for stage in range(STAGES):
        b.store, b.store_good = (0, stage, 1), False  # the slot holds the tree's ripeness, not a good
        if stage == 1:
            for px, py, pz in _crown_points(lobes, x, y, 1.0, int(80 * dense), b.name + "blossom", out=1.03):
                b.lathe(t(px), t(py), t(pz - 0.008), [(t(0.0), 0), (t(0.018), t(0.008)), (t(0.0), t(0.016))], "flower_white",
                        sides=4, stage=0.97, tint=0.3)
        elif stage >= 2:
            n = {2: 70, 3: 90, 4: 100, 5: 110}[stage]
            r = {2: 0.018, 3: 0.022, 4: 0.025, 5: 0.027}[stage]
            for k, (px, py, pz) in enumerate(_crown_points(lobes, x, y, 1.0, int(n * dense), b.name + "olives %d" % stage,
                                                           out=1.05, low=-0.8, high=0.3)):
                part = "olive" if stage <= 3 or (stage == 4 and k % 2) else "olive_ripe"
                berry(b, px, py, pz - r, r, part, tint=0.3 + 0.4 * ((k * 31) % 10) / 10)
            if stage == 5 and b.detail:
                for k in range(8):
                    a, d = g.uniform(0, 2 * math.pi), g.uniform(0.2, 0.42)
                    berry(b, x + d * math.cos(a), y + d * math.sin(a), 0.02, r, "olive_ripe", tint=0.4)
    b.store, b.store_good = None, True
    D.grass(b, rng, 14)
    b.scaffold(height=t(2.0))


@makes("plant", "food", "soil")
def grapevine(b, rng):
    """The grapevine (1x1 tile on meadow): a trellis of two posts and two cords along x, the gnarled stock in the
    middle, its two arms along the lower cord, canes up to the upper, leaves along them; its bunches under the arms
    by ripeness: none, flowers, small green, green, green and purple, purple."""
    y = 1.0
    g = random.Random(b.name.replace("_lod1", "") + " vine")
    b.box(t(0.2), t(y - 0.2), 0, t(1.6), t(0.4), t(0.02), "soil", stage=0.05, tint=0.5)  # the turned row
    b.prop("trellis", t(0.14), t(y - 0.26), 0, t(1.86), t(y + 0.26), t(1.48))
    for px in (0.2, 1.8):
        b.log((t(px), t(y), 0), (t(px), t(y), t(1.42)), t(0.035), sides=6, stage=0.5, tint=0.45)
    for cz in (0.8, 1.25):
        b.tube_path([(t(0.2), t(y), t(cz)), (t(1.0), t(y), t(cz - 0.03)), (t(1.8), t(y), t(cz))], t(0.005), "rope", sides=4,
                    stage=0.6)
    pts = [(t(1.0 + 0.04 * math.sin(3 * f)), t(y + 0.03 * math.cos(4 * f)), t(0.06 + 0.72 * f)) for f in [i / 6 for i in range(7)]]
    pts = [(pts[0][0], pts[0][1], 0.0)] + pts  # straight up from the ground
    b.tube_path(pts, t(0.045 if b.detail else 0.06), "bark", sides=7 if b.detail else 4, stage=0.9, tint=0.35)  # its stock
    for sgn in (-1, 1):  # its two arms along the lower cord
        arm = [(t(1.0 + sgn * 0.75 * f), t(y + 0.02 * math.sin(7 * f)), t(0.79 + 0.015 * math.sin(9 * f))) for f in [i / 8 for i in range(9)]]
        b.tube_path(arm, t(0.022), "bark", sides=5, stage=0.9, tint=0.4)
    spots = [0.3 + 0.14 * k for k in range(11)]
    for k, sx in enumerate(spots if b.detail else spots[::3]):  # canes up to the upper cord, leaves along them
        if b.detail:
            b.tube_path([(t(sx), t(y), t(0.8)), (t(sx + 0.03), t(y + 0.03), t(1.02)), (t(sx + 0.02), t(y), t(1.25))], t(0.008),
                        "leaves", sides=4, stage=0.92, tint=0.6)
        for zz, rr in ((0.98, 0.13), (1.22, 0.12)):
            ph = g.uniform(0, 6)
            K.blob(b, (sx + g.uniform(-0.03, 0.03), y + g.uniform(-0.04, 0.04), zz), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda a, e, f, rr=rr, ph=ph: rr / math.sqrt(a * a + (e / 0.8) ** 2 + (f / 1.3) ** 2) * (1.0 + 0.12 * math.sin(5 * a + ph)),
                   "leaves", rings=6 if b.detail else 3, segs=10 if b.detail else 5, tint=g.uniform(0.3, 0.7))
    for stage in range(STAGES):
        b.store, b.store_good = (0, stage, 1), False
        if stage == 0:
            continue
        for k, sx in enumerate(spots[::2] if b.detail else spots[::3]):  # 6 bunches along the arms
            side = 0.09 if k % 2 else -0.09
            bx, by = sx + 0.05, y + side
            if stage == 1:  # flowers: small pale clusters
                b.lathe(t(bx), t(by), t(0.7), [(t(0.0), 0), (t(0.018), t(0.03)), (t(0.012), t(0.07)), (t(0.0), t(0.08))],
                        "flower_yellow", sides=5, stage=0.97, tint=0.3)
                continue
            h = {2: 0.07, 3: 0.11, 4: 0.14, 5: 0.17}[stage]
            part = "grape_unripe" if stage <= 3 or (stage == 4 and k % 2) else "grape"
            bunch(b, bx, by, 0.77, h, part, g)
    b.store, b.store_good = None, True
    D.grass(b, rng, 14)
    b.scaffold(height=t(1.8))
