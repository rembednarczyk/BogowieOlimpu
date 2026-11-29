"""The agora and its stalls (docs/STYL-BUDOWLI.md ch. 18). Z:69-73, docs/gameplay/06-dystrybucja-handel.md: a common
agora is 3 x 6 tiles with an existing road along a long side and 3 stall slots of 2 x 2 on its other two lanes; a
grand agora 5 x 6 with the road through its middle and 3 slots each side (core/src/placement.cpp place_agora). The
agora is private (Z:73), a stall has 4 workers, sells one kind of good (data/buildings.json `sells`) and takes it
from the granary or the storehouse.

Reference (S-008, eZeus buildings/eagoraspace.cpp, efoodvendor.cpp ...): the agora's free tiles are paved
(`fAgora`), its road takes its own texture (`fAgoraRoad`), a vendor is a 2 x 2 building with an image of its own
and an overlay of its goods; the agora stands 41 px over its plan (ch. 7: 1.2 figures, about 2.2 m), the stalls'
awnings.

Ours: the model's length runs along y (12 m), its lanes along x (2 m each, as its footprint 3 x 6), the road lane
the third (x 4-6 m) in both; boot.gd turns it so that lane lies on the road. The lanes of the slots are a square paved in limestone
slabs with coloured ones in a pattern of our own (ch. 2 "Posadzki", the first square: a border of rose and
turquoise squares, violet corners, a green rhomb with a violet heart in each slot's middle), seen where a slot is
free; the road lane stays the city's road, kerbed where it meets the square. A stall stands on its slot (its
model's front, +y, toward the road, boot.gd turns it): a counter of boards, an awning in stripes of its good's
colour and undyed linen over its back third, its goods out in the open on the counter and on the ground before it
(seen from above, as the stores' rule, ch. 14), its stock under the awning; the goods show while the stall holds
them (boot.gd stall_goods). Stories (ch. 5, "Handel"): "family" a pot of herbs and a stool, "foreign" a merchant
from afar with rugs hung at the back, "festive" garlands and ribbons along the awning. Every stall flies a banner of
its good's colour with the good's sign over its front corner, and its goods lie heaped and uneven, plenty of them
(owner, 2026-11-29, S-013).
In metres; every piece whole (R-019)."""
import math
import random

import bo_detail as D
import bo_sculpt as K
from bo_detail import t
from bo_garden import _slab

PAVE = 0.12  # the square's slabs: at least 3/4 of stone's 14 cm (R-019)
LANE = 2.0
LENGTH = 12.0

# The awning's colours by the good (ch. 2: "markiza w paski w kolorze towaru"), each with undyed linen.
STRIPES = {"food": "sage_cloth", "fleece": "sky_cloth", "olive_oil": "saffron_cloth", "wine": "purple_cloth",
           "armor": "cloth", "horses": "hide"}
STALLS = {"food_vendor_stall": "food", "fleece_vendor_stall": "fleece", "oil_vendor_stall": "olive_oil",
          "wine_vendor_stall": "wine", "arms_vendor_stall": "armor", "horse_trainer_stall": "horses"}
STORIES = {"family": "rodzinny: donica z ziołami i stołek przy ladzie",
           "foreign": "kupiec z daleka: dywany zawieszone z tyłu, proporzec na tyczce",
           "festive": "świąteczny: girlandy i wstęgi wzdłuż markizy"}


# ---------------------------------------------------------------------------------------------------------- agora

def _rect_slab(b, x0, y0, x1, y1, part, tint, z0=0.0, z1=PAVE, gap=0.006):
    b.cbox(t(x0 + gap), t(y0 + gap), t(z0), t(x1 - x0 - 2 * gap), t(y1 - y0 - 2 * gap), t(z1 - z0), t(0.008), part,
           stage=0.05, tint=tint)


def _slot(b, x0, y0, rng):
    """One slot's floor (4 x 4 m): a field of 0.8 m limestone slabs inside a 0.4 m border of rose and turquoise
    squares with violet corners; in its middle a green rhomb with a violet heart, inlaid a little proud."""
    S, B = 4.0, 0.4
    n = int(round((S - 2 * B) / B))
    for k in range(n):  # the border: squares alternating rose and turquoise
        part = "rose_stone" if k % 2 == 0 else "teal_stone"
        a = B + k * B
        for (sx0, sy0) in ((x0 + a, y0), (x0 + a, y0 + S - B), (x0, y0 + a), (x0 + S - B, y0 + a)):
            _rect_slab(b, sx0, sy0, sx0 + B, sy0 + B, part, rng.uniform(0.4, 0.6))
    for (cx, cy) in ((x0, y0), (x0 + S - B, y0), (x0, y0 + S - B), (x0 + S - B, y0 + S - B)):
        _rect_slab(b, cx, cy, cx + B, cy + B, "porphyry", rng.uniform(0.4, 0.6))
    if not b.detail:
        _rect_slab(b, x0 + B, y0 + B, x0 + S - B, y0 + S - B, "stone", 0.5)
        return
    f = (S - 2 * B) / 4
    for i in range(4):
        for j in range(4):
            _rect_slab(b, x0 + B + i * f, y0 + B + j * f, x0 + B + (i + 1) * f, y0 + B + (j + 1) * f, "stone",
                       rng.uniform(0.35, 0.65))
    cx, cy = x0 + S / 2, y0 + S / 2
    for r, part, z1 in ((0.75, "green_stone", PAVE + 0.004), (0.3, "porphyry", PAVE + 0.008)):
        _slab(b, [(cx + r, cy), (cx, cy + r), (cx - r, cy), (cx, cy - r)], PAVE - 0.02, z1, part, 0.05, 0.5)


def agora(b, rng, grand=False):
    """The agora's square (its footprint 3 x 6 or 5 x 6 tiles: its lanes along x, its length along y): the lanes
    of its slots paved, the road lane (x 4-6 m) left to the city's road with a kerb of stone along each side the
    square meets it."""
    bands = ((0.0, 2 * LANE), (3 * LANE, 5 * LANE)) if grand else ((0.0, 2 * LANE),)
    for x0, x1 in bands:
        b.solid("square %d" % int(x0), t(x0), 0, 0, t(x1), t(LENGTH), t(PAVE), block="square")
        for k in range(3):
            _slot(b, x0, k * 4.0, rng)
    road0, road1 = 2 * LANE, 3 * LANE
    for x in ((road0,) if not grand else (road0, road1 - 0.16)):  # the kerb on the square's side of the road
        for k in range(12):
            b.cbox(t(x), t(k * 1.0 + 0.005), 0, t(0.16), t(0.99), t(PAVE + 0.03), t(0.015), "stone_cool", stage=0.06,
                   tint=rng.uniform(0.35, 0.6))


