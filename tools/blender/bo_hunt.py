"""The boar hunters' lodge (Boar Hunter's Lodge; Z:46, docs/gameplay/04-zywnosc.md: 2 x 2 by a road, 8 workers;
its hunters walk far to the herd of boars, the boars can kill them; a boar brought in becomes pork once a full
portion is ready, for the granary or for export; data/building_stats.json: fire and collapse risk). STYL-BUDOWLI
ch. 24.

Reference (S-008, eZeus buildings/ehuntinglodge.cpp, spriteData/huntingLodge30.h, analysed, not copied): one
sprite 118 x 95 px on a 30 px tile (a low house, as the works office's 93 px) and an overlay looping 16 frames of
54 x 52 px, the lodge at work; another overlay shows the meat waiting to be carried off.

Ours (4 x 4 m): at the back a lodge of boards on a stone socle under thatch (food from the countryside, the
farms' roof, ch. 2), its door in the east half of the front, before it a path of stepping stones to the road,
free (ch. 3 point 13b). West of the path the butchery in the open: a gallows of two posts and a beam with a boar
hanging head down from it by its hind legs, two hams at the beam's ends, a boar's skull with its tusks nailed to
a post; a chopping block with a cleaver. The work loop (R-020, ch. 15): the cleaver rises and chops into the
block, the boar sways a little on its rope. East of the lodge the story's big thing (ch. 5): "trophies" a board
of boars' skulls and crossed spears; "kennel" a kennel for the hounds, their bowl and leashes; "hides" a hide
laced in a stretching frame and a tanning tub. In metres."""
import math
import random

import bo_detail as D
import bo_goods as GD
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

LODGE = (0.3, 0.3, 2.5, 1.9)  # x, y, w, d of the lodge's walls
WALL_Z, WALL_H = 0.25, 1.9
DOOR = (1.32, 0.8, 1.6)  # along the front from its west end: x 1.62-2.42 m, clear of the east wall (34 cm)
GALLOWS = (0.45, 1.45, 2.72, 2.0)  # the posts' x, x, their y, the beam's height
BLOCK = (0.72, 3.45, 0.42)  # the chopping block: x, y, its top
PERIOD = 3.0  # a chop (s)


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]


def _place_since(b, mark, matrix):
    """Moves everything built since `mark` by `matrix` (Blender's frame, tiles): a piece built at the origin along
    +z, then laid where it belongs."""
    b.bm.faces.ensure_lookup_table()
    verts = {v for k in range(mark, len(b.bm.faces)) for v in b.bm.faces[k].verts}
    for v in verts:
        v.co = matrix @ v.co


def _head_matrix(x, y, z, facing, tilt):
    """Lays a head built along +z (its neck at the origin) facing south ("s"), east ("e") or down ("d"), its snout
    tilted down by `tilt` radians; (x, y, z) the neck's middle (metres, y south)."""
    from mathutils import Matrix
    turn = {"s": Matrix.Rotation(math.pi / 2 + tilt, 4, "X"), "e": Matrix.Rotation(math.pi / 2 + tilt, 4, "Y"),
            "d": Matrix.Rotation(math.pi, 4, "X")}[facing]
    return Matrix.Translation((t(x), -t(y), t(z))) @ turn
@makes("hide")


