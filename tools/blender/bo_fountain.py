"""The fountain (2 x 2 tiles, 4 x 4 m; data/building_stats.json: 4 workers, on a road; Z:91), built as the houses
are (R-018, docs/STYL-BUDOWLI.md ch. 3): a paved round, a basin of curved stone blocks under a marble coping, in
its middle a pedestal with a bowl; its water runs from spouts into the bowl, over the bowl's lips into the basin.
The water is there only while the fountain works (owner, 2026-11-28: "a working fountain, on a road, is full,
its water running in a loop"): building.gdshader shows FLOW parts while `working` and runs them; idle, the basin
stands dry and shows its mosaic floor and the line the water left.
Reference (S-008, eZeus buildings/efountain.cpp, analysed, not copied): 2 x 2, the building and 6 frames of an
overlay looping the water; its highest frame 34 px over its plan, about 1.9 m (STYL-BUDOWLI.md ch. 7).
Stories (docs/ASSETY.md point 6: the spout a lion, a dolphin or an amphora; one big piece read from the camera):
  lion     four bronze lion heads round the pedestal, each a jet arching into the basin; a pine cone on top
  dolphin  a bronze dolphin arched over the bowl, a jet from its mouth falling back into the bowl
  amphora  a big marble amphora tipped on the bowl's rim, pouring into it
Positions in metres from the plot's north-west corner (y grows south, the camera's side).
"""
import math

import bo_asset as A
from bo_detail import finishing, t
import bo_detail as D
import bo_garden as G
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

CX, CY = 2.0, 2.0  # the basin's middle
PAVE = 0.12  # the paving's top (a slab at least 75 % of a stone's 14 cm, R-019)
R_IN, R_OUT, RIM = 1.28, 1.58, 0.55  # the basin: inside, outside, the coping's top
POOL = 0.46  # the water's face in the basin
FOOT = PAVE + 0.02  # the pedestal stands on the basin's floor
BOWL_R = 0.55  # the bowl's inside
FLOOR = FOOT + 1.70  # the bowl's floor (inside)
LIP = FOOT + 1.75  # its rim
BOWL_FACE = LIP + 0.003  # the bowl brimful: its water just over the rim, spilling over the lips


# True: the figure being built is turned so its length (drawn along y) lies south-west to north-east, across the
# game's camera (boot.gd _place_camera looks from the south-east, down 38 degrees): seen side on, not end on.
TURN = [False]


def _turn(p):
    if not TURN[0]:
        return tuple(p)
    a, c = p[0] - CX, p[1] - CY
    k = math.sqrt(0.5)
    return (CX + (a + c) * k, CY + (a - c) * k, p[2])


def _pt(p):
    return tuple(t(v) for v in _turn(p))


def _ring_block(b, r0, r1, a0, a1, z0, z1, part, stage, tint, steps=3):
    """One curved block of a ring round the middle: from radius r0 to r1, angle a0 to a1, height z0 to z1."""
    angs = [a0 + (a1 - a0) * k / steps for k in range(steps + 1)]
    def v(r, a, z):
        return b.bm.verts.new((t(CX + r * math.cos(a)), -t(CY + r * math.sin(a)), t(z)))
    il = [v(r0, a, z0) for a in angs]
    ol = [v(r1, a, z0) for a in angs]
    ih = [v(r0, a, z1) for a in angs]
    oh = [v(r1, a, z1) for a in angs]
    faces = []
    for k in range(steps):
        faces.append(b.bm.faces.new((ih[k], ih[k + 1], oh[k + 1], oh[k])))  # top
        faces.append(b.bm.faces.new((il[k], ol[k], ol[k + 1], il[k + 1])))  # bottom
        faces.append(b.bm.faces.new((ol[k], oh[k], oh[k + 1], ol[k + 1])))  # outside
        faces.append(b.bm.faces.new((il[k], il[k + 1], ih[k + 1], ih[k])))  # inside
    faces.append(b.bm.faces.new((il[0], ih[0], oh[0], ol[0])))
    faces.append(b.bm.faces.new((il[-1], ol[-1], oh[-1], ih[-1])))
    b._tag(faces, part, stage, False, False, A.STILL, (0, 0), tint)
    return faces


def _disc(b, r, z, part, stage, sides=32, tint=0.5):
    """A flat round face (a floor, a water face) round the middle, facing up."""
    pts = [_pt((CX + r * math.cos(2 * math.pi * i / sides), CY + r * math.sin(2 * math.pi * i / sides), z))
           for i in range(sides)]
    faces = b.poly(list(reversed(pts)), part, stage=stage, tint=tint)
    b.two_sided.update(faces)  # one face: its normal kept as built (up), not guessed
    return faces


G_ACC = 9.81  # m/s2
# Where the streams fall in, per pool (x, y metres, as built): the pool's ripples spread from there.
SOURCES = {"basin": [], "bowl": []}


def flight(p0, v0, z_end, n):
    """Free flight (no drag: a fountain's jets are short) from p0 (m) at velocity v0 (m/s) until it falls to
    z_end: n + 1 points evenly in time, their times and speeds, the whole flight's time."""
    vz, dz = v0[2], p0[2] - z_end
    T = (vz + math.sqrt(max(vz * vz + 2 * G_ACC * dz, 0.0))) / G_ACC
    pts, times, speeds = [], [], []
    for k in range(n + 1):
        tt = T * k / n
        pts.append((p0[0] + v0[0] * tt, p0[1] + v0[1] * tt, p0[2] + vz * tt - 0.5 * G_ACC * tt * tt))
        times.append(tt)
        speeds.append(math.sqrt(v0[0] ** 2 + v0[1] ** 2 + (vz - G_ACC * tt) ** 2))
    return pts, times, speeds, T


