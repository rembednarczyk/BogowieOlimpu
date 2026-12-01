"""The orange tenders' lodge and the orange tree (expansion, P:8; docs/gameplay/04-zywnosc.md "Pomarańcze";
docs/STYL-BUDOWLI.md ch. 28).

Mechanics unchanged (data/production.json, data/building_stats.json): the lodge (2x2, road, 12 workers, fire risk)
sends its tenders to the orange trees around it (each a 1x1 tile of meadow, no road); a tree ripens from their visits
(core husbandry.cpp OrchardState: 0-100 %), the harvesters pick it in months 7-9, the lodge keeps up to 5 loads until
its cart takes them to a granary. Pattern (S-008, eZeus buildings/egrowerslodge.cpp, eresourcebuilding.cpp, sprites
orangeTendersLodge30 and the orange tree's six textures; analysis only): the lodge one image with a work overlay and
its waiting oranges by count; the tree six images, from bare to heavy with fruit (ripeness 0-5).

Here: the lodge a mudbrick house under thatch at the back, its door south to the road; crates of oranges west of the
path, one for each load waiting (slot 0 loads 1-4, slot 1 the fifth; boot.gd orange_slots), stacked as work leaves
them; east of the path a steelyard on a post weighing a basket of oranges (the work loop, 4 s); the story east of
the house. The tree a short trunk, a round dense crown, its fruit by its ripeness (slot 0, stage 0-5: boot.gd
tree_slots): none, white blossom, small green fruit, green and orange, orange, heavy with fruit and some fallen.
"""
import math
import random

import bo_detail as D
import bo_goods as GD
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

LODGE = (0.3, 0.36, 2.4, 1.78)  # x, y, w, d of the house's walls (m)
WALL_Z, WALL_H = 0.25, 1.9
DOOR = (1.2, 0.8, 1.6)  # from the front's west end: x 1.5-2.3 m
FRONT_WINDOW = 0.35  # its width; in the middle of the front between the west corner and the door (owner
# 2026-11-30: "okno z przodu przy drzwiach na środku ściany"), clear of the west wall's thickness (0.34 m)
CRATE = (0.5, 0.36, 0.24)  # a crate's length (x), depth (y), height (m)
POST = (3.02, 2.95)  # the steelyard's post (m)
PIVOT = (2.65, 2.95, 1.42)  # the steelyard's pivot under the post's arm (m)
PERIOD = 4.0  # the steelyard's rocking (s)
STAGES = 6  # the tree's fruit: 0 bare ... 5 ripe and falling (eZeus: six textures)


def orange(b, x, y, z, r, part="orange_fruit", tint=None, rng=None, fine=True):
    """An orange: a ball a little flattened, its foot at z (m); `fine` False on a tree (dozens of them, seen
    from further: 8 sides, 4 rings)."""
    tint = tint if tint is not None else (rng.uniform(0.35, 0.75) if rng else 0.5)
    rings = 6 if (b.detail and fine) else 4 if b.detail else 2
    sides = 12 if (b.detail and fine) else 8 if b.detail else 5
    prof = [(math.sin(math.pi * k / rings) * r * (1.0 if 0 < k < rings else 0.0),
             r * 0.93 * (1 - math.cos(math.pi * k / rings))) for k in range(rings + 1)]
    b.lathe(t(x), t(y), t(z), [(t(a), t(c)) for a, c in prof], part, sides=sides, stage=0.97, tint=tint)