def boar_head(b, x, y, z, facing="s", scale=1.0, tilt=0.35, rng=None):
    """A boar's head (owner 2026-11-29: a head, not a bare skull): a long wedge narrowing to the snout, deeper than
    wide, the flat snout disc with its nostrils, small dark eyes, pointed ears laid back, tusks curving up from
    the lower jaw, a crest of bristles along the top. Built along +z and laid by _head_matrix; (x, y, z) its neck.
    For "s" and "e" the head looks out with its crest up; for "d" it hangs snout down (the carcass)."""
    s_ = scale
    m = b.mark()
    deep = 1.25  # the head deeper (local y: up for "s", "d") than wide
    if facing == "e":
        shape = lambda a: 1.0 / math.sqrt((math.cos(a) / deep) ** 2 + math.sin(a) ** 2)
        up = (-1.0, 0.0)  # local x is up once turned east
    else:
        shape = lambda a: 1.0 / math.sqrt(math.cos(a) ** 2 + (math.sin(a) / deep) ** 2)
        up = (0.0, 1.0)
    prof = [(0.12, 0.0), (0.135, 0.05), (0.13, 0.12), (0.11, 0.2), (0.085, 0.28), (0.065, 0.34), (0.055, 0.38),
            (0.052, 0.4)]
    sides = 24 if b.detail else 8
    b.lathe(0, 0, 0, [(t(r * s_), t(h * s_)) for r, h in prof], "hide", sides=sides, stage=0.95,
            tint=rng.uniform(0.3, 0.45) if rng else 0.35, shape=shape)
    b.lathe(0, 0, t(0.4 * s_), [(t(0.05 * s_), 0), (t(0.045 * s_), t(0.012 * s_)), (t(0.0), t(0.015 * s_))], "hide",
            sides=sides, stage=0.95, tint=0.75)  # the snout's disc, paler skin
    def local(u, v, h):  # u across, v up (in the head's own frame), h along it
        return (t((u * up[1] + v * up[0]) * s_), t((v * up[1] - u * up[0]) * s_), t(h * s_))
    if b.detail:
        for side in (-1, 1):
            nx = local(side * 0.018, 0.005, 0.412)  # a nostril
            b.lathe(nx[0], nx[1], nx[2], [(t(0.008 * s_), 0), (t(0.0), t(0.004 * s_))], "dark_flesh", sides=8, stage=0.96)
            ex = local(side * 0.085, 0.07, 0.15)  # an eye
            b.lathe(ex[0], ex[1], ex[2] - t(0.012 * s_), [(t(0.0), 0), (t(0.014 * s_), t(0.012 * s_)),
                                                         (t(0.0), t(0.024 * s_))], "dark_flesh", sides=10, stage=0.96)
            # An ear (owner 2026-11-29: they read as horns): a pointed leaf standing up and out from the crown,
            # cupped, its hollow to the front; both faces, a fan round a point set back in the hollow.
            ra, rb = local(side * 0.07, 0.12, 0.13), local(side * 0.1, 0.1, 0.05)
            mf, mb = local(side * 0.105, 0.19, 0.12), local(side * 0.14, 0.17, 0.035)
            tip, hollow = local(side * 0.155, 0.255, 0.065), local(side * 0.1, 0.165, 0.065)
            for tri in ((ra, mf, hollow), (mf, tip, hollow), (tip, mb, hollow), (mb, rb, hollow), (rb, ra, hollow)):
                b.poly(list(tri), "hide", stage=0.95, tint=0.22)
                b.poly(list(reversed(tri)), "hide", stage=0.95, tint=0.22)
            # A tusk (owner 2026-11-29: fix them): one from each side of the lower jaw, thick at the lip, curving
            # out, up and back past the snout to a point, ivory (a second, upper pair read as claws).
            low = [local(side * 0.045, -0.032, 0.345), local(side * 0.08, -0.022, 0.352), local(side * 0.102, 0.008, 0.346),
                   local(side * 0.108, 0.042, 0.33), local(side * 0.096, 0.068, 0.312)]
            for k, rr in enumerate((0.02, 0.017, 0.013, 0.008)):
                b.tube_path(low[k:k + 2], t(rr * s_), "marble", sides=10, stage=0.96, tint=0.8)
        for k in range(9):  # the crest of bristles along its top, from the crown towards the neck
            h = 0.02 + 0.03 * k
            root = local(rng.uniform(-0.01, 0.01) if rng else 0.0, 0.14 - 0.12 * h, h)
            tip = local(0.0, 0.2 - 0.12 * h, h - 0.04)
            b.strand(root, tip, t(0.03 * s_), "dark_wood", stage=0.96, tint=0.2)
    _place_since(b, m, _head_matrix(x, y, z, facing, tilt if facing != "d" else 0.0))


def _plaque(b, x, y, z, facing="s"):
    """The wooden shield a trophy head is mounted on, its face to the south or east (z its middle)."""
    if facing == "s":
        b.cbox(t(x - 0.12), t(y), t(z - 0.15), t(0.24), t(0.04), t(0.3), t(0.012), "dark_wood", stage=0.94, tint=0.4)
    else:
        b.cbox(t(x), t(y - 0.12), t(z - 0.15), t(0.04), t(0.24), t(0.3), t(0.012), "dark_wood", stage=0.94, tint=0.4)
@makes("hide")


