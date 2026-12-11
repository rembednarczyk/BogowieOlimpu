"""Shared building blocks of the Blender asset pipeline (docs/ASSETY.md, R-017). Imported by the model scripts in
tools/blender/models/; runs inside Blender (bpy), headless.

Conventions:
- units: 1 tile = 1 unit = 2 real metres (a person of 1.8 m is 0.9 tile, as the walkers in the game); the
  scripts give sizes in real metres through M;
- the footprint's north-west corner is the origin; the building covers x 0..w and y 0..-h in Blender (glTF and
  Godot: x 0..w, z 0..h), the front faces -Y (south, towards the camera);
- one object, one material, one draw call: the part's colour is an index into PALETTE (UV0.x) and a shade of it
  per element (UV0.y, 0.5 = as is: bricks and tiles each a little different), the masks for the building's
  parameters are vertex colours (R the share of the building phase after which the element shows, 1 = the
  scaffold; G plaster; B loose; A animated), the pivot of an animated part is UV1 (x, z in tiles);
  game/shaders/building.gdshader reads them;
- the export is deterministic: the same script gives the same bytes.
"""
import json
import os
import math
import random
import pathlib

import bmesh
import bpy

REPO = pathlib.Path(__file__).resolve().parents[1].parent
M = 0.5  # one real metre in tiles

# The parts' colours: stylized realism, stage 1a (docs/08-OPRAWA.md). The same order as PALETTE in
# game/shaders/building.gdshader (tools/checks/check_models.py compares them).
PALETTE = [  # warm and saturated, the light of a summer afternoon (stage 1a, 2026-11-28)
    ("plaster", (0.96, 0.91, 0.80)),  # lime plaster, whitewash
    ("stone", (0.82, 0.77, 0.66)),  # limestone
    ("roof_tile", (0.82, 0.40, 0.26)),  # terracotta tiles
    ("wood", (0.60, 0.42, 0.26)),
    ("mudbrick", (0.80, 0.64, 0.46)),
    ("thatch", (0.80, 0.68, 0.40)),
    ("water", (0.32, 0.62, 0.78)),
    ("marble", (0.91, 0.86, 0.77)),  # warm cream (owner 2026-12-01: the white marble burnt out in the sun)
    ("bronze", (0.66, 0.48, 0.24)),
    ("cloth", (0.78, 0.26, 0.20)),  # red ochre awnings
    ("dark_wood", (0.36, 0.25, 0.16)),
    ("grain", (0.90, 0.76, 0.40)),
    ("mortar", (0.70, 0.63, 0.52)),  # the lime and clay between the bricks
    ("ochre", (0.88, 0.56, 0.26)),  # painted bands and shutters
    ("blue_paint", (0.22, 0.52, 0.56)),  # teal paint on doors and shutters
    ("leaves", (0.38, 0.58, 0.26)),
    ("end_grain", (0.84, 0.70, 0.48)),  # a log's cut face
    ("bark", (0.40, 0.31, 0.22)),
    ("linen", (0.90, 0.85, 0.72)),  # undyed cloth
    ("hide", (0.62, 0.47, 0.32)),  # tanned hides
    ("rope", (0.70, 0.60, 0.40)),
    ("oil", (0.30, 0.26, 0.08)),  # olive oil in a jar's mouth
    ("iron", (0.30, 0.30, 0.34)),
    ("grass", (0.50, 0.70, 0.30)),  # tufts round the walls
    ("flower_red", (0.90, 0.30, 0.34)),
    ("flower_yellow", (0.98, 0.82, 0.30)),
    ("flower_white", (0.97, 0.95, 0.90)),
    ("sky_cloth", (0.56, 0.72, 0.88)),  # washing on the line
    ("roof_slate", (0.40, 0.52, 0.68)),  # slate-blue tiles: public buildings, administration, culture, science
    ("roof_gold", (0.90, 0.70, 0.30)),  # golden glazed tiles: sanctuaries and temples
    ("roof_brown", (0.58, 0.36, 0.22)),  # brown tiles: workshops, stores, production
    ("sage_cloth", (0.64, 0.70, 0.52)),  # muted green canvas (the gardeners' tent: blue is kept for public roofs)
    ("roof_patina", (0.26, 0.50, 0.46)),  # copper-patina green tiles: stores, granaries, trade (R-018)
    ("stone_cool", (0.68, 0.71, 0.80)),  # blue-grey stone walls: elite houses and public buildings (R-018)
    # The foods in a granary's bins, each its own colour to tell them apart from above (2026-11-28).
    ("carrot", (0.93, 0.47, 0.16)),
    ("onion", (0.82, 0.60, 0.40)),
    ("cheese", (0.97, 0.86, 0.50)),
    ("fish", (0.64, 0.70, 0.76)),
    ("urchin", (0.36, 0.18, 0.34)),
    ("pork", (0.88, 0.58, 0.54)),
    ("meat", (0.74, 0.26, 0.24)),
    ("orange_fruit", (0.99, 0.62, 0.12)),
    # The goods in a storehouse's bays, the ones the palette lacked (2026-11-29).
    ("olive", (0.42, 0.46, 0.20)),
    ("grape", (0.50, 0.24, 0.54)),
    ("wine", (0.52, 0.14, 0.22)),
    ("orichalc", (0.86, 0.26, 0.18)),  # sparkling red (owner 2026-12-02: "sztaby zrób skrząco czerwone"), glints in the shader
    ("black_marble", (0.22, 0.22, 0.27)),
    # The squares' coloured slabs (docs/STYL-BUDOWLI.md ch. 2 "Posadzki": violet, rose, turquoise, green, set with the
    # first square, the agora, 2026-11-29) and two more awning colours for the stalls (ch. 18).
    ("porphyry", (0.52, 0.30, 0.38)),
    ("rose_stone", (0.88, 0.64, 0.58)),
    ("teal_stone", (0.36, 0.62, 0.62)),
    ("green_stone", (0.44, 0.60, 0.46)),
    ("saffron_cloth", (0.93, 0.74, 0.30)),
    ("purple_cloth", (0.64, 0.40, 0.66)),
    # The stalls' amphorae (owner, 2026-11-29): orange for oil with a black key on the shoulder, purple for wine.
    ("orange_clay", (0.95, 0.56, 0.26)),
    ("purple_clay", (0.56, 0.30, 0.58)),
    ("black_glaze", (0.16, 0.12, 0.10)),
    ("soil", (0.50, 0.36, 0.24)),  # tilled earth: the farms' furrows (2026-11-29)
    ("hay", (0.86, 0.76, 0.42)),  # dried grass: stacks, bales, a horse's fodder (owner, 2026-11-29)
    ("metal_paint", (0.11, 0.10, 0.10)),  # paint on bronze: a hoplite shield's device (owner, 2026-11-29)
    ("brick", (0.70, 0.34, 0.22)),  # fired brick, darker than the tiles: a wealthy farmer's wall (owner, 2026-11-29)
    ("sandstone", (0.58, 0.54, 0.48)),  # grey sandstone: a grindstone (the works office, 2026-11-29)
    ("embers", (0.86, 0.34, 0.14)),  # glowing embers and charcoal on a hearth, under a rack, in a brazier (2026-11-29, R-019 audit)
    ("salt", (0.95, 0.94, 0.91)),  # coarse salt: a heap, a crust over brine
    ("painted_wood", (0.22, 0.52, 0.56)),  # teal-painted boards: doors and shutters (the colour of blue_paint)
    ("painted_wood_ochre", (0.88, 0.56, 0.26)),  # ochre-painted boards: shutters (the colour of ochre)
    ("wool", (0.90, 0.85, 0.72)),  # raw wool and fleeces (the colour of linen)
    ("dark_cloth", (0.36, 0.25, 0.16)),  # dark-dyed cloth: a banner's cut-out (the colour of dark_wood, as before B-036)
    ("red_paint", (0.78, 0.26, 0.20)),  # red paint: a frieze on a wall, bands on a pot (the colour of cloth)
    ("sponge", (0.88, 0.56, 0.26)),  # sea sponges, dried (the colour of ochre)
    ("black_paint", (0.12, 0.11, 0.10)),  # black paint on wood: an eye's outline on a boat's bow
    ("dark_flesh", (0.10, 0.08, 0.07)),  # an animal's eye, nose and nostrils: dark, wet
    ("horn", (0.30, 0.24, 0.20)),  # horn: hooves, a tusk's root
    ("orange_unripe", (0.46, 0.60, 0.22)),  # an orange not yet ripe: green
    ("lath", (0.70, 0.54, 0.36)),  # thin sawn boards, fresh: crates, boxes
    ("olive_leaves", (0.55, 0.62, 0.46)),  # olive leaves: grey-green, silver below
    ("olive_ripe", (0.24, 0.16, 0.20)),  # a ripe olive: purple-black
    ("grape_unripe", (0.58, 0.68, 0.32)),  # grapes not yet ripe: green
    # The agoras' colours as before B-036 (owner 2026-11-30: "dokładnie takie jak przed zmianą mappingu"): the same
    # colours in materials of the right kind
    ("black_cloth", (0.16, 0.12, 0.10)),  # black-dyed horsehair: a helmet's crest (the colour of black_glaze)
    ("bronze_cloth", (0.66, 0.48, 0.24)),  # cloth dyed bronze: a helmet cut out on a banner (the colour of bronze)
    ("wheat_cloth", (0.90, 0.76, 0.40)),  # cloth dyed wheat-yellow: kernels on a banner (the colour of grain)
    ("leaf_cloth", (0.38, 0.58, 0.26)),  # cloth dyed leaf-green: a vine leaf on a banner (the colour of leaves)
    ("scarlet_cloth", (0.90, 0.30, 0.34)),  # scarlet ribbons on a garland (the colour of flower_red)
    ("straw", (0.90, 0.76, 0.40)),  # threshed straw: a bed under cheese and meat (the colour of grain)
    ("green_olive", (0.38, 0.58, 0.26)),  # green olives fresh from the tree, on a stall (the colour of leaves)
    ("flower_ochre", (0.88, 0.56, 0.26)),  # a yellow flower's heart (the colour of ochre, as before B-036)
    ("milk", (0.96, 0.94, 0.86)),  # goat's milk in a pail or a cauldron (the dairy, 2026-11-30)
    ("goat_hair", (0.40, 0.27, 0.17)),  # a goat's short dark brown hair (owner 2026-11-30: the goat read as a roe deer)
    ("cattle_brown", (0.52, 0.29, 0.17)),  # red-brown cattle' short hair (the corral, 2026-11-30)
    ("cattle_black", (0.20, 0.17, 0.15)),  # black cattle (the bull)' short hair (the corral, 2026-11-30)
    ("cattle_fawn", (0.80, 0.66, 0.46)),  # fawn cattle' short hair (the corral, 2026-11-30)
    ("antler", (0.78, 0.70, 0.58)),
    ("copper_ore", (0.24, 0.62, 0.46)),  # copper ore: the green malachite crusting its lumps (the foundry, 2026-11-30)
    ("charcoal", (0.17, 0.16, 0.16)),  # charcoal: black lumps in a heap or a basket (the foundry, 2026-11-30)
    ("flame", (1.00, 0.62, 0.20)),  # flames: tongues of fire in a furnace's mouth or its chimney; glow, only at work
    ("smoke", (0.62, 0.60, 0.58)),  # smoke: puffs rising from a chimney, thinning out as they rise; only at work
    ("molten_bronze", (1.00, 0.70, 0.28)),  # molten bronze: the metal poured into a mould, glowing; only at work
    ("ore_rock", (0.48, 0.40, 0.33)),
    ("silver_ore", (0.40, 0.42, 0.47)),  # silver ore: dark lead-grey lumps with a metallic glint (the mint, 2026-11-30)
    ("silver", (0.86, 0.88, 0.91)),  # silver: flans and coins, cast cakes (the mint, 2026-11-30)  # the rock of copper ore: grey-brown, rusty, the green crusts on it copper_ore  # a deer's antler: pale grey-brown bone, the tines polished to ivory (owner 2026-11-30)
    ("hot_metal", (1.00, 0.50, 0.16)),  # metal red-hot from the hearth on the anvil, glowing; only at work (the armory, 2026-12-01)
    ("roof_turquoise", (0.33, 0.64, 0.66)),  # Atlantean roof tiles, sea turquoise (the observatory, STYL-BUDOWLI ch. 6; 2026-12-01)
    ("molten_orichalc", (1.00, 0.40, 0.22)),  # molten orichalc poured into a mould, glowing red; only at work (the refinery, 2026-12-02)
    ("horse_bay", (0.46, 0.25, 0.13)),  # a bay horse's short hair: its body, neck, head and legs (the horse ranch, 2026-12-02)
    ("horse_grey", (0.80, 0.79, 0.75)),  # a grey horse's short hair (and its pale mane and tail) (the horse ranch, 2026-12-02)
    ("horse_chestnut", (0.66, 0.36, 0.17)),  # a chestnut horse's short hair (and its mane and tail a shade lighter) (the horse ranch, 2026-12-02)
    ("horsehair", (0.13, 0.11, 0.10)),  # a horse's mane, forelock and tail: long coarse black hair (the horse ranch, 2026-12-02)
    ("pitched_wood", (0.15, 0.12, 0.10)),  # planks payed with pitch: a trireme's hull (the trireme wharf, 2026-12-02)
    ("painted_wood_green", (0.30, 0.60, 0.28)),  # green-painted boards: a trireme's wale and bow (owner's photograph, 2026-12-02)
    ("painted_wood_white", (0.92, 0.90, 0.84)),  # pearl-white painted boards: the Atlantean frigate's topsides (ch. 6, 48a)
    ("painted_wood_blue", (0.20, 0.55, 0.66)),  # sea-blue painted boards: the frigate's wale and bow (ch. 6, 48a)
    ("gilt_bronze", (0.96, 0.76, 0.30)),  # gilded bronze: the palace's acroteria, lantern balls, finials, emblem (ch. 49)
    ("skin_paint", (0.80, 0.52, 0.38)),  # flesh-coloured paint: the painted figures' skin (the palace's pediment, ch. 49)
    ("papyrus", (0.90, 0.82, 0.62)),  # papyrus sheets rolled into scrolls: the college's books (ch. 55)
    ("sand", (0.91, 0.84, 0.66)),  # fine pale sand: the college's geometry tray (ch. 55)
    ("white_paint", (0.95, 0.94, 0.90)),  # white paint on a board: a painted scene's waves, sail and temple (ch. 58)
    ("light_smoke", (0.90, 0.90, 0.89)),  # pale smoke from a wood fire: the baths' furnace chimney, thinning out as it rises; only at work (owner 2026-12-05: "jaśniejszy")
    ("skin", (0.72, 0.47, 0.33)),  # a person's sun-browned skin: face, arms, legs (the walkers, ch. 87)
    ("hair", (0.17, 0.11, 0.07)),  # a person's dark hair (the walkers, ch. 87)
    ("skin_light", (0.84, 0.62, 0.48)),  # a person's lighter skin (STYL-POSTACI ch. 12)
    ("skin_dark", (0.52, 0.33, 0.22)),  # a person's darker, weathered skin (STYL-POSTACI ch. 12)
    ("hair_brown", (0.36, 0.23, 0.13)),  # a person's brown hair (STYL-POSTACI ch. 12)
    ("hair_grey", (0.66, 0.64, 0.60)),  # an old person's grey hair (STYL-POSTACI ch. 12)
    ("wool_grey", (0.58, 0.53, 0.46)),  # undyed grey-brown wool: a poor person's clothes (STYL-POSTACI ch. 12)
    ("bread", (0.74, 0.50, 0.26)),  # a baked loaf's crust: the food vendor's basket (STYL-POSTACI ch. 12)
]
PALETTE_INDEX = {name: i for i, (name, _) in enumerate(PALETTE)}

