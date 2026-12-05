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
import bo_tools as TL
from bo_detail import t
from bo_garden import _slab
import bo_asset as A  # noqa: E402
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

PAVE = 0.12  # the square's slabs: at least 3/4 of stone's 14 cm (R-019)
LANE = 2.0
LENGTH = 12.0

# The awning's colours by the good (ch. 2: "markiza w paski w kolorze towaru"), each with undyed linen.
STRIPES = {"food": "sage_cloth", "fleece": "sky_cloth", "olive_oil": "saffron_cloth", "wine": "purple_cloth",
           "armor": "cloth", "horses": "hide", "chariot": "bronze_cloth"}
STALLS = {"food_vendor_stall": "food", "fleece_vendor_stall": "fleece", "oil_vendor_stall": "olive_oil",
          "wine_vendor_stall": "wine", "arms_vendor_stall": "armor", "horse_trainer_stall": "horses",
          "chariot_vendor_stall": "chariot"}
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
@makes("cloth", "hide")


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
    first, before = b.mark(), len(b.roofs)  # the awning is the stall's roof: nothing under it may come out through
    # it (STYL-BUDOWLI 3.4a)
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
    ya, yb = back_y - 0.1, front_y + 0.12
    b.roof_points("awning", [(t(x0 + (x1 - x0) * i / 12), t(ya + (yb - ya) * j / 6),
                              t(back_z + 0.03 + (front_z - back_z - 0.03) * j / 6 + 0.03)) for i in range(13) for j in range(7)])
    b.roof_span(first, before)
@makes("cloth")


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
            D.basket(b, spot[0], spot[1], "olives", scale=0.7, rng=rng, z=Z0, name="olives", part="green_olive")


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


# The other stalls in more disorder (owner, 2026-11-29: "ideas to vary the other stalls, a little more
# chaotically"; the plan he took: the goods left mid-trade, things fallen and spilt, something to catch the eye).
def _flat_box(b, cx, cy, z, w, d, h, ang, part, tint=0.5, stage=0.95):
    """A box turned by `ang` about the upright (a plate of thickness h, its outline the turned rectangle)."""
    c, s = math.cos(ang), math.sin(ang)
    pts = [(cx + c * u - s * v, cy + s * u + c * v, z + h / 2) for u, v in ((-w / 2, -d / 2), (w / 2, -d / 2),
                                                                         (w / 2, d / 2), (-w / 2, d / 2))]
    K.plate(b, pts, (0, 0, 1), h, part, stage=stage, tint=tint)


def _spilt_basket(b, g, zone, part, rng, name, r=0.045):
    """A wicker basket on its side, what it held spilt over the slabs before its mouth."""
    import bo_food as F
    spot = g.put(zone, 0.36)
    if spot is None:
        return
    x, y = spot
    a = g.rng.uniform(0, 2 * math.pi)
    ax = (math.cos(a), math.sin(a), 0.0)
    q = 0.25
    b.prop(name, t(x - q), t(y - q), t(Z0), t(x + q), t(y + q), t(Z0 + 0.3))
    K.revolve(b, (x - ax[0] * 0.22, y - ax[1] * 0.22, Z0 + 0.15), ax, [(0.11, 0.0), (0.15, 0.1), (0.16, 0.24)], "wood",
              sides=10 if b.detail else 6, stage=0.95, tint=0.6)
    n = 11 if b.detail else 4
    for k in range(n):  # the spill, thinning out from the mouth
        d = 0.05 + 0.2 * (k / n) ** 0.7
        side = g.rng.uniform(-0.12, 0.12) * (0.5 + k / n)
        px, py = x + ax[0] * (d - 0.02) - ax[1] * side, y + ax[1] * (d - 0.02) + ax[0] * side
        F._ball(b, px, py, Z0, r, part, rng, sides=8 if b.detail else 5)


def _counter_cloth(b, g, part, x):
    """A cloth thrown over the counter's front edge at x, hanging unevenly."""
    x0, y0, x1, y1 = COUNTER
    w = 0.45
    b.box(t(x), t(y1 - 0.35), t(TOP), t(w), t(0.35), t(0.008), part, stage=0.95, tint=0.6)
    b.box(t(x + 0.03), t(y1), t(TOP - 0.32 - g.rng.uniform(0, 0.08)), t(w - 0.06), t(0.008), t(0.33), part, stage=0.95,
          tint=0.55)


def _hang(b, g, items):
    """Things hung from the awning's front beam (y 1.55 m, its foot 1.94 m up): (x, kind, food)."""
    beam_z = Z0 + 2.0 - 0.06
    for i, (x, kind, food) in enumerate(items):
        drop = {"ham": 0.55, "onions": 0.7, "fish": 0.6}[kind]
        b.prop("hung %d" % i, t(x - 0.08), t(1.5), t(beam_z - drop), t(x + 0.08), t(1.6), t(beam_z))
        with D.goods(b, food):
            b.tube_path([(t(x), t(1.55), t(beam_z)), (t(x), t(1.55), t(beam_z - 0.18))], t(0.006), "rope", sides=4,
                        stage=0.95)
            if kind == "ham":
                K.blob(b, (x, 1.55, beam_z - 0.36), (1, 0, 0), (0, 1, 0), (0, 0, 1),
                       lambda a, e, f: 1.0 / math.sqrt((a / 0.07) ** 2 + (e / 0.06) ** 2 + (f / 0.17) ** 2), "pork",
                       rings=6 if b.detail else 3, segs=8 if b.detail else 5, tint=g.rng.uniform(0.4, 0.6))
            elif kind == "onions":  # a plait of onions
                for k in range(6 if b.detail else 3):
                    z = beam_z - 0.22 - k * (0.08 if b.detail else 0.16)
                    import bo_food as F
                    F._ball(b, x + (0.025 if k % 2 else -0.025), 1.55, z - 0.04, 0.04, "onion", g.rng, sides=6)
            else:  # dried fish on a cord, heads down
                for k in range(3 if b.detail else 1):
                    xx = x + (k - 1) * 0.05
                    K.plate(b, [(xx, 1.55, beam_z - 0.2), (xx + 0.025, 1.55, beam_z - 0.32), (xx, 1.55, beam_z - 0.58),
                                (xx - 0.025, 1.55, beam_z - 0.32)], (0, 1, 0), 0.015, "fish", stage=0.95,
                            tint=g.rng.uniform(0.4, 0.7))


def _goods_food(b, rng, g):
    """Pyramids of oranges and onions on the counter, a crooked tower of cheeses, trays of the rest; hams, a plait
    of onions and dried fish hung from the awning; baskets tipped over with their oranges and onions on the slabs;
    an open sack of grain with a heap poured out; a cloth thrown over the counter; crates and sacks heaped round."""
    import bo_food as F
    x0, y0, x1, y1 = COUNTER
    w = (x1 - x0 - 0.1) / 6
    trays = ["wheat", "oranges", "onions", "cheese", "carrots", "fish"]
    for i, food in enumerate(trays):
        tx = x0 + 0.05 + i * w
        with D.goods(b, food):
            if food in ("oranges", "onions"):  # a pyramid on a tray: 4 x 3, 3 x 2, 2 x 1, 1
                part, r = ("orange_fruit", 0.045) if food == "oranges" else ("onion", 0.042)
                b.box(t(tx + 0.02), t(y0 + 0.08), t(TOP), t(w - 0.04), t(y1 - y0 - 0.16), t(0.02), "wood", stage=0.95)
                levels = ((4, 3), (3, 2), (2, 1), (1, 1)) if b.detail else ((3, 2), (1, 1))
                for lv, (nx, ny) in enumerate(levels):
                    for ix in range(nx):
                        for iy in range(ny):
                            px = tx + w / 2 + (ix - (nx - 1) / 2) * 2 * r * 1.02
                            py = (y0 + y1) / 2 + (iy - (ny - 1) / 2) * 2 * r * 1.02
                            F._ball(b, px, py, TOP + 0.02 + lv * r * 1.45, r, part, g.rng, sides=8 if b.detail else 5)
            elif food == "cheese":  # a crooked tower of cheese wheels
                cx, cy = tx + w / 2, (y0 + y1) / 2
                for k in range(5 if b.detail else 3):
                    b.lathe(t(cx + g.rng.uniform(-0.03, 0.03)), t(cy + g.rng.uniform(-0.03, 0.03)), t(TOP + k * 0.08),
                            [(t(0.15), 0), (t(0.16), t(0.04)), (t(0.15), t(0.08))], "cheese", sides=12 if b.detail else 6,
                            stage=0.95, tint=g.rng.uniform(0.4, 0.7), top="cheese")
            else:
                F.strip(b, food, tx, y0 + 0.05, TOP, w, y1 - y0 - 0.1, rng)
    with D.goods(b, "food"):
        _counter_cloth(b, g, "linen", x0 + 0.05 + 4 * w)
    _hang(b, g, [(0.75, "ham", "pork"), (1.05, "onions", "onions"), (1.4, "fish", "fish"), (2.55, "ham", "pork"),
                 (2.85, "onions", "onions"), (3.2, "ham", "meat")])
    with D.goods(b, "oranges"):
        _spilt_basket(b, g, "front", "orange_fruit", rng, "spilt oranges")
    with D.goods(b, "onions"):
        _spilt_basket(b, g, "front", "onion", rng, "spilt onions", r=0.04)
    with D.goods(b, "wheat"):  # an open sack, its grain poured out in a heap beside it
        spot = g.put("front", 0.32)
        if spot:
            x, y = spot
            b.prop("open sack", t(x - 0.22), t(y - 0.22), t(Z0), t(x + 0.22), t(y + 0.22), t(Z0 + 0.48))
            b.lathe(t(x - 0.1), t(y), t(Z0), [(t(0.12), 0), (t(0.16), t(0.12)), (t(0.15), t(0.36)), (t(0.17), t(0.44))],
                    "linen", sides=10 if b.detail else 6, stage=0.95, tint=0.6, top="grain")
            b.lathe(t(x + 0.14), t(y + 0.04), t(Z0), [(t(0.16), 0), (t(0.08), t(0.07)), (t(0.0), t(0.1))], "grain",
                    sides=10 if b.detail else 6, stage=0.95, tint=0.55)
    for i, food in enumerate(["carrots", "urchins", "fish", "cheese", "pork", "meat", "urchins", "carrots", "oranges"]):
        _food_crate(b, g, food, ("front", "west", "east")[i % 3], rng, "crate %d" % i)
    with D.goods(b, "wheat"):
        for i in range(7):
            _sack(b, g, ("back", "back", "east", "west")[i % 4], rng, "sack %d" % i)
    for i, food in enumerate(["pork", "meat", "cheese", "carrots", "onions", "oranges", "fish"]):
        _food_crate(b, g, food, "back", rng, "stock %d" % i)


