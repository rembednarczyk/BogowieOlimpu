"""The sculpture studio (Z:58; docs/gameplay/05-przemysl-praca.md; docs/STYL-BUDOWLI.md ch. 39).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the studio 2x2 by a
road, 18 workers (K-020), a risk of fire and of collapse; it takes bronze (from a foundry, a storehouse or an import)
and holds up to 4 loads; it works only with 4 in hand and makes them into one sculpture, 6 a year at full staffing
(core/husbandry.cpp); a cart takes each sculpture to a trading post exporting it or a storehouse; Hephaestus
sanctifies it.
Pattern (S-008, eZeus buildings/esculpturestudio.cpp, eprocessingbuilding.cpp; analysis only): one image with a work
overlay, the raw count up to its maximum. The ancient bronze sculptor's workshop (common knowledge: the Berlin
foundry cup): the statue modelled in clay, cast in parts in moulds, the parts joined on the statue standing on its
base, the cast surface chased with chisels and hammers and polished.

The studio (4 x 4 m): a lean-to of brown tiles (a workshop, R-018) against a rubble wall at the back on two posts;
under it the table with the clay models and the halves of a mould, and the banker where an arm cast for a statue
is chased, the hammer striking the chisel on it (group 1 of the work loop); in the middle of the yard the studio's
masterpiece on its base, Hermes in flight in full detail (bo_hermes.py), a ladder by it; south-west the bronze, three ox-hide ingots a
load (slot 0, loads 1-4, data/production.json input_capacity); south-east the finished statues waiting for the cart,
roped on their bases (slot 1, 1-2); the story in the strip east of the statue.
"""
import math
import random

import bo_asset as A
import bo_corral as CO
import bo_detail as D
import bo_foundry as FO
import bo_growers as GR
import bo_sculpt as K
import bo_tools as TL
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

SHED = (0.3, 0.3, 3.7, 1.55)  # the lean-to: x0, y0 (the back wall's outer face), x1, y1 (its front edge)
BACK_H, FRONT_H = 2.5, 2.0
POSTS = (1.35, 2.65)
STATUE = (1.6, 2.25)  # the masterpiece: its base's middle, in the middle of the yard (owner 2026-11-30: back)
BASE_H = 0.3
BANKER = (2.6, 1.0)  # the banker with the cast arm, under the lean-to, west of its east return
STOCK = (0.25, 2.95)  # the bronze: its north-west corner (2 x 2 loads of 0.5 m)
DONE = ((2.75, 3.4), (3.45, 3.4))  # the finished statues waiting for the cart
PATH = (1.35, 1.85)
PERIOD = 4.0
STORIES = {"hephaestus": "ołtarzyk Hefajstosa: ołtarz z brązowym młotem i szczypcami",
           "bust": "model: gliniane popiersie na stojaku, wzór głowy posągu",
           "mould": "forma: otwarta gliniana forma tułowia, dwie połówki na ziemi"}


def shed(b, rng):
    """The rubble wall at the back, its two short returns, the lean-to of brown tiles on them and on two posts."""
    x0, y0, x1, y1 = SHED
    T = 0.36
    back = D.Wall(x0, y0, x1 - x0, "x", 0.0, BACK_H, T)
    D.brick_wall(b, back, rng, part="stone", block=(0.45, 0.28), stage=(0.08, 0.5))
    for xx, out in ((x0, 1), (x1, -1)):
        w = D.Wall(xx, y0 + T, 0.85, "y", 0.0, FRONT_H, T, outward=out)
        D.brick_wall(b, w, rng, part="stone", block=(0.45, 0.28), stage=(0.08, 0.5))
    # The floor under the lean-to (owner 2026-12-01: every open workshop has one), out to the posts' line.
    D.workshop_floor(b, x0, y0 + T, x1, y1, rng, skip=lambda x, y: y < y0 + T + 0.85 and (x < x0 + T or x > x1 - T))
    F = D.FLOOR
    for px in POSTS:
        b.prop("lean-to post %.2f" % px, t(px - 0.07), t(y1 - 0.15), t(F), t(px + 0.07), t(y1 - 0.01), t(FRONT_H - 0.12))
        b.log((t(px), t(y1 - 0.08), t(F)), (t(px), t(y1 - 0.08), t(FRONT_H - 0.11)), t(0.065), sides=8 if b.detail else 4,
              stage=0.5, tint=0.4)
        b.cbox(t(px - 0.12), t(y1 - 0.2), t(F), t(0.24), t(0.24), t(0.08), t(0.015), "stone", stage=0.45, tint=0.5)
    b.prop("lean-to beam", t(x0 + T), t(y1 - 0.15), t(FRONT_H - 0.12), t(x1 - T), t(y1 - 0.01), t(FRONT_H))
    b.log((t(x0 + T), t(y1 - 0.08), t(FRONT_H - 0.06)), (t(x1 - T), t(y1 - 0.08), t(FRONT_H - 0.06)), t(0.06),
          sides=8 if b.detail else 4, stage=0.55, tint=0.45)
    D.shed_roof(b, x0, y0 + T, x1 - x0, y1 - y0 - T, FRONT_H, BACK_H, rng, falls="s", overhang=0.25, tiles="roof_brown",
                gable="mortar")


