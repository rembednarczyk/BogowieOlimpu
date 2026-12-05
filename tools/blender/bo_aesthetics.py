"""The city's Greek decorations (data/building_stats.json, aesthetics; docs/STYL-BUDOWLI.md ch. 70): a column, a
park, a bench, a flower garden, a gazebo, a hedge maze and a fish pond. No workers, no roof (ch. 2: decorations
have none; the gazebo's top a pergola of beams under a plant), no work loop (ch. 15 point 1); the pond's water
moves while the city lives (boot.gd ALWAYS_WORKING).

Mechanics unchanged (sizes and appeal from data/building_stats.json): column, park, bench 1 x 1; flower garden,
gazebo 2 x 2; hedge maze 3 x 3; fish pond 4 x 4.
Pattern (S-008, eZeus, analysis only; ch. 8: the reference's columns 19-62 px high, about 1.1-3.5 m; the park up
to 90 px, about 5 m with its tree; the gazebo 84 px; the flower garden flat): one image per building, the column
in three orders (docs/ASSETY.md: "3 porządki kolumn"). Our own shapes (common knowledge, no shapes taken): votive
columns of the sanctuaries topped by an offering (the Naxian column at Delphi, the owl column of the Acropolis);
the gardens of ch. 8 point 7: clipped hedges, flower beds along the paths, rows of cypresses, ponds of blue water
with soft wavy edges.

Each in metres from the plot's north-west corner (y grows south, the camera's side), built whole (R-019): a stone
a block, a hedge a clipped body of leaves, a plant its stems and leaves. Stories (ch. 5) in STORIES per building.
"""
import math
import random

import bo_detail as D
import bo_garden as G
import bo_monuments as MO
import bo_sculpt as K
from bo_asset import makes
from bo_detail import finishing, t

PAVE = 0.12  # the paving's top (bo_garden.irregular_paving)
LAWN = 0.10  # a lawn's turf over its curb's earth

STORIES = {
    "column": {"doric": "dorycka: kolumna z kanelurami i echinusem, na szczycie brązowa sowa",
               "ionic": "jońska: kolumna z wolutami, na szczycie marmurowa urna",
               "corinthian": "koryncka: głowica z liśćmi akantu, na szczycie złocona szyszka"},
    "park": {"olive": "oliwny: stare drzewo oliwne na trawniku, bukszpan i kwiaty",
             "cypress": "cyprysowy: dwa cyprysy z tyłu, rozmaryn z przodu",
             "oleander": "oleandrowy: kwitnący oleander i mirty wokół marmurowej hermy"},
    "bench": {"laurel": "pod drzewem: marmurowa ława w cieniu korony drzewa oliwnego",
              "cypress": "z cyprysami: ława, za nią dwa cyprysy",
              "pots": "z donicami: ława, po bokach dwie amfory i donica z kwiatami"},
    "flower_garden": {"urn": "z urną: cztery rabaty czerwieni i bieli, pośrodku marmurowa urna",
                      "cypress": "z cyprysem: rabaty żółci i czerwieni, pośrodku strzyżony cyprys w donicy",
                      "well": "ze studnią: rabaty bieli i żółci, pośrodku marmurowa cembrowina z brązowym wiadrem"},
    "gazebo": {"vine": "winorośl: liście i kiście winogron na belkach",
               "roses": "róże: pnące czerwone róże na belkach",
               "ivy": "bluszcz: gęsty bluszcz z białymi kwiatami powoju"},
    "hedge_maze": {"herm": "herma pośrodku labiryntu",
                   "cypress": "wysoki cyprys pośrodku labiryntu",
                   "urn": "marmurowa urna z kwiatami pośrodku labiryntu"},
    "boulevard": {"column": "kolumna: jońska kolumna na cokole z brązową czarą ognia, bruk",
                  "cypress": "cyprys: cyprys na trawniku między dwiema kulami bukszpanu"},
    "avenue": {"olive": "oliwka: drzewo oliwne na trawniku",
               "beds": "rabata: rabata kwiatów z oleandrem i bukszpanem"},
    "commemorative_monument": {"statue": "posąg: brązowy posąg założyciela z wieńcem na wysokim cokole",
                               "column": "kolumna zwycięstwa: koryncka kolumna ze złotym trójnogiem na szczycie",
                               "trophy": "tropajon: pień dębu z brązowym pancerzem, hełmem, tarczą i włóczniami",
                               "sphere": "kula: złota kula na marmurowym kołnierzu, masywny cokół z brązowymi wieńcami",
                               "lyre": "lira: brązowa kitara z siedmioma strunami i złotym jarzmem na cokole",
                               "prow": "okręt: marmurowy okręt z brązowym taranem na kamiennych falach, na pokładzie brązowy założyciel kolonii",
                               "herald": "kaduceusz: brązowa laska herolda z dwoma wężami i złotymi skrzydłami",
                               "exedra": "eksedra: półkolista marmurowa ława wokół posągu dobroczyńcy",
                               "rotunda": "rotunda: okrągły pomnik chorega z sześcioma kolumnami korynckimi i złotym trójnogiem na dachu"},
    "fish_pond": {"lilies": "lilie wodne: liście i kwiaty grzybieni na tafli",
                  "bridge": "mostek: drewniany łukowy mostek nad przewężeniem stawu",
                  "island": "wyspa: kamienna wysepka z drzewem oliwnym pośrodku stawu"},
}
NOTES = {
    "column": "kolumna ozdobna 1 × 1: marmurowe stopnie na bruku, cokół z meandrem, kolumna z marmuru i ofiara na szczycie, donice w narożnikach",
    "park": "park 1 × 1: trawnik w krawężniku z kamieni, drzewo albo krzewy, kępy kwiatów",
    "bench": "ławka 1 × 1: marmurowa ława z oparciem i lwimi łapami na bruku, zieleń za nią",
    "flower_garden": "ogród kwiatowy 2 × 2: cztery rabaty kwiatów w obrzeżu z kamieni, bukszpan w narożnikach, ścieżki z bruku",
    "gazebo": "altana 2 × 2: stylobat z dwoma stopniami, cztery kolumny doryckie, belki pergoli pod rośliną, ławy pod nią",
    "hedge_maze": "labirynt 3 × 3: strzyżony bukszpan w trzech pierścieniach z przejściami, ścieżki z piasku, wejście od południa",
    "boulevard": "pole ozdoby bulwaru 1 × 1 (droga od wschodu modelu, gra obraca pole do drogi, wzory na przemian wzdłuż drogi): chodnik z bruku przy drodze",
    "avenue": "pole ozdoby alei 1 × 1 (droga od wschodu modelu, gra obraca pole do drogi, wzory na przemian wzdłuż drogi): chodnik z bruku przy drodze",
    "commemorative_monument": "pomnik pamiątkowy 3 × 3: marmurowa platforma z trzech stopni na bruku, cokół z kamienia z meandrem, cyprysy w tylnych narożnikach",
    "fish_pond": "staw z rybami 4 × 4: woda o falistym brzegu w obrzeżu z kamieni, ryby pod taflą, trzciny, cyprysy i ława",
}


# --- small pieces ------------------------------------------------------------------------------------------------

def _poly_ring(cx, cy, r, n, wob=0.0, ph=0.0):
    return [(cx + r * (1 + wob * math.sin(3 * a + ph) * math.cos(2 * a)) * math.cos(a),
             cy + r * (1 + wob * math.sin(3 * a + ph) * math.cos(2 * a)) * math.sin(a))
            for a in [2 * math.pi * k / n for k in range(n)]]


def _curb(b, rim, z, rng, h=0.06, w=0.03):
    """A curb of small stones along an outline (as bo_garden.flower_bed's)."""
    n = len(rim)
    for k in range(n):
        p, q = rim[k], rim[(k + 1) % n]
        L = math.dist(p, q)
        if L < 0.02:
            continue
        ux, uy = (q[0] - p[0]) / L, (q[1] - p[1]) / L
        cx, cy = (p[0] + q[0]) / 2, (p[1] + q[1]) / 2
        b.obox((t(cx), t(cy), t(z + h)), (t(ux * (L / 2 - 0.004)), t(uy * (L / 2 - 0.004)), 0),
               (t(-uy * w), t(ux * w), 0), (0, 0, t(h)), "stone", stage=0.9, tint=rng.uniform(0.3, 0.6))


