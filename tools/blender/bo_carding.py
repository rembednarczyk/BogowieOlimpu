"""The carding shed and its sheep (Z:45; docs/gameplay/04-zywnosc.md "Owce i Carding Shed"; docs/STYL-BUDOWLI.md
ch. 32).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the shed 2x2 by a road, 8
workers, fire risk; sheep (up to 8, placed on meadow after the shed) each give a load of fleece once a year (the first
6 months after placing); the shepherd walks to a ready sheep and shears it; the shed holds up to 5 loads (doc 19),
its cart takes them to a storehouse; Athena sanctifies it. Pattern (S-008, eZeus buildings/ecardingshed.cpp,
eresourcebuilding.cpp, characters/esheep.cpp; analysis only): the shed one image with a work overlay, the fleece
waiting by count; a sheep drawn shorn or in full fleece. The ancient wool shed (common knowledge): sheep shorn with
iron spring shears, the fleece washed, carded between two boards set with teeth, spun, dyed, woven.

The shed: a low store of mud brick under thatch at the back (farming, ch. 2), stepping stones to the road; east of it
a pen of wattle hurdles where a sheep tied to a post is being shorn, its fleece in a heap (group 1 of the work loop:
the shears' blade closes and opens); in front a bench where the fleece is carded (group 2: the upper card draws over
the lower one); west of the path the fleece waiting, a bale a load (up to 5: slot 0 loads 1-4, slot 1 the fifth;
boot.gd crate_slots("fleece")); the story in the south-east corner.
The sheep (one tile of meadow): its fleece by the days to its next shearing (boot.gd sheep_slots: 0 shorn, 1 grown
half, 2 full; slot 0), grazing (its head down to the grass and up again, the work loop, group 1).
"""
import math
import random

import bo_detail as D
import bo_growers as GR
import bo_sculpt as K
import bo_story as S
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

STORE = (0.3, 0.3, 1.9, 1.6)  # the wool store's walls (m)
WALL_Z, WALL_H = 0.25, 1.8
DOOR = (0.55, 0.8, 1.6)  # from its front's west end: x 0.85-1.65 m
PEN = (2.45, 0.35, 3.9, 2.25)  # the shearing pen inside its hurdles (m)
TIED = (3.2, 1.25)  # the sheep being shorn
BENCH = (2.45, 2.65)  # the carding bench's west end
PERIOD = 4.0
FLEECE = {0: (0.3, 0.16, 0.17, 0.0), 1: (0.36, 0.21, 0.21, 0.03), 2: (0.42, 0.27, 0.25, 0.06)}  # the body's half length,
# half width, half height and the fleece's lumps (m) shorn, grown half, full