@makes("food")
def crate(b, x0, y0, z0, rng, name, full=True, prop=True):
    """A crate of slats on a board floor, corner posts, full to the rim with oranges (m; x0, y0 its north-west);
    `prop` False inside another's box (on a cart's bed)."""
    L, W, H = CRATE
    if prop:
        b.prop(name, t(x0), t(y0), t(z0), t(x0 + L), t(y0 + W), t(z0 + H + 0.01))
    if not b.detail:
        b.box(t(x0), t(y0), t(z0), t(L), t(W), t(H - 0.02), "lath", stage=0.95, tint=0.55)
        if full:
            b.box(t(x0 + 0.02), t(y0 + 0.02), t(z0 + H - 0.02), t(L - 0.04), t(W - 0.04), t(0.03), "orange_fruit",
                  stage=0.97)
        return
    b.box(t(x0), t(y0), t(z0), t(L), t(W), t(0.02), "lath", stage=0.95, tint=0.5)  # its floor
    for cx in (x0, x0 + L - 0.03):  # corner posts
        for cy in (y0, y0 + W - 0.03):
            b.box(t(cx), t(cy), t(z0), t(0.03), t(0.03), t(H), "lath", stage=0.95, tint=0.4)
    for k, zz in enumerate((0.04, 0.14)):  # two slats on each side, a gap between
        for yy in (y0, y0 + W - 0.015):
            b.box(t(x0 + 0.03), t(yy), t(z0 + zz), t(L - 0.06), t(0.015), t(0.08), "lath", stage=0.95,
                  tint=0.45 + 0.1 * k)
        for xx in (x0, x0 + L - 0.015):
            b.box(t(xx), t(y0 + 0.03), t(z0 + zz), t(0.015), t(W - 0.06), t(0.08), "lath", stage=0.95,
                  tint=0.5 + 0.1 * k)
    if not full:
        return
    g = random.Random(name)
    r = 0.04
    nx, ny = int((L - 0.05) / (2 * r)), int((W - 0.05) / (2 * r))
    for layer in range(2):  # two layers to the rim, the top one a little heaped
        for i in range(nx - layer):
            for j in range(ny - layer):
                ox = x0 + 0.03 + r + (i + 0.5 * layer) * 2 * r + g.uniform(-0.006, 0.006)
                oy = y0 + 0.03 + r + (j + 0.5 * layer) * 2 * r + g.uniform(-0.006, 0.006)
                orange(b, ox, oy, z0 + H - 0.1 + layer * 0.055 + g.uniform(-0.005, 0.01), r, rng=g)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def crates(b, rng):
    """One crate of oranges for each load waiting (up to 5, data/production.json), west of the path: two on the
    ground, two set on them a little askew, the fifth further on (slot 0 loads 1-4, slot 1 the fifth)."""
    code = GD.code("oranges")
    H = CRATE[2]
    spots = ((0.2, 2.6, 0.0), (0.26, 3.02, 0.0), (0.24, 2.63, H + 0.01), (0.3, 3.04, H + 0.01), (0.16, 3.5, 0.0))
    for k, (x0, y0, z0) in enumerate(spots):
        b.store = (0, code, k + 1) if k < 4 else (1, code, 1)
        crate(b, x0, y0, z0, rng, "crate %d" % k)
    b.store = None


def ladder(b, x, y_foot, y_top, z_top, width=0.4, name="ladder"):
    """A ladder leaning on a wall: its feet at y_foot, its top against the wall (m)."""
    b.prop(name, t(x - 0.03), t(min(y_foot, y_top) - 0.02), 0, t(x + width + 0.03), t(max(y_foot, y_top) + 0.03),
           t(z_top))
    for sx in (x, x + width):
        b.log((t(sx), t(y_foot), t(0.025)), (t(sx), t(y_top), t(z_top)), t(0.022), sides=6, stage=0.9, tint=0.5)
    if b.detail:
        n = int(z_top / 0.3)
        for k in range(1, n + 1):
            f = k / (n + 1)
            yy, zz = y_foot + (y_top - y_foot) * f, z_top * f
            b.log((t(x), t(yy), t(zz)), (t(x + width), t(yy), t(zz)), t(0.014), sides=5, stage=0.9, tint=0.6)