@makes("plant", "soil")
@finishing
def lawn(b, x0, y0, x1, y1, rng, keep=(), flowers=("flower_red", "flower_white"), clumps=3, name="lawn"):
    """A lawn in a curb of small stones: earth to 8 cm, turf to 10 cm, tufts of grass over it, clumps of flowers;
    `keep` circles (x, y, r) where trees and shrubs stand (no flowers there). A solid the plants stand on."""
    poly = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
    b.solid(name, t(x0), t(y0), 0, t(x1), t(y1), t(LAWN), block="bed")
    G._slab(b, poly, 0.0, LAWN - 0.02, "soil", 0.9, 0.35)
    G._slab(b, [(x0 + 0.03, y0 + 0.03), (x1 - 0.03, y0 + 0.03), (x1 - 0.03, y1 - 0.03), (x0 + 0.03, y1 - 0.03)],
            LAWN - 0.021, LAWN, "grass", 0.93, rng.uniform(0.4, 0.6))
    _curb(b, poly, 0.0, rng, h=0.065)
    if not b.detail:
        return
    free = lambda x, y, m: all(math.dist((x, y), (kx, ky)) > kr + m for kx, ky, kr in keep)
    for _ in range(int((x1 - x0) * (y1 - y0) * 22)):  # tufts over the turf
        x, y = rng.uniform(x0 + 0.08, x1 - 0.08), rng.uniform(y0 + 0.08, y1 - 0.08)
        if not free(x, y, 0.02):
            continue
        for _k in range(3):
            a = rng.uniform(0, 6.28)
            tip = (x + 0.04 * math.cos(a), y + 0.04 * math.sin(a), LAWN + rng.uniform(0.04, 0.08))
            b.strand((t(x), t(y), t(LAWN)), tuple(t(v) for v in tip), t(0.02), "grass", stage=0.94, tint=rng.uniform(0.3, 0.8))
    for c in range(clumps):  # clumps of flowers in the turf
        for _ in range(20):
            cx, cy = rng.uniform(x0 + 0.2, x1 - 0.2), rng.uniform(y0 + 0.2, y1 - 0.2)
            if free(cx, cy, 0.22):
                break
        else:
            continue
        for k in range(5):
            a = 2 * math.pi * k / 5 + rng.uniform(-0.3, 0.3)
            fx, fy = cx + 0.1 * math.cos(a), cy + 0.1 * math.sin(a)
            G._flower(b, fx, fy, LAWN, flowers[c % len(flowers)], rng)


def marble_bench(b, x0, x1, y, z, rng, back=True, name="bench"):
    """A marble bench along x, its back at y (the seat to y + 0.42, facing south): two end blocks carved as lion's
    legs, the seat slab, a back with a rolled top."""
    b.solid(name, t(x0), t(y), t(z), t(x1), t(y + 0.44), t(z + (0.86 if back else 0.45)))
    for k, ex in enumerate((x0 + 0.02, x1 - 0.14)):
        b.cbox(t(ex), t(y + 0.06), t(z), t(0.12), t(0.36), t(0.38), t(0.01), "marble", stage=0.6, tint=0.55)
        if b.detail:  # the lion's paw at its foot, forward
            K.blob(b, (ex + 0.06, y + 0.39, z + 0.04), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda a, e, f: 0.055 * (0.8 if e > 0.3 else 1.0), "marble", rings=6, segs=10, stage=0.6, tint=0.6)
            b.tube_path([(t(ex + 0.06), t(y + 0.42), t(z + 0.3)), (t(ex + 0.06), t(y + 0.44), t(z + 0.34))],
                        t(0.03), "marble", sides=8, stage=0.61)
    b.cbox(t(x0), t(y + 0.02), t(z + 0.38), t(x1 - x0), t(0.42), t(0.07), t(0.015), "marble", stage=0.62, tint=0.62)
    if back:
        b.cbox(t(x0 + 0.04), t(y), t(z + 0.45), t(x1 - x0 - 0.08), t(0.08), t(0.36), t(0.012), "marble", stage=0.63, tint=0.58)
        b.tube_path([(t(x0 + 0.04), t(y + 0.04), t(z + 0.81)), (t(x1 - 0.04), t(y + 0.04), t(z + 0.81))], t(0.045),
                    "marble", sides=10 if b.detail else 5, stage=0.64)


def _urn(b, x, y, z, s=1.0, flowers=None, rng=None, name="urn"):
    """A marble urn on a foot, two scroll handles, a gilt band; filled with earth and flowers when `flowers`."""
    h, r = 0.55 * s, 0.22 * s
    b.solid(name, t(x - r * 1.35), t(y - r * 1.35), t(z), t(x + r * 1.35), t(y + r * 1.35), t(z + h))
    prof = [(0.45, 0.0), (0.5, 0.05), (0.25, 0.12), (0.28, 0.22), (0.75, 0.42), (0.95, 0.68), (0.9, 0.86), (1.05, 0.95),
            (1.08, 1.0)]
    b.lathe(t(x), t(y), t(z), [(t(r * a), t(h * c)) for a, c in prof] + [(t(0.0), t(h * 0.97))], "marble",
            sides=28 if b.detail else 8, stage=0.9, tint=0.62, smooth=2 if b.detail else 0)
    if b.detail:
        b.lathe(t(x), t(y), t(z + h * 0.62), [(t(r * 0.94), 0), (t(r * 0.97), t(0.01)), (t(r * 0.97), t(0.04)), (t(r * 0.94), t(0.05))],
                "gilt_bronze", sides=28, stage=0.91, tint=0.55)
        for side in (-1, 1):
            b.tube_path([(t(x + side * r * 0.85), t(y), t(z + h * 0.55)), (t(x + side * r * 1.25), t(y), t(z + h * 0.7)),
                         (t(x + side * r * 1.15), t(y), t(z + h * 0.9)), (t(x + side * r * 0.95), t(y), t(z + h * 0.92))],
                        t(0.02 * s), "marble", sides=8, stage=0.91)
    if flowers:
        _urn_flowers(b, x, y, z + h * 0.97, r, flowers, rng)


@makes("plant", "soil")
@finishing
def _urn_flowers(b, x, y, z, r, colour, rng):
    b.lathe(t(x), t(y), t(z - 0.01), [(t(r * 1.0), 0), (t(r * 0.9), t(0.03)), (t(0.0), t(0.04))], "soil", sides=12, stage=0.93)
    n = 16 if b.detail else 0
    if not b.detail:
        b.lathe(t(x), t(y), t(z), [(t(r * 0.95), 0), (t(r * 1.2), t(0.12)), (t(r * 0.4), t(0.25))], "leaves", sides=6, stage=0.95)
    for k in range(n):
        a = 2 * math.pi * k / n + rng.uniform(-0.2, 0.2)
        tip = (x + r * 1.15 * math.cos(a), y + r * 1.15 * math.sin(a), z + rng.uniform(0.08, 0.22))
        b.strand((t(x + 0.03 * math.cos(a)), t(y + 0.03 * math.sin(a)), t(z + 0.02)), tuple(t(v) for v in tip), t(0.06),
                 "leaves", stage=0.94, tint=rng.uniform(0.3, 0.8))
        if k % 2 == 0:
            D.blossom(b, tip, 0.04, colour, stage=0.95, tint=rng.uniform(0.4, 0.8))


def _pine_cone(b, x, y, z, s=1.0):
    """A gilt bronze pine cone on a leaf collar (a column's crown)."""
    b.lathe(t(x), t(y), t(z), [(t(0.14 * s), 0), (t(0.17 * s), t(0.05 * s)), (t(0.1 * s), t(0.08 * s))], "gilt_bronze",
            sides=16 if b.detail else 6, stage=0.95, tint=0.5)
    prof = [(0.1, 0.0), (0.15, 0.08), (0.16, 0.18), (0.13, 0.3), (0.08, 0.4), (0.0, 0.46)]
    b.lathe(t(x), t(y), t(z + 0.07 * s), [(t(r * s), t(h * s)) for r, h in prof], "gilt_bronze", sides=24 if b.detail else 6,
            stage=0.95, tint=0.62, smooth=2 if b.detail else 0,
            shape=(lambda a: 1.0 + 0.07 * abs(math.sin(6 * a))) if b.detail else None)


