"""Goods as they lie in a storehouse's bays (docs/STYL-BUDOWLI.md ch. 14: every kind of good visible from above, how
full at a glance). A bay holds one good, up to 4 loads (doc 19: 8 slots x 4 loads), each load a quarter of the bay,
in the good's own shape and colour, a bed of its colour under it so the quarter reads from afar; a sculpture takes
the whole bay, one to a bay (doc 19). The goods' order is the game's (data/goods.json, those a storehouse keeps;
boot.gd fills the bays in it). In metres, from the quarter's north-west corner; every piece whole (R-019).
"""
import math

import bo_asset as A  # noqa: E402
from bo_detail import t

# The storehouse's goods in data/goods.json's order (wheat only for the horses, Z:68).
GOODS = ["wheat", "olives", "grapes", "fleece", "olive_oil", "wine", "marble", "wood", "bronze", "sculpture", "armor",
         "orichalc", "black_marble"]
# The goods' codes in a slot prop (Builder.store) and the shader: boot.gd STORE_GOODS, the granary's foods first.
STORE_GOODS = ["wheat", "carrots", "onions", "cheese", "fish", "urchins", "pork", "meat", "oranges", "olives", "grapes",
               "fleece", "olive_oil", "wine", "marble", "wood", "bronze", "sculpture", "armor", "orichalc", "black_marble"]


def code(good):
    return STORE_GOODS.index(good)


BED = {"wheat": "grain", "olives": "olive", "grapes": "grape", "fleece": "stone", "olive_oil": "oil", "wine": "wine",
       "marble": "marble", "wood": "end_grain", "bronze": "bronze", "sculpture": "marble", "armor": "iron",
       "orichalc": "orichalc", "black_marble": "black_marble"}


def _bed(b, good, x, y, z, w, d):
    b.box(t(x + 0.02), t(y + 0.02), t(z), t(w - 0.04), t(d - 0.04), t(0.03), BED[good], stage=0.99, tint=0.45)


def _basket(b, cx, cy, z, r, h, fruit, rng):
    """A wicker basket heaped with fruit: its body, a rim, a mound of the fruit over it."""
    b.lathe(t(cx), t(cy), t(z), [(t(r * 0.75), 0), (t(r * 0.95), t(h * 0.5)), (t(r), t(h))], "wood", sides=10 if b.detail else 6,
            stage=0.99, tint=0.65, top="dark_wood")
    b.lathe(t(cx), t(cy), t(z + h - 0.01), [(t(r * 0.95), 0), (t(r * 0.7), t(0.05)), (t(r * 0.2), t(0.08))], fruit,
            sides=10 if b.detail else 6, stage=0.99, tint=rng.uniform(0.35, 0.7),
            shape=(lambda a: 1.0 + 0.08 * abs(math.sin(7 * a))) if b.detail else None)


def _amphora(b, cx, cy, z, h, top, band, rng):
    """A transport amphora, its pointed foot set in the bed (they stood in sand or in a rack)."""
    r = h * 0.22
    prof = [(0.04, 0.0), (0.12, 0.08), (0.7, 0.3), (1.0, 0.55), (0.85, 0.72), (0.32, 0.84), (0.3, 0.96), (0.38, 1.0)]
    if not b.detail:
        prof = prof[::2] + [prof[-1]]
    b.lathe(t(cx), t(cy), t(z), [(t(r * a), t(h * c)) for a, c in prof], "roof_tile", sides=10 if b.detail else 6,
            stage=0.99, tint=rng.uniform(0.35, 0.65), top=top)
    if band:
        A.paint_only(b, band, "_amphora's band", clay=True)  # paint or a slip of clay (B-036)
    if b.detail and band:  # a painted band round the shoulder: the wine's mark
        b.lathe(t(cx), t(cy), t(z + h * 0.66), [(t(r * 0.93), 0), (t(r * 0.9), t(h * 0.05))], band, sides=10, stage=0.99,
                tint=0.4)