def _along_time(path, times):
    """The seconds of flight at the point of a polyline (metres) nearest a vertex (tiles)."""
    def fn(x, y, z):
        m = (x / A.M, y / A.M, z / A.M)
        best, at = 1e9, 0.0
        for k, (p, q) in enumerate(zip(path, path[1:])):
            d = [q[i] - p[i] for i in range(3)]
            dd = sum(c * c for c in d) or 1e-9
            f = min(1.0, max(0.0, sum((m[i] - p[i]) * d[i] for i in range(3)) / dd))
            e = math.dist(m, [p[i] + d[i] * f for i in range(3)])
            if e < best:
                best, at = e, times[k] + (times[k + 1] - times[k]) * f
        return at
    return fn
@makes("water")


def stream(b, pts, times, speeds, r, sides=6, into=None):
    """A stream of water along its flight: as thick as `r` where it leaves, thinner as it speeds up (the same
    water through a smaller section: r ~ 1 / sqrt(v)), each vertex its time of flight; where it lands noted for
    the pool's ripples."""
    v0 = max(speeds[0], 0.05)
    def radius(f):
        v = _lerp(speeds, f)
        return t(r * min(1.6, max(0.45, math.sqrt(v0 / max(v, 1e-3)))))
    faces = b.tube_path([_pt(p) for p in pts], radius, "water", sides=sides, stage=0.99, caps=False)
    built = [_turn(p) for p in pts]
    b.water(faces, along=_along_time(built, times), total=times[-1])
    b.smooth.update(faces)  # water is round: shaded smooth
    if into:
        SOURCES[into].append(built[-1])
    return faces


def aimed(b, p0, direction, p1, r, n=10, sides=6, into="basin"):
    """A jet leaving p0 along `direction` (where the mouth looks) that falls on p1: its speed from that (the
    angle fixed, v^2 = g D^2 / (2 cos^2 a (D tan a - dz))), its flight free."""
    d = _norm3(direction)
    hx, hy = p1[0] - p0[0], p1[1] - p0[1]
    D = math.hypot(hx, hy)
    hl = math.hypot(d[0], d[1]) or 1e-6
    ca, ta = hl, d[2] / hl
    drop = p1[2] - p0[2]
    v = math.sqrt(G_ACC * D * D / (2 * ca * ca * max(D * ta - drop, 0.02)))
    v0 = (hx / D * v * ca, hy / D * v * ca, v * d[2])
    pts, times, speeds, _ = flight(p0, v0, p1[2], n)
    return stream(b, pts, times, speeds, r, sides, into)


def jet(b, p0, p1, height, r, n=10, sides=6, into="basin"):
    """A jet from p0 (m) rising to `height` over the higher of its ends and falling on p1: the launch velocity
    from that (vz = sqrt(2 g h), the horizontal speed from the time of flight)."""
    apex = max(p0[2], p1[2]) + height
    vz = math.sqrt(2 * G_ACC * (apex - p0[2]))
    T = vz / G_ACC + math.sqrt(2 * (apex - p1[2]) / G_ACC)
    v0 = ((p1[0] - p0[0]) / T, (p1[1] - p0[1]) / T, vz)
    pts, times, speeds, _ = flight(p0, v0, p1[2], n)
    return stream(b, pts, times, speeds, r, sides, into)
@makes("water")


def _pools(b, story):
    """The pools' faces, rippling from where their streams fall in (SOURCES): the basin's and the bowl's."""
    for name, r, z in (("basin", R_IN - 0.005, POOL), ("bowl", BOWL_R + 0.035, BOWL_FACE)):
        if name == "bowl" and story == "bowls":
            continue
        src = SOURCES[name]
        if src:
            angs = [math.atan2(y - CY, x - CX) for x, y, _ in src]
            radius = sum(math.dist((x, y), (CX, CY)) for x, y, _ in src) / len(src)
            first = min(a % (2 * math.pi) for a in angs)
            spec = ((t(CX), t(CY)), min(len(src), 8), radius, first)
        else:
            spec = ((t(CX), t(CY)), 0, 0.0, 0.0)
        sides = (32 if name == "basin" else 24) if b.detail else (16 if name == "basin" else 12)
        b.water(_disc(b, r, z, "water", 0.99, sides=sides), pool=spec)
        if b.detail:  # light spray where each stream falls in
            import random
            rng = random.Random(b.name + " spray " + name)
            for x, y, zz in src:
                b.spray((t(x), t(y), t(z + 0.004)), rng, n=16 if name == "basin" else 10, size=0.012)


def _basin(b, rng):
    s0 = 0.05
    # The paving round the basin: fine irregular slabs (bo_garden.py; the same stones as the better road),
    # none under the basin's wall or under the beds.
    beds = _bed_shapes()
    def covered(x, y):
        if math.dist((x, y), (CX, CY)) < R_OUT - 0.06:
            return True
        return any(G._inside_margin(poly, x, y, 0.02) for pieces, _, _ in beds for poly in pieces)
    G.irregular_paving(b, 0.1, 0.1, 3.9, 3.9, PAVE, rng, skip=covered)
    # The basin's wall: a course of curved stone blocks under a marble coping set with its joints between
    # theirs; from afar one ring of each.
    blocks = 16 if b.detail else 1
    steps = 3 if b.detail else 24
    for k in range(blocks):
        a0, a1 = 2 * math.pi * k / blocks, 2 * math.pi * (k + 1) / blocks
        gap = 0.006 / R_OUT if b.detail else 0.0
        _ring_block(b, R_IN, R_OUT - 0.03, a0 + gap, a1 - gap, PAVE, RIM - 0.12, "stone", 0.2 + 0.1 * k / blocks,
                    rng.uniform(0.3, 0.7), steps)
        h = 0.5 / blocks if b.detail else 0.0
        _ring_block(b, R_IN - 0.03, R_OUT, a0 + h + gap, a1 + h - gap, RIM - 0.12, RIM, "marble",
                    0.32 + 0.08 * k / blocks, rng.uniform(0.35, 0.65), steps)
    # Its floor: stone, a ring of mosaic in blue and ochre (seen when the basin stands dry), the line the
    # water leaves on the inside of the wall.
    _disc(b, R_IN + 0.01, PAVE + 0.02, "stone", 0.15, sides=32 if b.detail else 16, tint=0.35)
    if b.detail:
        for k in range(28):
            a = 2 * math.pi * (k + 0.5) / 28
            for ring, r in enumerate((0.95, 1.08)):
                x, y = CX + r * math.cos(a), CY + r * math.sin(a)
                b.box(t(x - 0.045), t(y - 0.045), t(PAVE + 0.02), t(0.09), t(0.09), t(0.012),
                      "teal_stone" if (k + ring) % 2 else "rose_stone", stage=0.16, tint=0.5)  # tesserae
        _ring_block(b, R_IN - 0.006, R_IN + 0.004, 0, 2 * math.pi, POOL - 0.05, POOL + 0.01, "mortar", 0.17, 0.25,
                    steps=48)  # the water line: a dark band on the inside of the wall
    # Its solid: the round basin to its wall's outer face in bands across it, each inside the circle (owner,
    # 2026-11-29: every collision; a square of 1.08 m left the wall itself out), the beds 6 cm off it.
    bands = 8
    for k in range(bands):
        ya, yb = -R_OUT + 2 * R_OUT * k / bands, -R_OUT + 2 * R_OUT * (k + 1) / bands
        half = math.sqrt(max(R_OUT ** 2 - max(ya * ya, yb * yb), 0.0))
        b.solid("basin", t(CX - half), t(CY + ya), t(PAVE), t(CX + half), t(CY + yb), t(RIM), block="basin")


