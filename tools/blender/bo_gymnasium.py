"""The gymnasium (Z:85-86; docs/gameplay/09-kultura.md; docs/STYL-BUDOWLI.md ch. 57).

Mechanics unchanged (data/buildings.json, data/building_stats.json): 3x3 by a road, 7 workers, no risk of fire, a
risk of falling down (from medium difficulty), no appeal; it sends athletes walking at random who train the people,
and, when the city has a stadium, trains competitors who walk to it. Pattern (S-008, eZeus, analysis only): one
image and a work overlay. Our own (common knowledge, no shapes taken): the palaestra's ring of loosened sand for
wrestling and boxing, dug with a pick; the exedra, a half round recess with a bench and a colonnade where onlookers
and teachers sat; the punching sack (korykos), a leather sack filled with sand or meal hung from a beam, which the
boxers struck and which swung back at them; the athletes oiled themselves from a flask (aryballos) and scraped the
oil and dust off with a bronze strigil; they washed at a basin on a stand (louterion).

Owner 2026-12-03: "przerobił bardziej na arenę walk w okręgu a obok właśnie budynek w półokręgu i wszelkie
akcesoria które już utworzyłeś". The palaestra (6 x 6 m, x east, y south, the camera from the south-east): the ring
in the middle; the exedra wrapping its north half, about the same middle, open to it and to the camera: a curved
back wall of blue-grey ashlar (culture, ch. 2), a marble bench along it, six Doric columns under a curved beam, a
half ring roof of slate-blue tiles rising from the ring to the back wall. West of the ring a wooden frame with the
punching sack, swinging as a damped pendulum (the work loop); a path from the ring to the road; the story in the
south-east corner.
"""
import math
import random

import bo_detail as D
from bo_asset import makes
from bo_detail import t

BASE = 0.3  # the exedra's floor
ARENA = (3.0, 2.95)  # the ring's middle, and the exedra's: its half ring wraps the ring's north half
ARENA_R, KERB = 1.35, 0.14
C = ARENA
FLOOR_R = (1.55, 2.85)  # the exedra's floor: a half ring
STEP_R = 1.4  # a curved step down to the ring
WALL_R = (2.5, 2.85)  # the curved back wall's inner and outer face
COL_R, COL_N, COL_RAD = 1.75, 6, 0.14  # the colonnade's circle, its columns, their radius
BEAM_R = (1.55, 1.95)
BEAM_LOW = 2.0  # the beam's underside: the columns' tops
BENCH_R = (2.12, 2.5)
ROOF_Z, ROOF_SLOPE = 2.62, 0.42  # the roof's line over the colonnade's circle, rising outward (m per m)
EAVE_R, TOP_R = 1.43, 2.95  # the roof from its eaves over the ring to its top over the back wall
PATH = (2.7, 3.3)  # the path of slabs from the ring to the road
FRAME = (0.75, 3.7, 4.9)  # the sack frame's line (x) and its posts (y north, y south)
BEAM_Z = 2.2  # the frame beam's underside: the rope's knot
LENGTH = 0.99  # from the knot to the sack's middle: a pendulum of period 2 s (T = 2 pi sqrt(L / g))
SACK = (0.15, 0.24)  # the sack's half width and half height
PERIOD = 8.0  # the loop: four swings of 2 s
AMPLITUDE = math.radians(24)  # the swing just after the blow
DAMPING = math.log(4.0) / PERIOD  # its amplitude falls to a quarter by the next blow [ZAŁOŻENIE: air and rope]
STORY = (5.0, 5.3)
STORIES = {"loutron": "louterion: marmurowa misa z wodą na żłobkowanej stopie, brązowy aryballos u jej stóp",
           "discus": "dysk: kamienny blok z brązowym dyskiem, para kamiennych hantli do skoku, stojak z trzema oszczepami",
           "oil": "oliwa: słup z kołkami, na nich aryballosy na rzemieniach i brązowe strigile, amfora oliwy na podstawie"}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def roof_line(r):
    """The roof's slope line (m) at the radius r about the exedra's middle."""
    return ROOF_Z + ROOF_SLOPE * (r - COL_R)


def under_roof(r):
    """The top of what the roof rests on (the beam, the walls) at r: under its bed (D.ROOF_BED) and a little more."""
    return roof_line(r) - D.ROOF_BED - 0.02


def _pt(c, r, a, z):
    """A point at radius r and angle a about c (a from pi, west, through 3 pi / 2, north, to 2 pi, east), in tiles."""
    return (t(c[0] + r * math.cos(a)), -t(c[1] + r * math.sin(a)), t(z))


