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
from afar with rugs hung at the back and a pennant on a pole, "festive" garlands and ribbons along the awning.
In metres; every piece whole (R-019)."""
import math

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
    """A low board on the ground under the baskets before the counter."""
    b.box(t(x0), t(y0), t(Z0), t(x1 - x0), t(y1 - y0), t(0.07), "dark_wood", stage=0.5, tint=0.45)


def _goods_food(b, rng):
    import bo_food as F
    x0, y0, x1, y1 = COUNTER
    on_top = ["wheat", "carrots", "onions", "cheese", "fish"]
    w = (x1 - x0 - 0.1) / len(on_top)
    for i, food in enumerate(on_top):  # trays on the counter, a food each
        with D.goods(b, food):
            F.strip(b, food, x0 + 0.05 + i * w, y0 + 0.05, TOP, w, y1 - y0 - 0.1, rng)
    fx0, fy0, fx1, fy1 = FRONT
    _ground_base(b, fx0, fy0, fx1, fy1)
    rest = ["urchins", "pork", "meat", "oranges"]
    w = (fx1 - fx0) / len(rest)
    for i, food in enumerate(rest):  # and on a board before it
        with D.goods(b, food):
            F.strip(b, food, fx0 + i * w, fy0, Z0 + 0.07, w, fy1 - fy0, rng)


def _goods_fleece(b, rng):
    x0, y0, x1, y1 = COUNTER
    with D.goods(b, "fleece"):
        for i in range(5):  # fleeces folded on the counter, in their natural shades
            b.cbox(t(x0 + 0.12 + i * 0.58), t(y0 + 0.08), t(TOP), t(0.5), t(y1 - y0 - 0.16), t(0.1), t(0.03), "linen",
                   stage=0.95, tint=rng.uniform(0.55, 0.9))
        for i, x in enumerate((0.85, 1.7, 2.55)):  # bales on the ground before it
            D.wool_bale(b, x, 3.15, scale=0.75, rng=rng, z=Z0, name="bale %d" % i)
        for x, y in ((1.0, 1.2), (1.8, 1.0), (2.7, 1.3)):  # stock under the awning
            D.wool_bale(b, x, y, scale=0.8, rng=rng, z=Z0, name="stock %d" % int(x * 10))


def _goods_oil(b, rng):
    from bo_goods import _amphora
    x0, y0, x1, y1 = COUNTER
    with D.goods(b, "olive_oil"):
        for i in range(9):  # small oil flasks in a row on the counter
            cx = x0 + 0.2 + i * 0.33
            prof = [(0.03, 0), (0.06, 0.05), (0.065, 0.12), (0.03, 0.17), (0.018, 0.2), (0.028, 0.22)]
            b.lathe(t(cx), t((y0 + y1) / 2), t(TOP), [(t(r), t(h)) for r, h in prof], "roof_tile",
                    sides=10 if b.detail else 6, stage=0.95, tint=rng.uniform(0.35, 0.65), top="oil")
        _ground_base(b, *FRONT)  # a rack of boards before the counter, the amphorae's toes set in it
        for i, x in enumerate((0.9, 1.6, 2.3, 3.0)):
            _amphora(b, x, 3.15, Z0 + 0.04, 0.55, "oil", None, rng)
        for x, y in ((1.0, 1.1), (2.0, 1.0), (3.0, 1.2)):
            D.pithos(b, x, y, scale=0.7, rng=rng, z=Z0, name="pithos %d" % int(x * 10))


def _goods_wine(b, rng):
    from bo_goods import _amphora
    x0, y0, x1, y1 = COUNTER
    with D.goods(b, "wine"):
        for i in range(4):  # mixing bowls of wine on the counter, cups by them
            cx = x0 + 0.4 + i * 0.75
            b.lathe(t(cx), t((y0 + y1) / 2), t(TOP), [(t(0.05), 0), (t(0.06), t(0.03)), (t(0.16), t(0.16)),
                                                     (t(0.17), t(0.2))], "roof_tile", sides=12 if b.detail else 6,
                    stage=0.95, tint=0.45, top="wine")
            if b.detail:
                for s in (-1, 1):
                    b.lathe(t(cx + s * 0.25), t((y0 + y1) / 2), t(TOP), [(t(0.025), 0), (t(0.06), t(0.04)),
                                                                        (t(0.065), t(0.05))], "black_marble",
                            sides=8, stage=0.95, tint=0.3, top="wine")
        _ground_base(b, *FRONT)  # a rack of boards before the counter, the amphorae's toes set in it
        for i, x in enumerate((0.9, 1.6, 2.3, 3.0)):
            _amphora(b, x, 3.15, Z0 + 0.04, 0.55, "wine", "wine", rng)
        for x, y in ((1.0, 1.1), (2.0, 1.0), (3.0, 1.2)):
            D.amphora(b, x, y, scale=0.8, rng=rng, z=Z0, name="stock %d" % int(x * 10))


def _goods_armor(b, rng):
    x0, y0, x1, y1 = COUNTER
    with D.goods(b, "armor"):
        for i in range(5):  # helmets with their crests on the counter
            cx = x0 + 0.3 + i * 0.6
            cy = (y0 + y1) / 2
            b.lathe(t(cx), t(cy), t(TOP), [(t(0.11), 0), (t(0.12), t(0.08)), (t(0.08), t(0.16)), (t(0.01), t(0.2))],
                    "bronze", sides=12 if b.detail else 6, stage=0.95, tint=0.45)
            if b.detail:
                b.box(t(cx - 0.015), t(cy - 0.1), t(TOP + 0.18), t(0.03), t(0.2), t(0.07), "cloth", stage=0.95)
        for i, x in enumerate((0.9, 2.0, 3.1)):  # round shields leaning against the counter, facing the road
            K.revolve(b, (x, 2.67, Z0 + 0.36), (0.0, 1.0, 0.28), [(0.33, 0.0), (0.33, 0.02), (0.22, 0.06), (0.0, 0.08)],
                      "bronze", sides=18 if b.detail else 8, stage=0.95, tint=rng.uniform(0.4, 0.6))
            b.box(t(x - 0.05), t(2.55), t(Z0), t(0.1), t(0.25), t(0.04), "dark_wood", stage=0.95)  # its foot block
        # A rack of spears at the stall's east end, under the awning.
        b.box(t(3.45), t(0.45), t(Z0), t(0.1), t(1.0), t(0.08), "dark_wood", stage=0.95)
        for k in range(5 if b.detail else 3):
            y = 0.55 + k * 0.2
            b.tube_path([(t(3.5), t(y), t(Z0 + 0.05)), (t(3.5), t(y), t(Z0 + 1.75))], t(0.015), "wood", sides=5,
                        stage=0.95)
            b.lathe(t(3.5), t(y), t(Z0 + 1.75), [(t(0.025), 0), (t(0.0), t(0.12))], "iron", sides=6, stage=0.95)


def _goods_horses(b, rng):
    """A horse trainer's stall: no counter; a hitching rail along the front with saddle cloths over it, a heap of
    hay, a water trough, bridles hung on the posts."""
    b.solid("rail", t(0.5), t(2.4), t(Z0), t(3.5), t(2.52), t(Z0 + 1.0), block="rail")
    for x in (0.55, 2.0, 3.45):
        b.box(t(x - 0.05), t(2.41), t(Z0), t(0.1), t(0.1), t(1.0), "wood", stage=0.4, tint=0.45)
    b.box(t(0.5), t(2.4), t(Z0 + 0.92), t(3.0), t(0.12), t(0.1), "wood", stage=0.45, tint=0.5)
    with D.goods(b, "horses"):
        for i, (x, part) in enumerate(((0.85, "cloth"), (1.5, "sky_cloth"), (2.5, "saffron_cloth"))):
            b.box(t(x), t(2.3), t(Z0 + 0.62), t(0.5), t(0.04), t(0.42), part, stage=0.95, tint=0.55)  # its back fall
            b.box(t(x), t(2.52), t(Z0 + 0.62), t(0.5), t(0.04), t(0.42), part, stage=0.95, tint=0.55)  # its front
            b.box(t(x), t(2.3), t(Z0 + 1.02), t(0.5), t(0.26), t(0.02), part, stage=0.95, tint=0.6)  # over the rail
        K.blob(b, (1.1, 0.95, Z0 + 0.18), (1, 0, 0), (0, 0, 1), (0, 1, 0),  # its foot in the slabs, not below the ground
               lambda a, e, f: 1.0 / math.sqrt((a / 0.55) ** 2 + (e / 0.3) ** 2 + (f / 0.5) ** 2), "thatch",
               rings=8 if b.detail else 4, segs=12 if b.detail else 6, tint=0.6)  # the hay
        b.box(t(2.3), t(0.6), t(Z0), t(1.1), t(0.45), t(0.38), "dark_wood", stage=0.95, tint=0.45)  # the trough
        b.box(t(2.35), t(0.65), t(Z0 + 0.3), t(1.0), t(0.35), t(0.04), "water", stage=0.96)
        if b.detail:
            for x in (0.55, 3.45):  # a bridle on each end post: a loop of leather
                ring = [(t(x + 0.07 * math.cos(2 * math.pi * k / 12)), t(2.52), t(Z0 + 0.7 + 0.12 * math.sin(2 * math.pi * k / 12)))
                        for k in range(13)]
                b.tube_path(ring, t(0.01), "hide", sides=4, stage=0.95, caps=False)


GOODS_FN = {"food": _goods_food, "fleece": _goods_fleece, "olive_oil": _goods_oil, "wine": _goods_wine,
            "armor": _goods_armor, "horses": _goods_horses}


@D.finishing
def _story(b, good, story, rng):
    colour = STRIPES[good]
    if story == "family":  # a pot of herbs at the counter's end, a stool behind it
        D.potted_plant(b, 3.75, 3.55, scale=0.5, rng=rng, z=Z0, name="pot")
        b.prop("stool", t(1.85), t(1.52), t(Z0), t(2.25), t(1.92), t(Z0 + 0.45))
        b.lathe(t(2.05), t(1.72), t(Z0), [(t(0.15), 0), (t(0.12), t(0.4)), (t(0.17), t(0.42)), (t(0.17), t(0.45))],
                "wood", sides=10 if b.detail else 6, stage=0.95, tint=0.5)
    elif story == "foreign":  # rugs hung at the back from the awning's frame; a pennant on a pole at the front
        for i, part in enumerate(("cloth", "purple_cloth", "sky_cloth")):
            x = 0.55 + i * 1.0
            top = Z0 + 2.25 - 0.06  # hung under the back beam
            b.prop("rug %d" % i, t(x), t(0.28), t(Z0 + 0.3), t(x + 0.9), t(0.32), t(top))
            b.box(t(x), t(0.28), t(Z0 + 0.3), t(0.9), t(0.04), t(top - Z0 - 0.3), part, stage=0.95, tint=0.5)
            if b.detail:  # its border, woven in
                for z in (Z0 + 0.4, Z0 + 2.0):
                    b.box(t(x + 0.05), t(0.32), t(z), t(0.8), t(0.01), t(0.06), "saffron_cloth", stage=0.95)
        b.prop("pole", t(0.08), t(3.6), t(Z0), t(0.4), t(3.7), t(Z0 + 2.9))
        b.tube_path([(t(0.12), t(3.65), t(Z0)), (t(0.12), t(3.65), t(Z0 + 2.9))], t(0.025), "wood", sides=6, stage=0.95)
        K.plate(b, [(0.14, 3.65, Z0 + 2.85), (0.4, 3.65, Z0 + 2.7), (0.14, 3.65, Z0 + 2.55)], (0, 1, 0), 0.006, colour,
                stage=0.95, tint=0.6)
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
    GOODS_FN[good](b, rng)
    _story(b, good, story, rng)
