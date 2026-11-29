"""Sculpted shapes for figures (owner, 2026-11-28: "the lions and the dolphin to realistic shapes"): a body whose
surface is a function of direction (a head: a base ellipsoid with the muzzle, brows, sockets and mouth added and
carved as smooth bumps), a body lofted along a curved spine through sections of their own width and height (a
dolphin), and a thin plate of some thickness (a fin). Points in metres; `at(p)` takes a point to the builder's
tiles (default t(); a turned figure passes its own). Every mesh closed, its normals made by Builder.finish."""
import math

import bo_asset as A
from bo_detail import t


def _tiles(p):
    return (t(p[0]), t(p[1]), t(p[2]))


def _v(b, at, p):
    q = at(p)
    return b.bm.verts.new((q[0], -q[1], q[2]))


def bump(x, y, z, x0, y0, z0, s):
    """A smooth bump on the unit sphere of directions, at (x0, y0, z0), `s` its spread (squared distance)."""
    return math.exp(-((x - x0) ** 2 + (y - y0) ** 2 + (z - z0) ** 2) / s)


def bump3(x, y, z, x0, y0, z0, sx, sy, sz):
    """A bump with its own spread along each axis (a wide muzzle, a long brow)."""
    return math.exp(-((x - x0) ** 2 / sx + (y - y0) ** 2 / sy + (z - z0) ** 2 / sz))


def blob(b, c, u, v, w, rfn, part, rings=14, segs=20, stage=0.9, tint=0.5, at=_tiles):
    """A closed body round c in the frame u (side), v (up), w (forward): the surface point in the direction
    (x, y, z) of the frame (a unit vector) lies rfn(x, y, z) metres from c. Poles up and down."""
    def p(x, y, z):
        r = rfn(x, y, z)
        return tuple(c[k] + (u[k] * x + v[k] * y + w[k] * z) * r for k in range(3))
    top = _v(b, at, p(0.0, 1.0, 0.0))
    bottom = _v(b, at, p(0.0, -1.0, 0.0))
    rows = []
    for i in range(1, rings):
        ph = math.pi * i / rings
        y, s = math.cos(ph), math.sin(ph)
        rows.append([_v(b, at, p(s * math.cos(2 * math.pi * j / segs), y, s * math.sin(2 * math.pi * j / segs)))
                     for j in range(segs)])
    faces = []
    for j in range(segs):
        k = (j + 1) % segs
        faces.append(b.bm.faces.new((top, rows[0][k], rows[0][j])))
        faces.append(b.bm.faces.new((bottom, rows[-1][j], rows[-1][k])))
    for r0, r1 in zip(rows, rows[1:]):
        for j in range(segs):
            k = (j + 1) % segs
            faces.append(b.bm.faces.new((r0[j], r0[k], r1[k], r1[j])))
    b._tag(faces, part, stage, False, False, A.STILL, (0, 0), tint)
    b.smooth.update(faces)  # a sculpted surface: shaded smooth
    return faces


def _norm(a):
    n = math.sqrt(sum(c * c for c in a)) or 1.0
    return tuple(c / n for c in a)


def _cross(a, c):
    return (a[1] * c[2] - a[2] * c[1], a[2] * c[0] - a[0] * c[2], a[0] * c[1] - a[1] * c[0])


def frames(spine, side):
    """Along a spine (points): the tangent and the dorsal direction (perpendicular to it and to `side`)."""
    out = []
    for k, p in enumerate(spine):
        q0, q1 = spine[max(k - 1, 0)], spine[min(k + 1, len(spine) - 1)]
        tg = _norm(tuple(q1[i] - q0[i] for i in range(3)))
        d = _norm(_cross(side, tg))
        s = _norm(_cross(tg, d))
        out.append((tg, d, s))
    return out


def loft(b, spine, side, width, height, lift, part, sides=16, stage=0.9, tint=0.5, at=_tiles):
    """A body along `spine` (points from its tail to its tip): at spine point k of n, the fraction f = k / (n - 1)
    gives its half width (across `side`), half height (along the dorsal direction) and how far its section's
    middle stands off the spine toward the back (`lift`). Closed at both ends."""
    n = len(spine)
    fr = frames(spine, side)
    rings = []
    for k, p in enumerate(spine):
        f = k / (n - 1)
        tg, d, s = fr[k]
        cen = tuple(p[i] + d[i] * lift(f) for i in range(3))
        wd, ht = max(width(f), 1e-4), max(height(f), 1e-4)
        ring = []
        for j in range(sides):
            a = 2 * math.pi * j / sides
            ring.append(_v(b, at, tuple(cen[i] + s[i] * math.cos(a) * wd + d[i] * math.sin(a) * ht for i in range(3))))
        rings.append(ring)
    faces = []
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            faces.append(b.bm.faces.new((r0[j], r0[k], r1[k], r1[j])))
    tail = _v(b, at, spine[0])
    tip = _v(b, at, tuple(spine[-1][i] + fr[-1][0][i] * 0.004 for i in range(3)))
    for j in range(sides):
        k = (j + 1) % sides
        faces.append(b.bm.faces.new((tail, rings[0][k], rings[0][j])))
        faces.append(b.bm.faces.new((tip, rings[-1][j], rings[-1][k])))
    b._tag(faces, part, stage, False, False, A.STILL, (0, 0), tint)
    b.smooth.update(faces)
    return faces, fr


