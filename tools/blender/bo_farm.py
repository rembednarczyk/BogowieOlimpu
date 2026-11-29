"""A farm's fields (docs/STYL-BUDOWLI.md ch. 19). Z:39-40, docs/gameplay/04-zywnosc.md: a wheat, carrot or onion farm
3 x 3 on meadow, 10 workers; the crop grows through the year and is harvested once (carrots and onions in April,
wheat in July); a full harvest only with a full staff from a year before (core/src/logistics.cpp
advance_production: `progress`, its share of a full year's growth is the farm's `growth`, gdext).

Reference (S-008, eZeus buildings/efarmbase.cpp, analysed, not copied): a farmhouse and five plots of the crop,
each in one of six stages of ripeness (0 bare, 5 ripe), the plots sown 1 + 4 x effectiveness (fewer with fewer
workers, the rest bare).

Ours: the fields fill the farm's front (y 2-6 m, toward the camera), five plots side by side, each four ridges of
tilled earth (`soil`) with the crop in rows on them; each plot's plants of each stage are slot props (Builder.store:
slot = the plot, good = the stage 0-5, 6 for fallow, load 1), shown by building.gdshader while boot.gd's `store`
holds that stage for that plot. In metres; the plants are not props (as the goods in a store's bays, ch. 14)."""
import math
import random

import bo_sculpt as K
from bo_detail import t

FIELD = (0.1, 2.1, 5.9, 5.9)  # x0, y0, x1, y1
PLOTS = 5
ROWS = 4  # ridges a plot
STEP = 0.2  # between plants along a row
FALLOW = 6  # the stage code of a plot not sown


def plots():
    x0, y0, x1, y1 = FIELD
    w = (x1 - x0) / PLOTS
    return [(x0 + k * w + 0.03, y0, x0 + (k + 1) * w - 0.03, y1) for k in range(PLOTS)]


def ground(b, rng):
    """The tilled field: a bed of earth over it and four ridges a plot, along y."""
    x0, y0, x1, y1 = FIELD
    b.solid("field", t(x0), t(y0), 0, t(x1), t(y1), t(0.1), block="field")
    b.box(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(0.03), "soil", stage=0.05, tint=0.45)
    for px0, py0, px1, py1 in plots():
        w = (px1 - px0) / ROWS
        for r in range(ROWS):
            cx = px0 + (r + 0.5) * w
            b.cbox(t(cx - w * 0.36), t(py0 + 0.05), t(0.03), t(w * 0.72), t(py1 - py0 - 0.1), t(0.07), t(0.025), "soil",
                   stage=0.06, tint=rng.uniform(0.4, 0.62))


