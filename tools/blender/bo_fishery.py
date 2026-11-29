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


def hull(b, x0, x1, yc, zk, width, depth, part, tint=0.5, sections=28, around=14, bands=None, frame=False):
    """A small boat's hull along x: pointed at both ends, its sheer rising to them, a U section deepest amidships;
    a planked shell of two faces (out and in) joined along the gunwale. zk the keel's height amidships. `bands`:
    the strakes to plank, as (from, to) in the section's steps (0 and `around` the two gunwales, around / 2 the
    keel), all of them when None (the gunwale only then); `frame` the keel, its stem and stern posts and the ribs
    alone (a hull on its stocks, ch. 25 point 3)."""
    from bo_asset import STILL
    import bmesh
    L = x1 - x0
    rows = []
    for i in range(sections + 1):
        f = i / sections
        w = 0.5 * width * math.sin(math.pi * f) ** 0.7
        d = depth * (0.55 + 0.45 * math.sin(math.pi * f))
        top = zk + depth + 0.12 * (2 * f - 1) ** 2  # the sheer
        ring = [(x0 + L * f, yc - w * math.cos(math.pi * j / around), top - d * math.sin(math.pi * j / around))
                for j in range(around + 1)]
        rows.append((ring, top))
    sd, step = (8, 1) if b.detail else (4, 7)  # the far view: fewer sides and points
    if frame == "keel":  # the keel along the bottom, the stem and the stern post rising at its ends
        b.tube_path(_T([ring[around // 2] for ring, _ in rows[::step]] + ([rows[-1][0][around // 2]] if step > 1 else [])),
                    t(0.035), "dark_wood", sides=sd, stage=0.9)
        for k in (0, sections):
            top = rows[k][1]
            b.tube_path(_T([rows[2 if k == 0 else sections - 2][0][around // 2], (rows[k][0][0][0], yc, top - 0.15),
                            (rows[k][0][0][0] + (-0.04 if k == 0 else 0.04), yc, top + 0.05)]), t(0.03), "dark_wood",
                        sides=sd, stage=0.9)
        return []
    if frame == "ribs":
        for i in range(2, sections - 1, 2 if b.detail else 6):
            b.tube_path(_T(rows[i][0][::1 if b.detail else 3]), t(0.017), "wood", sides=6 if b.detail else 3, stage=0.92,
                        caps=False, tint=0.6)
        return []
    full = bands is None
    bands = bands or [(0, around)]
    shrink = 0.86
    verts_o = [[b.bm.verts.new((t(p[0]), -t(p[1]), t(p[2]))) for p in ring] for ring, _ in rows]
    verts_i = [[b.bm.verts.new((t(p[0]), -t(yc + (p[1] - yc) * shrink), t(p[2] + 0.03))) for p in ring]
               for ring, _ in rows]
    faces = []
    for i in range(sections):
        for j0, j1 in bands:
            for j in range(j0, j1):
                for vs, flip in ((verts_o, False), (verts_i, True)):
                    q = [vs[i][j], vs[i + 1][j], vs[i + 1][j + 1], vs[i][j + 1]]
                    if flip:
                        q.reverse()
                    try:
                        faces.append(b.bm.faces.new(q))
                    except ValueError:
                        pass
        for j in ((0, around) if full else ()):  # the gunwale: out to in
            q = [verts_o[i][j], verts_i[i][j], verts_i[i + 1][j], verts_o[i + 1][j]]
            if j == around:
                q.reverse()
            try:
                faces.append(b.bm.faces.new(q))
            except ValueError:
                pass
    used = {v for f in faces for v in f.verts}
    for v in [v for row in verts_o + verts_i for v in row if v not in used]:
        b.bm.verts.remove(v)
    # Each face turned to be seen (Godot draws front faces only): the outer skin away from the boat's middle line
    # (at her gunwale's height), the inner one towards it; an open piece of planking (a stage) is no closed shell
    # for recalc_face_normals.
    inner = {v for row in verts_i for v in row}
    from mathutils import Vector
    for f in faces:
        f.normal_update()
        c = f.calc_center_median()
        out = c - Vector((c.x, -t(yc), t(zk + depth)))
        is_inner = all(v in inner for v in f.verts)
        if (f.normal.dot(out) < 0) != is_inner and out.length > 1e-6:
            f.normal_flip()
    if not full:  # a stage's open planking is seen from inside and outside: both sides
        dup = bmesh.ops.duplicate(b.bm, geom=faces)
        back = [g for g in dup["geom"] if isinstance(g, bmesh.types.BMFace)]
        bmesh.ops.reverse_faces(b.bm, faces=back)
        faces = faces + back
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


def real_fish(b, x, y, z, size, rng, pose="lie", yaw=0.0, tilt=0.0):
    """A fish (owner 2026-11-29: real ones): a body flattened side to side, deepest a little behind the head,
    tapering to the tail's root; a forked tail fin, a dorsal fin, small fins under it, a dark eye on each side; built
    along +z (tail to head) at the origin and laid: "lie" on its side heading `yaw`, tilted by `tilt` (in a heap),
    "hang" head down from its tail (a rack). (x, y, z) its middle (lying) or its tail (hung)."""
    from mathutils import Matrix
    import bo_hunt as H
    s_ = size
    m = b.mark()
    flat = lambda a: 1.0 / math.sqrt((math.cos(a) / 0.45) ** 2 + math.sin(a) ** 2)  # thin side to side (local x)
    prof = [(0.022, 0.1), (0.05, 0.22), (0.09, 0.38), (0.115, 0.52), (0.11, 0.66), (0.085, 0.8), (0.05, 0.92),
            (0.0, 0.99)]
    tint = rng.uniform(0.3, 0.7)
    b.lathe(0, 0, 0, [(t(r * s_), t(h * s_)) for r, h in prof], "fish", sides=16 if b.detail else 6, stage=0.96,
            tint=tint, shape=flat)
    def pt(px, py, pz):
        return (t(px * s_), t(py * s_), t(pz * s_))
    def fin(*pts):
        q = [pt(*p_) for p_ in pts]
        b.poly(q, "fish", stage=0.96, tint=tint * 0.5)
        b.poly(list(reversed(q)), "fish", stage=0.96, tint=tint * 0.5)
    if b.detail:
        fin((0, 0.02, 0.11), (0, 0.13, -0.04), (0, 0.0, 0.04))  # the tail's two lobes
        fin((0, -0.02, 0.11), (0, 0.0, 0.04), (0, -0.13, -0.04))
        fin((0, 0.105, 0.38), (0, 0.19, 0.5), (0, 0.17, 0.58), (0, 0.11, 0.64))  # the dorsal fin
        fin((0, -0.1, 0.36), (0, -0.15, 0.42), (0, -0.105, 0.46))  # the anal fin
        for side in (-1, 1):
            e = pt(side * 0.034, 0.03, 0.85)
            b.cbox(e[0] - t(0.007 * s_), e[1] - t(0.007 * s_), e[2] - t(0.007 * s_), t(0.014 * s_), t(0.014 * s_),
                   t(0.014 * s_), t(0.003 * s_), "dark_wood", stage=0.97)
    if pose == "hang":
        place = Matrix.Translation((t(x), -t(y), t(z))) @ Matrix.Rotation(math.pi, 4, "X")
    else:
        place = (Matrix.Translation((t(x), -t(y), t(z))) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
                 @ Matrix.Rotation(-math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -t(0.5 * s_))))
    H._place_since(b, m, place)


def fish(b, x, y, z, size, rng, hang=True):
    """The fish of the racks and vats: hung by the tail (x, y, z its tail) or lying along x."""
    if hang:
        real_fish(b, x, y, z, size, rng, pose="hang")
    else:
        real_fish(b, x + 0.5 * size, y, z + 0.03 * size, size, rng, yaw=rng.uniform(-0.2, 0.2))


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
    """The boat on its stocks while it is built (slot 0, in 4 stages: the fishery's boat_progress, boot.gd
    fishery_slots), the timber for it heaped beside (slot 3: 4 layers, used up as she grows), and the moored boat
    (slot 1) with her rope to the bollard."""
    sx0, sx1, sy = STOCKS
    zk, wid, dep = 0.2, 0.75, 0.42
    fish_ = GD.code("fish")
    # Stage 1: the stocks, the keel with its stem and stern post; 2: the ribs; 3: the strakes of the bottom;
    # 4: the sides up to the gunwale (then she is launched: slot 1).
    b.store = (0, fish_, 1)
    b.prop("stocks", t(sx0 - 0.07), t(sy - 0.45), 0, t(sx1 + 0.07), t(sy + 0.45), t(1.02))
    for fx in (sx0 + 0.5, sx1 - 0.5):  # two trestles under her, wedges against her keel
        b.cbox(t(fx - 0.1), t(sy - 0.3), 0, t(0.2), t(0.6), t(0.16), t(0.015), "dark_wood", stage=0.9, tint=0.4)
        for side in (-1, 1):
            b.box(t(fx - 0.04), t(sy + side * 0.09 - 0.03), t(0.16), t(0.08), t(0.06), t(0.07), "wood", stage=0.9)
    hull(b, sx0, sx1, sy, zk, wid, dep, "wood", frame="keel")
    b.store = (0, fish_, 2)
    hull(b, sx0, sx1, sy, zk, wid, dep, "wood", frame="ribs")
    if b.detail:  # props holding the ribs upright, from the ground
        for k in range(3):
            fx = sx0 + 0.6 + k * 0.55
            for side in (-1, 1):
                b.log((t(fx), t(sy + side * 0.5), t(0.0)), (t(fx), t(sy + side * 0.32), t(zk + dep * 0.7)), t(0.012),
                      sides=5, stage=0.92, tint=0.5)
    b.store = (0, fish_, 3)
    q = 14
    hull(b, sx0, sx1, sy, zk, wid, dep, "wood", tint=0.55, sections=28 if b.detail else 8, around=q,
         bands=[(2, q - 2)])  # the bottom and most of the sides
    b.store = (0, fish_, 4)
    hull(b, sx0, sx1, sy, zk, wid, dep, "wood", tint=0.5, sections=28 if b.detail else 8, around=q,
         bands=[(0, 2), (q - 2, q)])  # the sheer strakes up to the gunwale
    b.store = None
    # The timber brought for her (slot 3): planks and two logs in four layers on bearers, the top layer used first.
    b.prop("boat timber", t(0.4), t(1.52), 0, t(2.35), t(1.9), t(0.34))
    for bx in (0.55, 2.15):
        b.box(t(bx), t(1.54), 0, t(0.08), t(0.34), t(0.06), "dark_wood", stage=0.9)
    for layer in range(1, 5):
        b.store = (3, fish_, layer)
        z = 0.06 + (layer - 1) * 0.07
        for k in range(4 if b.detail else 1):
            b.box(t(0.45 + 0.02 * (layer % 2)), t(1.55 + k * 0.08 + 0.003), t(z), t(1.85), t(0.074), t(0.07), "wood",
                  stage=0.9, tint=rng.uniform(0.35, 0.7))
        b.store = None
    bx0, bx1, by = BOAT
    b.store = (1, fish_, 1)
    zk = WATER - 0.1  # her keel 10 cm under the water: half her side above it (owner 2026-11-29: she sat too low)
    b.prop("moored boat", t(bx0 - 0.02), t(by - 0.45), t(zk - 0.02), t(bx1 + 0.02), t(by + 0.45), t(zk + 0.6))
    hull(b, bx0, bx1, by, zk, 0.8, 0.4, "wood", tint=0.45, sections=32 if b.detail else 8, around=16 if b.detail else 4)
    hull(b, bx0, bx1, by, zk, 0.8, 0.4, "wood", frame="keel")
    if b.detail:
        # A band of blue paint along her sheer strake, both sides.
        for s in (-1, 1):
            pts = [(bx0 + (bx1 - bx0) * f, by + s * (0.4 * math.sin(math.pi * f) ** 0.7 + 0.005),
                    zk + 0.4 + 0.12 * (2 * f - 1) ** 2 - 0.05) for f in [i / 20 for i in range(2, 19)]]
            b.tube_path(_T(pts), t(0.02), "blue_paint", sides=6, stage=0.95, caps=False)
        boat_dressing(b, bx0, bx1, by, zk + 0.4, rng)
        b.tube_path(_T([(bx1 - 0.15, by + 0.3, zk + 0.45), (2.92, -0.1, 0.05), (2.95, 0.06, 0.25)]), t(0.008), "rope",
                    sides=4, stage=0.96)  # her rope to the bollard
    b.store = None


def catch(b, rng):
    """Baskets of fish on the jetty while a load waits (slot 2): each full and heaped, fish lying every way."""
    b.store = (2, GD.code("fish"), 1)
    jx0, jx1, jy = JETTY
    for k, (cx, cy) in enumerate(((jx0 + 0.2, -0.3), (jx1 - 0.2, -0.7), (jx0 + 0.2, -1.1))):
        b.prop("fish basket %d" % k, t(cx - 0.17), t(cy - 0.17), t(0.07), t(cx + 0.17), t(cy + 0.17), t(0.42))
        b.lathe(t(cx), t(cy), t(0.07), [(t(0.12), 0), (t(0.15), t(0.18)), (t(0.16), t(0.2)), (t(0.13), t(0.2)),
                                        (t(0.12), t(0.06))], "hay", sides=16 if b.detail else 6, stage=0.95, tint=0.4)
        if b.detail:
            g = random.Random("basket %d" % k)
            for layer, (z, n, r) in enumerate(((0.16, 5, 0.06), (0.21, 5, 0.06), (0.26, 4, 0.045), (0.3, 2, 0.02))):
                for i in range(n):  # a heap: layer on layer, each fish its own way, the top over the rim
                    a = 2 * math.pi * i / n + g.uniform(-0.4, 0.4) + layer
                    rr = g.uniform(0.3, 1.0) * r
                    real_fish(b, cx + rr * math.cos(a), cy + rr * math.sin(a), z + g.uniform(-0.01, 0.01),
                              g.uniform(0.18, 0.24), g, yaw=g.uniform(0, 2 * math.pi), tilt=g.uniform(-0.35, 0.35))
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
    elif name == "shrine":  # Poseidon's altar (owner 2026-11-29: a better altar and fish): a step, a moulded die,
        # horns at its corners, embers on its top; a fish offered on a bronze dish, shells, a jug; his trident by it
        b.solid("altar", t(2.8), t(3.15), 0, t(3.42), t(3.75), t(0.72), block="altar")
        b.cbox(t(2.8), t(3.15), 0, t(0.62), t(0.6), t(0.08), t(0.015), "stone", stage=0.4, tint=0.45)  # its step
        b.cbox(t(2.86), t(3.21), t(0.08), t(0.5), t(0.48), t(0.05), t(0.012), "stone_cool", stage=0.41, tint=0.6)  # base
        b.cbox(t(2.9), t(3.25), t(0.13), t(0.42), t(0.4), t(0.5), t(0.01), "stone_cool", stage=0.42, tint=0.5)  # die
        b.cbox(t(2.86), t(3.21), t(0.63), t(0.5), t(0.48), t(0.05), t(0.012), "stone_cool", stage=0.43, tint=0.6)  # cornice
        b.cbox(t(2.88), t(3.23), t(0.68), t(0.46), t(0.44), t(0.04), t(0.01), "marble", stage=0.44)  # its top
        for hx in (2.92, 3.3):  # the horns at its corners
            for hy in (3.27, 3.63):
                b.lathe(t(hx), t(hy), t(0.72), [(t(0.035), 0), (t(0.02), t(0.05)), (t(0.0), t(0.075))], "marble",
                        sides=12, stage=0.45)
        if b.detail:
            D.meander(b, 2.92, 3.655, 0.38, 0.52, along_x=True, outward=1, unit=0.035, part="blue_paint", stage=0.45)
            for dy in (-0.05, 0.0, 0.05):  # a trident painted on its face, under the key
                b.box(t(3.11 + dy), t(3.652), t(0.24 + (0.04 if dy == 0 else 0.0)), t(0.012), t(0.004), t(0.16),
                      "blue_paint", stage=0.46)
            b.box(t(3.05), t(3.652), t(0.24), t(0.13), t(0.004), t(0.012), "blue_paint", stage=0.46)
            b.box(t(3.105), t(3.652), t(0.14), t(0.012), t(0.004), t(0.12), "blue_paint", stage=0.46)
        b.prop("offerings", t(2.92), t(3.27), t(0.72), t(3.36), t(3.6), t(0.86))
        b.lathe(t(3.02), t(3.42), t(0.72), [(t(0.06), 0), (t(0.11), t(0.02)), (t(0.12), t(0.03)), (t(0.1), t(0.03)),
                                            (t(0.0), t(0.025))], "bronze", sides=20, stage=0.95)  # the dish
        real_fish(b, 3.02, 3.42, 0.775, 0.22, rng, yaw=0.3)
        for k in range(5):  # embers on the hearth at its back, ash round them
            b.cbox(t(3.18 + rng.uniform(0, 0.1)), t(3.3 + rng.uniform(0, 0.08)), t(0.72), t(0.04), t(0.04),
                   t(rng.uniform(0.015, 0.03)), t(0.006), ("flower_red", "dark_wood", "ochre")[k % 3], stage=0.96)
        for k, (sx, sy) in enumerate(((3.2, 3.5), (3.27, 3.53), (3.15, 3.55))):  # scallop shells, ribbed
            b.lathe(t(sx), t(sy), t(0.72), [(t(0.035), 0), (t(0.02), t(0.012)), (t(0.0), t(0.015))], "marble",
                    sides=20, stage=0.96, tint=0.75, shape=lambda a: 1.0 + 0.12 * abs(math.sin(5 * a)))
        b.prop("trident", t(3.45), t(3.3), 0, t(3.62), t(3.6), t(1.78))
        b.log((t(3.55), t(3.45), t(0.0)), (t(3.5), t(3.45), t(1.5)), t(0.016), sides=8, stage=0.95)
        b.tube_path(_T([(3.5, 3.36, 1.5), (3.5, 3.54, 1.5)]), t(0.012), "bronze", sides=6, stage=0.95)  # its crossbar
        for dy in (-0.09, 0.0, 0.09):  # three prongs, barbed at their tips
            top = 1.74 if dy == 0 else 1.68
            b.tube_path(_T([(3.5, 3.45 + dy, 1.5), (3.5, 3.45 + dy * 1.05, top)]), t(0.009), "bronze", sides=6, stage=0.95)
            b.tube_path(_T([(3.5, 3.45 + dy * 1.05, top), (3.5, 3.45 + dy * 1.05 + 0.02, top - 0.04)]), t(0.006),
                        "bronze", sides=5, stage=0.95)
        D.hydria(b, 2.68, 3.86, scale=0.42, rng=rng, name="libation jug")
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
