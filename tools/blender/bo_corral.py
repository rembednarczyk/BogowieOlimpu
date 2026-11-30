"""The corral and its cattle (the expansion's P:7, P:22; docs/STYL-BUDOWLI.md ch. 34).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the corral 4x4 by a
road, 25 workers; cattle (up to 8: seven cows and a bull) placed on meadow after it; a head gives two loads of meat
at a year old and a calf is born in its place; the first head of a corral (the lowest id) is its bull, never
slaughtered, and bulls keep the wolves off (husbandry.cpp, wolves.cpp); the corral holds up to 5 loads, its cart
takes them to a granary; Hera sanctifies it. Pattern (S-008, eZeus buildings/ecorral.cpp, characters/ecattle.cpp;
analysis only): the corral one image of a pen with a shed, the meat waiting by count; cattle grazing, the bull among
them. The ancient byre (common knowledge; the vases and the Homeric herds): small humped-less cattle, about 1.1-1.2 m
at the withers, kept in a byre of mudbrick under thatch with a yard of rails, fed hay from a manger, watered at a
stone trough; the hide tanned, the meat hung in the shade.

The corral (8 x 8 m): a byre of mudbrick under thatch at the back (farming, ch. 2), a wide door to the road; east
of it a yard of post-and-rail fencing with a cow at a hay manger (its neck and head in groups 1 and 3, its tail
swishing in group 2), a stone water trough; in front of the yard a haystack round a pole; west of the path a
lean-to on posts in the shade of which haunches of beef hang from a beam, one a load (up to 5: slot 0 loads 1-4,
slot 1 the fifth; boot.gd crate_slots("meat")); the story in the south-east corner.
Cattle (one tile of meadow, 2 x 2 m): a cow in one of three coats (cattle_brown, cattle_black, cattle_fawn) or the
bull (black, heavier, a crest over the withers); grazing: the neck down (group 1), the head turning up at the poll so
the muzzle meets the grass (group 3), the tail swishing (group 2); no state.
"""
import math
import random

import bo_detail as D
import bo_growers as GR
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

ROOM = (0.4, 0.4, 3.4, 2.4)  # the byre's walls (m)
WALL_Z, WALL_H = 0.3, 2.1
DOOR = (1.2, 1.4, 1.9)  # from its front's west end: x 1.6-3.0 m, wide for the cattle
YARD = (4.5, 0.4, 7.8, 5.0)  # the yard inside its rails (m)
COW = (5.75, 2.2)  # the cow in the yard: its body's centre, heading east to the manger
MANGER = (7.15, 7.68, 1.55, 2.85)  # x0, x1, y0, y1
SHADE = (0.3, 1.5, 4.9, 6.3)  # the meat's lean-to: x0, x1, y0, y1
STACK = (3.9, 6.0)  # the haystack's pole
PERIOD = 4.0
COATS = {"brown": "cattle_brown", "black": "cattle_black", "fawn": "cattle_fawn"}

# A head's proportions (m, s = 1): the body's centre height, half length, half height (above, below), half width;
# the neck's root (along, up from the body's centre), the poll (along, up); the face's length and its tilt down.
COW_SHAPE = dict(bz=0.8, L=0.62, Hu=0.27, Hd=0.31, W=0.3, root=(0.5, -0.02), poll=(1.0, 0.16), face=0.48, tilt=1.0,
                 legs=(0.44, 0.19), horn=0.18)
BULL_SHAPE = dict(bz=0.84, L=0.66, Hu=0.3, Hd=0.33, W=0.35, root=(0.52, 0.0), poll=(0.98, 0.1), face=0.46, tilt=1.0,
                  legs=(0.46, 0.22), horn=0.13)


def _unit(v):
    n = math.sqrt(sum(c * c for c in v))
    return tuple(c / n for c in v)


def limb(b, pts, radii, part, tint=0.5, fine=True):
    """A smooth limb through `pts` (m, plot), its radius at each point `radii` (m): one tube, three rings a span so
    it bends round the joints and tapers between them, shaded smooth (legs, horns); its ends closed."""
    dense, rr = [], []
    n = 3 if fine else 1
    for i in range(len(pts) - 1):
        for k in range(n):
            f = k / n
            dense.append(tuple(pts[i][c] + (pts[i + 1][c] - pts[i][c]) * f for c in range(3)))
            rr.append(radii[i] + (radii[i + 1] - radii[i]) * f)
    dense.append(pts[-1])
    rr.append(radii[-1])
    faces = b.tube_path([tuple(t(c) for c in p) for p in dense], lambda f: t(rr[min(int(round(f * (len(rr) - 1))),
                                                                                    len(rr) - 1)]),
                        part, sides=9 if fine else 4, stage=0.9, tint=tint)
    if fine:
        b.smooth.update(faces[:-2])