def corinthian(b, x, y, z, h, r, rng, group="column"):
    """A Corinthian column of marble: a base of two tori, a fluted shaft, the bell of its capital in two rows of
    acanthus leaves curling out, small volutes under the corners of the abacus."""
    b.solid("column", t(x - r * 1.5), t(y - r * 1.5), t(z), t(x + r * 1.5), t(y + r * 1.5), t(z + h), block=group)
    cap = 2.4 * r  # the capital's height
    z0, z1 = z + 0.6 * r, z + h - cap
    if not b.detail:
        b.lathe(t(x), t(y), t(z), [(t(r * 1.4), 0), (t(r * 1.4), t(0.5 * r)), (t(r), t(0.6 * r)), (t(r * 0.86), t(h - cap)),
                                   (t(r * 1.25), t(h - 0.2 * r)), (t(0.0), t(h - 0.2 * r))], "marble", sides=12, stage=0.4, tint=0.6)
        b.box(t(x - r * 1.4), t(y - r * 1.4), t(z + h - 0.2 * r), t(r * 2.8), t(r * 2.8), t(0.2 * r), "marble", stage=0.44)
        return
    b.lathe(t(x), t(y), t(z), [(t(r * 1.45), 0), (t(r * 1.45), t(0.15 * r)), (t(r * 1.3), t(0.3 * r)), (t(r * 1.18), t(0.36 * r)),
                               (t(r * 1.28), t(0.48 * r)), (t(r), t(0.6 * r))], "marble", sides=32, stage=0.38, tint=0.6)
    shaft = [(t(r * (1.0 - 0.14 * f + 0.04 * math.sin(math.pi * f))), t(z1 - z0) * f) for f in [i / 10 for i in range(11)]]
    b.lathe(t(x), t(y), t(z0), shaft, "marble", sides=48, stage=0.4, tint=rng.uniform(0.55, 0.7),
            shape=lambda a: 1.0 - 0.05 * abs(math.sin(12 * a)))
    rb = r * 0.86
    b.lathe(t(x), t(y), t(z1), [(t(rb), 0), (t(rb * 1.02), t(cap * 0.5)), (t(rb * 1.25), t(cap * 0.92)), (t(0.0), t(cap * 0.92))],
            "marble", sides=32, stage=0.42, tint=0.62)  # the bell
    for row, (hz, n, reach) in enumerate(((0.42, 8, 0.32), (0.72, 8, 0.28))):
        for k in range(n):
            a = 2 * math.pi * (k + 0.5 * row) / n
            ca, sa = math.cos(a), math.sin(a)
            root = (x + rb * 1.0 * ca, y + rb * 1.0 * sa, z1 + cap * 0.04 + row * cap * 0.28)
            mid = (x + (rb + reach * r * 0.5) * ca, y + (rb + reach * r * 0.5) * sa, z1 + cap * hz)
            tip = (x + (rb + reach * r) * ca, y + (rb + reach * r) * sa, z1 + cap * (hz - 0.06))
            b.strand(tuple(t(v) for v in root), tuple(t(v) for v in mid), t(r * 0.45), "marble", stage=0.42, tint=0.6)
            b.strand(tuple(t(v) for v in mid), tuple(t(v) for v in tip), t(r * 0.38), "marble", stage=0.42, tint=0.66)
    for k in range(4):  # the volutes under the abacus' corners
        a = math.pi / 4 + k * math.pi / 2
        ca, sa = math.cos(a), math.sin(a)
        pts = []
        for i in range(13):
            u = i / 12
            rr = r * (0.22 * (1 - u) + 0.05)
            ang = 3.6 * u * math.pi
            pts.append((x + (rb * 1.2 + rr * math.cos(ang)) * ca, y + (rb * 1.2 + rr * math.cos(ang)) * sa,
                        z1 + cap * 0.8 + rr * math.sin(ang)))
        b.tube_path([tuple(t(v) for v in p) for p in pts], t(r * 0.06), "marble", sides=6, stage=0.43, caps=False)
    b.cbox(t(x - r * 1.4), t(y - r * 1.4), t(z + h - 0.2 * r), t(r * 2.8), t(r * 2.8), t(0.2 * r), t(0.015), "marble", stage=0.44,
           tint=0.65)


# --- the column --------------------------------------------------------------------------------------------------

def build_column(b, rng, story):
    """A votive column on two marble steps and a pedestal with a meander, its order and its offering by story."""
    import bo_palace as P
    import bo_growers as GR
    G.irregular_paving(b, 0.0, 0.0, 2.0, 2.0, PAVE, rng)
    z = PAVE
    for k, (a, hh) in enumerate(((0.38, 0.15), (0.52, 0.15))):
        b.solid("step %d" % (k + 1), t(a), t(a), t(z), t(2 - a), t(2 - a), t(z + hh))
        b.cbox(t(a), t(a), t(z), t(2 - 2 * a), t(2 - 2 * a), t(hh), t(0.012), "marble", stage=0.3, tint=0.55 + 0.05 * k)
        z += hh
    p0, p1 = 0.68, 1.32  # the pedestal
    b.solid("pedestal", t(p0), t(p0), t(z), t(p1), t(p1), t(z + 0.62))
    b.cbox(t(p0), t(p0), t(z), t(p1 - p0), t(p1 - p0), t(0.08), t(0.01), "marble", stage=0.32, tint=0.6)
    b.cbox(t(p0 + 0.04), t(p0 + 0.04), t(z + 0.08), t(p1 - p0 - 0.08), t(p1 - p0 - 0.08), t(0.46), t(0.01), "stone_cool",
           stage=0.34, tint=0.55)
    b.cbox(t(p0 - 0.01), t(p0 - 0.01), t(z + 0.54), t(p1 - p0 + 0.02), t(p1 - p0 + 0.02), t(0.08), t(0.01), "marble", stage=0.36,
           tint=0.62)
    if b.detail:  # a painted meander round the die, under the cornice
        D.meander(b, p0 + 0.06, p1 - 0.04, p1 - p0 - 0.12, z + 0.44, along_x=True, outward=1, unit=0.06, part="red_paint", stage=0.37)
    z += 0.62
    zc = z + 2.3  # the capital's top
    if story == "doric":
        D.doric_column(b, 1.0, 1.0, z, 2.3, radius=0.19, stage=0.4, group="column")
        m = b.mark()
        GR.owl(b, 1.0, 1.0, zc, s=2.4)
        b.solid_since("owl", m)
    elif story == "ionic":
        P.ionic(b, 1.0, 1.0, z, 2.3, 0.18, rng, group="column")
        _urn(b, 1.0, 1.0, zc, s=0.9)
    else:
        corinthian(b, 1.0, 1.0, z, 2.3, 0.18, rng)
        m = b.mark()
        _pine_cone(b, 1.0, 1.0, zc, s=1.1)
        b.solid_since("pine cone", m)
    for k, (px, py) in enumerate(((0.19, 0.19), (1.81, 0.19), (0.19, 1.81), (1.81, 1.81))):
        D.potted_plant(b, px, py, scale=0.55, rng=rng, name="pot %d" % (k + 1), z=PAVE)


# --- the connecting arch -----------------------------------------------------------------------------------------

ARCH_SPRING = PAVE + 0.30 + 0.62 + 2.3 - 0.34  # the arch springs from the capital's sides, 34 cm under the abacus' top
# (build_column), so its band clears the offering on the abacus (owl, urn, pine cone: 18 cm round the middle)


def _arch_ring(b, cx, z0, r0, r1, y0, y1, part, n, tint, a0=0.0, a1=math.pi):
    """A semicircular band in the x-z plane round (cx, z0), radii r0-r1, from y0 to y1: a quad prism per segment."""
    for k in range(n):
        p0 = a0 + (a1 - a0) * k / n
        p1 = a0 + (a1 - a0) * (k + 1) / n
        quad = [(cx + r0 * math.cos(p0), z0 + r0 * math.sin(p0)), (cx + r1 * math.cos(p0), z0 + r1 * math.sin(p0)),
                (cx + r1 * math.cos(p1), z0 + r1 * math.sin(p1)), (cx + r0 * math.cos(p1), z0 + r0 * math.sin(p1))]
        K.plate(b, [(x, (y0 + y1) / 2, z) for x, z in quad], (0.0, 1.0, 0.0), y1 - y0, part, stage=0.6, tint=tint)


