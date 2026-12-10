#!/usr/bin/env python3
"""Generates the demo scenario: scenarios/demo.json (map, world, events, goals) and scenarios/demo_build.json
(the autopilot build order read by the game and by the whole-game gate test, docs/PRAKTYKI.md ch. 4).

Owner's decision (DECYZJE.md, 2026-11-26): the demo can be won and always holds every mechanic we have.
Run: python3 tools/make_demo.py   (then tools/sync_game_data.py copies scenarios/ into game/)
"""
import json
import os

CITY_W = 120  # the city's width: the east district (x 76-113, stage EAST) beyond the first wall line
# The map runs on south past the sea (owner, 2026-11-29: room for the models' showcases, game/tests/screenshot.gd,
# off the city and off the water): rows 60-99 are a shore of open meadow across the strait, nothing built, no road.
# Rows only at the end: the core gives each tile its random byte in tile order (TileMap::generate_random_bytes), so
# new rows leave every tile of the city its byte, and the demo plays as before; a wider map would shift them all.
CITY_H = 60
W, H = CITY_W, 100
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..")

grid = [["."] * W for _ in range(H)]


def fill(x0, y0, x1, y1, c):
    for y in range(y0, y1 + 1):
        for x in range(x0, x1 + 1):
            grid[y][x] = c


def hline(y, x0, x1, c="="):
    fill(x0, y, x1, y, c)


def vline(x, y0, y1, c="="):
    fill(x, y0, x, y1, c)


# --- Terrain --------------------------------------------------------------------------------------------
fill(0, 0, 23, 6, "T")             # forest: timber (Z:52)
fill(26, 0, 33, 6, "#")            # rock with copper ore inside (Z:53)
fill(27, 1, 32, 6, "c")            # open to the south: miners walk up to the ore
fill(36, 0, 41, 5, "s")            # silver ore: the mint (Z:54)
fill(44, 0, 55, 6, "q")            # marble quarry (Z:52)
fill(58, 0, 61, 3, "k")            # black marble (expansion terrain, shown only)
fill(62, 0, W - 1, 7, "#")         # rock closes the north-east corner
fill(2, 24, 11, 44, ",")           # meadows: farms, sheep, goats (Z:43-46)
fill(13, 36, 31, 44, ",")
fill(0, 50, W - 1, CITY_H - 1, "~")  # the sea; straight coast on row 49 (L-096); the far shore from row 60
fill(100, 40, 111, 44, ",")        # east meadow: wheat for the horses (Z:148)
fill(103, 46, 109, 48, "~")        # a pond on the south-east shore, crossed by a ford (Z:101-103); row 49 keeps the coast
for x, y in [(18, 53), (24, 55), (30, 53)]:
    grid[y][x] = "f"               # fishing grounds (Z:47)
for x, y in [(42, 51), (44, 51)]:
    grid[y][x] = "u"               # urchins (Z:47)
grid[56][79] = "S"                 # sea entry: trade ships, enemy ships
grid[8][72] = "h"                  # boars (Z:46), by the north-east granary: pork goes 27 tiles at most (S-004)
grid[8][20] = "d"                  # deer
grid[47][3] = "w"                  # wolves by the south-west shore (Z:45)
grid[30][CITY_W - 2] = "i"         # invasion point east of the wall (Z:136)
grid[10][66] = "M"                 # monster point (doc 23), by the main road: Medusa meets its walkers (Z:128)
# A hill north of the main road, a level up (L-099, S-009): grass cut in the rock, two ramps and two half slopes
# (a level over two tiles) down to the road's side; a road climbs each of a ramp and a half slope (stairs, S-005).
HILL = (79, 3, 103, 7)
fill(*HILL, ".")
for x in (82, 100):
    grid[8][x] = "^"               # ramp: level 0, leading up to the north
for x in (90, 95):
    grid[9][x] = "1"               # half slope, its lower half: level 0, rising to the north
    grid[8][x] = "5"               # its upper half, leading up onto the hill

# --- Roads ----------------------------------------------------------------------------------------------
grid[11][1] = "E"
hline(11, 2, CITY_W - 1)           # main road from the land entry, through the gate to the city's east edge
for x in (12, 32, 52, 72):
    vline(x, 11, 45)
hline(23, 2, 73)
hline(35, 2, 52)
hline(45, 2, 73)                   # the roads of the east district come with stages ARMY and EAST
hline(17, 12, 52)                  # inner streets of the house blocks
hline(29, 12, 52)

