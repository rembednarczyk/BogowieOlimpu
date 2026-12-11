"""The materials of the game's buildings: one table for every part of the palette (bo_asset.PALETTE), read when a
model is built (its pieces are made to their material's thickness) and when it falls (bo_collapse.py: how a
piece of it breaks, how heavy it is, how it moves). Rule R-019 (owner, 2026-11-28: "these rules of physics,
sizes, density, weight and shapes apply to every material of the game; a global rule for building every
building"). A new colour in the palette needs its line here: tools/checks/check_models.py fails without it.

Each material:
  cls        how it behaves (CLASSES below)
  thickness  metres: a piece of it is at least this thick (a tile 1.2 cm, a board 7 cm, a brick 10 cm); 0: it has
             no thickness of its own (a liquid)
  density    kg/m³ (a piece's weight: its size x the class's fill x this)
  coat       True: laid over other pieces (plaster, paint, mortar): built thin as it is, it goes with what it lies on
             when it falls, and only then counts as its thickness (the wall behind it)
  only       the one kind of thing it is (plant, food, cloth, wool, hide, straw, reed, water, wine, oil, grain, salt,
             fire, soil): laid only inside a function marked bo_asset.makes(<kind>) or `with b.making(<kind>)`, or as
             a good or a store (B-036); the materials of walls, wood, metal, tiles and the coats have none
  tears      True: a sheet that tears and burns through when the building is damaged or on fire (thatch, cloth,
             hides, hay, wool): building.gdshader's `soft` list, kept equal to it by check_models.py
  shape      what a piece of it is, in words (for the style guide)
Values for real materials (orders of magnitude from common engineering tables); [ZAŁOŻENIE] where we chose.
"""

# How a class breaks and moves when a building falls. bond: how far apart (tiles) the points are that hold
# its pieces together (0: each piece alone); fill: of a chunk's box that is material; bounce: the share of the
# speed it keeps on a hit; keep: of its speed along the ground on a hit; spin: how fast it tumbles; topple: a tall
# section tips over outward from its foot; board: pieces thinner than the material are built to its thickness.
CLASSES = {
    "masonry": dict(bond=0.30, fill=0.6, bounce=0.02, keep=0.15, spin=0.6, topple=1.0, board=True),
    "tile": dict(bond=0.07, fill=0.15, bounce=0.04, keep=0.2, spin=1.2, topple=0.0, board=False),
    "wood": dict(bond=0.0, fill=0.5, bounce=0.04, keep=0.25, spin=0.7, topple=0.4, board=True),
    "soft": dict(bond=0.22, fill=0.3, bounce=0.0, keep=0.1, spin=0.4, topple=0.0, board=False),
    "metal": dict(bond=0.0, fill=0.3, bounce=0.05, keep=0.2, spin=1.0, topple=0.0, board=False),
    "loose": dict(bond=0.10, fill=0.6, bounce=0.0, keep=0.05, spin=0.1, topple=0.0, board=False),
    "liquid": dict(bond=0.0, fill=1.0, bounce=0.0, keep=0.0, spin=0.0, topple=0.0, board=False),
    "food": dict(bond=0.0, fill=0.5, bounce=0.05, keep=0.2, spin=0.5, topple=0.0, board=False),
    # An animal's body (owner 2026-12-02: "zwierzęta mają po prostu padać martwe"): it does not break; with its
    # hooves, eyes and mane it falls whole (Builder.animal), tips over from its feet and lies where it fell.
    "body": dict(bond=0.0, fill=0.7, bounce=0.0, keep=0.05, spin=0.25, topple=1.0, board=False),
}