@makes("plant", "cloth")
def build_arch(b, rng):
    """The arch joining two columns side by side (Z:154: "kolumny obok siebie łączą się łukiem"): a semicircular
    marble archivolt from the abacus of the west column (its middle at x 1 m) to that of the east one (x 3 m), a
    fillet along its outer edge, a keystone with a gilt rosette, a laurel garland with red ribbons hung in front.
    No paving of its own: it stands over the gap between the two plots. The game sets one between every pair of
    neighbouring columns, turned for a pair north and south (boot.gd arches)."""
    import bo_monuments as MO
    det = b.detail
    cx, y = 2.0, 1.0
    r0, r1 = 0.6, 0.8  # the opening's radius, the archivolt's outer radius: at the abacus' top its band is 28 cm out
    z0 = ARCH_SPRING
    n = 18 if det else 7
    for k, x in enumerate((1.0, 3.0)):  # the two columns it bears on (their own models: no mesh here, their volume)
        b.solid("column %d" % (k + 1), t(x - 0.27), t(y - 0.27), t(0.0), t(x + 0.27), t(y + 0.27), t(z0 + 0.34), block="columns")
    m = b.mark()
    _arch_ring(b, cx, z0, r0, r1, y - 0.15, y + 0.15, "marble", n, 0.6)
    if det:  # a fillet along the outer edge, on both faces
        for f in (-1, 1):
            _arch_ring(b, cx, z0, r1 - 0.05, r1 + 0.02, y + f * 0.15, y + f * 0.17, "marble", n, 0.68)
        # the keystone: a block standing out of the ring at its crown, a gilt rosette on its south face
        b.cbox(t(cx - 0.09), t(y - 0.18), t(z0 + r0 - 0.04), t(0.18), t(0.36), t(r1 - r0 + 0.1), t(0.008), "marble", stage=0.62,
               tint=0.66)
        K.revolve(b, (cx, y + 0.18, z0 + (r0 + r1) / 2 + 0.03), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.06, 0.004), (0.05, 0.016), (0.0, 0.022)],
                  "gilt_bronze", sides=12, tint=0.6)
    b.solid_since("arch", m)
    if det:  # the garland: a laurel twig hung from the springings, sagging under the arch's crown, in front of it
        m = b.mark()
        yg = y + 0.24
        pts = [(cx + u * (r1 - 0.05), yg, z0 + 0.05 - 0.38 * (1 - u * u)) for u in [-1 + 2 * k / 16 for k in range(17)]]
        b.tube_path([tuple(t(v) for v in p) for p in pts], t(0.02), "bark", sides=5, stage=0.65, caps=True)
        for k in range(1, 16):
            p, q = pts[k], pts[k + 1]
            for side in (-1, 1):  # leaves on both sides of the twig, pointing along it
                tip = (q[0] + 0.02, yg + 0.03, q[2] + side * 0.06)
                b.strand(tuple(t(v) for v in p), tuple(t(v) for v in tip), t(0.05), "leaves", stage=0.66, tint=0.5 + 0.1 * (k % 3) / 3)
        for sx in (-1, 1):  # red ribbons tied at the ends, hanging
            e = pts[0] if sx < 0 else pts[-1]
            b.tube_path([tuple(t(v) for v in p) for p in [(e[0], yg, e[2]), (e[0] + sx * 0.03, yg + 0.01, e[2] - 0.15),
                                                          (e[0] - sx * 0.01, yg + 0.01, e[2] - 0.32)]],
                        t(0.012), "scarlet_cloth", sides=4, stage=0.66)
        b.solid_since("garland", m)


# --- the park ----------------------------------------------------------------------------------------------------

@makes("plant", "soil")
def build_park(b, rng, story):
    """A lawn over the whole plot with a tree or shrubs by story."""
    import bo_palace as P
    import bo_podium as PO
    import bo_elite as E
    if story == "olive":
        keep = ((1.0, 1.0, 0.45), (0.35, 1.65, 0.22), (1.65, 1.65, 0.22))
        lawn(b, 0.02, 0.02, 1.98, 1.98, rng, keep=keep, flowers=("flower_red", "flower_yellow"))
        PO._olive(b, 1.0, 1.0, 1.15)  # its trunk's box from 10 cm: on the turf
        for k, (x, y, _r) in enumerate(keep[1:]):
            G.shrub(b, x, y, LAWN, 0.4, "box", rng, name="box %d" % (k + 1))
    elif story == "cypress":
        keep = ((0.5, 0.5, 0.45), (1.5, 0.5, 0.45), (0.5, 1.55, 0.25), (1.5, 1.55, 0.25))
        lawn(b, 0.02, 0.02, 1.98, 1.98, rng, keep=keep, flowers=("flower_white", "flower_red"), clumps=2)
        for x, y, _r in keep[:2]:
            P.cypress(b, rng, x, y, z=LAWN, h=3.2 + rng.uniform(-0.3, 0.4))
        for k, (x, y, _r) in enumerate(keep[2:]):
            G.shrub(b, x, y, LAWN, 0.45, "rosemary", rng, name="rosemary %d" % (k + 1))
    else:
        keep = ((1.2, 1.15, 0.45), (0.55, 0.55, 0.28), (1.6, 0.4, 0.26), (0.4, 1.6, 0.26), (1.75, 1.75, 0.2))
        lawn(b, 0.02, 0.02, 1.98, 1.98, rng, keep=keep, flowers=("flower_yellow", "flower_white"), clumps=2)
        G.shrub(b, 1.2, 1.15, LAWN, 0.8, "oleander", rng, name="oleander")  # the big piece, toward the camera
        with b.raised(t(LAWN)):
            E.herm(b, 0.55, 0.55)
        for k, (x, y, _r) in enumerate(keep[2:]):
            G.shrub(b, x, y, LAWN, 0.4 if k < 2 else 0.32, "myrtle", rng, name="myrtle %d" % (k + 1))


# --- the bench ---------------------------------------------------------------------------------------------------

@makes("plant", "soil")
def build_bench(b, rng, story):
    """A marble bench on paving, facing south; behind it a tree, cypresses or pots by story."""
    import bo_palace as P
    import bo_podium as PO
    G.irregular_paving(b, 0.0, 1.12, 2.0, 2.0, PAVE, rng)
    marble_bench(b, 0.3 if story != "pots" else 0.52, 1.7 if story != "pots" else 1.48, 1.14, PAVE, rng)
    if story == "laurel":  # the olive's crown over the bench's back (from 0.99 m), its trunk behind it
        lawn(b, 0.02, 0.02, 1.98, 1.12, rng, keep=((1.0, 0.95, 0.3),), clumps=2)
        PO._olive(b, 1.0, 0.95, 1.1)
    elif story == "cypress":
        lawn(b, 0.02, 0.02, 1.98, 1.12, rng, keep=((0.5, 0.5, 0.45), (1.5, 0.5, 0.45)), clumps=3)
        for x in (0.5, 1.5):
            P.cypress(b, rng, x, 0.5, z=LAWN, h=2.8 + rng.uniform(-0.2, 0.3))
    else:
        lawn(b, 0.02, 0.02, 1.98, 1.12, rng, clumps=4, flowers=("flower_red", "flower_yellow", "flower_white"))
        D.amphora(b, 0.25, 1.2, scale=0.9, rng=rng, name="amphora 1", z=PAVE)
        D.amphora(b, 1.75, 1.2, scale=0.9, rng=rng, name="amphora 2", z=PAVE)
        D.potted_plant(b, 1.72, 1.78, scale=0.6, rng=rng, name="pot", z=PAVE, bloom="flower_red")


# --- the flower garden -------------------------------------------------------------------------------------------

GARDEN_COLOURS = {"urn": ("flower_red", "flower_white"), "cypress": ("flower_yellow", "flower_red"),
                  "well": ("flower_white", "flower_yellow")}


def _garden_beds():
    """Four beds round a round middle, paths 0.5 m wide between them (metres, the 4 x 4 m plot)."""
    beds = []
    for sx in (-1, 1):
        for sy in (-1, 1):
            q = [(0.15, 0.15), (1.75, 0.15), (1.75, 1.2), (1.2, 1.2), (1.2, 1.75), (0.15, 1.75)]  # the north-west one
            f = lambda x, y: (2 + sx * (2 - x), 2 + sy * (2 - y))
            pts = [f(x, y) for x, y in q]
            pieces = [[f(x, y) for x, y in ((0.15, 0.15), (1.75, 0.15), (1.75, 1.2), (0.15, 1.2))],
                      [f(x, y) for x, y in ((0.15, 1.2), (1.2, 1.2), (1.2, 1.75), (0.15, 1.75))]]
            if sx * sy < 0:
                pts.reverse()
                pieces = [list(reversed(pc)) for pc in pieces]
            beds.append(((sx, sy), pts, pieces))
    return beds


@makes("plant", "soil")
def build_flower_garden(b, rng, story):
    """Four raised beds of flowers in stone curbs, box at their outer corners (myrtle at the back), paths of fine
    paving between them, the story's piece in the round middle."""
    import bo_palace as P
    beds = _garden_beds()
    skip = lambda x, y: any(G._inside_margin(pc, x, y, 0.02) for _, _, pieces in beds for pc in pieces)
    G.irregular_paving(b, 0.0, 0.0, 4.0, 4.0, PAVE, rng, skip=skip)
    colours = GARDEN_COLOURS[story]
    for k, ((sx, sy), pts, pieces) in enumerate(beds):
        cx, cy = 2 + sx * 1.55, 2 + sy * 1.55  # the bed's outer corner
        kind = "myrtle" if sy < 0 else "box"
        G.flower_bed(b, pieces, pts, PAVE, rng, colours if k % 2 == 0 else colours[::-1], shrubs=((cx, cy, 0.42, kind),),
                     name="bed %d" % (k + 1))
    if story == "urn":
        b.solid("plinth", t(1.68), t(1.68), t(PAVE), t(2.32), t(2.32), t(PAVE + 0.4))
        b.cbox(t(1.68), t(1.68), t(PAVE), t(0.64), t(0.64), t(0.1), t(0.01), "marble", stage=0.5, tint=0.6)
        b.cbox(t(1.74), t(1.74), t(PAVE + 0.1), t(0.52), t(0.52), t(0.3), t(0.01), "stone_cool", stage=0.52, tint=0.55)
        _urn(b, 2.0, 2.0, PAVE + 0.4, s=1.1, flowers=colours[0], rng=rng)
    elif story == "cypress":
        P.cypress(b, rng, 2.0, 2.0, z=PAVE, h=2.4, potted=True)
    else:
        _puteal(b, 2.0, 2.0, PAVE, rng)