def figure(b, x, y, z, h, part="bronze", right_arm=True, raised=False, robed=False, tint=0.35, lift=False, spear=True):
    """A standing figure in bronze, `h` tall from its soles, facing south, the weight on the right leg (the left hip
    a little lower, contrapposto): one smooth torso widening from the waist to the shoulders, the neck, the head
    with its cap of hair; the legs from the hips, or a long robe falling in folds; the arms down, or the right one
    raised holding a spear's shaft; the right arm left off while it is still being chased on the banker. `lift`: both
    arms up, the elbows out, the palms flat over the head at 1.92 h / 1.7 (a telamon carrying a beam, the stadium,
    ch. 60)."""
    s = h / 1.7
    fine = b.detail
    ring, seg = (10, 14) if fine else (4, 6)
    if robed:  # a long robe from the chest to the feet, its folds
        robe = [(0.2, 0.0), (0.2, 0.2), (0.18, 0.6), (0.16, 0.95), (0.17, 1.15)]
        b.lathe(t(x), t(y), t(z), [(t(r * s), t(hh * s)) for r, hh in (robe if fine else robe[::2])], part,
                sides=18 if fine else 6, stage=0.9, tint=tint, shape=(lambda a: 1.0 + 0.05 * math.sin(9 * a)) if fine else None)
    else:
        for side, drop, fwd in ((1, 0.0, 0.0), (-1, 0.025, 0.05)):  # the right leg straight, the left relaxed forward
            hip = (x + side * 0.085 * s, y, z + (0.9 - drop) * s)
            knee = (x + side * 0.095 * s, y + fwd * s, z + (0.5 - drop * 0.5) * s)
            ank = (x + side * 0.1 * s, y + fwd * 0.6 * s, z + 0.07 * s)
            calf = (knee[0] + (ank[0] - knee[0]) * 0.35, knee[1] + (ank[1] - knee[1]) * 0.35 - 0.01 * s,
                    knee[2] + (ank[2] - knee[2]) * 0.35)
            CO.limb(b, [hip, knee, calf, ank], [0.1 * s, 0.062 * s, 0.064 * s, 0.04 * s], part, tint=tint, fine=fine)
            K.blob(b, (ank[0], ank[1] + 0.05 * s, z + 0.03 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda u, v, w, s=s: 0.1 * s / math.sqrt((u / 0.4) ** 2 + (v / 0.3) ** 2 + w * w), part,
                   rings=4 if fine else 3, segs=6 if fine else 4, tint=tint)  # the foot
    # The torso lofted up a spine from the crotch to the neck: the hips, the waist drawn in, the chest, the broad
    # shoulders (half widths across, half depths front to back, m at 1.7 m).
    W = ((0.0, 0.12), (0.15, 0.165), (0.38, 0.135), (0.62, 0.165), (0.84, 0.195), (1.0, 0.07))
    Dp = ((0.0, 0.09), (0.15, 0.105), (0.38, 0.088), (0.62, 0.112), (0.84, 0.092), (1.0, 0.055))

    def table(tab, f):
        for (f0, v0), (f1, v1) in zip(tab, tab[1:]):
            if f <= f1:
                return v0 + (v1 - v0) * (f - f0) / (f1 - f0)
        return tab[-1][1]
    n = 12 if fine else 5
    spine = [(x, y, z + (0.82 + 0.66 * k / (n - 1)) * s) for k in range(n)]
    K.loft(b, spine, (1.0, 0.0, 0.0), lambda f: table(W, f) * s, lambda f: table(Dp, f) * s,
           lambda f: -0.012 * s * math.sin(math.pi * f), part, sides=14 if fine else 6, stage=0.9, tint=tint)
    CO.limb(b, [(x, y, z + 1.44 * s), (x, y + 0.01 * s, z + 1.54 * s)], [0.055 * s, 0.05 * s], part, tint=tint, fine=fine)
    K.blob(b, (x, y + 0.012 * s, z + 1.62 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
           lambda u, v, w, s=s: 0.095 * s / math.sqrt(u * u + (v / 1.2) ** 2 + (w / 1.05) ** 2), part,
           rings=8 if fine else 4, segs=10 if fine else 5, tint=tint)  # the head
    K.blob(b, (x, y - 0.01 * s, z + 1.655 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
           lambda u, v, w, s=s: 0.1 * s / math.sqrt(u * u + (v / 1.0) ** 2 + (w / 1.0) ** 2) * (1.0 if v > -0.2 else 0.6),
           part, rings=6 if fine else 3, segs=10 if fine else 5, tint=tint * 0.6)  # the cap of curls, darker
    for side in (-1, 1):
        if lift:  # the upper arm out and up, the forearm back in over the head, the palm turned up under the load
            sh = (x + side * 0.19 * s, y, z + 1.41 * s)
            el = (x + side * 0.34 * s, y + 0.02 * s, z + 1.6 * s)
            wr = (x + side * 0.2 * s, y + 0.03 * s, z + 1.86 * s)
            CO.limb(b, [sh, el, wr], [0.068 * s, 0.05 * s, 0.036 * s], part, tint=tint, fine=fine)
            K.blob(b, (x + side * 0.17 * s, y + 0.03 * s, z + 1.895 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),
                   lambda u, v, w, s=s: 0.05 * s / math.sqrt(u * u + v * v + (w / 0.45) ** 2), part,
                   rings=4 if fine else 3, segs=6 if fine else 4, tint=tint)  # the palm
            continue
        if side == 1 and not right_arm:  # the shoulder's stump, the cast arm still on the banker
            K.blob(b, (x + 0.19 * s, y, z + 1.4 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w, s=s: 0.055 * s, part,
                   rings=4, segs=6, tint=tint)
            continue
        sh = (x + side * 0.19 * s, y, z + 1.41 * s)
        if side == 1 and raised:  # the right arm up, holding a shaft
            el, wr = (x + 0.3 * s, y, z + 1.6 * s), (x + 0.33 * s, y, z + 1.84 * s)
        else:
            el, wr = (x + side * 0.235 * s, y + 0.02 * s, z + 1.13 * s), (x + side * 0.245 * s, y + 0.05 * s, z + 0.9 * s)
        CO.limb(b, [sh, el, wr], [0.06 * s, 0.045 * s, 0.034 * s], part, tint=tint, fine=fine)
    if raised and spear:  # the spear's shaft in the raised hand, its butt on the base (`spear` False: the hand holds
        # something else, the caller's)
        b.tube_path([(t(x + 0.33 * s), t(y), t(z + 0.02)), (t(x + 0.33 * s), t(y), t(z + 2.0 * s))], t(0.012 * s), part,
                    sides=6 if fine else 3, stage=0.9, tint=tint)


def statue(b, rng):
    """The masterpiece of the studio in the middle of the yard, finished and being polished: Hermes in flight in
    full detail (bo_hermes.py; owner 2026-11-30: "jeden posąg w detalu"), on a stone base; a ladder leant by it."""
    import bo_hermes as HE
    sx, sy = STATUE
    b.solid("statue base", t(sx - 0.3), t(sy - 0.3), 0, t(sx + 0.3), t(sy + 0.3), t(BASE_H))
    b.cbox(t(sx - 0.3), t(sy - 0.3), 0, t(0.6), t(0.6), t(BASE_H), t(0.02), "stone", stage=0.4, tint=0.55)
    first = b.mark()
    h = HE.hermes(b, sx, sy, BASE_H, s=0.85, yaw=0.3, unfinished=True)
    b.solid_since("statue", first)
    # A ladder leant against the base's west side, its rails, its rungs.
    lx = sx - 0.52
    b.prop("ladder", t(lx - 0.12), t(sy - 0.2), 0, t(lx + 0.18), t(sy + 0.2), t(1.6))
    for oy in (-0.17, 0.17):
        b.box(t(lx - 0.1), t(sy + oy - 0.02), 0, t(0.04), t(0.04), t(1.55), "wood", stage=0.6, tint=0.5)
    for k in range(5):
        b.box(t(lx - 0.1), t(sy - 0.17), t(0.25 + k * 0.3), t(0.04), t(0.34), t(0.03), "wood", stage=0.6, tint=0.45)


@makes("plant", "cloth")
def workshop(b, rng):
    """Under the lean-to: the table with the clay models and a mould's halves; the banker with the cast arm, the
    chisel set to it, the hammer over it (group 1)."""
    b.prop("model table", t(0.75), t(0.75), 0, t(1.95), t(1.2), t(1.05))
    for lx in (0.8, 1.9):
        for ly in (0.8, 1.15):
            b.box(t(lx - 0.025), t(ly - 0.025), 0, t(0.05), t(0.05), t(0.72), "wood", stage=0.6, tint=0.45)
    b.cbox(t(0.75), t(0.75), t(0.72), t(1.2), t(0.45), t(0.05), t(0.008), "wood", stage=0.62, tint=0.5)
    for k, mx in enumerate((0.95, 1.2)):  # two small clay models of the figure, kept moist under cloths
        sheet(b, mx, 0.97, 0.77, 0.26, r=0.045, seed=10 + k, tint=0.5 + 0.1 * k)
    for k in range(2):  # the halves of a clay mould, open
        b.lathe(t(1.55 + k * 0.22), t(0.97), t(0.77), [(t(0.09), 0), (t(0.09), t(0.05)), (t(0.07), t(0.06)), (t(0.07), t(0.02)),
                                                        (t(0.0), t(0.02))], "orange_clay", sides=12 if b.detail else 5,
                stage=0.92, tint=0.3)
    kx, ky = BANKER
    b.prop("banker", t(kx - 0.38), t(ky - 0.22), 0, t(kx + 0.38), t(ky + 0.22), t(0.61))
    b.cbox(t(kx - 0.35), t(ky - 0.2), 0, t(0.7), t(0.4), t(0.5), t(0.03), "stone", stage=0.5, tint=0.45)
    CO.limb(b, [(kx - 0.25, ky, 0.55), (kx - 0.02, ky + 0.01, 0.56), (kx + 0.2, ky + 0.02, 0.55)], [0.05, 0.04, 0.03],
            "bronze", tint=0.55, fine=b.detail)  # the cast arm laid on it
    b.prop("chisel", t(kx - 0.04), t(ky - 0.03), t(0.61), t(kx + 0.42), t(ky + 0.03), t(0.95))
    b.box(t(kx - 0.01), t(ky - 0.008), t(0.6), t(0.016), t(0.016), t(0.13), "iron", stage=0.95)  # the chisel, on the arm
    b.loop = 1 if b.detail else None
    hz = 0.82
    TL.smith_hammer(b, (kx, ky, hz - 0.02), (0, 0, -1), (1, 0, 0), scale=0.7, haft_len=0.32)  # iron on the chisel's head
    b.loop = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def stock(b, rng):
    """South-west: the bronze brought for the work, three ox-hide ingots stacked crosswise a load (slot 0, 1-4)."""
    x0, y0 = STOCK
    code = __import__("bo_goods").code("bronze")
    g = random.Random(b.name.replace("_lod1", "") + " stock")
    for k in range(4):
        cx, cy = x0 + 0.27 + (k % 2) * 0.55, y0 + 0.25 + (k // 2) * 0.5
        b.store = (0, code, k + 1)
        b.prop("bronze load %d" % k, t(cx - 0.21), t(cy - 0.21), 0, t(cx + 0.21), t(cy + 0.21), t(0.15))
        for layer in range(3):
            FO.ingot(b, cx, cy, layer * 0.05, layer % 2 == 0, g.uniform(0.25, 0.5))
    b.store = None


def sheet(b, cx, cy, z, h, r=0.2, raised=False, seed=0, part="linen", tint=0.6):
    """A sheet thrown over a figure (owner 2026-11-30: "na pozostałe figury narzuć prześcieradła"; 2026-12-01: "trochę
    więcej trójkątów i lejącego materiału"): the cloth rests on the head, the shoulders and the hips and falls from
    them in folds that deepen and drift as they run down, its hem rising and dipping in waves and spreading out on
    the base. `h` the figure's height over z, `r` its half width at the shoulders. One closed body of 48 x 72 quads
    (far 6 x 10), shaded smooth."""
    g = random.Random(b.name.replace("_lod1", "") + " sheet %d" % seed)
    ph = [g.uniform(0, 6.3) for _ in range(5)]
    prof = [(0.0, 1.32), (0.03, 1.2), (0.1, 1.07), (0.25, 0.98), (0.5, 0.95), (0.66, 0.99), (0.78, 1.08), (0.84, 1.02),
            (0.87, 0.66), (0.9, 0.56), (0.95, 0.5), (0.985, 0.33), (1.0, 0.0)]

    def radius(f):
        for (f0, v0), (f1, v1) in zip(prof, prof[1:]):
            if f <= f1:
                u = (f - f0) / (f1 - f0)
                u = u * u * (3 - 2 * u)
                return v0 + (v1 - v0) * u
        return 0.0
    rows, segs = (48, 72) if b.detail else (6, 10)

    def at(f, a):  # the cloth's radius at height share f and angle a
        amp = 0.03 + 0.13 * (1.0 - f) ** 1.6 if f < 0.84 else 0.02  # deep folds low down, smooth over the shoulders
        drift = 0.6 * (1.0 - f)  # the folds wander as they fall
        fold = (math.sin(7 * a + ph[0] + drift) + 0.55 * math.sin(11 * a + ph[1] - 1.3 * drift) +
                0.35 * math.sin(4 * a + ph[2]))
        return r * radius(f) * (1.0 + amp * fold)
    rings = []
    for k in range(rows):
        f = k / rows
        ring = []
        for m in range(segs):
            a = 2 * math.pi * m / segs
            rr = at(f, a)
            zz = h * f
            if k == 0:  # the hem: rising and dipping in waves, spread on the base
                zz += h * (0.012 + 0.01 * math.sin(5 * a + ph[3]) + 0.006 * math.sin(9 * a + ph[4]))
                rr *= 1.0 + 0.06 * math.sin(3 * a + ph[4])
            ring.append(b.bm.verts.new((t(cx + rr * math.cos(a)), -t(cy + rr * math.sin(a)), t(z + zz))))
        rings.append(ring)
    top = b.bm.verts.new((t(cx), -t(cy), t(z + h)))
    bot = b.bm.verts.new((t(cx), -t(cy), t(z + 0.002)))
    faces = []
    for r0, r1 in zip(rings, rings[1:]):
        for m in range(segs):
            n_ = (m + 1) % segs
            faces.append(b.bm.faces.new((r0[m], r0[n_], r1[n_], r1[m])))
    for m in range(segs):
        n_ = (m + 1) % segs
        faces.append(b.bm.faces.new((rings[-1][m], rings[-1][n_], top)))
        faces.append(b.bm.faces.new((rings[0][n_], rings[0][m], bot)))
    b._tag(faces, part, 0.97, False, False, A.STILL, (0, 0), tint)
    b.smooth.update(faces)
    return at


def _mid(a, b_):
    return tuple((a[i] + b_[i]) / 2 + (0.03 if i == 0 else 0.0) for i in range(3))


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth")
def finished(b, rng):
    """South-east: the finished statues waiting for the cart, each under a sheet and roped on its base (slot 1,
    1-2), their arms down."""
    code = __import__("bo_goods").code("sculpture")
    for k, (cx, cy) in enumerate(DONE):
        b.store = (1, code, k + 1)
        b.prop("finished statue %d" % k, t(cx - 0.29), t(cy - 0.29), 0, t(cx + 0.29), t(cy + 0.29), t(1.63))
        b.cbox(t(cx - 0.25), t(cy - 0.25), 0, t(0.5), t(0.5), t(0.14), t(0.02), "stone", stage=0.96, tint=0.5)
        at = sheet(b, cx, cy, 0.14, 1.47, r=0.19, seed=k, tint=0.55 + 0.1 * k)
        if b.detail:  # the rope round the sheet at the waist, lying on its folds
            ring = []
            for i in range(49):
                a = 2 * math.pi * i / 48
                rr = at(0.55, a) + 0.008
                ring.append((t(cx + rr * math.cos(a)), t(cy + rr * math.sin(a)), t(0.14 + 0.55 * 1.47)))
            b.tube_path(ring, t(0.011), "rope", sides=6, stage=0.98, caps=False)
    b.store = None


def path(b, rng):
    px0, px1 = PATH
    b.solid("path", t(px0), t(STATUE[1] + 0.32), 0, t(px1), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = STATUE[1] + 0.35
    while yy < 3.8:
        for cx in (px0 + g.uniform(0.02, 0.05), px0 + 0.25 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.2, 0.22)), t(0.36), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.42


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth")
def story(b, rng, name):
    """The strip east of the statue (x 2.3-3.95, y 1.85-2.85)."""
    if name == "hephaestus":  # an altar, a bronze hammer and tongs laid on it
        GR._altar(b, 2.9, 2.2)
        b.prop("hammer and tongs", t(2.92), t(2.22), t(0.78), t(3.38), t(2.54), t(0.84))
        TL.smith_hammer(b, (3.02, 2.25, 0.78 + 0.026 * 0.7), (0, -1, 0), (1, 0, 0), scale=0.7, haft_len=0.3,
                        part="bronze", stage=0.94, tint=0.55)
        for oy in (2.44, 2.47):
            b.box(t(2.98), t(oy), t(0.78), t(0.36), t(0.012), t(0.014), "bronze", stage=0.95, tint=0.45)
    elif name == "bust":  # a clay bust on a stand: the model of the statue's head
        b.prop("bust stand", t(2.95), t(2.1), 0, t(3.35), t(2.5), t(1.5))
        b.log((t(3.15), t(2.3), 0), (t(3.15), t(2.3), t(1.0)), t(0.05), sides=8 if b.detail else 4, stage=0.6, tint=0.4)
        for a in range(3):  # its three feet
            ang = 2 * math.pi * a / 3
            b.box(t(3.15 + 0.12 * math.cos(ang) - 0.1), t(2.3 + 0.12 * math.sin(ang) - 0.02), 0, t(0.2), t(0.04), t(0.04),
                  "wood", stage=0.6, tint=0.45)
        b.cbox(t(3.0), t(2.15), t(1.0), t(0.3), t(0.3), t(0.04), t(0.006), "wood", stage=0.62, tint=0.5)
        sheet(b, 3.15, 2.3, 1.04, 0.42, r=0.14, seed=20, tint=0.6)  # the clay bust under a damp cloth
    else:  # mould: the two halves of a clay mould for the torso, opened on the ground
        for k, mx in enumerate((2.75, 3.35)):
            b.prop("mould half %d" % k, t(mx - 0.25), t(2.0), 0, t(mx + 0.25), t(2.7), t(0.2))
            b.cbox(t(mx - 0.23), t(2.02), 0, t(0.46), t(0.66), t(0.12), t(0.02), "orange_clay", stage=0.9, tint=0.35 + 0.1 * k)
            K.blob(b, (mx, 2.35, 0.12), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda u, v, w: 0.17 / math.sqrt(u * u + (v / 0.35) ** 2 + (w / 1.6) ** 2), "charcoal",
                   rings=4 if b.detail else 3, segs=8 if b.detail else 4, tint=0.3)  # the burnt-out hollow


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def rack(b, rng):
    """The sculptor's tools on a rack on the shed's east face: a hammer, chisels, a rasp, calipers (ch. 43)."""
    TL.tool_rack(b, 3.74, 1.0, 0.0, "y", 1, "sculptor")



def build(b, rng, story_name):
    shed(b, rng)
    with b.raised(t(D.FLOOR)):  # the table and the banker on the lean-to's floor
        workshop(b, rng)
    statue(b, rng)
    stock(b, rng)
    rack(b, rng)
    finished(b, rng)
    path(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 12)
    b.scaffold(height=t(2.8))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    kx, ky = BANKER
    pivot = Vector((t(kx + 0.32), -t(ky), t(0.86 + D.FLOOR)))

    def pose(time):
        tt = time % 0.5  # eight light blows a loop: chasing, not hewing
        a = math.radians(30) * ((tt / 0.38) if tt < 0.38 else (1.0 - (tt - 0.38) / 0.06) if tt < 0.44 else 0.0)
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(max(0.0, a), 4, "Y") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("banker", "chisel")