def deer_head(b, x, y, z, facing="s", scale=1.0, tilt=0.35, rng=None, antlers=True):
    """A red deer's head (the expansion's hunting lodge, P:8): longer and slimmer than a boar's, a dark nose, big
    eyes, large ears standing out to the sides, and a stag's antlers: a beam from each side of the crown sweeping
    up and back, three tines forward off it, thinning to their points. Built along +z as boar_head; (x, y, z) the
    neck. A hind (antlers=False) hangs on the gallows."""
    s_ = scale
    m = b.mark()
    deep = 1.2
    if facing == "e":
        shape = lambda a: 1.0 / math.sqrt((math.cos(a) / deep) ** 2 + math.sin(a) ** 2)
        up = (-1.0, 0.0)
    else:
        shape = lambda a: 1.0 / math.sqrt(math.cos(a) ** 2 + (math.sin(a) / deep) ** 2)
        up = (0.0, 1.0)
    prof = [(0.09, 0.0), (0.1, 0.05), (0.095, 0.12), (0.078, 0.2), (0.058, 0.28), (0.044, 0.35), (0.038, 0.385),
            (0.034, 0.4)]
    sides = 24 if b.detail else 8
    b.lathe(0, 0, 0, [(t(r * s_), t(h * s_)) for r, h in prof], "hide", sides=sides, stage=0.95, tint=0.62,
            shape=shape)
    b.lathe(0, 0, t(0.4 * s_), [(t(0.034 * s_), 0), (t(0.03 * s_), t(0.01 * s_)), (t(0.0), t(0.013 * s_))],
            "dark_flesh", sides=sides, stage=0.95, tint=0.5)  # the nose
    def local(u, v, h):
        return (t((u * up[1] + v * up[0]) * s_), t((v * up[1] - u * up[0]) * s_), t(h * s_))
    def taper(pts, r0, r1, part, tint):  # a tapering curve: segments thinning from r0 to r1
        n = len(pts) - 1
        for k in range(n):
            b.tube_path(pts[k:k + 2], t((r0 + (r1 - r0) * k / max(n - 1, 1)) * s_), part, sides=8, stage=0.96,
                        tint=tint)
    if b.detail:
        for side in (-1, 1):
            ex = local(side * 0.07, 0.055, 0.17)  # an eye, big and dark
            b.lathe(ex[0], ex[1], ex[2] - t(0.016 * s_), [(t(0.0), 0), (t(0.019 * s_), t(0.016 * s_)),
                                                         (t(0.0), t(0.032 * s_))], "dark_flesh", sides=10, stage=0.96)
            # An ear: a long cupped leaf standing out to the side, its hollow to the front.
            ra, rb = local(side * 0.06, 0.09, 0.1), local(side * 0.085, 0.07, 0.03)
            mf, mb = local(side * 0.13, 0.15, 0.1), local(side * 0.16, 0.12, 0.01)
            tip, hollow = local(side * 0.21, 0.19, 0.05), local(side * 0.12, 0.12, 0.05)
            for tri in ((ra, mf, hollow), (mf, tip, hollow), (tip, mb, hollow), (mb, rb, hollow), (rb, ra, hollow)):
                b.poly(list(tri), "hide", stage=0.95, tint=0.55)
                b.poly(list(reversed(tri)), "hide", stage=0.95, tint=0.55)
            if antlers:  # the beam up and back from the crown, three tines forward off it
                beam = [local(side * 0.04, 0.1, 0.06), local(side * 0.08, 0.2, 0.04), local(side * 0.13, 0.32, 0.0),
                        local(side * 0.15, 0.44, -0.06), local(side * 0.13, 0.54, -0.1)]
                taper(beam, 0.022, 0.009, "end_grain", 0.35)
                for k, (base, tip_) in enumerate((((0.075, 0.18, 0.045), (0.1, 0.24, 0.16)),
                                                  ((0.12, 0.3, 0.005), (0.15, 0.4, 0.1)),
                                                  ((0.145, 0.42, -0.05), (0.2, 0.5, 0.02)))):
                    taper([local(side * base[0], base[1], base[2]),
                           local(side * (base[0] + tip_[0]) / 2, (base[1] + tip_[1]) / 2 + 0.01, (base[2] + tip_[2]) / 2),
                           local(side * tip_[0], tip_[1], tip_[2])], 0.012, 0.006, "end_grain", 0.4)
    _place_since(b, m, _head_matrix(x, y, z, facing, tilt if facing != "d" else 0.0))


