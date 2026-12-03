"""The trireme wharf (Z:141; data/buildings.json, data/production.json, data/building_stats.json;
docs/STYL-BUDOWLI.md ch. 48).

Mechanics unchanged: the wharf 3 x 3 on a straight coast, one whole side to the water (as the fishery), by a road,
Greek, 100 workers, only with a palace, cursed by Poseidon; it takes 4 wood and 4 armour (L-117), builds a trireme
in 96 days at full staff (2 a year) while both are in, and launches it to its mooring; it builds the next only when
that one is lost (core/src/husbandry.cpp, naval.cpp launch). Pattern (S-008, eZeus buildings/etriremewharf.cpp,
analysis only): a sprite for each way the water lies, an overlay of the trireme being built while it works, the
finished trireme by the wharf. The ancient ship shed and slipway (common knowledge: the ship sheds of the Piraeus
and of Oiniadai, a paved slip running down into the water, the hull built shell first on keel blocks, then payed
with pitch; the trireme's bronze ram, the eyes at the bow, the curled stern ornament, the outrigger for the upper
oars).

Ours (6 x 6 m on land, the water to the north: boot.gd turns the model as the fishery's): a stone quay along the
shore, a paved slipway down the middle running down into the water; on it, on keel blocks between two greased
ways, the trireme being built (slot 2: 1 her keel with its stem and stern post, 2 her ribs held by shores, 3 her
bottom and sides planked in fresh wood), slot 3 the finished trireme payed with pitch (black) before she is
launched: ram, eyes, outrigger, deck, steering oars, stern ornament. Across the slip a gantry hoists a plank up
and down (the work loop, R-020). West of the slip the timber in four stacks (slot 0, 1-4, used as she grows), the
shipwrights' shed in the north-west by the quay; east of it the armour for her marines (slot 1, 1-4: a helmet and a shield on
a post), a rack of oars, and the story in the south-east corner. In metres.
"""
import math
import random

import bo_detail as D
import bo_fishery as FI
import bo_goods as GD
import bo_market as M
import bo_refinery as RF
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

WATER = FI.WATER  # the water's face under the ground
QUAY = 0.3  # the quay's stones along the shore, y 0-0.3
SLIP = (1.95, 4.05)  # the slipway's x
FLOOR = 0.06  # its paving's top
RAMP = -1.25  # how far the slip runs out under the water (y)
WAYS = (2.72, 3.28)  # the two greased ways along it (x)
SHIP_X, STERN_Y, BOW_Y = 3.0, 5.35, 0.6  # her middle line (x), her stern and bow (y): the bow to the sea
LEN = STERN_Y - BOW_Y
ZK, WID, DEP = 0.32, 0.76, 0.56  # her keel's height amidships, her beam and depth (hull())
SHEER = (0.36, 0.16)  # her gunwale's rise to the stern and to the bow
GANTRY_Y = 4.45  # the hoisting gantry across the slip, over her stern (her main mast stands amidships)
PLANK_Z = (1.65, 2.05)  # the hoisted plank's height, lowest and highest (over her deck and awning)
PULLEY_Z = 2.75
PLANK = 1.2  # its length, along the slip
PERIOD = 6.0  # a hoist up and down (s)
STACKS = ((0.2, 2.62), (1.05, 2.62), (0.2, 4.3), (1.05, 4.3))  # the timber's stacks: their north-west corners
STACK = (0.72, 1.4)
SHED = (0.12, 0.5, 1.68, 1.7)  # the shipwrights' shed: x, y, w, d of its walls
ARMOUR = ((4.6, 1.0), (5.4, 1.0), (4.6, 1.78), (5.4, 1.78))  # a helmet and a shield a load
OARS = (4.35, 5.85, 2.75)  # the oar rack: x from, to, its rail's y
STORY = (5.1, 5.0)
FRIGATE_STORIES = {"beacon": "latarnia: kosz ognia z brązu na marmurowej kolumnie z muszlą z orichalku",
                   "shrine": "ołtarz Posejdona: trójząb z orichalku, muszla z orichalku, amfora oliwy",
                   "figurehead": "galion: rzeźbiony delfin malowany na niebiesko na kozłach, garnki farby"}
STORIES = {"anchors": "kotwice: kamienne kotwice z otworami, drewniana kotwica z ołowianą poprzeczką, zwój liny",
           "altar": "ołtarz Posejdona: brązowy delfin na ołtarzu i amfory wina na wodowanie",
           "sail": "żagiel: złożony żagiel na kozłach, maszt i reja na klockach"}


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]


# ---- her shape (hull(), bo_fishery.py), in her own frame: x along her from the stern (0) to the bow (LEN), y
# across, z up; built there and turned onto the slip (_place).

def _half(f):  # her half beam at the gunwale, f 0 stern - 1 bow
    return 0.5 * WID * math.sin(math.pi * min(max(f, 0.0), 1.0)) ** 0.7


def _top(f):  # her gunwale's height
    return ZK + DEP + SHEER[1 if f > 0.5 else 0] * (2 * f - 1) ** 2


def _bottom(f):  # her keel's underside
    return _top(f) - DEP * (0.55 + 0.45 * math.sin(math.pi * f))


def _place(b, before):
    """Turns what was built since `before` (a set of vertices) from her frame onto the slip: her bow north."""
    from mathutils import Matrix, Vector
    m = Matrix.Translation(Vector((t(SHIP_X), -t(STERN_Y), 0.0))) @ Matrix.Rotation(math.pi / 2, 4, "Z")
    for v in [v for v in b.bm.verts if v not in before]:
        v.co = m @ v.co


SEA_LINE = ZK + 0.15  # her waterline at sea, in her frame: the ram's top awash (a trireme rowed low in the water)
SEA_OAR_TIP = 1.2  # how far out her oars reach at sea (m from her middle line)
SEA_C = 3.0  # at sea her middle on the 3 x 3 plot (as the wharf's; boot.gd BOAT_WALKERS)
SEA_X0 = SEA_C - LEN / 2 - 0.15  # her stern post's x (the ram reaches as far past her bow)
SEA_DZ = WATER - SEA_LINE
ROW_PERIOD = 2.0  # a stroke of her oars (s)


def _place_sea(b, before):
    """Moves what was built since `before` from her frame onto the water: her bow east (the walker's +x)."""
    from mathutils import Matrix, Vector
    m = Matrix.Translation(Vector((t(SEA_X0), -t(SEA_C), t(SEA_DZ))))
    for v in [v for v in b.bm.verts if v not in before]:
        v.co = m @ v.co


def _f(y):  # plot y on the slip to f along her
    return (STERN_Y - y) / LEN


def ship_frame(b, rng, stage):
    """Her keel with stem and stern post (stage 1) or her ribs (stage 2), in fresh wood; the far view shows no
    ribs (too thin to see)."""
    if stage == 2 and not b.detail:
        return
    before = set(b.bm.verts)
    FI.hull(b, 0.0, LEN, 0.0, ZK, WID, DEP, "wood", frame="keel" if stage == 1 else "ribs", sections=28, sheer=SHEER)
    _place(b, before)


def ship_planking(b, rng):
    """Her bottom and most of her sides planked, fresh wood (stage 3): 2 cm inside the finished hull's shape (the
    planks are payed and her sheer strakes go on over them), so no skin lies on another (ch. 12 point 8a)."""
    before = set(b.bm.verts)
    q = 14
    FI.hull(b, 0.0, LEN, 0.0, ZK + 0.01, WID - 0.04, DEP - 0.03, "wood", tint=0.6, sections=28 if b.detail else 8, around=q,
            bands=[(2, q - 2)], sheer=SHEER)
    _place(b, before)


MAST_F, MAST_TOP, YARD_Z, SAIL_FOOT, YARD_HALF = 0.5, 2.95, 2.78, 1.42, 0.88  # the main mast (f), its sail (m)
FORE_F, FORE_TOP = 0.86, (0.42, 1.92)  # the foremast's foot (f) and its top: forward of the foot, height (m)
OAR_F = (0.34, 0.82)  # the oars' run along her (f)
OAR_TIP = 1.0  # how far out from her middle line the blades reach (m: they stay over the slip)
DRESS = ("painted_wood_ochre", "painted_wood_green")  # her topsides' paint: ochre strakes, the green wale and bow
# The two wharves (ch. 48, 48a): the Greek trireme and the Atlantean frigate, the same slip and ship, their look
# apart (ch. 6: orichalc for bronze, sea blue and pearl white for green and ochre, spirals and shells). `build`,
# `trireme_at_sea` set KIND before building.
KINDS = {
    "trireme": dict(ship="trireme", dress=DRESS, metal="bronze", stripes=("cloth", "linen"), iris="red_paint",
                    tail="fan", fire=False, walls="mudbrick", plinth=None),
    "frigate": dict(ship="frigate", dress=("painted_wood_white", "painted_wood_blue"), metal="orichalc",
                    stripes=("sky_cloth", "linen"), iris="blue_paint", tail="spiral", fire=True, walls="brick",
                    plinth="blue_paint"),
}
KIND = "trireme"


def _k(key):
    return KINDS[KIND][key]


