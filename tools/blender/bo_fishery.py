"""The fishery (Fishing Jetty; Z:46-47, docs/gameplay/04-zywnosc.md: 2 x 2 on a straight coast, one whole side to
the water, a road; 10 workers; its fishermen first build their boat, then sail to the nearest fishing ground,
fish and sail back; the catch for the granary or export; it holds one load, the rest of a catch is lost;
data/production.json; data/building_stats.json: fire and collapse risk). STYL-BUDOWLI ch. 25.

Reference (S-008, eZeus buildings/efishery.cpp, spriteData/fishery30.h and its overlays, analysed, not copied): four
sprites 118 x 67-99 px, one for each way the water lies (a low hut by the shore); overlays for its three states:
the boat being built, the boat waiting, the catch being unpacked.

Ours (4 x 4 m on land, the water to the north: boot.gd turns the model so its north looks at the water side the core
found, placement.cpp place_on_coast): a stone quay along the shore, a jetty of planks out over the water on posts,
a fishermen's hut of plastered mudbrick under thatch behind the quay, its door to the south, a path of stones to
the plot's south edge. The model reaches north over the water up to 1.6 m and down to the water's face
(check_models.py WATER_SIDE). Its states (boot.gd fishery_slots from the building's `boat` and `output_loads`):
slot 0 the boat on its stocks in the yard while it is being built, slot 1 the boat moored by the jetty, slot 2
baskets of fish on the jetty while a load waits; the boat out fishing shows neither. The work loop (R-020, ch. 15):
a net drying on three poles along the east edge sways in the wind. East of the hut the story's big thing (ch. 5):
"smoke" a smoking rack of fish over embers; "shrine" Poseidon's altar with a bronze trident and shells; "salt" vats
of salting fish and jars of fish sauce. In metres."""
import math
import random

import bo_detail as D
import bo_goods as GD
from bo_detail import t

HUT = (0.3, 2.0, 2.2, 1.7)  # x, y, w, d of the hut's walls
WALL_Z, WALL_H = 0.25, 1.9
DOOR = (0.75, 0.8, 1.6)  # along the south wall from its west end
WATER = -0.3  # the water's face under the ground (boot.gd: water tiles 0.15 tiles down)
QUAY = 0.25  # the quay's stones along the shore, y 0-0.25
JETTY = (3.0, 3.7, -1.45)  # its x from, to; how far it runs out (y)
BOAT = (0.45, 2.85, -0.85)  # the moored boat's x from, to, its middle's y
STOCKS = (0.5, 2.8, 1.05)  # the boat on its stocks: x from, to, its middle's y
NET = (3.85, (1.3, 2.3, 3.3), 1.6)  # the drying net's poles: x, their y, their height
PERIOD = 4.0  # a sway of the net (s)


def _T(pts):
    return [tuple(t(c) for c in p) for p in pts]


