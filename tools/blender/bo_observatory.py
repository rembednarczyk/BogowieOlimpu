"""The observatory (Atlantis; P:10-11, docs/gameplay/; docs/STYL-BUDOWLI.md ch. 41).

Mechanics unchanged (data/building_stats.json, data/buildings.json): 5x5 tiles by a road, 18 workers, no fire risk;
its astronomers walk the streets (the science of astronomy); Apollo sanctifies it.
Pattern (owner 2026-12-01: "Obserwatorium przerabiasz w stylu załącznika", a picture of a round two-tiered
observatory, analysed, not copied): a round building on a stepped round podium, a colonnade round its lower drum
under a ring roof of sea-blue tiles, the drum rising above as an upper storey, an instrument for the stars on its top,
a garden round it. Our own: the Atlantean look of ch. 6 (orichalc on the edges, the door and the instrument, roof
tiles in sea turquoise, waves for ornament, rounded shapes, water close by) and an armillary sphere (the rings of
the heavens round a small globe; common knowledge: the ancient astronomers' instrument) turning while it is manned.

The plot 10 x 10 m, the building's middle at (5, 5): a podium of three round steps (r 4.3 m, 0.6 m high); on it a
ring of 14 columns (r 3.45 m) under a ring architrave with a painted wave band, a ring roof of turquoise tiles from
the architrave up to the drum; the drum of marble ashlar (r 2.3 m) to 5.6 m with an orichalc door to the south; on it
a terrace with a parapet and the armillary sphere on its pedestal (the work loop). In the garden: cypresses behind,
a round basin of water to the south-west, the story to the south-east.
"""
import math
import random

import bo_detail as D
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

C = (5.0, 5.0)
PODIUM = ((4.3, 0.2), (4.05, 0.4), (3.8, 0.6))  # the steps: radius, top
BASE = 0.6
COLS_R, COLS_N, COL_R = 3.45, 14, 0.17
COL_TOP = 3.6
ARCH = (3.2, 3.72, COL_TOP, 3.9)  # the architrave ring: r0, r1, z0, z1
DRUM_R, DRUM_T, DRUM_TOP = 2.3, 0.35, 5.6
EAVE_R, EAVE_Z = 3.98, 3.97  # the ring roof's eaves
TOP_R, TOP_Z = 2.56, 4.8  # its upper edge, short of the drum (a corner within reach of the roof's samples is under it)
DOOR_W, DOOR_H = 1.1, 2.6
TERRACE = DRUM_TOP + 0.12
ARMILLARY_Z = TERRACE + 0.62 + 0.8  # the sphere's middle
LATITUDE = math.radians(37)  # the polar axis's tilt from the vertical (the north of the Aegean)
PERIOD = 8.0
STORIES = {"apollo": "ołtarzyk Apolla: ołtarz z lirą i wieńcem laurowym",
           "sundial": "zegar słoneczny: kamienna czasza z gnomonem na cokole",
           "globe": "globus nieba: brązowa kula z gwiazdami na trójnogu"}


def P(x, y):
    """A point of the plot (m) about the middle."""
    return C[0] + x, C[1] + y


def ring_solids(b, name, r0, r1, z0, z1, n=16, block="main"):
    """A ring (r0-r1) as n boxes, each round its own arc: no box reaches the middle or the plot's corners."""
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        xs = [r * math.cos(a) for r in (r0, r1) for a in (a0, a1, (a0 + a1) / 2)]
        ys = [r * math.sin(a) for r in (r0, r1) for a in (a0, a1, (a0 + a1) / 2)]
        b.solid(name, t(C[0] + min(xs)), t(C[1] + min(ys)), t(z0), t(C[0] + max(xs)), t(C[1] + max(ys)), t(z1), block=block)


def disc_solids(b, name, r, z0, z1, block="main"):
    """A disc as a middle box and a ring of arcs round it."""
    h = r * 0.7
    b.solid(name, t(C[0] - h), t(C[1] - h), t(z0), t(C[0] + h), t(C[1] + h), t(z1), block=block)
    ring_solids(b, name, h * 0.95, r, z0, z1, block=block)


def band(b, cx, cy, z, profile, part, sides=72, stage=0.5, tint=0.5):
    """A ring of revolution with no caps (lathe() caps its ends: a ring's would be discs over its middle): the
    profile (radius, height) in tiles, closed by repeating its first point for a solid ring, open for a strip."""
    import bo_asset as A
    rings = []
    for r, h in profile:
        rings.append([b.bm.verts.new((cx + r * math.cos(2 * math.pi * i / sides), -(cy + r * math.sin(2 * math.pi * i / sides)),
                                      z + h)) for i in range(sides)])
    faces = [b.bm.faces.new((a[i], a[(i + 1) % sides], c[(i + 1) % sides], c[i])) for a, c in zip(rings, rings[1:])
             for i in range(sides)]
    b._tag(faces, part, stage, False, False, A.STILL, (0, 0), tint)
    if profile[0] != profile[-1]:
        b.two_sided.update(faces)  # a strip: seen from both sides
    return faces