def _pedestal(b, rng, story):
    """A stepped foot, a shaft with a little swell, a ring under the bowl, the bowl with 8 lips; its water. The
    lion's story has a square pillar instead (lion_heads)."""
    if story == "bowls":
        return
    sides = 24 if b.detail else 10
    foot = [(0.46, 0), (0.46, 0.12), (0.36, 0.12), (0.36, 0.24), (0.27, 0.24)]
    shaft = [(0.2 * (1.0 + 0.06 * math.sin(math.pi * f)), 0.24 + (1.36 - 0.24) * f) for f in (0.0, 0.25, 0.5, 0.75, 1.0)]
    top = [(0.26, 1.38), (0.26, 1.44), (0.14, 1.46)]
    prof = [(t(r), t(z)) for r, z in foot + shaft + top]
    m = b.mark()
    b.lathe(t(CX), t(CY), t(FOOT), prof, "marble", sides=sides, stage=0.4, tint=0.55)
    b.solid_since("pedestal", m, block="pedestal")
    # The bowl: shallow, its rim with 8 lips the water spills from.
    lips = lambda a: 1.0 + 0.06 * max(0.0, math.cos(8 * a)) ** 6
    bowl = [(0.14, 1.46), (0.32, 1.52), (0.5, 1.62), (BOWL_R + 0.05, 1.7), (BOWL_R + 0.04, 1.75), (BOWL_R, 1.75),
            (BOWL_R - 0.01, 1.70)]  # out and up to the rim, then in and down to its floor (capped)
    m = b.mark()
    b.lathe(t(CX), t(CY), t(FOOT), [(t(r), t(z)) for r, z in bowl], "marble", sides=32 if b.detail else 12,
            stage=0.45, tint=0.6, shape=lips if b.detail else None, top="marble")
    b.solid_since("bowl", m, block="pedestal")
    # The spill: from each lip the overflow leaves at about 0.45 m/s and falls freely to the basin (1.3 m: 0.5 s,
    # 4.9 m/s at the bottom, so it thins to half its width), from inside the lip, its start hidden in the rim.
    # The bowl is brimful (BOWL_FACE): at each lip the water runs over the rim's top and leaves its outer edge
    # at 0.35 m/s, then falls freely to the basin.
    n = 8 if b.detail else 4
    for k in range(n):
        a = 2 * math.pi * k / n
        ca, sa = math.cos(a), math.sin(a)
        r_in, r0 = BOWL_R + 0.005, (BOWL_R + 0.04) * 1.06
        th = 0.024 if b.detail else 0.034
        p0 = (CX + r0 * ca, CY + r0 * sa, LIP + th * 0.4)
        pts, times, speeds, _ = flight(p0, (0.35 * ca, 0.35 * sa, 0.0), POOL, 8 if b.detail else 4)
        over = (r0 - r_in) / 0.3  # the time to run over the rim's top
        pts = [(CX + r_in * ca, CY + r_in * sa, BOWL_FACE), (CX + (r_in + r0) / 2 * ca, CY + (r_in + r0) / 2 * sa,
                                                           LIP + th * 0.55)] + pts
        times = [0.0, over / 2] + [over + tt for tt in times]
        speeds = [0.25, 0.3] + speeds
        stream(b, pts, times, speeds, th, sides=8 if b.detail else 4, into="basin")