def hull(b, x0, x1, yc, zk, width, depth, part, tint=0.5, sections=14, around=8, frame_only=False, rng=None):
    """A small boat's hull along x: pointed at both ends, its sheer rising to them, a U section deepest amidships;
    planked shell of two faces (out and in) joined along the gunwale. zk the keel's height amidships. Returns the
    faces. frame_only builds only the keel and ribs, and the two lowest strakes (a hull being built)."""
    from bo_asset import STILL
    L = x1 - x0
    rows = []
    for i in range(sections + 1):
        f = i / sections
        w = 0.5 * width * math.sin(math.pi * f) ** 0.7
        d = depth * (0.55 + 0.45 * math.sin(math.pi * f))
        top = zk + depth + 0.12 * (2 * f - 1) ** 2  # the sheer
        ring = []
        for j in range(around + 1):
            a = math.pi * j / around
            ring.append((x0 + L * f, yc - w * math.cos(a), top - d * math.sin(a)))
        rows.append((ring, top))
    if frame_only:
        b.log(_T([(x0, yc, rows[0][1] - 0.05)])[0], _T([(x1, yc, rows[-1][1] - 0.05)])[0], t(0.03), sides=6, stage=0.9)
        b.tube_path(_T([ring[around // 2] for ring, _ in rows]), t(0.035), "dark_wood", sides=6, stage=0.9)  # the keel
        for i in range(2, sections - 1, 2):  # the ribs
            b.tube_path(_T(rows[i][0]), t(0.018), "wood", sides=5, stage=0.92, caps=False, tint=0.6)
        for j in (around // 2 - 1, around // 2 + 1):  # the garboard strakes either side of the keel
            b.tube_path(_T([ring[j] for ring, _ in rows[1:-1]]), t(0.03), part, sides=6, stage=0.93, tint=tint)
        return []
    verts_o = [[b.bm.verts.new((t(p[0]), -t(p[1]), t(p[2]))) for p in ring] for ring, _ in rows]
    verts_i = [[b.bm.verts.new((t(p[0] + (0.0 if 0 < i < sections else 0.0)),
                                -t(yc + (p[1] - yc) * 0.86), t(p[2] + 0.035 + (rows[i][1] - p[2]) * 0.0)))
                for p in ring] for i, (ring, _) in enumerate(rows)]
    faces = []
    for i in range(sections):
        for j in range(around):
            for vs, flip in ((verts_o, False), (verts_i, True)):
                q = [vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]]
                if flip:
                    q.reverse()
                if len({id(v) for v in q}) >= 3:
                    try:
                        faces.append(b.bm.faces.new(q))
                    except ValueError:
                        pass
        for j in (0, around):  # the gunwale: out to in
            q = [verts_o[i][j], verts_i[i][j], verts_i[i + 1][j], verts_o[i + 1][j]]
            if j == around:
                q.reverse()
            try:
                faces.append(b.bm.faces.new(q))
            except ValueError:
                pass
    import bmesh
    bmesh.ops.recalc_face_normals(b.bm, faces=faces)  # outwards: Godot draws front faces only
    b._tag(faces, part, 0.9, False, False, STILL, (0, 0), tint)
    return faces


def boat_dressing(b, x0, x1, yc, zt, rng):
    """In the moored boat: two thwarts, a pair of oars, a painted eye on each side of the bow (the Greek boats'
    eye), a coil of rope."""
    L = x1 - x0
    for f in (0.35, 0.62):
        b.box(t(x0 + L * f - 0.06), t(yc - 0.3), t(zt - 0.12), t(0.12), t(0.6), t(0.03), "wood", stage=0.94, tint=0.6)
    for side in (-1, 1):
        b.log((t(x0 + L * 0.2), t(yc + side * 0.12), t(zt - 0.06)), (t(x0 + L * 0.85), t(yc + side * 0.18), t(zt - 0.04)),
              t(0.018), sides=5, stage=0.95, tint=0.55)  # an oar
        b.box(t(x0 + L * 0.8), t(yc + side * 0.18 - 0.05), t(zt - 0.05), t(0.18), t(0.1), t(0.015), "wood", stage=0.95)
        ex, ey = x1 - 0.32, yc + side * 0.29
        b.lathe(t(ex), t(ey), t(zt - 0.06), [(t(0.045), 0), (t(0.0), t(0.002))], "plaster", sides=12, stage=0.96)
    b.lathe(t(x0 + L * 0.5), t(yc), t(zt - 0.15), [(t(0.12), 0), (t(0.12), t(0.05)), (t(0.05), t(0.05))], "rope",
            sides=12, stage=0.96)


def fish(b, x, y, z, size, rng, hang=True):
    """A fish hung by its tail (or lying, hang=False along x): a slim body of revolution, a forked tail."""
    if hang:
        b.lathe(t(x), t(y), t(z - size), [(t(0.0), 0), (t(0.18 * size), t(0.25 * size)), (t(0.2 * size), t(0.5 * size)),
                                          (t(0.08 * size), t(0.85 * size)), (t(0.02 * size), t(0.9 * size))], "fish",
                sides=8, stage=0.96, tint=rng.uniform(0.35, 0.65))
        tri = [(x, y, z - 0.12 * size), (x - 0.12 * size, y, z + 0.06 * size), (x + 0.12 * size, y, z + 0.06 * size)]
        b.poly(_T(tri), "fish", stage=0.96, tint=0.3)
        b.poly(_T(list(reversed(tri))), "fish", stage=0.96, tint=0.3)
    else:
        b.tube_path(_T([(x, y, z + 0.1 * size), (x + 0.5 * size, y, z + 0.12 * size), (x + 0.85 * size, y, z + 0.1 * size)]),
                    t(0.16 * size), "fish", sides=8, stage=0.96, tint=rng.uniform(0.35, 0.65))


def shore(b, rng):
    """The quay along the shore and the jetty out over the water."""
    b.solid("quay", 0, 0, t(WATER - 0.15), t(4.0), t(QUAY), t(0.04), block="quay")
    for k in range(8 if b.detail else 1):  # its stones
        w = 4.0 / (8 if b.detail else 1)
        b.cbox(t(k * w + 0.005), 0, t(WATER - 0.15), t(w - 0.01), t(QUAY), t(0.19 - WATER), t(0.02), "stone",
               stage=0.05, tint=rng.uniform(0.35, 0.6))
    jx0, jx1, jy = JETTY
    b.solid("jetty", t(jx0), t(jy), t(WATER - 0.15), t(jx1), t(0.0), t(0.07), block="jetty")
    for px in (jx0 + 0.05, jx1 - 0.05):
        for py in (jy + 0.08, jy * 0.5):
            b.log((t(px), t(py), t(WATER - 0.15)), (t(px), t(py), t(0.0)), t(0.05), sides=8, stage=0.3, tint=0.45)
    for py in (jy + 0.04, jy * 0.5 - 0.04, -0.12):  # the bearers across under the planks
        b.box(t(jx0), t(py), t(-0.07), t(jx1 - jx0), t(0.08), t(0.07), "dark_wood", stage=0.32)
    n = 9 if b.detail else 1
    for k in range(n):  # the planks along it
        b.box(t(jx0 + k * (jx1 - jx0) / n + 0.004), t(jy), t(0.0), t((jx1 - jx0) / n - 0.008), t(-jy), t(0.07), "wood",
              stage=0.34, tint=rng.uniform(0.35, 0.7))
    b.prop("bollard", t(2.9), t(0.04), t(0.04), t(3.0), t(0.16), t(0.32))
    b.log((t(2.95), t(0.1), t(0.04)), (t(2.95), t(0.1), t(0.3)), t(0.045), sides=8, stage=0.4)


def hut(b, rng, room):
    x, y, w, d = HUT
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    room(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="mudbrick", plaster="plaster",
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])],
         windows=[("n", 0.8, 0.4, 0.95, 0.4), ("w", 0.35, 0.35, 1.0, 0.35)])  # the east side for the net
    D.thatch_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.9 * D.ROOF_STEEP, rng, hip=0.3, overhang=0.28)
    dx = x + DOOR[0]  # stepping stones to the plot's south edge
    b.solid("path", t(dx - 0.05), t(y + d + 0.05), 0, t(dx + DOOR[1] + 0.05), t(3.98), t(0.11), block="path")
    yy = y + d + 0.08
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    while yy < 3.75:
        b.cbox(t(dx + g.uniform(0.05, 0.2)), t(yy), 0, t(0.45), t(0.2), t(0.11), t(0.03), "stone", stage=0.1,
               tint=g.uniform(0.35, 0.65))
        yy += 0.3