def sector(b, r0, r1, a0, a1, z0, z1, part, stage=0.1, tint=0.5, segs=2):
    """A slab shaped as a piece of a ring (a stone of a round step or a round floor): between radii r0 and r1 (m),
    angles a0 and a1, heights z0 and z1, its curved sides in `segs` pieces; a closed body."""
    import bo_asset as A
    cx, cy = C
    def v(r, a, z):
        return b.bm.verts.new((t(cx + r * math.cos(a)), -t(cy + r * math.sin(a)), t(z)))
    angs = [a0 + (a1 - a0) * k / segs for k in range(segs + 1)]
    lo_o = [v(r1, a, z0) for a in angs]
    hi_o = [v(r1, a, z1) for a in angs]
    lo_i = [v(r0, a, z0) for a in angs]
    hi_i = [v(r0, a, z1) for a in angs]
    faces = []
    for k in range(segs):
        faces.append(b.bm.faces.new((lo_o[k], lo_o[k + 1], hi_o[k + 1], hi_o[k])))  # the outer face
        faces.append(b.bm.faces.new((lo_i[k + 1], lo_i[k], hi_i[k], hi_i[k + 1])))  # the inner face
        faces.append(b.bm.faces.new((hi_i[k], hi_o[k], hi_o[k + 1], hi_i[k + 1])))  # the top
        faces.append(b.bm.faces.new((lo_i[k + 1], lo_o[k + 1], lo_o[k], lo_i[k])))  # the bottom
    faces.append(b.bm.faces.new((lo_i[0], lo_o[0], hi_o[0], hi_i[0])))
    faces.append(b.bm.faces.new((lo_o[-1], lo_i[-1], hi_i[-1], hi_o[-1])))
    b._tag(faces, part, stage, False, False, A.STILL, (0, 0), tint)
    return faces


def podium(b, rng):
    """Three round steps of dressed stone, each a ring of slabs; the top paved in marble."""
    z0 = 0.0
    for k, (r, z1) in enumerate(PODIUM):
        disc_solids(b, "podium", r, 0.0, z1)
        if b.detail:
            n = int(2 * math.pi * r / 0.9)
            for i in range(n):  # the step's slabs, each a little apart (the joints show)
                a0, a1 = 2 * math.pi * (i + 0.5 * (k % 2)) / n, 2 * math.pi * (i + 1 + 0.5 * (k % 2)) / n
                gap = 0.006 / r
                sector(b, r - 0.5, r, a0 + gap, a1 - gap, z0, z1, "stone_cool", stage=0.05 + 0.02 * k, tint=rng.uniform(0.35, 0.65))
            b.lathe(t(C[0]), t(C[1]), t(z0), [(t(r - 0.5), 0), (t(r - 0.5), t(z1 - z0 - 0.004)), (t(0.0), t(z1 - z0 - 0.004))],
                    "stone_cool", sides=48, stage=0.05 + 0.02 * k, tint=0.4)  # the core under the slabs
        else:
            b.lathe(t(C[0]), t(C[1]), t(z0), [(t(r), 0), (t(r), t(z1 - z0)), (t(0.0), t(z1 - z0))], "stone_cool", sides=24,
                    stage=0.05 + 0.02 * k, tint=0.5)
        z0 = z1
    if b.detail:  # the marble paving of the colonnade's floor, in rings
        for k, (r0, r1) in enumerate(((DRUM_R - 0.05, 3.0), (3.0, 3.8))):
            n = int(2 * math.pi * r1 / 0.7)
            for i in range(n):
                a0, a1 = 2 * math.pi * (i + 0.5 * k) / n, 2 * math.pi * (i + 1 + 0.5 * k) / n
                gap = 0.005 / r1
                sector(b, r0 + 0.005, r1 - 0.005, a0 + gap, a1 - gap, BASE - 0.004, BASE + 0.012, "marble", stage=0.12,
                       tint=rng.uniform(0.45, 0.75))


def column(b, x, y, z, h, r, rng):
    """An Atlantean column of marble: a round base, a smooth shaft with a little swelling, an orichalc ring at its
    neck, a rounded capital and its abacus."""
    b.solid("column", t(x - r * 1.45), t(y - r * 1.45), t(z), t(x + r * 1.45), t(y + r * 1.45), t(z + h))
    if not b.detail:
        b.column(t(x), t(y), t(z), t(r), t(h * 0.92), "marble", sides=8, stage=0.4)
        b.box(t(x - r * 1.35), t(y - r * 1.35), t(z + h * 0.92), t(r * 2.7), t(r * 2.7), t(h * 0.08), "marble", stage=0.4)
        return
    b.lathe(t(x), t(y), t(z), [(t(r * 1.4), 0), (t(r * 1.4), t(0.05)), (t(r * 1.25), t(0.1)), (t(r * 1.1), t(0.13)),
                               (t(r * 1.0), t(0.15))], "marble", sides=24, stage=0.38, tint=0.55)
    shaft = [(t(r * (1.0 - 0.14 * f + 0.04 * math.sin(math.pi * f))), t(0.15 + (h * 0.8 - 0.15) * f)) for f in
             [i / 8 for i in range(9)]]
    b.lathe(t(x), t(y), t(z), [(t(r), t(0.15))] + shaft[1:], "marble", sides=24, stage=0.4, tint=rng.uniform(0.5, 0.7))
    b.lathe(t(x), t(y), t(z + h * 0.8), [(t(r * 0.9), 0), (t(r * 0.95), t(0.02)), (t(r * 0.95), t(0.06)), (t(r * 0.88), t(0.08))],
            "orichalc", sides=20, stage=0.42, tint=0.55)  # the neck ring
    b.lathe(t(x), t(y), t(z + h * 0.8 + 0.08), [(t(r * 0.88), 0), (t(r * 1.05), t(0.08)), (t(r * 1.32), t(0.2)),
                                               (t(r * 1.35), t(h * 0.2 - 0.12))], "marble", sides=24, stage=0.42, tint=0.6)
    b.box(t(x - r * 1.45), t(y - r * 1.45), t(z + h - 0.08), t(r * 2.9), t(r * 2.9), t(0.08), "marble", stage=0.44, tint=0.6)