@finishing
def _lion_head(b, x, y, z, ux, uy, size):
    """A bronze lion's head on a wall facing (ux, uy), as Greek spring houses had them (sculpted, R-018: realism
    built up): a head of its own shape (a skull wider than deep, a long heavy muzzle with whisker pads, the
    nose's bridge and pad, brows over deep sockets, heavy jowls, the jaw open on the water), eyes in the
    sockets, the mouth dark inside, rounded ears, a mane of locks in two layers curling back to the wall and a
    longer beard under the chin. Returns where the water leaves the mouth."""
    import bo_sculpt as K
    S = size
    w, u, v = (ux, uy, 0.0), (-uy, ux, 0.0), (0.0, 0.0, 1.0)
    c = (x + ux * 0.085 * S, y + uy * 0.085 * S, z)  # its middle: the back of the head sunk in the wall
    bp = K.bump

    def r(a, e, f):  # a across, e up, f forward (a unit direction): metres from the middle
        # A boxy skull (a superellipsoid: flatter in front and on the sides than a ball), wider than deep.
        q = 2.3
        base = 1.0 / ((abs(a) / 0.122) ** q + (abs(e) / 0.13) ** q + (abs(f) / 0.088) ** q) ** (1.0 / q)
        front = max(f, 0.0)
        d = 0.068 * K.bump3(a, e, f, 0, -0.4, 0.9, 0.13, 0.09, 0.12) * front  # the long, broad, blunt muzzle
        d += 0.016 * (K.bump3(a, e, f, 0.2, -0.47, 0.86, 0.02, 0.025, 0.05)
                      + K.bump3(a, e, f, -0.2, -0.47, 0.86, 0.02, 0.025, 0.05))  # whisker pads
        d += 0.02 * math.exp(-a * a / 0.02) * math.exp(-(e - 0.05) ** 2 / 0.08) * front  # the bridge, broad
        d += 0.026 * (K.bump3(a, e, f, 0.3, 0.36, 0.86, 0.035, 0.012, 0.05)
                      + K.bump3(a, e, f, -0.3, 0.36, 0.86, 0.035, 0.012, 0.05))  # heavy brows over the eyes
        d -= 0.022 * (bp(a, e, f, 0.36, 0.2, 0.9, 0.012) + bp(a, e, f, -0.36, 0.2, 0.9, 0.012))  # sockets
        d -= 0.05 * K.bump3(a, e, f, 0, -0.74, 0.66, 0.07, 0.02, 0.04)  # the mouth open wide
        d += 0.012 * K.bump3(a, e, f, 0, -0.88, 0.45, 0.06, 0.012, 0.03)  # the lower lip
        d += 0.026 * (bp(a, e, f, 0.66, -0.3, 0.6, 0.07) + bp(a, e, f, -0.66, -0.3, 0.6, 0.07))  # jowls
        d += 0.014 * K.bump3(a, e, f, 0, 0.62, 0.7, 0.12, 0.05, 0.1)  # the forehead's swell
        return (base + d) * S

    def world(a, e, f, dist):
        n = math.sqrt(a * a + e * e + f * f)
        a, e, f = a / n, e / n, f / n
        rr = r(a, e, f) if dist is None else dist
        return tuple(c[k] + (u[k] * a + v[k] * e + w[k] * f) * rr for k in range(3)), (a, e, f)

    K.blob(b, c, u, v, w, r, "bronze", rings=26 if b.detail else 6, segs=34 if b.detail else 8, tint=0.5)
    if b.detail:
        for side in (-1, 1):  # the eyes: inlaid, deep in their sockets under the brows, looking ahead
            p, dn = world(0.36 * side, 0.2, 0.9, None)
            eye_at = tuple(p[k] - w[k] * 0.003 * S for k in range(3))  # its front just out of the socket
            look = _norm3(tuple(w[k] + u[k] * 0.18 * side for k in range(3)))
            K.eye(b, eye_at, look, v, 0.036 * S, iris="ochre", lid="bronze", at=_pt)
        p, _ = world(0, -0.15, 0.98, None)  # the nose: a pad wider at the top, darker, two nostrils
        nose = tuple(p[k] - w[k] * 0.008 * S for k in range(3))
        K.blob(b, nose, u, v, w,
               lambda a, e, f: S / math.sqrt((a / (0.026 + 0.008 * max(e, 0.0))) ** 2 + (e / 0.017) ** 2 + (f / 0.014) ** 2),
               "bronze", rings=8, segs=14, tint=0.22)
        for side in (-1, 1):
            nos = tuple(nose[k] + u[k] * 0.012 * S * side - v[k] * 0.006 * S + w[k] * 0.009 * S for k in range(3))
            K.blob(b, nos, u, v, w, lambda a, e, f: S / math.sqrt((a / 0.007) ** 2 + (e / 0.004) ** 2 + (f / 0.004) ** 2),
                   "dark_wood", rings=4, segs=6, tint=0.1)
        p, _ = world(0, -0.74, 0.66, None)  # the mouth dark inside
        inside = tuple(p[k] - w[k] * 0.022 * S for k in range(3))
        K.blob(b, inside, u, v, w, lambda a, e, f: 0.028 * S, "dark_wood", rings=6, segs=8, tint=0.15)
    for side in (-1, 1):  # the ears: rounded, a little cupped forward
        p, _ = world(0.55 * side, 0.74, 0.12, None)
        K.blob(b, p, u, v, w, lambda a, e, f: S / math.sqrt((a / 0.03) ** 2 + (e / 0.036) ** 2 + (f / 0.015) ** 2),
               "bronze", rings=8 if b.detail else 4, segs=10 if b.detail else 6, tint=0.45)
    # The mane: locks rooted round the face, each tapering, swept out and back to the wall, its tip curled; the
    # lower ones longer, falling as a beard.
    layers = ((20, 1.0, 0.05, 0.06, 0.04, 0.0), (16, 1.08, -0.3, 0.085, 0.048, 0.5)) if b.detail else \
        ((10, 1.04, -0.1, 0.075, 0.05, 0.0),)  # thick rounded locks behind the face, a halo (Greek spouts)
    for n, ring, fz, L, th, off in layers:
        for k in range(n):
            ang = 2 * math.pi * (k + off) / n
            ca, sa = math.cos(ang), math.sin(ang)
            root, _ = world(ca * ring, sa * ring * 1.05, fz, None)
            root = tuple(root[q] - (u[q] * ca + v[q] * sa) * 0.012 * S for q in range(3))
            LL = L * S * (1.35 if sa < -0.3 else 1.0)
            rad = tuple(u[q] * ca + v[q] * sa for q in range(3))
            tan = tuple(-u[q] * sa + v[q] * ca for q in range(3))
            pts = []
            for f, out, back, curl, drop in ((0.0, 0.0, 0.0, 0.0, 0.0), (0.35, 0.45, 0.2, 0.12, 0.03),
                                              (0.7, 0.75, 0.5, 0.4, 0.08), (1.0, 0.8, 0.8, 0.75, 0.15)):
                pts.append(tuple(root[q] + rad[q] * out * LL - w[q] * back * LL + tan[q] * curl * LL * 0.5
                                 - v[q] * drop * LL * (0.6 if sa < 0 else 0.2) for q in range(3)))
            fs = b.tube_path([_pt(p) for p in pts], lambda f, th=th: t(th * S * (1.0 - 0.45 * f ** 2)), "bronze",
                             sides=8 if b.detail else 4, stage=0.9, tint=0.35 + 0.25 * ((k * 7) % 5) / 4)
            b.smooth.update(fs)
    p, dn = world(0, -0.72, 0.68, None)
    return tuple(p[k] - w[k] * 0.012 * S for k in range(3))  # inside the open mouth: the water comes out of it