MATERIALS = {
    # Walls
    "plaster": dict(cls="masonry", thickness=0.10, density=1700, coat=True, shape="lime plaster on a wall; falls with its bricks"),
    "ochre": dict(cls="masonry", thickness=0.10, density=1700, coat=True, shape="painted plaster (ochre)"),
    "blue_paint": dict(cls="masonry", thickness=0.10, density=1700, coat=True, shape="painted plaster (blue)"),
    "mortar": dict(cls="masonry", thickness=0.08, density=1800, coat=True, shape="lime mortar: joints, beds, verges"),
    "mudbrick": dict(cls="masonry", thickness=0.10, density=1600, coat=False, shape="sun-dried brick 40 x 40 x 10 cm"),
    "stone": dict(cls="masonry", thickness=0.14, density=2600, coat=False, shape="limestone block, slab, sill, cornice"),
    "stone_cool": dict(cls="masonry", thickness=0.14, density=2650, coat=False, shape="blue-grey stone block"),
    "marble": dict(cls="masonry", thickness=0.12, density=2700, coat=False, shape="marble block, column drum, slab"),
    # Roofs
    "roof_tile": dict(cls="tile", thickness=0.012, density=1900, coat=False, shape="terracotta pan or cover tile"),
    "roof_brown": dict(cls="tile", thickness=0.012, density=1900, coat=False, shape="brown terracotta tile"),
    "roof_slate": dict(cls="tile", thickness=0.010, density=2800, coat=False, shape="slate-blue glazed tile"),
    "roof_turquoise": dict(cls="tile", thickness=0.012, density=1900, coat=False, shape="a terracotta tile glazed sea turquoise: Atlantis (STYL-BUDOWLI ch. 6)"),
    "roof_gold": dict(cls="tile", thickness=0.012, density=2000, coat=False, shape="gold glazed tile"),
    "roof_patina": dict(cls="tile", thickness=0.012, density=2000, coat=False, shape="green glazed tile"),
    "thatch": dict(cls="soft", thickness=0.12, density=250, coat=False, only="reed", tears=True, shape="reed thatch, a layer; tears into mats"),
    # Wood
    "wood": dict(cls="wood", thickness=0.07, density=650, coat=False, shape="board, beam, post; never splits"),
    "dark_wood": dict(cls="wood", thickness=0.07, density=750, coat=False, shape="oak board, door, lintel"),
    "bark": dict(cls="wood", thickness=0.10, density=600, coat=False, shape="a log with its bark"),
    "end_grain": dict(cls="wood", thickness=0.10, density=650, coat=False, shape="the cut end of a log"),
    # Cloth, hides, plants
    "cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="woven wool dyed madder red: an awning, a canvas, a person's clothes"),
    "linen": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="linen, laundry, a tent"),
    "sky_cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="dyed cloth (blue): washing, a person's clothes"),
    "sage_cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="dyed cloth (green): a tent, a person's clothes"),
    "hide": dict(cls="soft", thickness=0.008, density=900, coat=False, only="hide", tears=True, shape="a tanned hide"),
    "rope": dict(cls="soft", thickness=0.02, density=600, coat=False, shape="a rope, a cord"),
    "leaves": dict(cls="soft", thickness=0.003, density=600, coat=False, only="plant", shape="leaves, a vine, ivy"),
    "grass": dict(cls="soft", thickness=0.003, density=500, coat=False, only="plant", shape="grass blades"),
    "flower_red": dict(cls="soft", thickness=0.003, density=500, coat=False, only="plant", shape="flowers"),
    "flower_yellow": dict(cls="soft", thickness=0.003, density=500, coat=False, only="plant", shape="flowers"),
    "flower_ochre": dict(cls="soft", thickness=0.003, density=500, coat=False, only="plant", shape="a yellow flower's heart"),
    "flower_white": dict(cls="soft", thickness=0.003, density=500, coat=False, only="plant", shape="flowers"),
    # Metal
    "bronze": dict(cls="metal", thickness=0.008, density=8800, coat=False, shape="bronze fitting, vessel, statue skin"),
    "iron": dict(cls="metal", thickness=0.008, density=7870, coat=False, shape="iron strap, hinge, tool, tie"),
    # Food in a granary's bins (each piece whole: a carrot, a cheese, a fish)
    "carrot": dict(cls="food", thickness=0.03, density=1000, coat=False, only="food", shape="a carrot; carrots heaped in a bin"),
    "onion": dict(cls="food", thickness=0.06, density=950, coat=False, only="food", shape="an onion; onions heaped in a bin"),
    "cheese": dict(cls="food", thickness=0.08, density=1100, coat=False, only="food", shape="a cheese wheel; stacked"),
    "fish": dict(cls="food", thickness=0.04, density=1050, coat=False, only="food", shape="a dried fish; laid in baskets"),
    "urchin": dict(cls="food", thickness=0.06, density=1100, coat=False, only="food", shape="a sea urchin; in shallow baskets"),
    "pork": dict(cls="food", thickness=0.12, density=1050, coat=False, only="food", shape="a ham; hung or laid in a row"),
    "meat": dict(cls="food", thickness=0.10, density=1050, coat=False, only="food", shape="a joint of meat; on straw"),
    "orange_fruit": dict(cls="food", thickness=0.08, density=900, coat=False, only="food", shape="an orange; heaped in a bin"),
    # Goods in a storehouse's bays (2026-11-29)
    "olive": dict(cls="food", thickness=0.02, density=1000, coat=False, only="food", shape="olives heaped in a basket"),
    "grape": dict(cls="food", thickness=0.02, density=1050, coat=False, only="food", shape="bunches of grapes in a basket"),
    "orichalc": dict(cls="metal", thickness=0.04, density=8500, coat=False, shape="an orichalc ingot (Atlantis)"),
    "black_marble": dict(cls="masonry", thickness=0.14, density=2750, coat=False, shape="a black marble block"),
    "porphyry": dict(cls="masonry", thickness=0.14, density=2800, coat=False, shape="porphyry slab, violet (a square's pattern)"),
    "rose_stone": dict(cls="masonry", thickness=0.14, density=2650, coat=False, shape="rose limestone slab (a square's pattern)"),
    "teal_stone": dict(cls="masonry", thickness=0.14, density=2700, coat=False, shape="turquoise stone slab (a square's pattern)"),
    "green_stone": dict(cls="masonry", thickness=0.14, density=2750, coat=False, shape="green stone slab (a square's pattern)"),
    "saffron_cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="dyed cloth (saffron): an awning, a person's clothes"),
    "orange_clay": dict(cls="tile", thickness=0.012, density=1900, coat=False, shape="an orange-fired amphora (oil)"),
    "purple_clay": dict(cls="tile", thickness=0.012, density=1900, coat=False, shape="a purple-slipped amphora (wine)"),
    "soil": dict(cls="loose", thickness=0.0, density=1300, coat=False, only="soil", shape="tilled earth, ridges and furrows; settles, does not tumble"),
    "black_glaze": dict(cls="tile", thickness=0.002, density=1900, coat=True, shape="black glaze painted on a pot: a key, bands"),
    "hay": dict(cls="soft", thickness=0.003, density=80, coat=False, only="straw", tears=True, shape="dried grass, loose in a stack or bound in a bale; tears apart, light"),
    "sandstone": dict(cls="masonry", thickness=0.14, density=2300, coat=False, shape="grey sandstone: a grindstone, a whetstone"),
    "brick": dict(cls="masonry", thickness=0.065, density=1900, coat=False, shape="fired brick 28 x 14 x 6.5 cm, laid in courses with lime mortar"),
    "metal_paint": dict(cls="metal", thickness=0.0005, density=1500, coat=True, shape="paint on bronze: a shield's device; falls with its metal"),
    "purple_cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="dyed cloth (purple): an awning, a wealthy person's clothes"),
    # What fills vessels and sacks
    "grain": dict(cls="loose", thickness=0.0, density=750, coat=False, only="grain", shape="grain in bulk; spills, does not tumble"),
    "water": dict(cls="liquid", thickness=0.0, density=1000, coat=False, only="water", shape="water; drains away when it falls"),
    "wine": dict(cls="liquid", thickness=0.0, density=990, coat=False, only="wine", shape="wine; drains away when it falls"),
    "milk": dict(cls="liquid", thickness=0.0, density=1030, coat=False, only="milk", shape="goat's milk in a pail or a cauldron; drains away when it falls"),
    "goat_hair": dict(cls="body", thickness=0.01, density=900, coat=False, only="hide", shape="a goat's short hair: its body, neck, head and legs"),
    "horse_bay": dict(cls="body", thickness=0.01, density=900, coat=False, only="hide", shape="a bay horse's short hair: its body, neck, head and legs"),
    "horse_grey": dict(cls="body", thickness=0.01, density=900, coat=False, only="hide", shape="a grey horse's short hair (and its pale mane and tail)"),
    "horse_chestnut": dict(cls="body", thickness=0.01, density=900, coat=False, only="hide", shape="a chestnut horse's short hair (and its mane and tail a shade lighter)"),
    "horsehair": dict(cls="body", thickness=0.01, density=900, coat=False, only="hide", shape="a horse's mane, forelock and tail: long coarse black hair"),
    "cattle_brown": dict(cls="body", thickness=0.01, density=900, coat=False, only="hide", shape="red-brown cattle: the coat of a cow, a bull or a calf"),
    "cattle_black": dict(cls="body", thickness=0.01, density=900, coat=False, only="hide", shape="black cattle (the bull): the coat of a cow, a bull or a calf"),
    "cattle_fawn": dict(cls="body", thickness=0.01, density=900, coat=False, only="hide", shape="fawn cattle: the coat of a cow, a bull or a calf"),
    "oil": dict(cls="liquid", thickness=0.0, density=920, coat=False, only="oil", shape="olive oil; drains away when it falls"),
    # The R-019 audit (owner, 2026-11-29): pieces that had a material only for its colour get their own.
    "embers": dict(cls="loose", thickness=0.0, density=250, coat=False, only="fire", shape="embers and charcoal heaped on a hearth; settle, do not tumble"),
    "salt": dict(cls="loose", thickness=0.0, density=1200, coat=False, only="salt", shape="coarse salt in a heap or a crust; spills"),
    "pitched_wood": dict(cls="wood", thickness=0.03, density=700, coat=False, shape="a plank payed with pitch: a trireme's hull"),
    "painted_wood": dict(cls="wood", thickness=0.03, density=650, coat=False, shape="a painted board (teal): a door, a shutter"),
    "painted_wood_ochre": dict(cls="wood", thickness=0.03, density=650, coat=False, shape="a painted board (ochre): a shutter"),
    "painted_wood_green": dict(cls="wood", thickness=0.03, density=650, coat=False, shape="a painted board (green): a trireme's wale and bow"),
    "painted_wood_white": dict(cls="wood", thickness=0.03, density=650, coat=False, shape="a painted board (pearl white): an Atlantean frigate's topsides"),
    "painted_wood_blue": dict(cls="wood", thickness=0.03, density=650, coat=False, shape="a painted board (sea blue): an Atlantean frigate's wale and bow"),
    "gilt_bronze": dict(cls="metal", thickness=0.008, density=8800, coat=False, shape="cast bronze with gold leaf: the palace's acroteria, lantern balls, finials and emblem"),
    "skin_paint": dict(cls="masonry", thickness=0.10, density=1700, coat=True, shape="flesh-coloured paint on plaster: the skin of the figures painted in the palace's pediment"),
    "papyrus": dict(cls="soft", thickness=0.004, density=600, coat=False, tears=True, shape="papyrus sheets glued into a roll: a scroll, rolled or open; tears and burns [ZAŁOŻENIE: rolled sheet 0.4 cm as linen]"),
    "sand": dict(cls="loose", thickness=0.0, density=1600, coat=False, shape="fine dry sand smoothed in a tray to draw in; spills"),
    "wool": dict(cls="soft", thickness=0.03, density=250, coat=False, only="wool", tears=True, shape="raw wool and pale fur: a fleece, a bale, wool on a distaff, a deer's rump [ZAŁOŻENIE density]"),
    "dark_cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="dark-dyed cloth: a banner's cut-out, a person's clothes"),
    "black_cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="black horsehair: a helmet's crest"),
    "bronze_cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="cloth dyed bronze: a banner's cut-out"),
    "wheat_cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="cloth dyed wheat-yellow: a banner's cut-out"),
    "leaf_cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="cloth dyed leaf-green: a banner's cut-out"),
    "scarlet_cloth": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="scarlet ribbons"),
    "straw": dict(cls="soft", thickness=0.003, density=80, coat=False, only="straw", tears=True, shape="threshed straw: a bed under cheese and meat"),
    "green_olive": dict(cls="food", thickness=0.02, density=1000, coat=False, only="food", shape="green olives heaped in a basket"),
    "red_paint": dict(cls="masonry", thickness=0.10, density=1700, coat=True, shape="red paint on plaster or a pot: a frieze, a band"),
    "sponge": dict(cls="soft", thickness=0.05, density=100, coat=False, only="sponge", shape="a dried sea sponge, light and full of holes"),
    "black_paint": dict(cls="masonry", thickness=0.10, density=1500, coat=True, shape="black paint on wood or plaster: an eye's outline, a line"),
    "white_paint": dict(cls="masonry", thickness=0.10, density=1500, coat=True, shape="white paint on a board: a painted scene's waves, sail and temple"),
    "dark_flesh": dict(cls="food", thickness=0.0, density=1050, coat=False, shape="an animal's eye, nose and nostrils (a fish's, a boar's, a deer's)"),
    "horn": dict(cls="wood", thickness=0.01, density=1300, coat=False, shape="horn: an animal's hooves"),
    "copper_ore": dict(cls="loose", thickness=0.0, density=3600, coat=False, shape="green malachite crusting a lump of copper ore (its rock: ore_rock), in patches on its faces"),
    "charcoal": dict(cls="loose", thickness=0.0, density=400, coat=False, shape="a lump of charcoal 4-10 cm long: split wood burned black, square-ish, cracked along the grain; heaped as each lump falls on those under it, about 250 kg/m3 in a heap"),
    "ore_rock": dict(cls="loose", thickness=0.0, density=3000, coat=False, shape="the rock of a lump of copper ore: grey-brown, rusty, broken with sharp edges, crusted with green malachite (copper_ore); heaped in a basket, about 2200 kg/m3"),
    "silver_ore": dict(cls="loose", thickness=0.0, density=3800, coat=False, shape="a lump of silver ore 4-8 cm: dark lead-grey rock glinting with metal, broken with sharp edges; heaped in a basket, about 2300 kg/m3"),
    "silver": dict(cls="metal", thickness=0.004, density=10500, coat=False, shape="silver: flans and struck coins, a cast cake"),
    "hot_metal": dict(cls="metal", thickness=0.0, density=7800, coat=False, only="fire", shape="a blade red-hot from the hearth, held in tongs on the anvil: glowing orange, it shimmers; only at work (building.gdshader)"),
    "flame": dict(cls="liquid", thickness=0.0, density=1, coat=False, only="fire", shape="tongues of fire: no weight, gone when the work stops; glowing and flickering (building.gdshader)"),
    "smoke": dict(cls="liquid", thickness=0.0, density=1, coat=False, only="fire", shape="puffs of smoke rising and thinning out: no weight, only at work (building.gdshader)"),
    "light_smoke": dict(cls="liquid", thickness=0.0, density=1, coat=False, only="fire", shape="pale puffs of wood smoke rising and thinning out: no weight, only at work (building.gdshader)"),
    "skin": dict(cls="body", thickness=0.01, density=1050, coat=False, only="person", shape="a person's skin: face, neck, arms, legs (the walkers, ch. 87)"),
    "hair": dict(cls="body", thickness=0.01, density=1050, coat=False, only="person", shape="a person's hair (the walkers, ch. 87)"),
    "skin_light": dict(cls="body", thickness=0.01, density=1050, coat=False, only="person", shape="a person's lighter skin (STYL-POSTACI ch. 12)"),
    "skin_dark": dict(cls="body", thickness=0.01, density=1050, coat=False, only="person", shape="a person's darker, weathered skin (STYL-POSTACI ch. 12)"),
    "hair_brown": dict(cls="body", thickness=0.01, density=1050, coat=False, only="person", shape="a person's brown hair (STYL-POSTACI ch. 12)"),
    "hair_grey": dict(cls="body", thickness=0.01, density=1050, coat=False, only="person", shape="an old person's grey hair (STYL-POSTACI ch. 12)"),
    "wool_grey": dict(cls="soft", thickness=0.004, density=500, coat=False, only="cloth", tears=True, shape="undyed grey-brown wool cloth: a poor person's clothes (STYL-POSTACI ch. 12)"),
    "bread": dict(cls="food", thickness=0.08, density=250, coat=False, only="food", shape="a baked loaf, its crust: in a vendor's basket (STYL-POSTACI ch. 12) [ZAŁOŻENIE density]"),
    "molten_orichalc": dict(cls="liquid", thickness=0.0, density=8900, coat=False, only="fire", shape="molten orichalc poured from the furnace into a mould, glowing red; only at work"),
    "molten_bronze": dict(cls="liquid", thickness=0.0, density=8700, coat=False, only="fire", shape="molten bronze poured from the furnace into a mould, glowing; only at work"),
    "antler": dict(cls="wood", thickness=0.01, density=1800, coat=False, shape="a deer's antler: bone, a beam and tines, pale, the points ivory"),
    "orange_unripe": dict(cls="food", thickness=0.06, density=950, coat=False, only="food", shape="an orange not yet ripe, green, on the tree"),
    "lath": dict(cls="wood", thickness=0.012, density=550, coat=False, shape="a thin sawn board, a lath: a crate's slats and floor"),
    "olive_leaves": dict(cls="soft", thickness=0.003, density=600, coat=False, only="plant", shape="olive leaves, a crown of them"),
    "olive_ripe": dict(cls="food", thickness=0.02, density=1000, coat=False, only="food", shape="a ripe olive, purple-black, on the tree"),
    "grape_unripe": dict(cls="food", thickness=0.02, density=1050, coat=False, only="food", shape="a bunch of grapes not yet ripe, green, on the vine"),
}

THICKNESS = {name: m["thickness"] for name, m in MATERIALS.items()}
# Parts built to their thickness: the solid pieces of a class that has boards (not the coats laid over them).
BOARDS = tuple(name for name, m in MATERIALS.items() if CLASSES[m["cls"]]["board"] and not m["coat"])

# What each good shown by a building is made of (bo_asset.Builder.good / store, B-036): the kinds of `only` its pieces
# may have. A good not listed may be anything.
GOOD_DOMAINS = {
    "food": ("food", "grain", "cloth"), "wheat": ("grain", "cloth"), "carrots": ("food",), "onions": ("food",),
    "cheese": ("food", "straw"), "fish": ("food", "reed"), "urchins": ("food", "reed"), "pork": ("food", "straw"),
    "meat": ("food", "straw"), "oranges": ("food",), "olives": ("food",), "grapes": ("food",), "fleece": ("wool",),
    "olive_oil": ("oil",), "wine": ("wine", "hide"), "armor": ("cloth", "hide"), "horses": ("hide", "straw", "cloth", "water", "grain"),
    "marble": (), "wood": (), "bronze": (), "sculpture": (), "orichalc": (), "black_marble": (),
}