def colonnade(b, rng):
    """The 14 columns, the ring architrave on them with its band of painted waves and its cornice, the ceiling of
    boards from the architrave to the drum."""
    for k in range(COLS_N):
        a = 2 * math.pi * (k + 0.5) / COLS_N  # no column on the door's line (south)
        x, y = P(COLS_R * math.cos(a), COLS_R * math.sin(a))
        column(b, x, y, BASE, COL_TOP - BASE, COL_R, rng)
    r0, r1, z0, z1 = ARCH
    ring_solids(b, "architrave", r0, r1, z0, z1)
    sides = 96 if b.detail else 24
    band(b, t(C[0]), t(C[1]), t(z0), [(t(r0), 0), (t(r1), 0), (t(r1), t(z1 - z0)), (t(r0), t(z1 - z0)), (t(r0), 0)],
         "marble", sides=sides, stage=0.5, tint=0.6)
    if b.detail:  # the wave band: a sea-blue strip on the architrave's face, and waves curling on it
        band(b, t(C[0]), t(C[1]), t(z0 + 0.08), [(t(r1 + 0.003), 0), (t(r1 + 0.003), t(0.14))], "blue_paint", sides=sides,
             stage=0.52, tint=0.55)
        n = 72
        for i in range(n):
            a = 2 * math.pi * i / n
            ux, uy = math.cos(a), math.sin(a)
            pts = []
            for j in range(9):  # a wave: up its back, curling over at its crest
                f = j / 8
                ang = a + (2 * math.pi / n) * (0.1 + 0.7 * f)
                zz = z0 + 0.1 + 0.09 * math.sin(math.pi * min(1.0, f * 1.25))
                rr = r1 + 0.008
                pts.append((t(C[0] + rr * math.cos(ang)), t(C[1] + rr * math.sin(ang)), t(zz)))
            b.tube_path(pts, t(0.008), "blue_paint", sides=4, stage=0.53, caps=False)
        band(b, t(C[0]), t(C[1]), t(z1 - 0.06), [(t(r1), 0), (t(r1 + 0.07), t(0.03)), (t(r1 + 0.07), t(0.06)), (t(r1), t(0.06)),
                                                (t(r1), 0)], "marble", sides=sides, stage=0.54, tint=0.65)  # the cornice's lip
    disc = [(t(DRUM_R - 0.02), 0), (t(r0 + 0.02), 0), (t(r0 + 0.02), t(0.06)), (t(DRUM_R - 0.02), t(0.06)), (t(DRUM_R - 0.02), 0)]
    band(b, t(C[0]), t(C[1]), t(z1 - 0.12), disc, "dark_wood", sides=sides, stage=0.55, tint=0.45)  # the ceiling
    ring_solids(b, "ceiling", DRUM_R, r0, z1 - 0.12, z1 - 0.06)