def _bale_lying(b, x, y, ang, sc, tint):
    """A bale fallen on its side."""
    ax = (math.cos(ang), math.sin(ang), 0.0)
    h, r = 0.40 * sc, 0.24 * sc
    K.revolve(b, (x - ax[0] * h / 2, y - ax[1] * h / 2, Z0 + r * 0.92), ax,
              [(r * 0.7, 0.0), (r, h * 0.3), (r * 0.95, h * 0.75), (r * 0.5, h)], "wool", sides=10 if b.detail else 6,
              stage=0.95, tint=tint)


def _goods_fleece(b, rng, g):
    """Fleeces piled unevenly on the counter and hung over its edge; crooked towers of bales at the back, one fallen
    off; baskets of dyed skeins, one tipped, a strand trailing over the slabs; a distaff and spindle at the end."""
    x0, y0, x1, y1 = COUNTER
    with D.goods(b, "fleece"):
        for i in range(9):
            cx = x0 + 0.15 + (x1 - x0 - 0.3) * (i + 0.5) / 9 + g.rng.uniform(-0.04, 0.04)
            for k in range(g.rng.randint(1, 4)):
                _flat_box(b, cx, (y0 + y1) / 2 + g.rng.uniform(-0.04, 0.04), TOP + k * 0.07, 0.32, y1 - y0 - 0.18,
                          0.07, g.rng.uniform(-0.25, 0.25), "wool", tint=g.rng.uniform(0.5, 0.95))
        for x in (x0 + 0.3, x0 + 1.4, x0 + 2.3):  # fleeces hung over the front edge
            _counter_cloth(b, g, "wool", x + g.rng.uniform(-0.05, 0.05))
        # Two crooked towers of bales at the back, one of five, one of three; a bale fallen off the tall one.
        for (tx, ty, n) in ((1.15, 0.95, 5), (2.65, 1.0, 3)):
            g.taken.append((tx, ty, 0.36))
            sc = 0.8
            for k in range(n):
                D.wool_bale(b, tx + g.rng.uniform(-0.04, 0.04) * k / n, ty + g.rng.uniform(-0.04, 0.04) * k / n,
                            scale=sc, rng=rng, z=Z0 + k * (0.4 * sc + 0.002), name="tower %d %d" % (int(tx * 10), k))
        spot = g.put("back", 0.3)
        if spot:
            b.prop("fallen bale", t(spot[0] - 0.2), t(spot[1] - 0.2), t(Z0), t(spot[0] + 0.2), t(spot[1] + 0.2), t(Z0 + 0.4))
            _bale_lying(b, spot[0], spot[1], g.rng.uniform(0, math.pi), 0.8, 0.7)
        for i in range(6):  # bales round the front and the ends
            sc = g.rng.uniform(0.7, 0.85)
            spot = g.put(("front", "front", "west", "east")[i % 4], 0.24 * sc * 1.6)
            if spot:
                D.wool_bale(b, spot[0], spot[1], scale=sc, rng=rng, z=Z0, name="bale %d" % i)
        with b.making("cloth"):  # dyed yarn, in the cloths' colours (bo_story.skeins)
            colours = ("cloth", "sky_cloth", "saffron_cloth", "purple_cloth", "sage_cloth")
            for i in range(2):  # baskets of dyed skeins, the second tipped over, a strand trailing from it
                spot = g.put("front", 0.3)
                if spot is None:
                    continue
                x, y = spot
                q = 0.21
                b.prop("skeins %d" % i, t(x - q), t(y - q), t(Z0), t(x + q), t(y + q), t(Z0 + 0.4))
                if i == 0:
                    b.lathe(t(x), t(y), t(Z0), [(t(0.14), 0), (t(0.2), t(0.22)), (t(0.21), t(0.25))], "wood",
                            sides=12 if b.detail else 6, stage=0.95, tint=0.6)
                    for k in range(7 if b.detail else 3):
                        a = 2 * math.pi * k / 7
                        K.blob(b, (x + 0.09 * math.cos(a) * (k > 0), y + 0.09 * math.sin(a) * (k > 0), Z0 + 0.26),
                               (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda a_, e, f: 0.06, colours[k % 5], rings=4, segs=6,
                               tint=0.55)
                else:
                    a = g.rng.uniform(0, 2 * math.pi)
                    ax = (math.cos(a), math.sin(a), 0.0)
                    K.revolve(b, (x - ax[0] * 0.15, y - ax[1] * 0.15, Z0 + 0.15), ax, [(0.14, 0.0), (0.2, 0.22), (0.21, 0.25)],
                              "wood", sides=12 if b.detail else 6, stage=0.95, tint=0.6)
                    for k in range(3):
                        K.blob(b, (x + ax[0] * (0.15 + k * 0.1), y + ax[1] * (0.15 + k * 0.1) + (k - 1) * 0.05, Z0 + 0.05),
                               (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda a_, e, f: 0.055, colours[k], rings=4, segs=6,
                               tint=0.55)
                    if b.detail:  # a strand of yarn trailing away over the slabs
                        pts = [(t(x + ax[0] * (0.4 + 0.12 * k) + 0.06 * math.sin(k)), t(y + ax[1] * (0.4 + 0.12 * k)
                                + 0.06 * math.cos(k * 1.3)), t(Z0 + 0.006)) for k in range(6)]
                        b.tube_path(pts, t(0.005), "cloth", sides=4, stage=0.95)
            spot = g.put("east", 0.12)
            if spot and b.detail:  # a distaff with its fleece, a spindle by it, leant at the counter's end
                x, y = spot
                b.prop("distaff", t(x - 0.08), t(y - 0.08), t(Z0), t(x + 0.08), t(y + 0.08), t(Z0 + 1.05))
                b.tube_path([(t(x), t(y), t(Z0)), (t(x - 0.05), t(y), t(Z0 + 1.0))], t(0.012), "wood", sides=5, stage=0.95)
                K.blob(b, (x - 0.045, y, Z0 + 0.9), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                       lambda a, e, f: 1.0 / math.sqrt((a / 0.05) ** 2 + (e / 0.1) ** 2 + (f / 0.05) ** 2), "wool",
                       rings=6, segs=8, tint=0.8)
                b.tube_path([(t(x + 0.05), t(y), t(Z0)), (t(x + 0.03), t(y), t(Z0 + 0.35))], t(0.006), "wood", sides=4,
                            stage=0.95)
                b.lathe(t(x + 0.045), t(y), t(Z0 + 0.05), [(t(0.03), 0), (t(0.03), t(0.012))], "roof_tile", sides=8, stage=0.95)
            if b.detail:  # skeins of dyed wool hung on a line between the back posts
                line = [(t(0.3), t(0.32), t(Z0 + 1.8)), (t(3.7), t(0.32), t(Z0 + 1.8))]
                b.tube_path(line, t(0.006), "rope", sides=4, stage=0.95)
                for k in range(14):
                    x = 0.45 + k * 0.23
                    b.tube_path([(t(x), t(0.32), t(Z0 + 1.8)), (t(x + 0.02), t(0.33), t(Z0 + 1.45 - (k % 3) * 0.05))],
                                t(0.025), colours[k % 5], sides=5, stage=0.95, tint=0.55)


def _greave(b, x, y, z, tint, up=True):
    """A greave: a bronze shell shaped to the shin, standing or lying."""
    if up:
        b.lathe(t(x), t(y), t(z), [(t(0.045), 0), (t(0.055), t(0.12)), (t(0.06), t(0.25)), (t(0.05), t(0.36))], "bronze",
                sides=10 if b.detail else 5, stage=0.95, tint=tint)
    else:
        K.revolve(b, (x, y, z + 0.055), (0.0, 1.0, 0.0), [(0.045, 0.0), (0.055, 0.12), (0.06, 0.25), (0.05, 0.36)],
                  "bronze", sides=10 if b.detail else 5, stage=0.95, tint=tint)


# Hoplite arms (owner, 2026-11-29: "on the shields a black ornamented V for the hoplites, the helmets a tall
# hoplite crest, hanging swords and sheaves of spears in wooden holders"). The sword a Greek hoplite carried is the
# xiphos (the owner named the Roman gladius: the same short sword's place), a leaf-shaped blade.
SHIELD = [(0.33, 0.0), (0.33, 0.02), (0.22, 0.06), (0.0, 0.08)]


def _shield_h(r):
    """The shield's face over its rim at the radius r (SHIELD's profile)."""
    return 0.02 + (0.33 - r) / 0.11 * 0.04 if r >= 0.22 else 0.06 + (0.22 - r) / 0.22 * 0.02


def _shield(b, base, axis, tint, deco=True):
    """A round hoplite shield (an aspis), its face along `axis`, painted with a black V between its arms' notched
    ends and a black ring inside its rim."""
    K.revolve(b, base, axis, SHIELD, "bronze", sides=18 if b.detail else 8, stage=0.95, tint=tint)
    if not deco:
        return
    ax = K._norm(axis)
    zup = (0.0, 0.0, 1.0) if abs(ax[2]) < 0.95 else (1.0, 0.0, 0.0)
    d = sum(zup[i] * ax[i] for i in range(3))
    up = K._norm(tuple(zup[i] - d * ax[i] for i in range(3)))
    side = K._norm(K._cross(up, ax))

    def at(sx, uy):
        r = math.hypot(sx, uy)
        h = _shield_h(min(r, 0.33)) + 0.004
        return tuple(base[i] + ax[i] * h + side[i] * sx + up[i] * uy for i in range(3))

    def strip(p0, p1, w, n):
        nx, ny = -(p1[1] - p0[1]), p1[0] - p0[0]
        L = math.hypot(nx, ny)
        nx, ny = nx / L * w / 2, ny / L * w / 2
        for k in range(n):
            a0, a1 = k / n, (k + 1) / n
            q0 = (p0[0] + (p1[0] - p0[0]) * a0, p0[1] + (p1[1] - p0[1]) * a0)
            q1 = (p0[0] + (p1[0] - p0[0]) * a1, p0[1] + (p1[1] - p0[1]) * a1)
            K.plate(b, [at(q0[0] + nx, q0[1] + ny), at(q1[0] + nx, q1[1] + ny), at(q1[0] - nx, q1[1] - ny),
                        at(q0[0] - nx, q0[1] - ny)], ax, 0.002, "metal_paint", stage=0.96, tint=0.5)
    n = 4 if b.detail else 1
    for s in (-1, 1):  # the V's arms, from the upper rim down to a point below the middle
        strip((s * 0.19, 0.17), (0.0, -0.19), 0.065, n)
        if b.detail:  # each arm's end notched: a small triangle out from it
            K.plate(b, [at(s * 0.19 - 0.04, 0.19), at(s * 0.19 + 0.04, 0.2), at(s * 0.19, 0.25)], ax, 0.002,
                    "metal_paint", stage=0.96, tint=0.5)
    if b.detail:  # the ring inside the rim
        m = 24
        for k in range(m):
            a0, a1 = 2 * math.pi * k / m, 2 * math.pi * (k + 1) / m
            K.plate(b, [at(0.265 * math.cos(a0), 0.265 * math.sin(a0)), at(0.265 * math.cos(a1), 0.265 * math.sin(a1)),
                        at(0.295 * math.cos(a1), 0.295 * math.sin(a1)), at(0.295 * math.cos(a0), 0.295 * math.sin(a0))],
                    ax, 0.002, "metal_paint", stage=0.96, tint=0.5)


def _helmet(b, x, y, z, tint, axis=None, crest="cloth", lining="hide"):
    """A bronze helmet. Lying (`axis`): a plain shell. Standing: a Corinthian helmet, the hoplite's (owner
    2026-11-30: "popraw hoplickie hełmy"), facing the road (+y): a domed crown with a raised brow ridge; below it
    the face guard, beaten in one with the crown, open only at the eyes, either side of the long nose guard, and
    in a slit down between the cheek pieces; the cheeks drawn in to the chin, the neck guard flaring at the back;
    a dark leather lining inside, so the openings read (`lining`: a statue's helmet is bronze through); a tall crest
    of horsehair on a stilt, front to back."""
    prof = [(0.11, 0.0), (0.12, 0.08), (0.08, 0.16), (0.01, 0.2)]
    if axis is not None:
        K.revolve(b, (x, y, z), axis, prof, "bronze", sides=12 if b.detail else 6, stage=0.95, tint=tint)
        return
    elong = lambda a: 1.0 + 0.1 * math.sin(a) ** 2  # longer front to back than across
    if not b.detail:
        b.lathe(t(x), t(y), t(z), [(t(0.1), 0), (t(0.11), t(0.13)), (t(0.08), t(0.2)), (t(0.01), t(0.235))], "bronze",
                sides=6, stage=0.95, tint=tint)
    else:
        hb = 0.15  # the brow's height: the face guard below it, as tall as a face
        b.lathe(t(x), t(y), t(z + hb), [(t(0.106), 0), (t(0.1), t(0.045)), (t(0.075), t(0.08)), (t(0.035), t(0.097)),
                                        (t(0.0), t(0.1))], "bronze", sides=20, stage=0.95, tint=tint, shape=elong)
        b.lathe(t(x), t(y), t(z + hb - 0.008), [(t(0.108), 0), (t(0.113), t(0.008)), (t(0.108), t(0.016))], "bronze",
                sides=20, stage=0.95, tint=tint - 0.12, shape=elong)  # the brow ridge
        b.lathe(t(x), t(y), t(z + 0.004), [(t(0.088), 0), (t(0.09), t(hb + 0.05)), (t(0.0), t(hb + 0.08))], lining,
                sides=12, stage=0.95, tint=0.15, shape=elong)  # the lining, dark through the openings
        bands = (0.0, 0.045, 0.085, 0.122, hb)
        n = 20
        for k in range(n):
            a0, a1 = 2 * math.pi * k / n, 2 * math.pi * (k + 1) / n
            am = (a0 + a1) / 2
            front = math.sin(am)  # +1 at the front (+y), -1 at the back
            for m in range(4):
                if front > 0.95 and m < 2:  # the slit between the cheek pieces
                    continue
                if m == 2 and 0.3 < front < 0.97:  # the eyes, either side of the nose guard
                    continue

                def pt(a, h):
                    f = math.sin(a)
                    low = 1 - h / hb
                    r = (0.1 + 0.006 * h / hb - 0.03 * low * max(0.0, f) ** 2 + 0.038 * low * max(0.0, -f)) * elong(a)
                    return (x + r * math.cos(a), y + r * math.sin(a), z + h)
                h0, h1 = bands[m], bands[m + 1]
                K.plate(b, [pt(a0, h0), pt(a1, h0), pt(a1, h1), pt(a0, h1)], (math.cos(am), math.sin(am), 0.0), 0.006,
                        "bronze", stage=0.95, tint=tint)
    b.box(t(x - 0.01), t(y - 0.01), t(z + 0.235), t(0.02), t(0.02), t(0.04), "bronze", stage=0.95)  # the stilt
    n = 9 if b.detail else 4
    top = []
    for k in range(n + 1):  # the crest's arc, high over the crown, falling to the nape
        q = k / n
        yy = -0.2 + 0.38 * q
        top.append((x, y + yy, z + 0.27 + 0.2 * math.sin(math.pi * (0.15 + 0.75 * q)) - 0.05 * q))
    bottom = [(x, y + 0.18, z + 0.25), (x, y - 0.2, z + 0.25)]
    K.plate(b, top + bottom, (1, 0, 0), 0.04, crest, stage=0.95, tint=0.5)


def _cuirass(b, x, y, z, tint):
    """A bronze muscle cuirass on the dummy's shoulders (z its waist's foot): a torso broad at the chest and narrow
    at the waist, the breast's muscles raised, the belly's lines beaten in, a rolled rim at the waist; under it
    two rows of leather strips (pteruges) hanging to the thighs."""
    cz = z + 0.27

    def torso(a, e, f):  # a rounded box: broad at the chest, narrow at the waist, cut in to the armholes above
        rx = 0.155 + 0.04 * max(-1.0, min(1.0, (e + 0.1) * 1.4))
        if e > 0.4:  # over the chest the sides draw in: the armholes, the shoulder straps between them and the neck
            rx -= 0.075 * ((e - 0.4) / 0.6) ** 1.3
        across = (abs(a / rx) ** 2.4 + abs(f / 0.112) ** 2.4) ** (1 / 2.4)  # the section: a rounded oblong
        return 1.0 / (across ** 5 + abs(e / 0.27) ** 5) ** 0.2  # flat-topped: the shoulders square
    K.blob(b, (x, y, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0), torso, "bronze", rings=10 if b.detail else 4,
           segs=16 if b.detail else 6, tint=tint)
    za = cz + 0.18  # the armholes' middle
    for sd in (-1, 1):
        # the armhole's rolled rim, an upright oval on the side where the cuirass is cut in
        rim = [(t(x + sd * 0.158), t(y + 0.07 * math.cos(2 * math.pi * k / 14)), t(za + 0.085 * math.sin(2 * math.pi * k / 14)))
               for k in range(15)]
        if b.detail:
            b.tube_path(rim, t(0.01), "bronze", sides=5, stage=0.96, tint=tint - 0.1)
        # the stand's arm, out of the shoulder bar, down and out inside the sleeve, its end showing
        ax = (sd * 0.72, 0.0, -0.69)
        b.log((t(x + sd * 0.1), t(y), t(za + 0.02)), (t(x + sd * (0.1 + 0.34 * 0.72)), t(y), t(za + 0.02 - 0.34 * 0.69)),
              t(0.022), sides=6, stage=0.95, tint=0.4)
        with b.making("cloth"):  # the chiton's loose sleeve out of the armhole, hanging to the elbow, its hem rolled
            K.revolve(b, (x + sd * 0.135, y, za + 0.01), ax, [(0.062, 0.0), (0.072, 0.06), (0.082, 0.14), (0.08, 0.175),
                                                              (0.062, 0.172)], "linen",
                      sides=14 if b.detail else 6, tint=0.7)
    if not b.detail:
        return
    fy = lambda zz, xx=0.0: y + 0.112 * max(0.0, 1 - abs(xx / 0.19) ** 2.4) ** (1 / 2.4) * max(0.0, 1 - abs((zz - cz) / 0.27) ** 5) ** 0.2 + 0.002
    for sd in (-1, 1):  # the breast's muscles drawn by their lower edges, curving up to the armpits
        pec = [(t(x + sd * u), t(fy(cz + 0.07 + 0.06 * (u / 0.15) ** 2, u) + 0.004), t(cz + 0.07 + 0.06 * (u / 0.15) ** 2))
               for u in (0.01, 0.05, 0.09, 0.13)]
        b.tube_path(pec, t(0.005), "bronze", sides=4, stage=0.96, tint=tint - 0.08)
    b.tube_path([(t(x), t(fy(cz + 0.04)), t(cz + 0.04)), (t(x), t(fy(cz - 0.2)), t(cz - 0.2))], t(0.004), "bronze",
                sides=4, stage=0.96, tint=tint - 0.08)  # the breastbone's and the belly's middle line
    zr = cz - 0.235  # the rim at the waist
    rim = [(t(x + 0.112 * math.cos(2 * math.pi * k / 16)), t(y + 0.09 * math.sin(2 * math.pi * k / 16)), t(zr))
           for k in range(17)]
    b.tube_path(rim, t(0.012), "bronze", sides=6, stage=0.96, tint=tint - 0.1)
    with b.making("cloth"):  # the pteruges: strips of stiffened linen in two rows, a fringe at their ends
        for row, (rr, zt, ln) in enumerate(((0.118, zr + 0.01, 0.2), (0.125, zr - 0.05, 0.2))):
            m = 12
            for k in range(m):
                a = 2 * math.pi * (k + 0.5 * row) / m
                ca, sa = math.cos(a), math.sin(a)
                px, py = x + rr * ca, y + rr * 0.8 * sa
                w = 0.03
                spread = 0.05
                K.plate(b, [(px - sa * w, py + ca * w * 0.8, zt), (px + sa * w, py - ca * w * 0.8, zt),
                            (px + sa * w + ca * spread, py - ca * w * 0.8 + sa * spread * 0.8, zt - ln),
                            (px - sa * w + ca * spread, py + ca * w * 0.8 + sa * spread * 0.8, zt - ln)],
                        (ca, sa, 0.0), 0.006, "linen", stage=0.96, tint=0.55 + 0.2 * ((k + row) % 2))
                if row == 1:  # the fringe
                    for q in (-0.6, 0.0, 0.6):
                        fx0 = px + ca * spread + sa * w * q
                        fy0 = py + sa * spread * 0.8 - ca * w * 0.8 * q
                        b.tube_path([(t(fx0), t(fy0), t(zt - ln)), (t(fx0 + ca * 0.01), t(fy0 + sa * 0.008), t(zt - ln - 0.04))],
                                    t(0.004), "linen", sides=3, stage=0.96, tint=0.6)


def _xiphos(b, x, y, ztop, tint, sheath=False):
    """A xiphos hung by its pommel: a cord, the pommel, a short grip, a crossguard, a leaf-shaped blade below."""
    b.tube_path([(t(x), t(y), t(ztop)), (t(x), t(y), t(ztop - 0.1))], t(0.004), "rope", sides=4, stage=0.95)
    z = ztop - 0.1
    b.lathe(t(x), t(y), t(z - 0.04), [(t(0.02), 0), (t(0.025), t(0.02)), (t(0.012), t(0.04))], "bronze", sides=8,
            stage=0.95)
    b.lathe(t(x), t(y), t(z - 0.15), [(t(0.016), 0), (t(0.014), t(0.11))], "dark_wood", sides=6, stage=0.95)
    b.box(t(x - 0.065), t(y - 0.015), t(z - 0.17), t(0.13), t(0.03), t(0.02), "bronze", stage=0.95)
    blade = [(0.0, 0.0), (0.025, -0.05), (0.032, -0.3), (0.042, -0.45), (0.02, -0.56), (0.0, -0.62)]
    outline = blade + [(-u, v) for u, v in reversed(blade[1:-1])]
    if sheath:  # in its scabbard of leather
        outline = [(0.0, 0.0), (0.04, -0.04), (0.045, -0.5), (0.03, -0.6), (0.0, -0.64), (-0.03, -0.6), (-0.045, -0.5),
                   (-0.04, -0.04)]
    K.plate(b, [(x + u, y, z - 0.17 + v) for u, v in outline], (0, 1, 0), 0.008, "hide" if sheath else "iron",
            stage=0.95, tint=tint)


def _spear_holder(b, g, x, y, n, name):
    """A sheaf of spears in a wooden holder: a plank with two posts and two cross bars, the spears between them,
    their heads up, a little fanned."""
    b.prop(name, t(x - 0.14), t(y - 0.32), t(Z0), t(x + 0.14), t(y + 0.32), t(Z0 + 2.05))
    b.box(t(x - 0.14), t(y - 0.32), t(Z0), t(0.28), t(0.64), t(0.05), "dark_wood", stage=0.95, tint=0.45)
    for s in (-1, 1):
        b.box(t(x - 0.03), t(y + s * 0.29 - 0.03), t(Z0), t(0.06), t(0.06), t(1.2), "wood", stage=0.95, tint=0.5)
    for zz in (0.45, 1.1):
        for s in (-1, 1):
            b.box(t(x + s * 0.06 - 0.015), t(y - 0.3), t(Z0 + zz), t(0.03), t(0.6), t(0.05), "wood", stage=0.95)
    for k in range(n):
        yy = y - 0.22 + 0.44 * k / max(n - 1, 1)
        lean = (yy - y) * 0.12 + g.rng.uniform(-0.02, 0.02)
        top = (x + g.rng.uniform(-0.03, 0.03), yy + lean, Z0 + 1.85 + g.rng.uniform(-0.08, 0.08))
        b.tube_path([(t(x), t(yy), t(Z0 + 0.05)), K._tiles(top)], t(0.013), "wood", sides=5, stage=0.95)
        b.lathe(t(top[0]), t(top[1]), t(top[2]), [(t(0.024), 0), (t(0.0), t(0.13))], "iron", sides=6, stage=0.95)


def _goods_armor(b, rng, g):
    """A dummy in a full panoply at the front (helmet, cuirass, greaves, a shield at its foot) to catch the eye;
    crested helmets crowding the counter; shields with the black V leaning on it and fanned out in stacks before it;
    swords hung from the awning; sheaves of spears in wooden holders at the counter's ends; a heap of helmets and
    greaves just brought in at the back; an anvil and hammer by the back post."""
    x0, y0, x1, y1 = COUNTER
    crests = ("cloth", "linen", "saffron_cloth", "cloth", "black_cloth")
    with D.goods(b, "armor"):
        for i in range(7):
            cx = x0 + 0.25 + i * 0.42 + g.rng.uniform(-0.04, 0.04)
            cy = (y0 + y1) / 2 + g.rng.uniform(-0.1, 0.1)
            _helmet(b, cx, cy, TOP, g.rng.uniform(0.35, 0.6), crest=crests[i % 5])
        for i, x in enumerate((0.75, 1.55, 2.4)):  # shields leaning against the counter, facing the road
            x += g.rng.uniform(-0.08, 0.08)
            _shield(b, (x, 2.67, Z0 + 0.36), (g.rng.uniform(-0.2, 0.2), 1.0, 0.28), g.rng.uniform(0.4, 0.6))
            b.box(t(x - 0.05), t(2.55), t(Z0), t(0.1), t(0.25), t(0.04), "dark_wood", stage=0.95)
        g.taken += [(0.75, 2.75, 0.36), (1.55, 2.75, 0.36), (2.4, 2.75, 0.36)]
        # The dummy: a post on a cross foot, a bar for its shoulders, the panoply on it.
        dx, dy = 3.2, 3.2
        g.taken.append((dx, dy, 0.45))
        b.prop("dummy", t(dx - 0.42), t(dy - 0.2), t(Z0), t(dx + 0.42), t(dy + 0.2), t(Z0 + 2.1))  # its sleeves out
        b.box(t(dx - 0.25), t(dy - 0.04), t(Z0), t(0.5), t(0.08), t(0.06), "dark_wood", stage=0.95)
        b.box(t(dx - 0.04), t(dy - 0.2), t(Z0), t(0.08), t(0.4), t(0.06), "dark_wood", stage=0.95)
        b.box(t(dx - 0.03), t(dy - 0.03), t(Z0), t(0.06), t(0.06), t(1.55), "dark_wood", stage=0.95)
        b.box(t(dx - 0.13), t(dy - 0.025), t(Z0 + 1.28), t(0.26), t(0.05), t(0.05), "dark_wood", stage=0.95)  # in the cuirass
        _cuirass(b, dx, dy, Z0 + 0.84, 0.55)  # its waist at the hips' height of a man
        _helmet(b, dx, dy, Z0 + 1.38, 0.5, crest="cloth")  # on the post over the cuirass, as on a head
        for s in (-1, 1):
            _greave(b, dx + s * 0.07, dy + 0.06, Z0 + 0.12, 0.5)
        _shield(b, (dx + 0.05, dy + 0.18, Z0 + 0.36), (0.1, 1.0, 0.3), 0.45)
        for i in range(2):  # shields fanned out, one over another, the V on the top one
            spot = g.put("front", 0.42)
            if spot is None:
                continue
            x, y = spot
            q = 0.29
            b.prop("shields %d" % i, t(x - q), t(y - q), t(Z0), t(x + q), t(y + q), t(Z0 + 0.3))
            a = g.rng.uniform(0, 2 * math.pi)
            n = 3 if b.detail else 2
            for k in range(n):
                off = (k - 1) * 0.08
                _shield(b, (x + math.cos(a) * off, y + math.sin(a) * off, Z0 + k * 0.08), (0.0, 0.0, 1.0),
                        g.rng.uniform(0.35, 0.6), deco=k == n - 1)
        # Swords hung from the awning's front beam, some bare, some in their scabbards.
        beam_z = Z0 + 2.0 - 0.06
        for k, x in enumerate((0.7, 1.05, 1.4, 2.55, 2.9, 3.25)):
            b.prop("sword %d" % k, t(x - 0.07), t(1.52), t(beam_z - 0.95), t(x + 0.07), t(1.58), t(beam_z))
            _xiphos(b, x, 1.55, beam_z, g.rng.uniform(0.4, 0.7), sheath=k % 3 == 2)
        # Sheaves of spears in wooden holders at the counter's two ends.
        for zone, name in (("west", "spears west"), ("east", "spears east")):
            x0z, y0z, x1z, y1z = ZONES[zone]
            hx, hy = (x0z + x1z) / 2, (y0z + y1z) / 2
            g.taken.append((hx, hy, 0.36))
            _spear_holder(b, g, hx, hy, 6 if b.detail else 3, name)
        for i in range(4 if b.detail else 2):  # helmets and greaves just brought in, in a heap at the back
            spot = g.put("back", 0.16)
            if spot is None:
                continue
            x, y = spot
            q = 0.11
            b.prop("heap %d" % i, t(x - q), t(y - q), t(Z0), t(x + q), t(y + q), t(Z0 + 0.24))
            if i % 2:
                _greave(b, x - 0.03, y - 0.15, Z0, 0.45, up=False)
            else:
                a = g.rng.uniform(0, 2 * math.pi)
                _helmet(b, x, y, Z0 + 0.1, 0.4, axis=(math.cos(a), math.sin(a), 0.4))
        spot = g.put((0.42, 0.42, 1.2, 1.44), 0.25)
        if spot:  # an anvil on a stump, a hammer leant on it
            x, y = spot
            b.prop("anvil", t(x - 0.17), t(y - 0.17), t(Z0), t(x + 0.17), t(y + 0.27), t(Z0 + 0.7))
            b.log((t(x), t(y), t(Z0)), (t(x), t(y), t(Z0 + 0.45)), t(0.17), sides=10 if b.detail else 6, stage=0.95)
            b.box(t(x - 0.14), t(y - 0.07), t(Z0 + 0.45), t(0.28), t(0.14), t(0.14), "iron", stage=0.95, tint=0.4)
            TL.smith_hammer(b, (x + 0.068, y + 0.24, Z0 + 0.026), (1, 0, 0), (0, -0.07, 0.4), scale=0.85,
                            haft_len=0.4)  # its head on the ground, its haft leant on the stump


# Hay (owner, 2026-11-29: "fix the hay at the horse stall"): loose and stalky, as hay is.
def _straws(b, g, x, y, z, n, reach, up=0.3, spread=1.0):
    """n straws from about (x, y, z), every way out and a little up."""
    for k in range(n):
        a = g.rng.uniform(0, 2 * math.pi)
        L = g.rng.uniform(0.6, 1.0) * reach
        rx, ry = x + g.rng.uniform(-0.03, 0.03) * spread, y + g.rng.uniform(-0.03, 0.03) * spread
        tip = (rx + math.cos(a) * L, ry + math.sin(a) * L, z + g.rng.uniform(-0.2, 1.0) * up * L)
        b.strand(K._tiles((rx, ry, z)), K._tiles(tip), t(0.012), "hay", stage=0.95, tint=g.rng.uniform(0.65, 0.95))


def _hay_heap(b, g, x, y):
    """A heap of loose hay: a lumpy mound, straws sticking out of it all over."""
    ph = g.rng.uniform(0, 6.28)

    def r(a, e, f):
        lump = 1.0 + 0.1 * math.sin(5 * a + ph) * math.cos(4 * f) + 0.07 * math.sin(7 * f + 2 * a)
        return lump / math.sqrt((a / 0.55) ** 2 + (e / 0.34) ** 2 + (f / 0.5) ** 2)
    cz = 0.42  # its middle: its lumpy foot (0.34 x 1.17 m below) just above the ground, under the slabs
    K.blob(b, (x, y, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0), r, "hay", rings=10 if b.detail else 4,
           segs=16 if b.detail else 6, tint=0.62)
    if not b.detail:
        return
    for k in range(45):  # straws lying over the mound's surface, a few ends lifting from it
        a = g.rng.uniform(0, 2 * math.pi)
        e = g.rng.uniform(0.05, 0.9)
        rr = math.sqrt(max(0.0, 1 - e * e))
        dx, dy, dz = math.cos(a) * rr, math.sin(a) * rr, e
        k_ = r(dx, dz, dy) * 1.0
        px, py, pz = x + dx * k_, y + dy * k_, cz + dz * k_
        if pz < Z0 + 0.02:
            continue
        b_ = g.rng.uniform(0, 2 * math.pi)  # a direction along the surface: across the normal, a little out of it
        tx, ty, tz = -math.sin(a) * math.cos(b_), math.cos(a) * math.cos(b_), math.sin(b_) * rr
        L = g.rng.uniform(0.06, 0.13)
        tip = (px + (tx + dx * 0.3) * L, py + (ty + dy * 0.3) * L, pz + (tz + dz * 0.3) * L)
        b.strand(K._tiles((px, py, pz)), K._tiles(tip), t(0.014), "hay", stage=0.95, tint=g.rng.uniform(0.7, 0.95))
    _straws(b, g, x, y, Z0 + 0.01, 25, 0.75, up=0.05, spread=6)  # spilt round its foot


def _hay_bale(b, g, x, y, z, ang, tint):
    """A bale of hay: a block of pressed hay, two ropes round it, straws sticking from its ends."""
    w, d, h = 0.6, 0.38, 0.3
    _flat_box(b, x, y, z, w, d, h, ang, "hay", tint=tint)
    if not b.detail:
        return
    c, s = math.cos(ang), math.sin(ang)
    for u in (-0.16, 0.16):  # the ropes round it
        cx, cy = x + c * u, y + s * u
        ring = []
        for k in range(9):
            q = k / 8
            vv = (-d / 2 - 0.004) if q < 0.25 else ((-d / 2 - 0.004) + (q - 0.25) * 2 * (d + 0.008) if q < 0.75 else d / 2 + 0.004)
            zz = z - 0.002 + (h + 0.006) * (min(q, 0.25) / 0.25 if q < 0.5 else (1 - max(q, 0.75)) / 0.25 + 0.0)
            ring.append((cx - s * vv, cy + c * vv, zz))
        b.tube_path([K._tiles(p) for p in ring], t(0.007), "rope", sides=4, stage=0.95)
    for end in (-1, 1):  # straws from its cut ends
        ex, ey = x + c * end * w / 2, y + s * end * w / 2
        for k in range(8):
            vv, zz = g.rng.uniform(-d / 2, d / 2), z + g.rng.uniform(0.03, h - 0.03)
            px, py = ex - s * vv, ey + c * vv
            L = g.rng.uniform(0.05, 0.12)
            b.strand(K._tiles((px, py, zz)), K._tiles((px + c * end * L, py + s * end * L, zz + g.rng.uniform(-0.04, 0.04))),
                     t(0.01), "hay", stage=0.95, tint=g.rng.uniform(0.5, 0.85))


def _bucket(b, x, y, tint, axis=None):
    prof = [(0.13, 0.0), (0.15, 0.3), (0.16, 0.32)]
    if axis is None:
        b.lathe(t(x), t(y), t(Z0), [(t(r), t(h)) for r, h in prof], "wood", sides=10 if b.detail else 6, stage=0.95,
                tint=tint, top="water")
    else:
        K.revolve(b, (x, y, Z0 + 0.14), axis, prof, "wood", sides=10 if b.detail else 6, stage=0.95, tint=tint)


def _wheel(b, cx, cy, cz, axis, r=0.45):
    """A cart's wheel leant on its side: a rim, a hub, eight spokes."""
    ax = K._norm(axis)
    ref = (0.0, 0.0, 1.0) if abs(ax[2]) < 0.9 else (1.0, 0.0, 0.0)
    u = K._norm(K._cross(ax, ref))
    v = K._norm(K._cross(ax, u))
    n = 20 if b.detail else 10
    rim = [K._tiles(tuple(c + (u[i] * math.cos(2 * math.pi * k / n) + v[i] * math.sin(2 * math.pi * k / n)) * r
                          for i, c in enumerate((cx, cy, cz)))) for k in range(n + 1)]
    b.tube_path(rim, t(0.035), "wood", sides=6 if b.detail else 4, stage=0.95, caps=False)
    K.revolve(b, tuple((cx, cy, cz)[i] - ax[i] * 0.08 for i in range(3)), ax, [(0.07, 0.0), (0.07, 0.16)], "dark_wood",
              sides=10 if b.detail else 6, stage=0.95)
    for k in range(8 if b.detail else 4):
        a = 2 * math.pi * k / 8 if b.detail else 2 * math.pi * k / 4
        end = tuple((cx, cy, cz)[i] + (u[i] * math.cos(a) + v[i] * math.sin(a)) * (r - 0.02) for i in range(3))
        b.tube_path([K._tiles((cx, cy, cz)), K._tiles(end)], t(0.018), "wood", sides=4, stage=0.95)


def _goods_horses(b, rng, g):
    """A horse trainer's stall: no counter; a hitching rail with saddle cloths thrown over it any way, a yoke and
    reins hung on it; hay in a heap and in bales, wisps of it about; a water trough and buckets, one kicked over in a
    puddle; sacks of barley; a cart's wheel leant at the back."""
    b.solid("rail", t(0.5), t(2.4), t(Z0), t(3.5), t(2.52), t(Z0 + 1.0), block="rail")
    for x in (0.55, 2.0, 3.45):
        b.box(t(x - 0.05), t(2.41), t(Z0), t(0.1), t(0.1), t(1.0), "wood", stage=0.4, tint=0.45)
    b.box(t(0.5), t(2.4), t(Z0 + 0.92), t(3.0), t(0.12), t(0.1), "wood", stage=0.45, tint=0.5)
    g.taken.append((2.0, 2.46, 0.1))
    with D.goods(b, "horses"):
        for i, (x, part) in enumerate(((0.65, "cloth"), (1.2, "sky_cloth"), (2.2, "saffron_cloth"), (2.85, "purple_cloth"))):
            back, front = g.rng.uniform(0.25, 0.5), g.rng.uniform(0.15, 0.5)  # thrown over unevenly
            w = g.rng.uniform(0.42, 0.55)
            b.box(t(x), t(2.3), t(Z0 + 1.02 - back), t(w), t(0.04), t(back), part, stage=0.95, tint=0.55)
            b.box(t(x), t(2.52), t(Z0 + 1.02 - front), t(w), t(0.04), t(front), part, stage=0.95, tint=0.55)
            b.box(t(x), t(2.3), t(Z0 + 1.02), t(w), t(0.26), t(0.02), part, stage=0.95, tint=0.6)
        if b.detail:  # a yoke over the rail, reins hung in loops
            pts = [(t(1.55 + 0.15 * k), t(2.46), t(Z0 + 1.08 + 0.12 * math.sin(math.pi * k / 4))) for k in range(5)]
            b.tube_path(pts, t(0.035), "dark_wood", sides=6, stage=0.95)
            for x0r in (0.6, 2.9):
                loop = [(t(x0r + 0.05 * k), t(2.53), t(Z0 + 0.95 - 0.25 * math.sin(math.pi * k / 8))) for k in range(9)]
                b.tube_path(loop, t(0.008), "hide", sides=4, stage=0.95)
        _hay_heap(b, g, 1.1, 0.95)
        g.taken.append((1.1, 0.95, 0.62))
        b.box(t(2.3), t(0.6), t(Z0), t(1.1), t(0.45), t(0.38), "dark_wood", stage=0.95, tint=0.45)  # the trough
        b.box(t(2.35), t(0.65), t(Z0 + 0.3), t(1.0), t(0.35), t(0.04), "water", stage=0.96)
        g.taken.append((2.85, 0.82, 0.62))
        if b.detail:  # wisps of hay about the slabs: loose straws in little drifts
            for k in range(16):
                x, y = g.rng.uniform(0.3, 3.7), g.rng.uniform(0.4, 3.7)
                if any(math.hypot(x - a, y - c) < q for a, c, q in g.taken):
                    continue
                _straws(b, g, x, y, Z0 + 0.008, 7, 0.22, up=0.04, spread=2)
        for i in range(4):  # bales of hay before the rail, some on others, askew
            spot = g.put("front", 0.4)
            if spot is None:
                continue
            x, y = spot
            stack = 2 if g.rng.random() < 0.5 else 1
            b.prop("bale %d" % i, t(x - 0.28), t(y - 0.28), t(Z0), t(x + 0.28), t(y + 0.28), t(Z0 + 0.3 * stack))
            for k in range(stack):
                _hay_bale(b, g, x, y, Z0 + 0.3 * k + 0.003 * k, g.rng.uniform(-0.4, 0.4), g.rng.uniform(0.45, 0.75))
        for i in range(3):  # buckets of water, the last kicked over in its puddle
            spot = g.put(("west", "east", "front")[i], 0.2)
            if spot is None:
                continue
            x, y = spot
            q = 0.14
            b.prop("bucket %d" % i, t(x - q), t(y - q), t(Z0), t(x + q), t(y + q), t(Z0 + 0.33))
            if i < 2:
                _bucket(b, x, y, g.rng.uniform(0.4, 0.6))
            else:
                a = g.rng.uniform(0, 2 * math.pi)
                _bucket(b, x - math.cos(a) * 0.12, y - math.sin(a) * 0.12, 0.5, axis=(math.cos(a), math.sin(a), 0.0))
                pts = [(x + math.cos(a) * 0.3 + 0.2 * math.cos(2 * math.pi * k / 12) * (0.7 + 0.5 * g.rng.random()),
                        y + math.sin(a) * 0.3 + 0.15 * math.sin(2 * math.pi * k / 12) * (0.7 + 0.5 * g.rng.random()),
                        Z0 + 0.004) for k in range(12)]
                K.plate(b, pts, (0, 0, 1), 0.003, "water", stage=0.96, tint=0.4)
        for i in range(3):
            _sack(b, g, ("west", "east", "back")[i], rng, "barley %d" % i)
        spot = g.put((3.0, 1.0, 3.6, 1.44), 0.2)
        if spot:  # a cart's wheel leant at the back, near the east post
            x, y = spot
            b.prop("wheel", t(x - 0.14), t(y - 0.14), t(Z0), t(x + 0.14), t(y + 0.14), t(Z0 + 0.95))
            _wheel(b, x, y - 0.1, Z0 + 0.46, (0.15, 1.0, -0.25))


def _goods_chariot(b, rng, g):
    """A chariot vendor's stall (Atlantis, P:19): no counter; a chariot for sale on the square before the awning (the
    chariot works' and the ranch's, bo_ranch.chariot), its pole on a trestle; a spare wheel on a stand under the
    awning."""
    import bo_ranch as RA
    with D.goods(b, "chariot"), b.raised(t(Z0)):
        RA.chariot(b, 0.98, 2.62)
        b.prop("spare wheel", t(2.3), t(0.55), 0, t(3.25), t(1.25), t(1.05))
        for e in (-1, 1):
            b.box(t(2.75 + e * 0.38 - 0.04), t(0.86), 0, t(0.08), t(0.08), t(0.55), "wood", stage=0.6, tint=0.4)
        b.log((t(2.32), t(0.9), t(0.52)), (t(3.23), t(0.9), t(0.52)), t(0.03), sides=6, stage=0.62)
        RA.wheel(b, 2.75, 1.0, 0.52, 0.42, 1)
    g.taken += [(1.4, 2.62, 1.0), (2.4, 2.62, 0.5), (2.9, 2.62, 0.4), (2.75, 0.9, 0.5)]


GOODS_FN = {"food": _goods_food, "fleece": _goods_fleece, "olive_oil": _goods_oil, "wine": _goods_wine,
            "armor": _goods_armor, "horses": _goods_horses, "chariot": _goods_chariot}


# The banner over each stall (owner, 2026-11-29: "some flagging of what a stall trades"; the reference marks its
# stalls with banners, S-013; ours and our signs): a pole at the front west corner, a crossbar, a cloth of the
# good's colour hung from it, 0.85 x 0.95 m, its top 3.3 m up, over the awnings; on both its faces the good's sign, cut of our own:
# an ear of wheat, a sheep, an amphora, a bunch of grapes, a crested helmet, a horse's head.
def _circle(cx, cz, r, n=10):
    return [(cx + r * math.cos(2 * math.pi * k / n), cz + r * math.sin(2 * math.pi * k / n)) for k in range(n)]


def _smooth(pts, n=4, closed=True):
    """A Catmull-Rom curve through the points, n per span: a figure's outline drawn smooth."""
    out = []
    m = len(pts)
    spans = m if closed else m - 1
    for i in range(spans):
        p0 = pts[(i - 1) % m] if closed or i > 0 else pts[0]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if closed or i + 2 < m else pts[-1]
        for k in range(n):
            q = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * q + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * q * q
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * q ** 3) for j in range(2)))
    if not closed:
        out.append(pts[-1])
    return out