@makes("water")
@finishing
def _tilted_bowl(b, x, y, z, ux, uy):
    """A bronze bowl tilted out from a wall facing (ux, uy) on a marble console (z its foot): a pipe in the wall
    over it fills it; its water stays level however it tilts (a horizontal face where the plane meets its
    inside, up to its lowest lip, the front), and runs over that lip in a stream to the basin."""
    import bo_sculpt as K
    w, u = (ux, uy, 0.0), (-uy, ux, 0.0)
    tilt = math.radians(12)  # tipped enough to spill at the front, not so far the water leaves its floor
    axis = (ux * math.sin(tilt), uy * math.sin(tilt), math.cos(tilt))
    base = (x + ux * 0.19, y + uy * 0.19, z + 0.06)
    # The console: a block out of the wall with a rounded step under it, the bowl's foot on its top.
    ca = (x - u[0] * 0.06, y - u[1] * 0.06)
    cb = (x + ux * 0.2 + u[0] * 0.06, y + uy * 0.2 + u[1] * 0.06)
    b.box(t(min(ca[0], cb[0])), t(min(ca[1], cb[1])), t(z - 0.06), t(abs(cb[0] - ca[0])), t(abs(cb[1] - ca[1])), t(0.12),
          "marble", stage=0.45, tint=0.45)
    outer = [(0.045, 0.0), (0.06, 0.008), (0.12, 0.025), (0.165, 0.065), (0.178, 0.09)]
    inner = [(0.168, 0.094), (0.152, 0.072), (0.1, 0.032), (0.05, 0.016)]  # 8 cm deep
    sides = 28 if b.detail else 10
    K.revolve(b, base, axis, outer + inner, "bronze", sides=sides, tint=0.5, at=_pt)
    ax = _norm3(axis)
    ref = (0.0, 0.0, 1.0)
    bu = _norm3(_cross3(ax, ref))
    bv = _norm3(_cross3(ax, bu))
    def pt(r, h, a):
        d = tuple(bu[i] * math.cos(a) + bv[i] * math.sin(a) for i in range(3))
        return tuple(base[i] + ax[i] * h + d[i] * r for i in range(3))
    # The level: just under the lowest point of the inside rim (the front).
    angs = [2 * math.pi * k / sides for k in range(sides)]
    rim_low = min(angs, key=lambda a: pt(inner[0][0], inner[0][1], a)[2])
    z_w = pt(inner[0][0], inner[0][1], rim_low)[2] - 0.003
    face = []
    for a in angs:  # where the level meets the inside, round the bowl
        prof = list(reversed(inner))
        hit = pt(*prof[-1], a)
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            p0, p1 = pt(r0, h0, a), pt(r1, h1, a)
            if (p0[2] - z_w) * (p1[2] - z_w) <= 0 and abs(p1[2] - p0[2]) > 1e-9:
                f = (z_w - p0[2]) / (p1[2] - p0[2])
                hit = tuple(p0[i] + (p1[i] - p0[i]) * f for i in range(3))
                break
        face.append((hit[0], hit[1], z_w))
    # The pipe in the wall over the bowl and its stream into it.
    pz = z_w + 0.2
    pipe0, pipe1 = (x, y, pz), (x + ux * 0.07, y + uy * 0.07, pz)
    fs = b.tube_path([_pt(pipe0), _pt(pipe1)], t(0.016), "bronze", sides=10 if b.detail else 5, stage=0.9, tint=0.4)
    b.smooth.update(fs)
    land = (base[0] + ux * 0.01, base[1] + uy * 0.01, z_w)
    look = (ux * math.cos(math.radians(15)), uy * math.cos(math.radians(15)), -math.sin(math.radians(15)))
    aimed(b, (pipe1[0], pipe1[1], pz - 0.004), look, land, 0.012 if b.detail else 0.02, n=8 if b.detail else 4,
          sides=6 if b.detail else 4, into=None)
    centre = (t(land[0]), t(land[1]))
    pts = [_pt(q) for q in face]
    wf = b.poly(pts, "water", stage=0.99) + b.poly(list(reversed(pts)), "water", stage=0.99)  # one of them faces up
    b.two_sided.update(wf)
    b.water(wf, pool=(centre, 1, 0.0, 0.0))
    if b.detail:
        import random
        b.spray((t(land[0]), t(land[1]), t(z_w + 0.004)), random.Random(b.name + " bowl %.2f %.2f" % (ux, uy)), n=6,
                size=0.008)
    # The overflow: over the front lip, leaving its outer edge at 0.3 m/s, falling to the basin.
    lip_in = pt(inner[0][0], inner[0][1], rim_low)
    lip_out = pt(outer[-1][0] + 0.006, outer[-1][1], rim_low)
    th = 0.022 if b.detail else 0.03
    p0 = (lip_out[0], lip_out[1], lip_out[2] + th * 0.4)
    pts, times, speeds, _ = flight(p0, (ux * 0.3, uy * 0.3, 0.0), POOL, 8 if b.detail else 4)
    over = math.dist(lip_in[:2], lip_out[:2]) / 0.25
    pts = [(lip_in[0] - ux * 0.02, lip_in[1] - uy * 0.02, z_w), (lip_in[0], lip_in[1], lip_in[2] + th * 0.5)] + pts
    times = [0.0, over / 2] + [over + tt for tt in times]
    speeds = [0.2, 0.25] + speeds
    stream(b, pts, times, speeds, th, sides=8 if b.detail else 4, into="basin")