def drum(b, rng):
    """The drum of marble ashlar, course on course, the joints offset; the door to the south with its orichalc
    leaves and marble jambs; an orichalc coping round its top."""
    disc_solids(b, "drum", DRUM_R, BASE, DRUM_TOP)
    r_out, r_in = DRUM_R, DRUM_R - DRUM_T
    door_half = (DOOR_W / 2) / r_out
    if not b.detail:
        b.lathe(t(C[0]), t(C[1]), t(BASE), [(t(r_out), 0), (t(r_out), t(DRUM_TOP - BASE)), (t(0.0), t(DRUM_TOP - BASE))],
                "marble", sides=24, stage=0.3, tint=0.55)
    else:
        b.lathe(t(C[0]), t(C[1]), t(BASE), [(t(r_in + 0.03), 0), (t(r_in + 0.03), t(DRUM_TOP - BASE)),
                                            (t(0.0), t(DRUM_TOP - BASE))], "mortar", sides=48, stage=0.3, tint=0.45)  # the core behind
        # the blocks (the joints show it), behind the door's leaves too
        courses = 17
        ch = (DRUM_TOP - BASE) / courses
        n = 24
        for k in range(courses):
            z0 = BASE + k * ch
            for i in range(n):
                a0 = 2 * math.pi * (i + 0.5 * (k % 2)) / n + math.pi / 2
                a1 = a0 + 2 * math.pi / n
                am = (a0 + a1) / 2
                da = math.atan2(math.sin(am - math.pi / 2), math.cos(am - math.pi / 2))
                if z0 < BASE + DOOR_H and abs(da) < door_half + math.pi / n:
                    continue  # the door's opening (its lintel over it)
                half = r_out * math.sin((a1 - a0) / 2) - 0.005
                rm = r_out - DRUM_T / 2
                cx, cy = P(math.cos(am) * rm, math.sin(am) * rm)
                b.obox((t(cx), t(cy), t(z0 + ch / 2)), (t(-math.sin(am) * half), t(math.cos(am) * half), 0),
                       (t(math.cos(am) * DRUM_T / 2), t(math.sin(am) * DRUM_T / 2), 0), (0, 0, t(ch / 2 - 0.004)),
                       "marble", stage=0.2 + 0.4 * k / courses, tint=rng.uniform(0.45, 0.75))
    # The door: marble jambs and lintel, two orichalc leaves set back in the wall, a threshold.
    dx, dy = P(0, r_out - DRUM_T / 2)
    jw = 0.14
    for s in (-1, 1):
        b.box(t(C[0] + s * (DOOR_W / 2 + jw / 2) - jw / 2), t(C[1] + r_in - 0.02), t(BASE), t(jw), t(DRUM_T + 0.06),
              t(DOOR_H), "marble", stage=0.3, tint=0.7)
    b.box(t(C[0] - DOOR_W / 2 - jw), t(C[1] + r_in - 0.02), t(BASE + DOOR_H), t(DOOR_W + 2 * jw), t(DRUM_T + 0.06),
          t(0.26), "marble", stage=0.4, tint=0.7)  # the lintel
    for s in (-1, 1):
        b.box(t(C[0] + (s - 1) * DOOR_W / 4 + 0.006), t(C[1] + r_in + 0.1), t(BASE + 0.03), t(DOOR_W / 2 - 0.012),
              t(0.05), t(DOOR_H - 0.03), "orichalc", stage=0.85, tint=0.5)
        if b.detail:  # the leaves' panels and their studs
            for zz in (0.5, 1.4, 2.2):
                b.box(t(C[0] + (s - 1) * DOOR_W / 4 + 0.08), t(C[1] + r_in + 0.15), t(BASE + zz), t(DOOR_W / 2 - 0.16),
                      t(0.015), t(0.5 if zz < 2 else 0.3), "orichalc", stage=0.86, tint=0.75)
    b.box(t(C[0] - DOOR_W / 2), t(C[1] + r_in - 0.02), t(BASE), t(DOOR_W), t(DRUM_T + 0.06), t(0.03), "marble", stage=0.3)
    # The top: a frieze of waves on a sea-blue band under an orichalc coping.
    if b.detail:
        band(b, t(C[0]), t(C[1]), t(DRUM_TOP - 0.42), [(t(r_out + 0.003), 0), (t(r_out + 0.003), t(0.16))], "blue_paint",
             sides=72, stage=0.62, tint=0.5)
    band(b, t(C[0]), t(C[1]), t(DRUM_TOP - 0.06), [(t(r_out - 0.02), 0), (t(r_out + 0.05), 0), (t(r_out + 0.06), t(0.06)),
                                                  (t(r_out - 0.02), t(0.06)), (t(r_out - 0.02), 0)], "orichalc",
         sides=72 if b.detail else 16, stage=0.63, tint=0.6)


