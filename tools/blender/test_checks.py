"""Proof that the export checks catch what the owner found by eye (R-018 point 7).
Usage: blender -b --factory-startup --python tools/blender/test_checks.py  (exit 1 on a failure)."""
import pathlib
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import bo_asset as A  # noqa: E402
from bo_asset import M  # noqa: E402

failures = []


def expect(name, build, fails):
    A.reset()
    b = A.Builder(name, 2, 2)
    build(b)
    try:
        b.check_props()
        raised = None
    except ValueError as e:
        raised = str(e)
    if fails and (raised is None or fails not in raised):
        failures.append(f"{name}: expected '{fails}', got {raised}")
    if not fails and raised:
        failures.append(f"{name}: expected no violation, got {raised}")


def wing(b, footing):  # the flat's wing of 2026-11-28: walls from 0.3 m, a footing under them or not
    if footing:
        b.solid("footing", 0.3 * M, 1.85 * M, 0, 1.45 * M, 3.75 * M, 0.3 * M, block="wing")
    b.solid("wall", 0.35 * M, 1.85 * M, 0.3 * M, 1.4 * M, 3.7 * M, 2.1 * M, block="wing")


expect("wing without footing", lambda b: wing(b, False), "floats")
expect("wing on its footing", lambda b: wing(b, True), None)
expect("a prop in the air", lambda b: b.prop("jar", 1 * M, 1 * M, 1 * M, 1.2 * M, 1.2 * M, 1.4 * M), "jar floats")
expect("a prop on the ground", lambda b: b.prop("jar", 1 * M, 1 * M, 0, 1.2 * M, 1.2 * M, 0.4 * M), None)
expect("a box hung on a wall", lambda b: (b.solid("wall", 0, 0, 0, 4 * M, 0.4 * M, 2 * M),
                                          b.prop("box", 1 * M, 0.41 * M, 1 * M, 1.5 * M, 0.6 * M, 1.2 * M)), None)
expect("a box off the wall", lambda b: (b.solid("wall", 0, 0, 0, 4 * M, 0.4 * M, 2 * M),
                                        b.prop("box", 1 * M, 0.47 * M, 1 * M, 1.5 * M, 0.6 * M, 1.2 * M)), "box floats")
expect("a prop in a wall", lambda b: (b.solid("wall", 0, 0, 0, 4 * M, 0.4 * M, 2 * M),
                                      b.prop("jar", 1 * M, 0.3 * M, 0, 1.2 * M, 0.5 * M, 0.4 * M)), "jar goes into wall")


def swinging(allow):
    """A work loop (bo_loop.check, owner 2026-11-29: the well sweep's bucket went through the haystack): a box swung
    half round a post at 1 m, through a haystack's box on its way; `allow` names boxes it may enter."""
    import math
    from mathutils import Matrix
    import bo_loop
    A.reset()
    b = A.Builder("swing", 2, 2)
    b.prop("haystack", 0.2 * M, 1.5 * M, 0, 0.8 * M, 2.5 * M, 1.5 * M)
    b.loop = 1
    b.box(1.5 * M, 1.9 * M, 1.0 * M, 0.2 * M, 0.2 * M, 0.2 * M, "wood")  # east of the post (1, 2) at rest
    b.loop = None
    pivot = (1.0 * M, -2.0 * M, 0)
    b.loop_anim = (4.0, lambda tt: Matrix.Translation(pivot) @ Matrix.Rotation(math.pi * min(tt / 2, 1), 4, "Z")
                   @ Matrix.Translation(tuple(-c for c in pivot)) and {1: Matrix.Translation(pivot) @ Matrix.Rotation(
                       math.pi * min(tt / 2, 1), 4, "Z") @ Matrix.Translation(tuple(-c for c in pivot))})
    b.loop_allow = allow
    return bo_loop.check(b)


def edge_relief():
    """B-033: the hand-drawn swell (Builder._wonk) near the plot's edge. A brick's face 1.2 cm in from the west edge
    and the mortar's 1.4 cm in, at knee height: after it, the brick must still stand before the mortar (it held both
    on the edge, one plane, and they flickered)."""
    A.reset()
    b = A.Builder("edge", 3, 3)
    b.box(2.9 * M, 2.9 * M, 0, 0.2 * M, 0.2 * M, 3.0 * M, "wood")  # a post: the swell's height scale (3 m)
    brick = b.box(0.012 * M, 1.0 * M, 0.9 * M, 0.1 * M, 0.3 * M, 0.06 * M, "brick")  # at a third of it: most swell
    mortar = b.box(0.014 * M, 1.0 * M, 0.9 * M, 0.1 * M, 0.3 * M, 0.06 * M, "mortar")
    b.wonk = 1.0
    b._wonk()
    face = lambda fs: min(v.co.x for f in fs for v in f.verts)
    return face(brick), face(mortar)


