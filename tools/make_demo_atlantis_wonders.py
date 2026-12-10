#!/usr/bin/env python3
"""Generates the demo of the Atlantean wonders: scenarios/demo_atlantis_wonders.json and its autopilot
scenarios/demo_atlantis_wonders_build.json, for the gate test "demo gate: Atlantean wonders"
(core/tests/test_demo_atlantis_wonders.cpp, docs/PRAKTYKI.md ch. 4).

Owner's request (2026-12-10): every building with a model stands in a demo. The expansion's monuments (P:26-28,
L-128) need some 2800 marble between them, more than any other demo city spares, so they have their own city:
the city of the expansion's gods (tools/make_demo_atlantis_gods.py, rows 0-55: Hera's, Atlas's and Poseidon's
sanctuaries, so the shrines have their gods, P:28), and south of it a field of wonders with its own artisans'
guilds and a black marble yard. Stone comes by caravan.
Run: python3 tools/make_demo_atlantis_wonders.py   (then tools/sync_game_data.py copies scenarios/ into game/)
"""
import json
import os

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")
W, H = 64, 100  # the gods' demo city (rows 0-55) and the wonders' field south of it (rows 56-99)
grid = [["."] * W for _ in range(H)]
steps = []


def fill(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            grid[y][x] = c


def put(t, x, y, day=0, rot=0, **kw):
    s = {"day": day, "place": t, "x": x, "y": y}
    if rot:
        s["rot"] = rot
    s.update(kw)
    steps.append(s)


def houses(x, y, n, day=0):
    steps.append({"day": day, "place": "common_housing", "x": x, "y": y, "repeat": [n, 2, 0]})


def priorities(day, values):
    for sector, prio in enumerate(values):  # husbandry, industry, distribution, hygiene, admin, science, myth, army
        steps.append({"day": day, "priority": [sector, prio]})


def imports(day, at, goods):
    for good, n in goods:
        steps.append({"day": day, "at": at, "trade_order": {"good": good, "import": n}})


fill(0, 44, W - 1, H - 1, ",")   # meadow: farms, cattle (P:7)
fill(0, 4, W - 1, 4, "=")
for y in (26, 32, 38, 43):
    fill(0, y, W - 1, y, "=")
for x in (21, 36, 62):
    fill(x, 4, x, 43, "=")
grid[4][0] = "E"                 # land entry (Z:17), after the road
grid[54][2] = "M"                # monster point, off the fields (doc 23)

steps.append({"day": 0, "auto_defend": True})
put("palace", 50, 44)
put("trading_post", 2, 0); steps.append({"day": 1, "at": [2, 0], "trade_partner": 0})
for x in (7, 10):
    put("storehouse", x, 1)
put("maintenance_office", 14, 2); put("watchpost", 16, 2)
SANCT = 30
imports(1, [2, 0], [("marble", 12), ("wood", 8), ("sculpture", 4), ("orichalc", 0), ("wheat", 8)])
imports(SANCT + 500, [2, 0], [("marble", 12), ("wood", 4), ("sculpture", 0), ("orichalc", 8), ("wheat", 8)])
put("storehouse", 4, 39); put("storehouse", 7, 39); put("granary", 10, 39)
put("artisans_guild", 14, 39); put("artisans_guild", 18, 39)
put("common_agora", 24, 38, rot=1); put("food_vendor_stall", 24, 39, day=1)
put("maintenance_office", 33, 39); put("watchpost", 37, 39); put("fountain", 39, 39)
put("maintenance_office", 41, 39)
for x in range(0, 40, 3):
    put("wheat_farm" if x % 2 else "onion_farm", x, 45)
# Cattle for the altars (P:22): the priests take them before the granary's food (Z:124).
put("corral", 42, 45)
for x in range(42, 49):
    put("cattle", x, 50, day=1)
# Sheep breed (doc 19), so the altars never go without (Z:124: long without a sacrifice the god turns away).
put("carding_shed", 60, 45)
for x in range(52, 60):
    put("sheep", x, 52, day=1)
# The orange tenders pick Hera's groves (P:8, P:21).
put("orange_tenders_lodge", 19, 22, day=SANCT)  # by Hera's site: her groves come up round it
put("granary", 22, 20, day=SANCT)  # oranges go 10 tiles at most (data/production.json)
for y in (27, 30, 33):
    houses(0, y, 9); houses(22, y, 6); houses(37, y, 11)
houses(0, 36, 9); houses(22, 36, 6); houses(44, 36, 8)
for x, y in [(18, 27), (34, 30), (34, 36), (60, 27), (60, 33)]:
    put("fountain", x, y)
for x, y in [(18, 30), (34, 27), (60, 30), (60, 36), (18, 36)]:
    put("maintenance_office", x, y)
put("watchpost", 34, 33); put("watchpost", 18, 33)
for x, y in [(28, 41), (46, 41), (56, 41)]:
    put("bibliotheke", x, y, day=10)  # science for the hovels (P:10-11)
priorities(0, [4, 1, 5, 4, 3, 3, 4, 2])  # distribution first: the granary (Z:66)
put("sanctuary_hera", 1, 6, day=SANCT, retry=True, when={"marble": 30})
put("sanctuary_atlas", 22, 6, day=SANCT + 60, retry=True, when={"marble": 25})
put("sanctuary_poseidon_citadel", 39, 5, day=SANCT + 300, retry=True, when={"marble": 32})
steps.append({"day": 540, "pray": [22, 6]})  # Atlas, done on day ~520: the Citadel's stone comes at once (P:22)

# The field of wonders (rows 56-99): three streets (y 66, 81, 96) off a lane down the east edge (x 63); each
# monument stands with its south edge on a street, so its plank meets the road at once (P:26-28).
fill(W - 1, 44, W - 1, 96, "=")
for y in (66, 81, 96):
    fill(0, y, W - 1, y, "=")
fill(0, 97, 5, 99, "k")          # black marble, a quarry by the south street (P:9)
put("black_marble_workshop", 6, 97, day=SANCT)
put("storehouse", 9, 97, day=SANCT)

# Hands for the wonders: two more artisans' guilds and their houses along the south street.
put("artisans_guild", 13, 97, day=SANCT); put("artisans_guild", 16, 97, day=SANCT)
put("maintenance_office", 19, 97, day=SANCT); put("watchpost", 21, 97, day=SANCT); put("fountain", 23, 97, day=SANCT)
houses(25, 97, 9, day=SANCT)
for x in (0, 20, 40):
    houses(x, 94, 9 if x < 40 else 8, day=SANCT)
put("fountain", 18, 94, day=SANCT); put("maintenance_office", 38, 94, day=SANCT); put("watchpost", 58, 94, day=SANCT)

# Stage WONDERS (P:26-28, L-128), after the Citadel: every monument of the expansion, the larger ones first;
# the caravans bring the stone, the orichalc, the sculptures and the timber.
WONDERS = 860
# A caravan carries 8 loads, filled in its goods' order (core/src/trade.cpp), and a trading post holds 32: the
# city's post takes the stone and the orichalc, a second post by the field the sculptures and the timber.
imports(WONDERS, [2, 0], [("marble", 16), ("orichalc", 16), ("sculpture", 0), ("wood", 0)])
put("trading_post", 40, 82, day=SANCT); steps.append({"day": SANCT + 1, "at": [40, 82], "trade_partner": 0})
imports(WONDERS, [40, 82], [("sculpture", 8), ("wood", 8)])
for at in ([7, 1], [10, 1], [4, 39], [7, 39], [9, 97]):  # the stone's storehouses; the sculptures and the timber go to the field's
    steps.append({"day": WONDERS, "at": at, "storage_order": {"good": "black_marble", "kind": 0, "limit": 8}})
    steps.append({"day": WONDERS, "at": at, "storage_order": {"good": "marble", "kind": 0, "limit": 20}})
    steps.append({"day": WONDERS, "at": at, "storage_order": {"good": "orichalc", "kind": 0, "limit": 8}})
    for good in ("sculpture", "wood"):
        steps.append({"day": WONDERS, "at": at, "storage_order": {"good": good, "kind": 0, "limit": 0}})
# Two storehouses by the field keep only the sculptures and the timber (the stone fills the others).
for x in (0, 3):
    put("storehouse", x, 82, day=WONDERS - 10)
    for good in ("marble", "black_marble", "orichalc", "wheat"):
        steps.append({"day": WONDERS, "at": [x, 82], "storage_order": {"good": good, "kind": 0, "limit": 0}})
ROW1 = [("pyramid_of_the_pantheon", 11, 9), ("observatory_kosmika", 9, 9), ("pyramid_majestic", 9, 9),
        ("altar_of_olympus", 8, 8), ("temple_of_olympus", 8, 8), ("museum_atlantika", 8, 8)]
ROW2 = [("monument_to_the_sky_grand", 8, 8), ("shrine_major", 8, 8), ("pyramid_great", 7, 7),
        ("monument_to_the_sky_standard", 6, 6), ("shrine_standard", 6, 6), ("pyramid_standard", 5, 5),
        ("monument_to_the_sky_small", 5, 5), ("shrine_minor", 3, 3)]
SHRINE_GOD = {"shrine_major": "poseidon", "shrine_standard": "atlas", "shrine_minor": "hera"}
WONDER_TYPES = []
for street, row in ((66, ROW1), (81, ROW2)):
    x = 0
    for t, w, d in row:
        kw = {"god": SHRINE_GOD[t]} if t in SHRINE_GOD else {}
        put(t, x, street - d, day=WONDERS, **kw)
        WONDER_TYPES.append(t)
        x += w + 1

scenario = {
    "id": "demo_atlantis_wonders",
    "name_key": "scenario.demo_atlantis_wonders.name",
    "note": "Demo cudów Atlantydy (P:26-28), generowane przez tools/make_demo_atlantis_wonders.py.",
    "seed": 20261210,
    "treasury": 600000,
    "difficulty": "M",
    "culture": "atlantean",
    "map": ["".join(r) for r in grid],
    "cities": [
        {"id": "samos", "map": [22, 40], "relation": "ally", "by_sea": False, "opinion": 60, "military": 2, "economy": 3,
         "sells": {"marble": [80, 3000], "wood": [40, 200], "sculpture": [150, 60], "orichalc": [200, 800],
                   "wheat": [30, 80], "black_marble": [90, 300]},
         "buys": {}},
    ],
    "events": [],
    "goals": [{"type": "sanctuary", "target": g} for g in ("hera", "atlas", "poseidon")] +
             [{"type": "monument", "target": t} for t in WONDER_TYPES],
}
build = {"note": "Autopilot demo cudów Atlantydy (tools/make_demo_atlantis_wonders.py). Do not edit by hand.",
         "steps": steps}

with open(os.path.join(ROOT, "scenarios", "demo_atlantis_wonders.json"), "w", encoding="utf-8") as f:
    json.dump(scenario, f, ensure_ascii=False, indent=1)
    f.write("\n")
with open(os.path.join(ROOT, "scenarios", "demo_atlantis_wonders_build.json"), "w", encoding="utf-8") as f:
    f.write('{"note": ' + json.dumps(build["note"], ensure_ascii=False) + ',\n "steps": [\n')
    f.write(",\n".join("  " + json.dumps(s, ensure_ascii=False) for s in steps))
    f.write("\n ]\n}\n")
print("demo_atlantis_wonders.json and demo_atlantis_wonders_build.json written:", len(steps), "steps")