def sector(b, c, r0, r1, a0, a1, zb, zt0, zt1, part, stage=0.1, tint=0.5, segs=2, zb1=None):
    """A block shaped as a piece of a ring about c: radii r0-r1 (m), angles a0-a1, its bottom at zb (zb1 at r1 if
    given) and its top from zt0 at r0 to zt1 at r1 (a sloping top: a wall's last course under the roof); a closed
    body, its curved sides in `segs` pieces."""
    import bo_asset as A
    zb1 = zb if zb1 is None else zb1
    angs = [a0 + (a1 - a0) * k / segs for k in range(segs + 1)]
    lo_o = [b.bm.verts.new(_pt(c, r1, a, zb1)) for a in angs]
    hi_o = [b.bm.verts.new(_pt(c, r1, a, zt1)) for a in angs]
    lo_i = [b.bm.verts.new(_pt(c, r0, a, zb)) for a in angs]
    hi_i = [b.bm.verts.new(_pt(c, r0, a, zt0)) for a in angs]
    faces = []
    for k in range(segs):
        faces.append(b.bm.faces.new((lo_o[k], lo_o[k + 1], hi_o[k + 1], hi_o[k])))
        faces.append(b.bm.faces.new((lo_i[k + 1], lo_i[k], hi_i[k], hi_i[k + 1])))
        faces.append(b.bm.faces.new((hi_i[k], hi_o[k], hi_o[k + 1], hi_i[k + 1])))
        faces.append(b.bm.faces.new((lo_i[k + 1], lo_o[k + 1], lo_o[k], lo_i[k])))
    faces.append(b.bm.faces.new((lo_i[0], lo_o[0], hi_o[0], hi_i[0])))
    faces.append(b.bm.faces.new((lo_o[-1], lo_i[-1], hi_i[-1], hi_o[-1])))
    b._tag(faces, part, stage, False, False, A.STILL, (0, 0), tint)
    return faces


def arc_solids(b, name, c, r0, r1, a0, a1, z0, z1, n, block="main"):
    """A piece of a ring (r0-r1, a0-a1) as n boxes, each round its own arc."""
    for k in range(n):
        s0, s1 = a0 + (a1 - a0) * k / n, a0 + (a1 - a0) * (k + 1) / n
        xs = [r * math.cos(a) for r in (r0, r1) for a in (s0, s1, (s0 + s1) / 2)]
        ys = [r * math.sin(a) for r in (r0, r1) for a in (s0, s1, (s0 + s1) / 2)]
        b.solid(name, t(c[0] + min(xs)), t(c[1] + min(ys)), t(z0), t(c[0] + max(xs)), t(c[1] + max(ys)), t(z1), block=block)


