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
    "dolphin_sculpture": {"leap": "skok: trzy delfiny wyskakują z wody wokół marmurowej fali",
                          "pair": "para: dwa wielkie delfiny wznoszą się ze skały i krzyżują nad wodą",
                          "sphere": "kula: kolumna z kulą z orichalku, cztery delfiny głowami w dół u jej stóp"},
    "orrery": {"ring": "zodiak: pierścień zodiaku na czterech nogach wokół obracających się gwiazd",
               "pool": "basen: planetarium stoi w płytkim okrągłym basenie",
               "stars": "gwiazdy: posadzka w głębokim błękicie z gwiazdami z orichalku"},
    "spring": {"cleft": "szczelina: woda wypływa ze szczeliny między skałami",
               "shell": "muszla: muszla z orichalku na marmurowej płycie w skałach leje wodę",
               "steps": "półki: woda spada po trzech skalnych półkach"},
    "topiary": {"spirals": "spirale: bukszpan strzyżony w spirale, wielka spirala pośrodku",
                "tiers": "kule: bukszpan strzyżony w kule na pniu, wysokie drzewko pośrodku",
                "dolphin": "delfin: delfin z bukszpanu wyskakuje z zielonej fali pośrodku"},
    "stone_circle": {"lintels": "nadproża: dwanaście kamieni, parami pod nadprożami z pasem orichalku",
                     "menhirs": "menhiry: dziewięć wysokich kamieni ze spiralami z orichalku",
                     "altar": "ołtarz: niskie kamienie wokół wielkiego ołtarza i stojącego kamienia z tarczą z orichalku"},
}
NOTES = {
    "bird_bath": "poidełko dla ptaków 1 × 1: płytka czasza z wodą na smukłej nóżce, bruk Atlantydy",
    "short_obelisk": "niski obelisk 1 × 1: obelisk ok. 2 m na cokole ze stopniami, piramidion z orichalku",
    "tall_obelisk": "wysoki obelisk 1 × 1: obelisk ok. 3,6 m na cokole ze stopniami, piramidion z orichalku",
    "water_park": "park wodny 2 × 2: basen z wodą w marmurowym obrzeżu z turkusowym pasem, zieleń w narożnikach",
    "shell_garden": "ogród z muszli 2 × 2: piasek w marmurowym obrzeżu, muszle i korale, ścieżka z płyt",
    "sundial": "zegar słoneczny 2 × 2: okrągła platforma z dwóch stopni, zegar pośrodku, donice w narożnikach",
    "dolphin_sculpture": "rzeźba delfinów 3 × 3: szeroki marmurowy basen z turkusowym pasem, brązowe delfiny lejące wodę z dziobów",
    "orrery": "planetarium 3 × 3: okrągła platforma, Ziemia z turkusowego kamienia na osi, siedem ramion z gwiazdami wędrownymi krąży wokół",
    "spring": "źródło 3 × 3: skały z tyłu, woda spływa do stawu o falistym brzegu, paprocie w szczelinach",
    "topiary": "ogród topiarny 3 × 3: cztery trawniki między ścieżkami, strzyżony bukszpan w turkusowych donicach, figura pośrodku",
    "stone_circle": "krąg kamienny 4 × 4: krąg kamieni z niebiesko-szarego i turkusowego kamienia na trawie wokół ołtarza",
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


def dove(b, x, y, z, yaw, part="marble", tint=0.75, beak="orichalc"):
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
                    beak, sides=4, stage=0.96)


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
        nd = 40 if b.detail else 12
        G._slab(b, [(cx + R * math.cos(2 * math.pi * k / nd), cy + R * math.sin(2 * math.pi * k / nd)) for k in range(nd)], z, z + 0.012,
                "marble", 0.32, 0.72)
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


# --- the dolphin sculpture ---------------------------------------------------------------------------------------

DOLPHIN_C, DOLPHIN_R = (3.0, 3.0), 2.4  # the basin's centre and radius
DOLPHIN_RIM = PAVE + 0.45
DOLPHIN_W = DOLPHIN_RIM - 0.07  # the water's face