world = [
    {"id": "corinth", "map": [28, 40], "relation": "ally", "by_sea": False, "opinion": 60, "military": 2, "economy": 3,
     "sells": {"olive_oil": [145, 12], "fleece": [60, 24], "marble": [80, 60], "wood": [50, 24], "sculpture": [200, 8],
               "wine": [120, 24], "armor": [150, 12]},
     "buys": {"bronze": [110, 16], "wood": [70, 16], "drachmas_note": [0, 0]}},
    {"id": "sparta", "map": [18, 72], "relation": "rival", "opinion": 20, "military": 3, "economy": 2, "sells": {}, "buys": {}},
    {"id": "rhodes", "map": [86, 68], "relation": "ally", "by_sea": True, "opinion": 95, "military": 2, "economy": 3,
     "sells": {"wine": [110, 24], "fish": [40, 24]}, "buys": {"olive_oil": [160, 12], "sculpture": [260, 8]}},
]
# Argos: a vassal just willing to pay tribute (Z:172) until the requests for help of year 4 sour it (doc 24:
# -10 a request); it stops paying and rises a year later (L-121). Rhodes above is fond of the player and sends a
# goodwill gift after two years.
world.append({"id": "argos", "map": [70, 24], "relation": "vassal", "by_sea": True, "opinion": 31, "military": 1, "economy": 2, "tribute": 300,
              "sells": {}, "buys": {}})
for c in world:
    c["buys"].pop("drachmas_note", None)

scenario = {
    "id": "demo_first_city",
    "name_key": "scenario.demo_first_city.name",
    "note": "Demo w naszym formacie (doc 23, scenarios/README.md), generowane przez tools/make_demo.py. Nazwy miast robocze.",
    "seed": 20261126,
    "treasury": 40000,
    "difficulty": "M",
    "map": ["".join(r) for r in grid],
    "elevation": ["".join("1" if (x < 2 and y < 11) or (HILL[0] <= x <= HILL[2] and HILL[1] <= y <= HILL[3]) else "0"
                          for x in range(W)) for y in range(H)],
    "cities": world,
    "events": [
        {"type": "gift", "city": "corinth", "good": "drachmas", "amount": 500, "year": 0, "month": 2},
        {"type": "request", "city": "corinth", "good": "fleece", "amount": 2, "year": 0, "month": 5,
         "deadline_months": 6, "repeat": True},
        {"type": "invasion", "city": "sparta", "nation": "greek", "amount": 8, "year": 2, "month": 3},
        {"type": "god_attack", "god": "hermes", "year": 1, "month": 8},
        {"type": "disaster", "kind": "earthquake", "x": 69, "y": 48, "radius": 1, "year": 3, "month": 6},
        {"type": "quest", "god": "hermes", "index": 0, "hero": "perseus", "year": 3, "month": 0},
        {"type": "games_host", "host_year": 8, "year": 7, "month": 0},
        {"type": "request", "city": "corinth", "good": "army", "amount": 1, "year": 5, "month": 6,
         "deadline_months": 3},
        {"type": "invasion", "city": "sparta", "nation": "greek", "amount": 16, "year": 5, "month": 9,
         "by_sea": True},  # transports with a warship from the sea entry (Z:144); the triremes meet them
        {"type": "monster", "monster": "medusa", "strength": 1, "target": "citizens", "year": 6, "month": 0},  # among the houses: their walkers turn to stone (Z:128)
        {"type": "monster", "monster": "kraken", "strength": 1, "year": 6, "month": 8},  # from the sea entry (L-116)
    ],
    "goals": [
        {"type": "population", "value": 1200},
        {"type": "houses", "target": "tenement", "value": 10},
        {"type": "houses", "target": "residence", "value": 2},
        {"type": "sanctuary", "target": "hermes"},
        {"type": "quest", "target": "hermes"},
        # Goals of the editor (S-008, L-093b), met before the ones above: trade, an army, goods set aside, time.
        {"type": "trading_partners", "value": 2},
        {"type": "support", "target": "rabble", "value": 40},
        {"type": "set_aside_goods", "target": "marble", "value": 20},
        {"type": "survive_until", "value": 6},  # year 6: after the sea invasion and the horsemen of the east (Z:144)
        {"type": "yearly_production", "target": "onions", "value": 20},
        {"type": "complete_before", "value": 9},
    ],
}

# --- Build order ----------------------------------------------------------------------------------------
# In stages, as a player builds (B-003): unattended buildings burn and collapse within a year (C7), so each
# stage adds only what the workforce of the houses standing by then can staff.
FOOD, FLEECE, CULTURE, INDUSTRY, MYTH, ARMY = 0, 48, 128, 224, 256, 320
ELITE = 400  # gardens, culture and stalls near the elite plots first: an elite family that finds its needs
             # unmet leaves for good (Z:34); the plots wait for oil left in storage (doc 18)
OIL = 300
steps = []


def put(t, x, y, day=0, rot=0, **kw):
    s = {"day": day, "place": t, "x": x, "y": y}
    if rot:
        s["rot"] = rot
    s.update(kw)
    steps.append(s)


def houses(x, y, n, day=0):
    steps.append({"day": day, "place": "common_housing", "x": x, "y": y, "repeat": [n, 2, 0]})


def priorities(day, values):
    for sector, prio in enumerate(values):  # husbandry, industry, distribution, hygiene, admin, culture, myth, army
        steps.append({"day": day, "priority": [sector, prio]})