def _puteal(b, x, y, z, rng):
    """A round marble wellhead with a moulded rim, a bronze bucket standing on it, dark water deep in the shaft."""
    r0, r1, h = 0.28, 0.4, 0.72
    b.solid("wellhead", t(x - r1), t(y - r1), t(z), t(x + r1), t(y + r1), t(z + h))
    prof = [(r1, 0.0), (r1, 0.08), (r1 - 0.04, 0.12), (r1 - 0.05, h - 0.12), (r1, h - 0.06), (r1, h), (r0, h), (r0, 0.06)]
    b.lathe(t(x), t(y), t(z), [(t(a), t(c)) for a, c in prof], "marble", sides=32 if b.detail else 10, stage=0.5, tint=0.6)
    b.lathe(t(x), t(y), t(z + 0.04), [(t(r0), 0), (t(0.0), 0.0)], "stone_cool", sides=24 if b.detail else 8, stage=0.5, tint=0.2)
    if b.detail:  # a garland carved round its middle
        for k in range(12):
            a0 = 2 * math.pi * k / 12
            pts = [(x + (r1 - 0.035) * math.cos(a0 + 0.52 * u), y + (r1 - 0.035) * math.sin(a0 + 0.52 * u),
                    z + 0.48 - 0.1 * math.sin(math.pi * u)) for u in [i / 6 for i in range(7)]]
            b.tube_path([tuple(t(v) for v in q) for q in pts], t(0.022), "marble", sides=6, stage=0.52)
    bx, by = x + 0.3, y + 0.05  # the bucket on the rim, toward the camera
    b.prop("bucket", t(bx - 0.13), t(by - 0.13), t(z + h), t(bx + 0.13), t(by + 0.13), t(z + h + 0.34))
    b.lathe(t(bx), t(by), t(z + h), [(t(0.09), 0), (t(0.12), t(0.2)), (t(0.11), t(0.2)), (t(0.08), t(0.02))], "bronze",
            sides=20 if b.detail else 6, stage=0.95, tint=0.45)
    b.tube_path([(t(bx - 0.115), t(by), t(z + h + 0.2)), (t(bx), t(by), t(z + h + 0.32)), (t(bx + 0.115), t(by), t(z + h + 0.2))],
                t(0.008), "bronze", sides=5, stage=0.95)


# --- the gazebo --------------------------------------------------------------------------------------------------

GAZEBO_Z = 0.3  # the stylobate's top
COL_H = 2.4


def build_gazebo(b, rng, story):
    """A stylobate of two steps, four Doric columns, a marble architrave, timber rafters across it under a climbing
    plant; two marble benches and a round table under it."""
    for k, (a, z0, z1) in enumerate(((0.12, 0.0, 0.15), (0.3, 0.15, GAZEBO_Z))):
        b.solid("step %d" % (k + 1), t(a), t(a), t(z0), t(4 - a), t(4 - a), t(z1))
        b.cbox(t(a), t(a), t(z0), t(4 - 2 * a), t(4 - 2 * a), t(z1 - z0), t(0.012), "stone" if k == 0 else "marble",
               stage=0.2 + 0.05 * k, tint=0.55)
    if b.detail:  # the floor's slabs: joints scored in a grid of 0.66 m
        for i in range(1, 5):
            v = 0.3 + 3.4 * i / 5
            b.box(t(v - 0.004), t(0.3), t(GAZEBO_Z), t(0.008), t(3.4), t(0.002), "mortar", stage=0.26)
            b.box(t(0.3), t(v - 0.004), t(GAZEBO_Z), t(3.4), t(0.008), t(0.002), "mortar", stage=0.26)
    cols = ((0.72, 0.72), (3.28, 0.72), (0.72, 3.28), (3.28, 3.28))
    for x, y in cols:
        D.doric_column(b, x, y, GAZEBO_Z, COL_H, radius=0.15, stage=0.4, group="column")
    za = GAZEBO_Z + COL_H  # the architrave's foot
    for k, (x0, y0, sx, sy) in enumerate(((0.5, 0.58, 3.0, 0.28), (0.5, 3.14, 3.0, 0.28), (0.58, 0.86, 0.28, 2.28),
                                           (3.14, 0.86, 0.28, 2.28))):
        b.solid("architrave %d" % (k + 1), t(x0), t(y0), t(za), t(x0 + sx), t(y0 + sy), t(za + 0.26))
        b.cbox(t(x0), t(y0), t(za), t(sx), t(sy), t(0.26), t(0.012), "marble", stage=0.5, tint=0.6)
    if b.detail:  # a painted meander on the architrave's south and east faces
        D.meander(b, 0.62, 3.42, 2.76, za + 0.06, along_x=True, outward=1, unit=0.06, part="red_paint", stage=0.52)
    zr = za + 0.26  # the rafters lie on it
    n = 9
    for i in range(n):
        x = 0.62 + 2.76 * i / (n - 1)
        b.log((t(x), t(0.35), t(zr + 0.045)), (t(x), t(3.65), t(zr + 0.045)), t(0.045), sides=8 if b.detail else 4, stage=0.6,
              tint=0.45)
    for y in (0.72, 2.0, 3.28):  # battens across them
        b.log((t(0.4), t(y), t(zr + 0.115)), (t(3.6), t(y), t(zr + 0.115)), t(0.025), sides=6 if b.detail else 4, stage=0.62)
    b.solid("rafters", t(0.35), t(0.35), t(zr), t(3.65), t(3.65), t(zr + 0.14))
    _gazebo_plant(b, rng, story, zr + 0.14)
    b.prop("table", t(1.62), t(1.82), t(GAZEBO_Z), t(2.38), t(2.58), t(GAZEBO_Z + 0.7))
    b.lathe(t(2.0), t(2.2), t(GAZEBO_Z), [(t(0.16), 0), (t(0.16), t(0.05)), (t(0.07), t(0.1)), (t(0.06), t(0.6)),
                                         (t(0.36), t(0.63)), (t(0.37), t(0.7)), (t(0.0), t(0.7))], "marble", sides=28 if b.detail else 8,
            stage=0.8, tint=0.62)
    D.hydria(b, 2.08, 2.12, scale=0.45, rng=rng, name="jug", z=GAZEBO_Z + 0.7)
    marble_bench(b, 1.1, 2.9, 0.92, GAZEBO_Z, rng)
    for k, (px, py) in enumerate(((0.4, 3.64), (3.64, 0.4))):  # pots on the stylobate at the open corners
        D.potted_plant(b, px, py, scale=0.5, rng=rng, name="pot %d" % (k + 1), z=GAZEBO_Z)


@makes("plant", "food")
@finishing
def _gazebo_plant(b, rng, story, z):
    """The climbing plant: a stem twisting up the south-east column, leaves over the rafters, hanging down at the
    edges; grapes, roses or bindweed by story."""
    b.prop("canopy", t(0.3), t(0.3), t(z), t(3.7), t(3.7), t(z + 0.2))
    x, y = 3.28, 3.28
    pts = [(x + 0.19 * math.cos(1.2 * k), y + 0.19 * math.sin(1.2 * k), 0.05 + (z - 0.1) * k / 12) for k in range(13)]
    b.tube_path([tuple(t(v) for v in q) for q in pts], t(0.03), "bark", sides=6 if b.detail else 4, stage=0.9)
    tint0 = {"vine": 0.55, "roses": 0.35, "ivy": 0.15}[story]
    if not b.detail:
        b.box(t(0.32), t(0.32), t(z), t(3.36), t(3.36), t(0.12), "leaves", stage=0.92, tint=tint0)
        for x0, y0, sx, sy in ((0.32, 3.56, 3.36, 0.12), (3.56, 0.32, 0.12, 3.36)):
            b.box(t(x0), t(y0), t(z - 0.35), t(sx), t(sy), t(0.35), "leaves", stage=0.92, tint=tint0)
        return
    for _ in range(1300):
        lx, ly = rng.uniform(0.35, 3.65), rng.uniform(0.35, 3.65)
        lz = z + rng.uniform(-0.02, 0.12)
        tip = (lx + rng.uniform(-0.14, 0.14), ly + rng.uniform(-0.14, 0.14), lz + rng.uniform(-0.03, 0.06))
        b.strand((t(lx), t(ly), t(lz)), tuple(t(v) for v in tip), t(rng.uniform(0.1, 0.14)), "leaves", stage=0.92,
                 tint=tint0 + rng.uniform(-0.15, 0.3))
    for _ in range(140):  # hanging down at the south and east edges, toward the camera
        if rng.random() < 0.5:
            lx, ly = rng.uniform(0.4, 3.6), rng.uniform(3.5, 3.64)
        else:
            lx, ly = rng.uniform(3.5, 3.64), rng.uniform(0.4, 3.6)
        drop = rng.uniform(0.12, 0.35)
        b.strand((t(lx), t(ly), t(z)), (t(lx), t(ly), t(z - drop)), t(0.07), "leaves", stage=0.92, tint=tint0 + rng.uniform(0, 0.3))
    if story == "vine":
        for _ in range(9):
            gx, gy = rng.uniform(0.9, 3.1), rng.uniform(0.9, 3.1)
            b.lathe(t(gx), t(gy), t(z - 0.16), [(t(0.005), 0), (t(0.04), t(0.04)), (t(0.05), t(0.1)), (t(0.012), t(0.16))], "grape",
                    sides=8, stage=0.92, tint=0.3, smooth=2, shape=lambda a: 1.0 + 0.15 * abs(math.sin(3 * a)))
    else:
        colour, n, r = ("flower_red", 90, 0.045) if story == "roses" else ("flower_white", 70, 0.035)
        for _ in range(n):
            lx, ly = rng.uniform(0.4, 3.6), rng.uniform(0.4, 3.6)
            if rng.random() < 0.4:
                lx, ly = (rng.uniform(0.4, 3.6), 3.6) if rng.random() < 0.5 else (3.6, rng.uniform(0.4, 3.6))
            D.blossom(b, (lx, ly, z + rng.uniform(0.08, 0.16)), r, colour, stage=0.95, tint=rng.uniform(0.4, 0.8))