def exedra(b, rng):
    """The exedra, wrapping the ring's north half: a half ring floor raised 0.3 m, a curved back wall of blue-grey ashlar, a marble bench along it,
    a half ring of six Doric columns under a curved beam, a half ring roof of slate tiles rising from the court to
    the back wall; its open side, the chord, to the south: to the ring and the camera."""
    g = random.Random(b.name.replace("_lod1", "") + " exedra")
    c = C
    # The floor: a half ring of stone, a curved step down to the ring; marble paving from the step to the bench.
    f0, f1 = FLOOR_R
    n = 24 if b.detail else 10
    for i in range(n):
        a0, a1 = math.pi + math.pi * i / n, math.pi + math.pi * (i + 1) / n
        sector(b, c, f0, f1, a0, a1, 0.0, BASE, BASE, "stone", stage=0.04, tint=g.uniform(0.4, 0.6), segs=2)
        sector(b, c, STEP_R, f0 + 0.002, a0 + (0.004 / f0 if b.detail else 0), a1 - (0.004 / f0 if b.detail else 0), 0.0, 0.15,
               0.15, "stone", stage=0.06, tint=g.uniform(0.35, 0.55), segs=2)
    arc_solids(b, "exedra floor", c, f0, f1, math.pi, 2 * math.pi, 0.0, BASE, 20, block="exedra")
    arc_solids(b, "exedra step", c, STEP_R, f0, math.pi, 2 * math.pi, 0.0, 0.15, 16, block="exedra")
    if b.detail:
        for k, (r0, r1) in enumerate(((f0, f0 + 0.3), (f0 + 0.3, BENCH_R[0]))):
            n = int(math.pi * r1 / 0.6)
            for i in range(n):
                a0, a1 = math.pi + math.pi * (i + 0.5 * k) / n, math.pi + math.pi * min(n, i + 1 + 0.5 * k) / n
                gap = 0.005 / r1
                sector(b, c, r0 + 0.005, r1 - 0.005, a0 + (gap if i + k else 0), a1 - gap, BASE - 0.004, BASE + 0.012,
                       BASE + 0.012, "marble", stage=0.12, tint=g.uniform(0.45, 0.75))
            if k:  # the half block at the start of the offset row
                sector(b, c, r0 + 0.005, r1 - 0.005, math.pi, math.pi + math.pi * 0.5 / n - gap, BASE - 0.004, BASE + 0.012,
                       BASE + 0.012, "marble", stage=0.12, tint=g.uniform(0.45, 0.75))
    # The back wall in courses of ashlar, the last course sloped under the roof.
    w0, w1 = WALL_R
    top0, top1 = under_roof(w0), under_roof(w1)
    wm = (w0 + w1) / 2  # its solids in two bands, each up to the roof's underside over its outer edge
    arc_solids(b, "exedra wall", c, w0, wm, math.pi, 2 * math.pi, BASE, under_roof(wm), 32, block="exedra")
    arc_solids(b, "exedra wall", c, wm, w1, math.pi, 2 * math.pi, BASE, top1, 32, block="exedra")
    course = 0.28 if b.detail else top1
    z, row = BASE, 0
    while z < top0 - 0.01:
        z1 = min(z + course, top0)
        last = z1 >= top0 - 0.001
        n = 14 if b.detail else 8
        off = 0.5 * (row % 2)
        for i in range(n + 1):
            a0 = math.pi + math.pi * max(0.0, (i - off) / n)
            a1 = math.pi + math.pi * min(1.0, (i + 1 - off) / n)
            if a1 - a0 < 1e-4:
                continue
            gap = 0.004 / w1 if b.detail else 0.0
            sector(b, c, w0, w1, a0 + (gap if i else 0), a1 - (gap if a1 < 2 * math.pi - 1e-6 else 0), z,
                   top0 if last else z1, top1 if last else z1, "stone_cool", stage=0.1 + 0.4 * (z - BASE) / (top0 - BASE),
                   tint=g.uniform(0.4, 0.6), segs=2 if b.detail else 3)
        z, row = z1, row + 1
    if b.detail:  # a painted band on the wall's inner face under the roof: a blue ground, ochre panels
        sector(b, c, w0 - 0.006, w0 + 0.001, math.pi, 2 * math.pi, BASE + 1.95, BASE + 2.1, BASE + 2.1, "blue_paint",
               stage=0.6, segs=40)
        for i in range(24):
            a0 = math.pi + math.pi * (i + 0.2) / 24
            sector(b, c, w0 - 0.009, w0 - 0.005, a0, a0 + math.pi * 0.6 / 24, BASE + 1.98, BASE + 2.07, BASE + 2.07, "ochre",
                   stage=0.6, segs=2)
    # The wall's outer face (seen from the camera's side): a plinth of stone, marble pilasters, a cornice under the
    # roof's edge.
    sector(b, c, w1 - 0.002, w1 + 0.1, math.pi, 2 * math.pi, 0.0, 0.42, 0.42, "stone", stage=0.08, tint=0.3,
           segs=40 if b.detail else 12)
    ztop = under_roof(w1) - 0.01
    sector(b, c, w1 - 0.002, w1 + 0.12, math.pi, 2 * math.pi, ztop - 0.13, ztop, ztop, "marble", stage=0.55, tint=0.65,
           segs=40 if b.detail else 12)
    for k in range(1, 8):
        a = math.pi + math.pi * k / 8
        da = 0.13 / w1
        sector(b, c, w1 - 0.002, w1 + 0.09, a - da, a + da, 0.42, ztop - 0.13, ztop - 0.13, "marble", stage=0.5, tint=0.75,
               segs=1)
        sector(b, c, w1 - 0.002, w1 + 0.11, a - da * 1.25, a + da * 1.25, ztop - 0.25, ztop - 0.13, ztop - 0.13, "marble",
               stage=0.52, tint=0.8, segs=1)  # its capital
    # The ends of the half ring: walls along the chord from the beam to the back wall, their tops under the roof.
    for s in (-1, 1):
        xa, xb = c[0] + s * BEAM_R[0], c[0] + s * w1
        x0, x1 = min(xa, xb), max(xa, xb)
        for k in range(7):  # its solids in steps under the sloping top (the wall solid reaches 3 cm out: the ivy)
            ra, rb = BEAM_R[0] + (w1 - BEAM_R[0]) * k / 7, BEAM_R[0] + (w1 - BEAM_R[0]) * (k + 1) / 7
            pa, pb = c[0] + s * ra, c[0] + s * rb
            b.solid("exedra end", t(min(pa, pb)), t(c[1] - 0.32), t(BASE), t(max(pa, pb)), t(c[1] + 0.03), t(under_roof(rb)),
                    block="exedra")
        z, row = BASE, 0
        while z < under_roof(BEAM_R[0]) - 0.01 or row == 0:
            z1 = z + (0.28 if b.detail else 9.0)
            n = 3 if b.detail else 1
            for i in range(n):
                ra = BEAM_R[0] + (w1 - BEAM_R[0]) * (i + 0.5 * (row % 2 and i)) / n
                rb = BEAM_R[0] + (w1 - BEAM_R[0]) * (i + 1 + 0.5 * (row % 2 and i < n - 1)) / n
                ta, tb = min(z1, under_roof(ra)), min(z1, under_roof(rb))
                if ta <= z + 0.01 and tb <= z + 0.01:
                    continue
                ga = 0.003 if i else 0.0
                pa, pb = c[0] + s * (ra + ga), c[0] + s * (rb - 0.003)
                lo, hi = (pa, ta), (pb, tb)
                if pa > pb:
                    lo, hi = hi, lo
                y0, y1 = c[1] - 0.32, c[1]
                b.hexa([(t(lo[0]), t(y0), t(z)), (t(hi[0]), t(y0), t(z)), (t(lo[0]), t(y1), t(z)), (t(hi[0]), t(y1), t(z)),
                        (t(lo[0]), t(y0), t(max(z + 0.01, lo[1]))), (t(hi[0]), t(y0), t(max(z + 0.01, hi[1]))),
                        (t(lo[0]), t(y1), t(max(z + 0.01, lo[1]))), (t(hi[0]), t(y1), t(max(z + 0.01, hi[1])))],
                       "stone_cool", stage=0.1 + 0.4 * (z - BASE) / 2.5, tint=g.uniform(0.4, 0.6))
            z, row = z1, row + 1
            if z >= under_roof(w1):
                break
        # a marble anta capital on the end's face to the court, under the beam
        xc = c[0] + s * BEAM_R[0]
        b.cbox(t(min(xc - s * 0.03, xc + s * 0.1)), t(c[1] - 0.34), t(BEAM_LOW - 0.1), t(0.13), t(0.36), t(0.1), t(0.01), "marble",
               stage=0.5, tint=0.65)
    # The bench along the wall: stone, a marble seat.
    a_in = math.asin(0.34 / BENCH_R[0])
    n = 12 if b.detail else 6
    for i in range(n):
        a0 = math.pi + a_in + (math.pi - 2 * a_in) * i / n
        a1 = math.pi + a_in + (math.pi - 2 * a_in) * (i + 1) / n
        gap = 0.004 / BENCH_R[1] if b.detail else 0.0
        sector(b, c, BENCH_R[0] + 0.05, BENCH_R[1], a0 + gap, a1 - gap, BASE, BASE + 0.38, BASE + 0.38, "stone_cool", stage=0.3,
               tint=g.uniform(0.4, 0.6))
        sector(b, c, BENCH_R[0], BENCH_R[1], a0 + gap, a1 - gap, BASE + 0.38, BASE + 0.44, BASE + 0.44, "marble", stage=0.35,
               tint=g.uniform(0.55, 0.7))
    arc_solids(b, "exedra bench", c, BENCH_R[0], BENCH_R[1], math.pi + a_in, 2 * math.pi - a_in, BASE, BASE + 0.44, 8,
               block="exedra")
    # The colonnade and its curved beam with a Doric frieze on its face to the court.
    for k in range(COL_N):
        a = math.pi + math.pi * (k + 0.5) / COL_N
        D.doric_column(b, c[0] + COL_R * math.cos(a), c[1] + COL_R * math.sin(a), BASE, BEAM_LOW - BASE, radius=COL_RAD,
                       stage=0.45, group="exedra")
    b0, b1 = BEAM_R
    bm_ = (b0 + b1) / 2
    arc_solids(b, "exedra beam", c, b0, bm_, math.pi, 2 * math.pi, BEAM_LOW, under_roof(bm_), 32, block="exedra")
    arc_solids(b, "exedra beam", c, bm_, b1, math.pi, 2 * math.pi, BEAM_LOW, under_roof(b1), 32, block="exedra")
    n = 20 if b.detail else 8
    for i in range(n):
        a0, a1 = math.pi + math.pi * i / n, math.pi + math.pi * (i + 1) / n
        sector(b, c, b0, b1, a0, a1, BEAM_LOW, under_roof(b0), under_roof(b1), "stone_cool", stage=0.5, tint=g.uniform(0.45, 0.6))
    if b.detail:
        nt = 30
        for i in range(nt + 1):  # triglyphs (blue) and metopes (ochre) on the beam's face to the court
            a = math.pi + math.pi * (i + 0.5) / (nt + 1)
            da = 0.05 / b0
            sector(b, c, b0 - 0.012, b0 + 0.001, a - da, a + da, BEAM_LOW + 0.05, BEAM_LOW + 0.24, BEAM_LOW + 0.24, "blue_paint",
                   stage=0.52, segs=1)
            if i < nt:
                am = math.pi + math.pi * (i + 1) / (nt + 1)
                dm = 0.04 / b0
                sector(b, c, b0 - 0.007, b0 + 0.001, am - dm, am + dm, BEAM_LOW + 0.08, BEAM_LOW + 0.21, BEAM_LOW + 0.21, "ochre",
                       stage=0.52, segs=1)
        sector(b, c, b0 - 0.03, b0 + 0.001, math.pi, 2 * math.pi, under_roof(b0) - 0.06, under_roof(b0) - 0.003,
               under_roof(b0) - 0.003, "marble", stage=0.52, tint=0.7, segs=40)  # a marble moulding over the frieze
    half_roof(b, rng)