@D._roof_faces
def ring_roof(b, rng, cx, cy, r_out, z_out, r_in, z_in, tiles="roof_turquoise", stage=(0.66, 0.9), bow=0.06, dome=False):
    """A ring roof of tiles round a drum (owner 2026-12-01: the observatory; STYL-BUDOWLI ch. 41): from its eaves
    (r_out, z_out) up to (r_in, z_in), short of the drum's wall (its samples' reach). Its slope bows down a little
    (`bow`, m). Pan tiles laid radially in rows from the eaves, each as wide as its circle's share there, cover tiles
    over the joints, a bed 14 cm under it, a flashing ring from its top to the drum, shell antefixes of orichalc on
    the eaves, the rafters' ends under them. Its samples are registered as the roof (roof_points). `dome` (the
    museum, a negative bow swelling up): the bed follows the curve and each row of tiles lies along it, not along
    the cone (the cone's bed showed between the tiles)."""
    s0, s1 = stage
    dr, dz = r_out - r_in, z_in - z_out
    slope = math.hypot(dr, dz)
    nrm_r, nrm_z = dz / slope, dr / slope  # the normal: out (radially) and up

    def pt(a, f, out=0.0):
        r = r_out - dr * f
        z = z_out + dz * f - bow * math.sin(math.pi * f)
        return (cx + (r + nrm_r * out) * math.cos(a), cy + (r + nrm_r * out) * math.sin(a), z + nrm_z * out)

    def nrm_f(f):
        if not dome:
            return nrm_r, nrm_z
        tz = dz - bow * math.pi * math.cos(math.pi * f)
        ln = math.hypot(tz, dr)
        return tz / ln, dr / ln

    def nrm(a, f=0.5):
        nr, nz = nrm_f(f)
        return (nr * math.cos(a), nr * math.sin(a), nz)
    na, nf = (160, 9) if b.detail else (120, 4)  # the far view as dense round: its reach short of the drum
    pts = [tuple(t(v) for v in pt(2 * math.pi * i / na, j / (nf - 1))) for i in range(na) for j in range(nf)]
    b.roof_points("main", pts, depth=0.11 * 0.5 if b.detail else 0.0)
    if not b.detail:  # the far view: the cone's plates, as thick as the tiles stand
        prof = [(t(r_out + 0.09), t(z_out + 0.06)), (t(r_in + dr * 0.5), t(z_out + dz * 0.5 - bow + 0.08)), (t(r_in), t(z_in + 0.1)),
                (t(r_in - 0.3), t(z_in + 0.1)), (t(r_in), t(z_in - 0.06)), (t(r_out - 0.12), t(z_out - 0.17)),
                (t(r_out + 0.09), t(z_out - 0.17)), (t(r_out + 0.09), t(z_out + 0.06))]  # down to the rafters' ends and
        # up to the antefixes' tops, as the close view's eaves
        band(b, t(cx), t(cy), 0, [(p[0], p[1]) for p in prof], tiles, sides=24, stage=s0, tint=0.5)
        return
    exposed, tile_len = 0.3, 0.4
    rows = max(2, int(math.ceil(slope / exposed)))
    n = int(round(2 * math.pi * r_out / 0.3))
    if dome:
        bed = []
        for i in range(13):
            f = i / 12
            nr, nz = nrm_f(f)
            bed.append((t(r_out - dr * f - 0.14 * nr), t(z_out + dz * f - bow * math.sin(math.pi * f) - 0.14 * nz)))
    else:
        bed = [(t(r_out - 0.02), t(z_out - 0.14)), (t(r_in - 0.02), t(z_in - 0.14))]
    band(b, t(cx), t(cy), 0, bed, tiles, sides=n, stage=s0, tint=__import__("bo_asset").FILL_TINT)  # the bed
    for r in range(rows):
        f0 = r * exposed / slope
        f1 = min(1.0, (r * exposed + tile_len) / slope) if r < rows - 1 else 1.0
        share = s0 + (s1 - s0) * r / rows
        rr = r_out - dr * (f0 + f1) / 2
        arc = 2 * math.pi * rr / n
        rad = arc / 2 - 0.012
        lift = 0.022 * 1.2 if r else 0.0
        for c in range(n):
            a = 2 * math.pi * (c + 0.5) / n
            nv = nrm(a, (f0 + f1) / 2)
            lo, hi = pt(a, f0), pt(a, f1)
            low = tuple(t(lo[i] + nv[i] * (lift + rad * 0.55)) for i in range(3))
            high = tuple(t(hi[i] + nv[i] * (rad * 0.55)) for i in range(3))
            b.shell(low, high, t(rad), t(0.012), nv, tiles, sides=8, stage=share, tint=rng.uniform(0.3, 0.75), hollow_up=True)
        cr = min(0.07, arc * 0.3)
        for c in range(n):
            a = 2 * math.pi * c / n
            nv = nrm(a, (f0 + f1) / 2)
            lo, hi = pt(a, f0), pt(a, f1)
            lift_c = 0.022 * 1.2 + cr * 0.55
            b.shell(tuple(t(lo[i] + nv[i] * lift_c) for i in range(3)), tuple(t(hi[i] + nv[i] * lift_c) for i in range(3)),
                    t(cr), t(0.012), nv, tiles, sides=8, stage=share, tint=rng.uniform(0.2, 0.6))
    # The flashing ring from the top row to the drum, in the tiles' colour, dark.
    band(b, t(cx), t(cy), 0, [(t(r_in + 0.12), t(z_in + 0.05)), (t(r_in - 0.02), t(z_in + 0.13)),
                              (t(r_in - 0.27), t(z_in + 0.13)), (t(r_in - 0.27), t(z_in + 0.06)), (t(r_in + 0.12), t(z_in + 0.05))],
         tiles, sides=n, stage=s1, tint=0.15)
    # Shell antefixes on every second cover tile at the eaves, and the rafters' ends under them.
    for c in range(0, n, 2):
        a = 2 * math.pi * c / n
        nv = nrm(a, 0.0)
        base = pt(a, 0.0, out=0.05)
        tx, ty = -math.sin(a), math.cos(a)
        for k in range(5):  # the shell's ribs, fanned up from its hinge
            g = math.radians(-60 + 30 * k)
            ux, uy, uz = tx * math.sin(g), ty * math.sin(g), math.cos(g)
            ln = 0.07 + 0.015 * (2 - abs(k - 2))
            cen = (base[0] + ux * ln / 2 + math.cos(a) * 0.01, base[1] + uy * ln / 2 + math.sin(a) * 0.01, base[2] + uz * ln / 2)
            b.obox(tuple(t(v) for v in cen), (t(ux * ln / 2), t(uy * ln / 2), t(uz * ln / 2)),
                   (t(tx * math.cos(g) * 0.014), t(ty * math.cos(g) * 0.014), t(-math.sin(g) * 0.014)),
                   (t(math.cos(a) * 0.008), t(math.sin(a) * 0.008), 0), "orichalc", stage=s1, tint=0.6)
        p = pt(a, 0.03)
        b.obox((t(p[0] - nv[0] * 0.09), t(p[1] - nv[1] * 0.09), t(p[2] - 0.08)), (t(tx * 0.025), t(ty * 0.025), 0),
               (t(math.cos(a) * 0.05), t(math.sin(a) * 0.05), 0), (0, 0, t(0.025)), "dark_wood", stage=s0)  # a rafter's end