def loop_rigid():
    """B-043: the hand-drawn swell (Builder._wonk) bent a work loop's part like a wall, so on a periaktos the scene's
    layers a few millimetres apart (cut into vertices differently) crossed. A tall board in loop group 1 away from the
    middle, and a coat of paint 1 mm before it: after the swell the board must have moved whole (every vertex by the
    same vector, b.loop_shift) and the paint still lie before it."""
    A.reset()
    b = A.Builder("loop rigid", 3, 3)
    b.box(2.9 * M, 2.9 * M, 0, 0.2 * M, 0.2 * M, 3.0 * M, "wood")  # a post: the swell's height scale (3 m)
    b.loop = 1
    b.box(0.3 * M, 1.0 * M, 0.2 * M, 0.02 * M, 1.4 * M, 2.0 * M, "painted_wood_blue")
    b.box(0.326 * M, 1.2 * M, 0.4 * M, 0.006 * M, 0.4 * M, 1.0 * M, "white_paint")  # 1 mm before the board (grown to 3 cm)
    b.loop = None

    def parts():  # the loop's vertices by part, sorted (subdividing renews every BMVert, so found again by tag)
        out = {}
        for f in b.bm.faces:
            if abs(f.loops[0][b.col][3] - A.LOOP) < 0.01:
                part = int(f.loops[0][b.uv].uv[0] * A.PALETTE_SIZE)
                out.setdefault(part, set()).update(tuple(v.co) for v in f.verts)
        return {k: sorted(v) for k, v in out.items()}
    rest = parts()
    b.wonk = 1.0
    b._wonk()
    now = parts()
    board, paint = A.PALETTE_INDEX["painted_wood_blue"], A.PALETTE_INDEX["white_paint"]
    moves = {tuple(round(n[i] - r[i], 6) for i in range(3)) for k in rest
             for r, n in zip(rest[k], now.get(k, []))}
    lost = sum(len(rest[k]) != len(now.get(k, [])) for k in rest)
    gap = min(v[0] for v in now[paint]) - max(v[0] for v in now[board])
    return moves, lost, gap, getattr(b, "loop_shift", {})


def corner(door_at):
    """B-034: the works office's door (0.8 m) in a 2.4 m front wall with 0.3 m side walls: at 1.7 m it ran into the
    east wall (a slit at the corner), at 1.2 m it stands clear."""
    import bo_detail as D
    walls = {"n": D.Wall(0, 0, 2.4, "x", 0.25, 2.1, 0.3), "s": D.Wall(0, 1.7, 2.4, "x", 0.25, 2.1, 0.3, outward=-1),
             "w": D.Wall(0, 0.3, 1.1, "y", 0.25, 2.1, 0.3), "e": D.Wall(2.4, 0.3, 1.1, "y", 0.25, 2.1, 0.3, outward=-1)}
    walls["s"].door(door_at, 0.8, 1.8)
    return D.openings_in_corners(walls, 0.3, 2.4)


if not any("door in the s wall" in m for m in corner(1.7)):
    failures.append("a door into the corner: expected 'door in the s wall ... runs into the corner'")
if corner(1.2):
    failures.append("a door clear of the corner: expected nothing, got %s" % corner(1.2))
def side_windows(at, second=None):
    """Owner 2026-11-30: a side wall's window in its middle. The olive press's west window stood at 0.6 m in a 1.02 m
    wall (its middle 0.8 m against the wall's 0.51 m)."""
    import bo_detail as D
    walls = {"w": D.Wall(0, 0.34, 1.02, "y", 0.25, 2.0, 0.34), "e": D.Wall(2.0, 0.34, 1.02, "y", 0.25, 2.0, 0.34, outward=-1)}
    walls["w"].window(at, 0.4, 1.0, 0.4)
    if second is not None:
        walls["e"].window(second[0], 0.3)
        walls["e"].window(second[1], 0.3)
    return D.side_windows_off_centre(walls)