def _loft(b, sections, part, stage=0.95, tint=0.5):
    """A closed solid through `sections` (each a closed loop of points in her frame, the same count), its ends
    capped: the outrigger, the deck's planks."""
    from bo_asset import STILL
    rings = [[b.bm.verts.new((t(x), -t(y), t(z))) for x, y, z in s] for s in sections]
    n = len(rings[0])
    faces = []
    for a, c in zip(rings, rings[1:]):
        for k in range(n):
            faces.append(b.bm.faces.new([a[k], a[(k + 1) % n], c[(k + 1) % n], c[k]]))
    faces.append(b.bm.faces.new(list(reversed(rings[0]))))
    faces.append(b.bm.faces.new(rings[-1]))
    b._tag(faces, part, stage, False, False, STILL, (0, 0), tint)
    return faces


def _sheet(b, grid, parts, stage=0.96, tint=0.5):
    """A sheet of cloth through `grid` (rows of points, her frame), column k of faces in parts[k]: both windings,
    kept as built (seen from both sides)."""
    from bo_asset import STILL
    vs, ws = ([[b.bm.verts.new((t(x), -t(y), t(z))) for x, y, z in row] for row in grid] for _ in range(2))
    for k in range(len(grid[0]) - 1):
        faces = []
        for r in range(len(grid) - 1):
            faces.append(b.bm.faces.new([vs[r][k], vs[r][k + 1], vs[r + 1][k + 1], vs[r + 1][k]]))
            faces.append(b.bm.faces.new([ws[r + 1][k], ws[r + 1][k + 1], ws[r][k + 1], ws[r][k]]))
        b._tag(faces, parts[k], stage, False, False, STILL, (0, 0), tint)
        b.two_sided.update(faces)