def _grow(poly, d):
    """The outline moved out by d (a dark edge round a figure, to read on the banner from afar)."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1.0 if area > 0 else -1.0
    out = []
    for i in range(n):
        (x0, y0), (x1, y1), (x2, y2) = poly[i - 1], poly[i], poly[(i + 1) % n]
        nx, ny = 0.0, 0.0
        for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)), ((x1, y1), (x2, y2))):
            L = math.hypot(bx - ax, by - ay) or 1.0
            nx += sgn * (by - ay) / L
            ny -= sgn * (bx - ax) / L
        L = math.hypot(nx, ny) or 1.0
        out.append((x1 + nx / L * d, y1 + ny / L * d))
    return out


def _ear_of_wheat(cx, cy, ang, length=0.2, width=0.085):
    """An ear of wheat's outline: a long almond pointed at the tip, round at the foot, along `ang` (rad from up)."""
    pts = []
    for k in range(24):
        a = 2 * math.pi * k / 24
        along, across = math.cos(a), math.sin(a)
        w = width / 2 * (1 - 0.35 * max(0.0, along))  # narrower to the tip
        u, v = across * w, along * length / 2 * (1.15 if along > 0 else 1.0)
        pts.append((cx + u * math.cos(ang) - v * math.sin(ang), cy + u * math.sin(ang) + v * math.cos(ang)))
    return pts