if not any("w wall" in m for m in side_windows(0.6)):
    failures.append("a side window off the wall's middle: expected 'windows of the w wall ... not centred'")
if side_windows("mid") or side_windows(0.31):
    failures.append("a side window in the middle: expected nothing, got %s" % (side_windows("mid") or side_windows(0.31)))
if side_windows("mid", (0.1, 0.62)):
    failures.append("two side windows symmetric about the middle: expected nothing")
if not side_windows("mid", (0.1, 0.5)):
    failures.append("two side windows off symmetry: expected the e wall")


def fillers():
    """B-035: the watch post's door (1.6 m) in a wall of 27 cm courses: the course 1.58-1.85 m is cut over the
    door's whole width; its lintel ends at 1.72 m, so the course must be filled over the door up to its top."""
    import bo_detail as D
    wall = D.Wall(0, 0, 2.1, "x", 0.25, 2.9, 0.36)
    wall.door(0.75, 0.75, 1.6)
    real_h = 2.9 / max(1, int(round(2.9 / 0.27)))
    gaps = []
    for k in range(int(round(2.9 / 0.27))):
        z0, z1 = k * real_h, (k + 1) * real_h
        if z0 < 1.6 < z1:  # the course the door's top ends in: lintel to 1.72 m, then the filler to the course's top
            got = D.course_fillers(wall.openings, z0, z1)
            gaps.append((z1, got))
    return gaps


for z1, got in fillers():
    if not got or abs(got[0][2] - 1.72) > 1e-6 or abs(got[0][3] - z1) > 1e-6:
        failures.append("a course over a lintel: expected a filler from 1.72 m to %.3f m, got %s" % (z1, got))
moves, lost, gap, shift = loop_rigid()
if lost or len(moves) != 1 or 1 not in shift:
    failures.append(f"a loop's part under the swell: expected it moved whole (one move, loop_shift[1]), got {len(moves)} moves, {lost} lost, {shift}")
if gap < 0.0:
    failures.append(f"a loop's paint under the swell: expected it still before its board, it is {-gap:.5f} tiles inside")
front, behind = edge_relief()
if not 0.0 <= front < behind:
    failures.append(f"the swell at the plot's edge: the brick's face {front:.5f} must stay before the mortar's {behind:.5f}")
if not any("goes into haystack" in m for m in swinging(())):
    failures.append("a loop through a haystack: expected 'goes into haystack'")
if swinging(("haystack",)):
    failures.append("a loop through an allowed box: expected nothing")


# B-036: a coat lies on something; a material of a thing is used only where that thing is made.
def coats(build):
    A.reset()
    b = A.Builder("coats", 2, 2)
    build(b)
    return b.unlaid_coats()


wall = lambda b: b.box(0, 0, 0, 2 * M, 0.3 * M, 2 * M, "stone")  # a stone wall 2 m long, 30 cm thick
if coats(lambda b: b.box(1 * M, 1 * M, 0.5 * M, 0.6 * M, 0.05 * M, 1.0 * M, "ochre")) != {"ochre": 1}:
    failures.append("a board of paint standing alone (the shutters of 2026-11-29): expected one unlaid ochre")
if coats(lambda b: (wall(b), b.box(0.2 * M, 0.3 * M, 0.5 * M, 0.6 * M, 0.01 * M, 0.4 * M, "ochre"))):
    failures.append("paint on a wall: expected nothing")
if coats(lambda b: (wall(b), b.box(0.2 * M, 0.3 * M, 1.0 * M, 1.2 * M, 0.01 * M, 0.3 * M, "plaster"),
                    b.box(0.3 * M, 0.31 * M, 1.05 * M, 0.2 * M, 0.01 * M, 0.2 * M, "ochre"))):
    failures.append("a painted key on a plaster band on a wall: expected nothing")
if coats(lambda b: b.box(0.5 * M, 0.5 * M, 0, 1.0 * M, 1.0 * M, 0.02 * M, "mortar")):
    failures.append("a mortar bed on the ground: expected nothing")

def films(build):
    A.reset()
    b = A.Builder("films", 2, 2)
    build(b)
    return b.solid_paint()


def pot(b):  # a terracotta pot: an open surface of revolution
    b.lathe(1 * M, 1 * M, 0, [(0.1 * M, 0), (0.15 * M, 0.2 * M), (0.1 * M, 0.4 * M)], "roof_tile", sides=16)