def steelyard(b, rng):
    """A steelyard on a post east of the path: an arm out from the post's top, the beam hung under it on a short
    rope, a basket of oranges on its short arm, a stone on its long one; the beam rocks as the load is weighed
    (group 1 of the work loop, 4 s)."""
    from mathutils import Matrix
    px, py = POST
    vx, vy, vz = PIVOT
    b.prop("steelyard post", t(px - 0.06), t(py - 0.06), 0, t(px + 0.06), t(py + 0.06), t(1.75))
    b.log((t(px), t(py), 0), (t(px), t(py), t(1.72)), t(0.045), sides=8, stage=0.5, tint=0.45)
    b.prop("steelyard arm", t(vx - 0.04), t(py - 0.04), t(1.58), t(px - 0.06), t(py + 0.04), t(1.66))
    b.log((t(px + 0.04), t(py), t(1.62)), (t(vx - 0.03), t(vy), t(1.62)), t(0.03), sides=8, stage=0.5)  # its arm west
    b.log((t(px), t(py), t(1.25)), (t(px - 0.22), t(py), t(1.6)), t(0.02), sides=6, stage=0.5)  # a brace
    b.loop = 1 if b.detail else None  # the short rope with the beam
    b.tube_path([(t(vx), t(vy), t(1.6)), (t(vx), t(vy), t(vz + 0.03))], t(0.006), "rope", sides=4, stage=0.95)
    b.loop = 1 if b.detail else None
    north, south = 0.2, 0.42  # the beam's arms, the basket's (north) and the stone's (south)
    b.log((t(vx), t(vy - north), t(vz)), (t(vx), t(vy + south), t(vz)), t(0.018), sides=6, stage=0.6, tint=0.4)
    for k in range(6 if b.detail else 0):  # its marks along the long arm
        yy = vy + 0.08 + k * 0.055
        b.box(t(vx - 0.019), t(yy), t(vz - 0.004), t(0.038), t(0.006), t(0.008), "iron", stage=0.62)
    sy = vy + south - 0.06  # the stone on a loop of rope
    b.tube_path([(t(vx), t(sy), t(vz)), (t(vx), t(sy), t(vz - 0.12))], t(0.005), "rope", sides=4, stage=0.95)
    b.lathe(t(vx), t(sy), t(vz - 0.24), [(t(0.0), 0), (t(0.06), t(0.03)), (t(0.065), t(0.08)), (t(0.04), t(0.12)),
                                         (t(0.0), t(0.13))], "stone", sides=10 if b.detail else 5, stage=0.6, tint=0.4)
    by = vy - north + 0.02  # the basket's three ropes and the basket
    bz = vz - 0.62
    for a in (0.0, 2.1, 4.2):
        b.tube_path([(t(vx), t(by), t(vz)), (t(vx + 0.13 * math.cos(a)), t(by + 0.13 * math.sin(a)), t(bz + 0.15))],
                    t(0.004), "rope", sides=3, stage=0.95)
    with b.making("reed"):
        b.lathe(t(vx), t(by), t(bz), [(t(0.1), 0), (t(0.14), t(0.12)), (t(0.15), t(0.15)), (t(0.13), t(0.15)),
                                      (t(0.1), t(0.04))], "thatch", sides=14 if b.detail else 6, stage=0.95, tint=0.45)
    if b.detail:
        with b.making("food"):
            g = random.Random(b.name + " scale")
            for layer, (z, n, r) in enumerate(((0.06, 6, 0.07), (0.1, 4, 0.045), (0.14, 1, 0.0))):
                for i in range(n):
                    a = 2 * math.pi * i / max(n, 1) + layer
                    orange(b, vx + r * math.cos(a), by + r * math.sin(a), bz + z, 0.038, rng=g)
    b.loop = None
    if not b.detail:
        return
    pivot = (t(vx), -t(vy), t(vz))

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        a = 0.11 * math.sin(2 * math.pi * tt) * math.exp(-1.6 * tt) + 0.03 * math.sin(4 * math.pi * tt)
        m = Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "X") @ Matrix.Translation((-pivot[0], -pivot[1], -pivot[2]))
        return {1: m}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("steelyard post", "steelyard arm")


def altar(b, x, y, rng):
    """Hera's altar (her orchard, P:21): a small stone altar, a bronze bowl heaped with oranges on it, a wreath of
    leaves round its top, embers smouldering on its back; at its side a young orange tree in a big pot."""
    b.solid("altar", t(x), t(y), 0, t(x + 0.5), t(y + 0.36), t(0.78))
    b.cbox(t(x - 0.04), t(y - 0.04), 0, t(0.58), t(0.44), t(0.14), t(0.015), "stone", stage=0.55, tint=0.5)
    b.cbox(t(x), t(y), t(0.14), t(0.5), t(0.36), t(0.56), t(0.015), "stone_cool", stage=0.6, tint=0.55)
    b.cbox(t(x - 0.03), t(y - 0.03), t(0.7), t(0.56), t(0.42), t(0.08), t(0.012), "marble", stage=0.62, tint=0.6)
    b.prop("offering bowl", t(x + 0.04), t(y + 0.04), t(0.78), t(x + 0.32), t(y + 0.32), t(0.94))
    b.lathe(t(x + 0.18), t(y + 0.18), t(0.78), [(t(0.04), 0), (t(0.12), t(0.05)), (t(0.13), t(0.07)),
                                                (t(0.11), t(0.07))], "bronze", sides=18 if b.detail else 6, stage=0.95)
    if b.detail:
        with b.making("food"):
            g = random.Random(b.name + " altar")
            for i, (r, z) in enumerate(((0.07, 0.83), (0.07, 0.83), (0.07, 0.83), (0.07, 0.83), (0.0, 0.88))):
                a = 2 * math.pi * i / 4
                orange(b, x + 0.18 + r * math.cos(a), y + 0.18 + r * math.sin(a), z - 0.04, 0.04, rng=g)
        with b.making("fire"):
            for k in range(4):
                b.cbox(t(x + 0.36 + 0.03 * (k % 2)), t(y + 0.12 + 0.05 * k), t(0.78), t(0.04), t(0.04), t(0.02),
                       t(0.006), "embers", stage=0.96, tint=(0.3, 0.7)[k % 2])
        with b.making("plant"):  # the wreath round its top
            pts = [(t(x - 0.035 + 0.57 * f), t(y - 0.035), t(0.66 + 0.03 * math.sin(math.pi * f * 4)))
                   for f in [i / 12 for i in range(13)]]
            b.tube_path(pts, t(0.02), "leaves", sides=5, stage=0.95, tint=0.5)


