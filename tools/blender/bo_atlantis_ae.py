"""The city's Atlantean decorations (data/building_stats.json, aesthetics, culture atlantean; docs/STYL-BUDOWLI.md
ch. 73): a bird basin, a short and a tall obelisk, a water garden, a shell garden and a sundial. No workers, no
roof (ch. 2), no work loop (ch. 15 point 1); their water moves while the city lives (boot.gd ALWAYS_WORKING).

Mechanics unchanged (sizes and appeal from data/building_stats.json): bird basin, short and tall obelisk 1 x 1;
water garden, shell garden, sundial 2 x 2.
Pattern: docs/ASSETY.md ("Ozdoby atlantydzkie"), the categories and sizes only (R-002, R-017). The look of Atlantis
from ch. 6: white marble, sea turquoise, orichalc on the crowns and edges, shells, corals, waves and spirals,
water near everything, softer rounder shapes than the Greek ones. Our own shapes (common knowledge): bird basins on
a stem, obelisks with a metal-capped pyramidion, scallop and conch shells, hemispherical and flat sundials of the
ancients (the hemicyclium; the gnomon's shadow on hour lines).

Each in metres from the plot's north-west corner (y grows south, the camera's side), built whole (R-019). Stories
(ch. 5) in STORIES per building.
"""
import math
import random

import bo_detail as D
import bo_garden as G
import bo_sculpt as K
from bo_asset import makes
from bo_detail import finishing, t

PAVE = 0.12  # the paving's top (bo_garden.irregular_paving)
# The paving of Atlantis: blue-grey stone and white marble with turquoise slabs among them (ch. 6).
PARTS = ("stone_cool",) * 4 + ("marble",) * 3 + ("teal_stone", "stone", "stone")

STORIES = {
    "bird_bath": {"doves": "gołębie: dwa marmurowe gołębie na brzegu czaszy na turkusowej nóżce",
                  "shells": "muszle: trzy muszle z orichalku u stóp nóżki",
                  "flowers": "kwiaty: czasza w okrągłej rabacie kwiatów"},
    "short_obelisk": {"waves": "fale: biały obelisk z pasem malowanych fal, szczyt z orichalku",
                      "sun": "słońce: turkusowy obelisk z tarczą słońca z orichalku",
                      "coral": "koral: obelisk z czarnego marmuru, u stóp krzaki korali"},
    "tall_obelisk": {"marble": "marmurowy: wysoki biały obelisk w pierścieniach z orichalku",
                     "teal": "turkusowy: obelisk z turkusowego kamienia, krawędzie z orichalku",
                     "spiral": "spirala: biały obelisk owinięty spiralą z orichalku"},
    "water_park": {"jets": "strugi: prostokątny basen, w którym trzy pary strug przeskakują nad wodą",
                   "cascade": "kaskada: trzy okrągłe misy jedna nad drugą, woda spływa z misy do misy",
                   "lilies": "lilie: okrągły basen z grzybieniami, woda leje się z muszli z orichalku"},
    "shell_garden": {"scallop": "przegrzebek: wielka muszla z orichalku na cokole pośrodku piasku",
                     "conch": "trąbiki: dwie wielkie muszle trąbiki leżące w piasku wśród korali",
                     "pearl": "perła: otwarta wielka małża z perłą pośrodku"},
    "sundial": {"bowl": "czasza: marmurowy blok z wydrążoną półkulą i godzinami, gnomon z orichalku",
                "floor": "posadzka: wielka tarcza w posadzce z liniami godzin z orichalku i pochyłym gnomonem",
                "ring": "pierścień: pierścień z orichalku na cokole, przez środek pręt równoległy do osi nieba"},
}
NOTES = {
    "bird_bath": "poidełko dla ptaków 1 × 1: płytka czasza z wodą na smukłej nóżce, bruk Atlantydy",
    "short_obelisk": "niski obelisk 1 × 1: obelisk ok. 2 m na cokole ze stopniami, piramidion z orichalku",
    "tall_obelisk": "wysoki obelisk 1 × 1: obelisk ok. 3,6 m na cokole ze stopniami, piramidion z orichalku",
    "water_park": "park wodny 2 × 2: basen z wodą w marmurowym obrzeżu z turkusowym pasem, zieleń w narożnikach",
    "shell_garden": "ogród z muszli 2 × 2: piasek w marmurowym obrzeżu, muszle i korale, ścieżka z płyt",
    "sundial": "zegar słoneczny 2 × 2: okrągła platforma z dwóch stopni, zegar pośrodku, donice w narożnikach",
}


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def pave(b, w, rng, skip=None):
    G.irregular_paving(b, 0.0, 0.0, w, w, PAVE, rng, skip=skip, parts=PARTS)


