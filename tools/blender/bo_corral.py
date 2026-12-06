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

WALL_Z, WALL_H = 0.3, 2.1
HOUSE = (0.4, 0.4, 3.6, 2.6)  # the herdsman's house's walls (m): x, y, w, d
DOOR = (2.0, 1.0, 1.9)  # from its front's west end: x 2.4-3.4 m
PEN = (4.35, 0.4, 7.65, 4.5)  # the cattle's section: x0, y0, x1, y1 of its walls (owner 2026-11-30: a walled
# section of the building, as in the drawing he sent)
GATE = (6.1, 7.0)  # the gate in the pen's front wall
POSTS = (5.55, 6.45)  # the lean-to's posts, between the places at the manger
STALLS = (5.1, 6.0, 6.9)  # the three places at the manger (x of each cow)
COW_Y = 2.45  # the cows' bodies' centre, heading north to the manger
PEN_SCALE = 0.85
TROUGH = (4.75, 5.85, 3.38, 3.98)
YARD_X1 = 4.1  # the courtyard's east wall
SHADE = (0.55, 2.1, 3.7, 5.05)  # the meat's lean-to: x0, x1, y0, y1
BALES = (0.62, 5.5)
BLOCK = (1.5, 6.95, 0.62)  # the butcher's block (x, y, its top)
PERIOD = 4.0
COATS = {"brown": "cattle_brown", "black": "cattle_black", "fawn": "cattle_fawn"}

# A head's proportions (m, s = 1): the body's centre height, half length, half height (above, below), half width;
# the neck's root (along, up from the body's centre), the poll (along, up); the face's length and its tilt down.
COW_SHAPE = dict(bz=0.92, L=0.78, Hu=0.3, Hd=0.33, W=0.32, root=(0.62, 0.06), poll=(1.16, 0.26), face=0.52, tilt=1.05,
                 legs=(0.56, 0.19), horn=0.16)  # owner 2026-11-30: a body as long as a cow's (1.6 m), not a deer's
BULL_SHAPE = dict(bz=0.96, L=0.84, Hu=0.33, Hd=0.37, W=0.4, root=(0.66, 0.1), poll=(1.14, 0.24), face=0.54, tilt=1.0,
                  legs=(0.58, 0.23), horn=0.17)
MEADOW_SCALE = 0.82  # a head of cattle on its 2 m tile of meadow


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
    with b.animal():  # one animal: it falls whole and dead in a ruin (owner 2026-12-02)
        _cattle(b, x, y, z, ang, s, coat, kind, neck_group, head_group, tail_group)