# --- the hedge maze ----------------------------------------------------------------------------------------------

HEDGE_T = 0.36  # a hedge's thickness
RINGS = ((2.72, 1.15, "s"), (1.92, 1.05, "n"), (1.12, 0.95, "s"))  # half size, height, the gap's side


def _hedge(b, x0, y0, x1, y1, h, rng, name):
    """A clipped box hedge: a run of blocks 0.5-0.8 m long, each its own shade and a little higher or lower; leaves
    standing out of its faces close up."""
    along_x = (x1 - x0) >= (y1 - y0)
    L = (x1 - x0) if along_x else (y1 - y0)
    b.solid(name, t(x0), t(y0), 0, t(x1), t(y1), t(h + 0.03))
    b.cbox(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(h), t(0.08), "leaves", stage=0.9, tint=rng.uniform(0.08, 0.16))
    if not b.detail:
        return
    for _ in range(int(L * 30)):  # leaves out of the top and the faces
        a = rng.uniform(0.04, L - 0.04)
        side = rng.choice((-1, 1, 0))
        if side == 0:
            px, py = (x0 + a, rng.uniform(y0 + 0.05, y1 - 0.05)) if along_x else (rng.uniform(x0 + 0.05, x1 - 0.05), y0 + a)
            root, tip = (px, py, h - 0.02), (px + rng.uniform(-0.04, 0.04), py + rng.uniform(-0.04, 0.04), h + 0.03)
        else:
            zz = rng.uniform(0.15, h - 0.1)
            if along_x:
                fy = y1 if side > 0 else y0
                root, tip = (x0 + a, fy - side * 0.02, zz), (x0 + a + rng.uniform(-0.04, 0.04), fy + side * 0.025, zz + 0.04)
            else:
                fx = x1 if side > 0 else x0
                root, tip = (fx - side * 0.02, y0 + a, zz), (fx + side * 0.025, y0 + a + rng.uniform(-0.04, 0.04), zz + 0.04)
        b.strand(tuple(t(v) for v in root), tuple(t(v) for v in tip), t(0.07), "leaves", stage=0.91, tint=rng.uniform(0.05, 0.4))


@makes("plant", "soil")
def build_hedge_maze(b, rng, story):
    """Three square rings of clipped box round the middle, each open on one side (south, north, south), a hedge
    across the way between them (west between the outer two, east between the inner two), so the path winds round;
    sand underfoot; the story's piece in the middle."""
    import bo_palace as P
    import bo_elite as E
    C, ht = 3.0, HEDGE_T / 2
    b.solid("sand", 0, 0, 0, t(6.0), t(6.0), t(0.03), block="paving")
    b.box(0, 0, 0, t(6.0), t(6.0), t(0.03), "sand", stage=0.05, tint=0.5)
    gap = 0.34  # half the openings' width
    for r, (hs, h, side) in enumerate(RINGS):
        lo, hi = C - hs, C + hs
        runs = []
        for y_, s_ in ((lo, "n"), (hi, "s")):
            if s_ == side:
                runs += [(lo - ht, y_ - ht, C - gap, y_ + ht), (C + gap, y_ - ht, hi + ht, y_ + ht)]
            else:
                runs.append((lo - ht, y_ - ht, hi + ht, y_ + ht))
        for x_ in (lo, hi):
            runs.append((x_ - ht, lo + ht, x_ + ht, hi - ht))
        for k, (x0, y0, x1, y1) in enumerate(runs):
            _hedge(b, x0, y0, x1, y1, h, rng, "hedge %d.%d" % (r + 1, k + 1))
    for k, (x0, x1, h) in enumerate(((C - RINGS[0][0] + ht, C - RINGS[1][0] - ht, 1.05), (C + RINGS[2][0] + ht, C + RINGS[1][0] - ht, 0.95))):
        _hedge(b, x0, C - ht, x1, C + ht, h, rng, "hedge across %d" % (k + 1))
    if story == "herm":
        with b.raised(t(0.03)):
            E.herm(b, C, C)
    elif story == "cypress":
        P.cypress(b, rng, C, C, z=0.03, h=3.0)
    else:
        b.solid("plinth", t(C - 0.3), t(C - 0.3), 0, t(C + 0.3), t(C + 0.3), t(0.36))
        b.cbox(t(C - 0.3), t(C - 0.3), 0, t(0.6), t(0.6), t(0.36), t(0.012), "marble", stage=0.5, tint=0.6)
        _urn(b, C, C, 0.36, s=1.0, flowers="flower_red", rng=rng)


# --- the fish pond -----------------------------------------------------------------------------------------------

POND_C = (4.0, 3.9)
POND_R = 2.55
CURB_TOP, WATER = 0.3, 0.22


def _pond_r(a):
    """The pond's soft wavy outline: its radius at angle a."""
    return POND_R * (1.0 + 0.07 * math.sin(3 * a + 0.6) + 0.05 * math.cos(5 * a + 1.1))


@makes("plant", "soil", "water", "food")
def build_fish_pond(b, rng, story):
    """A raised pond with a soft wavy edge in a curb of stone blocks under marble copings, blue water, fish under its
    face, reeds at the back, paving round it, cypresses in the back corners, a bench at the back facing the camera."""
    import bo_palace as P
    import bo_podium as PO
    import bo_fishery as FI
    cx, cy = POND_C
    G.irregular_paving(b, 0.0, 0.0, 8.0, 8.0, PAVE, rng,
                       skip=lambda x, y: math.dist((x, y), (cx, cy)) < _pond_r(math.atan2(y - cy, x - cx)) + 0.2)
    n = 48 if b.detail else 20
    b.solid("pond", t(cx - POND_R * 1.13), t(cy - POND_R * 1.13), 0, t(cx + POND_R * 1.13), t(cy + POND_R * 1.13), t(WATER))
    for k in range(n):  # the curb: a stone block under a marble coping per step of the outline
        a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
        g = 0.004 if b.detail else 0.0
        quad = []
        for a, rr in ((a0 + g, 0.0), (a1 - g, 0.0), (a1 - g, 0.24), (a0 + g, 0.24)):
            r_ = _pond_r(a) + rr
            quad.append((cx + r_ * math.cos(a), cy + r_ * math.sin(a)))
        G._slab(b, quad, 0.0, CURB_TOP - 0.07, "stone", 0.2, rng.uniform(0.35, 0.6))
        cop = []
        for a, rr in ((a0 + g, -0.03), (a1 - g, -0.03), (a1 - g, 0.27), (a0 + g, 0.27)):
            r_ = _pond_r(a) + rr
            cop.append((cx + r_ * math.cos(a), cy + r_ * math.sin(a)))
        G._slab(b, cop, CURB_TOP - 0.07, CURB_TOP, "marble", 0.3, rng.uniform(0.5, 0.7))
    rim = [(cx + (_pond_r(2 * math.pi * k / n) - 0.005) * math.cos(2 * math.pi * k / n),
            cy + (_pond_r(2 * math.pi * k / n) - 0.005) * math.sin(2 * math.pi * k / n)) for k in range(n)]
    floor = []
    for k in range(n):  # the floor of blue-grey stone, the water over it
        p, q = rim[k], rim[(k + 1) % n]
        floor += b.poly([(t(cx), t(cy), t(0.02)), (t(q[0]), t(q[1]), t(0.02)), (t(p[0]), t(p[1]), t(0.02))], "stone_cool",
                        stage=0.25, tint=0.3)
    b.two_sided.update(floor)
    face = []
    for k in range(n):
        p, q = rim[k], rim[(k + 1) % n]
        face += b.poly([(t(cx), t(cy), t(WATER)), (t(q[0]), t(q[1]), t(WATER)), (t(p[0]), t(p[1]), t(WATER))], "water", stage=0.99)
    b.two_sided.update(face)
    b.water(face, pool=((t(cx), t(cy)), 0, 0.0, 0.0))
    if b.detail:
        for k in range(7):  # the fish under the face
            a = 2 * math.pi * k / 7 + rng.uniform(-0.3, 0.3)
            rr = rng.uniform(0.6, 1.8)
            FI.real_fish(b, cx + rr * math.cos(a), cy + rr * math.sin(a), WATER - rng.uniform(0.06, 0.12), rng.uniform(0.22, 0.32),
                         rng, yaw=a + math.pi / 2 + rng.uniform(-0.4, 0.4))
    _reeds(b, rng)
    if story == "lilies":
        _lilies(b, rng)
    elif story == "bridge":
        _bridge(b, rng)
    else:
        b.solid("island", t(cx + 0.3 - 0.75), t(cy - 0.75), 0, t(cx + 0.3 + 0.75), t(cy + 0.75), t(WATER + 0.1))
        isl = [(cx + 0.3 + 0.7 * (1 + 0.1 * math.sin(3 * a)) * math.cos(a), cy + 0.7 * (1 + 0.1 * math.sin(3 * a)) * math.sin(a))
               for a in [2 * math.pi * k / 14 for k in range(14)]]
        G._slab(b, isl, 0.02, WATER + 0.06, "stone", 0.3, 0.45)
        G._slab(b, [(cx + 0.3 + (px - cx - 0.3) * 0.85, cy + (py - cy) * 0.85) for px, py in isl], WATER + 0.06, WATER + 0.1,
                "soil", 0.9, 0.4)
        with b.raised(t(WATER)):
            PO._olive(b, cx + 0.3, cy, 1.15)
    for x in (0.55, 7.45):
        P.cypress(b, rng, x, 0.55, z=PAVE, h=3.4 + rng.uniform(-0.2, 0.3))
    for k, (x, y) in enumerate(((0.55, 7.4), (7.45, 7.4))):
        G.shrub(b, x, y, PAVE, 0.7, "oleander" if k == 0 else "myrtle", rng, name="shrub %d" % (k + 1))
    marble_bench(b, 3.2, 4.8, 0.18, PAVE, rng)