@finishing
def lion_heads(b, rng):
    """A square marble pillar in the basin, as a Greek spring house's wall: on each face a tilted bronze bowl
    spilling into the basin (for now in place of the lion's head, owner 2026-11-28); a cornice and a bronze pine
    cone on top."""
    hw, top = 0.26, 1.55
    b.box(t(CX - hw - 0.08), t(CY - hw - 0.08), t(FOOT), t(2 * hw + 0.16), t(2 * hw + 0.16), t(0.22), "marble",
          stage=0.4, tint=0.45)  # its foot
    b.box(t(CX - hw), t(CY - hw), t(FOOT + 0.22), t(2 * hw), t(2 * hw), t(top - 0.22), "marble", stage=0.42,
          tint=0.6)
    b.box(t(CX - hw - 0.06), t(CY - hw - 0.06), t(FOOT + top), t(2 * hw + 0.12), t(2 * hw + 0.12), t(0.1), "marble",
          stage=0.45, tint=0.5)  # the cornice
    if b.detail:  # a painted band of the key pattern under the cornice, on each face
        for k in range(4):
            a = k * math.pi / 2
            ux, uy = round(math.cos(a)), round(math.sin(a))
            for i in range(6):
                f = -hw + 0.04 + i * (2 * hw - 0.08) / 6
                x = CX + ux * (hw + 0.003) - uy * f
                y = CY + uy * (hw + 0.003) + ux * f
                b.box(t(min(x, x + (0.004 if ux else -uy * 0.06))), t(min(y, y + (0.004 if uy else ux * 0.06))),
                      t(FOOT + top - 0.12), t(0.004 if ux else 0.06), t(0.004 if uy else 0.06), t(0.07),
                      "blue_paint" if i % 2 else "ochre", stage=0.46)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 2  # the first to the south, toward the camera
        ux, uy = round(math.cos(a)), round(math.sin(a))
        # For now (owner, 2026-11-28) a tilted bowl on each face in place of the lion's head (_lion_head kept).
        _tilted_bowl(b, CX + ux * hw, CY + uy * hw, FOOT + 0.9, ux, uy)
    zt = FOOT + top + 0.1
    b.lathe(t(CX), t(CY), t(zt), [(t(0.12), 0), (t(0.16), t(0.1)), (t(0.13), t(0.3)), (t(0.03), t(0.46))],
            "bronze", sides=14 if b.detail else 6, stage=0.9, smooth=3 if b.detail else 0,
            shape=(lambda a: 1.0 + 0.1 * abs(math.sin(6 * a))) if b.detail else None)


def _table(rows, f):
    """A value at f from a table of (f, value) rows, linear between them."""
    for (f0, v0), (f1, v1) in zip(rows, rows[1:]):
        if f <= f1:
            return v0 + (v1 - v0) * (f - f0) / max(f1 - f0, 1e-9)
    return rows[-1][1]


@finishing
def dolphin(b, rng):
    """A bronze dolphin leaping from the bowl (sculpted to the animal's shape): its body lofted along an arched
    spine, taller than wide, from a narrow keeled tail stock through the full body to the head with its round
    melon over a short beak; a hooked dorsal fin, two flippers, the flukes notched in the middle, the eyes. Its
    tail in the water, its snout forward and down; the jet from its mouth arching into the bowl."""
    import bo_sculpt as K
    z0 = FLOOR
    P0, P1, P2 = (CX, CY - 0.4, z0 + 0.02), (CX, CY - 0.3, z0 + 0.72), (CX, CY + 0.24, z0 + 0.8)
    n = 26 if b.detail else 9
    spine = []
    for k in range(n):  # a quadratic curve from the tail to the beak's tip
        f = k / (n - 1)
        spine.append(tuple((1 - f) ** 2 * P0[i] + 2 * f * (1 - f) * P1[i] + f * f * P2[i] for i in range(3)))
    W = [(0.0, 0.012), (0.06, 0.02), (0.3, 0.06), (0.55, 0.12), (0.72, 0.11), (0.82, 0.085), (0.88, 0.06),
         (0.92, 0.032), (1.0, 0.012)]
    H = [(0.0, 0.02), (0.06, 0.035), (0.3, 0.1), (0.55, 0.14), (0.72, 0.12), (0.82, 0.1), (0.88, 0.075),
         (0.92, 0.03), (1.0, 0.012)]
    def lift(f):  # the melon rises over the beak; the beak lies low
        return 0.028 * math.exp(-((f - 0.83) / 0.045) ** 2) - 0.018 * max(0.0, min(1.0, (f - 0.88) / 0.05))
    side = (1.0, 0.0, 0.0)
    _, fr = K.loft(b, spine, side, lambda f: _table(W, f), lambda f: _table(H, f), lift, "bronze",
                   sides=18 if b.detail else 8, tint=0.5, at=_pt)
    def at_f(f):
        k = min(int(f * (n - 1)), n - 2)
        g = f * (n - 1) - k
        p = tuple(spine[k][i] + (spine[k + 1][i] - spine[k][i]) * g for i in range(3))
        return p, fr[k]
    # The dorsal fin: hooked back toward the tail, on the back over the full body.
    p, (tg, d, sd) = at_f(0.5)
    top = tuple(p[i] + d[i] * (_table(H, 0.5) - 0.006) for i in range(3))
    fin = [(-0.08, 0.0), (0.07, 0.0), (0.03, 0.04), (-0.04, 0.1), (-0.1, 0.125), (-0.075, 0.07)]
    K.plate(b, [tuple(top[i] + tg[i] * a + d[i] * e for i in range(3)) for a, e in fin], sd, 0.014, "bronze",
            tint=0.45, at=_pt)
    # The flippers: low on the sides behind the head, swept back and down.
    p, (tg, d, sd) = at_f(0.72)
    for s_ in (-1, 1):
        root = tuple(p[i] + sd[i] * s_ * _table(W, 0.72) * 0.85 - d[i] * _table(H, 0.72) * 0.45 for i in range(3))
        out = _norm3(tuple(sd[i] * s_ * 0.6 - d[i] * 0.8 for i in range(3)))
        nrm = _norm3(_cross3(out, tg))
        shape = [(0.0, 0.0), (0.06, 0.0), (0.02, 0.06), (-0.06, 0.11), (-0.04, 0.05)]
        K.plate(b, [tuple(root[i] + tg[i] * a + out[i] * e for i in range(3)) for a, e in shape], nrm, 0.012, "bronze",
                tint=0.45, at=_pt)
    # The flukes at the tail: across the body, swept back, notched in the middle.
    p, (tg, d, sd) = at_f(0.02)
    half = [(0.0, -0.02), (0.05, 0.0), (0.12, 0.05), (0.15, 0.09), (0.11, 0.085), (0.04, 0.055), (0.0, 0.07)]
    outline = [(a, e) for a, e in half] + [(-a, e) for a, e in reversed(half[1:-1])]
    K.plate(b, [tuple(p[i] + sd[i] * a - tg[i] * e for i in range(3)) for a, e in outline], d, 0.016, "bronze",
            tint=0.45, at=_pt)
    if b.detail:  # the eyes: inlaid, low on the head's sides behind the corner of the mouth, looking out
        p, (tg, d, sd) = at_f(0.855)
        for s_ in (-1, 1):
            e = tuple(p[i] + sd[i] * s_ * _table(W, 0.855) * 0.97 - d[i] * 0.012 for i in range(3))
            look = _norm3(tuple(sd[i] * s_ + tg[i] * 0.35 for i in range(3)))
            K.eye(b, e, look, d, 0.018, iris="ochre", lid="bronze", at=_pt)  # a painted iris (B-036: was wood)
    tip, (tg, d, sd) = at_f(1.0)
    mouth = tuple(tip[i] - tg[i] * 0.006 for i in range(3))  # from the mouth at the beak's tip, the way it points
    aimed(b, mouth, tg, (CX, CY + 0.47, BOWL_FACE), 0.02 if b.detail else 0.03, n=12 if b.detail else 5,
          sides=8 if b.detail else 4, into="bowl")