@makes("plant", "food")
def tree(b, x, y, scale, stage_slots, name="tree", fallen=True, z0=0.0):
    """An orange tree at (x, y) (m): a short trunk forking into three, a round dense crown of leaves; its fruit by
    `stage_slots` (True: each stage 0-5 under its store code, as the game shows its ripeness; an int: that stage
    only, for a tree in a pot); z0 its foot (a pot's earth)."""
    s = scale
    g = random.Random(name)
    crown_z = z0 + 0.82 * s  # a low crown, as an orange tree's
    lobes = [(0.0, 0.0, 0.12, 0.52)] + [(0.4 * math.cos(a), 0.4 * math.sin(a), g.uniform(-0.08, 0.06), 0.4)
                                        for a in [k * 2 * math.pi / 6 + g.uniform(-0.25, 0.25) for k in range(6)]]
    reach = max(math.hypot(lx, ly) + r for lx, ly, _, r in lobes) * s * 1.08 + 0.06 * s  # with the fruit hanging out
    b.prop(name + " trunk", t(x - 0.1 * s), t(y - 0.1 * s), t(z0), t(x + 0.1 * s), t(y + 0.1 * s), t(crown_z - 0.2 * s))
    b.prop(name + " crown", t(x - reach), t(y - reach), t(crown_z - 0.2 * s), t(x + reach), t(y + reach),
           t(crown_z + 1.15 * s))
    b.lathe(t(x), t(y), t(max(z0 - 0.02, 0.0)), [(t(0.09 * s), 0), (t(0.07 * s), t(0.3 * s)), (t(0.06 * s), t(0.62 * s))], "bark",
            sides=10 if b.detail else 5, stage=0.9, tint=0.45,
            shape=(lambda a: 1.0 + 0.08 * math.sin(3 * a)) if b.detail else None)
    for k in range(3 if b.detail else 0):  # three limbs into the crown
        a = 2 * math.pi * k / 3 + 0.4
        b.log((t(x), t(y), t(z0 + 0.58 * s)), (t(x + 0.28 * s * math.cos(a)), t(y + 0.28 * s * math.sin(a)), t(crown_z + 0.05 * s)),
              t(0.035 * s), sides=6, stage=0.9, tint=0.45)
    for k, (lx, ly, lz, r) in enumerate(lobes if b.detail else lobes[:1] + lobes[1::2]):
        rr = r * s * (1.0 if b.detail else 1.15)
        K.blob(b, (x + lx * s, y + ly * s, crown_z + lz * s + rr * 0.85), (1, 0, 0), (0, 0, 1), (0, 1, 0),
               lambda a, e, f, rr=rr, ph=g.uniform(0, 6): rr * (1.0 + 0.08 * math.sin(5 * a + ph) * math.cos(3 * f)),
               "leaves", rings=9 if b.detail else 4, segs=14 if b.detail else 6, tint=g.uniform(0.12, 0.32))  # dark, glossy

    def surface(count, seed, low=-0.6, high=0.75, out=1.0):
        """Points on the crown's skin, more on its outside and lower half (where fruit hangs and shows)."""
        gg = random.Random(name + seed)
        pts = []
        while len(pts) < count:
            lx, ly, lz, r = gg.choice(lobes[1:] if gg.random() < 0.75 else lobes[:1])
            th = gg.uniform(0, 2 * math.pi)
            el = gg.uniform(low, high)
            rr = r * s * (1.0 if b.detail else 1.15) * out
            cx, cy, cz = x + lx * s, y + ly * s, crown_z + lz * s + rr * 0.85
            px, py, pz = cx + rr * math.cos(el) * math.cos(th), cy + rr * math.cos(el) * math.sin(th), cz + rr * math.sin(el)
            if math.hypot(px - x, py - y) > 0.25 * s or pz < crown_z:  # not inside the trunk's line
                pts.append((px, py, pz))
        return pts

    stages = range(STAGES) if stage_slots is True else [stage_slots]
    for stage in stages:
        if stage_slots is True:
            b.store, b.store_good = (0, stage, 1), False  # the slot holds the tree's ripeness, not a good
        dense = 1.0 if b.detail else 0.25
        if stage == 1:  # white blossom
            for k, (px, py, pz) in enumerate(surface(int(70 * dense), "blossom", out=1.04)):
                b.lathe(t(px), t(py), t(pz - 0.012 * s), [(t(0.0), 0), (t(0.03 * s), t(0.012 * s)), (t(0.0), t(0.024 * s))],
                        "flower_white", sides=5, stage=0.97, tint=0.8)
        elif stage >= 2:
            n = {2: 45, 3: 60, 4: 72, 5: 84}[stage]
            r = {2: 0.03, 3: 0.04, 4: 0.048, 5: 0.052}[stage] * max(s, 0.6)
            for k, (px, py, pz) in enumerate(surface(int(n * dense), "fruit %d" % stage, low=-0.75, high=0.5, out=1.0)):
                px, py, pz = x + (px - x) * 1.04, y + (py - y) * 1.04, pz + r * 0.6  # hanging out of the leaves
                part = "orange_unripe" if stage == 2 or (stage == 3 and k % 2) else "orange_fruit"
                orange(b, px, py, pz - r, r, part=part, tint=0.3 + 0.5 * ((k * 37) % 10) / 10, fine=False)
            if stage == 5 and fallen and b.detail:  # a few fallen in the grass
                gg = random.Random(name + " fallen")
                for k in range(5):
                    a, d = gg.uniform(0, 2 * math.pi), gg.uniform(0.3, 0.55) * s
                    orange(b, x + d * math.cos(a), y + d * math.sin(a), 0.0, r, rng=gg, fine=False)
    if stage_slots is True:
        b.store, b.store_good = None, True