@D._roof_faces
def half_roof(b, rng, tiles="roof_slate"):
    """The half ring roof over the colonnade's walk: from its eaves over the court (EAVE_R) up to its top over the
    back wall (TOP_R), pan tiles laid along the slope in rows from the eaves, cover tiles over the joints, a bed
    under them, antefixes on the eaves, a marble verge on each end."""
    c = C
    s0, s1 = 0.65, 0.92
    d = 0.14 / TOP_R  # the verges stand out past the ends' walls
    A0, SPAN = math.pi - d, math.pi + 2 * d
    re, rt = EAVE_R, TOP_R
    ze, zt = roof_line(re), roof_line(rt)
    dr, dz = rt - re, zt - ze
    slope = math.hypot(dr, dz)
    nr, nz = -dz / slope, dr / slope  # the slope's normal: inward and up

    def pt(a, f, out=0.0):
        r = re + dr * f
        z = ze + dz * f
        return (c[0] + (r + nr * out) * math.cos(a), c[1] + (r + nr * out) * math.sin(a), z + nz * out)

    def nrm(a):
        return (nr * math.cos(a), nr * math.sin(a), nz)
    na, nf = (90, 19) if b.detail else (60, 13)  # as dense across as along: the check reads the four nearest
    pts = [tuple(t(v) for v in pt(A0 + SPAN * i / (na - 1), j / (nf - 1), out=0.03)) for i in range(na) for j in range(nf)]  # 3 cm out, as tiled_roof's
    b.roof_points("main", pts, depth=D.ROOF_BED * 0.5 if b.detail else 0.0)
    # The bed: a plate under the tiles from the eaves to the top, its ends closed.
    sector(b, c, re, rt, A0, A0 + SPAN, ze - 0.14, ze - 0.02 if b.detail else ze + 0.06, zt - 0.02 if b.detail else zt + 0.06,
           tiles, stage=s0, tint=0.3, segs=48 if b.detail else 16, zb1=zt - 0.14)
    if not b.detail:
        return
    exposed, tile_len = 0.3, 0.4
    rows = max(2, int(math.ceil(slope / exposed)))
    for r in range(rows):
        f0 = r * exposed / slope
        f1 = min(1.0, (r * exposed + tile_len) / slope) if r < rows - 1 else 1.0
        share = s0 + (s1 - s0) * r / rows
        rr = re + dr * (f0 + f1) / 2
        n = int(round(SPAN * rr / 0.28))
        arc = SPAN * rr / n
        rad = arc / 2 - 0.012
        lift = 0.022 * 1.2 if r else 0.0
        for k in range(n):
            a = A0 + SPAN * (k + 0.5) / n
            nv = nrm(a)
            lo, hi = pt(a, f0), pt(a, f1)
            b.shell(tuple(t(lo[i] + nv[i] * (lift + rad * 0.55)) for i in range(3)),
                    tuple(t(hi[i] + nv[i] * (rad * 0.55)) for i in range(3)), t(rad), t(0.012), nv, tiles, sides=8,
                    stage=share, tint=rng.uniform(0.3, 0.75), hollow_up=True)
        cr = min(0.06, arc * 0.3)
        for k in range(1, n):
            a = A0 + SPAN * k / n
            nv = nrm(a)
            lo, hi = pt(a, f0), pt(a, f1)
            lc = 0.022 * 1.2 + cr * 0.55
            b.shell(tuple(t(lo[i] + nv[i] * lc) for i in range(3)), tuple(t(hi[i] + nv[i] * lc) for i in range(3)), t(cr),
                    t(0.012), nv, tiles, sides=8, stage=share, tint=rng.uniform(0.2, 0.6))
    # The top edge over the back wall: a roll of the tiles' clay over the pans' upper ends.
    b.tube_path(_T([pt(A0 + SPAN * k / 60, 1.0, out=0.02) for k in range(61)]), t(0.06), tiles, sides=6, stage=s1, tint=0.25)
    # The verges: a marble board along each end of the slope, over the tiles' cut ends.
    for a in (A0, A0 + SPAN):
        lo, hi = pt(a, 0.0, out=0.02), pt(a, 1.0, out=0.02)
        b.tube_path(_T([lo, hi]), t(0.05), "marble", sides=4, stage=s1, tint=0.65)
    # Antefixes on the eaves: small upright palmette plates of terracotta-grey slate.
    n = int(round(SPAN * re / 0.28))
    for k in range(n + 1):
        a = A0 + SPAN * k / n
        p = pt(a, 0.0, out=0.06)
        tx, ty = -math.sin(a), math.cos(a)
        b.obox((t(p[0] - math.cos(a) * 0.02), t(p[1] - math.sin(a) * 0.02), t(p[2] + 0.04)), (t(tx * 0.035), t(ty * 0.035), 0),
               (t(math.cos(a) * 0.008), t(math.sin(a) * 0.008), 0), (0, 0, t(0.05)), "marble", stage=s1, tint=0.6)


