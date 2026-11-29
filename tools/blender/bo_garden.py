"""Gardens and fine paving for the city's ornamental buildings (fountains first; owner, 2026-11-28: "every
fountain overgrown with different shrubs and flower beds at its sides; the floor a high quality irregular
paving, the same as the better road where the area's appeal is high"). In metres from the plot's north-west
corner (y grows south), every piece whole (R-019): a paving stone a slab of stone 12 cm thick, a shrub a body
of leaves on its stems, a bed of earth in a stone curb.

The paving's look is shared with the road (game/shaders/ground.gdshader draws the same stones in the same
colours where a road's appeal is above 3): irregular slabs about 32 cm across, of limestone with a few of
blue-grey stone and marble among them, in narrow joints of mortar.
"""
import math

import bo_asset as A
from bo_detail import blossom, finishing, t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

STONE_SIZE = 0.32  # metres between the stones' middles (the road shader uses the same)
JOINT = 0.012  # each stone drawn this much in from its cell: the mortar between shows


def _clip(poly, a, b, c):
    """Keep the part of a polygon where a*x + b*y <= c."""
    out = []
    for i, p in enumerate(poly):
        q = poly[(i + 1) % len(poly)]
        fp, fq = a * p[0] + b * p[1] - c, a * q[0] + b * q[1] - c
        if fp <= 0:
            out.append(p)
        if (fp < 0) != (fq < 0) and abs(fp - fq) > 1e-12:
            s = fp / (fp - fq)
            out.append((p[0] + (q[0] - p[0]) * s, p[1] + (q[1] - p[1]) * s))
    return out


def irregular_paving(b, x0, y0, x1, y1, z, rng, skip=None, parts=("stone",) * 8 + ("stone_cool", "marble")):
    """Irregular slabs over the rectangle up to height z (a Voronoi of jittered points: each stone the ground
    nearer its point than any other), on a bed of mortar; `skip(x, y)` leaves out stones whose middle it
    covers (under a basin, under a bed). The far view: one slab."""
    b.solid("paving", t(x0), t(y0), 0, t(x1), t(y1), t(z), block="paving")
    if not b.detail:
        b.box(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(z), "stone", stage=0.05, tint=0.5)
        return
    b.box(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(z - 0.018), "mortar", stage=0.04, tint=0.45)
    nx, ny = max(1, round((x1 - x0) / STONE_SIZE)), max(1, round((y1 - y0) / STONE_SIZE))
    sx, sy = (x1 - x0) / nx, (y1 - y0) / ny
    pts = {}
    for i in range(nx):
        for j in range(ny):
            pts[(i, j)] = (x0 + (i + 0.5 + rng.uniform(-0.38, 0.38)) * sx, y0 + (j + 0.5 + rng.uniform(-0.38, 0.38)) * sy)
    for (i, j), p in sorted(pts.items()):
        if skip and skip(*p):
            continue
        cell = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        for di in (-2, -1, 0, 1, 2):
            for dj in (-2, -1, 0, 1, 2):
                q = pts.get((i + di, j + dj))
                if q is None or q == p:
                    continue
                # Nearer p than q, and the joint's half off the bisector.
                a, c_ = q[0] - p[0], q[1] - p[1]
                d = math.hypot(a, c_)
                mid = ((p[0] + q[0]) / 2, (p[1] + q[1]) / 2)
                cell = _clip(cell, a / d, c_ / d, (a * mid[0] + c_ * mid[1]) / d - JOINT / 2)
                if len(cell) < 3:
                    break
        if len(cell) < 3:
            continue
        top = z + rng.uniform(-0.004, 0.003)  # laid by hand: not one stone level with the next
        part = parts[rng.randrange(len(parts))]
        _slab(b, cell, z - 0.12, top, part, 0.06, rng.uniform(0.3, 0.75))