# The Granary takes food only when fully staffed (Z:66): distribution before husbandry.
priorities(FOOD, [4, 1, 5, 5, 3, 2, 2, 1])
priorities(CULTURE, [4, 3, 5, 5, 3, 4, 3, 1])
priorities(ARMY, [4, 3, 5, 5, 3, 4, 3, 2])
priorities(MYTH + 400, [4, 3, 5, 5, 3, 4, 3, 4])  # the armory staffed: armour for the mansions (Z:33)
steps.append({"day": 0, "auto_defend": True})  # the generals defend the city on their own (Z:145)
steps.append({"day": 0, "road": [82, 10, 82, 4]})  # up the ramp onto the hill: stairs (S-005)
steps.append({"day": 0, "road": [90, 10, 90, 4]})  # up the half slope
# Roadblocks at the foot of both hill roads (Z:19-20): the city's roaming walkers stay off the empty hill (from
# year 6 they wandered up and spent their walk there, BO_DEMO_HILL); walkers with a destination still pass.
for x in (82, 90):
    steps.append({"day": 0, "roadblock": [x, 10]})
put("palace", 53, 12)  # first: the Tax Office, the trireme wharf and the towers need it (Z:96, Z:141, Z:146)

# Stage FOOD: houses, water, maintenance, safety, farms, granaries, the first agora, fishing.
houses(13, 12, 9)
houses(13, 15, 4); put("fountain", 21, 15); houses(23, 15, 4)
houses(13, 18, 4); put("maintenance_office", 21, 18); houses(23, 18, 3)
houses(13, 21, 4); put("watchpost", 21, 21); houses(23, 21, 4)
put("infirmary", 33, 12, day=160); houses(37, 12, 7)  # the first months without a healer: the plague comes (Z:84-85)
houses(37, 15, 2); put("fountain", 41, 15); houses(43, 15, 4)
houses(33, 18, 4); put("maintenance_office", 41, 18); houses(43, 18, 3)
houses(33, 21, 4); put("fountain", 41, 21); houses(43, 21, 4)
houses(13, 24, 4); put("fountain", 21, 24); houses(30, 24, 1)
# Agoras lie along a street with their long side on it (rotation 1: 6 wide, Z:69-70).
put("common_agora", 24, 23, rot=1)
put("food_vendor_stall", 24, 24, day=1)
houses(13, 27, 4); put("watchpost", 21, 27); houses(23, 27, 3)
houses(13, 30, 4); put("maintenance_office", 21, 30); houses(30, 30, 1)
houses(13, 33, 4); put("fountain", 21, 33); houses(23, 33, 4)
for y in (24, 27, 30, 36, 39, 42):
    put("onion_farm" if y in (24, 36) else "carrot_farm", 9, y)
put("wheat_farm", 2, 24)
put("maintenance_office", 7, 33); put("maintenance_office", 7, 43)
put("granary", 13, 36); put("granary", 17, 36)
for x in (13, 17):  # room for fish, urchins and game too: farm food up to 8 loads of each (Z:66-67)
    for good in ("carrots", "onions", "wheat"):
        steps.append({"day": 1, "at": [x, 36], "storage_order": {"good": good, "kind": 0, "limit": 8}})
put("maintenance_office", 21, 36)
put("maintenance_office", 17, 9); put("maintenance_office", 42, 9); put("maintenance_office", 62, 9)
for x in (18, 25):
    steps.append({"day": 0, "road": [x, 46, x, 47]})
    put("fishery", x - 1, 48)  # its corner under the lane: road access by an edge
put("maintenance_office", 20, 46)