@makes("plant")
@finishing
def _reeds(b, rng):
    """Clumps of reeds in the water at the pond's back (north-west), their leaves long and bending."""
    cx, cy = POND_C
    for c, a in enumerate((3.6, 4.1, 4.6)):
        r = _pond_r(a) - 0.3
        x, y = cx + r * math.cos(a), cy + r * math.sin(a)
        if not b.detail:
            b.lathe(t(x), t(y), t(WATER), [(t(0.14), 0), (t(0.2), t(0.5)), (t(0.05), t(0.9))], "leaves", sides=6, stage=0.94, tint=0.65)
            continue
        for k in range(16):
            ang = rng.uniform(0, 6.28)
            tip = (x + rng.uniform(0.05, 0.22) * math.cos(ang), y + rng.uniform(0.05, 0.22) * math.sin(ang), WATER + rng.uniform(0.6, 1.0))
            b.strand((t(x + 0.04 * math.cos(ang)), t(y + 0.04 * math.sin(ang)), t(WATER)), tuple(t(v) for v in tip), t(0.025),
                     "leaves", stage=0.94, tint=rng.uniform(0.55, 0.85))


@makes("plant")
@finishing
def _lilies(b, rng):
    """Water lilies: round floating leaves with a notch, white and pink flowers among them, toward the camera."""
    cx, cy = POND_C
    for k in range(14 if b.detail else 6):
        a = rng.uniform(-0.6, 2.2)
        rr = rng.uniform(0.7, 1.9)
        x, y = cx + rr * math.cos(a), cy + rr * math.sin(a)
        r = rng.uniform(0.12, 0.2)
        ph = rng.uniform(0, 6.28)
        pts = [(x + r * math.cos(ph + 2 * math.pi * i / 12) * (0.4 if i == 0 else 1.0),
                y + r * math.sin(ph + 2 * math.pi * i / 12) * (0.4 if i == 0 else 1.0), WATER + 0.004) for i in range(12)]
        f = b.poly([tuple(t(v) for v in p) for p in reversed(pts)], "leaves", stage=0.95, tint=rng.uniform(0.4, 0.7))
        b.two_sided.update(f)
        if k % 3 == 0 and b.detail:
            D.blossom(b, (x, y, WATER + 0.04), 0.06, "flower_white" if k % 2 else "flower_red", stage=0.96, tint=0.7)


def _bridge(b, rng):
    """A wooden footbridge arched across the pond west to east: planks on two beams, railings on posts, its feet on
    stone blocks on the paving."""
    cx, cy = POND_C
    x0, x1 = cx - _pond_r(math.pi) - 0.55, cx + _pond_r(0.0) + 0.55
    w = 0.9
    for xx in (x0, x1 - 0.4):  # the abutments
        b.solid("abutment %.1f" % xx, t(xx), t(cy - 0.55), t(PAVE), t(xx + 0.4), t(cy + 0.55), t(PAVE + 0.22))
        b.cbox(t(xx), t(cy - 0.55), t(PAVE), t(0.4), t(1.1), t(0.22), t(0.015), "stone", stage=0.3, tint=0.5)
    zb = PAVE + 0.22
    rise = 0.75
    L = x1 - x0 - 0.4
    arch = lambda x: zb + rise * math.sin(math.pi * min(1.0, max(0.0, (x - x0 - 0.2) / L)))
    b.solid("deck", t(x0 + 0.2), t(cy - w / 2), t(zb), t(x1 - 0.2), t(cy + w / 2), t(zb + rise + 0.05))  # on the abutments
    for side in (-1, 1):
        yy = cy + side * (w / 2 - 0.06)
        pts = [(x0 + 0.2 + L * i / 20, yy, arch(x0 + 0.2 + L * i / 20) - 0.06) for i in range(21)]
        b.tube_path([tuple(t(v) for v in p) for p in pts], t(0.06), "dark_wood", sides=6 if b.detail else 4, stage=0.6)
        for i in range(0, 21, 4):  # the posts and the rail
            x = x0 + 0.2 + L * i / 20
            b.log((t(x), t(yy), t(arch(x))), (t(x), t(yy), t(arch(x) + 0.7)), t(0.035), sides=6 if b.detail else 4, stage=0.65)
        rail = [(x0 + 0.2 + L * i / 20, yy, arch(x0 + 0.2 + L * i / 20) + 0.7) for i in range(21)]
        b.tube_path([tuple(t(v) for v in p) for p in rail], t(0.03), "wood", sides=6 if b.detail else 4, stage=0.66)
    m = int(L / 0.16) if b.detail else 8
    for i in range(m):
        xa = x0 + 0.2 + L * (i + 0.06) / m
        xb = x0 + 0.2 + L * (i + 0.94) / m
        za, zb2 = arch(xa), arch(xb)
        b.obox((t((xa + xb) / 2), t(cy), t((za + zb2) / 2)), (t((xb - xa) / 2), 0, t((zb2 - za) / 2)), (0, t(w / 2), 0),
               (0, 0, t(0.025)), "wood", stage=0.62, tint=rng.uniform(0.35, 0.65))


# --- the boulevard's and the avenue's ornament tiles -------------------------------------------------------------

WALK = 1.35  # the sidewalk's west edge: the road is east of the tile (x 2), the game turns the tile toward it