@makes("food", "hide", "wool")
def butchery(b, rng, prey="boar"):
    """The gallows with the boar, the hams and the skull; the chopping block with its cleaver and cuts. Groups 1
    (the cleaver) and 2 (the boar and its rope) of the work loop."""
    from mathutils import Matrix, Vector
    x0, x1, gy, bz = GALLOWS
    b.prop("gallows", t(x0 - 0.12 - (0.12 if prey == "deer" else 0.0)), t(gy - 0.12), 0, t(x1 + 0.1), t(gy + 0.42),
           t(bz + (0.32 if prey == "deer" else 0.12)))  # the trophy's tusks or antlers in front and over it
    for px in (x0, x1):
        b.log((t(px), t(gy), 0), (t(px), t(gy), t(bz + 0.06)), t(0.05), sides=8, stage=0.9, tint=0.5)
    b.log((t(x0 - 0.08), t(gy), t(bz)), (t(x1 + 0.08), t(gy), t(bz)), t(0.045), sides=8, stage=0.9, tint=0.45)
    _plaque(b, x0, gy + 0.05, bz - 0.3)  # a boar's head on its plaque, nailed to the west post, facing the road
    if prey == "deer":  # a stag's head, its antlers over the post
        deer_head(b, x0, gy + 0.09, bz - 0.3, "s", scale=0.75, rng=rng)
    else:
        boar_head(b, x0, gy + 0.09, bz - 0.3, "s", scale=0.75, rng=rng)
    for k, hx in enumerate((x0 + 0.13, x1 - 0.13)):  # two hams hung from the beam's ends (a haunch of venison)
        b.tube_path(_T([(hx, gy, bz - 0.04), (hx, gy, bz - 0.22)]), t(0.006), "rope", sides=4, stage=0.95)
        b.lathe(t(hx), t(gy), t(bz - 0.6), [(t(0.0), 0), (t(0.08), t(0.08)), (t(0.1), t(0.22)), (t(0.06), t(0.34)),
                                            (t(0.025), t(0.38))], "meat" if prey == "deer" and k == 0 else "pork",
                sides=12 if b.detail else 6, stage=0.95, tint=rng.uniform(0.35, 0.6))
    cx = (x0 + x1) / 2
    anim = b.detail
    if prey == "deer":
        # 2: a hind head down, its hind legs tied to the beam by the hocks: slimmer than the boar, long legs, red-brown
        # with a pale belly and the white of its rump, a short tail; the head as the stag's, without antlers.
        b.loop = 2 if anim else None
        b.tube_path(_T([(cx, gy, bz - 0.04), (cx, gy, bz - 0.2)]), t(0.008), "rope", sides=4, stage=0.95)
        b.tube_path(_T([(cx - 0.07, gy, bz - 0.2), (cx, gy, bz - 0.18), (cx + 0.07, gy, bz - 0.2)]), t(0.008), "rope",
                    sides=4, stage=0.95)
        z0 = bz - 1.08
        deep = lambda a: 1.0 / math.sqrt(math.cos(a) ** 2 + (math.sin(a) / 1.25) ** 2)
        b.lathe(t(cx), t(gy), t(z0), [(t(0.06), 0), (t(0.08), t(0.12)), (t(0.14), t(0.26)), (t(0.16), t(0.4)),
                                       (t(0.155), t(0.52)), (t(0.12), t(0.6)), (t(0.06), t(0.64)), (t(0.0), t(0.65))],
                "hide", sides=24 if b.detail else 8, stage=0.95, tint=0.62, shape=deep)
        for side in (-1, 1):
            hip, hock, hoof = (cx + side * 0.07, gy, z0 + 0.56), (cx + side * 0.07, gy, bz - 0.26), (cx + side * 0.065, gy, bz - 0.17)
            b.lathe(t(hip[0]), t(gy), t(hip[2] - 0.05), [(t(0.06), 0), (t(0.055), t(0.1)), (t(0.03), t(0.2)),
                                                         (t(0.02), t(hock[2] - hip[2] + 0.05))], "hide", sides=12 if b.detail else 6,
                    stage=0.95, tint=0.6)
            b.log(_T([hock])[0], _T([hoof])[0], t(0.014), sides=6, stage=0.95)
            b.cbox(t(hoof[0] - 0.015), t(gy - 0.02), t(hoof[2]), t(0.03), t(0.04), t(0.035), t(0.006), "horn", stage=0.95)
            # A long foreleg hanging down past the head.
            sh, fo = (cx + side * 0.07, gy + 0.05, z0 + 0.14), (cx + side * 0.11, gy + 0.11, z0 - 0.36)
            b.log(_T([sh])[0], _T([fo])[0], t(0.017), sides=6, stage=0.95)
            b.cbox(t(fo[0] - 0.015), t(fo[1] - 0.02), t(fo[2] - 0.04), t(0.03), t(0.04), t(0.04), t(0.006), "horn",
                   stage=0.95)
        if b.detail:  # the pale belly (south), the white rump and the short tail at the top
            b.cbox(t(cx - 0.07), t(gy + 0.13), t(z0 + 0.2), t(0.14), t(0.04), t(0.32), t(0.015), "wool", stage=0.96, tint=0.4)  # pale fur
            b.lathe(t(cx), t(gy - 0.06), t(z0 + 0.6), [(t(0.07), 0), (t(0.05), t(0.04)), (t(0.0), t(0.05))], "wool",
                    sides=12, stage=0.96, tint=0.7)
            b.tube_path(_T([(cx, gy - 0.09, z0 + 0.62), (cx, gy - 0.13, z0 + 0.67)]), t(0.018), "hide", sides=6, stage=0.96)
        deer_head(b, cx, gy, z0 + 0.005, "d", scale=0.9, rng=rng, antlers=False)
    else:
        # 2: the boar head down, its hind legs tied to the beam by the hocks (owner 2026-11-29: a better carcass): the
        # body oval, deeper (back to belly) than wide, its back to the north, thick hams up to the hocks, the forelegs
        # hanging beside the head, a crest of bristles down its back, a curled tail; the head as the trophies'.
        b.loop = 2 if anim else None
        b.tube_path(_T([(cx, gy, bz - 0.04), (cx, gy, bz - 0.2)]), t(0.008), "rope", sides=4, stage=0.95)
        b.tube_path(_T([(cx - 0.08, gy, bz - 0.2), (cx, gy, bz - 0.18), (cx + 0.08, gy, bz - 0.2)]), t(0.008), "rope",
                    sides=4, stage=0.95)
        z0 = bz - 1.0  # the body's foot: the head's neck
        deep = lambda a: 1.0 / math.sqrt(math.cos(a) ** 2 + (math.sin(a) / 1.2) ** 2)
        b.lathe(t(cx), t(gy), t(z0), [(t(0.11), 0), (t(0.15), t(0.07)), (t(0.19), t(0.18)), (t(0.21), t(0.32)),
                                       (t(0.205), t(0.44)), (t(0.17), t(0.53)), (t(0.1), t(0.58)), (t(0.0), t(0.6))],
                "hide", sides=24 if b.detail else 8, stage=0.95, tint=0.35, shape=deep)
        for side in (-1, 1):
            # A ham: a tapering thigh from the rump up to the hock, then the shank to the rope.
            hip, hock, hoof = (cx + side * 0.09, gy, z0 + 0.5), (cx + side * 0.08, gy, bz - 0.24), (cx + side * 0.075, gy, bz - 0.16)
            b.lathe(t(hip[0]), t(gy), t(hip[2] - 0.05), [(t(0.08), 0), (t(0.075), t(0.12)), (t(0.05), t(0.22)),
                                                         (t(0.03), t(hock[2] - hip[2] + 0.05))], "hide", sides=12 if b.detail else 6,
                    stage=0.95, tint=0.33)
            b.log(_T([hock])[0], _T([hoof])[0], t(0.02), sides=6, stage=0.95)
            b.cbox(t(hoof[0] - 0.02), t(gy - 0.025), t(hoof[2]), t(0.04), t(0.05), t(0.04), t(0.008), "horn", stage=0.95)
            # A foreleg hanging beside the head, its hoof at the bottom.
            sh, fo = (cx + side * 0.1, gy + 0.06, z0 + 0.12), (cx + side * 0.13, gy + 0.12, z0 - 0.2)
            b.log(_T([sh])[0], _T([fo])[0], t(0.025), sides=6, stage=0.95)
            b.cbox(t(fo[0] - 0.02), t(fo[1] - 0.025), t(fo[2] - 0.04), t(0.04), t(0.05), t(0.045), t(0.008), "horn",
                   stage=0.95)
        if b.detail:
            for k in range(10):  # the crest of bristles down its back (north)
                zz = z0 + 0.05 + 0.05 * k
                b.strand((t(cx), t(gy - 0.2 - 0.02 * math.sin(k)), t(zz)), (t(cx), t(gy - 0.27), t(zz + 0.03)), t(0.04),
                         "dark_wood", stage=0.96, tint=0.2)
            b.tube_path(_T([(cx, gy - 0.12, z0 + 0.57), (cx, gy - 0.17, z0 + 0.62), (cx + 0.03, gy - 0.15, z0 + 0.66),
                            (cx + 0.01, gy - 0.12, z0 + 0.63)]), t(0.008), "hide", sides=5, stage=0.96)  # the tail
        boar_head(b, cx, gy, z0 + 0.005, "d", scale=0.95, rng=rng)
    b.loop = None
    # The chopping block, cuts of pork on it, the cleaver stuck in it.
    kx, ky, kz = BLOCK
    b.prop("chopping block", t(kx - 0.25), t(ky - 0.25), 0, t(kx + 0.6), t(ky + 0.25), t(kz + 0.15))
    b.log((t(kx), t(ky), 0), (t(kx), t(ky), t(kz)), t(0.22), sides=16 if b.detail else 8, stage=0.9, tint=0.5)
    for k in range(2):
        b.cbox(t(kx - 0.16 + k * 0.14), t(ky - 0.12 + k * 0.08), t(kz), t(0.12), t(0.09), t(0.05), t(0.012),
               "meat" if prey == "deer" and k == 0 else "pork", stage=0.95, tint=rng.uniform(0.4, 0.6))
    b.loop = 1 if anim else None
    hx0, hz = kx + 0.1, kz + 0.06
    b.box(t(kx - 0.04), t(ky - 0.008), t(kz - 0.02), t(0.15), t(0.016), t(0.1), "iron", stage=0.95)  # the blade
    b.log((t(hx0), t(ky), t(hz)), (t(hx0 + 0.3), t(ky), t(hz + 0.05)), t(0.016), sides=6, stage=0.95)  # its haft
    b.loop = None
    if not anim:
        return
    pivot = Vector((t(hx0 + 0.32), -t(ky), t(hz + 0.05)))
    swing = Vector((0.0, -t(gy), t(bz - 0.04)))

    def pose(time):
        tt = time % PERIOD
        if tt < 1.6:  # the cleaver rises slowly
            a = math.radians(55) * (lambda f: f * f * (3 - 2 * f))(tt / 1.6)
        elif tt < 1.85:  # and falls
            a = math.radians(55) * (1.0 - (tt - 1.6) / 0.25) ** 2
        else:
            a = 0.0
        # Positive about Blender's y: the blade (west of the pivot, at the haft's end) goes up (owner 2026-11-29:
        # it went down into the block).
        chop = Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation(-pivot)
        sway = math.radians(4) * math.sin(2 * math.pi * time / PERIOD)
        hang = Matrix.Translation(swing) @ Matrix.Rotation(sway, 4, "X") @ Matrix.Translation(-swing)
        return {1: chop, 2: hang}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("gallows", "chopping block")  # the boar on its own gallows, the cleaver in its own block