def _leaf(cx, cy, ang, length, width):
    """A narrow leaf's outline, pointed at both ends, along `ang` (rad from up), centred on (cx, cy)."""
    pts = []
    for k in range(16):
        a = 2 * math.pi * k / 16
        u, v = math.sin(a) * width / 2 * abs(math.sin(a)) ** 0.3, math.cos(a) * length / 2
        pts.append((cx + u * math.cos(ang) - v * math.sin(ang), cy + u * math.sin(ang) + v * math.cos(ang)))
    return pts


def _stroke(pts, w):
    """A line of width w along the points (a strap, an edge, a strand), as quads."""
    quads = []
    for (x0, y0), (x1, y1) in zip(pts, pts[1:]):
        L = math.hypot(x1 - x0, y1 - y0) or 1.0
        nx, ny = -(y1 - y0) / L * w / 2, (x1 - x0) / L * w / 2
        quads.append([(x0 - nx, y0 - ny), (x1 - nx, y1 - ny), (x1 + nx, y1 + ny), (x0 + nx, y0 + ny)])
    return quads


def _sign(good, far=False):
    """The sign's pieces: (part, outline) in the banner's plane, (u across, v up) from its middle, metres."""
    if good == "food":  # a sheaf of wheat (owner 2026-11-30: "flagę na żywności, żeby była bardziej widoczna z
        # daleka"): three big ears on stalks fanned out from a band, each shape edged dark against the pale banner;
        # the kernels' rows and the awns as fine detail
        pieces = []
        ears = [(-0.13, 0.11, 0.45), (0.0, 0.15, 0.0), (0.13, 0.11, -0.45)]
        for cx, cy, ang in ears:
            foot = (cx + math.sin(ang) * 0.1, cy - math.cos(ang) * 0.1)
            stalk = _smooth([(cx * 0.25, -0.26), (cx * 0.2, -0.12), foot], 3, closed=False)
            pieces += [("dark_cloth", q) for q in _stroke(stalk, 0.05)]
            pieces += [("wheat_cloth", q, 1) for q in _stroke(stalk, 0.026)]
        for cx, cy, ang in ears:
            ear = _ear_of_wheat(cx, cy, ang)
            pieces.append(("dark_cloth", _grow(ear, 0.014)))
            pieces.append(("wheat_cloth", ear, 1))
            for k in range(5):  # the kernels' rows: chevrons up the ear
                f = -0.07 + k * 0.032
                row = [(-0.03, f - 0.012), (0.0, f + 0.006), (0.03, f - 0.012)]
                pieces += [("dark_cloth", q, 2) for q in _stroke([(cx + u * math.cos(ang) - v * math.sin(ang),
                                                                   cy + u * math.sin(ang) + v * math.cos(ang))
                                                                  for u, v in row], 0.006)]
            for du in (-0.02, 0.0, 0.02):  # the awns
                tip0 = (cx + du * math.cos(ang) - 0.1 * math.sin(ang), cy + du * math.sin(ang) + 0.1 * math.cos(ang))
                tip1 = (tip0[0] - math.sin(ang + du * 4) * 0.07, tip0[1] + math.cos(ang + du * 4) * 0.07)
                pieces += [("dark_cloth", q, 2) for q in _stroke([tip0, tip1], 0.005)]
        band = [(-0.06, -0.15), (0.06, -0.15), (0.065, -0.11), (-0.065, -0.11)]  # the band round the sheaf
        pieces.append(("dark_cloth", band, 1.5))  # over the stalks
        return pieces
    if good == "fleece":  # a sheep side on, facing the road (owner 2026-11-30: "popraw owcę w tym stylu"): a
        # cloud of fleece, a dark face with an ear, four thin legs, a stub of a tail; curls on the fleece
        body = []
        for k in range(48):
            a = 2 * math.pi * k / 48
            bump = 0.014 * abs(math.sin(5.5 * a))  # the fleece's curly edge
            body.append((-0.03 + (0.165 + bump) * math.cos(a), 0.03 + (0.11 + bump) * math.sin(a)))
        head = _smooth([(0.1, 0.07), (0.15, 0.1), (0.2, 0.085), (0.245, 0.03), (0.25, 0.0), (0.225, -0.015),
                        (0.17, 0.0), (0.12, 0.02)], 3)
        pieces = []
        for u0 in (-0.13, -0.08, 0.04, 0.09):  # the legs, each a dark line with a hoof
            leg = [(u0, -0.04), (u0 + 0.003, -0.15), (u0 + 0.006, -0.235)]
            pieces += [("dark_cloth", q) for q in _stroke(leg, 0.03)]
        pieces.append(("dark_cloth", _grow(body, 0.014)))
        pieces.append(("linen", body, 1))
        pieces.append(("dark_cloth", head, 1.5))  # over the fleece
        pieces.append(("dark_cloth", _smooth([(0.115, 0.075), (0.09, 0.105), (0.07, 0.095), (0.105, 0.06)], 3), 1.5))  # ear
        pieces.append(("linen", _circle(0.175, 0.05, 0.012, 8), 2.5))  # the eye, on the face
        pieces.append(("dark_cloth", _circle(-0.2, 0.06, 0.02, 8), 1))  # the tail's stub
        for cx, cy in ((-0.1, 0.07), (-0.02, 0.09), (0.05, 0.06), (-0.12, -0.01), (-0.04, 0.0), (0.04, -0.02)):
            curl = [(cx - 0.02, cy), (cx - 0.01, cy + 0.015), (cx + 0.01, cy + 0.012), (cx + 0.015, cy - 0.005)]
            pieces += [("sky_cloth", q, 2) for q in _stroke(_smooth(curl, 2, closed=False), 0.006)]
        return pieces
    if good == "olive_oil":  # an amphora of oil and a sprig of olive (owner 2026-11-30: "w tej stylistyce oliwę"):
        # the jar's smooth body with two handles, black bands and a meander on its shoulder; the sprig's narrow
        # leaves and black olives at its side; each shape edged dark
        ox = -0.05
        prof = [(0.03, -0.25), (0.045, -0.22), (0.08, -0.14), (0.112, -0.04), (0.12, 0.03), (0.1, 0.09), (0.062, 0.125),
                (0.036, 0.15), (0.032, 0.2), (0.05, 0.214), (0.05, 0.236)]
        jar = _smooth([(ox + r, v) for r, v in prof[1:-2]], 2, closed=False)
        jar = [(ox + prof[0][0], prof[0][1])] + jar + [(ox + r, v) for r, v in prof[-2:]]
        jar = jar + [(2 * ox - x, v) for x, v in reversed(jar)]
        pieces = [("dark_cloth", _grow(jar, 0.014)), ("bronze_cloth", jar, 1)]
        for sd in (-1, 1):  # the handles, from the neck out and down to the shoulder
            h = _smooth([(ox + sd * 0.035, 0.19), (ox + sd * 0.085, 0.2), (ox + sd * 0.1, 0.15), (ox + sd * 0.09, 0.1)],
                        1 if far else 3, closed=False)
            pieces += [("dark_cloth", q) for q in _stroke(h, 0.034)]
            pieces += [("bronze_cloth", q, 1.5) for q in _stroke(h, 0.014)]
        for v in (0.065, 0.02):  # the bands round the shoulder
            w = math.sqrt(max(0.0, 0.118 ** 2 - (v - 0.03) ** 2 * 1.2)) - 0.012
            pieces += [("dark_cloth", q, 2) for q in _stroke([(ox - w, v), (ox + w, v)], 0.01)]
        meander = []
        for k in range(7):  # a running meander between them
            x0 = ox - 0.08 + k * 0.024
            meander += [(x0, 0.03), (x0, 0.055), (x0 + 0.014, 0.055), (x0 + 0.014, 0.038), (x0 + 0.024, 0.038)]
        pieces += [("dark_cloth", q, 2) for q in _stroke(meander, 0.005)]
        branch = _smooth([(0.2, -0.2), (0.17, -0.08), (0.15, 0.04), (0.13, 0.16), (0.1, 0.24)], 1 if far else 3,
                         closed=False)
        pieces += [("dark_cloth", q, 1) for q in _stroke(branch, 0.014)]
        for k, (f, sd) in enumerate(((0.15, 1), (0.3, -1), (0.45, 1), (0.6, -1), (0.75, 1), (0.9, -1))):
            px, py = branch[int(f * (len(branch) - 1))]
            ang = sd * 0.9 + 0.15
            leaf = _leaf(px - math.sin(ang) * 0.05, py + math.cos(ang) * 0.05, ang, 0.1, 0.032)
            pieces += ([] if far else [("dark_cloth", _grow(leaf, 0.009))]) + [("leaf_cloth", leaf, 1)]
        for cx, cy in ((0.19, -0.05), (0.205, -0.085), (0.12, 0.09)):  # the olives
            olive = _circle(cx, cy, 0.022, 10)
            pieces += [("dark_cloth", _grow(olive, 0.006), 1.2), ("black_cloth", olive, 1.5)]  # over the leaves
        return pieces
    if good == "wine":  # a bunch of grapes under a vine leaf (owner 2026-11-30: "w tej stylistyce winogrona"): the
        # berries heaped in a hanging bunch on its stalk, the leaf's five lobes with its veins, a curling tendril;
        # each shape edged dark
        pieces = []
        stalk = _smooth([(0.0, 0.2), (0.01, 0.15), (0.0, 0.1)], 3, closed=False)
        pieces += [("dark_cloth", q) for q in _stroke(stalk, 0.03)]
        leaf = []
        for k in range(60):  # five lobes, a notch where the stalk joins
            a = 2 * math.pi * k / 60
            r = 0.1 * (0.72 + 0.28 * abs(math.cos(2.5 * a))) * (0.75 if abs(math.sin(a / 2)) < 0.12 else 1.0)
            leaf.append((-0.09 + r * math.sin(a), 0.16 + r * math.cos(a) * 0.85))
        pieces += [("dark_cloth", _grow(leaf, 0.012)), ("leaf_cloth", leaf, 1)]
        for a in (-1.2, -0.6, 0.0, 0.6, 1.2):  # its veins from the stalk's notch
            pieces += [("dark_cloth", q, 2) for q in _stroke([(-0.09, 0.075), (-0.09 + 0.08 * math.sin(a + 3.14),
                                                                                0.16 - 0.07 * math.cos(a + 3.14))], 0.006)]
        tendril = [(0.03 + 0.04 * math.cos(q) * (1 - q / 14), 0.2 + 0.04 * math.sin(q) * (1 - q / 14) + q * 0.004)
                   for q in [i * 0.5 for i in range(14)]]
        pieces += [("dark_cloth", q, 2) for q in _stroke(tendril, 0.007)]
        berries = []
        for row, n in enumerate((5, 5, 4, 4, 3, 2, 1)):  # the bunch, broad under the stalk, to a point
            for k in range(n):
                berries.append(((k - (n - 1) / 2) * 0.058 + (0.012 if row % 2 else 0.0), 0.08 - row * 0.05))
        for cx, cy in berries:
            pieces.append(("dark_cloth", _circle(cx, cy, 0.036, 12), 1.2))  # the bunch over the leaf
        for cx, cy in berries:
            pieces.append(("linen", _circle(cx, cy, 0.026, 12), 1.5))
        return pieces
    if good == "armor":  # a Corinthian helmet side on, facing right (owner 2026-11-30: "popracuj nad hełmem")
        # One sheet of bronze: the crown, the brow, the long nose guard; the mouth's gap behind it, the cheek piece
        # coming to a point at the chin, the notch under the ear, the neck guard flaring out at the back.
        body = _smooth([(-0.17, -0.225), (-0.14, -0.15), (-0.145, -0.04), (-0.125, 0.05), (-0.07, 0.115), (0.0, 0.135),
                        (0.07, 0.12), (0.115, 0.075), (0.136, 0.025)], 3, closed=False)[:-1]
        body += [(0.136, 0.025), (0.142, -0.04), (0.15, -0.125), (0.13, -0.135), (0.122, -0.04), (0.098, -0.035)]
        body += _smooth([(0.098, -0.035), (0.104, -0.1), (0.1, -0.17), (0.072, -0.23)], 3, closed=False)[:-1]
        body += [(0.072, -0.23), (0.03, -0.22), (0.006, -0.17), (-0.022, -0.14), (-0.05, -0.175), (-0.1, -0.21)]
        pieces = [("bronze_cloth", body)]
        # the eyes' slot, dark inside, running forward to the gap down the front (the opening's T)
        pieces.append(("dark_cloth", _smooth([(0.02, -0.005), (0.07, 0.018), (0.122, 0.006), (0.124, -0.03),
                                              (0.07, -0.032)], 3), 2))
        for line in ([(-0.12, 0.04), (-0.02, 0.058), (0.06, 0.05), (0.132, 0.034)],):  # the brow ridge
            pieces += [("dark_cloth", q, 2) for q in _stroke(_smooth(line, 3, closed=False), 0.009)]
        # The crest of horsehair on its holder along the crown, high over it, its tail falling to the nape.
        crest = _smooth([(0.095, 0.125), (0.03, 0.145), (-0.05, 0.14), (-0.11, 0.1), (-0.155, 0.03), (-0.175, -0.04),
                         (-0.225, -0.07), (-0.24, 0.03), (-0.215, 0.13), (-0.145, 0.225), (-0.04, 0.27), (0.055, 0.258),
                         (0.115, 0.215), (0.13, 0.16)], 3)
        pieces.append(("linen", crest))
        pieces += [("dark_cloth", q, 2) for q in _stroke(_smooth([(0.09, 0.122), (0.03, 0.142), (-0.05, 0.137),
                                                                  (-0.11, 0.097), (-0.152, 0.03)], 3, closed=False), 0.012)]
        for f in (0.25, 0.5, 0.75):  # strands of the horsehair along the crest
            strand = [(0.09 - 0.02 * f, 0.13 + 0.09 * f), (0.0, 0.15 + 0.1 * f), (-0.1, 0.12 + 0.1 * f),
                      (-0.165 - 0.04 * f, 0.03 + 0.06 * f), (-0.19 - 0.03 * f, -0.04 + 0.04 * f)]
            pieces += [("dark_cloth", q, 2) for q in _stroke(_smooth(strand, 3, closed=False), 0.005)]
        return pieces
    if good == "chariot":  # a chariot's wheel: a gold felloe edged dark, eight spokes, the nave
        pieces = []
        ring = [(0.2 * math.cos(2 * math.pi * k / 40), 0.2 * math.sin(2 * math.pi * k / 40)) for k in range(41)]
        pieces += [("dark_cloth", q) for q in _stroke(ring, 0.07)]
        pieces += [("saffron_cloth", q, 1) for q in _stroke(ring, 0.04)]
        for k in range(8):
            a = 2 * math.pi * k / 8
            spoke = [(0.05 * math.cos(a), 0.05 * math.sin(a)), (0.18 * math.cos(a), 0.18 * math.sin(a))]
            pieces += [("dark_cloth", q) for q in _stroke(spoke, 0.035)]
            pieces += [("saffron_cloth", q, 1) for q in _stroke(spoke, 0.018)]
        nave = [(0.06 * math.cos(2 * math.pi * k / 16), 0.06 * math.sin(2 * math.pi * k / 16)) for k in range(16)]
        pieces += [("dark_cloth", nave), ("saffron_cloth", [(x * 0.6, y * 0.6) for x, y in nave], 1)]
        return pieces
    # A horse's head and neck side on, facing the road (owner 2026-11-30: "popraw jeszcze konia"): an arched neck,
    # the poll between the ears, the forehead and the long straight face, the muzzle rounded at the nose, the lips,
    # the chin, the round jaw and the throat; the mane down the neck's crest, a forelock; an eye, a nostril; a bridle.
    head = _smooth([(-0.205, -0.27), (-0.198, -0.13), (-0.16, -0.01), (-0.1, 0.085), (-0.035, 0.148), (0.012, 0.165),
                    (0.052, 0.15), (0.1, 0.108), (0.158, 0.05), (0.205, 0.0), (0.234, -0.038), (0.236, -0.066),
                    (0.217, -0.088), (0.186, -0.096), (0.135, -0.074), (0.078, -0.07), (0.034, -0.085), (0.0, -0.125),
                    (-0.028, -0.2), (-0.04, -0.27), (-0.12, -0.272)], 3)
    pieces = [("linen", head)]
    pieces.append(("linen", _smooth([(0.0, 0.148), (0.026, 0.205), (0.04, 0.262), (0.05, 0.2), (0.046, 0.15)], 3)))
    pieces.append(("linen", _smooth([(-0.034, 0.14), (-0.022, 0.19), (-0.012, 0.24), (0.0, 0.19), (0.004, 0.15)], 3)))
    mane = []  # tufts along the crest of the neck, ragged
    crestline = [(-0.2, -0.16), (-0.18, -0.06), (-0.14, 0.02), (-0.09, 0.085), (-0.035, 0.138)]
    for (x0, y0), (x1, y1) in zip(crestline, crestline[1:]):
        L = math.hypot(x1 - x0, y1 - y0)
        nx, ny = -(y1 - y0) / L, (x1 - x0) / L  # out of the neck, up and back
        mane.append(("dark_cloth", [(x0 - nx * 0.012, y0 - ny * 0.012), (x1 - nx * 0.012, y1 - ny * 0.012),
                                    (x1 + nx * 0.03, y1 + ny * 0.03), ((x0 + x1) / 2 + nx * 0.045, (y0 + y1) / 2 + ny * 0.045),
                                    (x0 + nx * 0.028, y0 + ny * 0.028)], 2))
    pieces += mane
    pieces.append(("dark_cloth", _smooth([(-0.02, 0.15), (0.02, 0.165), (0.05, 0.13), (0.06, 0.09), (0.035, 0.12)], 3), 2))  # forelock
    pieces.append(("dark_cloth", _smooth([(0.07, 0.07), (0.09, 0.08), (0.104, 0.068), (0.086, 0.06)], 3), 2))  # the eye
    pieces.append(("dark_cloth", _smooth([(0.207, -0.035), (0.222, -0.028), (0.225, -0.045), (0.212, -0.048)], 3), 2))  # nostril
    for line, w in (([(0.17, -0.068), (0.2, -0.07), (0.232, -0.064)], 0.006),  # the lips' line
                    ([(0.034, 0.14), (0.05, 0.06), (0.075, -0.005), (0.165, -0.035)], 0.012),  # the cheek strap
                    ([(0.165, -0.0), (0.172, -0.035), (0.185, -0.085)], 0.014),  # the noseband
                    ([(0.04, 0.12), (0.02, 0.03), (0.01, -0.06), (0.03, -0.085)], 0.009),  # the throat latch
                    ([(0.065, -0.068), (0.1, -0.03), (0.11, 0.01)], 0.005)):  # the jaw's round edge
        pieces += [("dark_cloth", q, 2) for q in _stroke(_smooth(line, 3, closed=False), w)]
    return pieces