def shape_of(kind):
    return BULL_SHAPE if kind == "bull" else COW_SHAPE


def neck_pivot(x, y, z=0.0, s=1.0, kind="cow"):
    """The neck's root of a head heading +x (m): the neck turns about it as it grazes."""
    sh = shape_of(kind)
    return x + sh["root"][0] * s, y, z + (sh["bz"] + sh["root"][1]) * s


def poll_point(x, y, z=0.0, s=1.0, kind="cow"):
    """The poll (the top of the head, where the head turns on the neck) of a head heading +x (m)."""
    sh = shape_of(kind)
    return x + sh["poll"][0] * s, y, z + (sh["bz"] + sh["poll"][1]) * s


@makes("hide", "horn", "dark_flesh")
def cattle(b, x, y, z=0.0, ang=0.0, s=1.0, coat="cattle_brown", kind="cow", neck_group=None, head_group=None,
           tail_group=None):
    """A head of cattle standing (m; z its hooves, ang its heading from +x, (x, y) its body's centre): `kind` "cow"
    (an udder, horns curving out and up), "bull" (heavier, a crest of muscle over the withers, a short thick neck,
    short thick horns, no udder) or "calf" (s about 0.55, no horns); a deep barrel of short hair in `coat`, legs of
    the same hair, the hind ones bent at the hock, on split dark hooves; a dewlap under the neck; a long head with a
    broad dark muzzle, ears out to the sides below the horns, dark eyes; a long tail to the hock ending in a switch.
    The neck in `neck_group`, the head (with its ears and horns) in `head_group`, the tail in `tail_group`."""
    sh = shape_of(kind)
    ca, sa = math.cos(ang), math.sin(ang)
    fwd, up, side = (ca, sa, 0.0), (0.0, 0.0, 1.0), (-sa, ca, 0.0)

    def at(u, v, h):  # along the head of cattle, across it, height: to the plot (m)
        return (x + (u * ca - v * sa) * s, y + (u * sa + v * ca) * s, z + h * s)
    bz, L, Hu, Hd, W = sh["bz"], sh["L"], sh["Hu"], sh["Hd"], sh["W"]
    rings, segs = (20, 30) if b.detail else (5, 7)

    def body(a, e, f):  # a deep barrel, the chest a little deeper and wider than the rump, the back straight
        chest = 0.5 + 0.5 * a
        deep = Hu if e > 0 else Hd * (0.92 + 0.12 * chest)
        wide = W * (0.92 + 0.1 * chest)
        n = 2.5
        return s / ((abs(a) / L) ** n + (abs(e) / deep) ** n + (abs(f) / wide) ** n) ** (1.0 / n)
    K.blob(b, at(0.0, 0.0, bz), fwd, up, side, body, coat, rings=rings, segs=segs, tint=0.5)
    if kind == "bull":  # the crest of muscle over the withers and the shoulders
        K.blob(b, at(0.3, 0.0, bz + 0.13), fwd, up, side,
               lambda a, e, f: s / math.sqrt((a / 0.34) ** 2 + (e / 0.15) ** 2 + (f / 0.25) ** 2), coat,
               rings=10 if b.detail else 4, segs=14 if b.detail else 6, tint=0.45)
    if kind == "cow":  # the udder between the hind legs, four teats
        K.blob(b, at(-0.3, 0.0, bz - Hd + 0.02), fwd, up, side,
               lambda a, e, f: s / math.sqrt((a / 0.13) ** 2 + (e / 0.1) ** 2 + (f / 0.11) ** 2), "hide",
               rings=8 if b.detail else 3, segs=10 if b.detail else 4, tint=0.9)
        if b.detail:
            for du in (-0.35, -0.24):
                for dv in (-0.05, 0.05):
                    p0, p1 = at(du, dv, bz - Hd - 0.04), at(du, dv, bz - Hd - 0.1)
                    b.tube_path([tuple(t(c) for c in p0), tuple(t(c) for c in p1)], t(0.012 * s), "hide", sides=5,
                                stage=0.9, tint=0.9)
    # The legs: the forelegs straight with a knee, the hind ones bent back at the hock; thick to the knee, then the
    # slim cannon to the fetlock and the split hoof.
    fl, dv0 = sh["legs"]
    lr = 0.04 * s * (1.15 if kind == "bull" else 1.0)
    for du, dv, hind in ((fl, dv0, False), (fl, -dv0, False), (-fl, dv0, True), (-fl, -dv0, True)):
        if hind:
            path = [(du + 0.06, bz - 0.12), (du - 0.06, 0.5), (du - 0.1, 0.44), (du - 0.04, 0.12), (du - 0.02, 0.06)]
        else:
            path = [(du, bz - 0.12), (du + 0.02, 0.4), (du, 0.35), (du + 0.02, 0.12), (du + 0.03, 0.06)]
        pts = [at(u, dv, h) for u, h in path]
        limb(b, pts, [lr * 2.1, lr * 1.3, lr * 1.2, lr * 0.95, lr * 1.0], coat, tint=0.45, fine=b.detail)  # the
        # forearm or the gaskin thick, the knee or the hock, the slim cannon, the fetlock
        hu = path[-1][0] + 0.01
        for k in ((-1, 1) if b.detail else (0,)):  # the hoof, split in two claws
            hx, hy, _ = at(hu, dv + 0.022 * k, 0.0)
            r0 = (0.03 if k else 0.05) * s
            b.lathe(t(hx), t(hy), t(z), [(t(r0), 0), (t(r0 * 0.9), t(0.05 * s)), (t(0.0), t(0.065 * s))], "horn",
                    sides=7, stage=0.9, tint=0.2)
    # The tail: from the top of the rump down past the hocks, a dark switch at its end (tail_group: it swishes).
    b.loop = tail_group if b.detail else None
    root = at(-L + 0.02, 0.0, bz + Hu * 0.75)
    tl = [root, at(-L - 0.06, 0.0, bz + Hu * 0.6), at(-L - 0.08, 0.0, bz - 0.05), at(-L - 0.07, 0.0, 0.42)]
    b.tube_path([tuple(t(c) for c in p) for p in tl], t(0.018 * s), coat, sides=6 if b.detail else 4, stage=0.9,
                tint=0.4)
    sw = at(-L - 0.07, 0.0, 0.33)
    K.blob(b, sw, (0.0, 0.0, 1.0), fwd, side,
           lambda a, e, f: s / math.sqrt((a / 0.1) ** 2 + (e / 0.035) ** 2 + (f / 0.035) ** 2), coat,
           rings=5 if b.detail else 3, segs=7 if b.detail else 4, tint=0.15)
    # The neck, from the chest up and forward to the poll; a dewlap hanging under it (neck_group).
    b.loop = neck_group if b.detail else None
    nr = at(sh["root"][0] - 0.12, 0.0, bz + sh["root"][1] + 0.02)
    pl = at(sh["poll"][0] - 0.08, 0.0, bz + sh["poll"][1] - 0.04)
    nax = _unit(tuple(pl[k] - nr[k] for k in range(3)))
    nup = _unit((-nax[0] * nax[2], -nax[1] * nax[2], nax[0] ** 2 + nax[1] ** 2))
    dn = math.sqrt(sum((pl[k] - nr[k]) ** 2 for k in range(3)))
    thick = (0.24, 0.2) if kind == "bull" else (0.19, 0.15)
    K.blob(b, tuple((nr[k] + pl[k]) / 2 for k in range(3)), nax, nup, side,
           lambda a, e, f: 1.0 / math.sqrt((a / (dn * 0.68)) ** 2 + (e / (thick[0] * s)) ** 2 + (f / (thick[1] * s)) ** 2),
           coat, rings=10 if b.detail else 4, segs=14 if b.detail else 6, tint=0.5)
    if b.detail and kind != "calf":  # the dewlap: a fold of skin from the throat to the brisket
        dw = at(sh["root"][0] + 0.12, 0.0, bz - 0.12)
        K.blob(b, dw, nax, nup, side,
               lambda a, e, f: s / math.sqrt((a / 0.22) ** 2 + (e / 0.13) ** 2 + (f / 0.05) ** 2), coat,
               rings=7, segs=10, tint=0.45)
    # The head: from the poll down and forward, long, broad at the forehead, a broad dark muzzle (head_group).
    b.loop = head_group if b.detail else None
    tilt = sh["tilt"]
    fu, fz = math.cos(tilt), -math.sin(tilt)
    hax = (ca * fu, sa * fu, fz)
    hup = (-ca * fz, -sa * fz, fu)
    poll = at(sh["poll"][0], 0.0, bz + sh["poll"][1])
    F = sh["face"]
    hc = tuple(poll[k] + hax[k] * F * 0.5 * s for k in range(3))

    def face(a, e, f):  # long, the forehead broad and flat, narrowing a little to a broad muzzle
        taper = 1.0 - 0.2 * max(a, 0.0)
        return s / math.sqrt((a / (F * 0.5)) ** 2 + (e / (0.105 * taper)) ** 2 + (f / (0.11 * taper)) ** 2)
    K.blob(b, hc, hax, hup, side, face, coat, rings=12 if b.detail else 4, segs=14 if b.detail else 6, tint=0.5)

    def on_face(along, upv, across):  # a point in the face's frame (m from its centre)
        return tuple(hc[k] + (hax[k] * along + hup[k] * upv + side[k] * across) * s for k in range(3))
    if b.detail:
        K.blob(b, on_face(F * 0.47, -0.01, 0.0), hax, hup, side,
               lambda a, e, f: s / math.sqrt((a / 0.05) ** 2 + (e / 0.075) ** 2 + (f / 0.095) ** 2), "dark_flesh",
               rings=5, segs=10, tint=0.35)  # the muzzle, dark and broad
        for k in (-1, 1):
            K.blob(b, on_face(-F * 0.12, 0.06, k * 0.1), hax, hup, side,
                   lambda a, e, f: 0.02 * s, "dark_flesh", rings=4, segs=6, tint=0.1)  # an eye
            ex = on_face(-F * 0.28, 0.03, k * 0.085)
            ed = _unit((side[0] * k - ca * 0.1, side[1] * k - sa * 0.1, -0.2))  # held out sideways
            ec = tuple(ex[j] + ed[j] * 0.09 * s for j in range(3))
            K.blob(b, ec, ed, (0.0, 0.0, 1.0), (-ed[1], ed[0], 0.0),
                   lambda a, e, f: s / math.sqrt((a / 0.11) ** 2 + (e / 0.022) ** 2 + (f / 0.05) ** 2), coat,
                   rings=5, segs=8, tint=0.4)  # an ear
    if kind == "calf":
        b.loop = None
        return
    H = sh["horn"]
    for k in (-1, 1):  # a horn from the poll: out to the side, then up and a little forward (a bull's short, thick)
        if kind == "bull":
            ctrl = [(-0.03, 0.0, 0.07), (-0.03, 0.02, 0.07 + H * 0.6), (0.0, 0.07, 0.07 + H * 0.95),
                    (0.04, 0.11, 0.07 + H)]
        else:
            ctrl = [(-0.03, 0.0, 0.07), (-0.02, 0.03, 0.07 + H * 0.5), (0.01, 0.1, 0.07 + H * 0.85),
                    (0.05, 0.17, 0.07 + H * 0.95)]
        pts = []
        for du, dz, dvs in ctrl:
            pts.append((poll[0] + (du * ca - k * dvs * sa) * s, poll[1] + (du * sa + k * dvs * ca) * s, poll[2] + dz * s))
        base_r = (0.045 if kind == "bull" else 0.032) * s
        if b.detail:
            limb(b, pts, [base_r, base_r * 0.8, base_r * 0.5, base_r * 0.15], "horn", tint=0.65)
        else:
            limb(b, [pts[0], pts[-1]], [base_r, base_r * 0.4], "horn", tint=0.65, fine=False)
    b.loop = None