@makes("straw")
def handcart(b, u0, u1, v0, v1, zb=0.34, along="x", shaft_end=2.55, bed="hay", name="cart"):
    """A two-wheeled handcart of boards (m): its bed from u0 to u1 along `along` ("x" or "y") and v0 to v1 across,
    its floor's foot at zb, sides of boards, a layer of `bed` (straw) on its floor or none; its shafts from the bed's
    end to `shaft_end` on that axis, their ends on the ground; a wheel each side under the middle. The hunters' meat
    cart and the orange tenders' cart (docs/STYL-BUDOWLI.md ch. 24, 28)."""
    import bo_market as M
    def xy(u, v):
        return (u, v) if along == "x" else (v, u)
    def box(u, v, su, sv, z, sz, part, **kw):
        x, y = xy(u, v)
        sx, sy = (su, sv) if along == "x" else (sv, su)
        b.box(t(x), t(y), t(z), t(sx), t(sy), t(sz), part, **kw)
    (x0, y0), (x1, y1) = xy(u0, v0), xy(u1, v1)
    b.solid(name, t(x0), t(y0), 0, t(x1), t(y1), t(zb + 0.07), block=name)  # its bed on its wheels
    b.cbox(t(x0), t(y0), t(zb), t(x1 - x0), t(y1 - y0), t(0.07), t(0.01), "wood", stage=0.6, tint=0.55)
    b.prop(name + " sides", t(x0), t(y0), t(zb + 0.07), t(x1), t(y1), t(zb + 0.25))
    for vv in (v0, v1 - 0.07):  # its long sides of boards
        box(u0, vv, u1 - u0, 0.07, zb + 0.07, 0.16, "wood", stage=0.6, tint=0.5)
    for uu in (u0, u1 - 0.07):  # its ends
        box(uu, v0 + 0.07, 0.07, v1 - v0 - 0.14, zb + 0.07, 0.12, "wood", stage=0.6, tint=0.45)
    if bed:
        box(u0 + 0.07, v0 + 0.07, u1 - u0 - 0.14, v1 - v0 - 0.14, zb + 0.07, 0.03, bed, stage=0.9)
    start = u0 if shaft_end < u0 else u1
    lo, hi = sorted((start, shaft_end))
    (sx0, sy0), (sx1, sy1) = xy(lo, v0 + 0.04), xy(hi, v1 - 0.04)
    b.prop(name + " shafts", t(sx0), t(sy0), t(0.08), t(sx1), t(sy1), t(zb + 0.07))
    for vv in (v0 + 0.09, v1 - 0.09):  # the shafts, their ends on the ground
        (ax, ay), (bx, by) = xy(start, vv), xy(shaft_end, vv)
        b.tube_path([(t(ax), t(ay), t(zb + 0.03)), (t(bx), t(by), t(0.12))], t(0.025), "wood", sides=6, stage=0.6)
    um = (u0 + u1) / 2
    for vv, sgn in ((v0 - 0.06, -1), (v1 + 0.06, 1)):
        wx, wy = xy(um, vv)
        M._wheel(b, wx, wy, 0.33, (0.0, sgn, 0.0) if along == "x" else (sgn, 0.0, 0.0), r=0.3)
        (px0, py0), (px1, py1) = xy(um - 0.35, vv - 0.06 if sgn < 0 else v1), xy(um + 0.35, v0 if sgn < 0 else vv + 0.06)
        b.prop("wheel %d" % int(vv * 100), t(px0), t(py0), t(0.03), t(px1), t(py1), t(0.66))  # on its axle under the bed


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("food", "straw")
def meat_cart(b, rng, prey="boar"):
    """The meat waiting to be carried off (owner 2026-11-29; the reference's overlay of waiting meat): a two-wheeled
    handcart of boards in the plot's south-east corner, its shafts to the path, straw on its bed and on it a side
    of pork for each finished load at the lodge (up to 4, data/production.json storage_loads): each side is a
    store piece of slot 0 (b.store), shown while the lodge holds that many loads (boot.gd sets `store` from the
    building's output_loads). Nobody pulls it yet: there are no carriers' models."""
    x0, x1, y0, y1, zb = 2.95, 3.75, 3.25, 3.75, 0.34  # the bed, its floor's foot
    handcart(b, x0, x1, y0, y1, zb, along="x", shaft_end=2.55, bed="hay")
    zm = zb + 0.1  # the meat on the straw
    # The boars' lodge: a side of pork a load (slot 0), the bed's width. The expansion's lodge keeps venison and
    # pork apart (wildlife.cpp): two rows, venison north (slot 0), pork south (slot 1), 4 loads each.
    rows = [(0, "pork", y0 + 0.1, y1 - y0 - 0.2)] if prey != "deer" else [
        (0, "meat", y0 + 0.09, (y1 - y0) / 2 - 0.11), (1, "pork", (y0 + y1) / 2 + 0.02, (y1 - y0) / 2 - 0.11)]
    for slot, part, ry, rd in rows:
        for load in range(1, 5):  # a side a load, west to east
            lx = x0 + 0.09 + (load - 1) * 0.155
            b.store = (slot, GD.code(part), load)  # its own good: 99 would repaint the lean in the good's colour
            if b.detail:
                b.cbox(t(lx), t(ry), t(zm), t(0.14), t(rd), t(0.07), t(0.025), part, stage=0.99, tint=rng.uniform(0.4, 0.6))
                b.cbox(t(lx + 0.02), t(ry + 0.03), t(zm + 0.065), t(0.1), t(rd - 0.06), t(0.02), t(0.008), "meat",
                       stage=0.99, tint=rng.uniform(0.3, 0.5))  # the lean on its top
            else:
                b.box(t(lx), t(ry), t(zm), t(0.14), t(rd), t(0.08), part, stage=0.99)
            b.store = None