def boats(b, rng):
    """The boat on its stocks (slot 0) and the moored boat (slot 1); their rope to the bollard with the moored one."""
    sx0, sx1, sy = STOCKS
    b.store = (0, GD.code("fish"), 1)  # shown while slot 0 holds "fish" (fishery_slots); no repaint
    b.prop("stocks", t(sx0 - 0.05), t(sy - 0.45), 0, t(sx1 + 0.05), t(sy + 0.45), t(0.95))
    for fx in (sx0 + 0.5, sx1 - 0.5):  # two trestles under it
        b.cbox(t(fx - 0.1), t(sy - 0.3), 0, t(0.2), t(0.6), t(0.18), t(0.015), "dark_wood", stage=0.9, tint=0.4)
    hull(b, sx0, sx1, sy, 0.18, 0.75, 0.42, "wood", frame_only=True, rng=rng)
    if b.detail:  # an adze and a heap of planks waiting beside it
        for k in range(3):
            b.box(t(sx0 + 0.3), t(sy + 0.4 + 0.0), t(0.0 + 0.04 * k), t(1.4), t(0.05), t(0.04), "wood", stage=0.92,
                  tint=0.5 + 0.1 * k)
    b.store = None
    bx0, bx1, by = BOAT
    b.store = (1, GD.code("fish"), 1)
    zk = WATER - 0.18  # her keel 18 cm under the water
    b.prop("moored boat", t(bx0 - 0.02), t(by - 0.45), t(zk - 0.02), t(bx1 + 0.02), t(by + 0.45), t(zk + 0.6))
    hull(b, bx0, bx1, by, zk, 0.8, 0.4, "wood", tint=0.45, sections=16 if b.detail else 6, around=8 if b.detail else 4)
    if b.detail:
        # A band of blue paint along her sheer strake.
        pts = [(bx0 + (bx1 - bx0) * f, by + s * (0.4 * math.sin(math.pi * f) ** 0.7 + 0.004),
                zk + 0.4 + 0.12 * (2 * f - 1) ** 2 - 0.05) for s in (-1,) for f in [i / 12 for i in range(1, 12)]]
        b.tube_path(_T(pts), t(0.02), "blue_paint", sides=5, stage=0.95, caps=False)
        boat_dressing(b, bx0, bx1, by, zk + 0.4, rng)
        b.tube_path(_T([(bx1 - 0.15, by + 0.3, zk + 0.45), (2.92, -0.1, 0.05), (2.95, 0.06, 0.25)]), t(0.008), "rope",
                    sides=4, stage=0.96)  # her rope to the bollard
    b.store = None