def _disc(b, cx, cy, r, z, part, stage, tint=0.5, n=24, down=False):
    pts = [(cx + r * math.cos(2 * math.pi * k / n), cy + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    faces = []
    for k in range(n):
        p, q = pts[k], pts[(k + 1) % n]
        tri = [(t(cx), t(cy), t(z)), (t(q[0]), t(q[1]), t(z)), (t(p[0]), t(p[1]), t(z))]
        faces += b.poly(list(reversed(tri)) if down else tri, part, stage=stage, tint=tint)
    return faces


@makes("water")
def pool_face(b, cx, cy, r, z, n=24, ripples=(0, 0.0, 0.0)):
    """A round pool's water face at z (FLOW: still unless the city lives, ripples from `ripples` = (n, radius,
    angle), where streams fall in)."""
    faces = _disc(b, cx, cy, r, z, "water", 0.99, n=n)
    b.two_sided.update(faces)
    b.water(faces, pool=((t(cx), t(cy)), ripples[0], ripples[1], ripples[2]))
    return faces


def basin(b, name, cx, cy, r, z0, rim, wall=0.07, floor=None, part="marble", tint=0.6, band=True):
    """A round basin from z0 to its rim at `rim`: a turned wall of marble with a rolled lip, a turquoise band round
    its belly (ch. 6), a floor of blue-grey stone inside. A solid."""
    floor = z0 + 0.06 if floor is None else floor
    b.solid(name, t(cx - r), t(cy - r), t(z0), t(cx + r), t(cy + r), t(rim))
    sides = 32 if b.detail else 10
    b.lathe(t(cx), t(cy), t(z0), [(t(r * 0.94), 0), (t(r), t(0.03)), (t(r), t(rim - z0 - 0.03)), (t(r - 0.01), t(rim - z0)),
                                  (t(r - wall + 0.01), t(rim - z0)), (t(r - wall), t(rim - z0 - 0.03)), (t(r - wall), t(floor - z0))],
            part, sides=sides, stage=0.5, tint=tint)
    _disc(b, cx, cy, r - wall + 0.002, floor, "stone_cool", 0.48, 0.35, n=sides)
    if band and rim - z0 > 0.2:
        h = min(0.07, (rim - z0) * 0.18)
        zb = z0 + (rim - z0) * 0.55
        b.lathe(t(cx), t(cy), t(zb), [(t(r + 0.004), 0), (t(r + 0.006), t(h / 2)), (t(r + 0.004), t(h))], "teal_stone",
                sides=sides, stage=0.51, tint=0.55)


# --- small pieces ------------------------------------------------------------------------------------------------

def scallop(b, hinge, R, U, F, W, part="orichalc", tint=0.6, amax=80, back=0.012, stage=0.9):
    """A scallop shell, its hinge at `hinge` (m): its ribs fanned along W (up the shell) and U (across it), its bowl
    bulging along F (out of its face), 2 x amax degrees wide; a skin `back` thick behind its face."""
    na, nf = (32, 8) if b.detail else (10, 3)
    am = math.radians(amax)

    def pt(a, f, off=0.0):
        r = R * f
        rib = 0.035 * R * f * abs(math.cos(6.5 * a)) if b.detail else 0.0
        x, y, z = r * math.sin(a), 0.16 * R * f * (1.0 - f * 0.6) + rib + off, r * math.cos(a)
        return tuple(hinge[i] + U[i] * x + F[i] * y + W[i] * z for i in range(3))
    grid = [[pt(-am + 2 * am * i / na, 0.05 + 0.95 * j / nf) for j in range(nf + 1)] for i in range(na + 1)]
    bk = [[pt(-am + 2 * am * i / na, 0.05 + 0.95 * j / nf, -back) for j in range(nf + 1)] for i in range(na + 1)]
    faces = []
    for i in range(na):
        for j in range(nf):
            faces += b.poly(_T([grid[i][j], grid[i + 1][j], grid[i + 1][j + 1], grid[i][j + 1]]), part, stage=stage, tint=tint)
            faces += b.poly(_T([bk[i][j], bk[i][j + 1], bk[i + 1][j + 1], bk[i + 1][j]]), part, stage=stage, tint=tint - 0.08)
        faces += b.poly(_T([grid[i][nf], bk[i][nf], bk[i + 1][nf], grid[i + 1][nf]]), part, stage=stage, tint=tint)
    for i in (0, na):
        for j in range(nf):
            q = [grid[i][j], grid[i][j + 1], bk[i][j + 1], bk[i][j]]
            faces += b.poly(_T(q if i == 0 else list(reversed(q))), part, stage=stage, tint=tint)
    b.two_sided.update(faces)
    if b.detail:  # the hinge's two ears
        for s in (-1, 1):
            c = tuple(hinge[i] + U[i] * s * 0.09 * R + W[i] * 0.03 * R for i in range(3))
            K.blob(b, c, U, W, F, lambda u, v, w: 0.045 * R, part, rings=4, segs=6, stage=stage, tint=tint)


def flat_scallop(b, x, y, z, R, yaw, part="marble", tint=0.6):
    """A small scallop lying in the sand, its face up, its hinge toward `yaw`."""
    c, s = math.cos(yaw), math.sin(yaw)
    scallop(b, (x - c * R * 0.45, y - s * R * 0.45, z + 0.005), R, (-s, c, 0.0), (0.0, 0.0, 1.0), (c, s, 0.0), part=part,
            tint=tint, amax=70, back=0.006)


def conch(b, base, axis, L, part="marble", tint=0.65, rng=None):
    """A conch shell lying along `axis` (a unit vector, near level): a spindle turned about it, widest a third of the
    way from its mouth end at `base`, the whorls of its spire as a spiral ridge, knobs on its shoulder, a flared lip
    of the mouth in coral pink."""
    ax = axis
    prof = [(0.0, 0.0), (0.12 * L, 0.03 * L), (0.24 * L, 0.18 * L), (0.26 * L, 0.33 * L), (0.2 * L, 0.55 * L),
            (0.11 * L, 0.75 * L), (0.04 * L, 0.92 * L), (0.0, L)]
    K.revolve(b, base, ax, prof, part, sides=20 if b.detail else 7, stage=0.9, tint=tint)
    up = (0.0, 0.0, 1.0)
    sd = (ax[1] * up[2] - ax[2] * up[1], ax[2] * up[0] - ax[0] * up[2], ax[0] * up[1] - ax[1] * up[0])
    n = math.hypot(*sd) or 1.0
    sd = tuple(v / n for v in sd)
    up = (sd[1] * ax[2] - sd[2] * ax[1], sd[2] * ax[0] - sd[0] * ax[2], sd[0] * ax[1] - sd[1] * ax[0])

    def r_at(h):
        for (r0, h0), (r1, h1) in zip(prof, prof[1:]):
            if h0 <= h <= h1:
                return r0 + (r1 - r0) * (h - h0) / max(h1 - h0, 1e-6)
        return 0.0

    def at(h, a, out=0.0):
        r = r_at(h) + out
        return tuple(base[i] + ax[i] * h + (sd[i] * math.cos(a) + up[i] * math.sin(a)) * r for i in range(3))
    if b.detail:
        pts = [at(0.3 * L + 0.68 * L * k / 60, 2 * math.pi * 4.2 * k / 60, 0.004) for k in range(61)]
        b.tube_path(_T(pts), t(0.012 * L / 0.6), part, sides=5, stage=0.91, tint=tint - 0.15, caps=False)
        for k in range(8):  # the knobs on its shoulder
            K.blob(b, at(0.33 * L, 2 * math.pi * k / 8 + 0.3, 0.01), ax, sd, up, lambda u, v, w: 0.025 * L / 0.6, part,
                   rings=4, segs=6, stage=0.91, tint=tint - 0.05)
    # the mouth's flared lip on its side toward the camera, coral pink inside
    lip = [at(0.04 * L, math.radians(-50), 0.01 * L), at(0.04 * L, math.radians(40), 0.01 * L), at(0.25 * L, math.radians(55), 0.05 * L),
           at(0.45 * L, math.radians(30), 0.02 * L), at(0.45 * L, math.radians(-40), 0.02 * L), at(0.25 * L, math.radians(-60), 0.05 * L)]
    K.plate(b, lip, sd, 0.012, "rose_stone", stage=0.91, tint=0.6)


@makes("plant")
def coral(b, x, y, z, h, rng, part="rose_stone", name="coral"):
    """A bush of coral (ch. 6) standing in the sand: branches forking up and out from a foot, their tips rounded."""
    b.prop(name, t(x - h * 0.6), t(y - h * 0.6), t(z), t(x + h * 0.6), t(y + h * 0.6), t(z + h))
    tint = rng.uniform(0.45, 0.7)
    sides = 6 if b.detail else 4

    def grow(p, d, L, r, depth):
        q = (p[0] + d[0] * L, p[1] + d[1] * L, p[2] + d[2] * L)
        b.tube_path(_T([p, q]), t(r), part, sides=sides, stage=0.9, tint=tint)
        if depth == 0 or not b.detail:
            if b.detail:
                K.blob(b, q, (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: r * 1.2, part, rings=3, segs=5, stage=0.9, tint=tint)
            return
        for s in (-1, 1):
            a = rng.uniform(0, 6.28)
            nd = (d[0] + s * 0.5 * math.cos(a), d[1] + s * 0.5 * math.sin(a), d[2] + 0.4)
            n = math.sqrt(sum(v * v for v in nd))
            grow(q, tuple(v / n for v in nd), L * 0.75, r * 0.72, depth - 1)
    for k in range(3 if b.detail else 2):
        a = 2 * math.pi * k / 3 + rng.uniform(-0.4, 0.4)
        d = (0.3 * math.cos(a), 0.3 * math.sin(a), 0.95)
        grow((x, y, z), d, h * 0.38, h * 0.05, 3)


def dove(b, x, y, z, yaw, part="marble", tint=0.75):
    """A small dove of white marble, standing: its body an egg, its head on a short neck, its folded wings and tail
    a little lifted, its beak in orichalc."""
    c, s = math.cos(yaw), math.sin(yaw)
    f, sd, up = (c, s, 0.0), (-s, c, 0.0), (0.0, 0.0, 1.0)
    K.blob(b, (x, y, z + 0.07), f, sd, up, lambda u, v, w: 0.06 * (1.0 - 0.3 * max(0.0, u)), part, rings=8 if b.detail else 4,
           segs=10 if b.detail else 5, stage=0.95, tint=tint)
    hx, hy = x + c * 0.07, y + s * 0.07
    K.blob(b, (hx, hy, z + 0.14), f, sd, up, lambda u, v, w: 0.03, part, rings=6 if b.detail else 3, segs=8 if b.detail else 4,
           stage=0.95, tint=tint)
    K.plate(b, [(x - c * 0.05 - s * 0.03, y - s * 0.05 + c * 0.03, z + 0.08), (x - c * 0.05 + s * 0.03, y - s * 0.05 - c * 0.03, z + 0.08),
                (x - c * 0.15 + s * 0.035, y - s * 0.15 - c * 0.035, z + 0.12), (x - c * 0.15 - s * 0.035, y - s * 0.15 + c * 0.035, z + 0.12)],
            (0.0, 0.0, 1.0), 0.012, part, stage=0.95, tint=tint - 0.05)
    if b.detail:
        b.tube_path(_T([(hx + c * 0.025, hy + s * 0.025, z + 0.14), (hx + c * 0.05, hy + s * 0.05, z + 0.135)]), t(0.007),
                    "orichalc", sides=4, stage=0.96)


# --- the bird basin ----------------------------------------------------------------------------------------------

@makes("plant", "soil", "water")
def build_bird_bath(b, rng, story):
    """A shallow marble bowl of water on a slender stem on a round foot, the paving of Atlantis round it."""
    cx, cy = 1.0, 1.0
    if story == "flowers":
        rim = [(cx + 0.82 * math.cos(2 * math.pi * k / 16), cy + 0.82 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
        pave(b, 2.0, rng, skip=lambda x, y: math.dist((x, y), (cx, cy)) < 0.9)
        pieces = []
        for k in range(16):  # the bed a ring round the foot, cut in convex pieces
            a0, a1 = 2 * math.pi * k / 16, 2 * math.pi * (k + 1) / 16
            pieces.append([(cx + 0.45 * math.cos(a0), cy + 0.45 * math.sin(a0)), (cx + 0.82 * math.cos(a0), cy + 0.82 * math.sin(a0)),
                           (cx + 0.82 * math.cos(a1), cy + 0.82 * math.sin(a1)), (cx + 0.45 * math.cos(a1), cy + 0.45 * math.sin(a1))])
        G.flower_bed(b, pieces, rim, PAVE, rng, ("flower_white", "flower_yellow", "flower_red"))
    else:
        pave(b, 2.0, rng)
    z = PAVE
    b.solid("foot", t(cx - 0.3), t(cy - 0.3), t(z), t(cx + 0.3), t(cy + 0.3), t(z + 0.12))
    b.lathe(t(cx), t(cy), t(z), [(t(0.3), 0), (t(0.3), t(0.05)), (t(0.25), t(0.08)), (t(0.22), t(0.12)), (t(0.0), t(0.12))],
            "marble", sides=24 if b.detail else 8, stage=0.3, tint=0.6)
    z += 0.12
    stem = "teal_stone" if story == "doves" else "marble"
    b.solid("stem", t(cx - 0.1), t(cy - 0.1), t(z), t(cx + 0.1), t(cy + 0.1), t(z + 0.62))
    b.lathe(t(cx), t(cy), t(z), [(t(0.1), 0), (t(0.07), t(0.08)), (t(0.06), t(0.4)), (t(0.08), t(0.55)), (t(0.1), t(0.62)), (t(0.0), t(0.62))],
            stem, sides=16 if b.detail else 6, stage=0.35, tint=0.55, smooth=2 if b.detail else 0)
    z += 0.62
    rb, zr = 0.55, z + 0.12
    b.solid("bowl", t(cx - rb), t(cy - rb), t(z), t(cx + rb), t(cy + rb), t(zr))
    b.lathe(t(cx), t(cy), t(z), [(t(0.12), 0), (t(0.4), t(0.05)), (t(rb), t(0.1)), (t(rb), t(0.12)), (t(rb - 0.04), t(0.12)),
                                 (t(rb - 0.06), t(0.08)), (t(0.0), t(0.07))], "marble", sides=32 if b.detail else 10, stage=0.4,
            tint=0.65)
    if b.detail:  # a turquoise wave round its lip
        for k in range(20):
            a = 2 * math.pi * k / 20
            b.tube_path(_T([(cx + (rb + 0.004) * math.cos(a), cy + (rb + 0.004) * math.sin(a), zr - 0.06 + 0.02 * math.sin(k * 3.0)),
                            (cx + (rb + 0.004) * math.cos(a + 0.31), cy + (rb + 0.004) * math.sin(a + 0.31), zr - 0.06 + 0.02 * math.sin(k * 3.0 + 3.0))]),
                        t(0.008), "teal_stone", sides=4, stage=0.41, caps=False)
    zw = zr - 0.025
    pool_face(b, cx, cy, rb - 0.06, zw, n=24 if b.detail else 10)
    if story == "shells":  # three orichalc scallops standing round the foot, their faces out
        for k in range(3):
            a = math.pi / 2 + 2 * math.pi * k / 3
            ux, uy = math.cos(a), math.sin(a)
            m = b.mark()
            scallop(b, (cx + 0.36 * ux, cy + 0.36 * uy, PAVE), 0.3, (-uy, ux, 0.0), (ux, uy, 0.0), (0.0, 0.0, 1.0), amax=75)
            b.solid_since("shell %d" % (k + 1), m)
    if story == "doves":
        m = b.mark()
        dove(b, cx + 0.42, cy + 0.2, zr, math.pi + 0.5)
        dove(b, cx - 0.38, cy - 0.28, zr, 0.6)
        b.solid_since("doves", m)
    if story != "flowers":
        for k, (px, py) in enumerate(((0.22, 0.22), (1.78, 0.22))):
            D.potted_plant(b, px, py, scale=0.5, rng=rng, name="pot %d" % (k + 1), z=PAVE)


# --- the obelisks -----------------------------------------------------------------------------------------------

def _frustum(b, cx, cy, z0, z1, h0, h1, part, stage, tint):
    """A square shaft tapering from half width h0 at z0 to h1 at z1, its top closed."""
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for k in range(4):
        (ax, ay), (bx, by) = corners[k], corners[(k + 1) % 4]
        b.poly(_T([(cx + ax * h0, cy + ay * h0, z0), (cx + bx * h0, cy + by * h0, z0), (cx + bx * h1, cy + by * h1, z1),
                   (cx + ax * h1, cy + ay * h1, z1)]), part, stage=stage, tint=tint)
    b.poly(_T([(cx + ax * h1, cy + ay * h1, z1) for ax, ay in corners]), part, stage=stage, tint=tint)


def obelisk(b, rng, story, tall):
    cx, cy = 1.0, 1.0
    pave(b, 2.0, rng)
    z = PAVE
    for k, (a, hh) in enumerate(((0.34, 0.14), (0.46, 0.14))):  # two marble steps
        b.solid("step %d" % (k + 1), t(a), t(a), t(z), t(2 - a), t(2 - a), t(z + hh))
        b.cbox(t(a), t(a), t(z), t(2 - 2 * a), t(2 - 2 * a), t(hh), t(0.012), "marble", stage=0.2, tint=0.55 + 0.05 * k)
        z += hh
    p = 0.36  # the pedestal's half width
    ph = 0.5 if tall else 0.42
    b.solid("pedestal", t(cx - p), t(cy - p), t(z), t(cx + p), t(cy + p), t(z + ph))
    b.cbox(t(cx - p), t(cy - p), t(z), t(2 * p), t(2 * p), t(0.08), t(0.01), "marble", stage=0.25, tint=0.6)
    b.cbox(t(cx - p + 0.04), t(cy - p + 0.04), t(z + 0.08), t(2 * p - 0.08), t(2 * p - 0.08), t(ph - 0.16), t(0.01),
           "teal_stone", stage=0.27, tint=0.5)
    b.cbox(t(cx - p - 0.01), t(cy - p - 0.01), t(z + ph - 0.08), t(2 * p + 0.02), t(2 * p + 0.02), t(0.08), t(0.01), "marble",
           stage=0.29, tint=0.62)
    import bo_university as UN
    if b.detail:  # painted waves round the die, south and east
        UN.waves(b, (cx - p + 0.04, cy + p - 0.04), 2 * p - 0.08, "x", (0, 1), z + 0.12)
        UN.waves(b, (cx + p - 0.04, cy - p + 0.04), 2 * p - 0.08, "y", (1, 0), z + 0.12)
    z += ph
    H = 3.0 if tall else 1.5  # the shaft's height
    h0, h1 = (0.24, 0.16) if tall else (0.22, 0.15)
    stone = {"waves": "marble", "sun": "teal_stone", "coral": "black_marble", "marble": "marble", "teal": "teal_stone",
             "spiral": "marble"}[story]
    b.solid("shaft", t(cx - h0), t(cy - h0), t(z), t(cx + h0), t(cy + h0), t(z + H))
    _frustum(b, cx, cy, z, z + H, h0, h1, stone, 0.5, 0.55)
    zt = z + H
    m = b.mark()  # the pyramidion of orichalc and its crown
    ph_ = h1 * 1.6
    corners = [(-1, -1), (1, -1), (1, 1), (-1, 1)]
    for k in range(4):
        (ax, ay), (bx, by) = corners[k], corners[(k + 1) % 4]
        b.poly(_T([(cx + ax * h1, cy + ay * h1, zt), (cx + bx * h1, cy + by * h1, zt), (cx, cy, zt + ph_)]), "orichalc", stage=0.9,
               tint=0.6 + 0.05 * (k % 2))
    if b.detail:
        b.lathe(t(cx), t(cy), t(zt + ph_ - 0.01), [(t(0.0), 0), (t(0.035), t(0.03)), (t(0.0), t(0.07))], "orichalc", sides=10,
                stage=0.91, tint=0.7)
    b.solid_since("pyramidion", m)

    def at(f):  # the shaft's half width at f of its height
        return h0 + (h1 - h0) * f
    if story in ("waves", "marble", "teal"):  # rings of orichalc round the shaft
        fs = (0.2, 0.85) if story == "waves" else (0.12, 0.45, 0.9)
        for f in fs:
            hw = at(f) + 0.006
            zf = z + H * f
            b.cbox(t(cx - hw), t(cy - hw), t(zf), t(2 * hw), t(2 * hw), t(0.05), t(0.005), "orichalc", stage=0.6, tint=0.6)
        if story == "waves" and b.detail:
            f = 0.55
            for face, (out, along) in enumerate((((0, 1), "x"), ((1, 0), "y"))):
                hw = at(f) + 0.004
                p0 = (cx - hw, cy + hw) if along == "x" else (cx + hw, cy - hw)
                UN.waves(b, p0, 2 * hw, along, out, z + H * f)
        if story == "teal" and b.detail:  # its edges in orichalc
            for ax, ay in corners:
                b.tube_path(_T([(cx + ax * h0, cy + ay * h0, z), (cx + ax * h1, cy + ay * h1, zt)]), t(0.012), "orichalc",
                            sides=4, stage=0.61, caps=False)
    elif story == "sun":  # a sun disc of orichalc on the south face, its rays
        f = 0.62
        hw = at(f)
        sz = z + H * f
        K.revolve(b, (cx, cy + hw, sz), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.09, 0.0), (0.1, 0.012), (0.0, 0.03)], "orichalc",
                  sides=20 if b.detail else 8, stage=0.6, tint=0.65)
        if b.detail:
            for k in range(12):
                a = 2 * math.pi * k / 12
                b.tube_path(_T([(cx + 0.11 * math.cos(a), cy + hw + 0.006, sz + 0.11 * math.sin(a)),
                                (cx + 0.15 * math.cos(a), cy + hw + 0.006, sz + 0.15 * math.sin(a))]), t(0.008), "orichalc",
                            sides=4, stage=0.61)
        b.cbox(t(cx - at(0.15) - 0.006), t(cy - at(0.15) - 0.006), t(z + H * 0.15), t(2 * at(0.15) + 0.012), t(2 * at(0.15) + 0.012),
               t(0.05), t(0.005), "orichalc", stage=0.6, tint=0.6)
    elif story == "spiral":  # a spiral band of orichalc wound round it
        pts = []
        for k in range(121):
            f = 0.06 + 0.88 * k / 120
            a = 2 * math.pi * 2.5 * k / 120
            hw = at(f) + 0.008
            # round the square: a point on its perimeter by angle
            ca, sa = math.cos(a), math.sin(a)
            sc = hw / max(abs(ca), abs(sa))
            pts.append((cx + ca * sc, cy + sa * sc, z + H * f))
        b.tube_path(_T(pts), t(0.016), "orichalc", sides=6 if b.detail else 3, stage=0.6, tint=0.6, caps=False)
    if story == "coral":
        for k, (x, y) in enumerate(((0.17, 1.83), (1.83, 1.83))):
            coral(b, x, y, PAVE, 0.28, rng, name="coral %d" % (k + 1))
        b.cbox(t(cx - at(0.2) - 0.006), t(cy - at(0.2) - 0.006), t(z + H * 0.2), t(2 * at(0.2) + 0.012), t(2 * at(0.2) + 0.012),
               t(0.04), t(0.004), "orichalc", stage=0.6, tint=0.6)
    for k, (px, py) in enumerate(((0.17, 0.17), (1.83, 0.17)) + ((((0.17, 1.83), (1.83, 1.83))) if story != "coral" else ())):
        D.potted_plant(b, px, py, scale=0.48, rng=rng, name="pot %d" % (k + 1), z=PAVE)


@makes("plant", "soil")
def build_short_obelisk(b, rng, story):
    obelisk(b, rng, story, tall=False)


@makes("plant", "soil")
def build_tall_obelisk(b, rng, story):
    obelisk(b, rng, story, tall=True)


# --- the water garden -------------------------------------------------------------------------------------------

def _rim_rect(b, x0, y0, x1, y1, z0, z1, w, rng):
    """A rectangular pool's curb: four marble copings over turquoise stone, its inside floored with blue-grey stone."""
    for k, (a, c, d, e) in enumerate(((x0, y0, x1, y0 + w), (x0, y1 - w, x1, y1), (x0, y0 + w, x0 + w, y1 - w), (x1 - w, y0 + w, x1, y1 - w))):
        G._slab(b, [(a, c), (d, c), (d, e), (a, e)], z0, z1 - 0.06, "teal_stone", 0.3, rng.uniform(0.45, 0.6))
        G._slab(b, [(a - 0.01, c - 0.01), (d + 0.01, c - 0.01), (d + 0.01, e + 0.01), (a - 0.01, e + 0.01)], z1 - 0.06, z1, "marble",
                0.32, 0.62)
    G._slab(b, [(x0 + w, y0 + w), (x1 - w, y0 + w), (x1 - w, y1 - w), (x0 + w, y1 - w)], z0, z0 + 0.05, "stone_cool", 0.28, 0.35)


@makes("plant", "soil", "water")
def build_water_park(b, rng, story):
    import bo_fountain as F
    import bo_laboratory as LA
    if story == "jets":
        x0, y0, x1, y1 = 0.5, 0.9, 3.5, 3.1
        pave(b, 4.0, rng, skip=lambda x, y: x0 - 0.05 < x < x1 + 0.05 and y0 - 0.05 < y < y1 + 0.05)
        zr = PAVE + 0.36
        b.solid("pool", t(x0), t(y0), 0, t(x1), t(y1), t(zr))
        _rim_rect(b, x0, y0, x1, y1, 0.0, zr, 0.16, rng)
        zw = zr - 0.08
        faces = b.poly(_T([(x0 + 0.16, y0 + 0.16, zw), (x1 - 0.16, y0 + 0.16, zw), (x1 - 0.16, y1 - 0.16, zw), (x0 + 0.16, y1 - 0.16, zw)]),
                       "water", stage=0.99)
        b.two_sided.update(faces)
        b.water(faces, pool=((t(2.0), t(2.0)), 6, 0.8, 0.0))
        for k, x in enumerate((1.1, 2.0, 2.9)):  # from small orichalc shells on the long copings, arching over to meet
            for s, y in ((1, y0 + 0.08), (-1, y1 - 0.08)):
                import bo_refinery as RF
                RF.shell_fan(b, x, y, zr, 0.12, normal=(0, s), ribs=5)
                F.jet(b, (x, y + s * 0.1, zr + 0.05), (x + 0.0, 2.0 - s * 0.12, zw), 0.42, 0.014, n=10 if b.detail else 4,
                      sides=6 if b.detail else 3, into=None)
        for k, (x, y) in enumerate(((0.45, 0.42), (3.55, 0.42))):
            G.shrub(b, x, y, PAVE, 0.62, "box", rng, name="box %d" % (k + 1))
        for k, (x, y) in enumerate(((0.4, 3.62), (3.6, 3.62))):
            D.potted_plant(b, x, y, scale=0.55, rng=rng, name="pot %d" % (k + 1), z=PAVE)
        return
    if story == "cascade":
        pave(b, 4.0, rng, skip=lambda x, y: math.dist((x, y), (2.0, 2.4)) < 1.5)
        # The lowest a wide pool on the paving, the middle and the top bowls on stems in it, each spilling over
        # its south lip into the one under it.
        basin(b, "low pool", 2.0, 2.4, 1.45, 0.0, PAVE + 0.38, wall=0.12)
        pool_face(b, 2.0, 2.4, 1.33, PAVE + 0.32, n=36 if b.detail else 12, ripples=(1, 0.5, math.pi / 2))
        zs = PAVE + 0.32
        for name, (cy, r, top) in (("middle", (2.05, 0.7, 1.05)), ("top", (1.75, 0.38, 1.6))):
            m = b.mark()
            b.lathe(t(2.0), t(cy), t(0.06), [(t(0.12), 0), (t(0.09), t(top - 0.2 - 0.06)), (t(0.14), t(top - 0.12 - 0.06)),
                                              (t(0.0), t(top - 0.12 - 0.06))], "marble", sides=14 if b.detail else 6, stage=0.4, tint=0.6)
            b.lathe(t(2.0), t(cy), t(top - 0.12), [(t(0.14), 0), (t(r * 0.7), t(0.06)), (t(r), t(0.12)), (t(r), t(0.16)),
                                                   (t(r - 0.04), t(0.16)), (t(r - 0.06), t(0.1)), (t(0.0), t(0.1))],
                    "marble", sides=32 if b.detail else 10, stage=0.45, tint=0.65)
            if b.detail:
                b.lathe(t(2.0), t(cy), t(top + 0.0), [(t(r + 0.003), 0), (t(r + 0.004), t(0.02)), (t(r + 0.003), t(0.035))],
                        "teal_stone", sides=32, stage=0.46, tint=0.55)
            b.solid_since(name + " bowl", m)
            zw = top + 0.035
            pool_face(b, 2.0, cy, r - 0.05, zw, n=24 if b.detail else 10)
            lip = (2.0, cy + r + 0.01, top + 0.03)
            low = zs if name == "middle" else 1.05 + 0.035
            LA._pour(b, lip, (0.0, 0.32, 0.0), low, 0.02, spray=6)
        m = b.mark()  # an orichalc pine cone spouting on the top
        b.lathe(t(2.0), t(1.75), t(1.6 - 0.02), [(t(0.05), 0), (t(0.07), t(0.08)), (t(0.04), t(0.17)), (t(0.0), t(0.2))], "orichalc",
                sides=12 if b.detail else 5, stage=0.5, tint=0.6)
        b.solid_since("spout", m)
        for k, (x, y) in enumerate(((0.42, 0.42), (3.58, 0.42))):
            G.shrub(b, x, y, PAVE, 0.65, "myrtle" if k else "box", rng, name="shrub %d" % (k + 1))
        return
    # lilies: a round pool sunk in a rim, lily pads on it, the water poured from an orichalc scallop at its back
    cx, cy, r = 2.0, 2.2, 1.45
    pave(b, 4.0, rng, skip=lambda x, y: math.dist((x, y), (cx, cy)) < r + 0.05)
    basin(b, "pool", cx, cy, r, 0.0, PAVE + 0.3, wall=0.14)
    zw = PAVE + 0.24
    pool_face(b, cx, cy, r - 0.14, zw, n=36 if b.detail else 12, ripples=(1, r - 0.35, -math.pi / 2))
    m = b.mark()
    b.cbox(t(cx - 0.28), t(cy - r - 0.12), t(0.0), t(0.56), t(0.24), t(0.62), t(0.012), "marble", stage=0.5, tint=0.6)
    scallop(b, (cx, cy - r + 0.0, 0.62), 0.5, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), amax=75)
    b.solid_since("shell", m)
    LA._pour(b, (cx, cy - r + 0.12, 0.66), (0.0, 0.35, 0.0), zw, 0.02, spray=8)
    _lily_pads(b, cx, cy, r - 0.3, zw, rng)
    for k, (x, y) in enumerate(((0.4, 0.4), (3.6, 0.4))):
        G.shrub(b, x, y, PAVE, 0.62, "oleander" if k else "box", rng, name="shrub %d" % (k + 1))


@makes("plant")
@finishing
def _lily_pads(b, cx, cy, r, zw, rng):
    """Lily pads with their notch on the water, some white and pink flowers among them (in front, the camera's
    side)."""
    for k in range(9):
        a = math.radians(-10 + 200 * k / 8) + rng.uniform(-0.15, 0.15)
        rr = r * rng.uniform(0.45, 0.95)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        s = rng.uniform(0.09, 0.14)
        n0 = rng.uniform(0, 6.28)
        pts = [(x, y, zw + 0.006)] + [(x + s * math.cos(n0 + 0.35 + (2 * math.pi - 0.7) * j / 10),
                                        y + s * math.sin(n0 + 0.35 + (2 * math.pi - 0.7) * j / 10), zw + 0.006) for j in range(11)]
        faces = []
        for j in range(1, 11):
            faces += b.poly(_T([pts[0], pts[j], pts[j + 1]]), "leaves", stage=0.95, tint=rng.uniform(0.3, 0.5))
        b.two_sided.update(faces)
        if b.detail and k % 3 == 1:
            col = "flower_white" if k % 2 else "flower_red"
            for j in range(6):
                q = n0 + 2 * math.pi * j / 6
                b.tube_path(_T([(x + 0.01 * math.cos(q), y + 0.01 * math.sin(q), zw + 0.01),
                                (x + 0.04 * math.cos(q), y + 0.04 * math.sin(q), zw + 0.04)]), t(0.012), col, sides=4, stage=0.96)


# --- the shell garden --------------------------------------------------------------------------------------------

@makes("plant", "soil")
def build_shell_garden(b, rng, story):
    """A bed of white sand in a marble curb, a path of slabs to its middle from the south, shells and corals in
    the sand, the story's great shell in the middle."""
    x0, y0, x1, y1 = 0.3, 0.3, 3.7, 3.7
    pave(b, 4.0, rng, skip=lambda x, y: x0 < x < x1 and y0 < y < y1)
    zs = PAVE + 0.06
    b.solid("sand bed", t(x0), t(y0), 0, t(x1), t(y1), t(zs))
    G._slab(b, [(x0, y0), (x1, y0), (x1, y1), (x0, y1)], 0.0, zs, "sand", 0.3, 0.6)
    for k, (a, c, d, e) in enumerate(((x0, y0, x1, y0 + 0.1), (x0, y1 - 0.1, x1, y1), (x0, y0 + 0.1, x0 + 0.1, y1 - 0.1),
                                      (x1 - 0.1, y0 + 0.1, x1, y1 - 0.1))):
        b.cbox(t(a), t(c), t(zs), t(d - a), t(e - c), t(0.08), t(0.01), "marble", stage=0.3, tint=0.6)
    for k in range(4):  # stepping slabs from the south curb to the middle
        y = y1 - 0.45 - 0.42 * k
        G._slab(b, [(1.78, y - 0.16), (2.22, y - 0.16), (2.22, y + 0.16), (1.78, y + 0.16)], zs, zs + 0.03, "teal_stone" if k % 2 else "marble",
                0.35, 0.55)
    cx, cy = 2.0, 1.55
    if story == "scallop":
        m = b.mark()
        b.lathe(t(cx), t(cy), t(zs), [(t(0.5), 0), (t(0.5), t(0.12)), (t(0.42), t(0.16)), (t(0.42), t(0.36)), (t(0.48), t(0.4)),
                                      (t(0.0), t(0.4))], "marble", sides=28 if b.detail else 8, stage=0.5, tint=0.6)
        scallop(b, (cx, cy + 0.05, zs + 0.4), 1.0, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), amax=78)
        b.solid_since("great scallop", m)
    elif story == "conch":
        m = b.mark()
        conch(b, (1.15, 1.5, zs + 0.16), (0.88, -0.47, 0.0), 1.1)
        b.solid_since("conch 1", m)
        m = b.mark()
        conch(b, (2.95, 2.05, zs + 0.12), (-0.5, -0.86, 0.0), 0.8, tint=0.55)
        b.solid_since("conch 2", m)
    else:  # an open giant clam, its lower valve in the sand, its upper raised, a pearl in it
        m = b.mark()
        scallop(b, (cx, cy - 0.55, zs + 0.03), 1.0, (1.0, 0.0, 0.0), (0.0, 0.0, 1.0), (0.0, 1.0, 0.0), part="marble", tint=0.7,
                amax=72, back=0.03)
        up = (0.0, -math.cos(math.radians(62)), math.sin(math.radians(62)))
        fw = (0.0, math.sin(math.radians(62)), math.cos(math.radians(62)))
        scallop(b, (cx, cy - 0.55, zs + 0.09), 1.0, (1.0, 0.0, 0.0), fw, up, part="marble", tint=0.65, amax=72, back=0.03)
        b.solid_since("clam", m)
        m = b.mark()
        K.blob(b, (cx, cy - 0.1, zs + 0.26), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.18, "marble",
               rings=12 if b.detail else 5, segs=16 if b.detail else 6, stage=0.9, tint=0.85)
        b.solid_since("pearl", m)
    places = [(0.75, 3.1), (3.2, 3.05), (0.7, 2.25), (3.25, 0.75), (0.75, 0.7), (2.9, 3.3), (1.25, 3.3), (3.3, 1.55)]
    for k, (x, y) in enumerate(places):  # small shells in the sand
        if b.detail:
            flat_scallop(b, x + rng.uniform(-0.1, 0.1), y + rng.uniform(-0.1, 0.1), zs, rng.uniform(0.08, 0.13), rng.uniform(0, 6.28),
                         part="ochre" if k % 3 == 0 else "marble", tint=rng.uniform(0.55, 0.8))
    for k, (x, y, h) in enumerate(((0.62, 0.62, 0.55), (3.38, 0.62, 0.45), (0.62, 1.6, 0.4), (3.36, 2.6, 0.5))):
        if story == "conch" and k == 3:
            x, y = 3.36, 3.3
        coral(b, x, y, zs, h, rng, part="rose_stone" if k % 2 == 0 else "orange_clay", name="coral %d" % (k + 1))


# --- the sundial -------------------------------------------------------------------------------------------------

@makes("plant", "soil")
def build_sundial(b, rng, story):
    """A round platform of two marble steps with a turquoise ring, the dial on it by story; the gnomon of orichalc
    pointing north, its shadow's lines cut and filled with orichalc."""
    cx, cy = 2.0, 2.0
    pave(b, 4.0, rng, skip=lambda x, y: math.dist((x, y), (cx, cy)) < 1.62)
    z = PAVE
    for k, r in enumerate((1.62, 1.38)):
        hh = 0.16
        b.solid("step %d" % (k + 1), t(cx - r), t(cy - r), t(0.0 if k == 0 else z), t(cx + r), t(cy + r), t(z + hh))
        b.lathe(t(cx), t(cy), t(0.0 if k == 0 else z), [(t(r), 0), (t(r), t(z + hh - (0.0 if k == 0 else z))), (t(0.0), t(z + hh - (0.0 if k == 0 else z)))],
                "marble", sides=40 if b.detail else 12, stage=0.2 + 0.05 * k, tint=0.55 + 0.05 * k)
        z += hh
    n = 40 if b.detail else 12
    for k in range(n):  # a ring of turquoise slabs let into the top
        a0, a1 = 2 * math.pi * k / n + 0.004, 2 * math.pi * (k + 1) / n - 0.004
        G._slab(b, [(cx + r_ * math.cos(a), cy + r_ * math.sin(a)) for a, r_ in ((a0, 1.06), (a1, 1.06), (a1, 1.2), (a0, 1.2))],
                z, z + 0.008, "teal_stone", 0.3, 0.55)
    north = (0.0, -1.0)
    if story == "floor":
        R = 1.0
        _disc(b, cx, cy, R, z + 0.012, "marble", 0.32, 0.72, n=40 if b.detail else 12)
        if b.detail:  # the hour lines from the gnomon's foot, fanned over the south half (morning west, evening east)
            for k in range(13):
                a = math.radians(-90 + 180 * k / 12) + math.pi / 2
                ux, uy = math.cos(a), math.sin(a)
                b.obox((t(cx + ux * 0.6), t(cy + uy * 0.6), t(z + 0.015)), (t(ux * 0.38), t(uy * 0.38), 0), (t(-uy * 0.008), t(ux * 0.008), 0),
                       (0, 0, t(0.003)), "orichalc", stage=0.33, tint=0.6)
                K.blob(b, (cx + ux * 1.03, cy + uy * 1.03, z + 0.016), (1, 0, 0), (0, 1, 0), (0, 0, 1),
                       lambda u, v, w: 0.025 if k % 3 else 0.04, "orichalc", rings=3, segs=6, stage=0.33, tint=0.65)
        m = b.mark()  # the gnomon: a triangle of orichalc, its edge up at the pole's height (37 degrees), north to south
        lat = math.radians(37)
        L = 0.95
        top = (cx, cy - 0.05, z + 0.012 + L * math.tan(lat) * 0.6)
        K.plate(b, [(cx, cy + 0.35, z + 0.012), (cx, cy - 0.6, z + 0.012), top], (1.0, 0.0, 0.0), 0.02, "orichalc", stage=0.5, tint=0.6)
        b.solid_since("gnomon", m)
    elif story == "bowl":
        m = b.mark()  # a turned marble pedestal, on it a deep hemispherical bowl tilted south, the hour lines in it
        b.lathe(t(cx), t(cy), t(z), [(t(0.36), 0), (t(0.36), t(0.1)), (t(0.24), t(0.16)), (t(0.18), t(0.7)), (t(0.3), t(0.8)),
                                     (t(0.0), t(0.8))], "marble", sides=24 if b.detail else 8, stage=0.4, tint=0.6, smooth=2 if b.detail else 0)
        b.lathe(t(cx), t(cy), t(z + 0.5), [(t(0.2), 0), (t(0.205), t(0.06)), (t(0.2), t(0.12))], "teal_stone",
                sides=24 if b.detail else 8, stage=0.41, tint=0.5)
        tilt = math.radians(35)
        ax = (0.0, math.sin(tilt), math.cos(tilt))  # the bowl's mouth looks up and south
        R = 0.55
        prof = [(0.0, 0.0)] + [(R * math.sin(g), R * (1 - math.cos(g))) for g in (0.4, 0.8, 1.2, 1.57)] + [(R + 0.04, R), (R + 0.04, R + 0.03)]
        prof += [(R - 0.04 + 0.04 * 0, R + 0.03)] + [((R - 0.05) * math.sin(g), 0.05 + (R - 0.05) * (1 - math.cos(g)) + 0.0) for g in (1.57, 1.2, 0.8, 0.4)] + [(0.0, 0.05)]
        base = (cx, cy - 0.12, z + 0.78)
        K.revolve(b, base, ax, prof, "marble", sides=32 if b.detail else 10, stage=0.44, tint=0.7)
        up = (0.0, -math.cos(tilt), math.sin(tilt))

        def on_bowl(g, a, r=R - 0.052):  # a point on the bowl's inside: g down from its rim's axis angle, a round it
            h = 0.05 + r * (1 - math.cos(g))
            rr = r * math.sin(g)
            return tuple(base[i] + ax[i] * h + rr * (math.cos(a) * (1.0, 0.0, 0.0)[i] + math.sin(a) * up[i]) for i in range(3))
        if b.detail:
            for k in range(11):  # the hour lines down its northern half
                a = math.pi * k / 10
                b.tube_path(_T([on_bowl(g, a) for g in (0.35, 0.8, 1.2, 1.5)]), t(0.006), "orichalc", sides=4, stage=0.45, caps=False)
        tip = on_bowl(0.0, 0.0)
        b.tube_path(_T([on_bowl(1.45, math.pi / 2, R - 0.03), (tip[0], tip[1] - 0.05, tip[2] + 0.42)]), t(0.012), "orichalc",
                    sides=6 if b.detail else 3, stage=0.46)
        b.solid_since("dial", m)
    else:  # ring: an equatorial ring on a turned pedestal, the rod through it along the sky's axis
        m = b.mark()
        b.lathe(t(cx), t(cy), t(z), [(t(0.32), 0), (t(0.32), t(0.1)), (t(0.2), t(0.16)), (t(0.15), t(0.85)), (t(0.24), t(0.95)),
                                     (t(0.0), t(0.95))], "marble", sides=24 if b.detail else 8, stage=0.4, tint=0.6, smooth=2 if b.detail else 0)
        zc = z + 1.45
        lat = math.radians(37)
        ax = (0.0, -math.cos(lat), math.sin(lat))  # the axis, up to the north
        e1 = (1.0, 0.0, 0.0)
        e2 = (0.0, math.sin(lat), math.cos(lat))
        R = 0.42
        for rr, (u, v) in ((R, (e1, e2)), (R * 0.97, (e1, ax))):
            pts = [tuple((cx, cy, zc)[i] + rr * (u[i] * math.cos(2 * math.pi * k / 36) + v[i] * math.sin(2 * math.pi * k / 36)) for i in range(3))
                   for k in range(37)]
            b.tube_path(_T(pts), t(0.022), "orichalc", sides=8 if b.detail else 4, stage=0.5, tint=0.6, caps=False)
        b.tube_path(_T([(cx, cy, z + 0.95), (cx, cy + 0.0, zc - R * 0.97)]), t(0.03), "orichalc", sides=8 if b.detail else 4,
                    stage=0.48, tint=0.55)
        b.tube_path(_T([tuple((cx, cy, zc)[i] - ax[i] * R * 1.1 for i in range(3)), tuple((cx, cy, zc)[i] + ax[i] * R * 1.1 for i in range(3))]),
                    t(0.012), "bronze", sides=6 if b.detail else 3, stage=0.52)
        b.solid_since("ring dial", m)
    for k, (px, py) in enumerate(((0.2, 0.2), (3.8, 0.2), (0.2, 3.8), (3.8, 3.8))):
        D.potted_plant(b, px, py, scale=0.5, rng=rng, name="pot %d" % (k + 1), z=PAVE)


BUILD = {"bird_bath": build_bird_bath, "short_obelisk": build_short_obelisk, "tall_obelisk": build_tall_obelisk,
         "water_park": build_water_park, "shell_garden": build_shell_garden, "sundial": build_sundial}


def build(b, rng, kind, story):
    BUILD[kind](b, rng, story)