@makes("plant", "food", "soil")
def orange_tree(b, rng):
    """The orange tree (1x1 tile on meadow): a ring of turned earth round its foot to keep the water, grass."""
    x = y = 1.0
    b.lathe(t(x), t(y), 0, [(t(0.44), 0), (t(0.42), t(0.025)), (t(0.0), t(0.02))], "soil", sides=20, stage=0.05,
            tint=0.45)  # a round basin of turned earth
    tree(b, x, y, 1.0, True, name="orange tree")
    D.grass(b, rng, 14)
    b.scaffold(height=t(2.4))


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """East of the house (x 2.8-3.85 m): "hera" her altar and a young tree in a pot; "nursery" saplings in pots on a
    bench, stakes, a water jar; "cart" a handcart with crates and a stack of empty ones."""
    if name == "hera":
        altar(b, 3.1, 0.75, rng)
        b.prop("tree pot", t(3.1), t(1.6), 0, t(3.7), t(2.2), t(0.5))
        with b.making("soil"):
            b.lathe(t(3.4), t(1.9), 0, [(t(0.18), 0), (t(0.28), t(0.3)), (t(0.3), t(0.45)), (t(0.26), t(0.48))],
                    "roof_tile", sides=18 if b.detail else 6, stage=0.9, tint=0.5, top="soil")
        tree(b, 3.4, 1.9, 0.55, 4, name="pot tree", z0=0.5)  # on the pot's earth
    elif name == "nursery":
        b.solid("bench", t(2.85), t(0.8), 0, t(3.75), t(1.25), t(0.42))
        for bx in (2.88, 3.68):
            for by in (0.83, 1.18):
                b.box(t(bx), t(by), 0, t(0.05), t(0.05), t(0.38), "wood", stage=0.9, tint=0.4)
        b.cbox(t(2.85), t(0.8), t(0.38), t(0.9), t(0.45), t(0.04), t(0.01), "wood", stage=0.9, tint=0.55)
        for k in range(4):
            px = 2.98 + k * 0.22
            b.prop("sapling %d" % k, t(px - 0.08), t(0.94), t(0.42), t(px + 0.08), t(1.1), t(0.95))
            with b.making("soil"):
                b.lathe(t(px), t(1.02), t(0.42), [(t(0.05), 0), (t(0.075), t(0.13)), (t(0.07), t(0.14))], "roof_tile",
                        sides=12 if b.detail else 5, stage=0.92, tint=0.4 + 0.1 * k, top="soil")
            if b.detail:
                b.log((t(px), t(1.02), t(0.55)), (t(px + 0.01), t(1.02), t(0.75)), t(0.008), sides=4, stage=0.93)
                with b.making("plant"):
                    K.blob(b, (px, 1.02, 0.83), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                           lambda a, e, f, k=k: 0.075 * (1.0 + 0.1 * math.sin(4 * a + k)), "leaves", rings=5, segs=8,
                           tint=0.4 + 0.08 * k)
        b.prop("stakes", t(2.85), t(1.5), 0, t(3.2), t(1.75), t(0.22))
        for k in range(7):  # a bundle of stakes for the young trees, lying
            b.log((t(2.88), t(1.53 + 0.03 * k), t(0.03 + 0.03 * (k % 2))), (t(3.17), t(1.55 + 0.03 * k),
                                                                        t(0.03 + 0.03 * (k % 2))),
                  t(0.015), sides=5, stage=0.92, tint=0.5)
        D.hydria(b, 3.55, 1.7, scale=0.7, rng=rng, name="water jar")
        b.prop("grafting stool", t(3.3), t(2.3), 0, t(3.65), t(2.6), t(0.4))
        b.lathe(t(3.47), t(2.45), 0, [(t(0.13), 0), (t(0.13), t(0.36)), (t(0.15), t(0.38))], "wood",
                sides=12 if b.detail else 5, stage=0.9, tint=0.5)
        b.box(t(3.42), t(2.4), t(0.38), t(0.12), t(0.02), t(0.006), "iron", stage=0.95)  # the grafting knife
    else:  # cart: the hunters' handcart (bo_hunt.handcart), north-south, its shafts south clear of the house
        import bo_hunt as HU
        v0, v1, u0, u1, zb = 3.03, 3.71, 0.5, 1.42, 0.34
        HU.handcart(b, u0, u1, v0, v1, zb, along="y", shaft_end=1.95, bed=None)
        for k in range(2):  # two crates of oranges on its bed
            crate(b, v0 + 0.09, u0 + 0.08 + k * 0.38, zb + 0.07, rng, "cart crate %d" % k, prop=False)
        for k in range(3):  # empty crates stacked by the house
            crate(b, 3.05 + 0.02 * k, 2.2 + 0.015 * k, k * (CRATE[2] + 0.01), rng, "empty crate %d" % k, full=False)