def catch(b, rng):
    """Baskets of fish on the jetty while a load waits (slot 2)."""
    b.store = (2, GD.code("fish"), 1)
    jx0, jx1, jy = JETTY
    for k, (cx, cy) in enumerate(((jx0 + 0.2, -0.3), (jx1 - 0.2, -0.7), (jx0 + 0.2, -1.1))):
        b.prop("fish basket %d" % k, t(cx - 0.17), t(cy - 0.17), t(0.07), t(cx + 0.17), t(cy + 0.17), t(0.37))
        b.lathe(t(cx), t(cy), t(0.07), [(t(0.12), 0), (t(0.15), t(0.18)), (t(0.16), t(0.2)), (t(0.13), t(0.2)),
                                        (t(0.12), t(0.06))], "hay", sides=12 if b.detail else 6, stage=0.95, tint=0.4)
        if b.detail:
            for i in range(5):
                a = 2 * math.pi * i / 5 + k
                fish(b, cx + 0.07 * math.cos(a) - 0.09, cy + 0.07 * math.sin(a), 0.22 + 0.02 * (i % 2), 0.2, rng,
                     hang=False)
    b.store = None


def drying_net(b, rng):
    """A net drying on three poles along the east edge, swaying in the wind: group 1 of the work loop."""
    from mathutils import Matrix, Vector
    nx, ys, h = NET
    b.prop("net poles", t(nx - 0.06), t(ys[0] - 0.06), 0, t(nx + 0.06), t(ys[-1] + 0.06), t(h + 0.05))
    for py in ys:
        b.log((t(nx), t(py), 0), (t(nx), t(py), t(h)), t(0.035), sides=6, stage=0.9, tint=0.5)
    b.tube_path(_T([(nx, ys[0], h - 0.05), (nx, ys[-1], h - 0.05)]), t(0.01), "rope", sides=4, stage=0.92)
    b.loop = 1 if b.detail else None
    rows, cols = (7, 16) if b.detail else (2, 3)
    for r in range(rows):  # the net's cords along it, sagging a little between the poles
        z = h - 0.1 - r * 1.2 / rows
        pts = [(nx - 0.03, ys[0] + (ys[-1] - ys[0]) * k / 12, z - 0.05 * math.sin(math.pi * ((k % 6) / 6.0)))
               for k in range(13)]
        b.tube_path(_T(pts), t(0.006), "rope", sides=4, stage=0.95, caps=False)
    for c in range(cols + 1):  # and down it
        yy = ys[0] + (ys[-1] - ys[0]) * c / cols
        b.tube_path(_T([(nx - 0.03, yy, h - 0.08), (nx - 0.03, yy, h - 0.1 - 1.2 + 1.2 / rows)]), t(0.006), "rope",
                    sides=4, stage=0.95)
    if b.detail:  # cork floats along its top
        for c in range(0, cols + 1, 2):
            yy = ys[0] + (ys[-1] - ys[0]) * c / cols
            b.cbox(t(nx - 0.06), t(yy - 0.03), t(h - 0.16), t(0.06), t(0.06), t(0.05), t(0.01), "ochre", stage=0.96)
    b.loop = None
    if not b.detail:
        return
    pivot = Vector((t(nx), 0.0, t(h - 0.05)))

    def pose(time):
        a = math.radians(7) * math.sin(2 * math.pi * time / PERIOD)
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("net poles",)