def arena(b, rng):
    """South of the exedra: the ring for wrestling and boxing, a circle of loosened sand in a stone kerb, raked in
    rings, a pick (the athletes dug the ground soft before they wrestled) lying on it."""
    c = ARENA
    r_sand = ARENA_R - KERB
    h = r_sand * 0.7
    b.solid("arena", t(c[0] - h), t(c[1] - h), 0, t(c[0] + h), t(c[1] + h), t(0.09))
    arc_solids(b, "arena", c, h * 0.95, r_sand, 0.0, 2 * math.pi, 0.0, 0.09, 16)
    arc_solids(b, "arena kerb", c, r_sand, ARENA_R, 0.0, 2 * math.pi, 0.0, 0.12, 16)
    g = random.Random(b.name.replace("_lod1", "") + " arena")
    n = 18 if b.detail else 8
    for i in range(n):
        a0, a1 = 2 * math.pi * i / n, 2 * math.pi * (i + 1) / n
        gap = 0.004 / ARENA_R if b.detail else 0.0
        sector(b, c, r_sand, ARENA_R, a0 + gap, a1 - gap, 0.0, 0.12, 0.12, "stone", stage=0.2, tint=g.uniform(0.4, 0.6),
               segs=2 if b.detail else 1)
    b.lathe(t(c[0]), t(c[1]), 0, [(t(r_sand + 0.002), 0), (t(r_sand + 0.002), t(0.09)), (t(0.0), t(0.09))], "sand",
            sides=48 if b.detail else 16, stage=0.3, tint=0.55)
    if not b.detail:
        return
    for k in range(5):  # the rake's furrows, in rings
        rr = 0.22 + 0.2 * k
        pts = [(c[0] + rr * math.cos(2 * math.pi * j / 36), c[1] + rr * math.sin(2 * math.pi * j / 36) + 0.006 * math.sin(j * 1.7 + k),
                0.092) for j in range(37)]
        b.tube_path(_T(pts), t(0.008), "sand", sides=4, stage=0.9, tint=0.2)
    # The pick: an ash handle, an iron head across its end, lying on the sand in the ring's south-east.
    px, py = c[0] + 0.55, c[1] + 0.55
    b.prop("pick", t(px - 0.42), t(py - 0.14), t(0.09), t(px + 0.1), t(py + 0.14), t(0.15))
    b.log((t(px - 0.4), t(py + 0.05), t(0.11)), (t(px), t(py), t(0.11)), t(0.018), sides=8, stage=0.95, tint=0.6)
    b.tube_path(_T([(px - 0.02, py - 0.12, 0.112), (px + 0.03, py, 0.118), (px - 0.01, py + 0.12, 0.112)]), t(0.016), "iron",
                sides=6, stage=0.95)