def jar(b):  # a straight-sided jar
    b.lathe(1 * M, 1 * M, 0, [(0.15 * M, 0), (0.15 * M, 0.4 * M)], "roof_tile", sides=16)


if films(lambda b: (jar(b), b.cbox(1.15 * M, 0.995 * M, 0.2 * M, 0.001 * M, 0.01 * M, 0.01 * M, 0.0002 * M, "dark_wood"))) \
        != {"dark_wood": 1}:
    failures.append("a fish's eye, a speck of wood 1 mm thin on a jar (2026-11-29): expected one")


def band(b):
    import bo_detail as D
    D._painted_band(b, 1.0, 1.0, 0, 0.4, 0.15, [(0.6, 0.0), (1.0, 0.5), (0.6, 1.0)], 0.4, 0.6, "dark_wood", 0.9)


try:
    A.reset()
    band(A.Builder("band", 2, 2))
    failures.append("a frieze painted in dark wood on a jar (the amphorae of 2026-11-29): expected it stopped")
except ValueError as e:
    if "not a coat" not in str(e):
        failures.append("a frieze in dark wood: expected 'not a coat', got %s" % e)
if films(lambda b: (pot(b), b.box(0.8 * M, 0.7 * M, 0, 0.4 * M, 0.05 * M, 0.3 * M, "wood"))):
    failures.append("a board leaning on a pot: expected nothing")


def flower_alone(b):
    b.box(1 * M, 1 * M, 0, 0.05 * M, 0.05 * M, 0.05 * M, "flower_red")  # embers in a flower's colour


@A.makes("plant")
def flower_made(b):
    b.box(1 * M, 1 * M, 0, 0.05 * M, 0.05 * M, 0.05 * M, "flower_red")


def domain(build):
    A.reset()
    b = A.Builder("domain", 2, 2)
    try:
        build(b)
    except ValueError as e:
        return str(e)
    return None


if "flower_red is a material of a plant" not in (domain(flower_alone) or ""):
    failures.append("a flower's material outside a plant (the embers of 2026-11-29): expected it stopped")
if domain(flower_made):
    failures.append("a flower made in a @makes('plant') function: expected nothing, got %s" % domain(flower_made))
def cake(b):
    with b.making("food"):
        b.box(1 * M, 1 * M, 0, 0.05 * M, 0.05 * M, 0.03 * M, "cheese")
if domain(cake):
    failures.append("a cake with b.making('food'): expected nothing")
def stored(b):
    b.store = (0, 1, 1)
    b.box(1 * M, 1 * M, 0, 0.05 * M, 0.05 * M, 0.05 * M, "fish")
if domain(stored):
    failures.append("a fish in a store's slot: expected nothing")
# Nothing under a roof comes out through it (owner 2026-11-30: the masonry shop's returns through its tiles; "the
# same rule for every roof of the building"): checked on the mesh, the roof's own faces left out.
def roof(b):  # a flat slope 2 m up over the plot, sampled every 0.25 m (roof_points: 3 cm out along its normal)
    b.roof_points("main", [(i * 0.25 * M, j * 0.25 * M, 2.03 * M) for i in range(9) for j in range(9)])


def through(fn):
    A.reset()
    b = A.Builder("roof test", 2, 2)
    roof(b)
    fn(b)
    return b._through_roof()


if not any("wood face(s) come out through the roof" in m
           for m in through(lambda b: b.box(1.1 * M, 1.1 * M, 0, 0.1 * M, 0.1 * M, 2.15 * M, "wood"))):
    failures.append("a post through the roof: expected 'wood face(s) come out through the roof'")
if through(lambda b: b.box(1.1 * M, 1.1 * M, 0, 0.1 * M, 0.1 * M, 1.96 * M, "wood")):
    failures.append("a post under the roof: expected nothing")
if through(lambda b: b.box(1.1 * M, 1.1 * M, 2.02 * M, 0.1 * M, 0.1 * M, 0.3 * M, "roof_tile")):
    failures.append("a pot standing on the roof: expected nothing")
if not any("come out through the roof" in m
           for m in through(lambda b: b.box(0.1 * M, 1.6 * M, 0, 1.8 * M, 0.2 * M, 2.15 * M, "mudbrick"))):
    failures.append("a wall through the roof: expected 'come out through the roof'")


def own(b):  # the roof's own faces are left out (a tile or a cloth may dip under the sampled slope)
    first = b.mark()
    b.box(1.1 * M, 1.1 * M, 1.9 * M, 0.1 * M, 0.1 * M, 0.3 * M, "roof_tile")
    b.roof_span(first, 0)