def story(b, rng, name):
    """The story's big thing east of the hut (x 2.75-3.6, y 1.15-3.85), the hut's east window (y 2.69-3.04 m)
    clear."""
    if name == "smoke":  # a smoking rack of fish over embers, south of the window
        b.prop("smoking rack", t(2.75), t(3.1), 0, t(3.6), t(3.85), t(1.2))
        for x in (2.82, 3.52):
            for y in (3.16, 3.78):
                b.box(t(x), t(y), 0, t(0.05), t(0.05), t(1.15), "dark_wood", stage=0.9, tint=0.35)
        for k, z in enumerate((0.75, 1.05)):
            for y in (3.25, 3.47, 3.69):
                b.log((t(2.82), t(y), t(z)), (t(3.57), t(y), t(z)), t(0.015), sides=5, stage=0.9, tint=0.4)
                for i in range(5 if b.detail else 1):
                    fish(b, 2.95 + i * 0.13, y, z - 0.02, 0.22, rng)
        for k in range(6 if b.detail else 2):  # the embers under it, a little smoke-black on the posts' feet
            b.cbox(t(2.95 + rng.uniform(0, 0.45)), t(3.3 + rng.uniform(0, 0.35)), 0, t(0.07), t(0.07),
                   t(rng.uniform(0.03, 0.07)), t(0.01), ("flower_red", "dark_wood", "ochre")[k % 3], stage=0.95)
    elif name == "shrine":  # Poseidon's altar, a trident against it, shells and a fish offered on it
        b.solid("altar", t(2.85), t(3.2), 0, t(3.45), t(3.7), t(0.72), block="altar")
        b.cbox(t(2.85), t(3.2), 0, t(0.6), t(0.5), t(0.62), t(0.02), "stone_cool", stage=0.4, tint=0.5)
        b.cbox(t(2.82), t(3.17), t(0.62), t(0.66), t(0.56), t(0.1), t(0.015), "marble", stage=0.42)
        if b.detail:
            D.meander(b, 2.88, 3.705, 0.54, 0.45, along_x=True, outward=1, unit=0.04, part="blue_paint", stage=0.45)
        b.prop("trident", t(3.47), t(3.3), 0, t(3.62), t(3.6), t(1.7))
        b.log((t(3.55), t(3.45), t(0.0)), (t(3.5), t(3.45), t(1.5)), t(0.018), sides=6, stage=0.95)
        for dy in (-0.08, 0.0, 0.08):  # its three prongs, bronze
            b.tube_path(_T([(3.5, 3.45, 1.45), (3.5, 3.45 + dy, 1.52), (3.5, 3.45 + dy * 1.1, 1.66)]), t(0.01), "bronze",
                        sides=5, stage=0.95)
        b.prop("offerings", t(2.95), t(3.3), t(0.72), t(3.35), t(3.6), t(0.85))
        fish(b, 3.0, 3.45, 0.74, 0.3, rng, hang=False)
        for k in range(3):
            b.lathe(t(3.05 + 0.1 * k), t(3.35), t(0.72), [(t(0.04), 0), (t(0.03), t(0.03)), (t(0.0), t(0.04))], "marble",
                    sides=8, stage=0.96, tint=0.7)  # shells
    else:  # salt: vats of fish salting, jars of fish sauce, a heap of salt
        b.prop("salting vats", t(2.75), t(3.15), 0, t(3.6), t(3.85), t(0.55))
        for vx in (2.95, 3.38):
            b.cbox(t(vx - 0.18), t(3.22), 0, t(0.36), t(0.56), t(0.42), t(0.02), "stone", stage=0.4, tint=0.5)
            b.box(t(vx - 0.13), t(3.27), t(0.3), t(0.26), t(0.46), t(0.1), "oil", stage=0.95)
            if b.detail:
                for i in range(3):
                    fish(b, vx - 0.1, 3.35 + 0.12 * i, 0.38, 0.2, rng, hang=False)
        for k, (jx, jy) in enumerate(((3.1, 1.3), (3.48, 1.35), (3.3, 1.72))):  # jars by the net, clear of the stocks
            D.amphora(b, jx, jy, scale=0.7, rng=rng, name="sauce jar %d" % k)
        b.prop("salt", t(3.25), t(2.0), 0, t(3.6), t(2.4), t(0.25))
        b.lathe(t(3.42), t(2.2), 0, [(t(0.16), 0), (t(0.1), t(0.12)), (t(0.0), t(0.2))], "linen", sides=12, stage=0.95,
                tint=0.8)


STORIES = {"smoke": "wędzarnia: ruszt z rybami nad żarem",
           "shrine": "ołtarzyk Posejdona: brązowy trójząb, muszle i ryba na ofiarę",
           "salt": "solarnia: kadzie z solonymi rybami, amfory sosu rybnego, kopiec soli"}


def build(b, rng, story_name, room):
    b.water_north = t(1.6)  # the jetty and the moored boat over the water (check_models.py WATER_SIDE 0.8 tiles)
    shore(b, rng)
    hut(b, rng, room)
    boats(b, rng)
    catch(b, rng)
    drying_net(b, rng)
    story(b, rng, story_name)
    D.potted_plant(b, 0.2, 0.45, scale=0.35, rng=rng, name="quay plant")  # at the quay's west end
    D.grass(b, rng, 22)
    b.scaffold(height=t(3.2))