@makes("wool", "hide")
def sheep(b, x, y, z=0.0, ang=0.0, stage=2, s=1.0, group=None, head_group=None, parts="all"):
    """A sheep standing (m; z its hooves, ang its heading from +x): a body of fleece, lumpy as it grows (FLEECE),
    four thin legs on dark hooves, a long brown face with drooping ears and dark eyes, a stub of a tail. The body
    in `group` (the sheep's fleece stage, by b.store, the caller sets it), the head in `head_group` (it grazes).
    `parts`: "fleece" the body and the tail only (what changes with the fleece), "rest" the legs and the head only
    (the same in every fleece; a work loop's part may not carry a store slot: both live in UV2.x)."""
    ca, sa = math.cos(ang), math.sin(ang)

    def at(u, v):  # along the sheep, across it, to the plot
        return x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s
    L, W, H, lump = FLEECE[stage]
    bz = z + 0.46 * s
    ph = random.Random(b.name + " sheep %.2f %.2f" % (x, y)).uniform(0, 6.28)
    rings, segs = (10, 16) if b.detail else (4, 6)

    def body(a, e, f):  # a: along, e: up, f: across (unit); the fleece in curly lumps
        bump = 1.0 + (lump / max(W, 1e-3)) * math.sin(7 * a + ph) * math.sin(6 * f + 1.3) * (1 if b.detail else 0)
        return bump / math.sqrt((a / (L * s)) ** 2 + (e / (H * s)) ** 2 + (f / (W * s)) ** 2)
    cx, cy = at(0.0, 0.0)
    if parts in ("all", "fleece"):
        K.blob(b, (cx, cy, bz), (ca, sa, 0.0), (0.0, 0.0, 1.0), (-sa, ca, 0.0), body, "wool", rings=rings, segs=segs,
               tint=0.55 + 0.1 * stage)
        tx, ty = at(-L - 0.02, 0.0)
        K.blob(b, (tx, ty, bz + 0.03 * s), (ca, sa, 0.0), (0.0, 0.0, 1.0), (-sa, ca, 0.0),
               lambda a, e, f: 1.0 / math.sqrt((a / (0.05 * s)) ** 2 + (e / (0.08 * s)) ** 2 + (f / (0.04 * s)) ** 2),
               "wool", rings=4, segs=6, tint=0.5)  # the tail
        if parts == "fleece":
            return
    for du, dv in ((0.22, 0.09), (0.22, -0.09), (-0.2, 0.09), (-0.2, -0.09)):  # the legs, the hooves
        lx, ly = at(du, dv)
        b.log((t(lx), t(ly), t(z + 0.04 * s)), (t(lx), t(ly), t(bz - 0.08 * s)), t(0.034 * s), sides=6 if b.detail else 4,
              stage=0.9, tint=0.3)
        b.lathe(t(lx), t(ly), t(z), [(t(0.03 * s), 0), (t(0.028 * s), t(0.045 * s)), (t(0.0), t(0.05 * s))], "horn",
                sides=6, stage=0.9, tint=0.4)
    b.loop = head_group if b.detail else None
    # The neck and the head, reaching forward and a little down; the face long, brown.
    NECK = 0.3  # the neck's root, the same in every fleece (the head turns about it as it grazes)
    nx, ny = at(NECK, 0.0)
    hx, hy = at(NECK + 0.22, 0.0)
    hz = bz + 0.08 * s
    b.log((t(nx), t(ny), t(bz + 0.04 * s)), (t(hx), t(hy), t(hz)), t(0.07 * s), sides=8 if b.detail else 5, stage=0.9,
          tint=0.45)  # the neck, in fleece
    tilt = -0.5  # the face pointing down and forward
    fu, fz = math.cos(tilt), math.sin(tilt)
    K.blob(b, (hx + ca * 0.06 * s * fu, hy + sa * 0.06 * s * fu, hz + 0.06 * s * fz), (ca * fu, sa * fu, fz),
           (-ca * fz, -sa * fz, fu), (-sa, ca, 0.0),
           lambda a, e, f: 1.0 / math.sqrt((a / (0.12 * s)) ** 2 + (e / (0.06 * s)) ** 2 + (f / (0.055 * s)) ** 2), "hide",
           rings=8 if b.detail else 4, segs=10 if b.detail else 6, tint=0.35)
    if b.detail:
        for side in (-1, 1):
            ex, ey = at(NECK + 0.24, side * 0.05)
            K.blob(b, (ex, ey, hz + 0.045 * s), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda a, e, f: 0.013 * s, "dark_flesh", rings=3, segs=6, tint=0.5)  # an eye
            ax_, ay_ = at(NECK + 0.18, side * 0.08)
            ox, oy = at(NECK + 0.18, side * 0.16)
            K.blob(b, ((ax_ + ox) / 2, (ay_ + oy) / 2, hz + 0.02 * s), (ox - ax_, oy - ay_, -0.03), (0, 0, 1),
                   (-(oy - ay_), ox - ax_, 0.0),
                   lambda a, e, f: 1.0 / math.sqrt((a / 0.05) ** 2 + (e / 0.012) ** 2 + (f / 0.025) ** 2), "hide",
                   rings=4, segs=6, tint=0.3)  # a drooping ear
    b.loop = None


@makes("wool", "hide")
def sheep_model(b, rng):
    """One sheep on its tile of meadow: its fleece in three stages (slot 0: 0 shorn, 1 grown half, 2 full), the head
    grazing (group 1 of the work loop: down to the grass, a bite, up again; 4 s)."""
    x = y = 1.0
    b.prop("sheep", t(x - 0.62), t(y - 0.32), 0, t(x + 0.62), t(y + 0.32), t(0.82))
    for stage in (0, 1, 2):
        b.store, b.store_good = (0, stage, 1), False  # the slot holds the fleece's stage (0-2, the shader's
        # held = v / 5 - 1 with boot.gd sheep_slots' v = (stage + 1) * 5 + 1), not a good
        sheep(b, x - 0.1, y, ang=0.0, stage=stage, parts="fleece")
    b.store, b.store_good = None, True
    sheep(b, x - 0.1, y, ang=0.0, stage=1, head_group=1, parts="rest")  # the legs, the head (grazing)
    D.grass(b, rng, 16)
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    pivot = Vector((t(x - 0.1 + 0.3), -t(y), t(0.5)))  # the neck's root (sheep: NECK, bz + 0.04)

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        down = 0.75 * (0.5 - 0.5 * math.cos(2 * math.pi * tt)) + 0.05 * math.sin(10 * math.pi * tt) * (tt > 0.35) * (tt < 0.65)
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(-down, 4, "Y") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("sheep",)