@makes("hide", "water")


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name, prey="boar"):
    """The story's big thing east of the lodge (x 2.95-3.95, y 0.35-2.3), the east window (y 1.1-1.5 m, from 1.25 m
    up) clear."""
    if name == "trophies":  # a board of skulls north of the window, spears crossed on it; a boar net south of it
        b.prop("trophy board", t(2.95), t(0.4), 0, t(3.5), t(1.05), t(1.95))
        for y in (0.45, 0.95):
            b.box(t(3.0), t(y), 0, t(0.06), t(0.06), t(1.9), "dark_wood", stage=0.9, tint=0.45)
        b.cbox(t(3.06), t(0.42), t(0.9), t(0.04), t(0.6), t(0.95), t(0.01), "wood", stage=0.9, tint=0.4)
        for k, (sy, sz) in enumerate(((0.58, 1.62), (0.88, 1.62), (0.73, 1.22))):  # three boars' heads, facing east
            _plaque(b, 3.1, sy, sz, "e")
            if prey == "deer":  # stags' heads, their antlers up the board
                deer_head(b, 3.14, sy, sz, "e", scale=0.5, rng=rng)
            else:
                boar_head(b, 3.14, sy, sz, "e", scale=0.65, rng=rng)
        for a, c in ((0.44, 1.02), (1.02, 0.44)):  # two spears crossed over the board
            b.log((t(3.13), t(a), t(0.95)), (t(3.13), t(c), t(1.85)), t(0.012), sides=5, stage=0.95)
        b.prop("boar net", t(2.95), t(1.65), 0, t(3.9), t(2.3), t(1.25))
        for y in (1.7, 2.25):
            b.log((t(3.4), t(y), 0), (t(3.4), t(y), t(1.2)), t(0.03), sides=6, stage=0.9, tint=0.5)
        if b.detail:  # the net's cords between the poles, sagging
            for k in range(6):
                z = 0.25 + k * 0.17
                b.tube_path(_T([(3.42, 1.7, z), (3.44, 1.97, z - 0.05), (3.42, 2.25, z)]), t(0.005), "rope", sides=4,
                            stage=0.95, caps=False)
            for k in range(5):
                y = 1.75 + k * 0.11
                b.tube_path(_T([(3.43, y, 0.2), (3.44, y, 1.12)]), t(0.005), "rope", sides=4, stage=0.95)
    elif name == "kennel":  # a kennel for the hounds south of the window, their bowl; leashes on a peg board north
        b.prop("kennel", t(2.95), t(1.65), 0, t(3.85), t(2.3), t(0.85))
        b.cbox(t(3.0), t(1.7), 0, t(0.8), t(0.55), t(0.55), t(0.012), "wood", stage=0.9, tint=0.45)
        b.prism(t(2.97), t(1.67), t(0.55), t(0.86), t(0.61), t(0.28), "dark_wood", along_x=True, stage=0.92)
        b.box(t(3.25), t(2.248), t(0.06), t(0.3), t(0.01), t(0.34), "dark_wood", stage=0.93, tint=0.15)  # its doorway
        b.prop("dog bowl", t(3.45), t(2.4), 0, t(3.75), t(2.7), t(0.12))
        b.lathe(t(3.6), t(2.55), 0, [(t(0.1), 0), (t(0.13), t(0.08)), (t(0.11), t(0.08)), (t(0.09), t(0.02))],
                "roof_tile", sides=12, stage=0.95)
        b.lathe(t(3.6), t(2.55), t(0.06), [(t(0.1), 0), (t(0.0), t(0.004))], "water", sides=12, stage=0.96)
        b.prop("leash board", t(2.95), t(0.45), 0, t(3.3), t(1.0), t(1.5))
        for y in (0.5, 0.92):
            b.box(t(3.0), t(y), 0, t(0.05), t(0.05), t(1.45), "dark_wood", stage=0.9, tint=0.45)
        b.box(t(3.05), t(0.47), t(1.2), t(0.04), t(0.52), t(0.1), "wood", stage=0.9)
        for k in range(3):  # leather leashes and collars hanging from its pegs
            y = 0.58 + k * 0.15
            b.box(t(3.09), t(y), t(1.24), t(0.06), t(0.02), t(0.02), "dark_wood", stage=0.93)
            b.tube_path(_T([(3.13, y, 1.25), (3.15, y + 0.03, 0.9), (3.14, y - 0.02, 0.75)]), t(0.008), "hide", sides=4,
                        stage=0.95)
        b.prop("bone", t(3.55), t(2.85), 0, t(3.85), t(2.95), t(0.06))
        b.log((t(3.58), t(2.9), t(0.025)), (t(3.82), t(2.9), t(0.025)), t(0.018), sides=6, stage=0.96)
    else:  # a hide laced in a stretching frame north of the window, a tanning tub south of it
        b.prop("stretching frame", t(2.95), t(0.38), 0, t(3.35), t(1.05), t(1.75))
        for y in (0.42, 1.0):
            b.log((t(3.1), t(y), 0), (t(3.1), t(y), t(1.7)), t(0.025), sides=6, stage=0.9)
        for z in (0.35, 1.6):
            b.log((t(3.1), t(0.4), t(z)), (t(3.1), t(1.02), t(z)), t(0.02), sides=6, stage=0.9)
        b.box(t(3.13), t(0.5), t(0.45), t(0.01), t(0.42), t(1.05), "hide", stage=0.95, tint=0.6)
        if b.detail:  # the lacing from the hide's edge to the frame
            for k in range(6):
                z = 0.5 + k * 0.19
                for y0, y1 in ((0.5, 0.42), (0.92, 1.0)):
                    b.tube_path(_T([(3.13, y0, z), (3.11, y1, z)]), t(0.004), "rope", sides=3, stage=0.96, caps=False)
        b.prop("tanning tub", t(3.0), t(1.7), 0, t(3.7), t(2.3), t(0.62))
        b.lathe(t(3.35), t(2.0), 0, [(t(0.26), 0), (t(0.29), t(0.25)), (t(0.28), t(0.5)), (t(0.25), t(0.5)),
                                     (t(0.24), t(0.1))], "wood", sides=16 if b.detail else 6, stage=0.9, tint=0.4)
        b.lathe(t(3.35), t(2.0), t(0.42), [(t(0.25), 0), (t(0.0), t(0.004))], "water", sides=16, stage=0.95, tint=0.1)  # tanning liquor
        b.box(t(3.1), t(1.72), t(0.42), t(0.5), t(0.02), t(0.14), "hide", stage=0.95, tint=0.45)  # a hide over the rim
        b.log((t(3.55), t(2.15), t(0.48)), (t(3.62), t(2.25), t(0.6)), t(0.012), sides=5, stage=0.96)  # a scraper's haft