# ---------------------------------------------------------------------------------------------------------- stalls
# A stall's frame: 4 x 4 m on its slot, its front (+y) toward the road; it stands on the square's slabs (PAVE).

Z0 = PAVE
COUNTER = (0.5, 1.95, 3.5, 2.55)  # x0, y0, x1, y1: in the open, before the awning
TOP = Z0 + 0.85  # the counter's top
FRONT = (0.55, 2.8, 3.45, 3.55)  # the ground before the counter, for baskets and jars


def _awning(b, good, rng):
    """Four posts, the back pair taller; an awning of stripes in the good's colour and undyed linen over the back
    half, sloping to the front, a scalloped valance along its front edge."""
    # Over the back third only (the stock), the counter and the goods before it in the open: seen from above from
    # any side (a stall faces its road, which may lie away from the camera).
    back_y, front_y, back_z, front_z = 0.3, 1.55, Z0 + 2.25, Z0 + 2.0
    x0, x1 = 0.3, 3.7
    for x in (x0, x1):
        for y, z in ((back_y, back_z), (front_y, front_z)):
            b.solid("post", t(x - 0.045), t(y - 0.045), t(Z0), t(x + 0.045), t(y + 0.045), t(z + 0.02), block="post")
            b.box(t(x - 0.045), t(y - 0.045), t(Z0), t(0.09), t(0.09), t(z - Z0 + 0.02), "wood", stage=0.4, tint=0.5)
    for y, z in ((back_y, back_z), (front_y, front_z)):  # a beam across the posts' heads at the back and the front
        b.solid("beam %d" % int(y * 10), t(x0 - 0.05), t(y - 0.05), t(z - 0.06), t(x1 + 0.05), t(y + 0.05), t(z + 0.03),
                block="beam")
        b.box(t(x0 - 0.05), t(y - 0.05), t(z - 0.06), t(x1 - x0 + 0.1), t(0.1), t(0.08), "wood", stage=0.45, tint=0.5)
    n = 9 if b.detail else 5
    colour = STRIPES[good]
    for k in range(n):
        xa, xb = x0 + (x1 - x0) * k / n, x0 + (x1 - x0) * (k + 1) / n
        pts = [(xa, back_y - 0.1, back_z + 0.03), (xb, back_y - 0.1, back_z + 0.03), (xb, front_y + 0.12, front_z),
               (xa, front_y + 0.12, front_z)]
        normal = K._norm((0.0, back_z - front_z, front_y - back_y + 0.22))
        K.plate(b, pts, normal, 0.012, colour if k % 2 == 0 else "linen", stage=0.6, tint=rng.uniform(0.4, 0.6))
    if b.detail:  # the valance: a flap under each stripe's front end
        for k in range(n * 2):
            xa = x0 + (x1 - x0) * k / (n * 2)
            xb = x0 + (x1 - x0) * (k + 1) / (n * 2)
            xm = (xa + xb) / 2
            y = front_y + 0.125
            K.plate(b, [(xa, y, front_z), (xb, y, front_z), (xm, y, front_z - 0.14)], (0, 1, 0), 0.006,
                    colour if (k // 2) % 2 == 0 else "linen", stage=0.6, tint=0.5)


def _counter(b, good, rng):
    x0, y0, x1, y1 = COUNTER
    b.solid("counter", t(x0), t(y0), t(Z0), t(x1), t(y1), t(TOP), block="counter")
    for x in (x0 + 0.05, x1 - 0.12):
        for y in (y0 + 0.05, y1 - 0.12):
            b.box(t(x), t(y), t(Z0), t(0.07), t(0.07), t(TOP - Z0 - 0.07), "wood", stage=0.4, tint=0.45)
    b.box(t(x0), t(y0), t(TOP - 0.07), t(x1 - x0), t(y1 - y0), t(0.07), "wood", stage=0.45, tint=0.55)
    # A cloth hung down its front, in the awning's colour: the stall's sign to the road.
    b.box(t(x0 + 0.05), t(y1), t(Z0 + 0.25), t(x1 - x0 - 0.1), t(0.01), t(TOP - Z0 - 0.32), STRIPES[good], stage=0.6,
          tint=0.55)


def _ground_base(b, x0, y0, x1, y1):
    """A low board on the ground under baskets or jars."""
    b.box(t(x0), t(y0), t(Z0), t(x1 - x0), t(y1 - y0), t(0.07), "dark_wood", stage=0.5, tint=0.45)


# A stall's piles (owner, 2026-11-29: "a little bustle and irregularity of the goods, and a great deal of goods on
# the stalls"; the reference's oil stall, S-013: much oil, some of it spilt): goods heaped round the counter in
# zones, each piece where nothing else stands (discs that may not overlap), placed by a generator of the stall's
# own name, so the close and the far view heap them alike (as bo_story.dress).
ZONES = {"front": (0.1, 2.64, 3.9, 3.74), "west": (0.04, 1.66, 0.46, 2.6), "east": (3.54, 1.66, 3.96, 2.6),
         "back": (0.42, 0.42, 3.58, 1.44)}
POSTS = [(0.3, 0.3, 0.08), (3.7, 0.3, 0.08), (0.3, 1.55, 0.08), (3.7, 1.55, 0.08)]
BANNER = (0.12, 3.86)  # the banner's pole: the front corner on the west


class _Ground:
    def __init__(self, b, blocked):
        self.rng = random.Random("pile " + b.name.replace("_lod1", ""))
        self.taken = list(blocked)

    def put(self, zone, r, tries=60):
        x0, y0, x1, y1 = ZONES[zone] if isinstance(zone, str) else zone
        for _ in range(tries):
            if x1 - x0 < 2 * r or y1 - y0 < 2 * r:
                return None
            x, y = self.rng.uniform(x0 + r, x1 - r), self.rng.uniform(y0 + r, y1 - r)
            if all(math.hypot(x - a, y - c) >= r + q for a, c, q in self.taken):
                self.taken.append((x, y, r))
                return x, y
        return None


# Vessels by kind: (radius, height) as shares of the height, from the foot up.
PROFILES = {"amphora": [(0.03, 0), (0.1, 0.08), (0.2, 0.3), (0.24, 0.55), (0.19, 0.72), (0.07, 0.84), (0.065, 0.96),
                        (0.085, 1.0)],
            "jar": [(0.16, 0), (0.22, 0.06), (0.3, 0.35), (0.3, 0.55), (0.22, 0.8), (0.12, 0.9), (0.14, 1.0)],
            "flask": [(0.12, 0), (0.25, 0.18), (0.28, 0.5), (0.14, 0.75), (0.08, 0.9), (0.13, 1.0)],
            "pithos": [(0.2, 0), (0.3, 0.1), (0.42, 0.45), (0.38, 0.75), (0.24, 0.92), (0.27, 1.0)],
            "krater": [(0.2, 0), (0.25, 0.1), (0.55, 0.7), (0.62, 1.0)],
            "cup": [(0.3, 0), (0.45, 0.4), (0.9, 0.9), (0.95, 1.0)]}


def _vessel(b, kind, x, y, z, h, rng, top=None, part="roof_tile", axis=None, band=None):
    """A vessel of `kind`, `h` m tall, its foot at (x, y, z); `axis` tilts it (a unit vector, its foot the base);
    `top` the part showing in its mouth (oil, wine)."""
    prof = PROFILES[kind]
    if not b.detail:
        prof = prof[::2] + ([prof[-1]] if len(prof) % 2 == 0 else [])
    sides = (12 if kind in ("pithos", "krater") else 10) if b.detail else 6
    tint = rng.uniform(0.35, 0.65)
    if axis is None:
        b.lathe(t(x), t(y), t(z), [(t(r * h), t(f * h)) for r, f in prof], part, sides=sides, stage=0.95, tint=tint,
                top=top)
        if band and b.detail:
            b.lathe(t(x), t(y), t(z + h * 0.62), [(t(prof[3][0] * h * 0.99), 0), (t(prof[3][0] * h * 0.97), t(h * 0.06))],
                    band, sides=sides, stage=0.95, tint=0.4)
    else:
        K.revolve(b, (x, y, z), axis, [(r * h, f * h) for r, f in prof], part, sides=sides, stage=0.95, tint=tint,
                  top=top)


def _jars(b, g, zone, kind, n, h, rng, top, name, band=None, lie=0.0, lean=0.0, base=False):
    """`n` vessels heaped in `zone`: upright, some leaning on their neighbours (`lean`), some lying (`lie`)."""
    for i in range(n):
        roll = g.rng.random()
        hh = h * g.rng.uniform(0.85, 1.1)
        r = PROFILES[kind][3][0] * hh + 0.02
        if roll < lie:  # lying on its side, its mouth to one side
            spot = g.put(zone, hh * 0.55)
            if spot is None:
                continue
            a = g.rng.uniform(0, 2 * math.pi)
            ax = (math.cos(a), math.sin(a), 0.0)
            x, y = spot[0] - ax[0] * hh / 2, spot[1] - ax[1] * hh / 2
            q = 0.7 * hh * 0.55  # a prop's box: the square inside its disc, so no two boxes meet
            b.prop("%s %d" % (name, i), t(spot[0] - q), t(spot[1] - q), t(Z0), t(spot[0] + q), t(spot[1] + q), t(Z0 + 2 * r))
            _vessel(b, kind, x, y, Z0 + r - 0.02, hh, rng, top=top, axis=ax)
            continue
        rr = r if roll > lie + lean else r * 1.4
        spot = g.put(zone, rr)
        if spot is None:
            continue
        x, y = spot
        z = Z0 + (0.07 if base else 0.0)
        b.prop("%s %d" % (name, i), t(x - 0.7 * rr), t(y - 0.7 * rr), t(Z0), t(x + 0.7 * rr), t(y + 0.7 * rr), t(z + hh))
        if roll < lie + lean:  # leaning a little
            a = g.rng.uniform(0, 2 * math.pi)
            tilt = g.rng.uniform(0.12, 0.25)
            _vessel(b, kind, x, y, z, hh, rng, top=top, axis=(math.cos(a) * tilt, math.sin(a) * tilt, 1.0), band=band)
        else:
            _vessel(b, kind, x, y, z, hh, rng, top=top, band=band)


def _counter_row(b, g, kind, n, h, rng, top, jitter=0.05, rows=2):
    """`n` small vessels crowding the counter's top in uneven rows."""
    x0, y0, x1, y1 = COUNTER
    for i in range(n):
        q = (i + 0.5) / n
        row = i % rows
        x = x0 + 0.12 + (x1 - x0 - 0.24) * q + g.rng.uniform(-jitter, jitter)
        y = y0 + 0.15 + (y1 - y0 - 0.3) * (row / max(rows - 1, 1)) + g.rng.uniform(-jitter, jitter)
        _vessel(b, kind, x, y, TOP, h * g.rng.uniform(0.8, 1.15), rng, top=top)


def _food_crate(b, g, food, zone, rng, name):
    """A low crate of one food, heaped (bo_food.strip on its floor)."""
    import bo_food as F
    w, d = g.rng.uniform(0.42, 0.6), g.rng.uniform(0.34, 0.46)
    spot = g.put(zone, math.hypot(w, d) / 2)
    if spot is None:
        return
    x, y = spot[0] - w / 2, spot[1] - d / 2
    b.prop(name, t(x), t(y), t(Z0), t(x + w), t(y + d), t(Z0 + 0.3))
    with D.goods(b, food):
        b.box(t(x), t(y), t(Z0), t(w), t(d), t(0.12), "wood", stage=0.94, tint=g.rng.uniform(0.35, 0.6))
        F.strip(b, food, x + 0.02, y + 0.02, Z0 + 0.12, w - 0.04, d - 0.04, rng)


def _sack(b, g, zone, rng, name, part="linen", h=0.5):
    hh = h * g.rng.uniform(0.85, 1.1)
    r = hh * 0.33
    spot = g.put(zone, r + 0.02)
    if spot is None:
        return
    x, y = spot
    q = 0.7 * (r + 0.02)
    b.prop(name, t(x - q), t(y - q), t(Z0), t(x + q), t(y + q), t(Z0 + hh))
    b.lathe(t(x), t(y), t(Z0), [(t(r * 0.7), 0), (t(r), t(hh * 0.2)), (t(r * 0.95), t(hh * 0.6)), (t(r * 0.4), t(hh * 0.85)),
                                (t(r * 0.3), t(hh * 0.92)), (t(r * 0.18), t(hh))], part, sides=10 if b.detail else 6,
            stage=0.95, tint=g.rng.uniform(0.4, 0.7), smooth=1)


def _goods_food(b, rng, g):
    import bo_food as F
    x0, y0, x1, y1 = COUNTER
    on_top = ["wheat", "carrots", "onions", "cheese", "fish", "oranges"]
    w = (x1 - x0 - 0.1) / len(on_top)
    for i, food in enumerate(on_top):  # trays on the counter, a food each, heaped
        with D.goods(b, food):
            F.strip(b, food, x0 + 0.05 + i * w, y0 + 0.05, TOP, w, y1 - y0 - 0.1, rng)
    foods = ["carrots", "onions", "oranges", "urchins", "fish", "cheese", "pork", "meat", "urchins", "oranges", "onions",
             "carrots", "fish", "cheese", "oranges", "meat"]
    for i, food in enumerate(foods):  # crates heaped before and beside it, every food somewhere
        _food_crate(b, g, food, ("front", "front", "front", "west", "east")[i % 5], rng, "crate %d" % i)
    with D.goods(b, "wheat"):  # sacks of grain in the stock and by the counter
        for i in range(9):
            _sack(b, g, ("back", "back", "east", "front", "west")[i % 5], rng, "sack %d" % i)
    for i, food in enumerate(["pork", "meat", "cheese", "carrots", "onions", "oranges", "fish"]):
        _food_crate(b, g, food, "back", rng, "stock %d" % i)


def _goods_fleece(b, rng, g):
    x0, y0, x1, y1 = COUNTER
    with D.goods(b, "fleece"):
        for i in range(9):  # fleeces folded on the counter in uneven piles, in their natural shades
            cx = x0 + 0.15 + (x1 - x0 - 0.3) * (i + 0.5) / 9 + g.rng.uniform(-0.04, 0.04)
            for k in range(g.rng.randint(1, 3)):
                b.cbox(t(cx - 0.15), t(y0 + 0.1 + g.rng.uniform(-0.03, 0.03)), t(TOP + k * 0.07), t(0.3),
                       t(y1 - y0 - 0.2), t(0.07), t(0.025), "linen", stage=0.95, tint=g.rng.uniform(0.5, 0.95))
        for i in range(12):  # bales heaped round it, some on others
            zone = ("front", "front", "west", "east", "back", "back")[i % 6]
            sc = g.rng.uniform(0.7, 0.85)
            spot = g.put(zone, 0.24 * sc * 1.45 + 0.01)  # the disc round its prop's box (bo_detail.wool_bale)
            if spot is None:
                continue
            D.wool_bale(b, spot[0], spot[1], scale=sc, rng=rng, z=Z0, name="bale %d" % i)
            if zone == "back" and g.rng.random() < 0.6:  # another on it
                D.wool_bale(b, spot[0], spot[1], scale=min(sc, 0.75), rng=rng, z=Z0 + 0.4 * sc + 0.005,
                            name="bale %d up" % i)
        if b.detail:  # skeins of dyed wool hung on a line between the back posts
            line = [(t(0.3), t(0.32), t(Z0 + 1.8)), (t(3.7), t(0.32), t(Z0 + 1.8))]
            b.tube_path(line, t(0.006), "rope", sides=4, stage=0.95)
            for k in range(14):
                x = 0.45 + k * 0.23
                part = ("cloth", "sky_cloth", "saffron_cloth", "purple_cloth", "sage_cloth", "linen")[k % 6]
                b.tube_path([(t(x), t(0.32), t(Z0 + 1.8)), (t(x + 0.02), t(0.33), t(Z0 + 1.45 - (k % 3) * 0.05))],
                            t(0.025), part, sides=5, stage=0.95, tint=0.55)


def _oil_spill(b, g, x, y):
    """Oil spilt from a tipped jug: a dark, glossy puddle, its edge uneven, thin on the slabs."""
    pts = []
    n = 14
    for k in range(n):
        a = 2 * math.pi * k / n
        r = 0.22 * (0.7 + 0.5 * g.rng.random()) * (1.3 if abs(math.sin(a)) < 0.4 else 1.0)
        pts.append((x + r * math.cos(a), y + r * math.sin(a) * 0.7, Z0 + 0.004))
    K.plate(b, pts, (0, 0, 1), 0.003, "oil", stage=0.96, tint=0.3)


# The oil and wine stalls' amphorae and their display (owner, 2026-11-29: "concentrate the wine and the oil as on
# the reference's screens, a great many stacked, some on the counter, some before it, as a display, as if you meant
# to advertise them and sell them; oil amphorae orange with a Greek key, wine purple with a clear neck"; S-013).
# Profiles: (radius, height) as shares of the height, from the toe up.
AMPHORAE = {
    "olive_oil": dict(part="orange_clay", mouth="oil",
                      prof=[(0.04, 0), (0.1, 0.06), (0.2, 0.25), (0.25, 0.5), (0.22, 0.66), (0.12, 0.78), (0.075, 0.82),
                            (0.07, 0.93), (0.095, 0.96), (0.09, 1.0)]),
    # wine: a slimmer body and a long, narrow neck under a collared lip
    "wine": dict(part="purple_clay", mouth="wine",
                 prof=[(0.04, 0), (0.09, 0.06), (0.18, 0.22), (0.22, 0.42), (0.2, 0.55), (0.1, 0.64), (0.052, 0.69),
                       (0.046, 0.88), (0.08, 0.9), (0.085, 0.96), (0.06, 1.0)])}
KEY = [(0, 0, 1, 0), (1, 0, 1, 1), (1, 1, 0.33, 1), (0.33, 1, 0.33, 0.33), (0.33, 0.33, 0.66, 0.33), (0.66, 0.33, 0.66, 0.66),
       (1, 0, 2, 0)]  # one unit of the key (bo_detail.meander), two cells wide


def _radius_at(prof, f):
    for (r0, f0), (r1, f1) in zip(prof, prof[1:]):
        if f <= f1:
            return r0 + (r1 - r0) * (f - f0) / max(f1 - f0, 1e-6)
    return prof[-1][0]


def amphora(b, good, base, axis, h, tint):
    """An amphora of the stall's good, its toe at `base`, along `axis`: its body, its mouth showing the oil or the
    wine, two handles from neck to shoulder; the oil's with a black key round the shoulder between two bands."""
    a = AMPHORAE[good]
    prof = a["prof"] if b.detail else a["prof"][::2] + [a["prof"][-1]]
    sides = 14 if b.detail else 5  # the far view: some forty of them within its 5000 triangles
    _, (ax, u, v) = K.revolve(b, base, axis, [(r * h, f * h) for r, f in prof], a["part"], sides=sides, stage=0.95,
                              tint=tint, top=a["mouth"])

    def at(f, ang, out=0.0):
        r = _radius_at(a["prof"], f) * h + out
        return tuple(base[i] + ax[i] * f * h + (u[i] * math.cos(ang) + v[i] * math.sin(ang)) * r for i in range(3))
    if good == "olive_oil":  # two black bands round the shoulder
        for f in (0.53, 0.645):
            K.revolve(b, tuple(base[i] + ax[i] * f * h for i in range(3)), ax,
                      [(_radius_at(a["prof"], f) * h + 0.002, 0.0), (_radius_at(a["prof"], f + 0.012) * h + 0.002, 0.012 * h)],
                      "black_glaze", sides=sides, stage=0.96, tint=0.5)
    if not b.detail:
        return
    neck_f, shoulder_f = (0.86, 0.7) if good == "olive_oil" else (0.84, 0.6)
    for s in (0.0, math.pi):  # the handles: a loop from the neck out and down to the shoulder
        pts = [at(neck_f, s, 0.003), at(neck_f - 0.02, s, 0.05 * h / 0.5), at(shoulder_f + 0.06, s, 0.055 * h / 0.5),
               at(shoulder_f, s, 0.003)]
        fs = b.tube_path([K._tiles(p) for p in pts], t(0.008 * h / 0.5), a["part"], sides=5, stage=0.95, tint=tint)
        b.smooth.update(fs)
    if good != "olive_oil":
        return
    # The key between the bands: strokes as thin plates 2 mm off the body, unit after unit round it.
    f0, f1 = 0.545, 0.64
    rr = _radius_at(a["prof"], (f0 + f1) / 2) * h
    units = max(6, int(2 * math.pi * rr / (0.11 * h / 0.5)))
    cell = 2 * math.pi / units / 2
    lw = 0.12
    for k in range(units):
        a0 = 2 * math.pi * k / units
        for x0, z0, x1, z1 in KEY:
            if x0 == x1:  # an upright stroke
                quad = [(x0 - lw / 2, min(z0, z1) - lw / 2), (x0 + lw / 2, min(z0, z1) - lw / 2),
                        (x0 + lw / 2, max(z0, z1) + lw / 2), (x0 - lw / 2, max(z0, z1) + lw / 2)]
            else:
                quad = [(min(x0, x1) - lw / 2, z0 - lw / 2), (max(x0, x1) + lw / 2, z0 - lw / 2),
                        (max(x0, x1) + lw / 2, z0 + lw / 2), (min(x0, x1) - lw / 2, z0 + lw / 2)]
            pts = [at(f0 + (f1 - f0) * (0.1 + 0.8 * zz), a0 + xx * cell, 0.003) for xx, zz in quad]
            mid = at((f0 + f1) / 2, a0 + cell, 0.0)
            centre = tuple(base[i] + ax[i] * (f0 + f1) / 2 * h for i in range(3))
            nrm = K._norm(tuple(mid[i] - centre[i] for i in range(3)))
            K.plate(b, pts, nrm, 0.0015, "black_glaze", stage=0.96, tint=0.5)


def _display(b, g, good, rng):
    """The display: on the counter a riser of boards with a row of amphorae on it and another before it; before
    the counter, on the west, a pyramid of amphorae lying on two bearers (4, 3, 2, 1), their mouths to the road; on
    the east a stand of three steps with a row of amphorae standing on each, the lowest at the front."""
    x0, y0, x1, y1 = COUNTER
    tint = lambda: g.rng.uniform(0.4, 0.62)
    # The counter: a riser along its back, a row on it, a row before it.
    b.solid("riser", t(x0 + 0.05), t(y0 + 0.03), t(TOP), t(x1 - 0.05), t(y0 + 0.26), t(TOP + 0.2), block="riser")
    b.box(t(x0 + 0.05), t(y0 + 0.03), t(TOP), t(x1 - x0 - 0.1), t(0.23), t(0.2), "dark_wood", stage=0.9, tint=0.45)
    h1 = 0.44
    for row, (yy, zz, n) in enumerate(((y0 + 0.145, TOP + 0.2, 8), (y0 + 0.43, TOP, 9))):
        b.prop("counter row %d" % row, t(x0 + 0.1), t(yy - 0.1), t(zz), t(x1 - 0.1), t(yy + 0.1), t(zz + h1 + 0.03))
        for k in range(n):
            x = x0 + 0.2 + (x1 - x0 - 0.4) * (k + 0.5 * row) / (n - 0.5)
            amphora(b, good, (x + g.rng.uniform(-0.01, 0.01), yy, zz), (0, 0, 1), h1 * g.rng.uniform(0.92, 1.05), tint())
    # The pyramid, west of the front.
    hl, R = 0.5, 0.25 * 0.5 + 0.004
    px0, py0 = 0.3, 2.72  # its first amphora's toe
    for yb in (py0 + 0.12, py0 + 0.36):
        b.solid("bearer %d" % int(yb * 100), t(px0 - 0.05), t(yb), t(Z0), t(px0 + 8 * R + 0.05), t(yb + 0.06),
                t(Z0 + 0.06), block="bearer")
        b.box(t(px0 - 0.05), t(yb), t(Z0), t(8 * R + 0.1), t(0.06), t(0.06), "wood", stage=0.9, tint=0.5)
    b.prop("pyramid", t(px0 - 0.02), t(py0), t(Z0 + 0.06), t(px0 + 8 * R + 0.02), t(py0 + hl), t(Z0 + 0.06 + 8 * R))
    for level in range(4):
        for k in range(4 - level):
            cx = px0 + R + level * R + k * 2 * R
            cz = Z0 + 0.06 + R + level * 2 * R * 0.87
            amphora(b, good, (cx, py0, cz), (0, 1, 0), hl * g.rng.uniform(0.97, 1.0), tint())
    # The stand of three steps, east of the front.
    sx0, sx1 = 1.95, 3.55  # clear of the family story's pot at the east corner
    h2 = 0.42
    for step, (ya, yb, top) in enumerate(((3.3, 3.72, 0.07), (2.95, 3.3, 0.3), (2.62, 2.95, 0.53))):
        b.solid("step %d" % step, t(sx0), t(ya), t(Z0), t(sx1), t(yb), t(Z0 + top), block="step")
        b.box(t(sx0), t(ya), t(Z0), t(sx1 - sx0), t(yb - ya), t(top), "wood", stage=0.9, tint=0.42 + 0.06 * step)
        ym = (ya + yb) / 2
        b.prop("step row %d" % step, t(sx0 + 0.05), t(ym - 0.12), t(Z0 + top), t(sx1 - 0.05), t(ym + 0.12),
               t(Z0 + top + h2 + 0.03))
        n = 4
        for k in range(n):
            x = sx0 + 0.2 + (sx1 - sx0 - 0.4) * (k + (0.5 if step % 2 else 0.0)) / (n - 0.5)
            amphora(b, good, (x, ym, Z0 + top), (0, 0, 1), h2 * g.rng.uniform(0.92, 1.05), tint())
    g.taken += [(0.3 + 4 * R, 3.0, 0.62), (2.75, 3.15, 0.85)]


def _goods_oil(b, rng, g):
    """The most of it (S-013): the display of orange amphorae, pithoi and amphorae in the stock, a basket of olives
    at the west end, a tipped jug and its spill at the east."""
    with D.goods(b, "olive_oil"):
        _display(b, g, "olive_oil", rng)
        _jars(b, g, "back", "pithos", 4, 0.85, rng, "oil", "pithos")
        for i in range(5):
            spot = g.put("back", 0.17)
            if spot:
                b.prop("stock amphora %d" % i, t(spot[0] - 0.12), t(spot[1] - 0.12), t(Z0), t(spot[0] + 0.12),
                       t(spot[1] + 0.12), t(Z0 + 0.6))
                amphora(b, "olive_oil", (spot[0], spot[1], Z0), (0, 0, 1), 0.58, g.rng.uniform(0.4, 0.6))
        spot = g.put("east", 0.21)  # the tipped jug, its mouth to the spill
        if spot:
            x, y = spot
            b.prop("tipped jug", t(x - 0.15), t(y - 0.15), t(Z0), t(x + 0.15), t(y + 0.15), t(Z0 + 0.2))
            _vessel(b, "jar", x - 0.12, y + 0.1, Z0 + 0.1, 0.3, rng, top="oil", axis=(0.3, -1.0, 0.08))
            _oil_spill(b, g, x + 0.02, y - 0.25)
        spot = g.put("west", 0.2)
        if spot:
            D.basket(b, spot[0], spot[1], "olives", scale=0.7, rng=rng, z=Z0, name="olives")


def _goods_wine(b, rng, g):
    with D.goods(b, "wine"):
        _display(b, g, "wine", rng)
        _jars(b, g, "back", "pithos", 3, 0.85, rng, "wine", "pithos")
        for i in range(5):
            spot = g.put("back", 0.17)
            if spot:
                b.prop("stock amphora %d" % i, t(spot[0] - 0.12), t(spot[1] - 0.12), t(Z0), t(spot[0] + 0.12),
                       t(spot[1] + 0.12), t(Z0 + 0.6))
                amphora(b, "wine", (spot[0], spot[1], Z0), (0, 0, 1), 0.58, g.rng.uniform(0.4, 0.6))
        for i in range(3):  # wineskins lying by the counter's ends
            spot = g.put(("west", "east")[i % 2], 0.16)
            if spot is None:
                continue
            x, y = spot
            b.prop("skin %d" % i, t(x - 0.11), t(y - 0.11), t(Z0), t(x + 0.11), t(y + 0.11), t(Z0 + 0.18))
            K.blob(b, (x, y, Z0 + 0.08), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda a, e, f: 1.0 / math.sqrt((a / 0.15) ** 2 + (e / 0.08) ** 2 + (f / 0.11) ** 2), "hide",
                   rings=6 if b.detail else 3, segs=8 if b.detail else 5, tint=g.rng.uniform(0.3, 0.6))


def _goods_armor(b, rng, g):
    x0, y0, x1, y1 = COUNTER
    with D.goods(b, "armor"):
        for i in range(7):  # helmets with their crests on the counter, not in a line
            cx = x0 + 0.25 + i * 0.42 + g.rng.uniform(-0.04, 0.04)
            cy = (y0 + y1) / 2 + g.rng.uniform(-0.12, 0.12)
            b.lathe(t(cx), t(cy), t(TOP), [(t(0.11), 0), (t(0.12), t(0.08)), (t(0.08), t(0.16)), (t(0.01), t(0.2))],
                    "bronze", sides=12 if b.detail else 6, stage=0.95, tint=g.rng.uniform(0.35, 0.6))
            if b.detail:
                b.box(t(cx - 0.015), t(cy - 0.1), t(TOP + 0.18), t(0.03), t(0.2), t(0.07),
                      ("cloth", "linen", "saffron_cloth")[i % 3], stage=0.95)
        for i, x in enumerate((0.75, 1.55, 2.4, 3.2)):  # round shields leaning against the counter, facing the road
            x += g.rng.uniform(-0.08, 0.08)
            K.revolve(b, (x, 2.67, Z0 + 0.36), (g.rng.uniform(-0.15, 0.15), 1.0, 0.28),
                      [(0.33, 0.0), (0.33, 0.02), (0.22, 0.06), (0.0, 0.08)], "bronze", sides=18 if b.detail else 8,
                      stage=0.95, tint=g.rng.uniform(0.4, 0.6))
            b.box(t(x - 0.05), t(2.55), t(Z0), t(0.1), t(0.25), t(0.04), "dark_wood", stage=0.95)  # its foot block
        g.taken += [(0.75, 2.75, 0.36), (1.55, 2.75, 0.36), (2.4, 2.75, 0.36), (3.2, 2.75, 0.36)]
        for i in range(3):  # shields lying in a stack before them
            spot = g.put("front", 0.36)
            if spot is None:
                continue
            x, y = spot
            b.prop("shields %d" % i, t(x - 0.25), t(y - 0.25), t(Z0), t(x + 0.25), t(y + 0.25), t(Z0 + 0.25))
            for k in range(g.rng.randint(2, 3)):
                b.lathe(t(x + g.rng.uniform(-0.03, 0.03)), t(y + g.rng.uniform(-0.03, 0.03)), t(Z0 + k * 0.08),
                        [(t(0.32), 0), (t(0.33), t(0.02)), (t(0.22), t(0.06)), (t(0.0), t(0.08))], "bronze",
                        sides=16 if b.detail else 8, stage=0.95, tint=g.rng.uniform(0.35, 0.6))
        # A rack of spears at the stall's east end, under the awning.
        b.box(t(3.45), t(0.45), t(Z0), t(0.1), t(1.0), t(0.08), "dark_wood", stage=0.95)
        g.taken.append((3.5, 0.95, 0.5))
        for k in range(5 if b.detail else 3):
            y = 0.55 + k * 0.2
            b.tube_path([(t(3.5), t(y), t(Z0 + 0.05)), (t(3.5), t(y), t(Z0 + 1.75))], t(0.015), "wood", sides=5,
                        stage=0.95)
            b.lathe(t(3.5), t(y), t(Z0 + 1.75), [(t(0.025), 0), (t(0.0), t(0.12))], "iron", sides=6, stage=0.95)
        for i in range(2):  # breastplates on cross stands in the stock
            spot = g.put((0.45, 0.45, 3.2, 1.4), 0.25)
            if spot is None:
                continue
            x, y = spot
            b.prop("cuirass %d" % i, t(x - 0.2), t(y - 0.15), t(Z0), t(x + 0.2), t(y + 0.15), t(Z0 + 1.35))
            b.box(t(x - 0.03), t(y - 0.03), t(Z0), t(0.06), t(0.06), t(1.0), "dark_wood", stage=0.95)
            b.box(t(x - 0.15), t(y - 0.12), t(Z0), t(0.3), t(0.24), t(0.04), "dark_wood", stage=0.95)
            K.blob(b, (x, y, Z0 + 1.05), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda a, e, f: 1.0 / math.sqrt((a / 0.17) ** 2 + (e / 0.25) ** 2 + (f / 0.11) ** 2), "bronze",
                   rings=8 if b.detail else 4, segs=10 if b.detail else 6, tint=0.5)


def _goods_horses(b, rng, g):
    """A horse trainer's stall: no counter; a hitching rail along the front with saddle cloths over it, hay in a
    heap and in bales, a water trough, sacks of barley, bridles hung on the posts."""
    b.solid("rail", t(0.5), t(2.4), t(Z0), t(3.5), t(2.52), t(Z0 + 1.0), block="rail")
    for x in (0.55, 2.0, 3.45):
        b.box(t(x - 0.05), t(2.41), t(Z0), t(0.1), t(0.1), t(1.0), "wood", stage=0.4, tint=0.45)
    b.box(t(0.5), t(2.4), t(Z0 + 0.92), t(3.0), t(0.12), t(0.1), "wood", stage=0.45, tint=0.5)
    g.taken.append((2.0, 2.46, 0.1))
    with D.goods(b, "horses"):
        for i, (x, part) in enumerate(((0.65, "cloth"), (1.25, "sky_cloth"), (2.15, "saffron_cloth"), (2.8, "purple_cloth"))):
            b.box(t(x), t(2.3), t(Z0 + 0.62), t(0.5), t(0.04), t(0.42), part, stage=0.95, tint=0.55)  # its back fall
            b.box(t(x), t(2.52), t(Z0 + 0.62), t(0.5), t(0.04), t(0.42), part, stage=0.95, tint=0.55)  # its front
            b.box(t(x), t(2.3), t(Z0 + 1.02), t(0.5), t(0.26), t(0.02), part, stage=0.95, tint=0.6)  # over the rail
        K.blob(b, (1.1, 0.95, Z0 + 0.18), (1, 0, 0), (0, 0, 1), (0, 1, 0),  # its foot in the slabs, not below the ground
               lambda a, e, f: 1.0 / math.sqrt((a / 0.55) ** 2 + (e / 0.3) ** 2 + (f / 0.5) ** 2), "thatch",
               rings=8 if b.detail else 4, segs=12 if b.detail else 6, tint=0.6)  # the hay
        g.taken.append((1.1, 0.95, 0.56))
        b.box(t(2.3), t(0.6), t(Z0), t(1.1), t(0.45), t(0.38), "dark_wood", stage=0.95, tint=0.45)  # the trough
        b.box(t(2.35), t(0.65), t(Z0 + 0.3), t(1.0), t(0.35), t(0.04), "water", stage=0.96)
        g.taken.append((2.85, 0.82, 0.62))
        for i in range(5):  # bales of hay before the rail, some on others
            spot = g.put("front", 0.4)
            if spot is None:
                continue
            x, y = spot
            stack = 2 if g.rng.random() < 0.4 else 1
            b.prop("bale %d" % i, t(x - 0.33), t(y - 0.22), t(Z0), t(x + 0.33), t(y + 0.22), t(Z0 + 0.3 * stack))
            for k in range(stack):
                b.cbox(t(x - 0.32 + g.rng.uniform(-0.02, 0.02)), t(y - 0.2), t(Z0 + 0.3 * k), t(0.64), t(0.4), t(0.3),
                       t(0.04), "thatch", stage=0.95, tint=g.rng.uniform(0.45, 0.75))
        with D.goods(b, "horses"):
            for i in range(4):
                _sack(b, g, ("west", "east")[i % 2], rng, "barley %d" % i)
        if b.detail:
            for x in (0.55, 3.45):  # a bridle on each end post: a loop of leather
                ring = [(t(x + 0.07 * math.cos(2 * math.pi * k / 12)), t(2.52), t(Z0 + 0.7 + 0.12 * math.sin(2 * math.pi * k / 12)))
                        for k in range(13)]
                b.tube_path(ring, t(0.01), "hide", sides=4, stage=0.95, caps=False)


GOODS_FN = {"food": _goods_food, "fleece": _goods_fleece, "olive_oil": _goods_oil, "wine": _goods_wine,
            "armor": _goods_armor, "horses": _goods_horses}


# The banner over each stall (owner, 2026-11-29: "some flagging of what a stall trades"; the reference marks its
# stalls with banners, S-013; ours and our signs): a pole at the front west corner, a crossbar, a cloth of the
# good's colour hung from it, 0.85 x 0.95 m, its top 3.3 m up, over the awnings; on both its faces the good's sign, cut of our own:
# an ear of wheat, a sheep, an amphora, a bunch of grapes, a crested helmet, a horse's head.
def _circle(cx, cz, r, n=10):
    return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _sign(good):
    """The sign's pieces: (part, outline) in the banner's plane, (u across, v up) from its middle, metres."""
    if good == "food":  # an ear of wheat: its stalk, kernels in pairs up it, an awn on top
        pieces = [("dark_wood", [(-0.01, -0.24), (0.01, -0.24), (0.01, 0.05), (-0.01, 0.05)])]
        for k in range(4):
            v = -0.08 + k * 0.07
            for s in (-1, 1):
                pieces.append(("grain", [(s * 0.005, v - 0.03), (s * 0.05, v + 0.0), (s * 0.06, v + 0.05),
                                         (s * 0.015, v + 0.02)]))
        pieces.append(("grain", [(-0.02, 0.2), (0.0, 0.16), (0.02, 0.2), (0.0, 0.28)]))
        return pieces
    if good == "fleece":  # a sheep: its woolly body, a dark head, four legs
        pieces = [("linen", _circle(-0.03, 0.02, 0.14, 12))]
        for cx, cz in ((-0.12, 0.08), (0.06, 0.1), (-0.13, -0.04), (0.07, -0.05)):
            pieces.append(("linen", _circle(cx, cz, 0.07, 8)))
        pieces.append(("dark_wood", [(0.1, 0.06), (0.2, 0.08), (0.22, 0.0), (0.12, -0.02)]))
        for u in (-0.13, -0.07, 0.03, 0.08):
            pieces.append(("dark_wood", [(u, -0.12), (u + 0.025, -0.12), (u + 0.025, -0.22), (u, -0.22)]))
        return pieces
    if good == "olive_oil":  # an amphora
        prof = [(0.02, -0.24), (0.06, -0.17), (0.11, -0.06), (0.12, 0.03), (0.08, 0.11), (0.035, 0.15), (0.035, 0.21),
                (0.055, 0.24)]
        outline = prof + [(-r, v) for r, v in reversed(prof)]
        return [("dark_wood", outline)]
    if good == "wine":  # a bunch of grapes under a leaf
        pieces = [("leaves", [(-0.12, 0.2), (0.0, 0.14), (0.12, 0.2), (0.0, 0.27)])]
        for row, n in enumerate((4, 3, 3, 2, 1)):
            for k in range(n):
                pieces.append(("linen", _circle((k - (n - 1) / 2) * 0.07, 0.1 - row * 0.065, 0.034, 8)))
        return pieces
    if good == "armor":  # a crested helmet, side on
        return [("bronze", [(-0.13, -0.16), (-0.13, 0.03), (-0.08, 0.12), (0.0, 0.15), (0.09, 0.11), (0.13, 0.02),
                            (0.13, -0.05), (0.05, -0.05), (0.05, -0.16)]),
                ("linen", [(-0.16, 0.16), (-0.05, 0.25), (0.08, 0.24), (0.15, 0.13), (0.0, 0.17)])]
    # a horse's head, side on, facing the road
    return [("linen", [(-0.12, -0.22), (0.0, -0.22), (0.03, -0.05), (0.16, -0.02), (0.19, 0.05), (0.12, 0.1),
                       (0.03, 0.15), (-0.02, 0.2), (-0.07, 0.12), (-0.12, 0.0)]),
            ("linen", [(-0.03, 0.17), (0.0, 0.29), (0.02, 0.18)])]


def _banner(b, good):
    x, y = BANNER
    top = Z0 + 3.3
    b.prop("banner", t(x - 0.05), t(y - 0.05), t(Z0), t(x + 1.02), t(y + 0.05), t(top + 0.05))
    b.tube_path([(t(x), t(y), t(Z0)), (t(x), t(y), t(top))], t(0.03), "wood", sides=8 if b.detail else 5, stage=0.6)
    b.box(t(x), t(y - 0.015), t(top - 0.06), t(1.0), t(0.03), t(0.03), "wood", stage=0.6)
    u0, u1, v0, v1 = x + 0.1, x + 0.95, top - 1.05, top - 0.08
    cloth = [(u0, y, v1), (u1, y, v1), (u1, y, v0 + 0.08), ((u0 + u1) / 2, y, v0), (u0, y, v0 + 0.08)]  # a tongued end
    K.plate(b, cloth, (0, 1, 0), 0.008, STRIPES[good], stage=0.62, tint=0.55)
    cu, cv = (u0 + u1) / 2, (v0 + v1) / 2 + 0.03
    for side in (1, -1):
        for part, outline in _sign(good):
            pts = [(cu + side * u * 1.35, y + side * 0.007, cv + v * 1.35) for u, v in outline]
            if side < 0:
                pts = list(reversed(pts))
            K.plate(b, pts, (0, side, 0), 0.002, part, stage=0.63, tint=0.5)


@D.finishing
def _story(b, good, story, rng):
    colour = STRIPES[good]
    if story == "family":  # a pot of herbs at the counter's end, a stool behind it
        D.potted_plant(b, 3.75, 3.55, scale=0.5, rng=rng, z=Z0, name="pot")
        b.prop("stool", t(1.85), t(1.52), t(Z0), t(2.25), t(1.92), t(Z0 + 0.45))
        b.lathe(t(2.05), t(1.72), t(Z0), [(t(0.15), 0), (t(0.12), t(0.4)), (t(0.17), t(0.42)), (t(0.17), t(0.45))],
                "wood", sides=10 if b.detail else 6, stage=0.95, tint=0.5)
    elif story == "foreign":  # rugs hung at the back from the awning's frame
        for i, part in enumerate(("cloth", "purple_cloth", "sky_cloth")):
            x = 0.55 + i * 1.0
            top = Z0 + 2.25 - 0.06  # hung under the back beam
            b.prop("rug %d" % i, t(x), t(0.28), t(Z0 + 0.3), t(x + 0.9), t(0.32), t(top))
            b.box(t(x), t(0.28), t(Z0 + 0.3), t(0.9), t(0.04), t(top - Z0 - 0.3), part, stage=0.95, tint=0.5)
            if b.detail:  # its border, woven in
                for z in (Z0 + 0.4, Z0 + 2.0):
                    b.box(t(x + 0.05), t(0.32), t(z), t(0.8), t(0.01), t(0.06), "saffron_cloth", stage=0.95)
    elif story == "festive" and b.detail:  # a garland of leaves along the awning's front with ribbons
        pts = []
        for k in range(25):
            q = k / 24
            pts.append((t(0.3 + 3.4 * q), t(1.65), t(Z0 + 1.96 - 0.18 * math.sin(math.pi * ((q * 3) % 1.0)))))
        b.prop("garland", t(0.25), t(1.6), t(Z0 + 1.7), t(3.75), t(1.7), t(Z0 + 1.96))  # tied to the front beam
        b.tube_path(pts, t(0.035), "leaves", sides=6, stage=0.95, tint=0.5)
        for k in range(4):
            x = 0.3 + 3.4 * k / 3
            for s, part in ((-1, "flower_red"), (1, "saffron_cloth")):
                b.box(t(x + s * 0.03 - 0.01), t(1.67), t(Z0 + 1.55), t(0.02), t(0.01), t(0.4), part, stage=0.95)


def stall(b, rng, stall_type, story):
    good = STALLS[stall_type]
    b.solid("square", 0, 0, 0, t(4.0), t(4.0), t(Z0), block="square")  # the agora's slabs it stands on
    _awning(b, good, rng)
    if good != "horses":
        _counter(b, good, rng)
    # The piles keep clear of the posts, the banner's pole (and its cloth's line above the front), the story's things.
    blocked = POSTS + [(BANNER[0] + d, BANNER[1], 0.12) for d in (0.0, 0.3, 0.6, 0.9)]
    if story == "family":
        blocked += [(3.75, 3.55, 0.16), (2.05, 1.72, 0.22)]
    GOODS_FN[good](b, rng, _Ground(b, blocked))
    _banner(b, good)
    _story(b, good, story, rng)