@makes("plant", "soil")
def build_street(b, rng, kind, story):
    """One ornament tile beside a road (2 x 2 m, the road east): a sidewalk of fine paving along the road, the
    story's piece west of it. A run of tiles along a road alternates two pieces (boot.gd ornament_piece)."""
    import bo_palace as P
    import bo_podium as PO
    if story == "column":
        G.irregular_paving(b, 0.0, 0.0, 2.0, 2.0, PAVE, rng)
        x, y = 0.72, 1.0
        b.solid("plinth", t(x - 0.36), t(y - 0.36), t(PAVE), t(x + 0.36), t(y + 0.36), t(PAVE + 0.55))
        b.cbox(t(x - 0.36), t(y - 0.36), t(PAVE), t(0.72), t(0.72), t(0.1), t(0.01), "marble", stage=0.3, tint=0.6)
        b.cbox(t(x - 0.31), t(y - 0.31), t(PAVE + 0.1), t(0.62), t(0.62), t(0.37), t(0.01), "stone_cool", stage=0.32, tint=0.55)
        b.cbox(t(x - 0.35), t(y - 0.35), t(PAVE + 0.47), t(0.7), t(0.7), t(0.08), t(0.01), "marble", stage=0.34, tint=0.62)
        P.ionic(b, x, y, PAVE + 0.55, 2.5, 0.16, rng, group="column")
        zt = PAVE + 0.55 + 2.5
        m = b.mark()  # a bronze bowl of fire on the abacus: lit on feast days, here cold
        b.lathe(t(x), t(y), t(zt), [(t(0.06), 0), (t(0.08), t(0.06)), (t(0.05), t(0.09)), (t(0.17), t(0.16)), (t(0.21), t(0.24)),
                                    (t(0.19), t(0.24)), (t(0.0), t(0.2))], "bronze", sides=20 if b.detail else 6, stage=0.95, tint=0.4)
        b.solid_since("bowl", m)
        for k, py in enumerate((0.22, 1.78)):
            D.potted_plant(b, 0.3, py, scale=0.5, rng=rng, name="pot %d" % (k + 1), z=PAVE)
        return
    G.irregular_paving(b, WALK, 0.0, 2.0, 2.0, PAVE, rng)
    if story == "cypress":
        keep = ((0.68, 1.0, 0.45), (0.68, 0.28, 0.2), (0.68, 1.72, 0.2))
        lawn(b, 0.02, 0.02, WALK - 0.02, 1.98, rng, keep=keep, clumps=2, flowers=("flower_white", "flower_red"))
        P.cypress(b, rng, 0.68, 1.0, z=LAWN, h=3.0 + rng.uniform(-0.15, 0.2))
        for k, (x, y, _r) in enumerate(keep[1:]):
            G.shrub(b, x, y, LAWN, 0.36, "box", rng, name="box %d" % (k + 1))
    elif story == "olive":
        lawn(b, 0.02, 0.02, WALK - 0.02, 1.98, rng, keep=((0.82, 1.0, 0.3),), clumps=3, flowers=("flower_yellow", "flower_red"))
        PO._olive(b, 0.82, 1.0, 0.95)
    else:  # beds
        rim = [(0.12, 0.12), (WALK - 0.1, 0.12), (WALK - 0.1, 1.88), (0.12, 1.88)]
        G.flower_bed(b, [rim], rim, PAVE, rng, ("flower_red", "flower_white", "flower_yellow"),
                     shrubs=((0.66, 1.0, 0.6, "oleander"), (0.66, 0.38, 0.36, "box"), (0.66, 1.62, 0.36, "box")), name="bed")


# --- the commemorative monument ----------------------------------------------------------------------------------

MON_C = (3.0, 3.0)


@makes("plant", "soil", "cloth", "hide")
def build_monument(b, rng, story):
    """A marble platform of three steps on fine paving, a die of blue-grey stone with marble mouldings and a painted
    meander, the story's monument on it; cypresses in the back corners, laurel bushes in the front ones."""
    import bo_palace as P
    import bo_market as MK
    cx, cy = MON_C
    G.irregular_paving(b, 0.0, 0.0, 6.0, 6.0, PAVE, rng)
    z = PAVE
    for k, half in enumerate((2.05, 1.8, 1.55)):
        b.solid("step %d" % (k + 1), t(cx - half), t(cy - half), t(z), t(cx + half), t(cy + half), t(z + 0.18))
        b.cbox(t(cx - half), t(cy - half), t(z), t(2 * half), t(2 * half), t(0.18), t(0.012), "marble", stage=0.2 + 0.04 * k,
               tint=0.52 + 0.04 * k)
        z += 0.18
    if story in MO.BUILD:  # the further stories build their own base on the platform (bo_monuments, ch. 75)
        MO.BUILD[story](b, rng, cx, cy, z)
        _monument_greens(b, rng)
        return
    dh = {"statue": 2.2, "column": 1.3, "trophy": 1.9}[story]  # the die's height
    dw = {"statue": 1.5, "column": 1.4, "trophy": 1.5}[story] / 2
    b.solid("die", t(cx - dw - 0.06), t(cy - dw - 0.06), t(z), t(cx + dw + 0.06), t(cy + dw + 0.06), t(z + dh))
    b.cbox(t(cx - dw - 0.06), t(cy - dw - 0.06), t(z), t(2 * dw + 0.12), t(2 * dw + 0.12), t(0.16), t(0.012), "marble", stage=0.3,
           tint=0.6)
    b.cbox(t(cx - dw), t(cy - dw), t(z + 0.16), t(2 * dw), t(2 * dw), t(dh - 0.3), t(0.012), "stone_cool", stage=0.32, tint=0.55)
    b.cbox(t(cx - dw - 0.06), t(cy - dw - 0.06), t(z + dh - 0.14), t(2 * dw + 0.12), t(2 * dw + 0.12), t(0.14), t(0.012), "marble",
           stage=0.34, tint=0.62)
    if b.detail:  # a painted meander under the cornice, south and east (toward the camera)
        D.meander(b, cx - dw + 0.06, cy + dw, 2 * dw - 0.12, z + dh - 0.3, along_x=True, outward=1, unit=0.07, part="red_paint", stage=0.35)
        D.meander(b, cx + dw, cy - dw + 0.06, 2 * dw - 0.12, z + dh - 0.3, along_x=False, outward=1, unit=0.07, part="red_paint", stage=0.35)
    z += dh
    m = b.mark()
    if story == "statue":
        if b.detail:
            P.statue(b, cx, cy, z, height=2.7, yaw=0.6)
        else:  # the plain masses at the detailed figure's scale (statue models a 1.75 m man, figure a 1.95 m one)
            P.figure(b, cx, cy, z, None, 2.7 * 1.95 / 1.75)
        b.solid_since("statue", m)
    elif story == "column":
        corinthian(b, cx, cy, z, 4.8, 0.3, rng, group="column")
        zt = z + 4.8
        m = b.mark()
        P.tripod(b, cx, cy, zt)
        b.solid_since("tripod", m)
    else:
        _trophy(b, cx, cy, z, rng)
    _monument_greens(b, rng)


def _monument_greens(b, rng):
    import bo_palace as P
    crng = random.Random(7)  # the cypresses' own draws, the same in the detailed and the far view
    for x in (0.48, 5.52):  # cypresses in the back corners, laurel in the front ones
        P.cypress(b, crng, x, 0.48, z=PAVE, h=3.6 + crng.uniform(-0.2, 0.3))
    for k, x in enumerate((0.5, 5.5)):
        G.shrub(b, x, 5.5, PAVE, 0.75, "myrtle", rng, name="laurel %d" % (k + 1))


def _trophy(b, x, y, z, rng):
    """A tropaion, the victors' sign on the field (common knowledge): an oak trunk cut to a cross, a bronze cuirass
    on it, a crested helmet on its top, a shield hung on its arm toward the camera, two spears leaning on it."""
    import bo_market as MK
    m = b.mark()
    bar = z + 1.95  # the cross arm: the cuirass's shoulders on it, the helmet just over it
    top = bar + 0.6
    b.log((t(x), t(y), t(z)), (t(x), t(y), t(bar + 0.2)), t(0.11), sides=10 if b.detail else 5, stage=0.6, tint=0.4)
    b.log((t(x - 0.75), t(y - 0.02), t(bar)), (t(x + 0.75), t(y - 0.02), t(bar)), t(0.07), sides=8 if b.detail else 4, stage=0.62,
          tint=0.45)
    MK._cuirass(b, x, y + 0.03, bar - 0.5, 0.45)
    MK._helmet(b, x, y + 0.02, bar + 0.12, 0.5, crest="scarlet_cloth")
    MK._shield(b, (x + 0.62, y + 0.12, bar - 0.25), (0.25, 1.0, 0.0), 0.5, deco=b.detail)
    for k, sx in enumerate((-0.4, -0.55)):  # two spears leaning on the arm's west end
        foot = (x + sx - 0.25, y + 0.3 + 0.1 * k, z)
        tip = (x + sx + 0.1, y - 0.05 - 0.05 * k, top + 0.25)
        b.log(tuple(t(v) for v in foot), tuple(t(v) for v in tip), t(0.018), sides=6 if b.detail else 4, stage=0.64, tint=0.55)
        ux, uy, uz = (tip[0] - foot[0], tip[1] - foot[1], tip[2] - foot[2])
        L = math.sqrt(ux * ux + uy * uy + uz * uz)
        head = (tip[0] + ux / L * 0.25, tip[1] + uy / L * 0.25, tip[2] + uz / L * 0.25)
        b.tube_path([tuple(t(v) for v in tip), tuple(t(v) for v in head)], t(0.03), "bronze", sides=4, stage=0.65)
    b.solid_since("trophy", m)


BUILD = {"column": build_column, "park": build_park, "bench": build_bench, "flower_garden": build_flower_garden,
         "gazebo": build_gazebo, "hedge_maze": build_hedge_maze, "fish_pond": build_fish_pond}


def build(b, rng, kind, story):
    if kind in ("boulevard", "avenue"):
        build_street(b, rng, kind, story)
        return
    if kind == "commemorative_monument":
        build_monument(b, rng, story)
        return
    BUILD[kind](b, rng, story)
    if kind in ("column", "gazebo"):
        D.grass(b, rng, n=8)