def terrace(b, rng):
    """The drum's top: a marble floor, a parapet of short balusters under an orichalc rail, the pedestal."""
    disc_solids(b, "terrace", DRUM_R, DRUM_TOP, TERRACE)
    b.lathe(t(C[0]), t(C[1]), t(DRUM_TOP), [(t(DRUM_R - 0.02), 0), (t(DRUM_R - 0.02), t(TERRACE - DRUM_TOP)), (t(0.0), t(TERRACE - DRUM_TOP))],
            "marble", sides=72 if b.detail else 16, stage=0.62, tint=0.65)
    pr0, pr1, ph = DRUM_R - 0.2, DRUM_R - 0.04, 0.55
    ring_solids(b, "parapet", pr0, pr1, TERRACE, TERRACE + ph)
    band(b, t(C[0]), t(C[1]), t(TERRACE), [(t(pr0), 0), (t(pr1), 0), (t(pr1), t(0.1)), (t(pr0), t(0.1)), (t(pr0), 0)],
         "marble", sides=72 if b.detail else 16, stage=0.64, tint=0.6)
    if b.detail:
        n = 40
        for i in range(n):
            a = 2 * math.pi * i / n
            x, y = P((pr0 + pr1) / 2 * math.cos(a), (pr0 + pr1) / 2 * math.sin(a))
            b.lathe(t(x), t(y), t(TERRACE + 0.1), [(t(0.035), 0), (t(0.05), t(0.12)), (t(0.03), t(0.26)), (t(0.045), t(0.33)),
                                                   (t(0.035), t(0.37))], "marble", sides=8, stage=0.65, tint=0.65)
    else:
        band(b, t(C[0]), t(C[1]), t(TERRACE + 0.1), [(t(pr1 - 0.04), 0), (t(pr1 - 0.04), t(0.37)), (t(pr0 + 0.04), t(0.37)),
                                                     (t(pr0 + 0.04), 0), (t(pr1 - 0.04), 0)], "marble", sides=16, stage=0.65)
    band(b, t(C[0]), t(C[1]), t(TERRACE + 0.47), [(t(pr0 - 0.01), 0), (t(pr1 + 0.01), 0), (t(pr1 + 0.01), t(0.08)),
                                                  (t(pr0 - 0.01), t(0.08)), (t(pr0 - 0.01), 0)], "orichalc",
         sides=72 if b.detail else 16, stage=0.66, tint=0.6)


def armillary(b, rng):
    """The armillary sphere on its pedestal: a fixed horizon ring on four legs and a fixed meridian ring; inside
    them, turning about the polar axis (group 1 of the work loop), the equator, the ecliptic and the colure with
    the polar rod, round a small globe of the earth."""
    cz = ARMILLARY_Z
    b.prop("armillary", t(C[0] - 0.95), t(C[1] - 0.95), t(TERRACE), t(C[0] + 0.95), t(C[1] + 0.95), t(cz + 0.95))
    b.lathe(t(C[0]), t(C[1]), t(TERRACE), [(t(0.32), 0), (t(0.32), t(0.08)), (t(0.22), t(0.14)), (t(0.18), t(0.5)),
                                          (t(0.26), t(0.56)), (t(0.26), t(0.62)), (t(0.0), t(0.62))], "marble",
            sides=24 if b.detail else 8, stage=0.9, tint=0.65)
    sides = 8 if b.detail else 4
    seg = 64 if b.detail else 20

    def ring(centre, e1, e2, r, part="orichalc", rad=0.022):
        pts = [tuple(t(centre[k] + r * (math.cos(2 * math.pi * i / seg) * e1[k] + math.sin(2 * math.pi * i / seg) * e2[k]))
                     for k in range(3)) for i in range(seg + 1)]
        b.tube_path(pts, t(rad), part, sides=sides, stage=0.93, tint=0.6, caps=False)
    c = (C[0], C[1], cz)
    top = TERRACE + 0.62
    for k in range(4):  # the legs from the pedestal's top out to the horizon ring
        a = math.pi / 4 + k * math.pi / 2
        b.tube_path([(t(C[0] + 0.18 * math.cos(a)), t(C[1] + 0.18 * math.sin(a)), t(top)),
                     (t(C[0] + 0.55 * math.cos(a)), t(C[1] + 0.55 * math.sin(a)), t(cz - 0.35)),
                     (t(C[0] + 0.84 * math.cos(a)), t(C[1] + 0.84 * math.sin(a)), t(cz))], t(0.02), "orichalc", sides=sides,
                    stage=0.92, tint=0.55)
    ring(c, (1, 0, 0), (0, 1, 0), 0.86, rad=0.028)  # the horizon
    ring(c, (0, 1, 0), (0, 0, 1), 0.82, rad=0.026)  # the meridian (north-south)
    # The turning rings about the polar axis: tilted in the meridian's plane, its north end up toward -y.
    ax = (0.0, -math.sin(LATITUDE), math.cos(LATITUDE))
    e1 = (1.0, 0.0, 0.0)
    e2 = (0.0, math.cos(LATITUDE), math.sin(LATITUDE))  # with e1, the equator's plane (perpendicular to the axis)
    if b.detail:
        b.loop = 1
    ring(c, e1, e2, 0.74)  # the equator
    eps = math.radians(23.4)
    e2b = tuple(e2[k] * math.cos(eps) + ax[k] * math.sin(eps) for k in range(3))
    ring(c, e1, e2b, 0.7, rad=0.03)  # the ecliptic, broader
    ring(c, e2, ax, 0.78, rad=0.018)  # the colure through the poles
    b.tube_path([tuple(t(c[k] - ax[k] * 0.8) for k in range(3)), tuple(t(c[k] + ax[k] * 0.8) for k in range(3))], t(0.016),
                "orichalc", sides=sides, stage=0.93)
    b.loop = None
    b.lathe(t(C[0]), t(C[1]), t(cz - 0.12), [(t(0.0), 0), (t(0.08), t(0.025)), (t(0.12), t(0.12)), (t(0.08), t(0.215)),
                                            (t(0.0), t(0.24))], "bronze", sides=16 if b.detail else 6, stage=0.94, tint=0.4)