STORIES = {"hera": "ołtarzyk Hery: kamienny ołtarz z brązową misą pomarańczy, wieniec, żar, młode drzewko w donicy",
           "nursery": "szkółka: ława z sadzonkami w doniczkach, pęk palików, dzban wody, stołek z nożem do szczepienia",
           "cart": "wózek: dwukołowy wózek z burtami (ten sam co u myśliwych) ze skrzyniami pomarańczy, stos pustych skrzyń"}


def house(b, rng, room):
    """The house at the back under thatch, its door south, stepping stones to the road, a ladder leaning on it west
    of the door: the orange tenders' and the growers' lodges (bo_growers.py)."""
    x, y, w, d = LODGE
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    room(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="mudbrick", plaster="plaster",
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("s", (DOOR[0] - FRONT_WINDOW) / 2, FRONT_WINDOW, 0.95, 0.4), ("e", "mid", 0.4, 1.0, 0.4)])
    D.thatch_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.9 * D.ROOF_STEEP, rng, hip=0.3, overhang=0.3)
    dx = x + DOOR[0]  # stepping stones from the door to the road (south)
    b.solid("path", t(dx - 0.05), t(y + d + 0.05), 0, t(dx + DOOR[1] + 0.05), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.8:
        b.cbox(t(dx + g.uniform(0.05, 0.25)), t(yy), 0, t(g.uniform(0.4, 0.5)), t(0.32), t(0.11), t(0.03), "stone",
               stage=0.1, tint=g.uniform(0.35, 0.65))
        yy += 0.42
    ladder(b, 0.35, 2.5, y + d + 0.08, 1.9)  # leaning on the house west of the door, for the trees


def build(b, rng, story_name, room):
    """`room` lays four walls as every house's (models._room)."""
    house(b, rng, room)
    crates(b, rng)
    steelyard(b, rng)
    story(b, rng, story_name)
    D.potted_plant(b, 2.55, 3.75, scale=0.4, rng=rng, name="door plant")  # east of the path
    D.grass(b, rng, 22)
    b.scaffold(height=t(3.3))