def _sail(b, x, z_top, z_foot, half, stripes, belly):
    """A square sail hung from its yard, in red and white stripes, bellied forward (+x)."""
    cols = stripes * (2 if b.detail else 1)
    rows = 6 if b.detail else 2

    def at(u, v, out=0.0):  # u 0-1 across, v 0 the yard - 1 the foot; `out` in front of the cloth
        return (x + out + belly * math.sin(math.pi * u) * math.sin(math.pi * min(v * 1.15, 1.0)),
                -half + 2 * half * u, z_top + (z_foot - z_top) * v)
    grid = [[at(k / cols, r / rows) for k in range(cols + 1)] for r in range(rows + 1)]
    per = cols // stripes
    _sheet(b, grid, [_k("stripes")[(k // per) % 2] for k in range(cols)])
    return at


def _rail_y(f):  # the railing's line: on the outrigger, then in to the gunwale towards the bow
    return _half(f) + 0.05 - 0.08 * min(max((f - 0.84) / 0.04, 0.0), 1.0)


def _bow_edge(f):  # the depth (s, 0 gunwale - 1 keel) of the ochre strake over the pitch: 0.5, sweeping down at the bow
    return 0.5 + 0.42 * min(max((f - 0.78) / 0.12, 0.0), 1.0)


def limb(*args, **kw):  # a tapering smooth tube along points (bo_corral)
    return __import__("bo_corral").limb(*args, **kw)


def _spiral_tail(b, white, blue, mt):
    """The frigate's stern ornament (ch. 48a, Atlantean spirals, ch. 6): her stern carried up out of the hull in a
    pearl-white block and on up aft into a sea-blue spiral like a shell's, curling forward and in on itself over the
    stern, banded in orichalc, an orichalc knob at its heart (her frame)."""
    z0 = _top(0.0)
    before_ = set(b.bm.verts)
    limb(b, [(0.26, 0.0, z0 - 0.3), (0.08, 0.0, z0 - 0.08), (-0.02, 0.0, z0 + 0.06)], [0.08, 0.09, 0.07], white,
         fine=b.detail)
    for v in [v for v in b.bm.verts if v not in before_]:
        v.co.y *= 0.8
    cx, cz = 0.02, z0 + 0.3
    n = 26 if b.detail else 8
    pts, rad = [], []
    for i in range(n + 1):  # from below its middle, aft, over the top, forward and down, in on itself (1.4 turns)
        u = i / n
        a = math.radians(-90 - 500 * u)
        r = 0.28 * math.exp(-2.1 * u)
        pts.append((cx + r * math.cos(a), 0.0, cz + r * math.sin(a)))
        rad.append(0.068 * (1 - u) ** 1.3 + 0.01)
    before_ = set(b.bm.verts)
    limb(b, pts, rad, blue, fine=b.detail)
    for v in [v for v in b.bm.verts if v not in before_]:
        v.co.y *= 0.75  # a shell's whorl, flatter across her
    if b.detail:
        for i in range(3, n - 2, 4):  # orichalc bands round the whorl
            c, q = pts[i], pts[i + 1]
            d = (q[0] - c[0], q[2] - c[2])
            ln = math.hypot(*d) or 1.0
            nx, nz = -d[1] / ln, d[0] / ln
            r = rad[i] + 0.006
            ring = [(c[0] + nx * r * math.cos(g), 0.75 * r * math.sin(g), c[2] + nz * r * math.cos(g))
                    for g in [2 * math.pi * k / 10 for k in range(11)]]
            b.tube_path(_T(ring), t(0.007), mt, sides=4, stage=0.96, caps=False)
        e = pts[-1]
        limb(b, [(e[0], 0.0, e[2] + 0.02), (e[0], 0.0, e[2]), (e[0], 0.0, e[2] - 0.02)], [0.018, 0.03, 0.012], mt)


def _siphon(b, mt):
    """The frigate's Atlantean Fire (P:15-18, L-133; ours): on her foredeck a bronze tank on a block, banded in
    orichalc, its pump handle aft, its pipe out over her starboard bow ending in an orichalc beast's mouth (her
    frame). Slot 4 of the wharf (her orichalc in) or her wharf's fire at sea (boot.gd)."""
    f = 0.79
    x, z = LEN * f, _top(f) + 0.03
    b.box(t(x - 0.07), t(-0.07), t(z), t(0.14), t(0.14), t(0.04), "dark_wood", stage=0.96, tint=0.4)
    sd = 14 if b.detail else 6
    b.lathe(t(x), t(0.0), t(z + 0.04), [(t(0.0), 0), (t(0.06), 0), (t(0.075), t(0.05)), (t(0.07), t(0.14)),
                                        (t(0.035), t(0.18)), (t(0.0), t(0.19))], "bronze", sides=sd, stage=0.96)
    if b.detail:
        for zb in (0.06, 0.13):
            b.lathe(t(x), t(0.0), t(z + 0.04 + zb), [(t(0.074), 0), (t(0.08), t(0.004)), (t(0.08), t(0.016)),
                                                    (t(0.074), t(0.02))], mt, sides=sd, stage=0.97)
        b.log(_T([(x - 0.03, 0.0, z + 0.22)])[0], _T([(x - 0.2, 0.0, z + 0.26)])[0], t(0.008), sides=4, stage=0.97)
    pipe = [(x + 0.03, 0.0, z + 0.2), (x + 0.2, 0.05, z + 0.21), (LEN * 0.95, 0.15, _top(0.95) + 0.12),
            (LEN * 0.95 + 0.08, 0.2, _top(0.95) + 0.09)]
    b.tube_path(_T(pipe[:-1]), t(0.016 if b.detail else 0.024), "bronze", sides=6 if b.detail else 3, stage=0.96)
    limb(b, [pipe[-2], pipe[-1], (pipe[-1][0] + 0.04, pipe[-1][1] + 0.02, pipe[-1][2] - 0.01)], [0.02, 0.03, 0.04],
         mt, fine=b.detail)


@makes("cloth")
def ship(b, rng, furled=True, sea=False):
    """The finished trireme on the slip (slot 3), after the owner's photograph of a model trireme (2026-12-02): her
    bottom payed with pitch (black), her topsides in ochre strakes with a green wale, the bow green with a great
    eye; the bronze ram of three fins with a small ram over it; the outrigger box along each side with its oars out
    in two rows; a planked deck with an ochre railing; the main mast amidships and the raked foremast at the bow,
    each with a square sail in red and white stripes, and their rigging; two steering oars, a striped awning over
    the helmsman and the stern ornament curling up and forward with a red pennant."""
    before = set(b.bm.verts)
    hull_part = "pitched_wood"
    ochre, green = _k("dress")
    mt, st = _k("metal"), _k("stripes")  # the metal of her fittings, her cloth's two colours

    def paint(f, s):  # from the gunwale down: ochre behind the outrigger, the green wale under it, an ochre
        # strake, then the pitch; at the bow (as on the owner's photograph) a green panel round the eye from the
        # gunwale's ochre cap down almost to the ram, edged below by the ochre strake sweeping down to it
        edge = _bow_edge(f)
        if s > edge + 0.05:
            return None
        if s > edge - 0.05 or f < 0.08:
            return ochre
        if f > 0.8:
            return ochre if s < 0.05 else green
        return green if s > 0.26 else ochre
    if b.detail:
        FI.hull(b, 0.0, LEN, 0.0, ZK, WID, DEP, hull_part, tint=0.5, sections=40, around=40, sheer=SHEER, paint=paint,
                levels=lambda f: [(0.05, 1), (0.26, 4), (_bow_edge(f) - 0.05, 9), (_bow_edge(f) + 0.05, 11)])
    else:
        FI.hull(b, 0.0, LEN, 0.0, ZK, WID, DEP, hull_part, tint=0.5, sections=10, around=6, sheer=SHEER,
                paint=lambda f, s: green if f > 0.82 and s < 0.8 else (ochre if s < 0.4 else None))
    b.tube_path(_T([(LEN * f, 0.0, _bottom(f)) for f in [0.03 + 0.83 * i / 16 for i in range(17)]]), t(0.035),
                hull_part, sides=8 if b.detail else 4, stage=0.9)  # her keel (the stem and stern built over it)
    limb = __import__("bo_corral").limb
    # The forefoot: the keel carried forward low to the ram, and the ram on it.
    fz = _bottom(0.86) + 0.04
    limb(b, [(LEN * 0.86, 0.0, fz), (LEN + 0.04, 0.0, ZK + 0.13)], [0.05, 0.075], hull_part, fine=b.detail)
    rz = ZK + 0.13
    def flat(pts, radii, squash, axis=2):  # a tapering bronze limb pressed flat (a fin, the cutting edge)
        before_ = set(b.bm.verts)
        limb(b, pts, radii, mt, fine=b.detail)
        c = t(pts[0][axis])
        for v in [v for v in b.bm.verts if v not in before_]:
            v.co[axis] = c + (v.co[axis] - c) * squash
    # the ram (owner 2026-12-02: simpler and smaller): a tapering bronze head with one blade along it, flat at the tip
    limb(b, [(LEN - 0.02, 0.0, rz), (LEN + 0.12, 0.0, rz - 0.005), (LEN + 0.22, 0.0, rz - 0.01)], [0.075, 0.055, 0.03],
         mt, fine=b.detail)
    flat([(LEN - 0.02, 0.0, rz), (LEN + 0.25, 0.0, rz - 0.01)], [0.1, 0.03], 0.22)
    flat([(LEN + 0.25, 0.0, rz - 0.06), (LEN + 0.25, 0.0, rz + 0.04)], [0.03, 0.03], 0.35, axis=1)  # the edge
    # the cutwater: her bow closed down to the forefoot, a deep thin timber
    before_ = set(b.bm.verts)
    limb(b, [(LEN * 0.88, 0.0, (_bottom(0.88) + fz) / 2), (LEN * 0.94, 0.0, (_bottom(0.94) + rz + 0.05) / 2 + 0.02),
             (LEN - 0.01, 0.0, (_bottom(1.0) + rz) / 2)], [0.03, 0.08, (_bottom(1.0) - rz) / 2 + 0.03], hull_part,
         fine=b.detail)
    for v in [v for v in b.bm.verts if v not in before_]:
        v.co.y *= 0.35
    # The stem (the owner's photograph): a broad ochre timber up her bow from the cutwater, leaning forward over
    # the small ram, its head curling back over the foredeck in a scroll with a bronze boss.
    zt1 = _top(1.0)
    before_ = set(b.bm.verts)
    limb(b, [(LEN - 0.03, 0.0, rz + 0.08), (LEN + 0.01, 0.0, zt1 - 0.25), (LEN + 0.04, 0.0, zt1 - 0.02),
             (LEN + 0.03, 0.0, zt1 + 0.1), (LEN - 0.03, 0.0, zt1 + 0.17), (LEN - 0.09, 0.0, zt1 + 0.15),
             (LEN - 0.09, 0.0, zt1 + 0.09)], [0.06, 0.055, 0.05, 0.042, 0.034, 0.028, 0.024], ochre, fine=b.detail)
    for v in [v for v in b.bm.verts if v not in before_]:
        v.co.y *= 0.5
    if b.detail:
        for side in (-1, 1):  # the scroll's bosses
            limb(b, [(LEN - 0.04, side * 0.012, zt1 + 0.13), (LEN - 0.04, side * 0.026, zt1 + 0.13)], [0.03, 0.022],
                 mt)
    pz = zt1 - 0.16  # the small ram over the cutwater, on the stem: a bronze beast's head with a snout
    limb(b, [(LEN + 0.0, 0.0, pz + 0.01), (LEN + 0.09, 0.0, pz), (LEN + 0.17, 0.0, pz - 0.015)],
         [0.05, 0.035, 0.018], mt, fine=b.detail)
    if b.detail:
        for side in (-1, 1):  # its flanges against the planking
            b.tube_path(_T([(LEN - 0.04, side * 0.03, pz + 0.05), (LEN + 0.06, side * 0.03, pz + 0.035),
                            (LEN + 0.06, side * 0.03, pz - 0.035), (LEN - 0.04, side * 0.03, pz - 0.05)]), t(0.008),
                        mt, sides=4, stage=0.96)
    if b.detail:
        for side in (-1, 1):
            FI.boat_eye(b, 0.0, LEN, 0.0, _top(1.0) - SHEER[1], side, half=WID / 2, depth=DEP, sheer=SHEER[1],
                        back=0.5, scale=1.7, iris=_k("iris"))
    # The catheads: a round beam across her bow, its ends out over the eyes, each capped with a bronze boss.
    fc = 0.91
    hc = _half(fc) + 0.09
    b.log((t(LEN * fc), t(-hc), t(_top(fc) - 0.05)), (t(LEN * fc), t(hc), t(_top(fc) - 0.05)),
          t(0.032 if b.detail else 0.04), sides=8 if b.detail else 4, stage=0.95, tint=0.45)
    if b.detail:
        for side in (-1, 1):
            limb(b, [(LEN * fc, side * (hc - 0.004), _top(fc) - 0.05), (LEN * fc, side * (hc + 0.014), _top(fc) - 0.05)],
                 [0.04, 0.03], mt)
    if _k("fire") and b.detail is not None:  # the frigate: the siphon of her Atlantean Fire on the foredeck
        prev = b.store
        if prev is not None or sea:  # shown while the wharf holds her orichalc, at sea when her wharf gave it
            b.store = (4, GD.code("orichalc"), 1)
        _siphon(b, mt)
        b.store = prev
    # The outrigger: a box along each side out from her gunwale, ochre, the upper oars' tholes under its lid.
    fs = [0.2 + (0.84 - 0.2) * i / (16 if b.detail else 4) for i in range((16 if b.detail else 4) + 1)]
    for side in (-1, 1):
        secs = []
        for i, f in enumerate(fs):
            out = 0.1 * min(1.0, 0.35 + 0.65 * min(i, len(fs) - 1 - i) / 2)
            h, z = _half(f), _top(f)
            loop = [(LEN * f, side * h, z + 0.005), (LEN * f, side * (h + out), z + 0.005),
                    (LEN * f, side * (h + out), z - 0.13), (LEN * f, side * h, z - 0.1)]
            secs.append(loop if side > 0 else list(reversed(loop)))
        _loft(b, secs, ochre, tint=0.55)
    # The deck from stern to bow over her gunwales, in planks; an ochre railing along its sides on the outrigger.
    df = [0.04 + 0.9 * i / (24 if b.detail else 6) for i in range((24 if b.detail else 6) + 1)]
    n = 5 if b.detail else 1
    for k in range(n):
        u0, u1 = -1 + 2 * k / n + (0.006 if b.detail else 0), -1 + 2 * (k + 1) / n - (0.006 if b.detail else 0)
        secs = []
        for f in df:
            h, z = _half(f) * 0.98, _top(f)
            secs.append([(LEN * f, u0 * h, z + 0.03), (LEN * f, u1 * h, z + 0.03), (LEN * f, u1 * h, z),
                         (LEN * f, u0 * h, z)])
        _loft(b, secs, "lath", tint=0.45 + 0.15 * ((k * 7) % 3) / 2)  # fresh pale boards
    rf = [0.17 + (0.95 - 0.17) * i / (26 if b.detail else 6) for i in range((26 if b.detail else 6) + 1)]
    for side in (-1, 1):
        rail = [(LEN * f, side * _rail_y(f), _top(f) + 0.13) for f in rf]
        b.tube_path(_T(rail), t(0.012 if b.detail else 0.02), ochre, sides=6 if b.detail else 3, stage=0.95,
                    tint=0.6)
        for f in rf[::1 if b.detail else 5]:
            b.log((t(LEN * f), t(side * _rail_y(f)), t(_top(f) + 0.005)),
                  (t(LEN * f), t(side * _rail_y(f)), t(_top(f) + 0.13)), t(0.009 if b.detail else 0.016),
                  sides=4 if b.detail else 3, stage=0.95, tint=0.6)
    # Her oars out of the outrigger (the upper row) and of the ports below it (the lower row), blades down.
    for side in (-1, 1):
        for row, (n_, root_out, root_dz, tip_z) in enumerate(((14, 0.1, -0.12, 0.44), (13, 0.0, -0.24, 0.34))
                                                              if b.detail else ((14 if sea else 5, 0.1, -0.12, 0.4),)):
            b.loop = (1 if side < 0 else 2) if sea and b.detail else None  # at sea: each side's oars pull together
            for k in range(n_):
                f = OAR_F[0] + (OAR_F[1] - OAR_F[0]) * (k + 0.5 * row) / (n_ - 1 + 0.5 * row)
                root = (LEN * f, side * (_half(f) + root_out - 0.02), _top(f) + root_dz)
                tip = ((LEN * f - 0.05, side * (SEA_OAR_TIP - 0.06 * row), SEA_LINE - 0.07) if sea else
                       (LEN * f - 0.3, side * (OAR_TIP - 0.05 * row), tip_z))
                b.log(_T([root])[0], _T([tip])[0], t(0.011 if b.detail else 0.016 if sea else 0.02),
                      sides=4 if b.detail else 3, stage=0.96, tint=0.55)
                if b.detail:  # its blade, along the shaft's last span: widening, then rounded, pressed flat
                    p = tuple(root[c] + (tip[c] - root[c]) * 0.74 for c in range(3))
                    q = tuple(root[c] + (tip[c] - root[c]) * 0.96 for c in range(3))
                    before_ = set(b.bm.verts)
                    limb(b, [p, q, tip], [0.013, 0.04, 0.02], "wood", tint=0.6)
                    c = t(q[0])
                    for v in [v for v in b.bm.verts if v not in before_]:
                        v.co.x = c + (v.co.x - c) * 0.25
                    if row == 1:  # the lower oars' leather sleeves at the ports, dark with tallow
                        e = tuple(root[c_] + (tip[c_] - root[c_]) * 0.07 for c_ in range(3))
                        limb(b, [root, e], [0.024, 0.014], "dark_wood", fine=False)
        if sea and not b.detail:  # far off, her blades in a row seen end on: one board across her side
            f = (OAR_F[0] + OAR_F[1]) / 2
            r_ = (LEN * f, side * (_half(f) + 0.08), _top(f) - 0.12)
            tp = (LEN * f - 0.05, side * SEA_OAR_TIP, SEA_LINE - 0.07)
            at = [tuple(r_[c] + (tp[c] - r_[c]) * u for c in range(3)) for u in (0.74, 1.0)]
            _sheet(b, [[(p[0], -p[1], p[2] + dz) for p in at] for dz in (0.035, -0.035)], ["wood"], tint=0.6)
    b.loop = None
    # Two steering oars at her stern quarters, slanting down and aft.
    for side in (-1, 1):
        f = 0.12
        top = (LEN * f, side * (_half(f) + 0.05), _top(f) + 0.04)
        foot = (LEN * 0.0 - 0.08, side * (_half(f) + 0.12), _bottom(0.12) + 0.04)
        b.log(_T([top])[0], _T([foot])[0], t(0.018), sides=5, stage=0.96, tint=0.45)
        if b.detail:
            b.box(t(foot[0] - 0.02), t(foot[1] - 0.012), t(foot[2] - 0.02), t(0.2), t(0.024), t(0.1), "wood",
                  stage=0.96, tint=0.5)
            # its tiller inboard over the gunwale, and the bracket it turns in
            b.log(_T([top])[0], _T([(top[0] + 0.07, side * (_half(f) - 0.05), top[2] + 0.02)])[0], t(0.01), sides=4,
                  stage=0.96, tint=0.45)
            b.box(t(LEN * f - 0.04), t(side * (_half(f) + 0.0) - 0.03), t(_top(f) - 0.02), t(0.08), t(0.06),
                  t(0.05), "dark_wood", stage=0.95, tint=0.4)
    # The helmsman's awning over the stern deck: a half barrel of cloth in red and white stripes across her, its
    # foot on the deck along both sides (following her sheer and her narrowing stern), on three hoops.
    if b.detail:
        fa = (0.14, 0.25)
        def arch(f, r_, out=0.0):  # the awning's section at f: its foot on the deck, 0.8 of her half beam wide
            ra = 0.8 * _half(f) + out
            za = _top(f) + 0.03
            return [(LEN * f, ra * math.cos(math.pi * r_ / 8), za + 0.9 * ra * math.sin(math.pi * r_ / 8))
                    for r_ in range(9)]
        grid = [[arch(fa[0] + (fa[1] - fa[0]) * k / 6, 0)[r_] for k in range(7)] for r_ in range(9)]
        _sheet(b, grid, list(st) * 3)
        for f in (fa[0], (fa[0] + fa[1]) / 2, fa[1]):  # its hoops, over the cloth
            b.tube_path(_T(arch(f, 0, 0.008)), t(0.008), "wood", sides=4, stage=0.95, tint=0.4)
        b.tube_path(_T([arch(fa[0], 4, 0.008)[4], arch(fa[1], 4, 0.008)[4]]), t(0.008), "wood", sides=4,
                    stage=0.95, tint=0.4)  # the ridge pole
    # The stern ornament (the owner's photograph): her stern carried up out of the hull in a block, and from it a
    # fan of seven curved ribs rising up and aft side by side, spreading apart as they rise and curling forward over
    # the stern, each ending in a bronze knob; a bronze bar binds them halfway; ochre.
    if _k("tail") == "spiral":  # the frigate (ch. 48a): her stern curled up into a sea-shell spiral
        _spiral_tail(b, ochre, green, mt)
    else:
        z0 = _top(0.0)
        before_ = set(b.bm.verts)
        limb(b, [(0.26, 0.0, z0 - 0.3), (0.08, 0.0, z0 - 0.08), (-0.04, 0.0, z0 + 0.08)], [0.08, 0.09, 0.07], ochre,
             fine=b.detail)
        for v in [v for v in b.bm.verts if v not in before_]:
            v.co.y *= 0.8
        nk = 7 if b.detail else 3
        for k in range(nk):
            y = (k - (nk - 1) / 2) * (0.03 if b.detail else 0.07)
            h = 1.0 - 0.025 * abs(k - (nk - 1) / 2)
            pts = [(-0.02, y * 0.6, z0 + 0.02), (-0.13, y, z0 + 0.25 * h), (-0.2, y * 1.5, z0 + 0.5 * h),
                   (-0.17, y * 2.0, z0 + 0.7 * h), (-0.06, y * 2.4, z0 + 0.82 * h), (0.06, y * 2.6, z0 + 0.8 * h),
                   (0.11, y * 2.6, z0 + 0.72 * h)]
            limb(b, pts, [0.03, 0.028, 0.025, 0.02, 0.016, 0.013, 0.011], ochre, fine=b.detail)
            if b.detail:
                e = (0.115, y * 2.6, z0 + 0.7 * h)  # a bronze knob on its curled end
                limb(b, [(e[0], e[1], e[2] + 0.012), (e[0] + 0.004, e[1], e[2] - 0.008), (e[0] - 0.004, e[1], e[2] - 0.024)],
                     [0.017, 0.018, 0.005], mt)
        if b.detail:
            b.tube_path(_T([(-0.2, -0.15, z0 + 0.5), (-0.2, 0.15, z0 + 0.5)]), t(0.012), mt, sides=6, stage=0.96)
    # A staff at her stern with a red pennant streaming aft.
    sx_ = 0.16 if _k("tail") == "fan" else 0.42  # the frigate's clear of her spiral
    fp = 0.034 if _k("tail") == "fan" else sx_ / LEN
    sz0, sz1 = _top(fp) + 0.02, _top(fp) + 0.6
    b.log((t(sx_), 0, t(sz0)), (t(sx_), 0, t(sz1)), t(0.01 if b.detail else 0.016), sides=4, stage=0.95)
    if b.detail:
        _sheet(b, [[(sx_ - 0.01, 0.0, sz1 - 0.02), (sx_ - 0.14, 0.0, sz1 - 0.05), (sx_ - 0.24, 0.0, sz1 - 0.02)],
                   [(sx_ - 0.01, 0.0, sz1 - 0.16), (sx_ - 0.13, 0.0, sz1 - 0.14), (sx_ - 0.24, 0.0, sz1 - 0.03)]],
               [st[0], st[0]])
    # The main mast amidships with its yard and sail; the foremast raked forward at the bow with its small sail.
    xm = LEN * MAST_F
    b.log((t(xm), 0, t(_top(MAST_F) - 0.2)), (t(xm), 0, t(MAST_TOP)), t(0.032 if b.detail else 0.04),
          sides=8 if b.detail else 4, stage=0.95, tint=0.5)
    xf, zf = LEN * FORE_F, _top(FORE_F) + 0.03
    top_f = (xf + FORE_TOP[0], 0.0, FORE_TOP[1])
    b.log((t(xf), 0, t(zf - 0.15)), _T([top_f])[0], t(0.022 if b.detail else 0.03), sides=6 if b.detail else 3,
          stage=0.95, tint=0.5)
    fy = (xf + FORE_TOP[0] * 0.9 + 0.03, FORE_TOP[1] - 0.18)
    for (yx, yz, yh) in ((xm + 0.04, YARD_Z, YARD_HALF), (fy[0], fy[1], 0.39)):  # the yards across, aloft
        b.log((t(yx), t(-yh - 0.04), t(yz)), (t(yx), t(yh + 0.04), t(yz)), t(0.02 if b.detail else 0.03),
              sides=6 if b.detail else 3, stage=0.95, tint=0.45)
    if furled:  # on the slip (owner 2026-12-02): each sail brailed up under its yard and furled there, the stripes
        # in turns along the roll, tied with gaskets (as the fishing boat's furled sail, ch. 25, but aloft)
        for (yx, yz, yh, rr) in ((xm + 0.04, YARD_Z, YARD_HALF - 0.04, 0.055), (fy[0], fy[1], 0.35, 0.038)):
            n_ = 5
            span = 2 * yh / n_
            for k in range(n_):
                ya, yb = -yh + k * span, -yh + (k + 1) * span
                ra = rr * (0.65 + 0.35 * math.sin(math.pi * (k + 0.0) / n_))
                rb = rr * (0.65 + 0.35 * math.sin(math.pi * (k + 1.0) / n_))
                b.tube_path(_T([(yx + 0.01, ya, yz - rr), (yx + 0.01, yb, yz - rr)]),
                            lambda u, ra=ra, rb=rb: t(ra + (rb - ra) * u), st[k % 2],
                            sides=10 if b.detail else 4, stage=0.95, caps=k in (0, n_ - 1), tint=0.55)
            if b.detail:
                for k in range(1, 2 * n_):  # the gaskets round yard and roll
                    gy = -yh + k * span / 2
                    g = rr * (0.65 + 0.35 * math.sin(math.pi * k / (2 * n_))) + 0.006
                    ring = [(yx + 0.01 + g * math.cos(a_), gy, yz - g * 0.95 + g * math.sin(a_))
                            for a_ in [2 * math.pi * i / 10 for i in range(11)]]
                    b.tube_path(_T(ring), t(0.005), "rope", sides=4, stage=0.96, caps=False)
        main = fore = None
    else:  # under sail (the trireme at sea): the striped sails set
        main = _sail(b, xm + 0.065, YARD_Z - 0.02, SAIL_FOOT, YARD_HALF - 0.02, 5, 0.18)
        fore = _sail(b, fy[0] + 0.02, fy[1] - 0.02, fy[1] - 0.56, 0.36, 5, 0.09)
    if b.detail:
        # The railing's middle rail.
        for side in (-1, 1):
            b.tube_path(_T([(LEN * f, side * _rail_y(f), _top(f) + 0.07) for f in rf]), t(0.008), ochre,
                        sides=4, stage=0.95, tint=0.5)
        # The outrigger's lower rim, dark, and the uprights framing its side.
        for side in (-1, 1):
            ofs = fs[2:-2]  # where the box stands full out
            b.tube_path(_T([(LEN * f, side * (_half(f) + 0.104), _top(f) - 0.125) for f in ofs]), t(0.009),
                        "dark_wood", sides=4, stage=0.96, tint=0.4)
            b.tube_path(_T([(LEN * f, side * (_half(f) + 0.104), _top(f) - 0.004) for f in ofs]), t(0.008),
                        ochre, sides=4, stage=0.96, tint=0.7)
            for f in ofs:
                b.log((t(LEN * f), t(side * (_half(f) + 0.104)), t(_top(f) - 0.118)),
                      (t(LEN * f), t(side * (_half(f) + 0.104)), t(_top(f) - 0.012)), t(0.007), sides=4, stage=0.96,
                      tint=0.35)
        # Two wales along her sides, raised strakes: green under the outrigger, ochre over the pitch.
        for wale, part_, f1 in ((lambda f: 0.27, green, 0.8), (_bow_edge, ochre, 0.97)):
            for side in (-1, 1):
                pts = []
                for f in [0.06 + (f1 - 0.06) * i / 28 for i in range(29)]:
                    s_ = wale(f)
                    w = _half(f)
                    d = DEP * (0.55 + 0.45 * math.sin(math.pi * f))
                    c = math.sqrt(1 - s_ * s_)
                    pts.append((LEN * f, side * (w * c + 0.012 * c), _top(f) - d * s_ - 0.012 * s_))
                b.tube_path(_T(pts), t(0.014), part_, sides=5, stage=0.95, tint=0.45)
        # On the deck: the mast's step block, two hatches to the rowers' benches, a coil of rope aft.
        b.box(t(xm - 0.07), t(-0.07), t(_top(MAST_F) + 0.03), t(0.14), t(0.14), t(0.05), "dark_wood", stage=0.96,
              tint=0.45)
        for fh in (0.3, 0.68):
            zh = _top(fh) + 0.03
            b.box(t(LEN * fh - 0.11), t(-0.09), t(zh), t(0.22), t(0.18), t(0.012), "dark_wood", stage=0.96,
                  tint=0.2)
            for (bx, by, sx, sy) in ((-0.13, -0.11, 0.26, 0.02), (-0.13, 0.09, 0.26, 0.02), (-0.13, -0.09, 0.02, 0.18),
                                     (0.11, -0.09, 0.02, 0.18)):
                b.box(t(LEN * fh + bx), t(by), t(zh), t(sx), t(sy), t(0.03), "dark_wood", stage=0.96, tint=0.5)
        fr = 0.78  # on the foredeck, clear of the awning
        b.lathe(t(LEN * fr), t(0.0), t(_top(fr) + 0.03), [(t(0.07), 0), (t(0.07), t(0.035)), (t(0.025), t(0.035))],
                "rope", sides=12, stage=0.96)
        # The mast heads: a block at each, and a gilt finial on the main.
        b.box(t(xm - 0.04), t(-0.04), t(MAST_TOP - 0.1), t(0.08), t(0.08), t(0.08), "dark_wood", stage=0.96, tint=0.4)
        limb(b, [(xm, 0.0, MAST_TOP), (xm, 0.0, MAST_TOP + 0.04), (xm, 0.0, MAST_TOP + 0.07)], [0.02, 0.025, 0.008],
             mt)
        for side in (-1, 1):  # the yards' lifts from the mastheads
            b.tube_path(_T([(xm, 0.0, MAST_TOP - 0.06), (xm + 0.04, side * (YARD_HALF - 0.02), YARD_Z + 0.01)]),
                        t(0.004), "rope", sides=4, stage=0.97)
            b.tube_path(_T([top_f, (fy[0], side * 0.36, fy[1] + 0.01)]), t(0.004), "rope", sides=4, stage=0.97)
        if not furled:  # the brails up the main sail's face, the foot ropes
            for k in range(1, 7):
                b.tube_path(_T([main(k / 7, v / 6, 0.012) for v in range(7)]), t(0.004), "rope", sides=3, stage=0.97)
            b.tube_path(_T([main(k / 10, 1.0, 0.004) for k in range(11)]), t(0.006), "rope", sides=4, stage=0.97)
            b.tube_path(_T([fore(k / 6, 1.0, 0.004) for k in range(7)]), t(0.005), "rope", sides=4, stage=0.97)
            for k in (1, 2, 3):
                b.tube_path(_T([fore(k / 4, v / 4, 0.01) for v in range(5)]), t(0.004), "rope", sides=3, stage=0.97)
    if b.detail:  # the rigging, rope: stays fore and aft, shrouds aft of the sail, the sail's sheets
        rope = [((xm, 0.0, MAST_TOP - 0.02), top_f), (top_f, (LEN + 0.0, 0.0, _top(1.0) + 0.2))]
        for side in (-1, 1):
            for fsh in (MAST_F - 0.05, MAST_F - 0.1, 0.3):  # two shrouds and a backstay to each quarter
                rope.append(((xm, 0.0, MAST_TOP - 0.05), (LEN * fsh, side * (_half(fsh) + 0.05), _top(fsh) + 0.13)))
            if not furled:
                fsh = MAST_F - 0.16
                rope.append(((xm + 0.065, side * (YARD_HALF - 0.03), SAIL_FOOT + 0.01),
                             (LEN * fsh, side * (_half(fsh) + 0.05), _top(fsh) + 0.13)))
        for a, c in rope:
            b.tube_path(_T([a, c]), t(0.005), "rope", sides=4, stage=0.97)
    (_place_sea if sea else _place)(b, before)


def trireme_at_sea(b, rng, kind="trireme"):
    """The trireme on the water (the `trireme` walker, boot.gd BOAT_WALKERS): the finished ship with her sails set
    and her oars out in the water, her bow east, her middle on the plot's middle. Her work loop is her rowing:
    each side's oars (groups 1 and 2) dip at the bow end, pull aft through the water, rise and swing forward."""
    from mathutils import Matrix, Vector
    global KIND
    KIND = kind
    b.water_north = 0.0  # she lies within the plot
    x0, x1 = SEA_X0 - 0.4, SEA_X0 + LEN + 0.35
    zb, zd = WATER - 0.25, SEA_DZ + 1.5
    b.prop("trireme", t(x0), t(SEA_C - 0.72), t(zb), t(x1), t(SEA_C + 0.72), t(zd))
    b.prop("trireme rig", t(x0), t(SEA_C - 0.95), t(zd), t(x1 + 0.2), t(SEA_C + 0.95), t(SEA_DZ + 3.0))
    o0, o1 = SEA_X0 + LEN * OAR_F[0] - 0.25, SEA_X0 + LEN * OAR_F[1] + 0.2
    for side in (-1, 1):
        y0, y1 = sorted((SEA_C + side * 0.72, SEA_C + side * (SEA_OAR_TIP + 0.06)))
        b.prop("trireme oars %d" % side, t(o0), t(y0), t(zb), t(o1), t(y1), t(zd))
    ship(b, rng, furled=False, sea=True)
    if not b.detail:
        return

    def pose(time):
        a = 2 * math.pi * time / ROW_PERIOD
        out = {}
        for g, side in ((1, -1), (2, 1)):
            # the tholes' line along her side (Blender y is the plot's -y: her side -1 lies at plot y SEA_C + 0.43)
            pivot = Vector((0.0, -t(SEA_C - side * 0.43), t(SEA_DZ + _top(0.5) - 0.15)))
            lift = math.radians(9) * max(0.0, -math.sin(a)) ** 0.8  # out of the water on the way forward
            sweep = 0.11 * math.cos(a)  # forward at the catch, aft at the finish
            out[g] = (Matrix.Translation(Vector((t(sweep), 0.0, 0.0))) @ Matrix.Translation(pivot) @
                      Matrix.Rotation(side * lift, 4, "X") @ Matrix.Translation(-pivot))
        return out
    b.loop_anim = (ROW_PERIOD, pose)
    b.loop_allow = ("trireme", "trireme oars -1", "trireme oars 1")


def shores(b, rng):
    """Shores from the slip's floor holding her upright, either side (stages 2-3 and the finished ship)."""
    for y in (1.7, 2.9, 4.1):
        f = _f(y)
        for side in (-1, 1):
            b.log((t(SHIP_X + side * 0.62), t(y), t(FLOOR)), (t(SHIP_X + side * (_half(f) * 0.92)), t(y),
                                                             t(_top(f) - 0.2)), t(0.018), sides=5 if b.detail else 3, stage=0.92, tint=0.45)


def slip(b, rng):
    """The quay either side, the paved slip and its ramp down under the water, the ways and the keel blocks."""
    import bmesh  # noqa: F401
    x0, x1 = SLIP
    for qx0, qx1 in ((0.0, x0), (x1, 6.0)):
        b.solid("quay %d" % int(qx0), t(qx0), 0, t(WATER - 0.15), t(qx1), t(QUAY), t(0.04), block="quay")
        n = max(1, int(round((qx1 - qx0) / 0.5))) if b.detail else 1
        w = (qx1 - qx0) / n
        for k in range(n):
            b.cbox(t(qx0 + k * w + 0.005), 0, t(WATER - 0.15), t(w - 0.01), t(QUAY), t(0.19 - WATER), t(0.02), "stone",
                   stage=0.05, tint=rng.uniform(0.35, 0.6))
    # The slip's paving on land, in slabs.
    b.solid("slip", t(x0), 0, 0, t(x1), t(6.0), t(FLOOR), block="slip")
    rows = 12 if b.detail else 1
    for k in range(rows):
        yy, dy = k * 6.0 / rows, 6.0 / rows
        for j, (sx0, sx1) in enumerate(((x0, 3.0), (3.0, x1)) if b.detail else ((x0, x1),)):
            off = 0.25 if (k + j) % 2 else 0.0
            b.cbox(t(sx0 + 0.005), t(yy + 0.005), 0, t(sx1 - sx0 - 0.01), t(dy - 0.01), t(FLOOR), t(0.01), "stone_cool",
                   stage=0.06, tint=rng.uniform(0.4, 0.65) + 0 * off)
    # The ramp: a sloping slab from the quay's edge down under the water.
    b.solid("ramp", t(x0), t(RAMP), t(WATER - 0.15), t(x1), 0, t(FLOOR), block="slip")
    zt0, zt1 = FLOOR, WATER - 0.12
    pts = [(x0, 0.0, zt0), (x1, 0.0, zt0), (x1, RAMP, zt1), (x0, RAMP, zt1)]
    bot = WATER - 0.15
    top = [b.bm.verts.new((t(x), -t(y), t(z))) for x, y, z in pts]
    low = [b.bm.verts.new((t(x), -t(y), t(bot))) for x, y, _ in pts]
    faces = [b.bm.faces.new(top), b.bm.faces.new(list(reversed(low)))]
    for i in range(4):
        faces.append(b.bm.faces.new([top[i], low[i], low[(i + 1) % 4], top[(i + 1) % 4]]))
    from bo_asset import STILL
    b._tag(faces, "stone_cool", 0.06, False, False, STILL, (0, 0), 0.45)
    # The ways: two greased timbers along the slip and down the ramp.
    for wx in WAYS:
        b.box(t(wx - 0.05), t(0.0), t(FLOOR), t(0.1), t(5.85), t(0.05), "dark_wood", stage=0.1, tint=0.3)
        b.log((t(wx), t(0.0), t(FLOOR + 0.025)), (t(wx), t(RAMP + 0.05), t(zt1 + 0.025)), t(0.04), sides=6,
              stage=0.1, tint=0.3)
    # The keel blocks under her keel, up to it.
    for y in (0.95, 1.6, 2.25, 2.9, 3.55, 4.2, 4.85):
        f = _f(y)
        zt = _bottom(f) - 0.035
        hb = zt - FLOOR
        for k in range(max(1, int(hb / 0.07)) if b.detail else 1):  # stacked timbers, crosswise
            h = hb / max(1, int(hb / 0.07)) if b.detail else hb
            b.box(t(SHIP_X - 0.16), t(y - 0.06), t(FLOOR + k * h), t(0.32), t(0.12), t(h - 0.004), "wood", stage=0.12,
                  tint=0.35 + 0.1 * (k % 2))
    b.prop("bollard", t(4.5), t(0.04), t(0.04), t(4.64), t(0.18), t(0.34))
    b.log((t(4.57), t(0.11), t(0.04)), (t(4.57), t(0.11), t(0.32)), t(0.05), sides=8, stage=0.4)


def shed(b, rng, room):
    """The shipwrights' shed by the quay (north-west: the camera, from the south, sees the timber in front of it):
    whitewashed mudbrick under tiles, its door east to the slip, a window south."""
    x, y, w, d = SHED
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=0.25, rng=rng)
    room(b, rng, x, y, w, d, 0.25, 1.75, thick=0.3, part=_k("walls"), plaster="plaster",
         doors=[("e", 0.25, 0.6, 1.4)], windows=[("s", "mid", 0.4, 0.9, 0.4)])
    D.tiled_roof(b, x, y, w, d, 0.25 + 1.75, 0.7 * D.ROOF_STEEP, rng, along_x=True, overhang=0.22)
    if _k("plinth"):  # the frigate's (ch. 6, as the chariot works, ch. 47): a sea-blue dado on the faces to the
        # camera, the door framed in orichalc, an orichalc shell on the east gable
        face, east = y + d + 0.035, x + w + 0.035
        b.box(t(x - 0.035), t(face), t(0.25), t(w + 0.07), t(0.012), t(0.2), _k("plinth"), stage=0.6)
        dy0, dy1 = y + 0.25, y + 0.85
        for by0, by1 in ((y - 0.035, dy0 - 0.06), (dy1 + 0.06, y + d + 0.035)):
            b.box(t(east), t(by0), t(0.25), t(0.012), t(by1 - by0), t(0.2), _k("plinth"), stage=0.6)
        for jy in (dy0 - 0.06, dy1):
            b.cbox(t(east), t(jy), t(0.25), t(0.03), t(0.06), t(1.4), t(0.006), "orichalc", stage=0.85, tint=0.55)
        b.cbox(t(east), t(dy0 - 0.09), t(0.25 + 1.4), t(0.035), t(dy1 - dy0 + 0.18), t(0.07), t(0.006), "orichalc",
               stage=0.85, tint=0.6)
        RF.shell_fan(b, east, y + d / 2, 0.25 + 1.75 + 0.1, 0.28, normal=(1, 0), stage=0.88, ribs=7 if b.detail else 3)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def timber(b, rng):
    """The timber for her: planks on two bearers, a stack a load (slot 0, 1-4)."""
    code = GD.code("wood")
    g = random.Random(b.name.replace("_lod1", "") + " timber")
    sw, sd = STACK
    for k, (x0, y0) in enumerate(STACKS):
        b.store = (0, code, k + 1)
        b.prop("timber %d" % k, t(x0), t(y0), 0, t(x0 + sw), t(y0 + sd), t(0.36))
        for e in (0.15, sd - 0.15):
            b.box(t(x0), t(y0 + e - 0.04), 0, t(sw), t(0.08), t(0.07), "dark_wood", stage=0.9, tint=0.35)
        for layer in range(4 if b.detail else 1):
            n = 4 if b.detail else 1
            for i in range(n):
                pw = sw / n
                h = 0.06 if b.detail else 0.26
                cut = g.uniform(0.0, 0.08) if b.detail else 0.0
                b.box(t(x0 + i * pw + 0.012), t(y0 + 0.01 + cut), t(0.07 + layer * 0.065), t(pw - 0.024),
                      t(sd - 0.02 - cut - g.uniform(0.0, 0.08) * b.detail), t(h), "wood", stage=0.95,
                      tint=g.uniform(0.4, 0.7))
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def armour(b, rng):
    """The armour for her marines: a Corinthian helmet with its crest on a low post, a shield leaning on its foot
    (slot 1, 1-4; as the armory's, ch. 42)."""
    code = GD.code("armor")
    g = random.Random(b.name.replace("_lod1", "") + " armour")
    crests = ("cloth", "sky_cloth", "saffron_cloth", "purple_cloth")
    for k, (cx, cy) in enumerate(ARMOUR):
        b.store = (1, code, k + 1)
        b.prop("armour load %d" % k, t(cx - 0.3), t(cy - 0.24), 0, t(cx + 0.3), t(cy + 0.24), t(1.05))
        b.box(t(cx - 0.03), t(cy - 0.12), 0, t(0.06), t(0.06), t(0.55), "dark_wood", stage=0.95, tint=0.45)
        M._helmet(b, cx, cy - 0.09, 0.55, g.uniform(0.35, 0.6), crest=crests[k % 4])
        M._shield(b, (cx + 0.02, cy + 0.04, 0.33), (0.0, 1.0, 0.3), g.uniform(0.4, 0.6), deco=b.detail)
    b.store = None


ORICHALC = (4.5, 3.3)  # the frigate's orichalc for her fire, waiting on a pallet (slot 5)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def orichalc(b, rng):
    """The frigate's orichalc for her Atlantean Fire (slot 5, 1 load: optional_inputs): three ox-hide ingots
    crossed on a pallet (as the refinery's, ch. 45)."""
    x0, y0 = ORICHALC
    b.store = (5, GD.code("orichalc"), 1)
    b.prop("orichalc", t(x0), t(y0), 0, t(x0 + 0.62), t(y0 + 0.62), t(0.28))
    b.box(t(x0 + 0.03), t(y0 + 0.03), 0, t(0.56), t(0.56), t(0.08), "wood", stage=0.9, tint=0.45)
    IN = __import__("bo_foundry").ingot
    for k, along in enumerate((True, False, True)):
        IN(b, x0 + 0.31, y0 + 0.31, 0.08 + 0.05 * k, along, 0.5 + 0.1 * k, part="orichalc")
    b.store = None


def ship_stages(b, rng):
    """Her stages on the slip (slot 2: 1 keel, 2 ribs, 3 planking; slot 3 finished)."""
    code = GD.code("wood")
    # Her props: the hull up to her awning, her rig over it (forward of the gantry's plank), the stern ornament
    # with its pennant (aft of it), her oars either side (forward of the gantry's posts).
    b.prop("trireme", t(SHIP_X - 0.72), t(BOW_Y - 0.5), t(FLOOR), t(SHIP_X + 0.72), t(STERN_Y + 0.3), t(1.5))
    b.prop("trireme rig", t(SHIP_X - 0.95), t(BOW_Y - 0.5), t(1.5), t(SHIP_X + 0.95), t(3.8), t(3.0))
    b.prop("trireme stern", t(SHIP_X - 0.25), t(5.1), t(1.5), t(SHIP_X + 0.25), t(STERN_Y + 0.3), t(2.15))
    y0 = STERN_Y - LEN * OAR_F[1] - 0.05
    y1 = STERN_Y - LEN * OAR_F[0] + 0.27
    for side in (-1, 1):
        b.prop("trireme oars %d" % side, t(SHIP_X + side * 0.72), t(y0), t(FLOOR), t(SHIP_X + side * (OAR_TIP + 0.04)),
               t(y1), t(1.0))
    b.store = (2, code, 1)
    ship_frame(b, rng, 1)
    b.store = (2, code, 2)
    ship_frame(b, rng, 2)
    shores(b, rng)
    b.store = (2, code, 3)
    ship_planking(b, rng)
    b.store = (3, code, 1)
    ship(b, rng)  # on her keel blocks: her oars out where the shores stood
    b.store = None


def gantry(b, rng):
    """The gantry across the slip: two posts braced, a beam with a pulley; a plank hoisted on its slings
    (the work loop: group 1 the plank, group 2 the rope from the pulley, stretched)."""
    x0, x1 = SLIP[0] + 0.02, SLIP[1] - 0.02
    y = GANTRY_Y
    for px in (x0, x1 - 0.12):
        b.prop("gantry post %d" % int(px), t(px), t(y - 0.35), t(FLOOR), t(px + 0.12), t(y + 0.35), t(PULLEY_Z + 0.2))
        b.box(t(px), t(y - 0.06), t(FLOOR), t(0.12), t(0.12), t(PULLEY_Z + 0.1 - FLOOR), "wood", stage=0.7, tint=0.4)
        for e in (-1, 1):  # braces fore and aft
            b.log((t(px + 0.06), t(y + e * 0.32), t(FLOOR)), (t(px + 0.06), t(y + e * 0.05), t(1.0)), t(0.025),
                  sides=5, stage=0.72, tint=0.45)
    b.box(t(x0 - 0.04), t(y - 0.07), t(PULLEY_Z + 0.1), t(x1 - x0 + 0.08), t(0.14), t(0.12), "wood", stage=0.74,
          tint=0.35)
    b.prop("gantry beam", t(x0 + 0.13), t(y - 0.08), t(PULLEY_Z - 0.12), t(x1 - 0.13), t(y + 0.08), t(PULLEY_Z + 0.22))
    b.lathe(t(SHIP_X), t(y), t(PULLEY_Z - 0.1), [(t(0.04), 0), (t(0.07), t(0.02)), (t(0.07), t(0.1)),
                                                 (t(0.04), t(0.12))], "wood", sides=10 if b.detail else 4, stage=0.76)
    b.tube_path(_T([(SHIP_X - 0.07, y, PULLEY_Z - 0.04), (x0 + 0.1, y, PULLEY_Z - 0.1), (x0 + 0.12, y + 0.1, 0.9)]),
                t(0.01), "rope", sides=4, stage=0.8)  # the hauling end down to a cleat on the post
    if not b.detail:
        return
    zp = PLANK_Z[0]
    b.loop = 1  # the plank and its slings
    b.box(t(SHIP_X - 0.06), t(y - PLANK / 2), t(zp), t(0.12), t(PLANK), t(0.05), "wood", stage=0.8, tint=0.65)
    for e in (-1, 1):
        b.tube_path(_T([(SHIP_X, y + e * (PLANK / 2 - 0.1), zp + 0.05), (SHIP_X, y, zp + 0.3)]), t(0.008), "rope", sides=4,
                    stage=0.82)
    b.loop = 2  # the rope from the pulley down to the slings' knot
    b.log((t(SHIP_X + 0.07), t(y), t(zp + 0.3)), (t(SHIP_X + 0.07), t(y), t(PULLEY_Z - 0.05)), t(0.01), sides=4,
          stage=0.82)
    b.loop = None


@makes("plant")
def oars(b, rng):
    """A rack of oars for her rowers: a rail on two posts, the oars leant on it, blades down."""
    x0, x1, ry = OARS
    b.prop("oar rack", t(x0), t(ry - 0.35), 0, t(x1), t(ry + 0.25), t(1.35))
    for px in (x0 + 0.05, x1 - 0.05):
        b.log((t(px), t(ry), 0), (t(px), t(ry), t(1.2)), t(0.04), sides=6 if b.detail else 3, stage=0.5)
    b.log((t(x0), t(ry), t(1.15)), (t(x1), t(ry), t(1.15)), t(0.03), sides=6 if b.detail else 3, stage=0.52)
    n = 11 if b.detail else 6
    for k in range(n):
        ox = x0 + 0.18 + k * (x1 - x0 - 0.36) / (n - 1)
        b.log((t(ox), t(ry - 0.3), t(0.04)), (t(ox + 0.03), t(ry + 0.02), t(1.3)), t(0.016 if b.detail else 0.024),
              sides=5 if b.detail else 3, stage=0.9,
              tint=rng.uniform(0.4, 0.65))
        b.box(t(ox - 0.035), t(ry - 0.33), t(0.0), t(0.07), t(0.02), t(0.3), "wood", stage=0.9, tint=0.5)  # its blade
    D.potted_plant(b, x1 - 0.2, ry + 0.75, scale=0.35, rng=rng, name="oar rack plant")


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("cloth", "fire")
def story(b, rng, name):
    """In the south-east corner (x 4.35-5.9, y 4.25-5.9)."""
    sx, sy = STORY
    if name == "anchors":  # pierced stone anchors, a wooden anchor with its lead stock, a coil of rope
        b.prop("anchors", t(sx - 0.7), t(sy - 0.6), 0, t(sx + 0.7), t(sy + 0.75), t(1.2))
        for k, (ax, ay, s) in enumerate(((sx - 0.5, sy + 0.42, 1.0), (sx - 0.12, sy + 0.5, 0.85), (sx + 0.22, sy + 0.42, 0.9))):
            # a slab of stone tapering to its top, pierced near the top for the rope (a ring of rope through it)
            w0, w1, hh, th = 0.3 * s, 0.2 * s, 0.48 * s, 0.11 * s
            for z0, z1, wa, wb in ((0.0, hh * 0.55, w0, (w0 + w1) / 2), (hh * 0.55, hh, (w0 + w1) / 2, w1)):
                b.cbox(t(ax - wa / 2), t(ay - th / 2), t(z0), t(wa), t(th), t(z1 - z0), t(0.015), "stone", stage=0.95,
                       tint=0.15 + 0.08 * k)
            ring = [(ax + 0.05 * s * math.sin(2 * math.pi * i / 10), ay - th / 2 - 0.012,
                     hh * 0.72 - 0.05 * s + 0.05 * s * math.cos(2 * math.pi * i / 10)) for i in range(11)]
            b.tube_path(_T(ring), t(0.01), "rope", sides=4, stage=0.96, caps=False)  # the rope through its hole
        # the wooden anchor leant on a post: shank, two arms, the stock across its top
        b.box(t(sx + 0.42), t(sy - 0.45), 0, t(0.08), t(0.08), t(1.15), "dark_wood", stage=0.9, tint=0.4)
        top, foot = (sx + 0.4, sy - 0.38, 1.08), (sx + 0.4, sy + 0.05, 0.08)
        b.log(_T([foot])[0], _T([top])[0], t(0.03), sides=6, stage=0.94, tint=0.45)
        for e in (-1, 1):
            b.tube_path(_T([foot, (sx + 0.4 + e * 0.16, sy + 0.02, 0.18), (sx + 0.4 + e * 0.24, sy - 0.05, 0.32)]),
                        t(0.022), "wood", sides=5, stage=0.94, tint=0.45)
        b.box(t(sx + 0.15), t(sy - 0.41), t(0.98), t(0.5), t(0.06), t(0.06), "iron", stage=0.95, tint=0.3)  # lead
        b.lathe(t(sx - 0.35), t(sy - 0.25), 0, [(t(0.22), 0), (t(0.22), t(0.09)), (t(0.08), t(0.09))], "rope",
                sides=16 if b.detail else 6, stage=0.95)
    elif name == "altar":  # Poseidon's altar with a bronze dolphin, amphorae of wine for her launching
        __import__("bo_growers")._altar(b, sx - 0.25, sy - 0.1)
        b.prop("dolphin", t(sx - 0.2), t(sy - 0.05), t(0.79), t(sx + 0.25), t(sy + 0.2), t(1.2))
        if b.detail:
            g = [(sx - 0.15, sy + 0.08, 0.84), (sx, sy + 0.08, 1.06), (sx + 0.12, sy + 0.08, 1.12),
                 (sx + 0.2, sy + 0.08, 1.02), (sx + 0.15, sy + 0.08, 0.9)]
            __import__("bo_corral").limb(b, g, [0.02, 0.05, 0.045, 0.03, 0.012], "bronze")
            b.box(t(sx + 0.11), t(sy - 0.02), t(0.9), t(0.1), t(0.2), t(0.012), "bronze", stage=0.96)  # tail flukes
        for k, dx in enumerate((-0.5, 0.5)):
            D.amphora(b, sx + dx, sy + 0.6, scale=0.75, stage=0.95, rng=rng, name="wine amphora %d" % k)
    elif name == "beacon":  # the frigate's: a beacon for the ships coming in, a fire basket on a stone column
        b.prop("beacon", t(sx - 0.3), t(sy - 0.3), 0, t(sx + 0.3), t(sy + 0.3), t(1.75))
        sd = 16 if b.detail else 6
        b.cbox(t(sx - 0.24), t(sy - 0.24), 0, t(0.48), t(0.48), t(0.16), t(0.02), "stone", stage=0.5, tint=0.45)
        b.lathe(t(sx), t(sy), t(0.16), [(t(0.13), 0), (t(0.11), t(0.1)), (t(0.1), t(1.15)), (t(0.15), t(1.22)),
                                        (t(0.15), t(1.28)), (t(0.0), t(1.28))], "marble", sides=sd, stage=0.6)
        b.lathe(t(sx), t(sy), t(1.44), [(t(0.05), 0), (t(0.2), t(0.1)), (t(0.23), t(0.2)), (t(0.21), t(0.2)),
                                        (t(0.18), t(0.11)), (t(0.0), t(0.11))], "bronze", sides=sd, stage=0.9)
        for k in range(3):  # its three legs on the capital
            a = 2 * math.pi * k / 3
            b.log((t(sx + 0.12 * math.cos(a)), t(sy + 0.12 * math.sin(a)), t(1.44)),
                  (t(sx + 0.05 * math.cos(a)), t(sy + 0.05 * math.sin(a)), t(1.5)), t(0.015), sides=4, stage=0.9)
        with b.making("fire"):
            b.lathe(t(sx), t(sy), t(1.55), [(t(0.18), 0), (t(0.12), t(0.06)), (t(0.0), t(0.08))], "embers", sides=sd,
                    stage=0.95)
            if b.detail:
                for k in range(5):  # its tongues of fire
                    a = 2 * math.pi * k / 5
                    r = 0.08 if k else 0.0
                    limb(b, [(sx + r * math.cos(a), sy + r * math.sin(a), 1.58),
                             (sx + r * math.cos(a) * 0.7, sy + r * math.sin(a) * 0.7, 1.66 + 0.04 * (k % 2))],
                         [0.05, 0.005], "flame")
        RF.shell_fan(b, sx, sy + 0.115, 0.5, 0.18, normal=(0, 1), stage=0.88, ribs=7 if b.detail else 3)
    elif name == "shrine":  # the frigate's: Poseidon's altar with an orichalc trident, shells and a jar of oil
        __import__("bo_growers")._altar(b, sx - 0.25, sy - 0.1)
        RF.shell_fan(b, sx, sy + 0.265, 0.3, 0.2, normal=(0, 1), stage=0.88, ribs=7 if b.detail else 3)
        b.prop("trident", t(sx + 0.3), t(sy - 0.25), 0, t(sx + 0.5), t(sy + 0.3), t(1.55))
        b.log((t(sx + 0.4), t(sy + 0.25), t(0.0)), (t(sx + 0.4), t(sy - 0.15), t(1.35)), t(0.016), sides=6,
              stage=0.9, tint=0.4)
        for e in (-1, 0, 1):  # its three prongs, orichalc
            base = (sx + 0.4, sy - 0.15, 1.35)
            b.tube_path(_T([base, (sx + 0.4 + e * 0.07, sy - 0.17, 1.4), (sx + 0.4 + e * 0.08, sy - 0.2, 1.5)]),
                        t(0.012), "orichalc", sides=5, stage=0.95)
        b.log((t(sx + 0.32), t(sy - 0.15), t(1.37)), (t(sx + 0.48), t(sy - 0.15), t(1.37)), t(0.015), sides=5,
              stage=0.95)
        D.amphora(b, sx - 0.45, sy + 0.6, scale=0.75, stage=0.95, rng=rng, name="oil amphora")
    elif name == "figurehead":  # the frigate's: a carved dolphin for her bow on trestles, paint pots by it
        b.prop("figurehead", t(sx - 0.7), t(sy - 0.45), 0, t(sx + 0.7), t(sy + 0.45), t(0.95))
        for tx in (sx - 0.45, sx + 0.45):
            for e in (-1, 1):
                b.log((t(tx), t(sy + e * 0.18), t(0.0)), (t(tx), t(sy), t(0.48)), t(0.02), sides=5, stage=0.9)
            b.log((t(tx), t(sy - 0.2), t(0.48)), (t(tx), t(sy + 0.2), t(0.48)), t(0.025), sides=5, stage=0.9)
        body = [(sx - 0.62, sy, 0.62), (sx - 0.45, sy, 0.58), (sx - 0.1, sy, 0.6), (sx + 0.25, sy, 0.66),
                (sx + 0.45, sy, 0.66), (sx + 0.58, sy, 0.62)]
        limb(b, body, [0.02, 0.06, 0.1, 0.09, 0.06, 0.02], "painted_wood_blue", fine=b.detail)
        if b.detail:
            b.box(t(sx - 0.7), t(sy - 0.12), t(0.6), t(0.1), t(0.24), t(0.015), "painted_wood_blue", stage=0.96)  # flukes
            limb(b, [(sx + 0.05, sy, 0.68), (sx + 0.12, sy, 0.8), (sx + 0.2, sy, 0.72)], [0.04, 0.02, 0.01],
                 "painted_wood_blue")  # its dorsal fin
            for e in (-1, 1):  # its eyes, orichalc
                limb(b, [(sx + 0.42, sy + e * 0.05, 0.68), (sx + 0.43, sy + e * 0.058, 0.68)], [0.012, 0.008],
                     "orichalc")
        for k, (px, pc) in enumerate(((sx - 0.3, "blue_paint"), (sx + 0.1, "plaster"))):
            b.lathe(t(px), t(sy + 0.38), 0, [(t(0.07), 0), (t(0.08), t(0.12)), (t(0.07), t(0.14)), (t(0.0), t(0.14))],
                    "roof_tile", sides=10 if b.detail else 5, stage=0.95)
            b.lathe(t(px), t(sy + 0.38), t(0.141), [(t(0.068), 0), (t(0.0), t(0.002))], pc, sides=10 if b.detail else 5,
                    stage=0.96)
    else:  # sail: a sail folded on trestles, the mast and yard laid on blocks
        b.prop("sail", t(sx - 0.75), t(sy - 0.6), 0, t(sx + 0.75), t(sy + 0.75), t(0.75))
        for tx in (sx - 0.5, sx + 0.5):
            for e in (-1, 1):
                b.log((t(tx), t(sy - 0.4 + e * 0.08), t(0.0)), (t(tx), t(sy - 0.4), t(0.45)), t(0.02), sides=5,
                      stage=0.9)
        b.cbox(t(sx - 0.65), t(sy - 0.6), t(0.45), t(1.3), t(0.4), t(0.14), t(0.05), "linen", stage=0.95, tint=0.6)
        b.box(t(sx - 0.65), t(sy - 0.42), t(0.59), t(1.3), t(0.04), t(0.005), "red_paint", stage=0.96)  # its stripe
        for y in (sy + 0.3, sy + 0.55):
            b.box(t(sx - 0.6), t(y - 0.06), 0, t(0.12), t(0.12), t(0.1), "wood", stage=0.9)
            b.box(t(sx + 0.48), t(y - 0.06), 0, t(0.12), t(0.12), t(0.1), "wood", stage=0.9)
        b.log((t(sx - 0.7), t(sy + 0.3), t(0.15)), (t(sx + 0.7), t(sy + 0.3), t(0.15)), t(0.05), sides=8, stage=0.92)
        b.log((t(sx - 0.7), t(sy + 0.55), t(0.14)), (t(sx + 0.7), t(sy + 0.55), t(0.14)), t(0.035), sides=8,
              stage=0.92)


def build(b, rng, story_name, room, kind="trireme"):
    global KIND
    KIND = kind
    b.water_north = t(-RAMP)  # the ramp down under the water (check_models.py WATER_SIDE)
    slip(b, rng)
    shed(b, rng, room)
    ship_stages(b, rng)
    gantry(b, rng)
    oars(b, rng)
    timber(b, rng)
    armour(b, rng)
    if kind == "frigate":
        orichalc(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 14)
    b.scaffold(height=t(3.0))
    if not b.detail:
        return
    from mathutils import Matrix, Vector
    y = GANTRY_Y
    knot = PLANK_Z[0] + 0.3
    top = Vector((t(SHIP_X), -t(y), t(PULLEY_Z - 0.05)))

    def pose(time):  # hoisted up, held, lowered, held
        ph = (time % PERIOD) / PERIOD
        lift = 0.5 - 0.5 * math.cos(2 * math.pi * ph)
        dz = (PLANK_Z[1] - PLANK_Z[0]) * lift
        k = (PULLEY_Z - 0.05 - knot - dz) / (PULLEY_Z - 0.05 - knot)
        return {1: Matrix.Translation(Vector((0.0, 0.0, t(dz)))),
                2: Matrix.Translation(top) @ Matrix.Scale(k, 4, Vector((0.0, 0.0, 1.0))) @ Matrix.Translation(-top)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("trireme", "gantry beam")