def _slab(b, poly, z0, z1, part, stage, tint):
    """A prism over a polygon (metres): a paving stone, a bed of earth; its top edge eased a little."""
    cx = sum(p[0] for p in poly) / len(poly)
    cy = sum(p[1] for p in poly) / len(poly)
    ease = 0.006 if b.detail else 0.0
    inner = [(p[0] + (cx - p[0]) * min(0.5, ease / max(math.dist(p, (cx, cy)), 1e-6)),
              p[1] + (cy - p[1]) * min(0.5, ease / max(math.dist(p, (cx, cy)), 1e-6))) for p in poly]
    v = lambda x, y, z: b.bm.verts.new((t(x), -t(y), t(z)))
    lo = [v(x, y, z0) for x, y in poly]
    mid = [v(x, y, z1 - ease) for x, y in poly]
    hi = [v(x, y, z1) for x, y in inner]
    n = len(poly)
    if not b.detail:  # the far view: no eased edge
        hi = mid
    faces = [b.bm.faces.new(hi), b.bm.faces.new(list(reversed(lo)))]
    for k in range(n):
        m = (k + 1) % n
        faces.append(b.bm.faces.new((lo[k], lo[m], mid[m], mid[k])))
        if b.detail:
            faces.append(b.bm.faces.new((mid[k], mid[m], hi[m], hi[k])))
    b._tag(faces, part, stage, False, False, A.STILL, (0, 0), tint)
    return faces


# Shrubs of a Greek garden, each its own shape and shade of green (the palette's `leaves` and its tint):
#   box       a clipped ball, dense and dark
#   myrtle    a loose mound of a few balls, white flowers
#   oleander  upright balls on a narrow foot, red flowers
#   cypress   a narrow tall flame, very dark
#   rosemary  a low spreading mound, small pale blue flowers
SHRUBS = ("box", "myrtle", "oleander", "cypress", "rosemary")


def _ball(b, x, y, z, r, h, rng, tint, sides):
    ph = rng.uniform(0, 6.28)
    rings = 5 if b.detail else 3
    prof = []
    for k in range(rings + 1):
        f = k / rings
        a = math.pi * f
        prof.append((t(max(r * math.sin(a), r * 0.12)), t(h * (1 - math.cos(a)) / 2)))
    b.lathe(t(x), t(y), t(z), prof, "leaves", sides=sides, stage=0.95, tint=tint,
            shape=(lambda q: 1.0 + 0.13 * math.sin(3 * q + ph) * math.sin(5 * q + 2 * ph)) if b.detail else None)