# How thick each material is, and which parts are built to it as boards: the game's material table (R-019).
from bo_materials import BOARDS as _BOARDS, MATERIALS as _MATERIALS, THICKNESS  # noqa: E402

# Where a material of a thing may be used (owner, 2026-11-29, B-036: "define the gaps from the start"): a material
# with `only` in bo_materials.py (flowers: "plant", foods: "food") may be laid only inside a function marked
# @makes(<domain>) (a flower, a basket of produce, a fish) or while the builder shows a good or a store; anywhere else
# Builder._tag stops the export with the chain of functions, so a colour cannot be borrowed for something else.
MAKERS = {}  # domain -> set of code objects


class _Any:
    def __contains__(self, _):
        return True


_ANY = _Any()


def makes(*domains):
    def mark(fn):
        inner = fn
        while hasattr(inner, "__wrapped__"):  # under @finishing: the function itself, not the shared wrapper
            inner = inner.__wrapped__
        for d in domains:
            MAKERS.setdefault(d, set()).add(inner.__code__)
        return fn
    return mark


def made_of(b, part, fn, kinds):
    """A function whose pieces are of one kind of thing (a banner's sign: cut cloth) takes only materials of that
    kind (bo_materials.py `only`; B-036: the sign's pieces were dark wood, grain, leaves and bronze)."""
    if _MATERIALS.get(part, {}).get("only") not in kinds:
        if os.environ.get("BO_AUDIT") and b.misplaced is not None:
            b.misplaced.add(f"{part} in made_of < {fn}")
            return
        raise ValueError(f"{b.name}: {fn} takes a material of {', '.join(kinds)}, not {part} (STYL-BUDOWLI ch. 12 point 8a)")


def paint_only(b, part, fn, carved=False, clay=False):
    """A function that paints (a band on a jar, a key on a frieze) takes a coat material (B-036: the amphorae's
    frieze was painted in dark wood, their bands in red cloth); `carved`: or a stone it is cut in (a meander in
    low relief)."""
    m = _MATERIALS.get(part, {})
    if not m.get("coat") and not (carved and m.get("cls") == "masonry") and not (clay and m.get("cls") == "tile"):
        if os.environ.get("BO_AUDIT") and b.misplaced is not None:
            b.misplaced.add(f"{part} in paint < {fn}")
            return
        raise ValueError(f"{b.name}: {fn} paints in {part}, which is not a coat (bo_materials.py `coat`): use "
                         f"black_glaze, red_paint, ochre, blue_paint, plaster, black_paint (STYL-BUDOWLI ch. 12 point 8a)")


def _domain_ok(domain, depth=40):
    import sys as _sys
    codes = MAKERS.get(domain, ())
    f = _sys._getframe(2)
    chain = []
    while f is not None and depth:
        if f.f_code in codes:
            return None
        chain.append(f.f_code.co_name)
        f, depth = f.f_back, depth - 1
    return " < ".join(chain[:8])
FILL_TINT = 0.0123  # the tint of hidden filling (a mortar bed under tiles): no material, the ruin leaves it out
PALETTE_SIZE = 128  # UV0.x = (index + 0.5) / PALETTE_SIZE; 64 until 2026-11-29 (full with the materials of the R-019 audit)

FOUNDATION, WALLS, ROOF, SCAFFOLD = 0.0, 1.0 / 3.0, 2.0 / 3.0, 1.0
GROUND_COVER = 0.997  # the phase of wild grass and flowers (bo_detail.grass): after the finishing, close view only;
# the far-view check leaves it out like the scaffold (B-042)
STILL, LOOP, FLOW, ROTATE = 0.0, 0.25, 0.5, 1.0  # kinds of animated part (alpha); LOOP: a work loop's group
LOOP_FLOW = 0.375  # water carried by a work loop (a bucket's pour, its splash): moved as LOOP, drawn as FLOW
SPRAY = 0.625  # a drop of spray: flies in a loop from where water falls (Builder.spray)


def footprint(building_id):
    """(width, height) in tiles from data/building_stats.json; common housing is a 2x2 plot (S-004)."""
    if building_id == "common_housing":
        return 2, 2
    if building_id == "horse_ranch_enclosure":  # the ranch's 3x3 enclosure, its own model (bo_ranch.py)
        return 3, 3
    stats = {o["id"]: o for o in json.loads((REPO / "data" / "building_stats.json").read_text())}
    if stats[building_id]["size"].endswith("xn r"):  # boulevard, avenue: one model an ornament tile (bo_aesthetics.py)
        return 1, 1
    if stats[building_id]["size"] == "1xn":  # the wall: one model a tile, laid one by one (bo_walls.py)
        return 1, 1
    if stats[building_id]["size"] == "m":  # sheep, goats: on one meadow tile (city.h AnimalState: no tiles of their own)
        return 1, 1
    import re
    w, h = re.match(r"\s*(\d+)\s*x\s*(\d+)", stats[building_id]["size"].replace("×", "x")).groups()
    return int(w), int(h)  # the first "WxH": "3x3w" a coast yard, "4×4+ 3×3" the horse ranch (its enclosure apart)


def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    bpy.context.scene.unit_settings.system = "METRIC"