@makes("plant", "soil", "water")
def build_dolphin_sculpture(b, rng, story):
    """A wide round basin of marble with a turquoise band, the story's bronze dolphins leaping in it, each pouring
    water from its beak into the basin; shrubs in the corners."""
    import bo_baths as BA
    import bo_laboratory as LA
    cx, cy = DOLPHIN_C
    R = DOLPHIN_R
    pave(b, 6.0, rng, skip=lambda x, y: math.dist((x, y), (cx, cy)) < R + 0.05)
    basin(b, "basin", cx, cy, R, 0.0, DOLPHIN_RIM, wall=0.16)
    zw = DOLPHIN_W
    m = b.mark()
    if story == "leap":  # a marble wave in the middle, three dolphins leaping out of the water round it
        b.lathe(t(cx), t(cy), t(0.06), [(t(0.85), 0), (t(0.8), t(0.35)), (t(0.62), t(0.72)), (t(0.32), t(0.98)), (t(0.0), t(1.05))],
                "marble", sides=24 if b.detail else 8, stage=0.5, tint=0.72, shape=(lambda q: 1.0 + 0.16 * math.sin(3 * q)) if b.detail else None)
        leaps = []
        for k in range(3):
            a = math.pi / 2 + 2 * math.pi * k / 3
            ux, uy = math.cos(a), math.sin(a)
            vx, vy = -uy, ux  # each leaps round the middle
            p0 = (cx + 1.25 * ux - 0.6 * vx, cy + 1.25 * uy - 0.6 * vy, zw - 0.05)
            p1 = (cx + 1.45 * ux, cy + 1.45 * uy, zw + 1.55)
            p2 = (cx + 1.6 * ux + 0.65 * vx, cy + 1.6 * uy + 0.65 * vy, zw + 0.55)
            leaps.append(BA.dolphin(b, p0, p1, p2, sc=1.25, prop=False))
    elif story == "pair":  # two great dolphins rising from a marble rock, their bodies crossing, beaks down
        b.lathe(t(cx), t(cy), t(0.06), [(t(0.55), 0), (t(0.5), t(0.5)), (t(0.35), t(0.8)), (t(0.0), t(0.9))], "marble",
                sides=16 if b.detail else 6, stage=0.45, tint=0.6, shape=(lambda q: 1.0 + 0.12 * math.sin(5 * q)) if b.detail else None)
        leaps = []
        for s_ in (-1, 1):
            p0 = (cx - s_ * 0.25, cy + 0.1 * s_, 0.85)
            p1 = (cx + s_ * 0.6, cy - 0.15 * s_, 2.7)
            p2 = (cx + s_ * 1.55, cy - 0.05 * s_, zw + 0.75)
            leaps.append(BA.dolphin(b, p0, p1, p2, sc=1.7, prop=False))
    else:  # sphere: a column with an orichalc sphere, four dolphins head down round its foot
        b.lathe(t(cx), t(cy), t(0.06), [(t(0.32), 0), (t(0.32), t(0.12)), (t(0.2), t(0.2)), (t(0.17), t(1.7)), (t(0.25), t(1.82)),
                                        (t(0.0), t(1.82))], "marble", sides=16 if b.detail else 6, stage=0.45, tint=0.62)
        K.blob(b, (cx, cy, 1.88 + 0.42), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.42, "orichalc",
               rings=12 if b.detail else 5, segs=16 if b.detail else 7, stage=0.5, tint=0.6)
        if b.detail:  # the sky's bands on it
            for z_, r_ in ((2.3, 0.425), (2.3 + 0.2, 0.375), (2.3 - 0.2, 0.375)):
                pts = [(cx + r_ * math.cos(2 * math.pi * i / 32), cy + r_ * math.sin(2 * math.pi * i / 32), z_) for i in range(33)]
                b.tube_path(_T(pts), t(0.012), "teal_stone", sides=4, stage=0.51, caps=False)
        leaps = []
        for k in range(4):
            a = math.pi / 4 + math.pi / 2 * k
            ux, uy = math.cos(a), math.sin(a)
            p0 = (cx + 0.3 * ux, cy + 0.3 * uy, 1.45)
            p1 = (cx + 0.75 * ux, cy + 0.75 * uy, 1.35)
            p2 = (cx + 0.95 * ux, cy + 0.95 * uy, zw + 0.42)
            leaps.append(BA.dolphin(b, p0, p1, p2, sc=0.95, prop=False))
    b.solid_since("sculpture", m)
    for k, (mouth, tg) in enumerate(leaps):  # the water from each beak into the basin
        LA._pour(b, mouth, tuple(0.5 * v for v in tg), zw, 0.025, spray=8)
    n = 48 if b.detail else 14
    pool_face(b, cx, cy, R - 0.16, zw, n=n, ripples=(len(leaps), 1.4, math.pi / 2))
    for k, (x, y) in enumerate(((0.32, 0.32), (5.68, 0.32), (0.32, 5.68), (5.68, 5.68))):
        G.shrub(b, x, y, PAVE, 0.55, ("oleander", "box", "myrtle", "box")[k], rng, name="shrub %d" % (k + 1))


# --- the orrery ---------------------------------------------------------------------------------------------------

ORR_C = (3.0, 3.0)
ORR_PERIOD = 16.0
ORR_EARTH = (2.35, 0.3)  # the Earth's height and radius
# The wandering stars round the Earth (common knowledge: the ancients' order outward): name, reach, height, size,
# material, turns in the loop.
ORR_STARS = [("moon", 0.6, 1.2, 0.07, "silver", 8), ("mercury", 0.85, 1.35, 0.05, "bronze", 6),
             ("venus", 1.1, 1.5, 0.07, "marble", 5), ("sun", 1.4, 1.68, 0.16, "orichalc", 4),
             ("mars", 1.65, 1.85, 0.07, "porphyry", 3), ("jupiter", 1.88, 2.0, 0.11, "sandstone", 2), ("saturn", 2.08, 2.15, 0.09, "stone", 1)]


def orrery_pose(time):
    """Each arm goes round the axis its own number of turns in the loop (the Moon fastest, Saturn slowest)."""
    from mathutils import Matrix, Vector
    cx, cy = ORR_C
    pivot = Vector((t(cx), -t(cy), 0.0))
    f = (time % ORR_PERIOD) / ORR_PERIOD
    return {k + 1: Matrix.Translation(pivot) @ Matrix.Rotation(-2 * math.pi * turns * f, 4, "Z") @ Matrix.Translation(-pivot)
            for k, (_n, _r, _z, _s, _p, turns) in enumerate(ORR_STARS)}