def _plant(b, crop, stage, x, y, z, g):
    """One plant of `crop` at `stage` (1-5; 6 fallow weeds)."""
    lean = lambda s: (g.uniform(-s, s), g.uniform(-s, s))
    if stage == FALLOW:
        for k in range(2):
            dx, dy = lean(0.05)
            b.strand((t(x), t(y), t(z)), (t(x + dx), t(y + dy), t(z + g.uniform(0.06, 0.14))), t(0.02), "grass",
                     stage=0.95, tint=g.uniform(0.3, 0.7))
        return
    if crop == "wheat":
        h = (0.0, 0.08, 0.28, 0.55, 0.78, 0.86)[stage]
        stalk = "grass" if stage < 5 else "thatch"
        n = (0, 3, 4, 5, 5, 5)[stage]
        for k in range(n):
            dx, dy = lean(0.04 + 0.02 * stage)
            tip = (x + dx, y + dy, z + h * g.uniform(0.85, 1.05))
            b.strand((t(x), t(y), t(z)), tuple(t(c) for c in tip), t(0.025 if stage < 3 else 0.018), stalk, stage=0.95,
                     tint=g.uniform(0.35, 0.75))
            if stage >= 4 and b.detail:  # the ear, golden as it ripens
                ear = "grain" if stage == 5 or k % 2 else "grass"
                b.strand(tuple(t(c) for c in (tip[0] - dx * 0.15, tip[1] - dy * 0.15, tip[2] - 0.09)),
                         tuple(t(c) for c in (tip[0] + dx * 0.05, tip[1] + dy * 0.05, tip[2] + 0.02)), t(0.03), ear,
                         stage=0.95, tint=g.uniform(0.4, 0.8))
    elif crop == "carrots":
        h = (0.0, 0.05, 0.12, 0.2, 0.27, 0.28)[stage]
        n = (0, 2, 4, 6, 7, 7)[stage] if b.detail else (0, 1, 2, 3, 3, 3)[stage]
        for k in range(n):  # feathery tops fanned out
            a = 2 * math.pi * k / max(n, 1) + g.uniform(-0.3, 0.3)
            r = h * 0.45
            b.strand((t(x), t(y), t(z)), (t(x + math.cos(a) * r), t(y + math.sin(a) * r), t(z + h)), t(0.035), "leaves",
                     stage=0.95, tint=g.uniform(0.35, 0.7))
        if stage == 5:  # the orange shoulders showing at the ground
            b.lathe(t(x), t(y), t(z - 0.01), [(t(0.025), 0), (t(0.022), t(0.03)), (t(0.01), t(0.04))], "carrot",
                    sides=6, stage=0.95, tint=g.uniform(0.4, 0.7))
    else:  # onions: upright hollow leaves, the bulb swelling; ripe, the leaves fall over and yellow
        h = (0.0, 0.07, 0.18, 0.3, 0.35, 0.2)[stage]
        n = (0, 2, 3, 4, 4, 4)[stage] if b.detail else (0, 1, 2, 2, 2, 2)[stage]
        for k in range(n):
            dx, dy = lean(0.03)
            if stage == 5:
                a = g.uniform(0, 2 * math.pi)
                tip = (x + math.cos(a) * 0.22, y + math.sin(a) * 0.22, z + 0.06)
            else:
                tip = (x + dx, y + dy, z + h * g.uniform(0.85, 1.05))
            b.strand((t(x), t(y), t(z + 0.03)), tuple(t(c) for c in tip), t(0.022),
                     "thatch" if stage == 5 else "leaves", stage=0.95, tint=g.uniform(0.4, 0.8))
        if stage >= 4:
            r = 0.035 if stage == 4 else 0.048
            b.lathe(t(x), t(y), t(z - 0.01), [(t(r * 0.4), 0), (t(r), t(r * 0.9)), (t(r * 0.3), t(r * 1.8))], "onion",
                    sides=8 if b.detail else 5, stage=0.95, tint=g.uniform(0.4, 0.7))


def crops(b, crop):
    """Every plot's plants at every stage, each a slot prop of its plot and stage."""
    g = random.Random("crop " + crop)  # the same field in both views
    for slot, (px0, py0, px1, py1) in enumerate(plots()):
        w = (px1 - px0) / ROWS
        for stage in (1, 2, 3, 4, 5, FALLOW):
            b.store = (slot, stage, 1)
            if not b.detail:  # the far view: the crop as a low block over each ridge, its height and colour the stage's
                h = {"wheat": (0, 0.08, 0.28, 0.55, 0.78, 0.86), "carrots": (0, 0.05, 0.12, 0.2, 0.27, 0.28),
                     "onions": (0, 0.07, 0.18, 0.3, 0.35, 0.2)}[crop]
                part = ("thatch" if crop == "wheat" and stage == 5 else "grass") if crop == "wheat" else \
                    ("thatch" if crop == "onions" and stage == 5 else "leaves")
                if stage == FALLOW:
                    part, hh = "grass", 0.08
                else:
                    hh = h[stage]
                for r in range(ROWS):
                    cx = px0 + (r + 0.5) * w
                    b.box(t(cx - w * 0.3), t(py0 + 0.1), t(0.1), t(w * 0.6), t(py1 - py0 - 0.2), t(max(hh, 0.02)), part,
                          stage=0.95, tint=0.55)
                b.store = None
                continue
            for r in range(ROWS):
                cx = px0 + (r + 0.5) * w
                y = py0 + 0.15
                while y < py1 - 0.1:
                    if stage != FALLOW or g.random() < 0.35:
                        _plant(b, crop, stage, cx + g.uniform(-0.03, 0.03), y + g.uniform(-0.03, 0.03), 0.1, g)
                    y += STEP
            b.store = None