def store(b, rng, room):
    x, y, w, d = STORE
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    room(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="mudbrick", plaster="plaster",
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("w", "mid", 0.35, 0.95, 0.35)])
    D.thatch_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.9 * D.ROOF_STEEP, rng, hip=0.3, overhang=0.3)
    dx = x + DOOR[0]  # stepping stones from the door to the road (south)
    b.solid("path", t(dx - 0.05), t(y + d + 0.05), 0, t(dx + DOOR[1] + 0.05), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.8:
        b.cbox(t(dx + g.uniform(0.05, 0.25)), t(yy), 0, t(g.uniform(0.4, 0.5)), t(0.32), t(0.11), t(0.03), "stone",
               stage=0.1, tint=g.uniform(0.35, 0.65))
        yy += 0.42


def pen(b, rng):
    """East of the store: a pen of wattle hurdles (stakes, rods woven between them), a gap to the yard; inside a sheep
    tied to a post, half shorn, its fleece heaped by it; the spring shears over it (group 1: the blade closes)."""
    x0, y0, x1, y1 = PEN
    g = random.Random(b.name.replace("_lod1", "") + " pen")
    runs = [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y1), (x0 + 0.5, y1)), ((x0 + 1.0, y1), (x1, y1))]
    for k, ((ax, ay), (bx, by)) in enumerate(runs):  # each run of hurdles: stakes every 0.3 m, three rods woven
        L = math.hypot(bx - ax, by - ay)
        n = max(2, int(L / 0.3) + 1)
        lo_x, hi_x, lo_y, hi_y = min(ax, bx) - 0.03, max(ax, bx) + 0.03, min(ay, by) - 0.03, max(ay, by) + 0.03
        if ax == bx:  # an upright run between two along x: its box meets theirs at the corners
            lo_y, hi_y = lo_y + 0.06, hi_y - 0.06
        b.prop("hurdles %d" % k, t(lo_x), t(lo_y), 0, t(hi_x), t(hi_y), t(0.8))
        for i in range(n):
            f = i / (n - 1)
            sx, sy = ax + (bx - ax) * f, ay + (by - ay) * f
            b.log((t(sx), t(sy), 0), (t(sx), t(sy), t(0.78)), t(0.02), sides=5, stage=0.5, tint=g.uniform(0.35, 0.55))
        if b.detail:
            for zz in (0.12, 0.22, 0.32, 0.42, 0.52, 0.62, 0.72):  # rods woven close, a hurdle
                pts = []
                for i in range(n * 2 - 1):
                    f = i / (n * 2 - 2)
                    off = 0.02 * (1 if i % 2 else -1)
                    nx_, ny_ = -(by - ay) / L, (bx - ax) / L
                    pts.append((t(ax + (bx - ax) * f + nx_ * off), t(ay + (by - ay) * f + ny_ * off), t(zz)))
                b.tube_path(pts, t(0.018), "wood", sides=4, stage=0.55, tint=g.uniform(0.4, 0.6))
        else:
            b.box(t(lo_x + 0.02), t(lo_y + 0.02), t(0.2), t(hi_x - lo_x - 0.04), t(hi_y - lo_y - 0.04), t(0.45), "wood",
                  stage=0.55, tint=0.45)
    # The post the sheep is tied to, the sheep half shorn, the shorn fleece in a heap.
    px, py = TIED[0] + 0.62, TIED[1]
    b.prop("tie post", t(px - 0.04), t(py - 0.04), 0, t(px + 0.04), t(py + 0.04), t(0.9))
    b.log((t(px), t(py), 0), (t(px), t(py), t(0.9)), t(0.035), sides=6, stage=0.5, tint=0.4)
    b.prop("tied sheep", t(TIED[0] - 0.5), t(TIED[1] - 0.3), 0, t(TIED[0] + 0.58), t(TIED[1] + 0.3), t(0.82))
    sheep(b, TIED[0], TIED[1], ang=0.0, stage=1)
    if b.detail:
        b.tube_path([(t(TIED[0] + 0.5), t(TIED[1]), t(0.62)), (t(px - 0.03), t(py), t(0.6))], t(0.008), "rope", sides=4,
                    stage=0.6)
    with b.making("wool"):
        b.prop("shorn fleece", t(2.6), t(1.75), 0, t(3.3), t(2.15), t(0.2))
        b.lathe(t(2.95), t(1.95), 0, [(t(0.33), 0), (t(0.3), t(0.08)), (t(0.18), t(0.16)), (t(0.0), t(0.18))], "wool",
                sides=16 if b.detail else 6, stage=0.95, tint=0.8, shape=lambda a: 1.0 + 0.1 * math.sin(6 * a),
                smooth=1)
    # The spring shears at the sheep's flank: the bow at the back, two blades forward (group 1: one closes on the other).
    sx, sy, sz = TIED[0] - 0.05, TIED[1] + 0.335, 0.6
    b.prop("shears", t(sx - 0.14), t(sy - 0.03), t(sz - 0.05), t(sx + 0.16), t(sy + 0.04), t(sz + 0.06))
    b.tube_path([(t(sx - 0.1), t(sy), t(sz + 0.02)), (t(sx - 0.14), t(sy), t(sz)), (t(sx - 0.1), t(sy), t(sz - 0.02))],
                t(0.006), "iron", sides=4, stage=0.95)  # the bow
    for k, dz in enumerate((-0.02, 0.02)):
        b.loop = 1 if (b.detail and k == 1) else None
        K.plate(b, [(sx - 0.1, sy, sz + dz), (sx + 0.15, sy, sz + dz * 0.3), (sx + 0.15, sy, sz + dz * 0.3 + 0.012 * (1 if dz > 0 else -1)),
                    (sx - 0.1, sy, sz + dz + 0.012 * (1 if dz > 0 else -1))], (0, 1, 0), 0.004, "iron", stage=0.95, tint=0.5)
    b.loop = None