@makes("plant", "soil", "water")
def build_orrery(b, rng, story):
    """A round platform of two steps, a turned marble pedestal, the bronze axis with the Earth of turquoise stone at
    its top; seven arms turning round it at their heights, each with its wandering star (the loop runs while the
    city lives); the story round it."""
    cx, cy = ORR_C
    pave(b, 6.0, rng, skip=lambda x, y: math.dist((x, y), (cx, cy)) < 2.6)
    z = PAVE
    sides = 48 if b.detail else 14
    for k, r in enumerate((2.6, 2.38)):
        z0 = 0.0 if k == 0 else z
        b.solid("step %d" % (k + 1), t(cx - r), t(cy - r), t(z0), t(cx + r), t(cy + r), t(z + 0.16))
        b.lathe(t(cx), t(cy), t(z0), [(t(r), 0), (t(r), t(z + 0.16 - z0)), (t(0.0), t(z + 0.16 - z0))], "marble", sides=sides,
                stage=0.2 + 0.04 * k, tint=0.55 + 0.05 * k)
        z += 0.16
    top = z
    if story == "pool":  # the platform's top a shallow round pool, the pedestal rising from the water
        basin(b, "pool", cx, cy, 2.3, top, top + 0.22, wall=0.12, band=False)
        pool_face(b, cx, cy, 2.18, top + 0.17, n=sides)
    elif story == "stars":  # the floor of deep blue with orichalc stars
        G._slab(b, [(cx + 2.3 * math.cos(2 * math.pi * k / sides), cy + 2.3 * math.sin(2 * math.pi * k / sides)) for k in range(sides)],
                top, top + 0.01, "blue_paint", 0.3, 0.3)
        if b.detail:
            srng = random.Random(11)
            for k in range(60):
                a, rr = srng.uniform(0, 6.28), 0.5 + 1.75 * math.sqrt(srng.random())
                x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
                s_ = srng.uniform(0.025, 0.05)
                for j in range(2):
                    q = srng.uniform(0, 1.57) + j * math.pi / 2
                    b.obox((t(x), t(y), t(top + 0.012)), (t(s_ * math.cos(q)), t(s_ * math.sin(q)), 0),
                           (t(-0.006 * math.sin(q)), t(0.006 * math.cos(q)), 0), (0, 0, t(0.002)), "orichalc", stage=0.31, tint=0.65)
    zr = 0.95  # the zodiac ring's height (story "ring"), the pedestal's top
    ez, er = ORR_EARTH
    b.prop("orrery", t(cx - 2.25), t(cy - 2.25), t(top + (0.22 if story == "pool" else 0.0)), t(cx + 2.25), t(cy + 2.25), t(ez + er + 0.02))
    zb = top + (0.22 if story == "pool" else 0.0)
    b.lathe(t(cx), t(cy), t(zb), [(t(0.34), 0), (t(0.34), t(0.1)), (t(0.22), t(0.16)), (t(0.17), t(zr - 0.12 - zb)), (t(0.28), t(zr - zb)),
                                  (t(0.0), t(zr - zb))], "marble", sides=24 if b.detail else 8, stage=0.9, tint=0.6, smooth=2 if b.detail else 0)
    if story == "ring":  # the ring of the zodiac on four legs, its twelve signs studs of orichalc
        for k in range(4):
            a = math.pi / 4 + math.pi / 2 * k
            b.tube_path(_T([(cx + 1.95 * math.cos(a), cy + 1.95 * math.sin(a), top), (cx + 2.2 * math.cos(a), cy + 2.2 * math.sin(a), 0.85)]),
                        t(0.03), "bronze", sides=6 if b.detail else 4, stage=0.92, tint=0.45)
        pts = [(cx + 2.2 * math.cos(2 * math.pi * i / 48), cy + 2.2 * math.sin(2 * math.pi * i / 48), 0.85) for i in range(49)]
        b.tube_path(_T(pts), t(0.03), "bronze", sides=6 if b.detail else 4, stage=0.92, tint=0.5, caps=False)
        if b.detail:
            for k in range(12):
                a = 2 * math.pi * (k + 0.5) / 12
                b.obox(_T([(cx + 2.2 * math.cos(a), cy + 2.2 * math.sin(a), 0.89)])[0], (t(0.03), 0, 0), (0, t(0.03), 0), (0, 0, t(0.012)),
                       "orichalc", stage=0.93)
    b.tube_path(_T([(cx, cy, zr - 0.01), (cx, cy, ez - er + 0.01)]), t(0.03), "bronze", sides=8 if b.detail else 4, stage=0.92)
    K.blob(b, (cx, cy, ez), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: er, "teal_stone", rings=12 if b.detail else 5,
           segs=16 if b.detail else 8, stage=0.93, tint=0.55)
    if b.detail:  # the Earth's lands in white over its sea
        for k in range(5):
            a, e = 1.2 * k + 0.3, 0.4 * math.sin(k * 2.1)
            K.blob(b, (cx + er * 0.93 * math.cos(a) * math.cos(e), cy + er * 0.93 * math.sin(a) * math.cos(e), ez + er * 0.93 * math.sin(e)),
                   (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.09, "marble", rings=4, segs=6, stage=0.94, tint=0.6)
    for k, (name, reach, zs, r, part, _turns) in enumerate(ORR_STARS):
        b.loop = k + 1 if b.detail else None
        a = 2 * math.pi * k / len(ORR_STARS) + 0.4
        ux, uy = math.cos(a), math.sin(a)
        b.lathe(t(cx), t(cy), t(zs - 0.03), [(t(0.05), 0), (t(0.05), t(0.06)), (t(0.0), t(0.06))], "bronze",
                sides=10 if b.detail else 5, stage=0.93, tint=0.5)
        b.tube_path(_T([(cx + 0.04 * ux, cy + 0.04 * uy, zs), (cx + reach * ux, cy + reach * uy, zs),
                        (cx + reach * ux, cy + reach * uy, zs + 0.06)]), t(0.016), "bronze", sides=6 if b.detail else 4,
                    stage=0.93, tint=0.5)
        K.blob(b, (cx + reach * ux, cy + reach * uy, zs + 0.06 + r), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w, r=r: r, part,
               rings=8 if b.detail else 4, segs=12 if b.detail else 6, stage=0.94, tint=0.6)
        if name == "sun" and b.detail:  # its rays
            for j in range(12):
                q = 2 * math.pi * j / 12
                c = (cx + reach * ux, cy + reach * uy, zs + 0.06 + r)
                b.tube_path(_T([(c[0] + r * 1.05 * math.cos(q) * -uy, c[1] + r * 1.05 * math.cos(q) * ux, c[2] + r * 1.05 * math.sin(q)),
                                (c[0] + r * 1.45 * math.cos(q) * -uy, c[1] + r * 1.45 * math.cos(q) * ux, c[2] + r * 1.45 * math.sin(q))]),
                            t(0.012), "orichalc", sides=4, stage=0.95)
    b.loop = None
    if b.detail:
        b.loop_anim = (ORR_PERIOD, orrery_pose)
        b.loop_allow = ("orrery",)
    for k, (px, py) in enumerate(((0.2, 0.2), (5.8, 0.2), (0.2, 5.8), (5.8, 5.8))):
        D.potted_plant(b, px, py, scale=0.55, rng=rng, name="pot %d" % (k + 1), z=PAVE)


# --- the spring ---------------------------------------------------------------------------------------------------

SPRING_C = (3.0, 3.75)


def _spring_r(a):
    return 1.75 * (1.0 + 0.08 * math.sin(3 * a + 0.4) + 0.05 * math.cos(5 * a + 1.3))


def _rock(b, x, y, z, r, h, rng, part="stone"):
    ph = rng.uniform(0, 6.28)
    K.blob(b, (x, y, z + max(h * 0.45, r * 1.2)), (1, 0, 0), (0, 1, 0), (0, 0, 1),
           lambda u, v, w: (r if w < 0.5 else r * (1.15 - 0.3 * w)) * (1.0 + 0.12 * math.sin(3 * math.atan2(v, u + 1e-6) + ph) + 0.06 * math.sin(7 * w + ph)),
           part, rings=8 if b.detail else 4, segs=10 if b.detail else 5, stage=0.4, tint=rng.uniform(0.35, 0.6))


@makes("plant", "soil", "water")
def build_spring(b, rng, story):
    """A heap of rocks at the back, the water coming out of it by story and falling into a pool with a soft wavy
    edge in front of it, in a curb of stones under marble; ferns and shrubs among the rocks, reeds in the pool."""
    import bo_laboratory as LA
    cx, cy = SPRING_C
    pave(b, 6.0, rng, skip=lambda x, y: math.dist((x, y), (cx, cy)) < _spring_r(math.atan2(y - cy, x - cx)) + 0.25 or y < 1.95)
    # the rocks: a solid heap along the north
    b.solid("rocks", t(0.3), t(0.2), 0, t(5.7), t(1.95), t(1.0))
    rrng = random.Random(23)
    for k in range(9):
        x = 0.6 + 4.8 * k / 8 + rrng.uniform(-0.15, 0.15)
        h = 0.9 + 0.7 * math.sin(math.pi * k / 8) + rrng.uniform(-0.1, 0.15)
        _rock(b, x, 1.05 + rrng.uniform(-0.25, 0.25), 0.0, 0.42 + rrng.uniform(0, 0.1), min(h, 1.0), rrng,
              part="stone" if k % 3 else "stone_cool")
    m = b.mark()  # the high rocks over the heap, the source among them
    for k, (x, y, r, h) in enumerate(((2.3, 0.9, 0.5, 0.9), (3.7, 0.85, 0.48, 0.8), (3.0, 0.7, 0.45, 1.0))):
        _rock(b, x, y, 0.95, r, h, rrng, part="stone_cool" if k == 2 else "stone")
    b.solid_since("high rocks", m)
    n = 48 if b.detail else 16
    zw = PAVE + 0.2
    rim_top = PAVE + 0.3
    b.solid("pool", t(cx - 2.0), t(cy - 2.0), 0, t(cx + 2.0), t(cy + 2.0), t(rim_top))
    for k in range(n):
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        g = 0.004 if b.detail else 0.0
        quad = [(cx + (_spring_r(a) + rr) * math.cos(a), cy + (_spring_r(a) + rr) * math.sin(a)) for a, rr in
                ((a0 + g, 0.0), (a1 - g, 0.0), (a1 - g, 0.22), (a0 + g, 0.22))]
        G._slab(b, quad, 0.0, rim_top - 0.06, "stone", 0.2, rng.uniform(0.35, 0.6))
        cop = [(cx + (_spring_r(a) + rr) * math.cos(a), cy + (_spring_r(a) + rr) * math.sin(a)) for a, rr in
               ((a0 + g, -0.02), (a1 - g, -0.02), (a1 - g, 0.25), (a0 + g, 0.25))]
        G._slab(b, cop, rim_top - 0.06, rim_top, "marble", 0.3, rng.uniform(0.5, 0.7))
    rim = [(cx + (_spring_r(2 * math.pi * k / n) - 0.005) * math.cos(2 * math.pi * k / n),
            cy + (_spring_r(2 * math.pi * k / n) - 0.005) * math.sin(2 * math.pi * k / n)) for k in range(n)]
    floor, face = [], []
    for k in range(n):
        p, q = rim[k], rim[(k + 1) % n]
        floor += b.poly(_T([(cx, cy, 0.02), (q[0], q[1], 0.02), (p[0], p[1], 0.02)]), "stone_cool", stage=0.25, tint=0.3)
        face += b.poly(_T([(cx, cy, zw), (q[0], q[1], zw), (p[0], p[1], zw)]), "water", stage=0.99)
    b.two_sided.update(floor)
    b.two_sided.update(face)
    b.water(face, pool=((t(cx), t(cy)), 1, 1.6, -math.pi / 2))
    sx = 3.0
    if story == "cleft":  # out of a cleft between the high rocks, down over the heap's front
        LA._pour(b, (sx, 1.55, 1.55), (0.0, 0.55, 0.15), zw, 0.035, spray=10)
    elif story == "shell":  # a marble slab let into the rocks, an orichalc scallop on it pouring
        m = b.mark()
        b.cbox(t(sx - 0.45), t(1.86), t(0.3), t(0.9), t(0.1), t(1.2), t(0.012), "marble", stage=0.5, tint=0.62)
        UN = __import__("bo_university")
        if b.detail:
            UN.waves(b, (sx - 0.43, 1.96), 0.86, "x", (0, 1), 0.36)
        scallop(b, (sx, 1.96, 0.95), 0.42, (1.0, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0), amax=75)
        b.solid_since("shell slab", m)
        LA._pour(b, (sx, 2.06, 0.98), (0.0, 0.4, 0.0), zw, 0.025, spray=8)
    else:  # steps: the water running down three ledges of rock in falls
        m = b.mark()
        ledges = ((1.55, 1.35), (1.95, 0.95), (2.25, 0.6))  # (y of its lip, height)
        for k, (ly, lh) in enumerate(ledges):
            G._slab(b, [(sx - 0.42 + 0.04 * k, ly - 0.42), (sx + 0.42 - 0.04 * k, ly - 0.42), (sx + 0.42 - 0.04 * k, ly), (sx - 0.42 + 0.04 * k, ly)],
                    0.0 if k else 0.9, lh, "stone_cool", 0.45, 0.45 + 0.05 * k)
        b.solid_since("ledges", m)
        for k, (ly, lh) in enumerate(ledges):
            low = ledges[k + 1][1] if k + 1 < len(ledges) else zw
            LA._pour(b, (sx, ly + 0.01, lh + 0.02), (0.0, 0.35, 0.0), low, 0.03, spray=6)
            if k + 1 < len(ledges):
                faces = b.poly(_T([(sx - 0.3, ly + 0.05, low + 0.012), (sx + 0.3, ly + 0.05, low + 0.012), (sx + 0.3, ledges[k + 1][0] - 0.03, low + 0.012),
                                   (sx - 0.3, ledges[k + 1][0] - 0.03, low + 0.012)]), "water", stage=0.99)
                b.two_sided.update(faces)
                b.water(faces, pool=((t(sx), t((ly + ledges[k + 1][0]) / 2)), 1, 0.05, -math.pi / 2))
    _ferns(b, rrng)
    for k, (x, y) in enumerate(((0.45, 5.55), (5.55, 5.55))):
        G.shrub(b, x, y, PAVE, 0.7, "oleander" if k == 0 else "myrtle", rng, name="shrub %d" % (k + 1))


@makes("plant")
@finishing
def _ferns(b, rng):
    """Ferns in the rocks' clefts: fronds arching out from a crown, each a stem with its leaflets."""
    for k, (x, y, z) in enumerate(((1.0, 1.75, 0.55), (1.85, 1.8, 0.7), (4.15, 1.8, 0.7), (5.0, 1.72, 0.5), (2.45, 1.6, 1.4), (3.6, 1.55, 1.35))):
        if not b.detail:
            K.blob(b, (x, y, z + 0.12), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w: 0.2, "leaves", rings=3, segs=5, stage=0.95, tint=0.45)
            continue
        for j in range(7):
            a = 2 * math.pi * j / 7 + rng.uniform(-0.2, 0.2)
            L = rng.uniform(0.3, 0.42)
            pts = [(x + L * f * math.cos(a), y + L * f * math.sin(a), z + 0.3 * L * math.sin(math.pi * f * 0.8)) for f in (0.0, 0.35, 0.7, 1.0)]
            b.tube_path(_T(pts), t(0.008), "leaves", sides=4, stage=0.95, tint=0.4, caps=False)
            for i in range(1, 9):
                f = i / 9
                px, py, pz = x + L * f * math.cos(a), y + L * f * math.sin(a), z + 0.3 * L * math.sin(math.pi * f * 0.8)
                w = 0.07 * (1 - f * 0.7)
                for s_ in (-1, 1):
                    b.strand((t(px), t(py), t(pz)), (t(px - s_ * w * math.sin(a)), t(py + s_ * w * math.cos(a)), t(pz - 0.01)), t(0.02),
                             "leaves", stage=0.96, tint=rng.uniform(0.35, 0.55))


# --- the clipped garden -------------------------------------------------------------------------------------------

def _spiral_tree(b, x, y, z, h, r, rng, name):
    """Box clipped into a spiral cone: a thin cone of leaves inside, round it a thick spiral roll of leaves
    narrowing to the top, in a turquoise pot."""
    b.prop(name, t(x - r - 0.05), t(y - r - 0.05), t(z), t(x + r + 0.05), t(y + r + 0.05), t(z + h + 0.05))
    b.lathe(t(x), t(y), t(z), [(t(0.2), 0), (t(0.24), t(0.3)), (t(0.27), t(0.32)), (t(0.0), t(0.32))], "teal_stone",
            sides=16 if b.detail else 6, stage=0.6, tint=0.55)
    z += 0.32
    b.lathe(t(x), t(y), t(z), [(t(r * 0.45), 0), (t(0.02), t(h - 0.32))], "leaves", sides=12 if b.detail else 5, stage=0.95, tint=0.15)
    turns, n = 3.5, (80 if b.detail else 24)
    pts = []
    for k in range(n + 1):
        f = k / n
        rr = (r - 0.08) * (1.0 - 0.85 * f)
        a = 2 * math.pi * turns * f
        pts.append((x + rr * math.cos(a), y + rr * math.sin(a), z + 0.1 + (h - 0.5) * f))
    b.tube_path(_T(pts), lambda f: t(0.11 * (1.0 - 0.6 * f) + 0.02), "leaves", sides=8 if b.detail else 4, stage=0.95, tint=0.25, caps=True)


def _tier_tree(b, x, y, z, h, r, rng, name):
    """Box clipped into three balls on its bare stem, the biggest lowest, in a turquoise pot."""
    b.prop(name, t(x - r - 0.02), t(y - r - 0.02), t(z), t(x + r + 0.02), t(y + r + 0.02), t(z + h))
    b.lathe(t(x), t(y), t(z), [(t(0.2), 0), (t(0.24), t(0.3)), (t(0.27), t(0.32)), (t(0.0), t(0.32))], "teal_stone",
            sides=16 if b.detail else 6, stage=0.6, tint=0.55)
    b.tube_path(_T([(x, y, z + 0.3), (x, y, z + h - 0.15)]), t(0.03), "bark", sides=6 if b.detail else 3, stage=0.9)
    zz = z + 0.32
    for k, f in enumerate((1.0, 0.75, 0.52)):
        rr = r * f
        zz += rr * 0.9
        K.blob(b, (x, y, zz), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w, rr=rr: rr * (1.0 if not b.detail else 1.0 + 0.04 * math.sin(9 * u + 5 * v)),
               "leaves", rings=10 if b.detail else 5, segs=12 if b.detail else 6, stage=0.95, tint=0.2 + 0.05 * k)
        zz += rr * 0.9 + 0.12


@makes("plant", "soil")
def build_topiary(b, rng, story):
    """Four lawns in curbs between a cross of paths of Atlantean paving, in each a clipped box of the story (in a
    turquoise pot), the story's great clipped figure where the paths cross."""
    import bo_aesthetics as AE
    import bo_baths as BA
    q = ((0.02, 0.02, 2.55, 2.55), (3.45, 0.02, 5.98, 2.55), (0.02, 3.45, 2.55, 5.98), (3.45, 3.45, 5.98, 5.98))
    for x0, y0, x1, y1 in ((2.55, 0.0, 3.45, 6.0), (0.0, 2.55, 2.55, 3.45), (3.45, 2.55, 6.0, 3.45)):  # the cross of paths
        G.irregular_paving(b, x0, y0, x1, y1, PAVE, rng, parts=PARTS)
    for k, (x0, y0, x1, y1) in enumerate(q):
        AE.lawn(b, x0, y0, x1, y1, rng, keep=(((x0 + x1) / 2, (y0 + y1) / 2, 0.45),), clumps=2, name="lawn %d" % (k + 1))
    zl = AE.LAWN
    for k, (x0, y0, x1, y1) in enumerate(q):
        cx_, cy_ = (x0 + x1) / 2, (y0 + y1) / 2
        if story == "spirals":
            _spiral_tree(b, cx_, cy_, zl, 1.7, 0.42, rng, "spiral %d" % (k + 1))
        elif story == "tiers":
            _tier_tree(b, cx_, cy_, zl, 1.9, 0.36, rng, "tiers %d" % (k + 1))
        else:
            G.shrub(b, cx_, cy_, zl, 0.85, "box", rng, name="ball %d" % (k + 1))
    m = b.mark()  # the middle: a round marble step, the story's great figure on it
    b.lathe(t(3.0), t(3.0), t(PAVE), [(t(0.6), 0), (t(0.6), t(0.14)), (t(0.0), t(0.14))], "marble", sides=24 if b.detail else 8,
            stage=0.3, tint=0.6)
    if b.detail:
        b.lathe(t(3.0), t(3.0), t(PAVE + 0.14), [(t(0.52), 0), (t(0.52), t(0.004)), (t(0.0), t(0.004))], "soil", sides=24, stage=0.31, tint=0.4)
    zc = PAVE + 0.14
    if story == "spirals":
        b.lathe(t(3.0), t(3.0), t(zc), [(t(0.48), 0), (t(0.02), t(2.6))], "leaves", sides=14 if b.detail else 6, stage=0.95, tint=0.15)
        pts = [(3.0 + 0.45 * (1 - 0.88 * f) * math.cos(2 * math.pi * 4.5 * f), 3.0 + 0.45 * (1 - 0.88 * f) * math.sin(2 * math.pi * 4.5 * f),
                zc + 0.12 + 2.4 * f) for f in (k / (110 if b.detail else 30) for k in range((110 if b.detail else 30) + 1))]
        b.tube_path(_T(pts), lambda f: t(0.13 * (1 - 0.6 * f) + 0.02), "leaves", sides=8 if b.detail else 4, stage=0.95, tint=0.25)
    elif story == "tiers":
        zz = zc
        b.tube_path(_T([(3.0, 3.0, zc), (3.0, 3.0, zc + 2.6)]), t(0.05), "bark", sides=6 if b.detail else 3, stage=0.9)
        for k, rr in enumerate((0.55, 0.45, 0.35, 0.25)):
            zz += rr * 0.92
            K.blob(b, (3.0, 3.0, zz), (1, 0, 0), (0, 1, 0), (0, 0, 1), lambda u, v, w, rr=rr: rr, "leaves", rings=10 if b.detail else 5,
                   segs=12 if b.detail else 6, stage=0.95, tint=0.2 + 0.04 * k)
            zz += rr * 0.92 + 0.08
    else:  # dolphin: a dolphin of clipped box leaping out of a clipped wave
        b.lathe(t(3.0), t(3.0), t(zc), [(t(0.55), 0), (t(0.52), t(0.25)), (t(0.38), t(0.48)), (t(0.15), t(0.6)), (t(0.0), t(0.62))],
                "leaves", sides=16 if b.detail else 6, stage=0.95, tint=0.18, shape=(lambda q: 1.0 + 0.12 * math.sin(3 * q)) if b.detail else None)
        BA.dolphin(b, (2.55, 3.15, zc + 0.5), (3.05, 2.95, zc + 2.0), (3.55, 2.85, zc + 1.0), sc=1.5, part="leaves", prop=False)
    b.solid_since("middle figure", m)


# --- the stone ring -----------------------------------------------------------------------------------------------

def _stone(b, x, y, z, w, d, h, yaw, lean, part, tint):
    """A standing stone: a block w across, d deep, h high, turned to face the middle (yaw) and leaning a little."""
    c, s = math.cos(yaw), math.sin(yaw)
    lx, ly = lean * h * c, lean * h * s
    b.obox((t(x + lx / 2), t(y + ly / 2), t(z + h / 2)), (t(-s * w / 2), t(c * w / 2), 0), (t(c * d / 2), t(s * d / 2), 0),
           (t(lx / 2), t(ly / 2), t(h / 2)), part, stage=0.5, tint=tint)


@makes("plant", "soil")
def build_stone_circle(b, rng, story):
    """A ring of standing stones of blue-grey and turquoise stone on a lawn round an altar stone; the story's
    stones; a ring of paving inside, orichalc on the altar."""
    import bo_aesthetics as AE
    cx, cy, R = 4.0, 4.0, 3.0
    AE.lawn(b, 0.1, 0.1, 7.9, 7.9, rng, keep=tuple((cx + R * math.cos(2 * math.pi * k / 12), cy + R * math.sin(2 * math.pi * k / 12), 0.5)
                                                  for k in range(12)) + ((cx, cy, 1.9),), clumps=4, name="lawn")
    zl = AE.LAWN
    n = {"lintels": 12, "menhirs": 9, "altar": 12}[story]
    srng = random.Random(31)
    tops = []
    for k in range(n):
        a = 2 * math.pi * k / n + (0.0 if story != "menhirs" else 0.2)
        x, y = cx + R * math.cos(a), cy + R * math.sin(a)
        if story == "lintels":
            w, d, h, lean = 0.55, 0.38, 2.1, 0.0
        elif story == "menhirs":
            w, d, h, lean = 0.6, 0.42, 1.7 + 1.0 * (0.5 + 0.5 * math.cos(a - 0.8)) + srng.uniform(-0.15, 0.15), srng.uniform(-0.04, 0.04)
        else:
            w, d, h, lean = 0.6, 0.4, 1.15 + srng.uniform(-0.1, 0.1), srng.uniform(-0.03, 0.03)
        part = "teal_stone" if k % 3 == 1 else "stone_cool"
        r_ = max(w, d) * 0.72 + abs(lean) * h
        b.solid("stone %d" % (k + 1), t(x - r_), t(y - r_), t(zl), t(x + r_), t(y + r_), t(zl + h))
        _stone(b, x, y, zl, w, d, h, a, lean, part, srng.uniform(0.4, 0.6))
        tops.append((x, y, zl + h))
        if story == "menhirs" and b.detail:  # a spiral of orichalc carved on its face toward the middle
            ux, uy = -math.cos(a), -math.sin(a)
            fx, fy = x + ux * (d / 2 + 0.006), y + uy * (d / 2 + 0.006)
            pts = []
            for j in range(41):
                f = j / 40
                rr = 0.02 + 0.17 * f
                q = 2 * math.pi * 2.5 * f
                pts.append((fx - uy * rr * math.cos(q), fy + ux * rr * math.cos(q), zl + h * 0.62 + rr * math.sin(q)))
            b.tube_path(_T(pts), t(0.01), "orichalc", sides=4, stage=0.52, caps=False)
    if story == "lintels":  # a lintel over each pair
        for k in range(0, n, 2):
            (x0, y0, z0), (x1, y1, z1) = tops[k], tops[k + 1]
            mx, my = (x0 + x1) / 2, (y0 + y1) / 2
            L = math.dist((x0, y0), (x1, y1)) + 0.6
            ux, uy = (x1 - x0) / math.dist((x0, y0), (x1, y1)), (y1 - y0) / math.dist((x0, y0), (x1, y1))
            b.solid("lintel %d" % (k // 2 + 1), t(min(x0, x1) - 0.35), t(min(y0, y1) - 0.35), t(z0), t(max(x0, x1) + 0.35), t(max(y0, y1) + 0.35),
                    t(z0 + 0.4))
            b.obox((t(mx), t(my), t(z0 + 0.2)), (t(ux * L / 2), t(uy * L / 2), 0), (t(-uy * 0.2), t(ux * 0.2), 0), (0, 0, t(0.2)),
                   "stone_cool", stage=0.55, tint=srng.uniform(0.45, 0.6))
            if b.detail:  # an orichalc band along its outer face
                b.obox((t(mx + uy * 0.204), t(my - ux * 0.204), t(z0 + 0.2)), (t(ux * L / 2 * 0.9), t(uy * L / 2 * 0.9), 0),
                       (t(-uy * 0.004), t(ux * 0.004), 0), (0, 0, t(0.05)), "orichalc", stage=0.56, tint=0.6)
    # the middle: a ring of paving round the altar stone
    pr = 1.5 if story == "altar" else 1.1
    G.irregular_paving(b, cx - pr, cy - pr, cx + pr, cy + pr, zl + PAVE, rng, skip=lambda x, y: math.dist((x, y), (cx, cy)) > pr,
                       parts=PARTS)
    za = zl + PAVE
    aw, ah = (0.75, 0.9) if story == "altar" else (0.5, 0.7)
    b.solid("altar", t(cx - aw), t(cy - aw * 0.7), t(za), t(cx + aw), t(cy + aw * 0.7), t(za + ah))
    b.cbox(t(cx - aw), t(cy - aw * 0.7), t(za), t(2 * aw), t(1.4 * aw), t(ah), t(0.03), "stone_cool", stage=0.6, tint=0.5)
    K.revolve(b, (cx, cy, za + ah), (0.0, 0.0, 1.0), [(0.0, 0.0), (aw * 0.5, 0.0), (aw * 0.5, 0.02), (0.0, 0.03)], "orichalc",
              sides=24 if b.detail else 8, stage=0.62, tint=0.6)  # an orichalc disc on its top
    if story == "altar":
        m = b.mark()  # a great standing stone behind the altar, north
        b.cbox(t(cx - 0.4), t(cy - 1.35), t(za), t(0.8), t(0.45), t(2.9), t(0.05), "teal_stone", stage=0.65, tint=0.5)
        if b.detail:
            K.revolve(b, (cx, cy - 0.9 + 0.006, za + 2.2), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.25, 0.0), (0.26, 0.015), (0.0, 0.03)],
                      "orichalc", sides=24, stage=0.66, tint=0.65)
        b.solid_since("great stone", m)


BUILD = {"bird_bath": build_bird_bath, "short_obelisk": build_short_obelisk, "tall_obelisk": build_tall_obelisk,
         "water_park": build_water_park, "shell_garden": build_shell_garden, "sundial": build_sundial,
         "dolphin_sculpture": build_dolphin_sculpture, "orrery": build_orrery, "spring": build_spring, "topiary": build_topiary,
         "stone_circle": build_stone_circle}


def build(b, rng, kind, story):
    BUILD[kind](b, rng, story)