def _cattle(b, x, y, z, ang, s, coat, kind, neck_group, head_group, tail_group):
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
        n = 3.0  # boxy: a straight back, flat flanks
        return s / ((abs(a) / L) ** n + (abs(e) / deep) ** n + (abs(f) / wide) ** n) ** (1.0 / n)
    K.blob(b, at(0.0, 0.0, bz), fwd, up, side, body, coat, rings=rings, segs=segs, tint=0.5)
    if kind == "bull":  # the crest of muscle over the withers and the shoulders
        K.blob(b, at(0.3, 0.0, bz + 0.13), fwd, up, side,
               lambda a, e, f: s / math.sqrt((a / 0.34) ** 2 + (e / 0.15) ** 2 + (f / 0.25) ** 2), coat,
               rings=10 if b.detail else 4, segs=14 if b.detail else 6, tint=0.45)
    if kind == "cow":  # the udder between the hind legs, four teats
        K.blob(b, at(-0.44, 0.0, bz - Hd + 0.02), fwd, up, side,
               lambda a, e, f: s / math.sqrt((a / 0.13) ** 2 + (e / 0.1) ** 2 + (f / 0.11) ** 2), "hide",
               rings=8 if b.detail else 3, segs=10 if b.detail else 4, tint=0.9)
        if b.detail:
            for du in (-0.5, -0.38):
                for dv in (-0.05, 0.05):
                    p0, p1 = at(du, dv, bz - Hd - 0.04), at(du, dv, bz - Hd - 0.1)
                    b.tube_path([tuple(t(c) for c in p0), tuple(t(c) for c in p1)], t(0.012 * s), "hide", sides=5,
                                stage=0.9, tint=0.9)
    # The legs: the forelegs straight with a knee, the hind ones bent back at the hock; thick to the knee, then the
    # slim cannon to the fetlock and the split hoof.
    fl, dv0 = sh["legs"]
    lr = 0.045 * s * (1.2 if kind == "bull" else 1.0)
    for du, dv, hind in ((fl, dv0, False), (fl, -dv0, False), (-fl, dv0, True), (-fl, -dv0, True)):
        if hind:
            path = [(du + 0.06, bz - 0.05), (du - 0.07, 0.52), (du - 0.1, 0.45), (du - 0.04, 0.12), (du - 0.02, 0.06)]
        else:
            path = [(du, bz - 0.05), (du + 0.02, 0.42), (du, 0.36), (du + 0.02, 0.12), (du + 0.03, 0.06)]
        pts = [at(u, dv, h) for u, h in path]
        limb(b, pts, [lr * 2.8, lr * 1.45, lr * 1.25, lr * 0.95, lr * 1.0], coat, tint=0.45, fine=b.detail)  # the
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
    nr = at(sh["root"][0] - 0.2, 0.0, bz + sh["root"][1] - 0.08)  # deep in the chest: the neck grows out of it
    pl = at(sh["poll"][0] - 0.08, 0.0, bz + sh["poll"][1] - 0.04)
    nax = _unit(tuple(pl[k] - nr[k] for k in range(3)))
    nup = _unit((-nax[0] * nax[2], -nax[1] * nax[2], nax[0] ** 2 + nax[1] ** 2))
    dn = math.sqrt(sum((pl[k] - nr[k]) ** 2 for k in range(3)))
    thick = (0.27, 0.24) if kind == "bull" else (0.19, 0.16)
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
        broad = 1.15 if kind == "bull" else 1.0  # a bull's forehead broad and curly
        return s / math.sqrt((a / (F * 0.5)) ** 2 + (e / (0.12 * taper * broad)) ** 2 + (f / (0.13 * taper * broad)) ** 2)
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
        if kind == "bull":  # out to the side and forward, short and thick
            ctrl = [(-0.03, 0.02, 0.09), (0.0, 0.04, 0.09 + H * 0.7), (0.05, 0.08, 0.09 + H * 0.95),
                    (0.1, 0.12, 0.09 + H * 0.85)]
        else:  # a lyre: out, then up, the tips turned in a little
            ctrl = [(-0.03, 0.02, 0.09), (-0.01, 0.05, 0.09 + H * 0.6), (0.02, 0.05 + H * 0.6, 0.09 + H * 0.9),
                    (0.05, 0.05 + H * 1.05, 0.09 + H * 0.7)]
        pts = []
        for du, dz, dvs in ctrl:
            pts.append((poll[0] + (du * ca - k * dvs * sa) * s, poll[1] + (du * sa + k * dvs * ca) * s, poll[2] + dz * s))
        base_r = (0.05 if kind == "bull" else 0.034) * s
        if b.detail:
            limb(b, pts, [base_r, base_r * 0.8, base_r * 0.5, base_r * 0.15], "horn", tint=0.85)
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
    x, y, S = 0.8, 1.0, MEADOW_SCALE
    b.prop("cattle", t(0.02), t(y - 0.45), 0, t(1.98), t(y + 0.45), t(1.4))
    cattle(b, x, y, s=S, coat=COATS.get(coat, "cattle_black"), kind=kind, neck_group=1, tail_group=2, head_group=3)
    D.grass(b, rng, 14)
    if not b.detail:
        return

    def pose(time):
        tt = (time % PERIOD) / PERIOD
        down = (0.5 - 0.5 * math.cos(2 * math.pi * tt)) + 0.04 * math.sin(10 * math.pi * tt) * (tt > 0.35) * (tt < 0.65)
        neck, head = graze_matrices(x, y, 0.0, S, kind, down)
        return {1: neck, 2: tail_matrix(x, y, 0.0, S, kind, 0.3 * math.sin(4 * math.pi * tt)), 3: head}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("cattle",)