def _norm3(a):
    n = math.sqrt(sum(c * c for c in a)) or 1.0
    return tuple(c / n for c in a)


def _cross3(a, c):
    return (a[1] * c[2] - a[2] * c[1], a[2] * c[0] - a[0] * c[2], a[0] * c[1] - a[1] * c[0])


@finishing
def amphora(b, rng):
    """A big terracotta amphora with black bands, laid on a block in the bowl, tipped toward the camera, pouring
    into the bowl."""
    z0 = FLOOR
    foot = (CX, CY - 0.36, z0 + 0.14)
    tilt = math.radians(55)
    ax = (0.0, math.sin(tilt), math.cos(tilt))  # its axis from the foot to the mouth: up and toward the camera
    length = 0.9
    prof = [(0.0, 0.07), (0.08, 0.16), (0.28, 0.25), (0.5, 0.24), (0.7, 0.16), (0.8, 0.08), (0.94, 0.07), (1.0, 0.095)]
    if not b.detail:
        prof = prof[::2] + [prof[-1]]
    pts = [tuple(foot[i] + ax[i] * length * f for i in range(3)) for f, _ in prof]
    rad = [r for _, r in prof]
    b.tube_path([_pt(p) for p in pts], lambda f: t(_lerp(rad, f)), "roof_tile", sides=18 if b.detail else 8, stage=0.9,
                tint=0.55)
    # Black bands round the belly and the shoulder (the black-figure painting's frame, R-018 point 3).
    for f0, f1 in ((0.32, 0.36), (0.6, 0.63)):
        band = [tuple(foot[i] + ax[i] * length * f for i in range(3)) for f in (f0, f1)]
        rr = _lerp(rad, (f0 + f1) / 2) + 0.004
        b.tube_path([_pt(p) for p in band], t(rr), "dark_wood", sides=18 if b.detail else 8, stage=0.9, tint=0.2)
    if b.detail:
        for s_ in (-1, 1):  # the handles from shoulder to neck
            sh = tuple(foot[i] + ax[i] * length * 0.66 for i in range(3))
            nk = tuple(foot[i] + ax[i] * length * 0.88 for i in range(3))
            b.tube_path([_pt((sh[0] + 0.15 * s_, sh[1], sh[2])), _pt((sh[0] + 0.2 * s_, sh[1] + 0.06, sh[2] + 0.12)),
                         _pt((nk[0] + 0.07 * s_, nk[1], nk[2]))], t(0.022), "roof_tile", sides=6, stage=0.9, tint=0.5)
    mouth = tuple(foot[i] + ax[i] * length for i in range(3))
    # Its cradle in the bowl: a marble block under the belly.
    c0, c1 = _turn((CX - 0.14, CY - 0.38, 0)), _turn((CX + 0.14, CY - 0.04, 0))
    b.box(t(min(c0[0], c1[0])), t(min(c0[1], c1[1])), t(z0 - 0.02), t(abs(c1[0] - c0[0])), t(abs(c1[1] - c0[1])), t(0.2),
          "marble", stage=0.9, tint=0.4)
    # The pour: over the tipped lip at about 0.6 m/s, falling freely into the bowl.
    # The pour: the water leaves over the mouth's lower lip (forward and down from the axis), at 0.5 m/s along
    # the axis's lean, and falls freely into the bowl.
    below = (0.0, math.cos(tilt), -math.sin(tilt))  # in the mouth's plane, toward its lowest point
    lip = tuple(mouth[i] + below[i] * 0.07 for i in range(3))
    pts, times, speeds, _ = flight(lip, (0.0, 0.5 * math.sin(tilt), 0.0), BOWL_FACE, 8 if b.detail else 4)
    stream(b, pts, times, speeds, 0.04 if b.detail else 0.05, sides=8 if b.detail else 4, into="bowl")