@makes("hide")
def korykos(b, rng):
    """West of the ring (clear of the exedra's front, ch. 3 point 13b): two posts and a beam along y, the punching
    sack of leather hanging from it on a rope (group 1), swinging east and west."""
    fx, yn, ys = FRAME
    for py in (yn, ys):
        b.solid("korykos post", t(fx - 0.06), t(py - 0.06), 0, t(fx + 0.06), t(py + 0.06), t(BEAM_Z + 0.14))
        b.box(t(fx - 0.06), t(py - 0.06), 0, t(0.12), t(0.12), t(BEAM_Z + 0.14), "wood", stage=0.5, tint=0.5)
        b.lathe(t(fx), t(py), 0, [(t(0.13), 0), (t(0.11), t(0.12)), (t(0.0), t(0.13))], "stone", sides=10 if b.detail else 6,
                stage=0.45, tint=0.45)  # a stone set round its foot
    b.solid("korykos beam", t(fx - 0.06), t(yn - 0.1), t(BEAM_Z), t(fx + 0.06), t(ys + 0.1), t(BEAM_Z + 0.14))
    b.box(t(fx - 0.06), t(yn - 0.1), t(BEAM_Z), t(0.12), t(ys - yn + 0.2), t(0.14), "wood", stage=0.55, tint=0.55)
    cy = (yn + ys) / 2
    b.loop = 1 if b.detail else None
    top = BEAM_Z - LENGTH + SACK[1]  # the sack's top
    b.tube_path(_T([(fx, cy, BEAM_Z + 0.01), (fx, cy, top + 0.03)]), t(0.012), "rope", sides=6, stage=0.9, tint=0.5)
    import bo_sculpt as K
    hw, hh = SACK
    K.blob(b, (fx, cy, BEAM_Z - LENGTH), (1, 0, 0), (0, 1, 0), (0, 0, 1),
           lambda u, v, w: 1.0 / math.sqrt((u / hw) ** 2 + (v / hw) ** 2 + (w / hh) ** 2) * (1.0 + 0.04 * math.sin(6 * math.atan2(v, u))),
           "hide", rings=12 if b.detail else 5, segs=14 if b.detail else 6, stage=0.92, tint=0.5)
    if b.detail:  # its neck tied with a cord
        b.lathe(t(fx), t(cy), t(top - 0.02), [(t(0.035), 0), (t(0.04), t(0.03)), (t(0.025), t(0.06)), (t(0.0), t(0.06))], "hide",
                sides=10, stage=0.93, tint=0.4)
        b.lathe(t(fx), t(cy), t(top + 0.005), [(t(0.044), 0), (t(0.044), t(0.012)), (t(0.0), t(0.012))], "rope", sides=10,
                stage=0.93, tint=0.4)
    else:
        b.prop("korykos sack", t(fx - hw), t(cy - hw), t(BEAM_Z - LENGTH - hh), t(fx + hw), t(cy + hw), t(BEAM_Z - 0.02))
    b.loop = None