@makes("cloth", "hide")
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
        for part, outline, *layer in _sign(good, far=not b.detail):
            A.made_of(b, part, "_banner's sign", ("cloth",))  # cut cloth sewn on the banner
            if not b.detail:  # the far view: the figure's outline, every third point, without its details
                if layer and layer[0] >= 2:  # the fine detail (2) goes; the edge (0) and the fills (1, 1.5) stay
                    continue
                outline = outline[::3] if len(outline) > 40 else outline[::2] if len(outline) > 8 else outline
            off = 0.02 + 0.006 * (layer[0] if layer else 0)  # off the cloth (whose swell, Builder._wonk, differs from
            # the figure's a little); a detail (an eye, a mane) sewn over the figure
            pts = []
            for u, v in outline:  # a figure's outline, its curve's repeated points out
                q = (t(cu + side * u * 1.35), t(y + side * off), t(cv + v * 1.35))
                if not pts or abs(q[0] - pts[-1][0]) + abs(q[2] - pts[-1][2]) > 1e-6:
                    pts.append(q)
            if abs(pts[0][0] - pts[-1][0]) + abs(pts[0][2] - pts[-1][2]) < 1e-6:
                pts.pop()
            # Cut into triangles by Blender's polygon fill (hollowed outlines too; plates per triangle showed their
            # edges), each one face turned out of the banner's side, its normal kept as built.
            from mathutils import Vector
            from mathutils.geometry import tessellate_polygon
            # Each triangle cut to edges under 10 cm so that it bends as the model's swell does, both windings, the
            # other a hair nearer the cloth.
            tris = [[pts[k] for k in tri] for tri in tessellate_polygon([[Vector(q) for q in pts]])]
            fine = []
            while tris:
                a_, b_, c_ = tris.pop()
                if not b.detail or max(math.dist(a_, b_), math.dist(b_, c_), math.dist(c_, a_)) < t(0.1):
                    fine.append((a_, b_, c_))
                    continue
                ab, bc, ca = [tuple((p_[i] + q_[i]) / 2 for i in range(3)) for p_, q_ in ((a_, b_), (b_, c_), (c_, a_))]
                tris += [[a_, ab, ca], [ab, b_, bc], [ca, bc, c_], [ab, bc, ca]]
            for a_, b_, c_ in fine:
                b.two_sided.update(b.poly([a_, b_, c_], part, stage=0.63, tint=0.5))
                nb = [(q[0], q[1] - side * t(0.0005), q[2]) for q in (c_, b_, a_)]
                b.two_sided.update(b.poly(nb, part, stage=0.63, tint=0.5))