STORIES = {"trophies": "trofea: tablica z czaszkami dzików i skrzyżowanymi oszczepami, sieć na dziki",
           "kennel": "psiarnia: buda dla psów myśliwskich, miska i smycze na kołkach",
           "hides": "skóry: skóra rozpięta w ramie, kadź garbarska ze skórą na krawędzi"}
DEER_STORIES = {"trophies": "trofea: tablica z głowami jeleni z porożem i skrzyżowanymi oszczepami, sieć",
                "kennel": STORIES["kennel"], "hides": STORIES["hides"]}


def build(b, rng, story_name, room, prey="boar"):
    """`room` lays four walls as every house's (models._room)."""
    x, y, w, d = LODGE
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    # Mudbrick under lime plaster, as the farms' houses (boards with mortar joints read as brick from the camera).
    room(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="mudbrick", plaster="plaster",
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("s", 0.45, 0.4, 0.95, 0.4), ("e", "mid", 0.4, 1.0, 0.4)])
    D.thatch_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.9 * D.ROOF_STEEP, rng, hip=0.3, overhang=0.3)
    # Stepping stones from the door to the road (south), 11 cm (R-019), the door's way free.
    dx = x + DOOR[0]
    b.solid("path", t(dx - 0.05), t(y + d + 0.05), 0, t(dx + DOOR[1] + 0.05), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.8:
        sx = dx + g.uniform(0.05, 0.25)
        b.cbox(t(sx), t(yy), 0, t(g.uniform(0.4, 0.5)), t(0.32), t(0.11), t(0.03), "stone", stage=0.1,
               tint=g.uniform(0.35, 0.65))
        yy += 0.42
    butchery(b, rng, prey)
    meat_cart(b, rng, prey)
    story(b, rng, story_name, prey)
    D.potted_plant(b, 1.45, 3.8, scale=0.4, rng=rng, name="door plant")
    D.grass(b, rng, 24)
    b.scaffold(height=t(3.3))