def _lerp(vals, f):
    x = f * (len(vals) - 1)
    i = min(int(x), len(vals) - 2)
    return vals[i] + (vals[i + 1] - vals[i]) * (x - i)


@finishing
def plain_jet(b, rng):
    """No figure: a bronze rosette in the bowl with a jet rising and falling back into it."""
    z0 = FLOOR
    b.lathe(t(CX), t(CY), t(z0 - 0.02), [(t(0.08), 0), (t(0.06), t(0.08)), (t(0.025), t(0.12))], "bronze",
            sides=10 if b.detail else 6, stage=0.9)
    for k in range(4):
        a = k * math.pi / 2 + math.pi / 4
        jet(b, (CX, CY, z0 + 0.12), (CX + 0.4 * math.cos(a), CY + 0.4 * math.sin(a), BOWL_FACE), 0.22,
            0.012 if b.detail else 0.025, n=8 if b.detail else 4, sides=5 if b.detail else 4, into="bowl")


FIGURES = {None: plain_jet, "bowls": lion_heads, "dolphin": dolphin, "amphora": amphora}
STORIES = {"bowls": "misy: cztery przechylone misy z brązu na filarze, przelewają się do basenu",
           "dolphin": "delfin: delfin z brązu wygięty nad czaszą, strumień z pyska",
           "amphora": "amfora: marmurowa amfora przechylona na czaszy, lejąca wodę"}


def build(b, rng, story=None):
    SOURCES["basin"].clear()
    SOURCES["bowl"].clear()
    _basin(b, rng)
    _pedestal(b, rng, story)
    TURN[0] = story in ("dolphin", "amphora")  # long figures side on to the camera, or they read foreshortened
    m = b.mark()
    try:
        FIGURES[story](b, rng)
    finally:
        TURN[0] = False
    b.solid_since("figure", m, block="pedestal")  # the figure (its box; the lion's pillar, the dolphin, the amphora)
    _pools(b, story)
    # Overgrown (owner, 2026-11-28): beds of flowers round the basin, shrubs in the corners, each fountain its
    # own (the generator from its name); the front left open, paved, where the women fill their jars.
    _garden(b, rng)
    D.hydria(b, 1.55, 3.72, scale=0.6, rng=rng, z=PAVE, name="hydria 1")
    D.hydria(b, 2.42, 3.74, scale=0.55, rng=rng, z=PAVE, name="hydria 2")
    D.grass(b, rng, 16)
    b.scaffold(height=t(2.4))  # the pedestal and the bowl go up from it


# The beds round the basin (degrees, 0 east, 90 south, the camera's side): four, each with one corner of the
# plot, between a ring 6 cm off the basin's wall and 14 cm in from the plot's edge; 4-degree paths between them;
# the front (60-120) left paved. The corner's shrubs by where the corner is from the camera (it looks from the
# south-east): the near corner low, the far one tall.
BEDS = ((122, 178, 135), (182, 268, 225), (272, 358, 315), (2, 58, 45))
R_BED = R_OUT + 0.06
EDGE = 1.86  # half the plot less the bed's 14 cm


def _bed_shapes(steps=12):
    """Each bed: its convex pieces, its outline, its corner angle (the far view in fewer, longer pieces)."""
    out = []
    for a0, a1, corner in BEDS:
        angs = sorted(set([a0 + (a1 - a0) * k / steps for k in range(steps + 1)] + [corner]))
        def inner(a):
            r = math.radians(a)
            return (CX + R_BED * math.cos(r), CY + R_BED * math.sin(r))
        def outer(a):
            r = math.radians(a)
            c, s_ = math.cos(r), math.sin(r)
            k = EDGE / max(abs(c), abs(s_))
            return (CX + k * c, CY + k * s_)
        pieces = []
        for u, v in zip(angs, angs[1:]):
            poly = [inner(u), inner(v), outer(v), outer(u)]
            pieces.append(poly)
        rim = [inner(a) for a in angs] + [outer(a) for a in reversed(angs)]
        out.append((pieces, rim, corner))
    return out


TALL = {225: ("cypress", "oleander", "cypress"), 315: ("oleander", "myrtle", "cypress"),
        135: ("myrtle", "box", "oleander"), 45: ("rosemary", "box", "rosemary")}  # by the corner's place


def _garden(b, rng):
    import random
    rng = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " garden")  # the same in both views
    for (pieces, rim, corner), (a0, a1, _) in zip(_bed_shapes(12 if b.detail else 4), BEDS):
        r = math.radians(corner)
        c, s_ = math.cos(r), math.sin(r)
        ck = EDGE / max(abs(c), abs(s_))
        main = (CX + (R_BED + ck) / 2 * c, CY + (R_BED + ck) / 2 * s_)
        kind = TALL[corner][rng.randrange(3)]
        size = {"cypress": 0.42, "oleander": 0.52, "myrtle": 0.55, "box": 0.48, "rosemary": 0.5}[kind] * rng.uniform(0.9, 1.05)
        shrubs = [(main[0], main[1], size, kind)]
        # A smaller one along each side of the corner, of another kind.
        for side in (-1, 1):
            a = math.radians(min(max(corner + side * 26, a0 + 9), a1 - 9))
            ca, sa = math.cos(a), math.sin(a)
            k = EDGE / max(abs(ca), abs(sa))
            rr = (R_BED + k) / 2
            other = rng.choice([x for x in ("box", "myrtle", "rosemary") if x != kind])
            room = min(k - R_BED, 0.5) - 0.08
            at, sz = (CX + rr * ca, CY + rr * sa), room * rng.uniform(0.75, 0.95)
            if room > 0.22 and all(math.dist(at, (q[0], q[1])) > (q[2] + sz) / 2 + 0.03 for q in shrubs):
                shrubs.append((at[0], at[1], sz, other))
        colours = rng.sample(G.FLOWERS, 2)
        G.flower_bed(b, pieces, rim, PAVE, rng, colours, shrubs, name="bed %d" % corner)