def house(b, rng, wall):
    """The herdsman's house in the north-west: plastered mudbrick under terracotta, the door south to the path."""
    x, y, w, d = HOUSE
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.38, plaster="plaster", doors=[("s", DOOR[0], DOOR[1], DOOR[2])],
         windows=[("w", "mid", 0.4, 1.2, 0.35)])
    D.tiled_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.75 * D.ROOF_STEEP, rng, along_x=True, overhang=0.3,
                 tiles="roof_tile")
    dx = x + DOOR[0]  # stepping stones from the door to the road (south), through the courtyard's gate
    b.solid("path", t(dx - 0.05), t(y + d + 0.05), 0, t(dx + DOOR[1] + 0.05), t(7.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.12
    while yy < 7.75:
        for cx in (dx + g.uniform(0.02, 0.1), dx + 0.5 + g.uniform(0.0, 0.06)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.4, 0.46)), t(0.4), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.5


def low_wall(b, rng, x, y, length, axis, h, thick=0.26, outward=1, name="low wall"):
    """A free-standing mudbrick wall `h` high, plastered on both faces, a stone coping (the pen's and the courtyard's)."""
    w = D.Wall(x, y, length, axis, WALL_Z * 0.0, h, thick, outward=outward)
    D.brick_wall(b, w, rng, part="mudbrick", stage=(0.08, 0.5), plaster="plaster", block=None, both=True)
    if not b.detail:  # the far view: the coping as near (brick_wall lays it only in the close view)
        w.put_c(b, -0.02, -0.04, h, length + 0.04, thick + 0.08, 0.06, 0.015, "stone", stage=0.5)


def wall_pier(b, x, y, thick, h, axis, name, along=0.36):
    """R-022 (no wall ends bare): a plastered pier on a free end of a low wall, `thick` deep, (x, y) the middle of
    its face on the wall's line (the wall's inner face for x walls, its west face for y walls), a stone coping and a
    pot with a herb on top. The pier is `along` m along the wall and 5 cm proud of each face."""
    w, d = (along, thick + 0.1) if axis == "x" else (thick + 0.1, along)
    D.wall_end(b, x - w / 2, y - d / 2, w, d, 0.0, h + 0.25, finial="pot", name=name, part="plaster", stage=0.5, tint=0.55,
               cap="stone")


@makes("straw", "water")
def pen(b, rng):
    """The cattle's section in the north-east: plastered walls, high at the back and at the manger, a gate in the
    south wall; a lean-to of terracotta over the manger on two posts; three places at the manger, a cow in each
    while the herdsman holds one there (slot 2: 1-3 head, gdext `penned`), hay put in its part of the manger with it
    (owner 2026-11-30: the hay by how full the pen is); a stone trough of water."""
    x0, y0, x1, y1 = PEN
    T = 0.3
    low_wall(b, rng, x0, y0, x1 - x0, "x", 2.4, thick=T, name="pen back")  # the back, under the lean-to
    for xx, out in ((x0, 1), (x1, -1)):  # the sides: high under the lean-to, then low
        low_wall(b, rng, xx, y0 + T, 1.0, "y", 1.85, thick=T, outward=out)  # its coping under the lean-to (ch. 3 4a)
        low_wall(b, rng, xx, y0 + T + 1.0, y1 - y0 - 2 * T - 1.0, "y", 1.3, thick=T, outward=out)
    gx0, gx1 = GATE
    low_wall(b, rng, x0, y1, gx0 - 0.06 - x0, "x", 1.3, thick=T, outward=-1)  # the front, the gate in it
    low_wall(b, rng, gx1 + 0.06, y1, x1 - gx1 - 0.06, "x", 1.3, thick=T, outward=-1)
    for k, px in enumerate((gx0 - 0.24, gx1 + 0.24)):  # the gate's piers (R-022), clear of the gate posts
        wall_pier(b, px, y1 - T / 2, T, 1.3, "x", "pen gate pier %d" % k)
    for k, gx in enumerate((gx0 + 0.04, gx1 - 0.04)):  # the gate posts, the gate swung open inwards
        b.prop("gate post %d" % k, t(gx - 0.05), t(y1 - T - 0.12), 0, t(gx + 0.05), t(y1 - T - 0.01), t(1.45))
        b.log((t(gx), t(y1 - T - 0.065), 0), (t(gx), t(y1 - T - 0.065), t(1.4)), t(0.045), sides=7 if b.detail else 4, stage=0.5,
              tint=0.4)
    gl = gx1 - gx0 - 0.12  # the gate: a frame of rails, open against the front wall inside
    b.prop("gate", t(gx0 - gl - 0.02), t(y1 - T - 0.2), t(0.15), t(gx0 - 0.06), t(y1 - T - 0.12), t(1.2))
    for zz in (0.25, 0.7, 1.15):
        b.log((t(gx0 - 0.08), t(y1 - T - 0.16), t(zz)), (t(gx0 - gl), t(y1 - T - 0.16), t(zz)), t(0.03), sides=5,
              stage=0.55, tint=0.45)
    for xx in (gx0 - 0.1, gx0 - gl * 0.5, gx0 - gl + 0.02):
        b.log((t(xx), t(y1 - T - 0.16), t(0.18)), (t(xx), t(y1 - T - 0.16), t(1.18)), t(0.028), sides=5, stage=0.55,
              tint=0.45)
    # The lean-to over the manger, from the back wall down to two posts; under it the pen's packed earth and straw,
    # where the cattle stand (no flags: STYL-BUDOWLI ch. 3 point 5a, the exception).
    b.earth(x0 + T, y0 + T, x1 - T, y1, "zagroda bydła: ubita ziemia ze ściółką pod daszkiem nad żłobem")
    ly = y0 + T + 1.0
    for px in POSTS:
        b.prop("lean-to post %.2f" % px, t(px - 0.06), t(ly - 0.08), 0, t(px + 0.06), t(ly + 0.04), t(1.83))
        b.log((t(px), t(ly - 0.02), 0), (t(px), t(ly - 0.02), t(1.84)), t(0.055), sides=7 if b.detail else 4,
              stage=0.5, tint=0.4)
    b.prop("lean-to beam", t(x0 + T), t(ly - 0.08), t(1.83), t(x1 - T), t(ly + 0.04), t(1.95))
    b.log((t(x0 + T), t(ly - 0.02), t(1.89)), (t(x1 - T), t(ly - 0.02), t(1.89)), t(0.05), sides=7 if b.detail else 4,
          stage=0.55, tint=0.45)
    D.shed_roof(b, x0 + T, y0 + T, x1 - x0 - 2 * T, 1.0, 1.95, 2.4, rng, falls="s", overhang=0.15, gable="plaster",
                tiles="roof_tile")
    # The manger along the back wall: a trough of boards on legs, hay in it at each place.
    mx0, mx1, my0, my1 = x0 + T + 0.05, x1 - T - 0.05, y0 + T + 0.03, y0 + T + 0.45
    b.prop("manger", t(mx0), t(my0), 0, t(mx1), t(my1), t(0.72))
    for xx in (mx0 + 0.06, (mx0 + mx1) / 2, mx1 - 0.06):
        for yy in (my0 + 0.06, my1 - 0.06):
            b.log((t(xx), t(yy), 0), (t(xx), t(yy), t(0.45)), t(0.03), sides=5, stage=0.5, tint=0.4)
    b.box(t(mx0), t(my0), t(0.45), t(mx1 - mx0), t(my1 - my0), t(0.06), "wood", stage=0.52, tint=0.5)
    for yy in (my0, my1 - 0.04):
        b.box(t(mx0), t(yy), t(0.45), t(mx1 - mx0), t(0.04), t(0.25), "wood", stage=0.52, tint=0.45)
    code = __import__("bo_goods").code("meat")
    for k, cx in enumerate(STALLS):
        b.store, b.store_good = (2, code, k + 1), True  # hay at this place while a cow stands at it
        with b.making("straw"):
            b.lathe(t(cx), t((my0 + my1) / 2), t(0.5), [(t(0.3), 0), (t(0.28), t(0.1)), (t(0.16), t(0.2)), (t(0.0), t(0.23))],
                    "hay", sides=12 if b.detail else 5, stage=0.95, tint=0.55,
                    shape=(lambda a: 1.0 + 0.08 * math.sin(5 * a)) if b.detail else None)
            if b.detail:  # wisps hanging over the manger's edge
                for j in range(5):
                    sx = cx - 0.2 + j * 0.1
                    b.tube_path([(t(sx), t(my1 - 0.02), t(0.69)), (t(sx + 0.02), t(my1 + 0.04), t(0.62))], t(0.006),
                                "hay", sides=3, stage=0.95, tint=0.6)
        b.prop("pen cow %d" % k, t(cx - 0.33), t(COW_Y - 1.3), 0, t(cx + 0.33), t(COW_Y + 0.82), t(1.35))
        cattle(b, cx, COW_Y, ang=-math.pi / 2, s=PEN_SCALE, coat=("cattle_brown", "cattle_black", "cattle_fawn")[k],
               kind="cow")
    b.store, b.store_good = None, True
    # The stone trough by the front wall, water in it.
    tx0, tx1, ty0, ty1 = TROUGH
    b.prop("water trough", t(tx0), t(ty0), 0, t(tx1), t(ty1), t(0.5))
    b.cbox(t(tx0), t(ty0), 0, t(tx1 - tx0), t(ty1 - ty0), t(0.48), t(0.03), "stone", stage=0.5, tint=0.5)
    with b.making("water"):
        b.box(t(tx0 + 0.07), t(ty0 + 0.07), t(0.42), t(tx1 - tx0 - 0.14), t(ty1 - ty0 - 0.14), t(0.065), "water",
              stage=0.95, tint=0.5)


def courtyard(b, rng):
    """In front of the house: a low plastered wall round the courtyard, a gap for the path."""
    x0, x1 = 0.3, YARD_X1
    wy = HOUSE[1] + HOUSE[3] + 0.4
    low_wall(b, rng, x0, wy, 7.7 - wy, "y", 0.85)
    px0 = HOUSE[0] + DOOR[0] - 0.12
    px1 = HOUSE[0] + DOOR[0] + DOOR[1] + 0.12
    low_wall(b, rng, x0 + 0.26, 7.7, px0 - x0 - 0.26, "x", 0.85, outward=-1)
    low_wall(b, rng, px1, 7.7, x1 - px1, "x", 0.85, outward=-1)
    low_wall(b, rng, x1 - 0.26, PEN[3] + 0.05, 7.7 - 0.26 - PEN[3] - 0.05, "y", 0.85)
    # R-022: piers with a pot on the wall's free ends: either side of the path, and the north ends of the west and
    # east walls (by the house and by the pen).
    for k, px in enumerate((px0 - 0.18, px1 + 0.18)):
        wall_pier(b, px, 7.7 - 0.13, 0.26, 0.85, "x", "yard gate pier %d" % k)
    wall_pier(b, x0 + 0.13, wy + 0.14, 0.26, 0.85, "y", "yard west pier", along=0.28)  # clear of the lean-to's post
    wall_pier(b, x1 - 0.13, PEN[3] + 0.05 + 0.18, 0.26, 0.85, "y", "yard east pier")


@makes("straw")
def hay_bales(b, rng):
    """Bales of hay stacked against the courtyard's west wall: the herd's fodder."""
    g = random.Random(b.name.replace("_lod1", "") + " bales")
    bx, by = BALES
    b.prop("hay bales", t(bx), t(by), 0, t(bx + 0.62), t(by + 1.32), t(0.86))
    with b.making("straw"):
        for k, (dx, dy, dz) in enumerate(((0.0, 0.0, 0.0), (0.0, 0.66, 0.0), (0.02, 0.33, 0.42))):
            b.cbox(t(bx + dx + 0.01), t(by + dy + 0.01), t(dz), t(0.58), t(0.64), t(0.42), t(0.04), "hay", stage=0.9,
                   tint=g.uniform(0.45, 0.65))
            if b.detail:  # the two cords round each bale
                for f in (0.3, 0.7):
                    yy = by + dy + 0.01 + 0.64 * f
                    b.box(t(bx + dx), t(yy - 0.008), t(dz + 0.42), t(0.6), t(0.016), t(0.006), "rope", stage=0.92)


@makes("food")
def shade(b, rng):
    """In the courtyard, west of the path: a tiled lean-to on four posts, a beam under it, the haunches of beef hanging
    from it in the shade, one a load waiting for the cart (up to 5: slot 0 loads 1-4, slot 1 the fifth;
    data/production.json storage_loads)."""
    x0, x1, y0, y1 = SHADE
    # The floor under the lean-to (owner 2026-12-01: every open roof over work has one): flags the meat hangs over.
    D.workshop_floor(b, x0, y0, x1, y1, rng)
    F = D.FLOOR
    for xx in (x0 + 0.08, x1 - 0.08):
        for yy, hh in ((y0 + 0.08, 1.9), (y1 - 0.08, 2.22)):  # under the slope (2.3 at its edge, bowed lower)
            b.prop("shade post %.1f %.1f" % (xx, yy), t(xx - 0.06), t(yy - 0.06), t(F), t(xx + 0.06), t(yy + 0.06), t(hh))
            b.log((t(xx), t(yy), t(F)), (t(xx), t(yy), t(hh)), t(0.05), sides=7 if b.detail else 4, stage=0.5, tint=0.4)
    D.shed_roof(b, x0, y0, x1 - x0, y1 - y0, 1.9, 2.3, rng, falls="n", overhang=0.12, gable="wood", tiles="roof_tile")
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


@makes("food")
def block(b, rng):
    """The butcher's block in the courtyard, cuts of beef on it, a cleaver (group 1 of the work loop: it rises and
    chops)."""
    kx, ky, kz = BLOCK
    b.prop("chopping block", t(kx - 0.25), t(ky - 0.25), 0, t(kx + 0.6), t(ky + 0.25), t(kz + 0.15))
    b.log((t(kx), t(ky), 0), (t(kx), t(ky), t(kz)), t(0.22), sides=16 if b.detail else 8, stage=0.9, tint=0.5)
    for k in range(2):
        b.cbox(t(kx - 0.16 + k * 0.14), t(ky - 0.12 + k * 0.08), t(kz), t(0.12), t(0.09), t(0.05), t(0.012), "meat",
               stage=0.95, tint=rng.uniform(0.4, 0.6))
    b.loop = 1 if b.detail else None
    hx0, hz = kx + 0.1, kz + 0.06
    b.box(t(kx - 0.04), t(ky - 0.008), t(kz - 0.02), t(0.15), t(0.016), t(0.1), "iron", stage=0.95)  # the blade
    b.log((t(hx0), t(ky), t(hz)), (t(hx0 + 0.3), t(ky), t(hz + 0.05)), t(0.016), sides=6, stage=0.95)  # its haft
    b.loop = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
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
        cattle(b, 6.45, 6.44, s=PEN_SCALE, coat="cattle_fawn", kind="cow")
        b.prop("calf", t(5.75), t(6.93), 0, t(7.05), t(7.47), t(0.85))
        cattle(b, 6.55, 7.2, ang=math.pi, s=0.5, coat="cattle_fawn", kind="calf")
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
    house(b, rng, wall)
    pen(b, rng)
    courtyard(b, rng)
    hay_bales(b, rng)
    shade(b, rng)
    block(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 40)
    b.scaffold(height=t(3.6))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    kx, ky, kz = BLOCK
    pivot = Vector((t(kx + 0.42), -t(ky), t(kz + 0.11)))

    def pose(time):
        tt = time % PERIOD
        if tt < 1.6:  # the cleaver rises slowly
            a = math.radians(55) * (lambda f: f * f * (3 - 2 * f))(tt / 1.6)
        elif tt < 1.85:  # and falls
            a = math.radians(55) * (1.0 - (tt - 1.6) / 0.25) ** 2
        else:
            a = 0.0
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("chopping block",)