@makes("plant", "water")
def garden(b, rng):
    """Cypresses in the back corners, a round basin of water in the south-west corner with an orichalc shell
    spouting into it."""
    for x, y in ((0.95, 0.95), (9.05, 0.95), (0.62, 2.25), (9.38, 2.25)):
        b.prop("cypress %.1f %.1f" % (x, y), t(x - 0.37), t(y - 0.37), 0, t(x + 0.37), t(y + 0.37), t(3.4))
        b.log((t(x), t(y), 0), (t(x), t(y), t(0.5)), t(0.08), sides=8 if b.detail else 4, stage=0.96, tint=0.4)
        prof = [(0.0, 0.3), (0.34, 0.6), (0.36, 1.3), (0.28, 2.2), (0.14, 2.9), (0.0, 3.3)]
        b.lathe(t(x), t(y), 0, [(t(r * (1.0 if b.detail else 1.04)), t(h)) for r, h in prof], "leaves", sides=14 if b.detail else 10, stage=0.97,
                tint=rng.uniform(0.25, 0.45), shape=(lambda a, s=rng.uniform(0, 6): 1.0 + 0.08 * math.sin(5 * a + s)) if b.detail else None)
    for k, (x, y, r) in enumerate(((2.3, 0.45, 0.42), (7.7, 0.45, 0.42), (2.45, 9.6, 0.34), (7.55, 9.6, 0.34))):  # shrubs of box and myrtle round the podium's foot
        b.prop("shrub %d" % k, t(x - r), t(y - r), 0, t(x + r), t(y + r), t(r * 1.3))
        b.lathe(t(x), t(y), 0, [(t(r * 0.7), 0), (t(r), t(r * 0.45)), (t(r * 0.8), t(r * 1.0)), (t(0.0), t(r * 1.25))], "leaves",
                sides=14 if b.detail else 8, stage=0.97, tint=rng.uniform(0.3, 0.55),
                shape=(lambda a, s=rng.uniform(0, 6): 1.0 + 0.1 * math.sin(6 * a + s)) if b.detail else None, smooth=3 if b.detail else 0)
    bx, by, br = 1.05, 8.95, 0.62
    b.solid("basin", t(bx - br), t(by - br), 0, t(bx + br), t(by + br), t(0.42))
    b.lathe(t(bx), t(by), 0, [(t(br), 0), (t(br), t(0.42)), (t(br - 0.1), t(0.42)), (t(br - 0.1), t(0.1)), (t(0.0), t(0.1))],
            "stone_cool", sides=32 if b.detail else 10, stage=0.9, tint=0.55)
    b.lathe(t(bx), t(by), t(0.1), [(t(br - 0.1), 0), (t(br - 0.1), t(0.24)), (t(0.0), t(0.24))], "water",
            sides=32 if b.detail else 10, stage=0.95)
    if b.detail:  # a shell of orichalc on a short marble post at its back, water falling from it
        b.prop("shell spout", t(bx - 0.12), t(by - br - 0.02), t(0.42), t(bx + 0.12), t(by - br + 0.2), t(0.95))
        b.lathe(t(bx), t(by - br + 0.06), t(0.42), [(t(0.05), 0), (t(0.05), t(0.36)), (t(0.0), t(0.36))], "marble",
                sides=8, stage=0.95)
        K.revolve(b, (bx, by - br + 0.1, 0.83), (0.0, 1.0, -0.5), [(0.0, 0.0), (0.1, 0.02), (0.11, 0.05), (0.0, 0.06)],
                  "orichalc", sides=12, stage=0.96, tint=0.6)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("plant")