def cell(b, good, x, y, z, w, d, rng):
    """One load of `good` over the quarter (x, y, w, d) of a bay floor at z."""
    _bed(b, good, x, y, z, w, d)
    z += 0.03
    cx, cy = x + w / 2, y + d / 2
    if good == "wheat":  # sacks of wheat for the horses, their necks tied
        for dx, dy in ((-0.18, -0.16), (0.18, -0.12), (0.0, 0.18)):
            r, h = 0.15, 0.42
            b.lathe(t(cx + dx), t(cy + dy), t(z), [(t(r * 0.55), 0), (t(r), t(h * 0.18)), (t(r * 0.95), t(h * 0.55)),
                                                   (t(r * 0.4), t(h * 0.85)), (t(r * 0.35), t(h * 0.92)), (t(r * 0.2), t(h))],
                    "linen", sides=10 if b.detail else 6, stage=0.99, tint=rng.uniform(0.4, 0.7), smooth=1)
        return
    if good in ("olives", "grapes"):
        fruit = "olive" if good == "olives" else "grape"
        for dx, dy in ((-0.17, -0.14), (0.17, -0.12), (0.0, 0.18)):
            _basket(b, cx + dx, cy + dy, z, 0.16, 0.16, fruit, rng)
        return
    if good == "fleece":  # bales of fleece, lumpy, stacked two high
        for dx, dy, dz in ((-0.18, 0.0, 0.0), (0.18, 0.0, 0.0), (0.0, 0.0, 0.29)):
            r, h = 0.17, 0.3
            ph = rng.uniform(0, 6.28)
            b.lathe(t(cx + dx), t(cy + dy), t(z + dz), [(t(r * 0.7), 0), (t(r), t(h * 0.3)), (t(r * 0.95), t(h * 0.75)),
                                                        (t(r * 0.5), t(h))], "wool", sides=10 if b.detail else 6,
                    stage=0.99, tint=0.85, smooth=1,
                    shape=(lambda a, ph=ph: 1.0 + 0.07 * math.sin(7 * a + ph)) if b.detail else None)
        return
    if good in ("olive_oil", "wine"):  # amphorae standing in the bed, three by three in the corners and the middle
        top, band = ("oil", None) if good == "olive_oil" else ("wine", "purple_clay")
        for dx, dy in ((-0.19, -0.19), (0.19, -0.19), (-0.19, 0.19), (0.19, 0.19)):
            _amphora(b, cx + dx, cy + dy, z, 0.5, top, band, rng)
        return
    if good in ("marble", "black_marble", "orichalc", "bronze"):
        if good in ("marble", "black_marble"):  # dressed blocks, two below one above
            part = "marble" if good == "marble" else "black_marble"
            for dx, dy, dz in ((-0.18, 0.0, 0.0), (0.18, 0.0, 0.0), (0.0, 0.0, 0.3)):
                b.cbox(t(cx + dx - 0.17), t(cy - 0.3), t(z + dz), t(0.34), t(0.6), t(0.29), t(0.015), part, stage=0.99,
                       tint=rng.uniform(0.4, 0.7))
            return
        # Ingots, the oxhide shape (a slab with its corners drawn out), stacked crosswise in three layers.
        part = "bronze" if good == "bronze" else "orichalc"
        for layer in range(3):
            along_x = layer % 2 == 0
            for k in (-1, 1):
                ox, oy = (0.0, k * 0.13) if along_x else (k * 0.13, 0.0)
                sx, sy = (0.5, 0.22) if along_x else (0.22, 0.5)
                b.cbox(t(cx + ox - sx / 2), t(cy + oy - sy / 2), t(z + layer * 0.05), t(sx), t(sy), t(0.045), t(0.012),
                       part, stage=0.99, tint=rng.uniform(0.35, 0.7))
        return
    if good == "wood":  # logs stacked in a triangle, each on the two under it
        r = 0.08
        rows = ((-0.16, 0.0, 0.16), (-0.08, 0.08), (0.0,))
        for level, xs in enumerate(rows):
            for ox in xs:
                zz = z + r + level * r * 1.7
                b.log((t(cx + ox), t(y + 0.06), t(zz)), (t(cx + ox), t(y + d - 0.06), t(zz)), t(r),
                      sides=10 if b.detail else 6, stage=0.99, tint=rng.uniform(0.35, 0.65))
        return
    if good == "armor":  # bronze helmets and round shields on a low rack of boards
        b.box(t(x + 0.08), t(y + 0.08), t(z), t(w - 0.16), t(d - 0.16), t(0.06), "wood", stage=0.99, tint=0.55)
        for dx, dy in ((-0.17, -0.15), (0.17, 0.17)):  # shields lying face up
            b.lathe(t(cx + dx), t(cy + dy), t(z + 0.06), [(t(0.17), 0), (t(0.18), t(0.02)), (t(0.12), t(0.05)),
                                                          (t(0.03), t(0.06))], "bronze", sides=14 if b.detail else 6,
                    stage=0.99, tint=0.6)
        for dx, dy in ((0.17, -0.17), (-0.17, 0.17)):  # helmets: a dome, a crest of horsehair
            b.lathe(t(cx + dx), t(cy + dy), t(z + 0.06), [(t(0.11), 0), (t(0.12), t(0.08)), (t(0.08), t(0.16)),
                                                          (t(0.01), t(0.2))], "bronze", sides=12 if b.detail else 6,
                    stage=0.99, tint=0.4)
            if b.detail:
                b.box(t(cx + dx - 0.015), t(cy + dy - 0.1), t(z + 0.24), t(0.03), t(0.2), t(0.06), "cloth", stage=0.99)
        return
    raise ValueError(good)