@makes("plant")
@finishing
def shrub(b, x, y, z, size, kind, rng, name="shrub"):
    """A shrub standing on the ground (or a bed) at z; `size` about its width in metres."""
    r = size / 2
    tall = {"cypress": 3.6, "oleander": 1.5, "box": 0.9, "myrtle": 0.85, "rosemary": 0.55}[kind] * size
    b.prop(name, t(x - r), t(y - r), t(z), t(x + r), t(y + r), t(z + tall))
    sides = 10 if b.detail else 6
    if kind == "cypress":
        prof = [(0.25, 0.0), (0.42, 0.12), (0.5, 0.3), (0.44, 0.55), (0.3, 0.8), (0.08, 1.0)]
        if not b.detail:
            prof = prof[::2] + [prof[-1]]
        ph = rng.uniform(0, 6.28)
        b.lathe(t(x), t(y), t(z), [(t(r * a * 2), t(tall * c)) for a, c in prof], "leaves", sides=sides, stage=0.95,
                tint=0.12, shape=(lambda q: 1.0 + 0.1 * math.sin(4 * q + ph)) if b.detail else None)
        return
    if kind == "box":
        _ball(b, x, y, z, r, tall, rng, 0.2, sides)
        return
    blobs = {"myrtle": 4, "oleander": 3, "rosemary": 5}[kind]
    if not b.detail:
        blobs = 2
    tint = {"myrtle": 0.45, "oleander": 0.35, "rosemary": 0.7}[kind]
    tops = []
    for k in range(blobs):
        a = 2 * math.pi * k / blobs + rng.uniform(-0.4, 0.4)
        off = r * (0.35 if kind != "oleander" else 0.25)
        br = r * (0.62 if kind != "rosemary" else 0.55) * rng.uniform(0.85, 1.05)
        bz = z + (tall - 2 * br) * rng.uniform(0.3, 1.0) * (1.0 if kind == "oleander" else 0.25)
        bx, by = x + off * math.cos(a), y + off * math.sin(a)
        _ball(b, bx, by, bz, br, min(tall - (bz - z), 2 * br), rng, tint * rng.uniform(0.85, 1.15), sides)
        tops.append((bx, by, bz, br))
    if kind == "oleander":  # its stems from the ground to the balls
        for bx, by, bz, br in tops:
            b.tube_path([(t(x), t(y), t(z)), (t(bx), t(by), t(bz + br * 0.4))], t(0.015), "bark", sides=4, stage=0.94)
    colour = {"myrtle": "flower_white", "oleander": "flower_red", "rosemary": "flower_white"}[kind]
    n = (10 if kind != "rosemary" else 14) if b.detail else 0
    for k in range(n):
        bx, by, bz, br = tops[k % len(tops)]
        a, e = rng.uniform(0, 6.28), rng.uniform(0.25, 1.2)
        p = (bx + br * 0.96 * math.cos(a) * math.sin(e + 0.35), by + br * 0.96 * math.sin(a) * math.sin(e + 0.35),
             bz + br * (1 - math.cos(e)) + br * 0.1)
        blossom(b, p, 0.035 if kind != "rosemary" else 0.022, colour, stage=0.96, tint=rng.uniform(0.4, 0.8))


FLOWERS = ("flower_red", "flower_yellow", "flower_white")