def plate(b, outline, normal, thick, part, stage=0.9, tint=0.5, at=_tiles):
    """A thin plate (a fin, a fluke): `outline` (points in one plane, star-shaped about its middle) made
    `thick` across `normal`; its faces fanned from the middle, so a curved outline shows."""
    n = len(outline)
    h = thick / 2
    cx = tuple(sum(p[i] for p in outline) / n for i in range(3))
    top = [_v(b, at, tuple(p[i] + normal[i] * h for i in range(3))) for p in outline]
    bot = [_v(b, at, tuple(p[i] - normal[i] * h for i in range(3))) for p in outline]
    ct = _v(b, at, tuple(cx[i] + normal[i] * h for i in range(3)))
    cb = _v(b, at, tuple(cx[i] - normal[i] * h for i in range(3)))
    faces = []
    for j in range(n):
        k = (j + 1) % n
        faces.append(b.bm.faces.new((ct, top[j], top[k])))
        faces.append(b.bm.faces.new((cb, bot[k], bot[j])))
        faces.append(b.bm.faces.new((top[j], bot[j], bot[k], top[k])))
    b._tag(faces, part, stage, False, False, A.STILL, (0, 0), tint)
    return faces


def eye(b, c, fwd, up, size, iris="ochre", lid="bronze", at=_tiles):
    """An inlaid eye, as the ancient bronzes had them (white stone in a bronze face, a coloured iris, a dark
    pupil): an almond eyeball at c looking along `fwd`, the iris and pupil on its front, an upper lid over it
    and a smaller lower one, in the face's metal. `size` its half width (m)."""
    side = _norm(_cross(up, fwd))
    up = _norm(_cross(fwd, side))
    blob(b, c, side, up, fwd, lambda a, e, f: size / math.sqrt(a * a + (e / 0.62) ** 2 + (f / 0.55) ** 2),
         "marble", rings=8, segs=12, tint=0.78, at=at)
    front = tuple(c[i] + fwd[i] * size * 0.46 for i in range(3))
    blob(b, front, side, up, fwd, lambda a, e, f: size / math.sqrt((a / 0.46) ** 2 + (e / 0.46) ** 2 + (f / 0.12) ** 2),
         iris, rings=6, segs=12, tint=0.6, at=at)
    pupil = tuple(c[i] + fwd[i] * size * 0.53 for i in range(3))
    blob(b, pupil, side, up, fwd, lambda a, e, f: size / math.sqrt((a / 0.2) ** 2 + (e / 0.2) ** 2 + (f / 0.08) ** 2),
         "black_marble", rings=5, segs=8, tint=0.08, at=at)  # inlaid dark stone
    for top, reach, th in ((1, 0.66, 0.2), (-1, 0.5, 0.13)):  # the lids: arcs over and under the eyeball
        pts = []
        for k in range(7):
            a = math.pi * (0.06 + 0.88 * k / 6)
            x, e = math.cos(a), math.sin(a) * reach * top
            pts.append(tuple(c[i] + side[i] * x * size * 1.02 + up[i] * e * size + fwd[i] * size * 0.18 * math.sin(a)
                             for i in range(3)))
        fs = b.tube_path([at(q) for q in pts], lambda f: t(th * size * (0.45 + 0.55 * math.sin(math.pi * f))), lid,
                         sides=6, stage=0.9, tint=0.4)
        b.smooth.update(fs)


def revolve(b, base, axis, profile, part, sides=24, stage=0.9, tint=0.5, at=_tiles, top=None):
    """A body of revolution about any axis (a tilted bowl): `profile` (radius, height along the axis) from the
    bottom up, metres; the bottom capped, the top capped with `top` (a part) or left open to the profile (as
    Builder.lathe, which only stands upright). Returns its side faces and the frame (axis, u, v)."""
    ax = _norm(axis)
    ref = (0.0, 0.0, 1.0) if abs(ax[2]) < 0.9 else (1.0, 0.0, 0.0)
    u = _norm(_cross(ax, ref))
    v = _norm(_cross(ax, u))
    rings = []
    for r, h in profile:
        ring = []
        for j in range(sides):
            a = 2 * math.pi * j / sides
            ring.append(_v(b, at, tuple(base[i] + ax[i] * h + (u[i] * math.cos(a) + v[i] * math.sin(a)) * r
                                        for i in range(3))))
        rings.append(ring)
    faces = []
    for r0, r1 in zip(rings, rings[1:]):
        for j in range(sides):
            k = (j + 1) % sides
            faces.append(b.bm.faces.new((r0[j], r0[k], r1[k], r1[j])))
    bottom = b.bm.faces.new(list(reversed(rings[0])))
    cap = b.bm.faces.new(rings[-1])
    b._tag(faces + [bottom], part, stage, False, False, A.STILL, (0, 0), tint)
    b._tag([cap], top or part, stage, False, False, A.STILL, (0, 0), tint)
    b.smooth.update(faces)
    return faces, (ax, u, v)