if through(own):
    failures.append("the roof's own faces: expected nothing")


def other(b):  # a second roof's tiles through the first (owner 2026-11-30: the upper storeys' roofs through the lower)
    first, before = b.mark(), len(b.roofs)
    b.roof_points("upper", [(i * 0.25 * M, j * 0.25 * M, 2.4 * M) for i in range(9) for j in range(9)])
    b.box(1.1 * M, 1.1 * M, 1.9 * M, 0.1 * M, 0.1 * M, 0.3 * M, "roof_tile")
    b.roof_span(first, before)
if not any("roof_tile face(s) come out through the roof of main" in m for m in through(other)):
    failures.append("a roof's tiles through another roof: expected 'roof_tile face(s) come out through the roof of main'")
# Under tiles nothing reaches into the pans' troughs (11 cm under the slope's line): a beam 5 cm under the line
# shows in every trough (owner 2026-11-30: the masonry shop's front beam, the houses' walls' tops).
def tiled_roof_pts(b):
    b.roof_points("main", [(i * 0.25 * M, j * 0.25 * M, 2.03 * M) for i in range(9) for j in range(9)], depth=0.11 * M)


def beam(top):
    A.reset()
    b = A.Builder("trough test", 2, 2)
    tiled_roof_pts(b)
    b.box(0.2 * M, 1.0 * M, 0, 1.6 * M, 0.1 * M, top * M, "wood")
    return b._through_roof()


if not any("wood face(s) come out through the roof" in m for m in beam(1.95)):
    failures.append("a beam in the troughs: expected 'wood face(s) come out through the roof'")
if beam(1.88):
    failures.append("a beam under the troughs: expected nothing")


# The filling under the tiles is not seen from above (owner 2026-11-30: "patrz od góry", the beds as holes).
def filled(tiles_over):
    A.reset()
    b = A.Builder("fill test", 2, 2)
    b.box(1 * M, 1 * M, 1.9 * M, 0.3 * M, 0.3 * M, 0.05 * M, "roof_tile", tint=A.FILL_TINT)
    if tiles_over:
        b.box(0.9 * M, 0.9 * M, 2.0 * M, 0.5 * M, 0.5 * M, 0.03 * M, "roof_tile")
    return b._fill_seen()


if not any("filling under the tiles shows from above" in m for m in filled(False)):
    failures.append("a bed open to the sky: expected 'the filling under the tiles shows from above'")
if filled(True):
    failures.append("a bed under its tiles: expected nothing")


# An open roof has a floor (owner 2026-12-01: "dopilnuj, że każdy tego typu budynek ma posadzkę"; ch. 3 point 5a):
# a lean-to on a back wall and two posts, its ground seen from the south bare, flagged, or left bare on purpose.
def lean_to(floor, earth=False, tower=False):
    A.reset()
    b = A.Builder("lean-to test", 2, 2)
    base = 3.0 if tower else 0.0  # posts on a lookout over a tower: not on the ground
    b.solid("wall", 0.3 * M, 0.3 * M, 0, 3.7 * M, 0.66 * M, (2.5 + base) * M)
    for px in (1.3, 2.7):
        b.prop("lean-to post %.1f" % px, (px - 0.07) * M, 1.8 * M, base * M, (px + 0.07) * M, 1.95 * M, (1.9 + base) * M)
    b.roof_points("main", [((0.1 + 0.2 * i) * M, (0.5 + 0.2 * j) * M, (2.0 + base) * M) for i in range(20) for j in range(9)])
    if floor:
        b.solid("paving", 0.3 * M, 0.66 * M, 0, 3.7 * M, 1.95 * M, 0.12 * M, block="paving")
    if earth:
        b.earth(0.3, 0.66, 3.7, 1.95, "test: a pen")
    return b.bare_ground()


if not lean_to(False):
    failures.append("a lean-to on bare ground: expected bare spots")
if lean_to(True):
    failures.append("a lean-to on its floor: expected nothing")
if lean_to(False, earth=True):
    failures.append("a lean-to over a pen left bare on purpose: expected nothing")
if lean_to(False, tower=True):
    failures.append("a lookout's posts on a tower: expected nothing")