def sack_angle(time):
    """The sack's swing (radians, its bottom to the east) at `time`: struck at the bottom as the loop starts, then
    a damped pendulum, theta = A exp(-gamma t) sin(omega t), omega = sqrt(g / L)."""
    omega = math.sqrt(9.81 / LENGTH)
    tt = time % PERIOD
    return AMPLITUDE * math.exp(-DAMPING * tt) * math.sin(omega * tt)


def path(b):
    """The path of slabs from the ring's kerb to the road."""
    y0 = C[1] + ARENA_R + 0.02
    b.solid("path", t(PATH[0]), t(y0), 0, t(PATH[1]), t(5.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y0 + 0.02
    while yy < 5.6:
        for cx in (PATH[0] + g.uniform(0.02, 0.05), PATH[0] + 0.3 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.26, 0.28)), t(0.36), t(0.11), t(0.03), "stone", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.4


@makes("plant")
def court(b, rng):
    """Laurels in pots before the exedra's two ends, ivy on the west end's face, a cypress in the south-west
    corner."""
    import bo_palace as P
    P.cypress(b, rng, 0.45, 5.55, z=0.02, h=2.4)
    for s in (-1, 1):
        D.potted_plant(b, C[0] + s * 2.25, C[1] + 0.3, scale=0.55, rng=rng, name="exedra laurel %d" % s, bloom=None)
    if b.detail:
        D.ivy(b, C[0] - WALL_R[1] + 0.1, C[1], 0.8, BASE, BASE + 1.6, rng, along_x=True, out=1)


@makes("hide", "water")
@D.finishing  # the story comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """In the south-east corner (x 4.1-5.9, y 4.65-5.95), in sight of the camera."""
    sx, sy = STORY
    sides = 24 if b.detail else 8
    if name == "loutron":  # a marble basin on a fluted stem, water in it
        b.prop("louterion", t(sx - 0.42), t(sy - 0.42), 0, t(sx + 0.42), t(sy + 0.42), t(1.02))
        b.cbox(t(sx - 0.24), t(sy - 0.24), 0, t(0.48), t(0.48), t(0.12), t(0.015), "marble", stage=0.9, tint=0.6)
        b.lathe(t(sx), t(sy), t(0.12), [(t(0.12), 0), (t(0.09), t(0.08)), (t(0.07), t(0.6)), (t(0.1), t(0.68)), (t(0.0), t(0.7))],
                "marble", sides=sides, stage=0.9, tint=0.7, shape=(lambda a: 1.0 - 0.07 * abs(math.sin(10 * a))) if b.detail else None)
        b.lathe(t(sx), t(sy), t(0.8), [(t(0.0), 0), (t(0.12), 0), (t(0.3), t(0.12)), (t(0.4), t(0.2)), (t(0.41), t(0.22)),
                                       (t(0.38), t(0.22)), (t(0.28), t(0.13)), (t(0.0), t(0.12))], "marble", sides=sides + 8,
                stage=0.9, tint=0.72)
        b.lathe(t(sx), t(sy), t(0.985), [(t(0.0), 0), (t(0.355), 0), (t(0.355), t(0.004)), (t(0.0), t(0.004))], "water",
                sides=sides + 8, stage=0.95)
        if b.detail:  # an oil flask on the ground at its foot
            b.prop("aryballos", t(sx + 0.45), t(sy + 0.24), 0, t(sx + 0.59), t(sy + 0.36), t(0.12))
            b.lathe(t(sx + 0.52), t(sy + 0.3), 0, [(t(0.0), 0), (t(0.035), t(0.01)), (t(0.055), t(0.05)), (t(0.04), t(0.085)),
                                                     (t(0.015), t(0.095)), (t(0.025), t(0.11)), (t(0.0), t(0.112))], "bronze",
                    sides=12, stage=0.95, tint=0.55)
    elif name == "discus":
        # A stone block with a bronze discus on it, a pair of stone jumping weights beside, a rack of three javelins.
        b.prop("discus block", t(sx - 0.25), t(sy - 0.05), 0, t(sx + 0.25), t(sy + 0.35), t(0.55))
        b.cbox(t(sx - 0.22), t(sy - 0.02), 0, t(0.44), t(0.34), t(0.45), t(0.015), "stone", stage=0.9, tint=0.5)
        b.lathe(t(sx), t(sy + 0.15), t(0.45), [(t(0.0), 0), (t(0.11), 0), (t(0.12), t(0.012)), (t(0.11), t(0.024)),
                                              (t(0.0), t(0.03))], "bronze", sides=sides, stage=0.95, tint=0.6)
        b.prop("halteres", t(sx + 0.32), t(sy + 0.12), 0, t(sx + 0.78), t(sy + 0.45), t(0.12))
        for k, hx in enumerate((sx + 0.42, sx + 0.66)):
            b.obox((t(hx), t(sy + 0.28), t(0.05)), (t(0.08), 0.0, 0.0), (0.0, t(0.12), 0.0), (0.0, 0.0, t(0.05)), "stone",
                   stage=0.95, tint=0.35 + 0.1 * k)
        # The rack: two posts, two rails, the javelins leaning on the upper rail with their bronze points up.
        rx0, rx1, ry = sx - 0.45, sx + 0.7, sy - 0.45  # clear of the ring's kerb
        b.prop("javelin rack", t(rx0 - 0.04), t(ry - 0.04), 0, t(rx1 + 0.04), t(ry + 0.28), t(1.95))
        for px in (rx0, rx1):
            b.box(t(px - 0.03), t(ry - 0.03), 0, t(0.06), t(0.06), t(1.1), "wood", stage=0.9, tint=0.5)
        for rz in (0.35, 1.0):
            b.box(t(rx0 - 0.03), t(ry - 0.03), t(rz), t(rx1 - rx0 + 0.06), t(0.06), t(0.06), "wood", stage=0.9, tint=0.55)
        for k in range(3):
            jx = rx0 + 0.3 + 0.3 * k
            b.log((t(jx), t(ry + 0.25), t(0.0)), (t(jx + 0.04), t(ry + 0.02), t(1.85)), t(0.012), sides=6 if b.detail else 4,
                  stage=0.95, tint=0.6)
            if b.detail:
                b.tube_path(_T([(jx + 0.04, ry + 0.02, 1.85), (jx + 0.042, ry + 0.012, 1.93)]), t(0.014), "bronze", sides=6,
                            stage=0.96)
    else:  # a post with pegs: oil flasks on straps and strigils; an amphora of oil on a ring stand
        px, py = sx + 0.15, sy - 0.1
        b.prop("strigil post", t(px - 0.24), t(py - 0.1), 0, t(px + 0.24), t(py + 0.2), t(1.65))
        b.cbox(t(px - 0.06), t(py - 0.06), 0, t(0.12), t(0.12), t(1.6), t(0.01), "wood", stage=0.9, tint=0.5)
        for k, (pz, side) in enumerate(((1.35, -1), (1.35, 1), (1.0, -1), (1.0, 1))):
            hx = px + side * 0.06
            b.tube_path(_T([(hx, py + 0.06, pz), (hx + side * 0.1, py + 0.08, pz + 0.02)]), t(0.01), "wood", sides=5, stage=0.92)
            if not b.detail:
                continue
            hang = hx + side * 0.09
            if k < 2:  # an aryballos on its strap
                b.tube_path(_T([(hang, py + 0.08, pz + 0.01), (hang, py + 0.09, pz - 0.1)]), t(0.004), "hide", sides=4, stage=0.95)
                b.lathe(t(hang), t(py + 0.09), t(pz - 0.2), [(t(0.0), 0), (t(0.03), t(0.01)), (t(0.045), t(0.045)), (t(0.03), t(0.08)),
                                                             (t(0.012), t(0.09)), (t(0.0), t(0.1))], "bronze", sides=10, stage=0.95,
                        tint=0.55)
            else:  # a strigil: a bronze blade curved into a hook, hanging by its handle
                pts = [(hang, py + 0.09, pz), (hang, py + 0.09, pz - 0.12), (hang + side * 0.02, py + 0.1, pz - 0.2),
                       (hang + side * 0.06, py + 0.1, pz - 0.24), (hang + side * 0.08, py + 0.1, pz - 0.2)]
                b.tube_path(_T(pts), t(0.008), "bronze", sides=5, stage=0.95, tint=0.5)
        D.amphora(b, sx - 0.4, sy + 0.25, scale=0.75, rng=rng, name="oil jar")


def build(b, rng, story_name, room):
    exedra(b, rng)
    arena(b, rng)
    path(b)
    korykos(b, rng)
    court(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 35)
    b.scaffold(height=t(4.0))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    fx, yn, ys = FRAME
    pivot = Vector((t(fx), -t((yn + ys) / 2), t(BEAM_Z)))

    def pose(time):  # about the beam's line (y): a positive turn about Blender's y swings the sack's bottom east
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(sack_angle(time), 4, "Y") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("korykos beam",)