class Builder:
    """Collects the parts of one building into one mesh."""

    def __init__(self, name, width, height, detail=True):
        self.detail = detail  # False: the far view's simple shapes (LOD1)
        self.name = name
        self.width = width
        self.height = height
        self.bm = bmesh.new()
        self.uv = self.bm.loops.layers.uv.new("UVMap")
        self.pivot = self.bm.loops.layers.uv.new("Pivot")
        self.col = self.bm.loops.layers.float_color.new("Mask")
        self.solids = []  # (name, aabb, part of the house) of the building's walls and footings, in tiles
        self.roofs = []   # (part of the house, points on its slopes): a roof must not go into another part's walls
        self.roof_depth = {}  # roof index: how deep its covering reaches under the slope's line (roof_points)
        self.roof_spans = []  # (first, end) face ranges of the roofs themselves (tiles, thatch, cloth, smoke pots) and
        # of the scaffold: the faces the through-the-roof check leaves out
        self.props = []   # (name, aabb) of the things around it: jars, wood, carts
        self.earths = []  # (x0, y0, x1, y1, why) in tiles: bare ground under an open roof on purpose (earth())
        self.two_sided = set()  # faces drawn from both sides on purpose: their normals stay as built
        self.smooth = set()  # faces shaded smooth (sculpted figures, bo_sculpt.py); the rest flat, as built
        self.bodies = []  # an animal's faces each (`with b.animal():`): it falls whole and dead in a ruin (bo_collapse)

    # Props must not go into the building or into each other (the owner's rule, 2026-11-27); finish() checks.
    def solid(self, name, x0, y0, z0, x1, y1, z1, block="main"):
        self.solids.append((name, (min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1)), block))

    def mark(self):
        """Where the mesh is now (its face count): solid_since registers what was built after it."""
        return len(self.bm.faces)

    def solid_since(self, name, mark, block="main", pad=0.0):
        """A solid round everything built since `mark` but running water (a sculpted figure, a lathed bowl: their
        box from their own vertices), `pad` tiles out. For pieces no hand-written box fits (owner, 2026-11-29:
        every collision)."""
        self.bm.faces.ensure_lookup_table()
        vs = [v.co for i in range(mark, len(self.bm.faces)) for v in self.bm.faces[i].verts
              if self.bm.faces[i].loops[0][self.col][3] < 0.45 or self.bm.faces[i].loops[0][self.col][3] > 0.7]
        if not vs:
            return
        self.solid(name, min(v.x for v in vs) - pad, min(-v.y for v in vs) - pad, min(v.z for v in vs),
                   max(v.x for v in vs) + pad, max(-v.y for v in vs) + pad, max(v.z for v in vs), block=block)

    def roof_points(self, block, points, depth=0.0):
        """Points on a roof's slopes (tiles): no other part's walls and no prop may hold one (check_props); the
        roof's volume, their box 20 cm out, holds its own pieces for the collision audit (uncovered). `depth`
        (tiles): how far under the slope's line the roof's covering reaches (a pan tile's trough, 11 cm): nothing
        under the roof may reach higher than that (_through_roof; owner 2026-11-30, the beams and the walls' tops
        showing in every trough)."""
        self.roofs.append((block, points))
        self.roof_depth[len(self.roofs) - 1] = depth

    def roof_span(self, first, roofs_before=None):
        """The faces built since `first` (mark()) are the roof's own registered since `roofs_before` (len(roofs)):
        _through_roof skips them against that roof only, a roof's tiles still may not come out through another
        roof (owner 2026-11-30: the upper storeys' roofs through the lower). With no roof of its own (an
        ornament on a roof, a smoke pot, the scaffold) they are skipped against every roof."""
        own = set(range(roofs_before, len(self.roofs))) if roofs_before is not None else set()
        own = {k for k in own if len(self.roofs[k][1]) >= 20}
        self.roof_spans.append((first, self.mark(), own or None))

    def roof_surface(self, fn, nu, nv, part, block="main", **kw):
        """A roof of cloth or hides as a grid surface (surface()): its points registered as the roof's slope (3 cm
        out, as tiled_roof's) and its faces as the roof's own, so nothing under it may come out through it."""
        first, before = self.mark(), len(self.roofs)
        faces = self.surface(fn, nu, nv, part, **kw)
        self.roof_points(block, [(q[0], q[1], q[2] + 0.03 * M) for q in
                                 (fn(i / nu, j / nv) for i in range(nu + 1) for j in range(nv + 1))])
        self.roof_span(first, before)
        return faces

    def prop(self, name, x0, y0, z0, x1, y1, z1):
        self.props.append((name, (min(x0, x1), min(y0, y1), min(z0, z1), max(x0, x1), max(y0, y1), max(z0, z1))))

    def check_props(self, eps=0.004):
        def hit(a, b):
            return all(a[i] < b[i + 3] - eps and b[i] < a[i + 3] - eps for i in range(3))
        bad = []
        for i, (pn, pa) in enumerate(self.props):
            if pa[0] < -eps or pa[1] < -self.water_north - eps or pa[3] > self.width + eps or pa[4] > self.height + eps:
                bad.append(f"{pn} leaves the plot")
            for sn, sa, _ in self.solids:
                if hit(pa, sa):
                    bad.append(f"{pn} goes into {sn}")
            for qn, qa in self.props[i + 1:]:
                if hit(pa, qa):
                    bad.append(f"{pn} goes into {qn}")
        e = 0.006  # a roof of one part must not pass through the walls of another (the owner's rule, 2026-11-28)
        for block, pts in self.roofs:
            for sn, sa, sb in self.solids:
                if sb == block:
                    continue
                for p in pts:
                    if all(sa[i] + e < p[i] < sa[i + 3] - e for i in range(3)):
                        bad.append(f"the roof of {block} goes into the {sn} of {sb} at {tuple(round(v, 3) for v in p)}")
                        break
            for pn, pa in self.props:  # a prop does not go through a roof (owner, 2026-11-29: every collision)
                if pn == block:  # an awning's own box holds its own cloth
                    continue
                for p in pts:
                    if all(pa[i] + e < p[i] < pa[i + 3] - e for i in range(3)):
                        bad.append(f"{pn} goes into the roof of {block} at {tuple(round(v, 3) for v in p)}")
                        break
        bad += self._through_roof()
        bad += self._fill_seen()
        bad += self._unsupported()
        if bad:
            raise ValueError(self.name + ": " + "; ".join(bad))

    def _fill_seen(self, step=0.03 * M):
        """The hidden filling (FILL_TINT: the mortar beds under the tiles) is not seen from above (owner
        2026-11-30: "patrz od góry", the beds showed as holes in the tiles; STYL-BUDOWLI ch. 3 point 4b): rays
        straight down on a 3 cm grid over the plot, the first face hit is never a filling. The close view only
        (the far view has no beds); the scaffold left out."""
        if not self.detail:
            return []
        from mathutils.bvhtree import BVHTree
        from mathutils import Vector
        skip = set()
        for a, b_, own in self.roof_spans:
            if own is None:
                skip.update(range(a, b_))
        self.bm.faces.ensure_lookup_table()
        if not any(abs(f.loops[0][self.uv].uv[1] - FILL_TINT) < 1e-4 for f in self.bm.faces):
            return []
        tree = BVHTree.FromBMesh(self.bm)
        seen, where = 0, None
        nx, ny = int(self.width / step), int(self.height / step)
        for i in range(nx + 1):
            for j in range(ny + 1):
                x, y = i * step, j * step
                origin = Vector((x, -y, 40.0))
                for _ in range(4):  # through the scaffold's faces, which stand only while it goes up
                    loc, _n, idx, _d = tree.ray_cast(origin, Vector((0, 0, -1)), 100.0)
                    if idx is None or idx not in skip:
                        break
                    origin = loc - Vector((0, 0, 1e-4))
                if idx is not None and idx not in skip and \
                        abs(self.bm.faces[idx].loops[0][self.uv].uv[1] - FILL_TINT) < 1e-4:
                    seen += 1
                    where = where or (round(x / M, 2), round(y / M, 2), round(loc.z / M, 2))
        return [f"the filling under the tiles shows from above at {seen} points, e.g. at {where}"] if seen else []

    def _through_roof(self, tol=0.03 * M):
        """Nothing under a roof comes out through it (owner, 2026-11-30: "aby nie przebijał przez niego spód", and
        "ta sama zasada przechodzi również na wszystkie inne dachy budynku"; STYL-BUDOWLI ch. 3 point 4a): a face of
        the model, not of a roof itself (roof_spans: tiles, thatch, cloth, smoke pots, the scaffold), with corners
        within a roof's plan both more than `tol` under its slope and more than `tol` over it is an error; a thing
        standing on the slope (all its corners over it) is not. The slope's height at a corner from the four
        nearest points of the roof's sampled slope (roof_points, 3 cm out along their normal), weighted by
        distance; a corner is within the plan when the nearest sample is closer than 3/4 of their spacing."""
        from mathutils import kdtree
        roofs = []
        for ri, (block, pts) in enumerate(self.roofs):
            if len(pts) < 20:
                continue
            kd = kdtree.KDTree(len(pts))
            for k, p in enumerate(pts):
                kd.insert((p[0], p[1], 0.0), k)
            kd.balance()
            gaps = sorted(kd.find_n((p[0], p[1], 0.0), 2)[1][2] for p in pts)
            reach = 0.75 * max(gaps[len(gaps) // 2], 1e-4)
            xs, ys = [p[0] for p in pts], [p[1] for p in pts]
            roofs.append((ri, block, pts, kd, reach, min(xs) - reach, max(xs) + reach, min(ys) - reach, max(ys) + reach))
        if not roofs:
            return []
        skip, own_of = set(), {}  # skipped against every roof; skipped against their own roof only
        for a, b_, own in self.roof_spans:
            if own is None:
                skip.update(range(a, b_))
            else:
                for fi in range(a, b_):
                    own_of.setdefault(fi, set()).update(own)
        name_of = {i: n for i, (n, _) in enumerate(PALETTE)}
        self.bm.faces.ensure_lookup_table()
        found = {}
        for fi, f in enumerate(self.bm.faces):  # in the order built (mark() counts them so)
            if fi in skip:
                continue
            cos = [(v.co.x, -v.co.y, v.co.z) for v in f.verts]
            fx0, fx1 = min(c[0] for c in cos), max(c[0] for c in cos)
            fy0, fy1 = min(c[1] for c in cos), max(c[1] for c in cos)
            for ri, block, pts, kd, reach, x0, x1, y0, y1 in roofs:
                if fx1 < x0 or fx0 > x1 or fy1 < y0 or fy0 > y1 or ri in own_of.get(fi, ()):
                    continue
                deep = self.roof_depth.get(ri, 0.0)  # under tiles: as low as their troughs' bottoms
                over = under = None
                for x, y, z in cos:
                    near = kd.find_n((x, y, 0.0), 4)
                    if not near or near[0][2] > reach:
                        continue
                    nx_, ny_ = [pts[k][0] for _, k, _ in near], [pts[k][1] for _, k, _ in near]
                    e = 0.02 * reach
                    if not (min(nx_) - e <= x <= max(nx_) + e and min(ny_) - e <= y <= max(ny_) + e):
                        continue  # at the roof's edge (its samples all on one side): past it, not under it
                    w = [1.0 / max(1e-6, d) for _, _, d in near]
                    zr = sum(wi * pts[k][2] for wi, (_, k, _) in zip(w, near)) / sum(w) - 0.03 * M
                    if z > zr - deep + (0.015 * M if deep else tol):  # touching a trough's bottom is not out
                        over = (x, y, z, zr - deep)
                    elif z < zr - deep - tol:
                        under = True
                if over and under:
                    key = (block, name_of.get(int(f.loops[0][self.uv].uv[0] * PALETTE_SIZE), "?"))
                    found.setdefault(key, [0, over])[0] += 1
        out = [f"{n} {part} face(s) come out through the roof of {block}, e.g. at "
               f"{(round(o[0] / M, 2), round(o[1] / M, 2), round(o[2] / M, 2))} (the slope at {round(o[3] / M, 2)})"
               for (block, part), (n, o) in sorted(found.items())]
        # Two roofs may not cut through each other (owner 2026-11-30: the upper storeys' and the wings' roofs
        # through the main roof and its eaves through them): a roof's own corners within another's plan all on
        # one side of it, over it (an eave over a lower roof) or under it (a lower roof under an eave), never both.
        verts_of = {}
        for fi, f in enumerate(self.bm.faces):
            for ri in own_of.get(fi, ()):
                vs = verts_of.setdefault(ri, {})
                for v in f.verts:
                    vs[v.index if v.index >= 0 else id(v)] = (v.co.x, -v.co.y, v.co.z)
        for ri_a, vs in sorted(verts_of.items()):
            for ri, block, pts, kd, reach, x0, x1, y0, y1 in roofs:
                if ri == ri_a:
                    continue
                over = under = 0
                where = None
                for x, y, z in vs.values():
                    if not (x0 < x < x1 and y0 < y < y1):
                        continue
                    near = kd.find_n((x, y, 0.0), 4)
                    if not near or near[0][2] > reach:
                        continue
                    nx_, ny_ = [pts[k][0] for _, k, _ in near], [pts[k][1] for _, k, _ in near]
                    e = 0.02 * reach
                    if not (min(nx_) - e <= x <= max(nx_) + e and min(ny_) - e <= y <= max(ny_) + e):
                        continue
                    w = [1.0 / max(1e-6, d) for _, _, d in near]
                    zr = sum(wi * pts[k][2] for wi, (_, k, _) in zip(w, near)) / sum(w) - 0.03 * M
                    if z > zr + tol:
                        over += 1
                        if where is None or z - zr > where[2] - where[3]:
                            where = (x, y, z, zr)
                    elif z < zr - tol:
                        under += 1
                if over >= 3 and under >= 3:
                    out.append(f"the roof of {self.roofs[ri_a][0]} cuts through the roof of {block}: {over} corners "
                               f"over it, {under} under it, e.g. at {(round(where[0] / M, 2), round(where[1] / M, 2), round(where[2] / M, 2))} "
                               f"(its slope at {round(where[3] / M, 2)})")
        return out

    def _unsupported(self, tol=0.0125):
        """Nothing floats (the owner's rule, 2026-11-28, R-018 point 7; the flat's wings hung 30 cm over the
        ground and no check saw it). A solid stands on the ground or bears on another solid under it (the
        other's height range takes its foot, their plans overlap). A prop stands on the ground or touches,
        within `tol` (tiles, 2.5 cm), a solid or a prop that is itself held: it may sit on it, lean on it or
        hang from it."""
        def plan(a, b):
            return all(a[i] < b[i + 3] - 0.002 and b[i] < a[i + 3] - 0.002 for i in range(2))
        def touch(a, b):
            return all(a[i] <= b[i + 3] + tol and b[i] <= a[i + 3] + tol for i in range(3))
        bad = []
        for i, (sn, sa, sb) in enumerate(self.solids):
            if sa[2] <= tol:
                continue
            if not any(j != i and plan(sa, o) and o[2] - tol <= sa[2] <= o[5] + tol for j, (_, o, _) in enumerate(self.solids)):
                bad.append(f"the {sn} of {sb} floats: nothing under it at {round(sa[2] / M, 2)} m")
        held = [pa[2] <= tol or any(touch(pa, o) for _, o, _ in self.solids) for _, pa in self.props]
        changed = True
        while changed:
            changed = False
            for i, (_, pa) in enumerate(self.props):
                if not held[i] and any(held[j] and touch(pa, qa) for j, (_, qa) in enumerate(self.props) if j != i):
                    held[i] = changed = True
        bad += [f"{pn} floats: it touches nothing that stands" for (pn, _), h in zip(self.props, held) if not h]
        return bad

    # A good the house keeps (data.h HouseGood): its props show only while the house holds it. Stored in UV1.x as
    # -1 - index (the pivot of animated parts is >= 0), read by building.gdshader.
    GOODS = {"food": 0, "fleece": 1, "olive_oil": 2, "wine": 3,
             # a stall's goods (boot.gd stall_goods, from its stall_units): armour, horses, each food on its own
             "armor": 4, "horses": 5, "wheat": 6, "carrots": 7, "onions": 8, "cheese": 9, "fish": 10, "urchins": 11,
             "pork": 12, "meat": 13, "oranges": 14, "chariot": 15}
    good = None
    # A storage building's slot (granary: 8 bins): (slot, food, load) tags a prop that shows while that slot
    # holds that food with at least that many loads: UV2.x = -(1000 + slot*100 + food*10 + load), read by
    # building.gdshader with the instance's `store`. The code is -(1000 + slot*1000 + good*10 + load): the good's
    # index in boot.gd STORE_GOODS (the granary's foods, then the storehouse's goods), 99 = whatever the slot holds
    # (coloured by it; the far view).
    store = None
    # A work loop (R-020, bo_loop.py): the group (1, 2, ...) a part moves with, its transform per frame baked into
    # <model>_loop.bin; UV2.x = the group, the alpha LOOP. `loop_anim` = (seconds, fn(t) -> {group: Matrix}).
    loop = None
    loop_anim = None

    # The order of building (owner, 2026-11-28: realistic): footing, walls course by course, floors, the roof's
    # frame, its bed and tiles row by row from the eaves, the ridge; only then the joinery, the chimney, and
    # last what the family brings and grows: goods, pots, flowers, the story's things. Those (marked by
    # bo_detail.finishing) come in the last 2.5 % of the building time, in their own order.
    finishing = 0

    def _tag(self, faces, part, stage, plaster, loose, anim, pivot, tint=0.5):
        if self.finishing and stage < 0.999 and stage != GROUND_COVER:  # wild grass keeps its own phase (B-042)
            stage = 0.975 + 0.02 * min(max((stage - 0.8) / 0.2, 0.0), 1.0)
        if self.good is not None and pivot == (0, 0):
            pivot = (-1.0 - self.GOODS[self.good], 0.0)
        if self.loop is not None:
            anim, pivot = LOOP, (float(self.loop), 0.0)
        if self.store is not None:
            slot, food, load = self.store
            pivot = (-(1000.0 + slot * 1000 + food * 10 + load), 0.0)
        only = _MATERIALS[part].get("only")
        if only and only not in self.domains and only not in self._good_domains():
            chain = _domain_ok(only)
            if chain is not None and os.environ.get("BO_AUDIT"):
                self.misplaced.add(f"{part} in {chain}")
            elif chain is not None:
                raise ValueError(f"{self.name}: {part} is a material of a {only} (bo_materials.py `only`), used in "
                                 f"{chain}: mark the function @makes(\"{only}\") if it makes one, else give the "
                                 f"piece the material of what it is (STYL-BUDOWLI ch. 12 point 8a)")
        u = (PALETTE_INDEX[part] + 0.5) / PALETTE_SIZE
        for f in faces:
            for loop in f.loops:
                loop[self.uv].uv = (u, tint)
                loop[self.pivot].uv = pivot
                loop[self.col] = (stage, 1.0 if plaster else 0.0, 1.0 if loose else 0.0, anim)

    BOARDS = _BOARDS  # parts built to their THICKNESS (bo_materials.py: wood, stone, brick; not the coats)

    def _board(self, part, sizes):
        """A board (of wood, of stone, a brick) thinner than its material (THICKNESS) gets its thickness: the one
        thin size grows to it, about the same middle. A rod (two thin sizes: a peg, a rung, a thread) stays."""
        if part not in self.BOARDS:
            return sizes, [0.0, 0.0, 0.0]
        want = THICKNESS[part] * M
        # A brick or a stone a little under its size (the joint taken off) stays: only a slab clearly too thin
        # for its material grows (below 75 %); a board of wood grows whenever it is thinner.
        below = want * (0.75 if _MATERIALS[part]["cls"] == "masonry" else 1.0)
        thin = [i for i in range(3) if abs(sizes[i]) < below]
        if len(thin) != 1 or min(abs(sizes[i]) for i in range(3) if i != thin[0]) < 2 * want:
            return sizes, [0.0, 0.0, 0.0]
        i = thin[0]
        grown = list(sizes)
        grown[i] = want if sizes[i] >= 0 else -want
        shift = [0.0, 0.0, 0.0]
        shift[i] = -(grown[i] - sizes[i]) / 2
        return grown, shift

    def box(self, x, y, z, sx, sy, sz, part, stage=WALLS, plaster=False, loose=False, anim=STILL, pivot=(0, 0),
            tint=0.5):
        """An axis-aligned box: (x, y) its north-west corner in tiles from the footprint's corner (y grows
        south), z its bottom; sizes in tiles."""
        (sx, sy, sz), d = self._board(part, (sx, sy, sz))
        x, y, z = x + d[0], y + d[1], z + d[2]
        verts = [self.bm.verts.new((x + dx * sx, -(y + dy * sy), z + dz * sz))
                 for dz in (0, 1) for dy in (0, 1) for dx in (0, 1)]
        idx = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        faces = [self.bm.faces.new([verts[i] for i in q]) for q in idx]
        self._tag(faces, part, stage, plaster, loose, anim, pivot, tint)
        return faces

    def cbox(self, x, y, z, sx, sy, sz, chamfer, part, stage=WALLS, plaster=False, tint=0.5):
        """An axis-aligned box with its edges chamfered by `chamfer` (tiles): a brick or a stone block that
        catches the light on its edges. 26 faces."""
        (sx, sy, sz), d = self._board(part, (sx, sy, sz))
        x, y, z = x + d[0], y + d[1], z + d[2]
        c = min(chamfer, sx / 3, sy / 3, sz / 3)
        hx, hy, hz = sx / 2, sy / 2, sz / 2
        cx, cy, cz = x + hx, y + hy, z + hz
        verts = {}
        for s_x in (-1, 1):
            for s_y in (-1, 1):
                for s_z in (-1, 1):
                    k = (s_x, s_y, s_z)
                    verts[k] = [self.bm.verts.new(self._b((cx + s_x * hx, cy + s_y * (hy - c), cz + s_z * (hz - c)))),
                                self.bm.verts.new(self._b((cx + s_x * (hx - c), cy + s_y * hy, cz + s_z * (hz - c)))),
                                self.bm.verts.new(self._b((cx + s_x * (hx - c), cy + s_y * (hy - c), cz + s_z * hz)))]
        faces = []
        order = {0: [(-1, -1), (1, -1), (1, 1), (-1, 1)]}
        for axis in range(3):  # the six main faces
            for sgn in (-1, 1):
                quad = []
                for a, b2 in order[0]:
                    k = [0, 0, 0]
                    k[axis] = sgn
                    others = [i for i in range(3) if i != axis]
                    k[others[0]], k[others[1]] = a, b2
                    quad.append(verts[tuple(k)][axis])
                faces.append(self.bm.faces.new(quad))
        for a1 in range(3):  # the twelve chamfers along the edges
            for a2 in range(a1 + 1, 3):
                free = 3 - a1 - a2
                for s1 in (-1, 1):
                    for s2 in (-1, 1):
                        k0 = [0, 0, 0]; k1 = [0, 0, 0]
                        k0[a1] = k1[a1] = s1
                        k0[a2] = k1[a2] = s2
                        k0[free], k1[free] = -1, 1
                        faces.append(self.bm.faces.new((verts[tuple(k0)][a1], verts[tuple(k0)][a2], verts[tuple(k1)][a2],
                                                        verts[tuple(k1)][a1])))
        for k, (fx, fy, fz) in verts.items():  # the eight corners
            faces.append(self.bm.faces.new((fx, fy, fz)))
        self._tag(faces, part, stage, plaster, False, STILL, (0, 0), tint)
        return faces

    def shell(self, start, end, radius, thick, up, part, sides=10, stage=ROOF, tint=0.5, hollow_up=False):
        """A curved tile with its thickness: a half pipe from `start` to `end` (tiles), closed on every side.
        `up` the side its round back faces; `hollow_up` turns it into a trough (a pan tile)."""
        import mathutils
        a = mathutils.Vector(start)
        e = mathutils.Vector(end)
        axis = (e - a).normalized()
        u = mathutils.Vector(up)
        u = (u - axis * u.dot(axis)).normalized()
        if hollow_up:
            u = -u
        side = axis.cross(u)
        def ring(p, r):
            return [self.bm.verts.new(self._b(p + side * (r * math.cos(math.pi * i / sides)) +
                                               u * (r * math.sin(math.pi * i / sides)))) for i in range(sides + 1)]
        oa, ia = ring(a, radius), ring(a, radius - thick)
        oe, ie = ring(e, radius), ring(e, radius - thick)
        faces = []
        for i in range(sides):
            faces.append(self.bm.faces.new((oa[i], oe[i], oe[i + 1], oa[i + 1])))   # the outer face
            faces.append(self.bm.faces.new((ia[i], ia[i + 1], ie[i + 1], ie[i])))   # the inner face
            faces.append(self.bm.faces.new((oa[i], oa[i + 1], ia[i + 1], ia[i])))   # the end at start
            faces.append(self.bm.faces.new((oe[i], ie[i], ie[i + 1], oe[i + 1])))   # the end at end
        for j in (0, sides):  # the two long edges
            faces.append(self.bm.faces.new((oa[j], ia[j], ie[j], oe[j])))
        self._tag(faces, part, stage, False, False, STILL, (0, 0), tint)
        return faces

    def obox(self, center, ax, ay, az, part, stage=WALLS, plaster=False, loose=False, tint=0.5):
        """A box of any orientation: `center` (x, y, z) in tiles (y grows south), `ax`, `ay`, `az` its half-axis
        vectors in the same frame (their lengths are the half sizes)."""
        if part in self.BOARDS:  # a board gets its thickness along its thinnest axis
            axes = [ax, ay, az]
            lens = [math.sqrt(sum(c * c for c in a)) for a in axes]
            grown, _ = self._board(part, [2 * l for l in lens])
            axes = [tuple(c * (grown[i] / 2) / lens[i] for c in axes[i]) if lens[i] > 1e-9 else axes[i] for i in range(3)]
            ax, ay, az = axes
        cx, cy, cz = center
        verts = []
        for dz in (-1, 1):
            for dy in (-1, 1):
                for dx in (-1, 1):
                    x = cx + dx * ax[0] + dy * ay[0] + dz * az[0]
                    y = cy + dx * ax[1] + dy * ay[1] + dz * az[1]
                    z = cz + dx * ax[2] + dy * ay[2] + dz * az[2]
                    verts.append(self.bm.verts.new((x, -y, z)))
        idx = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        faces = [self.bm.faces.new([verts[i] for i in q]) for q in idx]
        self._tag(faces, part, stage, plaster, loose, STILL, (0, 0), tint)
        return faces

    def hexa(self, corners, part, stage=WALLS, tint=0.5):
        """A six-sided block through eight corners (tiles, y grows south), in obox's order: the bottom four then
        the top four, each (y-, x-), (y-, x+), (y+, x-), (y+, x+). Its faces follow a curve where boxes would step
        (a bridge's deck and its arch, bo_crossing.py)."""
        verts = [self.bm.verts.new((x, -y, z)) for x, y, z in corners]
        idx = [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]
        faces = [self.bm.faces.new([verts[i] for i in q]) for q in idx]
        self._tag(faces, part, stage, False, False, STILL, (0, 0), tint)
        return faces

    def half_tube(self, start, end, radius, up, part, sides=4, stage=ROOF, tint=0.5, two_sided=False):
        """A half cylinder from `start` to `end` (tiles), its round side towards `up` (a cover tile)."""
        import mathutils
        a = mathutils.Vector(start)
        e = mathutils.Vector(end)
        axis = (e - a).normalized()
        u = mathutils.Vector(up)
        u = (u - axis * u.dot(axis)).normalized()
        side = axis.cross(u)
        rings = []
        for p in (a, e):
            ring = []
            for i in range(sides + 1):
                t = math.pi * i / sides
                q = p + side * (radius * math.cos(t)) + u * (radius * math.sin(t))
                ring.append(self.bm.verts.new((q.x, -q.y, q.z)))
            rings.append(ring)
        faces = [self.bm.faces.new((rings[0][i], rings[0][i + 1], rings[1][i + 1], rings[1][i])) for i in range(sides)]
        if two_sided:  # a trough seen from inside (a pan tile): both windings, normals kept as built
            back = [self.bm.faces.new([self.bm.verts.new(v.co) for v in reversed(f.verts)]) for f in faces]
            faces += back
            self.two_sided.update(faces)
        self._tag(faces, part, stage, False, False, STILL, (0, 0), tint)
        return faces

    def lathe(self, cx, cy, z, profile, part, sides=28, stage=WALLS, tint=0.5, top=None, shape=None, smooth=0):
        """A closed body of revolution about the vertical through (cx, cy): `profile` (radius, height) from the
        bottom up, in tiles; the bottom is capped, the top capped with `top` (a part) or left to the profile."""
        if smooth and len(profile) >= 3:  # Catmull-Rom through the control points: a smooth body
            pts = [profile[0]] + list(profile) + [profile[-1]]
            dense = []
            for k in range(1, len(pts) - 2):
                p0, p1, p2, p3 = pts[k - 1], pts[k], pts[k + 1], pts[k + 2]
                for s in range(smooth):
                    f = s / smooth
                    dense.append(tuple(0.5 * ((2 * p1[i]) + (-p0[i] + p2[i]) * f + (2 * p0[i] - 5 * p1[i] + 4 * p2[i] - p3[i]) * f * f +
                                              (-p0[i] + 3 * p1[i] - 3 * p2[i] + p3[i]) * f ** 3) for i in range(2)))
            dense.append(profile[-1])
            profile = dense
        rings = []
        for r, h in profile:
            ring = []
            for i in range(sides):
                a = 2 * math.pi * i / sides
                rr = r * (shape(a) if shape else 1.0)  # e.g. a column's flutes
                ring.append(self.bm.verts.new((cx + rr * math.cos(a), -(cy + rr * math.sin(a)), z + h)))
            rings.append(ring)
        faces = []
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                faces.append(self.bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i])))
        faces.append(self.bm.faces.new(list(reversed(rings[0]))))
        self._tag(faces, part, stage, False, False, STILL, (0, 0), tint)
        cap = self.bm.faces.new(rings[-1])
        self._tag([cap], top or part, stage, False, False, STILL, (0, 0), tint)
        return faces

    def water(self, faces, along=None, total=0.0, pool=None, drop=False):
        """Mark `faces` as running water (FLOW: building.gdshader shows them only while the building works and
        runs them in a loop; the viewer the same). Two kinds, read back as the shader reads them (glTF flips V):
          a stream (a jet, a spill, a pour): `along(x, y, z)` (tiles, y south) gives the seconds since the water
            at that point left its spout (free flight, bo_fountain.flight); UV.y = 2 + that (read -1 - it), the
            mask's G = its whole flight / 8 (under 0.5: G over 0.5 means plaster);
          a pool's face: `pool` = (centre (x, y tiles), n, radius m, angle rad): ripples spread from n points
            evenly round the centre at that radius from that angle (where the streams fall in); the Pivot layer
            the centre, UV.y = 10 + n + radius / 4 (read -9 - it), G = angle / 2pi x 0.49;
          a drop (`drop`): white foam, as the spray's drops (UV.y 30.5), its flight given by the work loop.
        Inside a work loop (Builder.loop set) the water is LOOP_FLOW: its group's transform moves it (UV2.x the
        group, so no pool there) and it is drawn as running water (a farm's well sweep pouring, R-020)."""
        kind = FLOW
        if self.loop is not None:
            assert pool is None, "a pool's centre and a loop's group share UV2: no pool inside a work loop"
            kind = LOOP_FLOW
        for f in faces:
            for loop in f.loops:
                c = loop[self.col]
                if along is not None:
                    co = loop.vert.co
                    loop[self.uv].uv = (loop[self.uv].uv[0], 2.0 + along(co.x, -co.y, co.z))
                    g = min(total / 8.0, 0.49)
                elif pool is not None:
                    centre, n, radius, angle = pool
                    loop[self.pivot].uv = centre
                    loop[self.uv].uv = (loop[self.uv].uv[0], 10.0 + n + min(radius, 3.99) / 4.0)
                    g = (angle / (2 * math.pi)) % 1.0 * 0.49
                elif drop:
                    loop[self.uv].uv = (loop[self.uv].uv[0], 30.5)
                    g = 0.0
                else:
                    g = c[1]
                loop[self.col] = (c[0], g, c[2], kind)
        return faces

    def spray(self, at, rng, n=10, size=0.007, up=(0.5, 1.1), out=(0.15, 0.45)):
        """Light spray where water falls (owner, 2026-11-28): n drops at `at` (tiles), each a tiny closed body
        that the shader throws up and out in free flight and lets fall back, again and again (building.gdshader,
        SPRAY): its velocity in m/s, across in the Pivot layer (x, y south; V flipped by glTF), up in the mask's
        G / 8, its phase in UV.y as 30 + phase (read -29 - it). Each drop its own speed and direction."""
        faces = []
        for _ in range(n):
            a = rng.uniform(0, 2 * math.pi)
            h, vz = rng.uniform(*out), rng.uniform(*up)
            phase = rng.random()
            r = size * M * rng.uniform(0.7, 1.3)
            c = (at[0], -at[1], at[2])
            vs = [self.bm.verts.new((c[0] + dx * r, c[1] + dy * r, c[2] + dz * r))
                  for dx, dy, dz in ((1, 0, -0.4), (-0.5, 0.87, -0.4), (-0.5, -0.87, -0.4), (0, 0, 1))]
            fs = [self.bm.faces.new((vs[0], vs[1], vs[2])), self.bm.faces.new((vs[0], vs[3], vs[1])),
                  self.bm.faces.new((vs[1], vs[3], vs[2])), self.bm.faces.new((vs[2], vs[3], vs[0]))]
            self._tag(fs, "water", 0.99, False, False, STILL, (0, 0))
            for f in fs:
                for loop in f.loops:
                    c_ = loop[self.col]
                    loop[self.col] = (c_[0], min(vz / 8.0, 0.49), c_[2], SPRAY)
                    loop[self.uv].uv = (loop[self.uv].uv[0], 30.0 + phase)
                    loop[self.pivot].uv = (h * math.cos(a), h * math.sin(a))
            faces += fs
        return faces

    def tube_path(self, points, radius, part, sides=8, stage=WALLS, tint=0.5, caps=True):
        """A closed tube along `points` (x, y, z in tiles, y grows south): handles, ropes, branches."""
        import mathutils
        pts = [mathutils.Vector(p) for p in points]
        rings = []
        for k, p in enumerate(pts):
            d = (pts[min(k + 1, len(pts) - 1)] - pts[max(k - 1, 0)]).normalized()
            ref = mathutils.Vector((0, 0, 1)) if abs(d.z) < 0.9 else mathutils.Vector((1, 0, 0))
            u = d.cross(ref).normalized()
            v = d.cross(u).normalized()
            r = radius(k / max(len(pts) - 1, 1)) if callable(radius) else radius
            ring = []
            for i in range(sides):
                a = 2 * math.pi * i / sides
                q = p + u * (r * math.cos(a)) + v * (r * math.sin(a))
                ring.append(self.bm.verts.new((q.x, -q.y, q.z)))
            rings.append(ring)
        faces = []
        for a, b in zip(rings, rings[1:]):
            for i in range(sides):
                faces.append(self.bm.faces.new((a[i], a[(i + 1) % sides], b[(i + 1) % sides], b[i])))
        if caps:
            faces.append(self.bm.faces.new(list(reversed(rings[0]))))
            faces.append(self.bm.faces.new(rings[-1]))
        self._tag(faces, part, stage, False, False, STILL, (0, 0), tint)
        return faces

    def log(self, start, end, radius, sides=10, stage=WALLS, tint=0.5, split=None, grain_tint=0.5):
        """A log from `start` to `end` (tiles): bark round it, the cut faces in end grain; `split` "half" or
        "quarter" cuts it along its length, the split face in end grain too."""
        import mathutils
        a = mathutils.Vector(start)
        e = mathutils.Vector(end)
        d = (e - a).normalized()
        ref = mathutils.Vector((0, 0, 1)) if abs(d.z) < 0.9 else mathutils.Vector((1, 0, 0))
        u = d.cross(ref).normalized()
        v = d.cross(u).normalized()
        if v.z < 0:  # a split piece lies with its flat face down: its arc rises from the axis
            v = -v
            u = -u
        span = {None: 2 * math.pi, "half": math.pi, "quarter": math.pi / 2}[split]
        steps = sides if split is None else max(3, int(sides * span / (2 * math.pi)) + 1)
        def ring(p):
            pts = []
            for i in range(steps if split is None else steps + 1):
                ang = span * i / steps
                q = p + u * (radius * math.cos(ang)) + v * (radius * math.sin(ang))
                pts.append(self.bm.verts.new((q.x, -q.y, q.z)))
            if split is not None:
                pts.append(self.bm.verts.new((p.x, -p.y, p.z)))  # the axis: the split faces meet here
            return pts
        r0, r1 = ring(a), ring(e)
        n = len(r0)
        bark, grain = [], []
        for i in range(n):
            j = (i + 1) % n
            f = self.bm.faces.new((r0[i], r0[j], r1[j], r1[i]))
            (bark if split is None or i < n - 2 else grain).append(f)
        grain.append(self.bm.faces.new(list(reversed(r0))))
        grain.append(self.bm.faces.new(r1))
        self._tag(bark, "bark", stage, False, False, STILL, (0, 0), tint)
        self._tag(grain, "end_grain", stage, False, False, STILL, (0, 0), grain_tint)
        return bark + grain

    def surface(self, fn, nu, nv, part, stage=WALLS, tint=0.5, both=True):
        """A grid surface: fn(u, v) in 0..1 gives (x, y, z) in tiles; cloth, hides, mats. Both sides drawn."""
        grid = [[self.bm.verts.new(self._b(fn(i / nu, j / nv))) for i in range(nu + 1)] for j in range(nv + 1)]
        faces = []
        for j in range(nv):
            for i in range(nu):
                q = (grid[j][i], grid[j][i + 1], grid[j + 1][i + 1], grid[j + 1][i])
                faces.append(self.bm.faces.new(q))
        if both:
            back = [[self.bm.verts.new(v.co) for v in row] for row in grid]
            for j in range(nv):
                for i in range(nu):
                    faces.append(self.bm.faces.new((back[j][i], back[j + 1][i], back[j + 1][i + 1], back[j][i + 1])))
        self._tag(faces, part, stage, False, False, STILL, (0, 0), tint)
        self.two_sided.update(faces)
        return faces

    def strand(self, root, tip, width, part, stage=WALLS, tint=0.5):
        """A blade of straw or grass: a thin quad from `root` to `tip` (tiles), seen from both sides."""
        import mathutils
        r = mathutils.Vector(root)
        t_ = mathutils.Vector(tip)
        d = (t_ - r)
        side = d.cross(mathutils.Vector((0, 0, 1)))
        if side.length < 1e-6:
            side = mathutils.Vector((1, 0, 0))
        side = side.normalized() * (width / 2)
        pts = [r - side, r + side, t_ + side * 0.4, t_ - side * 0.4]
        vs = [self.bm.verts.new(self._b(p)) for p in pts]
        faces = [self.bm.faces.new(vs), self.bm.faces.new([self.bm.verts.new(v.co) for v in reversed(vs)])]
        self._tag(faces, part, stage, False, False, STILL, (0, 0), tint)
        self.two_sided.update(faces)
        return faces

    @staticmethod
    def _b(p):
        return (p[0], -p[1], p[2])

    def poly(self, points, part, stage=WALLS, plaster=False, tint=0.5):
        """One flat face through `points` (tiles, y grows south), e.g. a gable's triangle."""
        face = self.bm.faces.new([self.bm.verts.new((x, -y, z)) for x, y, z in points])
        self._tag([face], part, stage, plaster, False, STILL, (0, 0), tint)
        return [face]

    def prism(self, x, y, z, sx, sy, rise, part, along_x=True, hip=0.0, stage=ROOF, loose=False):
        """A pitched roof over the rectangle: ridge along x (or y), height `rise`; `hip` > 0 pulls the ridge's
        ends in (a hipped roof, 0..0.5 of the length)."""
        def p(px, py, pz):
            return self.bm.verts.new((px, -py, pz))
        if along_x:
            a = p(x, y, z); b = p(x + sx, y, z); c = p(x + sx, y + sy, z); d = p(x, y + sy, z)
            r0 = p(x + hip * sx, y + sy / 2, z + rise); r1 = p(x + sx - hip * sx, y + sy / 2, z + rise)
            quads = [(a, b, r1, r0), (c, d, r0, r1)]
            tris = [(b, c, r1), (d, a, r0)]
        else:
            a = p(x, y, z); b = p(x + sx, y, z); c = p(x + sx, y + sy, z); d = p(x, y + sy, z)
            r0 = p(x + sx / 2, y + hip * sy, z + rise); r1 = p(x + sx / 2, y + sy - hip * sy, z + rise)
            quads = [(b, c, r1, r0), (d, a, r0, r1)]
            tris = [(a, b, r0), (c, d, r1)]
        faces = [self.bm.faces.new(q) for q in quads] + [self.bm.faces.new(t) for t in tris]
        self._tag(faces, part, stage, False, loose, STILL, (0, 0))
        return faces

    def column(self, cx, cy, z, radius, height, part="stone", sides=8, stage=WALLS, anim=STILL, pivot=(0, 0),
               tint=0.5):
        """A column (or post) centred on (cx, cy)."""
        bottom = [self.bm.verts.new((cx + radius * math.cos(2 * math.pi * i / sides),
                                     -(cy + radius * math.sin(2 * math.pi * i / sides)), z)) for i in range(sides)]
        top = [self.bm.verts.new((v.co.x, v.co.y, z + height)) for v in bottom]
        faces = [self.bm.faces.new((bottom[i], bottom[(i + 1) % sides], top[(i + 1) % sides], top[i]))
                 for i in range(sides)]
        faces.append(self.bm.faces.new(list(reversed(bottom))))
        faces.append(self.bm.faces.new(top))
        self._tag(faces, part, stage, False, False, anim, pivot, tint)
        return faces

    def scaffold(self, margin=0.06, height=None, area=None, base=0.0):
        first = self.mark()
        self._scaffold(margin, height, area, base)
        self.roof_span(first)  # no roof of its own: skipped against every roof  # it stands only while the building goes up: it may pass where the roof will be

    def _scaffold(self, margin=0.06, height=None, area=None, base=0.0):
        """The scaffold while the building goes up (owner, 2026-11-28: a real one): standards at the corners and
        the middle of each side, ledgers round it every metre, a diagonal brace on each side, boards to stand on
        at each lift and a ladder at the front. Shown only until the building is done (the scaffold mask). `area`
        (x0, y0, x1, y1 in tiles) puts it round one part of the plot only (a sanctuary's temple), else round the plot;
        `base` (tiles) the floor it stands on (a terrace), `height` its top over the ground."""
        top = height if height is not None else 2.4 * M
        lo_x, lo_y, hi_x, hi_y = area if area else (0.03, 0.03, self.width - 0.03, self.height - 0.03)
        mx, my = (lo_x + hi_x) / 2, (lo_y + hi_y) / 2
        for px in (lo_x, mx, hi_x):
            for py in (lo_y, my, hi_y):
                if px == mx and py == my:
                    continue
                self.column(px, py, base, 0.022, top - base, part="wood", sides=6 if self.detail else 4, stage=SCAFFOLD)
        if not self.detail:
            return
        lift = 1.0 * M  # one metre
        k = 1
        while base + k * lift < top - 0.05:
            z = base + k * lift
            for py in (lo_y, hi_y):
                self.log((lo_x, py, z), (hi_x, py, z), 0.012, sides=5, stage=SCAFFOLD, tint=0.6)
            for px in (lo_x, hi_x):
                self.log((px, lo_y, z), (px, hi_y, z), 0.012, sides=5, stage=SCAFFOLD, tint=0.6)
            for py in (lo_y + 0.005, hi_y - 0.13):  # the boards along the front and the back
                for b in range(3):
                    self.box(lo_x + 0.02, py + b * 0.042, z + 0.012, hi_x - lo_x - 0.04, 0.038, 0.012, "wood",
                             stage=SCAFFOLD, tint=0.4 + 0.15 * b)
            k += 1
        brace_top = base + min(top - base, 2 * lift)
        for py in (lo_y, hi_y):  # a diagonal brace on each side
            self.log((lo_x, py, base + 0.02), (mx, py, brace_top), 0.01, sides=5, stage=SCAFFOLD, tint=0.4)
        for px in (lo_x, hi_x):
            self.log((px, lo_y, base + 0.02), (px, my, brace_top), 0.01, sides=5, stage=SCAFFOLD, tint=0.4)
        lx = lo_x + (hi_x - lo_x) * 0.72  # the ladder up the front
        for side in (-0.06, 0.06):
            self.log((lx + side, hi_y + 0.0, base), (lx + side, hi_y - 0.04, brace_top + 0.2), 0.008, sides=5,
                     stage=SCAFFOLD, tint=0.7)
        r = 1
        while r * 0.15 < brace_top - base:
            self.log((lx - 0.06, hi_y - 0.02 * r * 0.15 / lift, base + r * 0.15), (lx + 0.06, hi_y - 0.02 * r * 0.15 / lift, base + r * 0.15),
                     0.006, sides=4, stage=SCAFFOLD, tint=0.7)
            r += 1

    # Hand-made irregularity (owner, 2026-11-28, "Ghibli"): one smooth field bends the whole model, props and all,
    # so nothing that was clear of a wall goes into it: the building leans a little, its walls swell out at mid
    # height like a soft loaf, the roofline waves. Fixed at the ground (the plot and the footing stay), seeded by
    # the model's name, the same every run. In tiles; at most a few centimetres.
    wonk = 1.0

    def _wonk(self):
        if not self.wonk or not self.bm.verts:
            return
        # A work loop's part (bo_loop.py) is rigid: it turns or swings whole, so it does not bend with the swell.
        # Bent, its layers a few millimetres apart (a periaktos's board and the scene painted on it) crossed where
        # they were cut into vertices differently (owner 2026-12-04: "aby nie było z-przecięcia"). Each group moves
        # whole by the swell at its middle instead (self.loop_shift, which bo_loop.write puts round its frames).
        def loop_groups():
            out = {}
            for f in self.bm.faces:
                lp = f.loops[0]
                if abs(lp[self.col][3] - LOOP) < 0.01 or abs(lp[self.col][3] - LOOP_FLOW) < 0.01:
                    out.setdefault(int(round(lp[self.pivot].uv[0])), set()).update(f.verts)
            return out
        # Long flat faces (a plaster coat, a slab) get more vertices first, or they would stay flat while the
        # bricks under them bend, and the bricks would show through.
        for _ in range(4 if self.detail else 0):  # the far view keeps its budget: only the lean, no swell
            rigid = set().union(*loop_groups().values())  # found again each pass: subdividing renews every BMVert
            long_edges = [e for e in self.bm.edges if e.calc_length() > 0.3 and all(len(f.verts) == 4 for f in e.link_faces)
                          and not (e.verts[0] in rigid or e.verts[1] in rigid)]
            if not long_edges:
                break
            bmesh.ops.subdivide_edges(self.bm, edges=long_edges, cuts=1, use_grid_fill=True)
        groups = loop_groups()  # again: subdividing made new vertices
        rnd = random.Random("wonk " + self.name.replace("_lod1", ""))
        top = max(v.co.z for v in self.bm.verts) or 1.0
        lean = (rnd.uniform(-1, 1) * 0.012 * self.wonk, rnd.uniform(-1, 1) * 0.012 * self.wonk)
        swell = rnd.uniform(0.02, 0.035) * self.wonk * (1.0 if self.detail else 0.0)
        wave, ph = rnd.uniform(0.010, 0.018) * self.wonk * (1.0 if self.detail else 0.0), rnd.uniform(0, 6.28)
        cx, cy = self.width / 2, -self.height / 2
        # The lean and the swell move a vertex sideways; near the plot's edge that move fades out over a band twice
        # as wide as the largest move (B-033: held on the edge instead, every vertex pushed past it landed on one
        # plane there, and a wall of fine brick along the edge flickered brick and mortar on that plane). The fade
        # keeps the order of the vertices (no fold) and their relief (at most halved), and nothing leaves the plot.
        def move(x, y, z):
            f = min(max(z / top, 0.0), 1.0)
            bulge = swell * math.sin(math.pi * min(f * 1.3, 1.0))  # most at about two thirds of the height
            return lean[0] * z + (x - cx) * bulge, -lean[1] * z + (y - cy) * bulge, f

        moves = [move(*v.co) for v in self.bm.verts]
        band = 2.0 * max([max(abs(dx), abs(dy)) for dx, dy, _ in moves] + [1e-6])

        def moved(x, y, z, dx, dy, f):
            room_x = x if dx < 0 else self.width - x  # how far it is from the edge it moves toward
            room_y = (y + self.height) if dy < 0 else self.water_north - y
            nx = x + dx * min(max(room_x / band, 0.0), 1.0)
            ny = y + dy * min(max(room_y / band, 0.0), 1.0)
            return nx, ny, z + wave * f * f * math.sin(x * 2.1 + ph) * math.cos(y * 1.7 - ph)

        self.loop_shift = {}
        for g, vs in groups.items():  # the move of the group's middle (its box's), the same for all of it
            lo = [min(v.co[i] for v in vs) for i in range(3)]
            hi = [max(v.co[i] for v in vs) for i in range(3)]
            mx, my, mz = ((lo[i] + hi[i]) / 2 for i in range(3))
            nx, ny, nz = moved(mx, my, mz, *move(mx, my, mz))
            self.loop_shift[g] = (nx - mx, ny - my, nz - mz)
        shift = {v: self.loop_shift[g] for g, vs in groups.items() for v in vs}
        self.clamped = 0  # vertices past the plot's edge after the move: only what the model built past it (eaves)
        for v, (dx, dy, f) in zip(self.bm.verts, moves):
            x, y, z = v.co
            if v in shift:
                nx, ny, nz = x + shift[v][0], y + shift[v][1], z + shift[v][2]
            else:
                nx, ny, nz = moved(x, y, z, dx, dy, f)
            self.clamped += (not -1e-6 <= nx <= self.width + 1e-6) or (not -self.height - 1e-6 <= ny <= self.water_north + 1e-6)
            v.co.x = min(max(nx, 0.0), self.width)
            v.co.y = min(max(ny, -self.height), self.water_north)
            v.co.z = nz

    # How far (tiles) a coast building reaches north over the water (its water side, placement.cpp place_on_coast):
    # props and the hand-drawn swell may go there (the fishery's jetty and boat; check_models.py WATER_SIDE).
    water_north = 0.0
    mirror = False  # the house built the other way round (a story's variant, bo_story.py)

    def _mirror(self):
        if not self.mirror:
            return
        for v in self.bm.verts:  # the windings flip with it: finish() recalculates the normals, and the faces
            v.co.x = self.width - v.co.x  # seen from both sides have both windings anyway

    def uncovered(self, tol=0.02, where=None):
        """The pieces of the model no collision box holds (owner, 2026-11-29: "check the buildings have all their
        collisions"): each connected piece (its bounding box, tiles) that meets no prop's and no solid's box, by
        part. Not counted: the scaffold, a good's or a store's props (shown by the game's state), a work loop's
        parts (bo_loop.check), water. Returns {part: count}."""
        import bo_collapse as C
        name_of = {i: n for i, (n, _) in enumerate(PALETTE)}
        boxes = [o for _, o in self.props] + [o for _, o, _ in self.solids]
        for _, pts in self.roofs:  # a roof's volume holds its tiles, ridge, antefixes, smoke pot
            boxes.append(tuple(min(p[i] for p in pts) - 0.1 for i in range(3)) + tuple(max(p[i] for p in pts) + 0.1
                                                                                     for i in range(3)))
        out = {}
        for faces in C._islands(self.bm):
            lp = faces[0].loops[0]
            c = lp[self.col]
            if c[0] > 0.995 or lp[self.pivot].uv[0] < -0.5 or c[3] > 0.2:
                continue
            part = name_of.get(int(lp[self.uv].uv[0] * PALETTE_SIZE), "?")
            if part == "water":
                continue
            vs = [v.co for f in faces for v in f.verts]
            lo = (min(v.x for v in vs), min(-v.y for v in vs), min(v.z for v in vs))
            hi = (max(v.x for v in vs), max(-v.y for v in vs), max(v.z for v in vs))
            if not any(lo[i] <= o[i + 3] + tol and o[i] - tol <= hi[i] for o in boxes for i in (0,)) or not any(
                    all(lo[i] <= o[i + 3] + tol and o[i] - tol <= hi[i] for i in range(3)) for o in boxes):
                out[part] = out.get(part, 0) + 1
                if where is not None:
                    where.setdefault(part, []).append(tuple(round((lo[i] + hi[i]) / 2 / M, 2) for i in range(3))
                                                      + (round((hi[2] - lo[2]) / M, 2),))
        return out

    store_good = True  # False while `store` holds no good (a farm's plot: its crop's stage)

    def _good_domains(self):
        """What a good or a store's slot being shown is made of (bo_materials.GOOD_DOMAINS): the fleece in a bay is
        wool, a ham on a stall is food on straw; a slot of any good (code 99, the far view) may be anything."""
        import bo_materials as _M
        name = self.good
        if self.store is not None and not self.store_good:
            return ()
        if self.store is not None:
            import bo_goods as _G
            food = self.store[1]
            name = _G.STORE_GOODS[food] if 0 <= food < len(_G.STORE_GOODS) else None
            if name is None:
                return _ANY
        if name is None:
            return ()
        return _M.GOOD_DOMAINS.get(name, _ANY)

    misplaced = None  # BO_AUDIT: the uses of a thing's material outside its domain, instead of stopping
    domains = frozenset()  # what the pieces being built are, set by `making` (bo_materials.py `only`)

    def animal(self):
        """`with b.animal():` the faces built inside are one animal: in a collapse it falls whole and lies dead
        (bo_collapse.ruin; owner 2026-12-02: "zwierzęta mają po prostu padać martwe", the horse broke like china)."""
        import contextlib
        b = self

        @contextlib.contextmanager
        def ctx():
            before = set(b.bm.faces)
            try:
                yield
            finally:
                b.bodies.append({f for f in b.bm.faces if f not in before})
        return ctx()

    def making(self, *domains):
        """`with b.making("food"):` the pieces built inside are of a food (a cake, guts in a basket): the inline
        form of @makes for a few lines inside a bigger function."""
        import contextlib
        b = self

        @contextlib.contextmanager
        def ctx():
            old = b.domains
            b.domains = old | set(domains)
            try:
                yield
            finally:
                b.domains = old
        return ctx()

    def raised(self, h):
        """Everything built inside the block stands `h` tiles higher (owner 2026-12-01: a floor under an open roof):
        its faces, its props, its solids and its roof points move up together, so a workshop's things are built
        from the ground up as before and set on the floor laid after (bare_ground). The work loop's pivots are the
        caller's to lift."""
        import contextlib
        b = self

        @contextlib.contextmanager
        def ctx():
            f0, p0, s0, r0 = len(b.bm.faces), len(b.props), len(b.solids), len(b.roofs)
            yield
            b.bm.faces.ensure_lookup_table()
            for v in {v for k in range(f0, len(b.bm.faces)) for v in b.bm.faces[k].verts}:
                v.co.z += h
            b.props[p0:] = [(n, (a[0], a[1], a[2] + h, a[3], a[4], a[5] + h)) for n, a in b.props[p0:]]
            b.solids[s0:] = [(n, (a[0], a[1], a[2] + h, a[3], a[4], a[5] + h), bl) for n, a, bl in b.solids[s0:]]
            b.roofs[r0:] = [(bl, [(p[0], p[1], p[2] + h) for p in pts]) for bl, pts in b.roofs[r0:]]
        return ctx()

    def unlaid_coats(self, tol=0.02, share=0.5, where=None):
        """Coats laid on nothing (owner, 2026-11-29, B-036): a piece of a coat material (plaster, paint, mortar,
        glaze: bo_materials.py `coat`) is a thin layer on another piece, so at least `share` of its vertices lie
        within `tol` tiles (4 cm) of the ground, of a piece of a solid material, or of a coat itself laid (a painted
        key on a plaster band on a wall). A door board, a fan of an antefix, a heap of embers or a float made of paint has
        nothing under it. Not counted: the scaffold, hidden filling. Returns {part: count}; `where` gets the
        pieces' middles (metres), the share of their vertices laid and their middle vertex's distance (metres)."""
        import bo_collapse as C
        from mathutils.bvhtree import BVHTree
        name_of = {i: n for i, (n, _) in enumerate(PALETTE)}
        def part_of(f):
            return name_of.get(int(f.loops[0][self.uv].uv[0] * PALETTE_SIZE), "?")
        def is_coat(f):
            return _MATERIALS.get(part_of(f), {}).get("coat", False)
        self.bm.verts.index_update()
        verts = [tuple(v.co) for v in self.bm.verts]
        support = [[v.index for v in f.verts] for f in self.bm.faces if not is_coat(f) and f.loops[0][self.col][0] <= 0.995]
        coats = []
        for faces in C._islands(self.bm):
            lp = faces[0].loops[0]
            if not is_coat(faces[0]) or lp[self.col][0] > 0.995 or abs(lp[self.uv].uv[1] - FILL_TINT) < 1e-4:
                continue
            coats.append((part_of(faces[0]), faces, list({v for f in faces for v in f.verts})))
        def on(tree, v):  # on the ground, or on a piece
            return v.co.z <= tol or (tree is not None and tree.find_nearest(v.co, tol)[0] is not None)
        while True:  # a coat on a laid coat is laid too
            tree = BVHTree.FromPolygons(verts, support) if support else None
            laid = [c for c in coats if sum(1 for v in c[2] if on(tree, v)) >= share * len(c[2])]
            if not laid:
                break
            for c in laid:
                coats.remove(c)
                support.extend([v.index for v in f.verts] for f in c[1])
        out = {}
        for part, faces, vs in coats:
            out[part] = out.get(part, 0) + 1
            if where is not None:
                near = sum(1 for v in vs if on(tree, v))
                far = sorted(((tree.find_nearest(v.co)[3] or 0.0) if tree else 9.0) for v in vs)
                c = sum((v.co for v in vs), vs[0].co * 0) / len(vs)
                where.setdefault(part, []).append((round(c.x / M, 2), round(-c.y / M, 2), round(c.z / M, 2),
                                                   round(near / len(vs), 2), round(far[len(far) // 2] / M, 3)))
        return out

    def solid_paint(self, tol=0.0015, share=0.9, where=None):
        """Paint made of a solid material (owner, 2026-11-29, B-036: "the same class must be found too"): a thin
        piece (an open surface, or thinner than 2 * `tol`) of wood whose vertices lie,
        at least `share` of them, within `tol` tiles (3 mm) of another piece of another material is a coat painted
        on it (a dark frieze on a pot in dark wood): it takes a coat material (black_glaze, red_paint, ...).
        Returns {part: count}."""
        import bo_collapse as C
        from mathutils.bvhtree import BVHTree
        name_of = {i: n for i, (n, _) in enumerate(PALETTE)}
        def part_of(f):
            return name_of.get(int(f.loops[0][self.uv].uv[0] * PALETTE_SIZE), "?")
        self.bm.verts.index_update()
        self.bm.faces.index_update()
        islands = C._islands(self.bm)
        island_of = {}
        for k, faces in enumerate(islands):
            for f in faces:
                island_of[f.index] = k
        faces_all = list(self.bm.faces)
        tree = BVHTree.FromPolygons([tuple(v.co) for v in self.bm.verts], [[v.index for v in f.verts] for f in faces_all])
        out = {}
        for k, faces in enumerate(islands):
            part = part_of(faces[0])
            m = _MATERIALS.get(part, {})
            if m.get("coat") or m.get("cls") != "wood" or faces[0].loops[0][self.col][0] > 0.995:  # thin metal is real (a bronze lid)
                continue
            vs = list({v for f in faces for v in f.verts})
            edges = {e for f in faces for e in f.edges}
            open_ = any(len([g for g in e.link_faces if g in set(faces)]) < 2 for e in edges) if len(faces) < 400 else True
            if not open_:  # closed: thin when its least extent (its oriented box) is under 2 * tol
                _, he, _ = C._obb(vs)
                if 2 * min(he) >= 2 * tol:
                    continue
            near = 0
            for v in vs:
                hits = tree.find_nearest_range(v.co, tol)
                if any(island_of.get(h[2]) != k and part_of(faces_all[h[2]]) != part for h in hits):
                    near += 1
            if near >= share * len(vs):
                out[part] = out.get(part, 0) + 1
                if where is not None:
                    c = sum((v.co for v in vs), vs[0].co * 0) / len(vs)
                    where.setdefault(part, []).append((round(c.x / M, 2), round(-c.y / M, 2), round(c.z / M, 2)))
        return out

    def earth(self, x0, y0, x1, y1, why):
        """Ground left bare under an open roof on purpose (metres; `why` says so): a cattle pen's packed earth and
        straw. bare_ground leaves it out; the models' list of these is STYL-BUDOWLI ch. 3 point 5a."""
        self.earths.append((x0 * M, y0 * M, x1 * M, y1 * M, why))

    POSTS = ("post", "column", "lean-to post", "shade post")  # how the names of what holds up an open roof begin:
    # not a well sweep's, a crane's, a gate's, a rail's or a rack's post

    def bare_ground(self, step=0.05, eye=0.15):
        """Bare ground under an open roof (owner 2026-12-01: "dopilnuj, że każdy tego typu budynek ma posadzkę"):
        a roof is open when posts or columns hold it (a prop or a solid whose name begins with one of POSTS, standing in its
        plan from at most 0.6 m over the ground to within 0.8 m of its eave); its floor is the plan of those posts and of the walls
        holding the roof (meeting its plan, up to its eave), clipped to that plan, where a sample of the slope lies near. A spot of that floor the camera sees (a straight run to the
        south, the east or the south-east at `eye` tiles up meets no wall before it leaves the floor) must lie under
        a floor or a thing standing on the ground: a solid or a prop from the ground up whose plan holds it.
        Returns [(roof, x, y)] of the first bare spots and (roof, "spots", count), in metres."""
        ground = [a for _, a, _ in self.solids if a[2] <= 0.01] + [a for _, a in self.props if a[2] <= 0.01]
        out = []
        for k, (block, pts) in enumerate(self.roofs):
            if len(pts) < 20:
                continue
            rx0, rx1 = min(p[0] for p in pts), max(p[0] for p in pts)
            ry0, ry1 = min(p[1] for p in pts), max(p[1] for p in pts)
            eave = min(p[2] for p in pts)

            def within(a):
                return rx0 <= (a[0] + a[3]) / 2 <= rx1 and ry0 <= (a[1] + a[4]) / 2 <= ry1

            def meets(a, e=0.1):  # within 20 cm: a lean-to's high edge stops short of the wall it leans on
                return a[0] < rx1 + e and a[3] > rx0 - e and a[1] < ry1 + e and a[4] > ry0 - e
            named = [(n, a) for n, a in self.props] + [(n, a) for n, a, _ in self.solids]
            posts = [a for n, a in named if any(n == w or n.startswith(w + " ") for w in self.POSTS) and within(a)
                     and a[5] >= eave - 0.4
                     and a[2] <= 0.3]  # standing near the ground: not a lookout's posts on a tower
            if not posts:
                continue
            frame = posts + [a for n, a, _ in self.solids if n == "wall" and meets(a) and a[2] <= 0.3 and
                             a[5] >= eave - 0.4]  # the walls holding the roof up, not a yard's low wall
            fx0, fy0 = max(rx0, min(a[0] for a in frame)), max(ry0, min(a[1] for a in frame))
            fx1, fy1 = min(rx1, max(a[3] for a in frame)), min(ry1, max(a[4] for a in frame))
            walls = [a for _, a, _ in self.solids if a[2] <= eye <= a[5]]
            from mathutils import kdtree  # under the roof: a sample of its slope near in plan (a round roof's corners
            kd = kdtree.KDTree(len(pts))  # of its box are not under it), as _through_roof decides
            for i, p in enumerate(pts):
                kd.insert((p[0], p[1], 0.0), i)
            kd.balance()
            gaps = sorted(kd.find_n((p[0], p[1], 0.0), 2)[1][2] for p in pts)
            reach = max(0.75 * gaps[len(gaps) // 2], step)
            bare = 0
            ny, nx = int((fy1 - fy0) / step), int((fx1 - fx0) / step)
            for j in range(ny):
                y = fy0 + (j + 0.5) * step
                for i in range(nx):
                    x = fx0 + (i + 0.5) * step
                    if kd.find((x, y, 0.0))[2] > reach:
                        continue
                    if any(a[0] <= x <= a[3] and a[1] <= y <= a[4] for a in ground) or \
                            any(e[0] <= x <= e[2] and e[1] <= y <= e[3] for e in self.earths):
                        continue

                    def seen(dx, dy):
                        u, v = x, y
                        while fx0 <= u <= fx1 and fy0 <= v <= fy1:
                            if any(a[0] < u < a[3] and a[1] < v < a[4] for a in walls):
                                return False
                            u, v = u + dx * step, v + dy * step
                        return True
                    if seen(0, 1) or seen(1, 0) or seen(0.7, 0.7):
                        bare += 1
                        if bare <= 3:
                            out.append((block, round(x / M, 2), round(y / M, 2)))
            if bare:
                out.append((block, "spots", bare))
        return out

    def finish(self):
        self.check_props()
        self._mirror()
        self._wonk()
        return self.finish_mesh()

    def finish_mesh(self):
        bmesh.ops.recalc_face_normals(self.bm, faces=[f for f in self.bm.faces if f not in self.two_sided])
        self.bm.faces.index_update()
        smooth = {f.index for f in self.smooth if f.is_valid}
        mesh = bpy.data.meshes.new(self.name)
        self.bm.to_mesh(mesh)
        self.bm.free()
        mesh.color_attributes.active_color = mesh.color_attributes["Mask"]
        obj = bpy.data.objects.new(self.name, mesh)
        bpy.context.scene.collection.objects.link(obj)
        mat = bpy.data.materials.new("building")  # Godot replaces it with building.gdshader
        mesh.materials.append(mat)
        for poly in mesh.polygons:
            poly.use_smooth = poly.index in smooth
        return obj


def export(obj, out):
    out = pathlib.Path(out)
    out.parent.mkdir(parents=True, exist_ok=True)
    bpy.ops.object.select_all(action="DESELECT")
    obj.select_set(True)
    bpy.context.view_layer.objects.active = obj
    bpy.ops.export_scene.gltf(filepath=str(out), export_format="GLB", use_selection=True, export_yup=True,
                              export_apply=True, export_texcoords=True, export_normals=True,
                              export_vertex_color="NAME", export_vertex_color_name="Mask", export_all_vertex_colors=False,
                              export_materials="PLACEHOLDER", export_animations=False, export_extras=False)
    print("EXPORTED", out)