def graze_matrices(x, y, z, s, kind, down):
    """The neck's and the head's matrices (Blender: y = -plot y) of a head of cattle heading +x grazing `down`
    (0 standing, 1 the muzzle at the grass): the neck turns down about its root, the head turns back up at the poll
    so the face hangs to the ground."""
    from mathutils import Matrix, Vector
    px, py, pz = neck_pivot(x, y, z, s, kind)
    root = Vector((t(px), -t(py), t(pz)))
    qx, qy, qz = poll_point(x, y, z, s, kind)
    poll = Vector((t(qx), -t(qy), t(qz)))
    neck = Matrix.Translation(root) @ Matrix.Rotation(-0.95 * down, 4, "Y") @ Matrix.Translation(-root)
    p2 = neck @ poll
    head = Matrix.Translation(p2) @ Matrix.Rotation(0.5 * down, 4, "Y") @ Matrix.Translation(-p2) @ neck
    return neck, head


def tail_matrix(x, y, z, s, kind, swing):
    from mathutils import Matrix, Vector
    sh = shape_of(kind)
    r = Vector((t(x + (-sh["L"] + 0.02) * s), -t(y), t(z + (sh["bz"] + sh["Hu"] * 0.75) * s)))
    return Matrix.Translation(r) @ Matrix.Rotation(swing, 4, "Z") @ Matrix.Rotation(0.12 * abs(swing), 4, "Y") @ \
        Matrix.Translation(-r)