@makes("wool")
def bench(b, rng):
    """In front, east of the path: a bench where the fleece is carded: a heap of washed fleece, the lower card on the
    bench with a tuft on its teeth, the upper card drawn over it (group 2); a basket of carded rolls."""
    x0, y0 = BENCH
    b.prop("carding bench", t(x0), t(y0), 0, t(x0 + 1.1), t(y0 + 0.35), t(0.5))
    for x in (x0 + 0.08, x0 + 1.02):
        b.box(t(x - 0.03), t(y0 + 0.04), 0, t(0.06), t(0.27), t(0.42), "wood", stage=0.6, tint=0.45)
    b.box(t(x0), t(y0), t(0.42), t(1.1), t(0.35), t(0.06), "wood", stage=0.62, tint=0.55)  # its board
    b.lathe(t(x0 + 0.25), t(y0 + 0.17), t(0.48), [(t(0.16), 0), (t(0.13), t(0.06)), (t(0.06), t(0.1)), (t(0.0), t(0.11))],
            "wool", sides=12 if b.detail else 6, stage=0.95, tint=0.85, shape=lambda a: 1.0 + 0.12 * math.sin(5 * a))
    cx, cy = x0 + 0.7, y0 + 0.17  # the lower card, its teeth up, a tuft on them
    b.box(t(cx - 0.12), t(cy - 0.07), t(0.48), t(0.24), t(0.14), t(0.02), "wood", stage=0.9, tint=0.4)
    b.box(t(cx + 0.12), t(cy - 0.015), t(0.48), t(0.12), t(0.03), t(0.02), "wood", stage=0.9, tint=0.4)  # its handle
    b.lathe(t(cx), t(cy), t(0.5), [(t(0.1), 0), (t(0.08), t(0.02)), (t(0.0), t(0.03))], "wool", sides=10, stage=0.95,
            tint=0.9, shape=lambda a: 1.0 + 0.3 * abs(math.cos(a)))
    b.loop = 2 if b.detail else None
    b.box(t(cx - 0.12), t(cy - 0.07), t(0.535), t(0.24), t(0.14), t(0.02), "wood", stage=0.9, tint=0.5)  # the upper card
    b.box(t(cx - 0.24), t(cy - 0.015), t(0.535), t(0.12), t(0.03), t(0.02), "wood", stage=0.9, tint=0.5)
    b.loop = None
    with b.making("reed"):
        b.prop("rolls basket", t(x0 + 0.0), t(y0 + 0.45), 0, t(x0 + 0.3), t(y0 + 0.75), t(0.3))
        b.lathe(t(x0 + 0.15), t(y0 + 0.6), 0, [(t(0.11), 0), (t(0.14), t(0.2)), (t(0.15), t(0.22)), (t(0.13), t(0.22)), (t(0.11), t(0.05))],
                "thatch", sides=14 if b.detail else 6, stage=0.95, tint=0.45)
    for k in range(5 if b.detail else 0):  # the carded rolls, soft and long
        a = k * 1.2
        K.blob(b, (x0 + 0.15 + 0.06 * math.cos(a), y0 + 0.6 + 0.06 * math.sin(a), 0.24), (math.cos(a), math.sin(a), 0.0),
               (0, 0, 1), (-math.sin(a), math.cos(a), 0.0),
               lambda a_, e, f: 1.0 / math.sqrt((a_ / 0.07) ** 2 + (e / 0.025) ** 2 + (f / 0.025) ** 2), "wool", rings=4,
               segs=6, tint=0.9)