# Goods and the story come last when a building is built (ch. 3 point 13; the audit of 2026-12-01 found none of
# the 18 building modules marking them): every function that lays goods (`b.store`) or a story is under finishing.
def unfinished_goods():
    import importlib
    import inspect
    import re
    import bo_detail
    mark = bo_detail.finishing(lambda b: None).__code__
    parts = {"bo_corral": {"shade"}, "bo_fishery": {"boats"}, "bo_masonry": {"block"}, "bo_mint": {"striking"},
             "bo_blackmarble": {"block"}}  # the
    # building's own or its work's: the meat's lean-to, the boats, the block being sawn, the striking bench
    out = []
    for name in ("bo_armory", "bo_blackmarble", "bo_carding", "bo_refinery", "bo_ranch", "bo_chariots", "bo_corral", "bo_dairy", "bo_fishery", "bo_foundry", "bo_growers", "bo_hunt",
                 "bo_infirmary", "bo_masonry", "bo_mint", "bo_orchard", "bo_press", "bo_sculptor", "bo_timber",
                 "bo_watch", "bo_winery", "bo_works"):
        mod = importlib.import_module(name)
        for fname, fn in vars(mod).items():
            if not inspect.isfunction(fn) or fn.__module__ != name or fname in parts.get(name, ()):
                continue
            inner = inspect.unwrap(fn)
            if not (fname == "story" or "b.store = (" in inspect.getsource(inner)):
                continue
            chain, f = [], fn
            while True:
                chain.append(f.__code__)
                if not hasattr(f, "__wrapped__"):
                    break
                f = f.__wrapped__
            if mark not in chain:
                out.append(name + "." + fname)
    return out


if unfinished_goods():
    failures.append("goods or a story not under finishing: %s" % unfinished_goods())


def slabs_in(bare):
    """B-044: paving slabs over the walled earth (the slabs' hand-made unevenness showed them through it). The faces
    of a sanctuary's paving above its mortar bed with their middle in the patch (2-6 m of an 8 m plot)."""
    import random
    import bo_sanctuary as SA
    A.reset()
    b = A.Builder("sp_bare", 4, 4)
    b.wonk = 0.12
    SA.paving(b, 8.0, 8.0, random.Random(1), bare=bare)
    n = 0
    for f in b.bm.faces:
        c = f.calc_center_median()
        if 2.2 * M < c.x < 5.8 * M and 2.2 * M < -c.y < 5.8 * M and c.z > (SA.PAVE - 0.019) * M:
            n += 1
    return n


if slabs_in(()) == 0:
    failures.append("B-044: the paving lays no slabs where it should (the test sees none)")
if slabs_in(((2.0, 2.0, 6.0, 6.0),)):
    failures.append("B-044: slabs under a walled patch of earth: %d faces" % slabs_in(((2.0, 2.0, 6.0, 6.0),)))


def ruin_twice():
    """B-031: the same ruin twice from the same model. A small yard of thin plastered panels (each extruded to its
    material's thickness by the ruin) and bricks; the two files must be the same, byte for byte."""
    import hashlib
    import random
    import tempfile
    import bo_collapse as C
    sums = []
    for run in range(2):
        A.reset()
        b = A.Builder("sp_b31", 2, 2)
        g = random.Random(5)
        for k in range(14):
            x, y = 0.3 + 0.24 * k, 0.4 + 0.2 * (k % 5)
            b.solid("panel %d" % k, x * M, -(y + 0.02) * M, 0, (x + 0.2) * M, -y * M, 1.6 * M)
            b.box(x * M, -(y + 0.01) * M, 0, 0.2 * M, 0.01 * M, 1.6 * M, "plaster", stage=0.3, tint=g.uniform(0.4, 0.6))
            b.box(x * M, -(y + 1.6) * M, 0, 0.2 * M, 0.1 * M, 0.08 * M, "brick", stage=0.2, tint=0.5)
        with tempfile.TemporaryDirectory(prefix="sp_b31_") as d:
            A.export(C.ruin(b, d, "sp_b31"), pathlib.Path(d) / "sp_b31_ruin.glb")
            sums.append(hashlib.sha256((pathlib.Path(d) / "sp_b31_ruin.glb").read_bytes()).hexdigest())
    return sums


_r = ruin_twice()
if _r[0] != _r[1]:
    failures.append("B-031: the same ruin twice came out different (%s, %s)" % (_r[0][:12], _r[1][:12]))
print("\n".join(failures) or "test_checks: all passed")
sys.exit(1 if failures else 0)