def cattle_model(b, rng, coat="brown"):
    """One head of cattle on its tile of meadow (2 x 2 m): a cow in its coat, or the bull (coat "bull"); grazing
    (groups 1 and 3: the neck down, the head turned up at the poll, a bite, up again; 4 s), its tail swishing
    (group 2)."""
    kind = "bull" if coat == "bull" else "cow"
    x, y = 0.74, 1.0
    b.prop("cattle", t(0.06), t(y - 0.38), 0, t(1.98), t(y + 0.38), t(1.4))
    cattle(b, x, y, coat=COATS.get(coat, "cattle_black"), kind=kind, neck_group=1, tail_group=2, head_group=3)
    D.grass(b, rng, 14)
    if not b.detail:
        return

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        down = (0.5 - 0.5 * math.cos(2 * math.pi * tt)) + 0.04 * math.sin(10 * math.pi * tt) * (tt > 0.35) * (tt < 0.65)
        neck, head = graze_matrices(x, y, 0.0, 1.0, kind, down)
        return {1: neck, 2: tail_matrix(x, y, 0.0, 1.0, kind, 0.3 * math.sin(4 * math.pi * tt)), 3: head}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("cattle",)


def byre(b, rng, wall):
    x, y, w, d = ROOM
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.4, doors=[("s", DOOR[0], DOOR[1], DOOR[2])],
         windows=[("w", "mid", 0.4, 1.2, 0.35)])
    D.thatch_roof(b, x, y, w, d, WALL_Z + WALL_H, 1.1 * D.ROOF_STEEP, rng, hip=0.4, overhang=0.35)
    dx = x + DOOR[0]  # stepping stones from the door to the road (south)
    b.solid("path", t(dx - 0.05), t(y + d + 0.05), 0, t(dx + DOOR[1] + 0.05), t(7.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.12
    while yy < 7.75:
        for cx in (dx + g.uniform(0.04, 0.14), dx + 0.72 + g.uniform(0.0, 0.1)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.5, 0.58)), t(0.4), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.5


def rails(b, runs, g, h=1.25, name="rails"):
    """Post-and-rail fencing: posts every 1.1 m, two split rails between them (the far view the same, coarser)."""
    for k, ((ax, ay), (bx, by)) in enumerate(runs):
        L = math.hypot(bx - ax, by - ay)
        n = max(2, int(L / 1.1) + 1)
        lo_x, hi_x, lo_y, hi_y = min(ax, bx) - 0.06, max(ax, bx) + 0.06, min(ay, by) - 0.06, max(ay, by) + 0.06
        if ax == bx:
            lo_y, hi_y = lo_y + 0.12, hi_y - 0.12
        b.prop("%s %d" % (name, k), t(lo_x), t(lo_y), 0, t(hi_x), t(hi_y), t(h + 0.05))
        for i in range(n):
            f = i / (n - 1)
            sx, sy = ax + (bx - ax) * f, ay + (by - ay) * f
            b.log((t(sx), t(sy), 0), (t(sx), t(sy), t(h + 0.03)), t(0.055), sides=7 if b.detail else 4, stage=0.5,
                  tint=g.uniform(0.35, 0.55))
        for zz in (0.55, 1.05):
            b.log((t(ax), t(ay), t(zz)), (t(bx), t(by), t(zz + g.uniform(-0.03, 0.03))), t(0.04),
                  sides=6 if b.detail else 4, stage=0.55, tint=g.uniform(0.4, 0.6))


@makes("straw", "water")
def yard(b, rng):
    """East of the byre: a yard of post-and-rail fencing, a gate gap to the front; inside a cow at a hay manger on
    the east rails (groups 1 and 3: it eats; group 2: its tail swishes) and a stone trough of water."""
    x0, y0, x1, y1 = YARD
    g = random.Random(b.name.replace("_lod1", "") + " yard")
    rails(b, [((x0, y0), (x1, y0)), ((x1, y0), (x1, y1)), ((x0, y0), (x0, y1)), ((x0, y1), (x0 + 1.3, y1)),
              ((x0 + 2.4, y1), (x1, y1))], g)
    mx0, mx1, my0, my1 = MANGER  # the manger: a slatted rack over a box on four legs, hay in it
    b.prop("manger", t(mx0), t(my0), 0, t(mx1), t(my1), t(1.15))
    for xx in (mx0 + 0.05, mx1 - 0.05):
        for yy in (my0 + 0.05, my1 - 0.05):
            b.log((t(xx), t(yy), 0), (t(xx), t(yy), t(1.1)), t(0.035), sides=6, stage=0.5, tint=0.42)
    b.box(t(mx0), t(my0), t(0.45), t(mx1 - mx0), t(my1 - my0), t(0.22), "wood", stage=0.52, tint=0.5)
    with b.making("straw"):
        b.box(t(mx0 + 0.04), t(my0 + 0.04), t(0.67), t(mx1 - mx0 - 0.08), t(my1 - my0 - 0.08), t(0.12), "hay",
              stage=0.95, tint=0.55)
    for k in range(9 if b.detail else 0):  # the rack's slats, leaning out over the box
        yy = my0 + 0.1 + k * (my1 - my0 - 0.2) / 8
        b.log((t(mx0 + 0.1), t(yy), t(0.68)), (t(mx0 - 0.02), t(yy), t(1.08)), t(0.014), sides=4, stage=0.55, tint=0.45)
    if b.detail:
        b.log((t(mx0 - 0.02), t(my0 + 0.05), t(1.08)), (t(mx0 - 0.02), t(my1 - 0.05), t(1.08)), t(0.025), sides=5,
              stage=0.55, tint=0.45)
    # The stone trough by the south rails, water in it.
    tx0, tx1, ty0, ty1 = 5.3, 6.7, 4.35, 4.8
    b.prop("water trough", t(tx0), t(ty0), 0, t(tx1), t(ty1), t(0.5))
    b.cbox(t(tx0), t(ty0), 0, t(tx1 - tx0), t(ty1 - ty0), t(0.48), t(0.03), "stone", stage=0.5, tint=0.5)
    with b.making("water"):
        b.box(t(tx0 + 0.07), t(ty0 + 0.07), t(0.42), t(tx1 - tx0 - 0.14), t(ty1 - ty0 - 0.14), t(0.065), "water",
              stage=0.95, tint=0.5)
    cx, cy = COW
    b.prop("yard cow", t(cx - 0.8), t(cy - 0.38), 0, t(cx + 1.38), t(cy + 0.38), t(1.4))
    cattle(b, cx, cy, coat="cattle_brown", kind="cow", neck_group=1, tail_group=2, head_group=3)


@makes("straw")
def haystack(b, rng):
    """In front of the yard, east of the path: a haystack built round a pole, a cone on a broad base, its top bound."""
    sx, sy = STACK
    b.prop("haystack", t(sx - 0.85), t(sy - 0.85), 0, t(sx + 0.85), t(sy + 0.85), t(2.6))
    with b.making("straw"):
        b.lathe(t(sx), t(sy), 0, [(t(0.7), 0), (t(0.82), t(0.5)), (t(0.75), t(1.2)), (t(0.5), t(1.8)), (t(0.18), t(2.15)),
                                  (t(0.0), t(2.25))], "hay", sides=18 if b.detail else 6, stage=0.9, tint=0.55,
                shape=(lambda a: 1.0 + 0.04 * math.sin(7 * a)) if b.detail else None, smooth=1 if b.detail else 0)
    b.log((t(sx), t(sy), t(2.1)), (t(sx), t(sy), t(2.55)), t(0.04), sides=6, stage=0.92, tint=0.4)  # the pole's top
    if b.detail:
        b.lathe(t(sx), t(sy), t(2.12), [(t(0.12), 0), (t(0.12), t(0.05)), (t(0.0), t(0.05))], "rope", sides=10,
                stage=0.93, tint=0.5)


@makes("food")
def shade(b, rng):
    """West of the path: a tiled lean-to on four posts, a beam under it, the haunches of beef hanging from
    it in the shade, one a load waiting for the cart (up to 5: slot 0 loads 1-4, slot 1 the fifth;
    data/production.json storage_loads)."""
    x0, x1, y0, y1 = SHADE
    for xx in (x0 + 0.08, x1 - 0.08):
        for yy, hh in ((y0 + 0.08, 1.9), (y1 - 0.08, 2.3)):
            b.prop("shade post %.1f %.1f" % (xx, yy), t(xx - 0.06), t(yy - 0.06), 0, t(xx + 0.06), t(yy + 0.06), t(hh))
            b.log((t(xx), t(yy), 0), (t(xx), t(yy), t(hh)), t(0.05), sides=7 if b.detail else 4, stage=0.5, tint=0.4)
    D.shed_roof(b, x0, y0, x1 - x0, y1 - y0, 1.9, 2.3, rng, falls="n", overhang=0.15, gable="wood", tiles="roof_tile")  # high to
    # the front: the meat under it in sight of the camera
    bm = y1 - 0.08  # the beam between the two front posts, pegged into them
    b.prop("meat beam", t(x0 + 0.14), t(bm - 0.05), t(1.55), t(x1 - 0.14), t(bm + 0.05), t(1.65))
    b.log((t(x0 + 0.08), t(bm), t(1.6)), (t(x1 - 0.08), t(bm), t(1.6)), t(0.045), sides=7 if b.detail else 4,
          stage=0.6, tint=0.45)
    code = __import__("bo_goods").code("meat")
    for k in range(5):
        hx = x0 + 0.27 + k * (x1 - x0 - 0.54) / 4
        b.store = (0, code, k + 1) if k < 4 else (1, code, 1)
        b.prop("haunch %d" % k, t(hx - 0.08), t(bm - 0.08), t(0.85), t(hx + 0.08), t(bm + 0.08), t(1.55))
        b.tube_path([(t(hx), t(bm), t(1.555)), (t(hx), t(bm), t(1.4))], t(0.008), "rope", sides=4, stage=0.95)
        b.lathe(t(hx), t(bm), t(0.88), [(t(0.0), 0), (t(0.065), t(0.07)), (t(0.076), t(0.22)), (t(0.05), t(0.38)),
                                         (t(0.025), t(0.5)), (t(0.017), t(0.53))], "meat", sides=12 if b.detail else 6,
                stage=0.95, tint=0.4 + 0.08 * (k % 3))
    b.store = None


@makes("hide", "food", "plant")
def story(b, rng, name):
    """The south-east corner (x 5.5-7.9, y 5.6-7.9): "hera" an altar of the goddess of the herds' corral with a clay
    cow on it and a bowl of milk and pomegranates; "calf" a cow with her calf by her; "yoke" a plough and a yoke
    laid by for the oxen, a coil of rope."""
    if name == "hera":
        GR._altar(b, 6.3, 6.4)
        b.prop("clay cow", t(6.42), t(6.46), t(0.78), t(6.83), t(6.7), t(1.08))
        cattle_figurine(b, 6.58, 6.58, 0.78)
        b.prop("offering bowl", t(6.27), t(6.45), t(0.78), t(6.41), t(6.59), t(0.85))
        b.lathe(t(6.34), t(6.52), t(0.78), [(t(0.03), 0), (t(0.065), t(0.05)), (t(0.06), t(0.05)), (t(0.028), t(0.01))],
                "roof_tile", sides=12 if b.detail else 6, stage=0.96, tint=0.45)
        with b.making("food"):  # pomegranates, the goddess's fruit, at the altar's foot
            for k, (px, py) in enumerate(((6.38, 6.9), (6.52, 6.9), (6.45, 7.03))):
                b.prop("pomegranate %d" % k, t(px - 0.05), t(py - 0.05), 0, t(px + 0.05), t(py + 0.05), t(0.1))
                b.lathe(t(px), t(py), 0, [(t(0.0), 0), (t(0.045), t(0.03)), (t(0.042), t(0.07)), (t(0.012), t(0.09)),
                                          (t(0.0), t(0.095))], "flower_red", sides=10 if b.detail else 5, stage=0.96,
                        tint=0.4, smooth=1 if b.detail else 0)
    elif name == "calf":
        b.prop("corner cow", t(5.65), t(6.05), 0, t(7.95), t(6.83), t(1.4))
        cattle(b, 6.45, 6.44, coat="cattle_fawn", kind="cow")
        b.prop("calf", t(5.75), t(6.93), 0, t(7.05), t(7.47), t(0.85))
        cattle(b, 6.55, 7.2, ang=math.pi, s=0.55, coat="cattle_fawn", kind="calf")
    else:  # yoke
        # The plough: a curved stock and beam of wood, an iron share; laid on its side on the grass.
        b.prop("plough", t(5.6), t(6.6), 0, t(7.6), t(6.95), t(0.35))
        pts = [(5.7 + 1.8 * f, 6.78, 0.08 + 0.18 * math.sin(math.pi * min(f * 1.4, 1.0))) for f in [i / 8 for i in range(9)]]
        b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in pts], t(0.045), "wood", sides=7 if b.detail else 4,
                    stage=0.6, tint=0.5)
        b.tube_path([(t(5.75), t(6.78), t(0.1)), (t(6.15), t(6.82), t(0.05))], t(0.035), "wood", sides=6, stage=0.6)
        b.lathe(t(5.68), t(6.8), 0, [(t(0.05), 0), (t(0.045), t(0.04)), (t(0.0), t(0.08))], "iron", sides=6, stage=0.65)
        # The yoke: a bar shaped for two necks, laid across two stones.
        b.prop("yoke", t(5.8), t(7.15), 0, t(7.4), t(7.55), t(0.45))
        for xx in (6.0, 7.2):
            b.cbox(t(xx - 0.15), t(7.2), 0, t(0.3), t(0.3), t(0.25), t(0.03), "stone", stage=0.5, tint=0.5)
        ypts = [(5.85 + 1.5 * f, 7.35, 0.33 + 0.07 * math.cos(2 * math.pi * f * 2)) for f in [i / 12 for i in range(13)]]
        b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in ypts], t(0.06), "wood", sides=8 if b.detail else 4,
                    stage=0.62, tint=0.55)
        if b.detail:
            for xx in (6.2, 6.8):  # the bows under it, for the necks
                bow = [(xx + 0.18 * math.cos(math.pi * f), 7.35, 0.33 - 0.2 * math.sin(math.pi * f) * 0.0 - 0.03)
                       for f in [i / 6 for i in range(7)]]
                b.tube_path([(t(px), t(py), t(pz)) for px, py, pz in bow], t(0.015), "wood", sides=5, stage=0.63)
            b.lathe(t(7.62), t(7.7), 0, [(t(0.16), 0), (t(0.17), t(0.03)), (t(0.08), t(0.06)), (t(0.0), t(0.06))],
                    "rope", sides=14, stage=0.65, tint=0.5)
            b.prop("rope coil", t(7.44), t(7.52), 0, t(7.8), t(7.88), t(0.07))