def stock(b, rng):
    """West of the path: a bale of fleece for each load waiting for the cart (up to 5: slot 0 loads 1-4, slot 1 the
    fifth; data/production.json storage_loads)."""
    code = __import__("bo_goods").code("fleece")
    spots = ((0.2, 2.35, 0.0), (0.6, 2.35, 0.0), (0.2, 2.75, 0.0), (0.6, 2.75, 0.0), (0.4, 2.55, 0.3))  # the fifth
    # on the four (a bale 0.3 m high)
    for k, (cx, cy, z) in enumerate(spots):
        b.store = (0, code, k + 1) if k < 4 else (1, code, 1)
        D.wool_bale(b, cx, cy, scale=0.75, rng=rng, name="fleece bale %d" % k, z=z)
    b.store = None


def story(b, rng, name):
    """The south-east corner (x 3.0-3.9, y 3.05-3.9): "dyes" two vats of dye and skeins drying on a pole; "loom" a
    warp-weighted loom with cloth begun; "athena" a small altar of the goddess with her owl."""
    if name == "dyes":
        for k, (cx, cy, dye) in enumerate(((3.2, 3.3, "wine"), (3.6, 3.3, "water"))):
            b.solid("dye vat %d" % k, t(cx - 0.17), t(cy - 0.17), 0, t(cx + 0.17), t(cy + 0.17), t(0.36))
            with b.making("wine" if dye == "wine" else "water"):
                b.lathe(t(cx), t(cy), 0, [(t(0.17), 0), (t(0.17), t(0.36)), (t(0.14), t(0.36)), (t(0.14), t(0.3))], "roof_tile",
                        sides=16 if b.detail else 6, stage=0.4, tint=0.4 + 0.1 * k, top=dye)
        S.skeins(b, (3.08, 3.72, 0.96), (3.82, 3.72, 0.96), rng, name="skeins")
        for x in (3.05, 3.85):
            b.prop("skein post %.2f" % x, t(x - 0.025), t(3.695), 0, t(x + 0.025), t(3.745), t(0.96))
            b.log((t(x), t(3.72), 0), (t(x), t(3.72), t(0.96)), t(0.022), sides=6, stage=0.6, tint=0.45)
    elif name == "loom":
        D.loom(b, 2.85, 3.5, along_x=True, rng=rng, name="loom")
    else:  # athena
        GR._altar(b, 3.15, 3.2)
        b.prop("owl", t(3.23), t(3.3), t(0.78), t(3.57), t(3.5), t(1.15))
        GR.owl(b, 3.4, 3.4, 0.78)


STORIES = {"dyes": "farbiarnia: dwie kadzie barwnika, motki farbowanej wełny schnące na drągu",
           "loom": "krosno: krosno pionowe z ciężarkami i zaczętą tkaniną",
           "athena": "ołtarzyk Ateny: ołtarz z brązową sową, opiekunką przędzalnictwa"}


def build(b, rng, story_name, room):
    store(b, rng, room)
    pen(b, rng)
    bench(b, rng)
    stock(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 16)
    b.scaffold(height=t(3.0))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    sx, sy, sz = TIED[0] - 0.05, TIED[1] + 0.335, 0.6
    hinge = Vector((t(sx - 0.1), -t(sy), t(sz)))
    cx = BENCH[0] + 0.7

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        snip = 0.12 * max(0.0, math.sin(4 * math.pi * tt))  # the blade closes twice a loop
        shears = Matrix.Translation(hinge) @ Matrix.Rotation(-snip, 4, "Y") @ Matrix.Translation(-hinge)
        draw = Matrix.Translation((t(0.08 * math.sin(2 * math.pi * tt)), 0.0, 0.0))  # the card drawn to and fro
        return {1: shears, 2: draw}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("shears", "tied sheep", "carding bench")