@makes("plant")
@finishing
def flower_bed(b, pieces, rim, z, rng, colours, shrubs=(), name="bed"):
    """A raised bed of earth in a curb of small stones on the paving (z the paving's top). `pieces`: convex
    polygons (metres) that make the bed (a bed round a basin is concave; each piece is drawn alone, a concave
    face would not show); `rim`: its outline, the curb runs along it. Flowers in `colours` over the earth, the
    shrubs (x, y, size, kind) planted in it. Each piece a solid the shrubs stand on."""
    soil = z + 0.09
    for k, poly in enumerate(pieces):
        _slab(b, poly, z - 0.12, soil, "dark_wood", 0.93, 0.25)  # the earth (the palette's dark brown)
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        b.solid("%s %d" % (name, k + 1), t(min(xs)), t(min(ys)), 0, t(max(xs)), t(max(ys)), t(soil), block="bed")
    n = len(rim)
    for k in range(n):  # the curb: a stone along each edge of the outline
        p, q = rim[k], rim[(k + 1) % n]
        L = math.dist(p, q)
        if L < 0.02:
            continue
        ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        cx, cy = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        b.obox((t(cx), t(cy), t(z + 0.06)), (t(ux * (L / 2 - 0.004)), t(uy * (L / 2 - 0.004)), 0),
               (t(-uy * 0.03), t(ux * 0.03), 0), (0, 0, t(0.06)), "stone", stage=0.92, tint=rng.uniform(0.3, 0.6))
    # Flowers over the earth, off the curb and the shrubs: a jittered grid over each piece; from afar a layer of
    # their colours over the earth, piece by piece.
    step = 0.14
    placed = 0
    for k, poly in enumerate(pieces if not b.detail else ()):
        _slab(b, poly, soil - 0.01, soil + 0.07, colours[k // 3 % len(colours)] if k % 3 == 1 else "leaves", 0.96,
              0.55 if k % 3 == 1 else 0.35)  # mostly the leaves' green, a patch of the flowers' colour
    for poly in (pieces if b.detail else ()):
        xs, ys = [p[0] for p in poly], [p[1] for p in poly]
        for i in range(int((max(xs) - min(xs)) / step) + 1):
            for j in range(int((max(ys) - min(ys)) / step) + 1):
                x = min(xs) + (i + 0.5) * step + rng.uniform(-0.03, 0.03)
                y = min(ys) + (j + 0.5) * step + rng.uniform(-0.03, 0.03)
                if not _inside_margin(poly, x, y, 0.0) or _near_rim(rim, x, y) < 0.07 \
                        or any(math.dist((x, y), (sx, sy)) < size / 2 + 0.04 for sx, sy, size, _ in shrubs):
                    continue
                _flower(b, x, y, soil, colours[placed % len(colours)], rng)
                # Its box (owner, 2026-11-29: every collision), where it fits: clear of the boxes already there
                # and of the shrubs' to come; a flower without one stands within its neighbour's reach.
                box = (t(x - 0.035), t(y - 0.035), t(soil), t(x + 0.035), t(y + 0.035), t(soil + 0.21))
                clear = [(t(sx - size / 2), t(sy - size / 2), t(soil), t(sx + size / 2), t(sy + size / 2), t(soil + 1))
                         for sx, sy, size, _ in shrubs] + [o for _, o in b.props]
                if not any(all(box[i] < o[i + 3] - 0.004 and o[i] < box[i + 3] - 0.004 for i in range(3)) for o in clear):
                    b.prop("flower %.2f %.2f" % (x, y), *box)
                placed += 1
    for k, (sx, sy, size, kind) in enumerate(shrubs):
        shrub(b, sx, sy, soil, size, kind, rng, name="%s shrub %d" % (name, k + 1))


def _near_rim(rim, x, y):
    best = 1e9
    for k in range(len(rim)):
        p, q = rim[k], rim[(k + 1) % len(rim)]
        d = (q[0] - p[0], q[1] - p[1])
        dd = d[0] ** 2 + d[1] ** 2 or 1e-12
        f = min(1.0, max(0.0, ((x - p[0]) * d[0] + (y - p[1]) * d[1]) / dd))
        best = min(best, math.dist((x, y), (p[0] + d[0] * f, p[1] + d[1] * f)))
    return best


def _inside_margin(poly, x, y, m):
    """(x, y) inside the polygon and at least m from its edges (either winding)."""
    n = len(poly)
    area = sum(poly[k][0] * poly[(k + 1) % n][1] - poly[(k + 1) % n][0] * poly[k][1] for k in range(n))
    sign = 1 if area > 0 else -1
    for k in range(n):
        p, q = poly[k], poly[(k + 1) % n]
        L = math.dist(p, q)
        if L < 1e-9:
            continue
        c = ((q[0] - p[0]) * (y - p[1]) - (q[1] - p[1]) * (x - p[0])) / L * sign
        if c < m:
            return False
    return True


def _flower(b, x, y, z, colour, rng):
    """A flowering plant: a tuft of leaves, two or three flowers over it; the far view a dab of its colour."""
    if not b.detail:
        b.lathe(t(x), t(y), t(z), [(t(0.07), 0), (t(0.09), t(0.08)), (t(0.03), t(0.15))], colour, sides=5, stage=0.96,
                tint=0.55)
        return
    for k in range(4):
        a = 2 * math.pi * k / 4 + rng.uniform(-0.4, 0.4)
        tip = (x + 0.07 * math.cos(a), y + 0.07 * math.sin(a), z + rng.uniform(0.07, 0.12))
        b.strand((t(x), t(y), t(z)), tuple(t(v) for v in tip), t(0.045), "leaves", stage=0.95, tint=rng.uniform(0.3, 0.8))
    for k in range(rng.randint(2, 3)):
        a = rng.uniform(0, 6.28)
        p = (x + 0.03 * math.cos(a), y + 0.03 * math.sin(a), z + rng.uniform(0.12, 0.18))
        b.strand((t(x), t(y), t(z)), tuple(t(v) for v in p), t(0.012), "leaves", stage=0.95, tint=0.4)
        blossom(b, p, 0.03, colour, stage=0.96, tint=rng.uniform(0.4, 0.8))