def story(b, rng, name):
    """The south-east corner (x 8.3-9.6, y 8.3-9.6)."""
    sx, sy = 8.95, 8.95
    if name == "apollo":  # an altar of Apollo, a lyre and a laurel wreath laid on it
        import bo_growers as GR
        GR._altar(b, sx - 0.25, sy - 0.18)
        b.prop("lyre", t(sx - 0.2), t(sy - 0.1), t(0.78), t(sx + 0.2), t(sy + 0.08), t(1.2))
        for s in (-1, 1):  # its arms curving up from the sound box, the cross bar, the strings
            b.tube_path([(t(sx + s * 0.06), t(sy - 0.02), t(0.84)), (t(sx + s * 0.13), t(sy - 0.02), t(1.0)),
                         (t(sx + s * 0.1), t(sy - 0.02), t(1.16))], t(0.012), "orichalc", sides=6, stage=0.95)
        b.lathe(t(sx), t(sy - 0.02), t(0.78), [(t(0.09), 0), (t(0.1), t(0.04)), (t(0.08), t(0.07)), (t(0.0), t(0.07))],
                "dark_wood", sides=10, stage=0.95, tint=0.5)
        b.box(t(sx - 0.11), t(sy - 0.03), t(1.12), t(0.22), t(0.02), t(0.02), "dark_wood", stage=0.95)
        for k in range(5):
            b.box(t(sx - 0.045 + k * 0.022), t(sy - 0.022), t(0.85), t(0.003), t(0.003), t(0.28), "rope", stage=0.96)
        pts = [(t(sx + 0.12 * math.cos(2 * math.pi * i / 16)), t(sy + 0.1 + 0.06 * math.sin(2 * math.pi * i / 16)), t(0.8))
               for i in range(17)]
        b.tube_path(pts, t(0.02), "leaves", sides=6, stage=0.97, caps=False)  # the laurel wreath
    elif name == "sundial":  # a hollowed stone bowl on a pedestal, the hours cut in it, a bronze gnomon
        b.prop("sundial", t(sx - 0.35), t(sy - 0.35), 0, t(sx + 0.35), t(sy + 0.35), t(1.25))
        b.lathe(t(sx), t(sy), 0, [(t(0.3), 0), (t(0.3), t(0.1)), (t(0.16), t(0.16)), (t(0.14), t(0.75)), (t(0.26), t(0.82))],
                "marble", sides=24 if b.detail else 8, stage=0.95, tint=0.6)
        K.revolve(b, (sx, sy, 0.82), (0.0, 0.35, 0.94), [(0.0, 0.0), (0.27, 0.0), (0.3, 0.12), (0.3, 0.3), (0.26, 0.3),
                                                          (0.24, 0.12), (0.0, 0.08)], "marble", sides=24 if b.detail else 8,
                  stage=0.95, tint=0.7)
        b.tube_path([(t(sx), t(sy - 0.05), t(0.92)), (t(sx), t(sy - 0.22), t(1.18))], t(0.01), "bronze", sides=6, stage=0.96)
    else:  # a celestial globe of bronze on a tripod, its stars of orichalc
        b.prop("star globe", t(sx - 0.4), t(sy - 0.4), 0, t(sx + 0.4), t(sy + 0.4), t(1.45))
        for k in range(3):
            a = 2 * math.pi * k / 3 + 0.3
            b.tube_path([(t(sx + 0.32 * math.cos(a)), t(sy + 0.32 * math.sin(a)), t(0.026)), (t(sx + 0.12 * math.cos(a)),
                         t(sy + 0.12 * math.sin(a)), t(0.8))], t(0.025), "orichalc", sides=6, stage=0.94)
        b.lathe(t(sx), t(sy), t(0.78), [(t(0.0), 0), (t(0.15), t(0.02)), (t(0.15), t(0.05)), (t(0.0), t(0.05))], "bronze",
                sides=12, stage=0.94)
        K.blob(b, (sx, sy, 1.12), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.3, "bronze", rings=10 if b.detail else 6,
               segs=14 if b.detail else 10, stage=0.95, tint=0.35)
        if b.detail:
            g = random.Random(b.name + " stars")
            for _ in range(40):
                u, v = g.uniform(0, 2 * math.pi), math.acos(g.uniform(-0.9, 1.0))
                p = (sx + 0.302 * math.sin(v) * math.cos(u), sy + 0.302 * math.sin(v) * math.sin(u), 1.12 + 0.302 * math.cos(v))
                b.obox(tuple(t(q) for q in p), (t(0.01), 0, 0), (0, t(0.01), 0), (0, 0, t(0.01)), "orichalc", stage=0.96)


@D.finishing  # what is brought in comes last when it is built (STYL-BUDOWLI ch. 3 point 13)
def pots(b, rng):
    """Potted laurels on the podium at the door, either side of its line."""
    for x in (4.05, 5.95):
        D.potted_plant(b, x, C[1] + 3.6, scale=0.55, rng=rng, z=BASE, name="laurel %.2f" % x)


def build(b, rng, story_name):
    podium(b, rng)
    drum(b, rng)
    colonnade(b, rng)
    ring_roof(b, rng, C[0], C[1], EAVE_R, EAVE_Z, TOP_R, TOP_Z)
    terrace(b, rng)
    armillary(b, rng)
    garden(b, rng)
    pots(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 30)
    b.scaffold(height=t(7.0))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    centre = Vector((t(C[0]), -t(C[1]), t(ARMILLARY_Z)))
    axis = Vector((0.0, math.sin(LATITUDE), math.cos(LATITUDE)))  # the polar axis in Blender's frame (y flipped)

    def pose(time):
        a = 2 * math.pi * (time % PERIOD) / PERIOD  # once round the heavens a loop
        return {1: Matrix.Translation(centre) @ Matrix.Rotation(a, 4, axis) @ Matrix.Translation(-centre)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("armillary",)