# Stage FLEECE: sheep and goats, the storehouse, fleece and cheese, the trading post, oil.
put("carding_shed", 6, 24, day=FLEECE); put("dairy", 6, 36, day=FLEECE)
for i in range(8):
    put("sheep", 2 + i % 4, 28 + i // 4, day=FLEECE + 1)
    put("goat", 2 + i % 4, 31 + i // 4, day=FLEECE + 1)
put("storehouse", 23, 36, day=FLEECE); put("storehouse", 9, 46, day=FLEECE)
put("carding_shed", 9, 33, day=FLEECE)
for i in range(8):
    put("sheep", 2 + i % 4, 39 + i // 4, day=FLEECE + 1)
# Food, fleece and oil for the east blocks: the second agora on the y = 29 street (Z:69-71).
put("common_agora", 44, 29, rot=1, day=FLEECE)
for i, stall in enumerate(["food_vendor_stall", "fleece_vendor_stall", "oil_vendor_stall"]):
    put(stall, 44 + 2 * i, 30, day=[FLEECE + 1, CULTURE, OIL][i])
for x, y in [(23, 36), (9, 46), (23, 8), (56, 8)]:
    steps.append({"day": FLEECE + 2, "at": [x, y], "storage_order": {"good": "wine", "kind": 0, "limit": 8}})
for x, y in [(23, 36), (9, 46)]:  # fleece leaves room for the oil of the presses (B-014: oil stuck at the press)
    steps.append({"day": FLEECE + 2, "at": [x, y], "storage_order": {"good": "fleece", "kind": 0, "limit": 12}})
put("storehouse", 10, 8, day=INDUSTRY)
for x, y in [(10, 8), (23, 8), (56, 8)]:  # the storehouses by the workshops keep room for wood, bronze, sculpture
    steps.append({"day": INDUSTRY + 1, "at": [x, y], "storage_order": {"good": "fleece", "kind": 3, "limit": 0}})
    steps.append({"day": INDUSTRY + 1, "at": [x, y], "storage_order": {"good": "marble", "kind": 0, "limit": 12}})
# Fleece and oil stalls come with the CULTURE stage: until then the goods stay in storage, which elite houses
# need to be placed (doc 18: 2 food, 1 fleece, 1 oil in storage).
put("fleece_vendor_stall", 26, 24, day=CULTURE); put("oil_vendor_stall", 28, 24, day=OIL)
put("growers_lodge", 26, 36, day=FLEECE); put("olive_press", 28, 36, day=FLEECE)
for i in range(10):
    put("olive_tree", 18 + i, 40, day=FLEECE)
for x, y in [(x, y) for y in (42, 43, 44) for x in range(2, 7)] + [(7, 42), (8, 42)]:  # a second grove
    put("olive_tree", x, y, day=CULTURE)
put("growers_lodge", 6, 46, day=CULTURE); put("olive_press", 13, 46, day=CULTURE); put("olive_press", 15, 46, day=CULTURE)
for x in (13, 16, 19, 22, 25, 28):  # more food along the south road (B-003: food first)
    put("carrot_farm" if x % 2 else "onion_farm", x, 42, day=CULTURE)
put("trading_post", 33, 36, day=FLEECE)
put("maintenance_office", 33, 40, day=FLEECE)
steps.append({"day": FLEECE + 1, "at": [33, 36], "trade_partner": 0})
for good, n in [("olive_oil", 4), ("marble", 8), ("wood", 4), ("sculpture", 2)]:
    steps.append({"day": FLEECE + 1, "at": [33, 36], "trade_order": {"good": good, "import": n}})
# Perseus wants 16 fleece and 6 sculptures in storage (doc 21).
steps.append({"day": MYTH + 160, "at": [33, 36], "trade_order": {"good": "fleece", "import": 16}})
steps.append({"day": MYTH + 160, "at": [33, 36], "trade_order": {"good": "sculpture", "import": 6}})

# Stage CULTURE (Z:105-109): gymnasium, college and podiums, drama school and theater; more houses.
put("college", 33, 24, day=CULTURE); put("podium", 36, 24, day=CULTURE); put("gymnasium", 38, 24, day=CULTURE)
put("drama_school", 41, 24, day=CULTURE); put("theater", 44, 24, day=CULTURE); put("podium", 49, 24, day=CULTURE)
put("podium", 49, 27, day=CULTURE)
houses(33, 30, 4, day=CULTURE); put("fountain", 41, 30, day=CULTURE)
houses(33, 33, 4, day=CULTURE); put("watchpost", 41, 33, day=CULTURE); houses(43, 33, 3, day=CULTURE)
# Tax collectors register houses for 50 days a visit (doc 24): an office in every block (Z:96).
for x, y in [(29, 18), (49, 18), (29, 27), (49, 33), (62, 12)]:
    put("tax_office", x, y, day=CULTURE)
steps.append({"day": CULTURE, "tax": 3})

# Stage INDUSTRY: timber, marble, bronze, silver, sculpture, armour, wine; the north storehouses.
put("boar_hunters_lodge", 72, 9, day=INDUSTRY)
for t, x in [("timber_mill", 4), ("timber_mill", 6), ("hunting_lodge", 20),
             ("foundry", 27), ("foundry", 30), ("sculpture_studio", 33), ("sculpture_studio", 35), ("mint", 37), ("masonry_shop", 45),
             ("masonry_shop", 48)]:
    put(t, x, 9, day=INDUSTRY)
put("armory", 40, 9, day=MYTH + 400)  # bronze for the sculptures of the sanctuaries first (Z:117)
put("storehouse", 23, 8, day=INDUSTRY); put("storehouse", 56, 8, day=INDUSTRY)
for x in (23, 56):  # the industry's stores: no olives or oil, e.g. from Athena (Z:67, Z:120)
    for good in ("olives", "olive_oil"):
        steps.append({"day": INDUSTRY + 1, "at": [x, 8], "storage_order": {"good": good, "kind": 3, "limit": 0}})
put("watchpost", 60, 9, day=INDUSTRY)
put("winery", 30, 36, day=INDUSTRY)
for i in range(10):
    put("grapevine", 18 + i, 41, day=INDUSTRY)
put("common_agora", 24, 29, rot=1, day=INDUSTRY)
put("wine_vendor_stall", 24, 30, day=INDUSTRY + 1)  # armour only at the east agora, for the mansions
put("food_vendor_stall", 28, 30, day=INDUSTRY + 1)
put("common_agora", 50, 36, day=INDUSTRY)  # along the x = 52 road, for the south and the elite houses
for i, stall in enumerate(["food_vendor_stall", "fleece_vendor_stall", "oil_vendor_stall"]):
    put(stall, 50, 36 + 2 * i, day=[INDUSTRY + 1, INDUSTRY + 1, OIL][i])
steps.append({"day": 0, "road": [41, 46, 41, 47]})
put("urchin_quay", 41, 48, day=INDUSTRY)
put("maintenance_office", 44, 46, day=INDUSTRY)
put("pier", 34, 46, day=INDUSTRY)
steps.append({"day": INDUSTRY + 1, "at": [34, 46], "trade_partner": 2})
steps.append({"day": INDUSTRY + 1, "at": [34, 46], "trade_order": {"good": "wine", "export_keep": 16}})

# Stage MYTH: the guild, Hermes's sanctuary (the goal), later Athena's (Perseus needs two, doc 21).
put("artisans_guild", 68, 12, day=MYTH)
put("maintenance_office", 68, 43, day=MYTH); put("watchpost", 70, 24, day=MYTH)
put("sanctuary_hermes", 53, 24, day=MYTH, retry=True, when={"marble": 9})
put("sanctuary_athena", 53, 31, day=MYTH + 160, retry=True, when={"marble": 24})
put("heros_hall", 64, 12, day=MYTH, retry=True)
# Ares's fortress by the south road, once Athena's is up: two companies of Sparti for the player (Z:121, Z:140).
put("sanctuary_ares", 37, 37, day=800, retry=True, when={"marble": 13})  # only once a hero is needed (Z:130)

# Stage ARMY (Z:145-146): the east wall two thick, a gatehouse on the main road, towers, horses, the wharf.
WALL = CITY_W - 6  # the east wall beyond the east district
# Roadblocks at the district's edge keep the roaming walkers of the old city at home (Z:19-20); the road along
# the wall reaches its towers (they need a road to the Palace, Z:146).
steps.append({"day": 0, "roadblock": [76, 11]})
steps.append({"day": ARMY, "road": [WALL - 2, 11, WALL - 2, 45]})
steps.append({"day": ARMY, "road": [74, 45, WALL - 1, 45]})
steps.append({"day": ARMY + 1, "roadblock": [76, 45]})
steps.append({"day": ARMY, "road": [WALL - 1, 23, WALL - 1, 23]})
for y in list(range(8, 9)) + list(range(14, 50)):
    for x in (WALL, WALL + 1):
        put("wall", x, y, day=ARMY)
put("gatehouse", WALL - 1, 9, rot=1, day=ARMY)
put("tower", WALL, 22, day=ARMY + 1)
steps.append({"day": ARMY + 2, "man_towers": True})  # Man All: the generals send sentries (Z:146)
put("tower", WALL, 44, day=ARMY + 1)

# Stage JOBS: work for the people of the grown city (unemployment lowers the popularity, Z:159): culture in
# the west block, more fishing, a third sawmill; wood and bronze go to Corinth.
JOBS = 450
put("stadium", 2, 12, day=JOBS)  # one per city (Z:109); competitors from the gymnasiums; hosting the games (Z:111)
put("infirmary", 2, 19, day=JOBS)
put("college", 9, 20, day=JOBS); put("gymnasium", 6, 20, day=JOBS); put("fountain", 10, 17, day=JOBS)
for x in (30, 46):
    steps.append({"day": JOBS, "road": [x, 46, x, 47]})
    put("fishery", x - 1, 48, day=JOBS)
put("timber_mill", 8, 9, day=JOBS)
put("masonry_shop", 50, 9, day=JOBS); put("masonry_shop", 53, 9, day=JOBS)
steps.append({"day": JOBS, "road": [54, 46, 54, 46]})
put("trireme_wharf", 53, 47, day=JOBS)
steps.append({"day": JOBS + 1, "at": [33, 36], "trade_order": {"good": "wood", "export_keep": 16}})
steps.append({"day": JOBS + 1, "at": [33, 36], "trade_order": {"good": "bronze", "export_keep": 8}})
put("horse_ranch", 56, 46, day=ARMY)
put("maintenance_office", 64, 46, day=ARMY)
steps.append({"day": ARMY, "road": [49, 46, 49, 46]})
put("trireme_wharf", 50, 47, day=ARMY)
# Crews (Z:141): every trireme is launched unmanned; its crew is called from the workforce (Crew All, Z:150).
steps.append({"day": ARMY, "every": 32, "ships": 4})
steps.append({"day": 1190, "ships": 2})  # Carry Out Repairs: back to the wharves before the patrols (Z:142)
steps.append({"day": 1200, "ship_order": [0, 3, 60, 54]})  # after the landing: the first one patrols (Z:142)
put("storehouse", 71, 46, day=ARMY)  # wood for the triremes (Z:141): the timber mills are 50 tiles away
steps.append({"day": ARMY + 1, "at": [71, 46], "storage_order": {"good": "wood", "kind": 1, "limit": 8}})

# Stage ELITE (Z:32-34): gardens raise the appeal, elite houses once their goods are in storage.
for x, y in [(62, 15), (68, 18)]:
    put("flower_garden", x, y, day=ELITE)
put("gazebo", 62, 17, day=ELITE); put("column", 68, 21, day=ELITE)
put("gymnasium", 61, 20, day=ELITE)  # athletes along the y = 23 road past the elite plots (20 points)
for x, y in [(53, 19), (57, 19), (64, 19)]:
    put("elite_housing", x, y, day=ELITE + 200, retry=True)
put("podium", 70, 18, day=ELITE); put("hedge_maze", 69, 20, day=ELITE)
# Mansions (Z:33, Z:136): a theater by the elite plots (actors, 25 culture points), columns along their
# north side for the appeal, and two agoras by the east wall: food, fleece and oil; armour, wine and horses.
put("theater", 65, 24, day=ELITE)
for x in range(53, 62):
    put("column", x, 18, day=ELITE)
# Roadblocks (Z:19-20) keep the peddlers on the road past the elite plots: north up the wall road, then west
# along y = 23.
for x, y in [(72, 22), (72, 44)]:
    steps.append({"day": ELITE, "roadblock": [x, y]})
put("granary", 68, 14, day=ELITE)  # food for the east agora, fetched from the west granaries
for good in ["onions", "carrots"]:
    steps.append({"day": ELITE + 1, "at": [68, 14], "storage_order": {"good": good, "kind": 1, "limit": 8}})
put("storehouse", 69, 29, day=ELITE)  # vendors fetch within 40 tiles (doc 24): the agoras' goods brought east
for good, limit in [("fleece", 8), ("olive_oil", 8), ("armor", 4), ("wine", 4)]:
    steps.append({"day": ELITE + 1, "at": [69, 29], "storage_order": {"good": good, "kind": 1, "limit": limit}})
for y0, stalls in [(32, ["food_vendor_stall", "fleece_vendor_stall", "oil_vendor_stall"]),
                   (38, ["arms_vendor_stall", "wine_vendor_stall", "horse_trainer_stall"])]:
    put("common_agora", 70, y0, day=ELITE)
    for i, stall in enumerate(stalls):
        put(stall, 70, y0 + 2 * i, day=ELITE + 1)

# A commemorative monument (Z:155-156) once the city has earned one (population, games, a slain monster...).
put("commemorative_monument", 33, 42, day=600, retry=True)

# Stage EAST (after the victory): the east district. The stadium moves by the estate (its competitors walk
# 35 tiles, walkers.json): an estate needs 80 culture points and 100 appeal (Z:34, housing.json M), and its
# horsemen (Z:136). Apollo's Oracle foretells (Z:124). Two agoras, a granary and a storehouse for the estate
# and the new houses; a horse ranch with its wheat.
EAST = 960
priorities(EAST, [4, 4, 5, 5, 3, 4, 4, 4])  # bronze, armour and the artisans of Apollo while the generals call the rabble
steps.append({"day": EAST, "tax": 4})  # High: the district is dear (Z:97)
steps.append({"day": EAST, "wage": 4})  # High wages: more of the people work (Z:59-60, doc 22)
steps.append({"day": EAST, "road": [92, 11, 92, 45]})
for y in (29, 37):
    steps.append({"day": EAST, "road": [76, y, WALL - 3, y]})
steps.append({"day": EAST, "demolish": [2, 12]})
# The stadium's road is y = 11 (its north side): from (82, 11) its competitors reach the estate by the x = 92
# road in about 24 tiles.
put("maintenance_office", 78, 12, day=EAST); put("watchpost", 80, 12, day=EAST)  # or it burns (Z:89-90)
put("stadium", 82, 12, day=EAST + 1, retry=True)
steps.append({"day": EAST + 1, "roadblock": [93, 11]})  # its competitors turn down the x = 92 road (Z:19-20)
# Wine for the manor (Z:33): Rhodes's wine comes in by the pier, none goes out any more (Z:77-79).
steps.append({"day": EAST, "at": [34, 46], "trade_order": {"good": "wine", "import": 12}})
steps.append({"day": EAST, "at": [33, 36], "trade_order": {"good": "armor", "import": 8}})  # for the estates (Z:34, Z:148)
put("sanctuary_apollo", 94, 12, day=EAST + 200, retry=True, when={"marble": 20})  # after Perseus has his sculptures
put("theater", 94, 24, day=EAST)
put("gymnasium", 84, 30, day=EAST); put("podium", 88, 30, day=EAST)  # by the estate: athletes, philosophers
put("college", 106, 26, day=EAST); put("maintenance_office", 109, 27, day=EAST)
for x in (79, 82, 85, 88):  # hedge mazes around the estate plot (88, 25), by the x = 92 road
    put("hedge_maze", x, 18, day=EAST)
    put("hedge_maze", x, 21, day=EAST)
for x in (79, 82):
    put("hedge_maze", x, 25, day=EAST)
for x in range(79, 92):
    put("column", x, 24, day=EAST)
put("commemorative_monument", 85, 25, day=EAST + 200, retry=True)  # a second one, as earned (Z:155)
put("elite_housing", 88, 25, day=EAST + 120, retry=True)
put("maintenance_office", 82, 35, day=EAST); put("watchpost", 84, 35, day=EAST)  # the granary and the stores
put("granary", 76, 30, day=EAST); put("storehouse", 80, 30, day=EAST)
for good in ["onions", "carrots"]:
    steps.append({"day": EAST + 1, "at": [76, 30], "storage_order": {"good": good, "kind": 1, "limit": 8}})
for good, limit in [("fleece", 8), ("olive_oil", 8), ("armor", 4), ("wine", 4)]:
    steps.append({"day": EAST + 1, "at": [80, 30], "storage_order": {"good": good, "kind": 1, "limit": limit}})
for x0, stalls in [(93, ["food_vendor_stall", "fleece_vendor_stall", "oil_vendor_stall"]),
                   (100, ["arms_vendor_stall", "wine_vendor_stall", "horse_trainer_stall"])]:
    put("common_agora", x0, 29, rot=1, day=EAST)
    for i, stall in enumerate(stalls):
        put(stall, x0 + 2 * i, 30, day=EAST + 1)
put("horse_ranch", 93, 38, day=EAST); put("wheat_farm", 104, 41, day=EAST)
for y in (38, 43):  # houses for the workers of the district, a fountain, upkeep and a watch in each row
    houses(76, y, 6, day=EAST); put("fountain", 88, y, day=EAST); put("watchpost", 90, y, day=EAST)
houses(93, 43, 3, day=EAST); put("maintenance_office", 99, 43, day=EAST)
steps.append({"day": EAST + 400, "every": 200, "oracle": [94, 12]})  # Consult Oracle (Z:124)

# Stockpiling (Z:80): oil kept from the stalls before the elite plots, so a load waits in storage (doc 18).
steps.append({"day": ELITE + 120, "stockpile": "olive_oil", "on": True})
steps.append({"day": ELITE + 240, "stockpile": "olive_oil", "on": False})
# Not Buying (Z:72): the wine stall stops fetching for half a year.
steps.append({"day": INDUSTRY + 100, "not_buying": [24, 30], "on": True})
steps.append({"day": INDUSTRY + 200, "not_buying": [24, 30], "on": False})

# Surplus oil goes to Rhodes by sea once the elite houses stand (Z:78-79).
steps.append({"day": 700, "at": [34, 46], "trade_order": {"good": "olive_oil", "export_keep": 12}})

# Armies abroad (Z:177-178) with the Sparti, the companies at home that may go: a raid on Sparta for drachmas
# while the first company helps Corinth, then the rising vassal Argos is put down.
steps.append({"day": 1000, "every": 64, "tactics": 2})  # special: rabble skirmish, hoplite wedge (Z:139)
steps.append({"day": 1070, "dispatch": {"city": 1, "raid": True, "good": "drachmas"}})
steps.append({"day": 1480, "every": 16, "until": 1520, "dispatch": {"city": 3, "ships": True}})  # the triremes too (Z:177)  # then home: companies form only when all are in (Z:140)

# Military help (Z:174): Rhodes lends companies against the landing of year 5 (asked every day of the
# invasion, refused when there is none); a year before, Rhodes, who adores the player, strikes Sparta.
steps.append({"day": 5 * 192 + 9 * 16, "every": 1, "until": 5 * 192 + 11 * 16, "military_help": {"city": 2}})
steps.append({"day": 4 * 192, "every": 32, "until": 4 * 192 + 64, "military_help": {"city": 2, "strike": True, "target": 1}})

# City requests (Z:161): goods from storage, troops from the companies at home; tried twice a month.
steps.append({"day": 64, "every": 8, "fulfill_requests": True})

# Prayers (Z:124): Ares marches with the next army abroad; the god may refuse (Z:132, L-053). Goods (Athena: 24
# loads) would fill the storehouses that keep the sculptures for Perseus; Hermes finds no request left open.
steps.append({"day": 1000, "every": 48, "pray": [37, 37]})

# The rest of the base game's commands (audit 2026-11-27): the first, small invasion of Sparta is bought off
# (Z:137); a corner of the forest cleared and a fountain placed by mistake taken back (Z:19-20); wine asked of
# Corinth (Z:174-175); after the war with Argos a gift brings its tribute back (Z:172, Z:176); for two months
# the sawmills stand idle and a north storehouse empties its wood (Z:62-63, Z:67).
steps.append({"day": 433, "bribe": True})
steps.append({"day": 900, "every": 1, "until": 1100, "surrender": 1})  # to Sparta's attack of year 4, once: the city can pay (Z:172)
steps.append({"day": 1, "clear": [23, 6]})
put("fountain", 58, 7, day=2)
steps.append({"day": 2, "later": True, "undo": True})  # a tick after the fountain went up
steps.append({"day": 1120, "ask_city": {"city": 0, "good": "wine"}})  # after Rhodes helped against the landing: -10 opinion everywhere (doc 24)
steps.append({"day": 1530, "gift": {"city": 3, "good": "drachmas", "amount": 1000}})
steps.append({"day": 1250, "industry": {"type": "timber_mill", "on": False}})
steps.append({"day": 1282, "industry": {"type": "timber_mill", "on": True}})
steps.append({"day": 1250, "at": [23, 8], "storage_order": {"good": "wood", "kind": 2, "limit": 0}})
steps.append({"day": 1282, "at": [23, 8], "storage_order": {"good": "wood", "kind": 0, "limit": 32}})

# Stage QUARTER (audit 2026-11-27): the rest of the base game's buildings. By the east houses a grand agora
# over a new street (Z:69-70), a boulevard and an avenue over it, parks, a bench and a fish pond (Z:154-155); a
# ford over the pond (Z:101-103). On the shore west of it a poor lane behind roadblocks: no superintendent, no
# water carrier, no vendor walks in (Z:19-20), so its huts go hungry and catch fire (Z:87-90, S-007).
QUARTER = 1110
steps.append({"day": QUARTER, "road": [109, 30, 109, 36]})
put("grand_agora", 107, 30, day=QUARTER + 1)
for i, (sx, sy) in enumerate([(107, 30), (110, 30), (107, 32)]):
    put(["food_vendor_stall", "fleece_vendor_stall", "oil_vendor_stall"][i], sx, sy, day=QUARTER + 2)
steps.append({"day": QUARTER, "road": [100, 32, 100, 36]})
for y in (32, 33, 34):
    put("boulevard", 100, y, day=QUARTER + 1)
put("avenue", 100, 35, rot=1, day=QUARTER + 1)
put("park", 96, 33, day=QUARTER + 1); put("park", 97, 33, day=QUARTER + 1); put("bench", 98, 35, day=QUARTER + 1)
put("fish_pond", 102, 32, day=QUARTER + 1)
put("water_crossing", 106, 46, rot=2, day=QUARTER)  # from the first water tile southwards (Z:101)
# The west lane comes first, so its huts catch fire sooner (Z:87-90); the sea monster of year 6 wrecks them
# (Z:127). In the east lane a maintenance office reached only from the lane keeps its hut standing, but no
# watchman comes in: in the unrest below its crime counter is full and a criminal walks out (Z:88).
for x, day in ((80, 1000), (86, QUARTER)):
    steps.append({"day": day, "road": [x, 46, x, 49]})
    steps.append({"day": day, "roadblock": [x, 46]})
    put("common_housing", x - 2, 48, day=day + 1)  # 3 tiles off the street (Z:84)
put("common_housing", 81, 48, day=1001)
put("maintenance_office", 87, 48, day=QUARTER + 1)
# Unrest (Z:159-160): after the victory taxes go outrageous and wages stop for three months; the city sours,
# families leave, criminals come out of the unhappy houses, then the old rates and very high wages win it back.
steps.append({"day": 1350, "tax": 6}); steps.append({"day": 1350, "wage": 0})
steps.append({"day": 1446, "tax": 4}); steps.append({"day": 1446, "wage": 5})

# Perseus (doc 21): summoned when the hall's needs are met, then sent on Hermes's quest.
steps.append({"day": MYTH, "every": 16, "summon_hero": [64, 12]})
steps.append({"day": MYTH, "every": 16, "hero_quest": 0})

build = {"note": "Autopilot demo (tools/make_demo.py; docs/PRAKTYKI.md ch. 4). Do not edit by hand.",
         "steps": steps}

with open(os.path.join(ROOT, "scenarios", "demo.json"), "w", encoding="utf-8") as f:
    json.dump(scenario, f, ensure_ascii=False, indent=1)
    f.write("\n")
with open(os.path.join(ROOT, "scenarios", "demo_build.json"), "w", encoding="utf-8") as f:
    f.write('{"note": ' + json.dumps(build["note"], ensure_ascii=False) + ',\n "steps": [\n')
    f.write(",\n".join("  " + json.dumps(s, ensure_ascii=False) for s in steps))
    f.write("\n ]\n}\n")
print("demo.json and demo_build.json written:", len(steps), "steps")