@makes("cloth")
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
        with b.making("plant"):
            b.tube_path(pts, t(0.035), "leaves", sides=6, stage=0.95, tint=0.5)
        for k in range(4):
            x = 0.3 + 3.4 * k / 3
            for s, part in ((-1, "scarlet_cloth"), (1, "saffron_cloth")):
                b.box(t(x + s * 0.03 - 0.01), t(1.67), t(Z0 + 1.55), t(0.02), t(0.01), t(0.4), part, stage=0.95)


def stall(b, rng, stall_type, story):
    good = STALLS[stall_type]
    b.solid("square", 0, 0, 0, t(4.0), t(4.0), t(Z0), block="square")  # the agora's slabs it stands on
    _awning(b, good, rng)
    if good not in ("horses", "chariot"):
        _counter(b, good, rng)
    # The piles keep clear of the posts, the banner's pole (and its cloth's line above the front), the story's things.
    blocked = POSTS + [(BANNER[0] + d, BANNER[1], 0.12) for d in (0.0, 0.3, 0.6, 0.9)]
    if story == "family":
        blocked += [(3.75, 3.55, 0.16), (2.05, 1.72, 0.22)]
    GOODS_FN[good](b, rng, _Ground(b, blocked))
    _banner(b, good)
    _story(b, good, story, rng)