def sculpture(b, cx, cy, z, rng):
    """A sculpture waiting in its bay, the whole bay to itself (doc 19): a marble figure in a long robe on a low
    plinth, a lifting rope still round it."""
    import bo_sculpt as K
    b.cbox(t(cx - 0.32), t(cy - 0.32), t(z), t(0.64), t(0.64), t(0.16), t(0.02), "marble", stage=0.99, tint=0.45)
    zz = z + 0.16
    sides = 14 if b.detail else 6
    robe = [(0.2, 0.0), (0.2, 0.3), (0.17, 0.7), (0.15, 1.0), (0.17, 1.2), (0.13, 1.34), (0.06, 1.38)]
    if not b.detail:
        robe = robe[::2] + [robe[-1]]
    b.lathe(t(cx), t(cy), t(zz), [(t(r), t(h)) for r, h in robe], "marble", sides=sides, stage=0.99, tint=0.7,
            shape=(lambda a: 1.0 + 0.05 * math.sin(9 * a)) if b.detail else None)  # the robe's folds
    K.blob(b, (cx, cy, zz + 1.47), (1, 0, 0), (0, 0, 1), (0, 1, 0),
           lambda a, e, f: 0.1 / math.sqrt(a * a + (e / 1.2) ** 2 + f * f), "marble", rings=8 if b.detail else 4,
           segs=10 if b.detail else 6, tint=0.7)
    if b.detail:  # the arms down its sides, the rope round its middle
        for s in (-1, 1):
            b.tube_path([(t(cx + s * 0.18), t(cy), t(zz + 1.28)), (t(cx + s * 0.2), t(cy + 0.02), t(zz + 0.95)),
                         (t(cx + s * 0.16), t(cy + 0.06), t(zz + 0.72))], t(0.04), "marble", sides=8, stage=0.99, tint=0.65)
        ring = [(t(cx + 0.175 * math.cos(2 * math.pi * k / 12)), t(cy + 0.175 * math.sin(2 * math.pi * k / 12)), t(zz + 0.55))
                for k in range(13)]
        b.tube_path(ring, t(0.012), "rope", sides=4, stage=0.99, caps=False)