def cattle_figurine(b, x, y, z):
    """A small clay cow on the altar (terracotta, 0.4 m long): its body, four stubby legs, its head and horns."""
    s = 0.22
    K.blob(b, (x, y, z + 0.17), (1, 0, 0), (0, 0, 1), (0, 1, 0),
           lambda a, e, f: 1.0 / math.sqrt((a / 0.14) ** 2 + (e / 0.07) ** 2 + (f / 0.06) ** 2), "orange_clay",
           rings=8 if b.detail else 4, segs=10 if b.detail else 5, tint=0.5)
    for du in (-0.09, 0.09):
        for dv in (-0.035, 0.035):
            b.tube_path([(t(x + du), t(y + dv), t(z + 0.15)), (t(x + du), t(y + dv), t(z))], t(0.018), "orange_clay",
                        sides=5, stage=0.95)
    K.blob(b, (x + 0.17, y, z + 0.2), (1, 0, -0.5), (0.5, 0, 1), (0, 1, 0),
           lambda a, e, f: 1.0 / math.sqrt((a / 0.06) ** 2 + (e / 0.035) ** 2 + (f / 0.035) ** 2), "orange_clay",
           rings=5, segs=7, tint=0.5)
    if b.detail:
        for k in (-1, 1):
            b.tube_path([(t(x + 0.15), t(y + 0.02 * k), t(z + 0.24)), (t(x + 0.15), t(y + 0.06 * k), t(z + 0.27)),
                         (t(x + 0.17), t(y + 0.07 * k), t(z + 0.3))], t(0.008), "orange_clay", sides=4, stage=0.95)
    _ = s


STORIES = {"hera": "ołtarzyk Hery: ołtarz z glinianą krówką i misą, granaty u stóp",
           "calf": "cielę: krowa płowa z cielęciem przy boku",
           "yoke": "jarzmo: radło z żelaznym lemieszem i jarzmo na dwóch kamieniach, zwój liny"}


def build(b, rng, story_name, wall):
    byre(b, rng, wall)
    yard(b, rng)
    haystack(b, rng)
    shade(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 40)
    b.scaffold(height=t(3.6))
    if not b.detail:
        return
    cx, cy = COW

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        down = 0.28 + 0.14 * (0.5 - 0.5 * math.cos(4 * math.pi * tt))  # it pulls hay from the rack twice a loop
        neck, head = graze_matrices(cx, cy, 0.0, 1.0, "cow", down)
        return {1: neck, 2: tail_matrix(cx, cy, 0.0, 1.0, "cow", 0.3 * math.sin(2 * math.pi * tt)), 3: head}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("yard cow", "manger")
