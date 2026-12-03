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
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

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


def hull(b, x0, x1, yc, zk, width, depth, part, tint=0.5, sections=28, around=14, bands=None, frame=False,
         sheer=0.12, paint=None, levels=None):
    """A small boat's hull along x: pointed at both ends, its sheer rising to them, a U section deepest amidships;
    a planked shell of two faces (out and in) joined along the gunwale. zk the keel's height amidships. `bands`:
    the strakes to plank, as (from, to) in the section's steps (0 and `around` the two gunwales, around / 2 the
    keel), all of them when None (the gunwale only then); `frame` the keel, its stem and stern posts and the ribs
    alone (a hull on its stocks, ch. 25 point 3). `sheer`: how far the gunwale rises to the ends, or (stern, bow)
    (the trireme, ch. 48: her stern rises higher). `paint(f, s)`: the outer planks' part by f along (0-1) and s down
    the side (0 the gunwale, 1 the keel), None for `part` (the trireme's painted strakes). `levels(f)`: the depths (s,
    rising) where the paint changes, each pinned to its own step of the half section ([(s, step), ...], steps up to
    around / 2), so the edges run along the planks instead of stepping from face to face (owner 2026-12-02)."""
    from bo_asset import STILL
    import bmesh
    L = x1 - x0
    rows = []
    for i in range(sections + 1):
        f = i / sections
        w = 0.5 * width * math.sin(math.pi * f) ** 0.7
        d = depth * (0.55 + 0.45 * math.sin(math.pi * f))
        rise = sheer if not isinstance(sheer, tuple) else sheer[1 if f > 0.5 else 0]
        top = zk + depth + rise * (2 * f - 1) ** 2  # the sheer
        half = around // 2
        anchors = [(0, 0.0)] + [(k, math.asin(min(1.0, lv))) for lv, k in (levels(f) if levels else [])] + \
            [(half, math.pi / 2)]
        th = []
        for j in range(half + 1):
            for (k0, a0), (k1, a1) in zip(anchors, anchors[1:]):
                if k0 <= j <= k1:
                    th.append(a0 + (a1 - a0) * (j - k0) / max(1, k1 - k0))
                    break
        th = th + [math.pi - a for a in reversed(th[:-1])]
        ring = [(x0 + L * f, yc - w * math.cos(a), top - d * math.sin(a)) for a in th]
        rows.append((ring, top, th))
    sd, step = (8, 1) if b.detail else (4, 7)  # the far view: fewer sides and points
    if frame == "keel":  # the keel along the bottom, the stem and the stern post rising at its ends
        b.tube_path(_T([ring[around // 2] for ring, _, _ in rows[::step]] + ([rows[-1][0][around // 2]] if step > 1 else [])),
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
    verts_o = [[b.bm.verts.new((t(p[0]), -t(p[1]), t(p[2]))) for p in ring] for ring, _, _ in rows]
    verts_i = [[b.bm.verts.new((t(p[0]), -t(yc + (p[1] - yc) * shrink), t(p[2] + 0.03))) for p in ring]
               for ring, _, _ in rows]
    faces = []
    painted = {}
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
                        continue
                    if paint and not flip:
                        th0, th1 = rows[i][2], rows[i + 1][2]
                        s = 0.25 * (math.sin(th0[j]) + math.sin(th0[j + 1]) + math.sin(th1[j]) + math.sin(th1[j + 1]))
                        p = paint((i + 0.5) / sections, s)
                        if p:
                            painted.setdefault(p, []).append(faces[-1])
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
        b.two_sided.update(faces)  # the two windings kept as built (recalc_face_normals turned one of them back)
    b._tag(faces, part, 0.9, False, False, STILL, (0, 0), tint)
    for p, fs in painted.items():
        b._tag(fs, p, 0.9, False, False, STILL, (0, 0), tint)
    return faces


def boat_eye(b, x0, x1, yc, zt, side, half=0.4, depth=0.4, sheer=0.12, back=0.32, scale=1.0, iris="blue_paint"):
    """The eye painted on each side of the bow (owner, 2026-11-29, after a photograph of a Greek boat's eye): an
    almond outlined in black, pointed at its back, its front end rounded, a black spur down from under its front;
    white inside, a teal iris ringed in black towards the bow, the dark pupil filling the iris's upper half. Each
    layer is laid on the hull (`hull`: width 0.8, depth 0.4, the sheer zt + 0.12 (2f - 1)^2) a little further
    out, so the paint follows the planks' curve (B-036: a coat lies on what it is painted on). Another hull (the
    trireme, ch. 48): its half width, depth and bow sheer, the eye `back` from the bow, `scale` its size."""
    L = x1 - x0
    def at(u, v, out):  # u along her towards the bow, v up, from the eye's middle; metres
        u, v = u * scale, v * scale
        x = x1 - back + u
        f = min(max((x - x0) / L, 0.02), 0.98)
        w = half * math.sin(math.pi * f) ** 0.7
        d = depth * (0.55 + 0.45 * math.sin(math.pi * f))
        top = zt + sheer * (2 * f - 1) ** 2
        z = top - 0.12 * scale + v
        sn = min(max((top - z) / d, 0.0), 1.0)
        return (t(x), t(yc + side * (w * math.sqrt(1 - sn * sn) + out)), t(z))
    def paint(pts, part, out, tint=0.5):
        # in rings round the shape's middle, each point on the hull, so the paint bends with her planks
        cu, cv = sum(u for u, _ in pts) / len(pts), sum(v for _, v in pts) / len(pts)
        rings = [[at(cu + (u - cu) * k / 3, cv + (v - cv) * k / 3, out) for u, v in pts] for k in (3, 2, 1)]
        mid = at(cu, cv, out)
        n = len(pts)
        faces = [[rings[r][i], rings[r][(i + 1) % n], rings[r + 1][(i + 1) % n], rings[r + 1][i]]
                 for r in range(2) for i in range(n)] + [[rings[2][i], rings[2][(i + 1) % n], mid] for i in range(n)]
        for face in faces:  # one face each, turned out of the hull and kept so (not recalculated)
            f = b.poly(face, part, stage=0.96, tint=tint)[0]
            f.normal_update()
            if f.normal.y * -side < 0:
                f.normal_flip()
            b.two_sided.add(f)
    def ring(cu, cv, r, n=16):
        return [(cu + r * math.cos(2 * math.pi * k / n), cv + r * math.sin(2 * math.pi * k / n)) for k in range(n)]
    upper = [(-0.13, 0.04), (-0.09, 0.05), (-0.03, 0.057), (0.03, 0.055), (0.08, 0.042), (0.11, 0.022), (0.125, 0.0)]
    lower = [(0.12, -0.022), (0.095, -0.04), (0.04, -0.052), (-0.02, -0.045), (-0.07, -0.025), (-0.11, 0.012)]
    almond = upper + lower
    mid = (sum(u for u, _ in almond) / len(almond), sum(v for _, v in almond) / len(almond))
    paint(almond, "black_paint", 0.004)
    paint([(0.095, -0.036), (0.135, -0.085), (0.118, -0.03)], "black_paint", 0.004)  # the spur
    paint([(mid[0] + (u - mid[0]) * 0.84, mid[1] + (v - mid[1]) * 0.8) for u, v in almond], "plaster", 0.007, 0.9)
    paint(ring(0.055, 0.0, 0.04), "black_paint", 0.010)
    paint(ring(0.055, 0.0, 0.032), iris, 0.013, 0.9)  # the iris, a light teal (the trireme's red)
    paint(ring(0.05, 0.009, 0.023, 14), "black_paint", 0.016, 0.3)  # the pupil over its upper half


def boat_dressing(b, x0, x1, yc, zt, rng):
    """In the moored boat: two thwarts, a pair of oars, a painted eye on each side of the bow (the Greek boats'
    eye), a coil of rope."""
    L = x1 - x0
    for f in (0.35, 0.62):
        b.box(t(x0 + L * f - 0.06), t(yc - 0.3), t(zt - 0.12), t(0.12), t(0.6), t(0.03), "wood", stage=0.94, tint=0.6)
    for side in (-1, 1):
        b.log((t(x0 + L * 0.2), t(yc + side * 0.12), t(zt - 0.06)), (t(x0 + L * 0.78), t(yc + side * 0.14), t(zt - 0.04)),
              t(0.018), sides=5, stage=0.95, tint=0.55)  # an oar
        b.box(t(x0 + L * 0.72), t(yc + side * 0.13 - 0.04), t(zt - 0.05), t(0.18), t(0.08), t(0.015), "wood", stage=0.95)  # its blade, inside the hull
        boat_eye(b, x0, x1, yc, zt, side)
    b.lathe(t(x0 + L * 0.5), t(yc), t(zt - 0.15), [(t(0.12), 0), (t(0.12), t(0.05)), (t(0.05), t(0.05))], "rope",
            sides=12, stage=0.96)


@makes("food")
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
                   t(0.014 * s_), t(0.003 * s_), "dark_flesh", stage=0.97)
    if pose == "hang":
        place = Matrix.Translation((t(x), -t(y), t(z))) @ Matrix.Rotation(math.pi, 4, "X")
    else:
        place = (Matrix.Translation((t(x), -t(y), t(z))) @ Matrix.Rotation(yaw, 4, "Z") @ Matrix.Rotation(tilt, 4, "X")
                 @ Matrix.Rotation(-math.pi / 2, 4, "Y") @ Matrix.Translation((0, 0, -t(0.5 * s_))))
    H._place_since(b, m, place)


SAIL_STAGES = 5  # the unfurled sail in strips from the yard down, their build stages 0.91, 0.93 ... (the boat's walker)
SAIL_PERIOD = 3.0  # a gust (s)
@makes("cloth")


def rig(b, x0, x1, yc, zt, rng, furled=True, scale=1.0, band="cloth"):
    """A fishing boat's rig (owner 2026-11-29: a wide sail on one yard): a mast stepped a little forward of
    amidships, its yard across the boat near the top on a halyard, the sail furled along the yard and tied
    (furled), or set (not furled): strips of linen from the yard down, bellied forward by the wind, a red band
    across them, sheets from its foot to the stern; each strip its own build stage (it unfurls as the walker's
    build rises, boot.gd) and its own loop group (it fills and slackens in the gusts). Returns the mast's x and the
    yard's height. `scale`: the rig's size against the fishing boat's (the merchantman's, bo_pier.trade_ship);
    `band` the part of the band across the sail."""
    L = x1 - x0
    mx = x0 + 0.58 * L
    top = zt + 1.85 * scale
    yz = top - 0.14 * scale
    half = 0.95 * scale  # the yard's half length: a wide sail
    b.log((t(mx), t(yc), t(zt - 0.3)), (t(mx), t(yc), t(top)), t(0.035 * scale), sides=10 if b.detail else 5, stage=0.9,
          tint=0.55)
    b.lathe(t(mx), t(yc), t(top), [(t(0.04), 0), (t(0.0), t(0.05))], "dark_wood", sides=8, stage=0.9)  # its truck
    if furled:  # moored: the yard lowered along her, fore and aft, the sail furled on it and tied with gaskets
        yz = zt + 0.55
        b.tube_path(_T([(mx - half * 0.9, yc, yz - 0.03), (mx, yc, yz), (mx + half * 0.7, yc, yz - 0.02)]), t(0.024),
                    "wood", sides=8 if b.detail else 4, stage=0.9, tint=0.5)
        b.tube_path(_T([(mx - half * 0.85 + 1.5 * half * k / 10, yc, yz - 0.075 + 0.01 * math.sin(math.pi * k / 10))
                        for k in range(11)]), t(0.05), "linen", sides=10 if b.detail else 5, stage=0.9, tint=0.7)
        if b.detail:
            for k in range(1, 8):
                b.tube_path(_T([(mx - half * 0.85 + 1.5 * half * k / 8, yc + 0.056 * math.cos(a), yz - 0.075 + 0.056 *
                                 math.sin(a)) for a in [2 * math.pi * i / 10 for i in range(11)]]), t(0.007), "rope",
                            sides=4, stage=0.9, caps=False)
            b.tube_path(_T([(mx + 0.03, yc, top - 0.02), (mx + 0.03, yc, yz + 0.03)]), t(0.006), "rope", sides=4,
                        stage=0.9)  # the halyard
        return mx, yz
    b.tube_path(_T([(mx - half * 0.05, yc - half, yz - 0.03), (mx, yc, yz), (mx - half * 0.05, yc + half, yz - 0.03)]),
                t(0.024), "wood", sides=8 if b.detail else 4, stage=0.9, tint=0.5)  # the yard, its arms drooping
    if b.detail:
        b.tube_path(_T([(mx + 0.03, yc, top - 0.02), (mx + 0.03, yc, yz + 0.03)]), t(0.006), "rope", sides=4, stage=0.9)
        for side in (-1, 1):  # the stays to the bow and the stern
            b.tube_path(_T([(mx, yc, top - 0.05), (x1 - 0.1 if side > 0 else x0 + 0.1, yc, zt + 0.05)]), t(0.005),
                        "rope", sides=4, stage=0.9)
    import bmesh
    from bo_asset import STILL
    H = 1.3 * scale  # the sail's height under the yard
    cols, per = (12, 3) if b.detail else (4, 1)
    def at(u, v):  # u across (0..1, south to north side), v down (0..1)
        belly = 0.26 * scale * math.sin(math.pi * u) * math.sin(math.pi * (0.15 + 0.85 * v))
        return (mx + 0.03 + belly + 0.08 * v, yc - half * 0.95 * (1 - 0.06 * v) * (1 - 2 * u), yz - 0.05 - H * v)
    for k in range(SAIL_STAGES):
        b.loop = k + 1 if b.detail else None
        part = band if k == 2 else "linen"  # a red band across the sail
        vs = [[b.bm.verts.new((t(p_[0]), -t(p_[1]), t(p_[2]))) for p_ in
               [at(c / cols, (k + r / per) / SAIL_STAGES) for c in range(cols + 1)]] for r in range(per + 1)]
        faces = []
        for r in range(per):
            for c in range(cols):
                q = [vs[r][c], vs[r][c + 1], vs[r + 1][c + 1], vs[r + 1][c]]
                faces.append(b.bm.faces.new(q))
        dup = bmesh.ops.duplicate(b.bm, geom=faces)
        back = [g for g in dup["geom"] if isinstance(g, bmesh.types.BMFace)]
        bmesh.ops.reverse_faces(b.bm, faces=back)
        b._tag(faces + back, part, 0.91 + 0.02 * k, False, False, STILL, (0, 0), 0.6 if part == "linen" else 0.45)
        b.two_sided.update(faces + back)  # both windings kept as built (recalc_face_normals turned one back)
    b.loop = None
    if b.detail:  # the sheets from the sail's foot corners aft (shown once it is set)
        for u in (0.0, 1.0):
            p_ = at(u, 1.0)
            fs = b.tube_path(_T([p_, (x0 + 0.25, yc + (p_[1] - yc) * 0.5, zt + 0.02)]), t(0.005), "rope", sides=4,
                             stage=0.99)
    return mx, yz


def fish(b, x, y, z, size, rng, hang=True):
    """The fish of the racks and vats: hung by the tail (x, y, z its tail) or lying along x."""
    if hang:
        real_fish(b, x, y, z, size, rng, pose="hang")
    else:
        real_fish(b, x + 0.5 * size, y, z + 0.03 * size, size, rng, yaw=rng.uniform(-0.2, 0.2))


def shore(b, rng, jetty=True):
    """The quay along the shore and the jetty out over the water (the urchin quay: the quay alone)."""
    b.solid("quay", 0, 0, t(WATER - 0.15), t(4.0), t(QUAY), t(0.04), block="quay")
    for k in range(8 if b.detail else 1):  # its stones
        w = 4.0 / (8 if b.detail else 1)
        b.cbox(t(k * w + 0.005), 0, t(WATER - 0.15), t(w - 0.01), t(QUAY), t(0.19 - WATER), t(0.02), "stone",
               stage=0.05, tint=rng.uniform(0.35, 0.6))
    if not jetty:
        return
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
         windows=[("n", 0.8, 0.4, 0.95, 0.4), ("w", "mid", 0.35, 1.0, 0.35)])  # the east side for the net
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
    b.prop("moored boat", t(bx0 - 0.02), t(by - 0.45), t(zk - 0.02), t(bx1 + 0.02), t(by + 0.45), t(zk + 0.4 + 1.95))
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
    rig(b, bx0, bx1, by, zk + 0.4, rng, furled=True)  # her sail furled on its yard (it is set when she sails)
    b.store = None


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
@makes("food")
def catch(b, rng):
    """Baskets of fish on the jetty while a load waits (slot 2): each full and heaped, fish lying every way."""
    b.store = (2, GD.code("fish"), 1)
    jx0, jx1, jy = JETTY
    for k, (cx, cy) in enumerate(((jx0 + 0.2, -0.3), (jx1 - 0.2, -0.7), (jx0 + 0.2, -1.1))):
        b.prop("fish basket %d" % k, t(cx - 0.17), t(cy - 0.17), t(0.07), t(cx + 0.17), t(cy + 0.17), t(0.42))
        b.lathe(t(cx), t(cy), t(0.07), [(t(0.12), 0), (t(0.15), t(0.18)), (t(0.16), t(0.2)), (t(0.13), t(0.2)),
                                        (t(0.12), t(0.06))], "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.4)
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
            b.cbox(t(nx - 0.06), t(yy - 0.03), t(h - 0.16), t(0.06), t(0.06), t(0.05), t(0.01), "wood", stage=0.96, tint=0.9)  # a float (cork: wood)
    b.loop = None
    if not b.detail:
        return
    pivot = Vector((t(nx), 0.0, t(h - 0.05)))

    def pose(time):
        a = math.radians(7) * math.sin(2 * math.pi * time / PERIOD)
        return {1: Matrix.Translation(pivot) @ Matrix.Rotation(a, 4, "Y") @ Matrix.Translation(-pivot)}
    b.loop_anim = (PERIOD, pose)
    b.loop_allow = ("net poles",)


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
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
            with b.making("fire"):
                b.cbox(t(2.95 + rng.uniform(0, 0.45)), t(3.3 + rng.uniform(0, 0.35)), 0, t(0.07), t(0.07),
                       t(rng.uniform(0.03, 0.07)), t(0.01), ("embers", "dark_wood", "embers")[k % 3], stage=0.95,
                       tint=(0.3, 0.5, 0.7)[k % 3])
    elif name == "shrine":  # Poseidon's altar (owner 2026-11-29): north of the yard by the water, its face to the
        # sea (the model's north turns to the water: the player sees its key and trident from the water side). A step,
        # a moulded die, horns at its corners, embers on its top; a fish on a bronze dish, shells, a jug; his trident.
        ax0, ay0, ax1, ay1 = 2.95, 0.55, 3.57, 1.15  # the step
        b.solid("altar", t(ax0), t(ay0), 0, t(ax1), t(ay1), t(0.72), block="altar")
        b.cbox(t(ax0), t(ay0), 0, t(0.62), t(0.6), t(0.08), t(0.015), "stone", stage=0.4, tint=0.45)
        b.cbox(t(ax0 + 0.06), t(ay0 + 0.06), t(0.08), t(0.5), t(0.48), t(0.05), t(0.012), "stone_cool", stage=0.41, tint=0.6)
        b.cbox(t(ax0 + 0.1), t(ay0 + 0.1), t(0.13), t(0.42), t(0.4), t(0.5), t(0.01), "stone_cool", stage=0.42, tint=0.5)
        b.cbox(t(ax0 + 0.06), t(ay0 + 0.06), t(0.63), t(0.5), t(0.48), t(0.05), t(0.012), "stone_cool", stage=0.43, tint=0.6)
        b.cbox(t(ax0 + 0.08), t(ay0 + 0.08), t(0.68), t(0.46), t(0.44), t(0.04), t(0.01), "marble", stage=0.44)
        for hx in (ax0 + 0.12, ax0 + 0.5):  # the horns at its corners
            for hy in (ay0 + 0.12, ay0 + 0.48):
                b.lathe(t(hx), t(hy), t(0.72), [(t(0.035), 0), (t(0.02), t(0.05)), (t(0.0), t(0.075))], "marble",
                        sides=12, stage=0.45)
        fy = ay0 + 0.1  # the die's north face
        if b.detail:
            D.meander(b, ax0 + 0.12, fy - 0.005, 0.38, 0.52, along_x=True, outward=-1, unit=0.035, part="blue_paint",
                      stage=0.45)
            cx = ax0 + 0.31  # a trident painted on its north face, under the key
            for dx in (-0.05, 0.0, 0.05):
                b.box(t(cx + dx - 0.006), t(fy - 0.004), t(0.28 + (0.04 if dx == 0 else 0.0)), t(0.012), t(0.004), t(0.16),
                      "blue_paint", stage=0.46)
            b.box(t(cx - 0.065), t(fy - 0.004), t(0.28), t(0.13), t(0.004), t(0.012), "blue_paint", stage=0.46)
            b.box(t(cx - 0.006), t(fy - 0.004), t(0.16), t(0.012), t(0.004), t(0.12), "blue_paint", stage=0.46)
        b.prop("offerings", t(ax0 + 0.12), t(ay0 + 0.12), t(0.72), t(ax0 + 0.5), t(ay0 + 0.48), t(0.86))
        dx_, dy_ = ax0 + 0.24, ay0 + 0.3  # the dish (owner 2026-11-29: it was missing): a shallow bronze bowl, its rim
        b.lathe(t(dx_), t(dy_), t(0.721), [(t(0.0), 0), (t(0.06), 0), (t(0.1), t(0.022)), (t(0.115), t(0.035)),
                                            (t(0.105), t(0.04)), (t(0.09), t(0.03)), (t(0.05), t(0.016)), (t(0.0), t(0.014))],
                "bronze", sides=24, stage=0.95, tint=0.6)
        real_fish(b, dx_, dy_, 0.765, 0.2, rng, yaw=1.3)
        for k in range(5):  # embers on the hearth at its back (south)
            with b.making("fire"):
                b.cbox(t(ax0 + 0.36 + rng.uniform(0, 0.08)), t(ay0 + 0.3 + rng.uniform(0, 0.12)), t(0.72), t(0.04), t(0.04),
                       t(rng.uniform(0.015, 0.03)), t(0.006), ("embers", "dark_wood", "embers")[k % 3], stage=0.96,
                       tint=(0.3, 0.5, 0.7)[k % 3])
        for k, (sx, sy) in enumerate(((ax0 + 0.16, ay0 + 0.16), (ax0 + 0.22, ay0 + 0.14), (ax0 + 0.42, ay0 + 0.17))):
            b.lathe(t(sx), t(sy), t(0.72), [(t(0.035), 0), (t(0.02), t(0.012)), (t(0.0), t(0.015))], "marble",
                    sides=20, stage=0.96, tint=0.75, shape=lambda a: 1.0 + 0.12 * abs(math.sin(5 * a)))
        b.prop("trident", t(ax1 + 0.02), t(ay0 + 0.1), 0, t(ax1 + 0.18), t(ay0 + 0.5), t(1.78))
        tx = ax1 + 0.1
        b.log((t(tx + 0.03), t(ay0 + 0.3), t(0.0)), (t(tx), t(ay0 + 0.3), t(1.5)), t(0.016), sides=8, stage=0.95)
        b.tube_path(_T([(tx, ay0 + 0.21, 1.5), (tx, ay0 + 0.39, 1.5)]), t(0.012), "bronze", sides=6, stage=0.95)
        for dy in (-0.09, 0.0, 0.09):  # three prongs, barbed at their tips
            top = 1.74 if dy == 0 else 1.68
            b.tube_path(_T([(tx, ay0 + 0.3 + dy, 1.5), (tx, ay0 + 0.3 + dy * 1.05, top)]), t(0.009), "bronze", sides=6,
                        stage=0.95)
            b.tube_path(_T([(tx, ay0 + 0.3 + dy * 1.05, top), (tx, ay0 + 0.32 + dy * 1.05, top - 0.04)]), t(0.006),
                        "bronze", sides=5, stage=0.95)
        D.hydria(b, 3.25, 1.4, scale=0.42, rng=rng, name="libation jug")
    else:  # salt (owner 2026-11-29: more detail): two hollow stone vats of fish in brine under salt, a gutting
        # table with fish, a knife and a basket of guts; jars of fish sauce in a rack; a heap of salt with its scoop, a sack
        b.prop("salting vats", t(2.76), t(3.16), 0, t(3.62), t(3.84), t(0.5))
        for vx in (2.97, 3.41):  # each a stone tank: floor and four walls, brine inside, fish lying in it, salt on them
            x0, y0, x1, y1 = vx - 0.2, 3.18, vx + 0.2, 3.82
            b.cbox(t(x0), t(y0), 0, t(x1 - x0), t(y1 - y0), t(0.11), t(0.015), "stone", stage=0.4, tint=0.45)
            for wx0, wy0, wx1, wy1 in ((x0, y0, x1, y0 + 0.07), (x0, y1 - 0.07, x1, y1), (x0, y0 + 0.07, x0 + 0.07, y1 - 0.07),
                                       (x1 - 0.07, y0 + 0.07, x1, y1 - 0.07)):
                b.cbox(t(wx0), t(wy0), t(0.11), t(wx1 - wx0), t(wy1 - wy0), t(0.33), t(0.012), "stone", stage=0.41,
                       tint=0.5)
            with b.making("water"):
                b.box(t(x0 + 0.07), t(y0 + 0.07), t(0.11), t(x1 - x0 - 0.14), t(y1 - y0 - 0.14), t(0.24), "water", stage=0.95, tint=0.3)  # brine
            if b.detail:
                g = random.Random("vat %.2f" % vx)
                for k in range(6):  # fish in the brine, every way, half under it
                    real_fish(b, vx + g.uniform(-0.05, 0.05), 3.3 + k * 0.08, 0.36, g.uniform(0.18, 0.22), g,
                              yaw=g.uniform(-0.5, 0.5) + (math.pi if k % 2 else 0.0), tilt=g.uniform(-0.3, 0.3))
                for k in range(10):  # a crust of coarse salt over them
                    with b.making("salt"):
                        b.cbox(t(vx + g.uniform(-0.11, 0.09)), t(3.27 + g.uniform(0, 0.46)), t(0.38), t(0.03), t(0.03), t(0.012),
                               t(0.004), "salt", stage=0.96, tint=0.6)
        # The gutting table south of the window.
        b.prop("gutting table", t(2.78), t(2.25), 0, t(3.62), t(2.75), t(0.95))
        for tx in (2.84, 3.5):
            for ty in (2.3, 2.64):
                b.box(t(tx), t(ty), 0, t(0.06), t(0.06), t(0.72), "dark_wood", stage=0.9, tint=0.4)
        b.cbox(t(2.8), t(2.27), t(0.72), t(0.8), t(0.46), t(0.06), t(0.01), "wood", stage=0.9, tint=0.55)
        if b.detail:
            for k in range(3):
                real_fish(b, 2.98 + k * 0.17, 2.48 + 0.03 * k, 0.805, 0.22, rng, yaw=1.57 + 0.2 * k)
            b.box(t(3.42), t(2.35), t(0.785), t(0.14), t(0.02), t(0.006), "iron", stage=0.96)  # the knife's blade
            b.box(t(3.36), t(2.345), t(0.78), t(0.07), t(0.03), t(0.015), "dark_wood", stage=0.96)  # its handle
            with b.making("reed"):
                b.lathe(t(3.45), t(2.58), t(0.78), [(t(0.05), 0), (t(0.07), t(0.05)), (t(0.06), t(0.05))], "thatch", sides=12,
                        stage=0.95)  # a little basket of guts
            with b.making("food"):  # the guts in it
                b.lathe(t(3.45), t(2.58), t(0.82), [(t(0.055), 0), (t(0.0), t(0.006))], "meat", sides=12, stage=0.96)
        # Jars of fish sauce in a wooden rack north of the window, by the net.
        b.prop("jar rack", t(2.9), t(1.2), 0, t(3.5), t(1.62), t(0.85))  # clear of the net's sway
        for rx in (2.93, 3.42):
            b.box(t(rx), t(1.22), 0, t(0.05), t(0.38), t(0.7), "dark_wood", stage=0.9, tint=0.4)
        for z in (0.25, 0.62):
            b.box(t(2.93), t(1.23), t(z), t(0.54), t(0.04), t(0.04), "wood", stage=0.9)
            b.box(t(2.93), t(1.55), t(z), t(0.54), t(0.04), t(0.04), "wood", stage=0.9)
        for k in range(3):  # leaning in the rack, their pointed feet in the lower bar's notch
            ax = 3.05 + k * 0.16
            b.lathe(t(ax), t(1.4), t(0.04), [(t(0.0), 0), (t(0.03), t(0.06)), (t(0.09), t(0.24)), (t(0.1), t(0.4)),
                                             (t(0.06), t(0.58)), (t(0.03), t(0.64)), (t(0.035), t(0.7))], "roof_tile",
                    sides=16 if b.detail else 6, stage=0.95, tint=0.4 + 0.1 * k)
            if b.detail:
                b.tube_path(_T([(ax - 0.03, 1.4, 0.62), (ax - 0.07, 1.4, 0.66), (ax - 0.05, 1.4, 0.5)]), t(0.009),
                            "roof_tile", sides=5, stage=0.95, tint=0.4)
        b.prop("salt", t(3.2), t(1.75), 0, t(3.62), t(2.15), t(0.42))
        with b.making("salt"):
            b.lathe(t(3.4), t(1.95), 0, [(t(0.19), 0), (t(0.14), t(0.1)), (t(0.06), t(0.2)), (t(0.0), t(0.24))], "salt",
                    sides=20 if b.detail else 8, stage=0.95, tint=0.85, shape=lambda a: 1.0 + 0.05 * math.sin(7 * a))
        b.log((t(3.28), t(1.86), t(0.12)), (t(3.12 + 0.12), t(1.8), t(0.36)), t(0.012), sides=5, stage=0.96)  # its scoop
        D.sack(b, 2.98, 1.93, scale=0.7, rng=rng, name="salt sack bag")


def fishing_boat(b, rng):
    """The boat out fishing (the fisherman walker, boot.gd): her hull and her rig with the sail set, centred on the
    plot (x 0.9-3.1 m, bow east). Everything but the sail stands from the walker's start (stage 0.5); the sail's
    strips come one by one as boot.gd raises its build from 0.9 to 1 (it unfurls), then fill and slacken in the
    wind: groups 1-5 of the work loop, each swinging about the yard, the lower ones more."""
    from mathutils import Matrix, Vector
    b.water_north = 0.0
    x0, x1, yc = 0.9, 3.1, 2.0
    zk = WATER - 0.1
    b.prop("boat", t(x0 - 0.02), t(yc - 0.45), t(zk - 0.02), t(x1 + 0.02), t(yc + 0.45), t(zk + 0.6))
    hull(b, x0, x1, yc, zk, 0.8, 0.4, "wood", tint=0.45, sections=32 if b.detail else 8, around=16 if b.detail else 4)
    hull(b, x0, x1, yc, zk, 0.8, 0.4, "wood", frame="keel")
    if b.detail:
        for s_ in (-1, 1):
            pts = [(x0 + (x1 - x0) * f, yc + s_ * (0.4 * math.sin(math.pi * f) ** 0.7 + 0.005),
                    zk + 0.4 + 0.12 * (2 * f - 1) ** 2 - 0.05) for f in [i / 20 for i in range(2, 19)]]
            b.tube_path(_T(pts), t(0.02), "blue_paint", sides=6, stage=0.95, caps=False)
        boat_dressing(b, x0, x1, yc, zk + 0.4, rng)
    b.prop("mast", t(x0 + 0.58 * (x1 - x0) - 0.06), t(yc - 0.98), t(zk + 0.6), t(x0 + 0.58 * (x1 - x0) + 0.06),
           t(yc + 0.98), t(zk + 0.4 + 1.95))
    m = b.mark()
    for f in b.bm.faces:  # all of her from the start, but the sail
        for lp in f.loops:
            col = lp[b.col]
            lp[b.col] = (min(col[0], 0.5), col[1], col[2], col[3])
    mx, yz = rig(b, x0, x1, yc, zk + 0.4, rng, furled=False)
    if not b.detail:
        return
    pivot = Vector((t(mx), 0.0, t(yz - 0.05)))

    def pose(time):
        out = {}
        for k in range(SAIL_STAGES):
            a = math.radians(4 + 2.5 * k) * (0.55 + 0.45 * math.sin(2 * math.pi * time / SAIL_PERIOD - 0.5 * k))
            out[k + 1] = Matrix.Translation(pivot) @ Matrix.Rotation(-a, 4, "Y") @ Matrix.Translation(-pivot)
        return out
    b.loop_anim = (SAIL_PERIOD, pose)
    b.loop_allow = ("mast", "boat")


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


# ---- The urchin quay (Urchin Gatherers' Jetty; Z:47-48, docs/gameplay/04-zywnosc.md: as the fishery on a straight
# coast, on the shore of the urchin beds: its gatherers wade to them, no boat; it holds 5 loads; STYL-BUDOWLI ch. 26).
URCHIN_STEPS = (3.0, 3.7, -0.95)  # the steps down into the water: x from, to, how far out (y)
URCHIN_CRANE = (2.6, 0.12, -0.55)  # the rinsing crane: its post's x, y, its arm's end (y) over the water
URCHIN_PERIOD = 4.0  # a dip of the rinsing basket (s)


@makes("food")
def urchin(b, x, y, z, size, rng):
    """A sea urchin: a flattened ball, dark violet, ribbed, its spines out all round (z its foot)."""
    b.lathe(t(x), t(y), t(z), [(t(0.0), 0), (t(0.5 * size), t(0.08 * size)), (t(0.62 * size), t(0.3 * size)),
                               (t(0.5 * size), t(0.55 * size)), (t(0.0), t(0.62 * size))], "urchin",
            sides=14 if b.detail else 6, stage=0.96, tint=rng.uniform(0.3, 0.7),
            shape=lambda a: 1.0 + 0.08 * abs(math.sin(5 * a)))
    if b.detail:
        for k in range(18):  # spines all round, in two rings and up from the crown
            ring = k % 3
            a = 2 * math.pi * k / 18 + rng.uniform(-0.15, 0.15)
            e, r0, out, up = ((0.2, 0.6, 0.5, 0.05), (0.42, 0.55, 0.45, 0.25), (0.58, 0.3, 0.25, 0.45))[ring]
            root = (x + r0 * size * math.cos(a), y + r0 * size * math.sin(a), z + e * size)
            tip = (x + (r0 + out) * size * math.cos(a), y + (r0 + out) * size * math.sin(a), z + (e + up) * size)
            b.tube_path(_T([root, tip]), t(0.016 * size), "urchin", sides=3, stage=0.96, tint=0.15)


def urchin_basket(b, cx, cy, rng, name, seed, z0=0.0, top=0.21, layers=4):
    """A shallow basket heaped with urchins, its foot at `z0` (on the ground, or set on two others' heaps); its box
    up to the heap's top, so another may sit on it."""
    b.prop(name, t(cx - 0.17), t(cy - 0.17), t(z0), t(cx + 0.17), t(cy + 0.17), t(z0 + top))
    b.lathe(t(cx), t(cy), t(z0), [(t(0.12), 0), (t(0.15), t(0.12)), (t(0.16), t(0.14)), (t(0.13), t(0.14)),
                                    (t(0.12), t(0.05))], "thatch", sides=16 if b.detail else 6, stage=0.95, tint=0.45)
    g = random.Random(seed)
    for layer, (z, n, r) in enumerate(((0.05, 6, 0.08), (0.09, 5, 0.06), (0.13, 3, 0.035), (0.16, 1, 0.0))[:layers]):
        for i in range(n if b.detail else min(n, 1)):
            a = 2 * math.pi * i / max(n, 1) + g.uniform(-0.3, 0.3) + layer
            rr = r * g.uniform(0.7, 1.15)
            urchin(b, cx + rr * math.cos(a), cy + rr * math.sin(a), z0 + z + g.uniform(-0.008, 0.008),
                   g.uniform(0.07, 0.09), g)


def _place_since(b, mark, matrix):
    """Moves everything built since `mark` by `matrix` (Blender's frame, as bo_hunt._place_since)."""
    b.bm.faces.ensure_lookup_table()
    for v in {v for k in range(mark, len(b.bm.faces)) for v in b.bm.faces[k].verts}:
        v.co = matrix @ v.co


@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def urchin_catch(b, rng):
    """Baskets of urchins on the quay for the loads waiting (up to 5, data/production.json): slot 0 loads 1-4,
    slot 1 the fifth (boot.gd urchin_slots)."""
    code = GD.code("urchins")
    # (x, y, foot, heap's layers): heaped by the crane where they come up rinsed, the third set on the first two;
    # then along the quay westward, as the gatherers put them down (owner, 2026-11-29: not in a row, piled in one
    # place, as real work leaves them)
    spots = ((2.36, 0.45, 0.0, 4), (2.02, 0.5, 0.0, 3), (2.21, 0.47, 0.21, 4), (1.64, 0.44, 0.0, 4),
             (1.02, 0.55, 0.0, 2))
    for k, (cx, cy, z0, layers) in enumerate(spots):
        b.store = (0, code, k + 1) if k < 4 else (1, code, 1)
        mark = b.mark()
        urchin_basket(b, cx, cy, rng, "urchin basket %d" % k, "urchins %d" % k, z0=z0, layers=layers)
        if z0 > 0:  # set on two heaps of unlike height: it leans to the lower (the second basket's 3 layers)
            from mathutils import Matrix
            at = Matrix.Translation((t(cx), -t(cy), t(z0)))
            _place_since(b, mark, at @ Matrix.Rotation(-0.12, 4, "Y") @ at.inverted())
    b.store = None


def urchin_steps(b, rng):
    """Stone steps from the quay down into the water, where the gatherers wade out to the beds."""
    x0, x1, out = URCHIN_STEPS
    b.solid("steps", t(x0), t(out), t(WATER - 0.15), t(x1), t(0.0), t(0.0), block="steps")
    n = 4
    for k in range(n):  # each a slab lower and further out
        y0 = out * (k + 1) / n
        z1 = -0.1 * (k + 1) + 0.02
        b.cbox(t(x0), t(y0), t(WATER - 0.15), t(x1 - x0), t(-out / n), t(z1 - WATER + 0.15), t(0.015), "stone",
               stage=0.06, tint=rng.uniform(0.35, 0.6))
    b.prop("wading pole", t(x1 + 0.05), t(out + 0.05), t(WATER - 0.15), t(x1 + 0.15), t(out + 0.15), t(0.9))
    b.log((t(x1 + 0.1), t(out + 0.1), t(WATER - 0.15)), (t(x1 + 0.1), t(out + 0.1), t(0.85)), t(0.025), sides=6,
          stage=0.4)  # a pole marking the way to the beds
    with b.making("cloth"):
        b.lathe(t(x1 + 0.1), t(out + 0.1), t(0.78), [(t(0.04), 0), (t(0.0), t(0.08))], "cloth", sides=8, stage=0.95)


def urchin_yard(b, rng):
    """The yard: a table where the urchins are opened (their roe in bowls, a knife), a tub of seawater, a heap of
    spines swept aside."""
    b.prop("cleaning table", t(0.55), t(0.85), 0, t(1.85), t(1.4), t(0.95))
    for tx in (0.6, 1.75):
        for ty in (0.9, 1.3):
            b.box(t(tx), t(ty), 0, t(0.06), t(0.06), t(0.72), "dark_wood", stage=0.9, tint=0.4)
    b.cbox(t(0.56), t(0.87), t(0.72), t(1.28), t(0.5), t(0.06), t(0.01), "wood", stage=0.9, tint=0.55)
    if b.detail:
        for k in range(4):  # urchins opened in half, their orange roe showing
            ux, uy = 0.75 + k * 0.17, 1.0 + 0.06 * (k % 2)
            with b.making("food"):
                b.lathe(t(ux), t(uy), t(0.78), [(t(0.0), 0), (t(0.04), t(0.005)), (t(0.05), t(0.025)), (t(0.045), t(0.03)),
                                                (t(0.0), t(0.03))], "urchin", sides=12, stage=0.96, tint=0.4)
            for i in range(5):
                a = 2 * math.pi * i / 5
                with b.making("food"):
                    b.cbox(t(ux + 0.022 * math.cos(a) - 0.008), t(uy + 0.022 * math.sin(a) - 0.006), t(0.81), t(0.016),
                           t(0.012), t(0.006), t(0.002), "orange_fruit", stage=0.97)  # roe (food, as orange_fruit: its colour)
        for k, bx in enumerate((1.45, 1.62)):  # bowls of roe
            b.lathe(t(bx), t(1.22), t(0.78), [(t(0.04), 0), (t(0.07), t(0.04)), (t(0.065), t(0.045)), (t(0.0), t(0.04))],
                    "roof_tile", sides=14, stage=0.96, tint=0.5)
            with b.making("food"):
                b.lathe(t(bx), t(1.22), t(0.81), [(t(0.06), 0), (t(0.0), t(0.012))], "orange_fruit", sides=14, stage=0.97)
        b.box(t(1.25), t(1.25), t(0.785), t(0.13), t(0.02), t(0.006), "iron", stage=0.96)
        b.box(t(1.19), t(1.245), t(0.78), t(0.07), t(0.03), t(0.015), "dark_wood", stage=0.96)
    b.prop("seawater tub", t(2.05), t(0.9), 0, t(2.5), t(1.35), t(0.4))
    b.lathe(t(2.28), t(1.12), 0, [(t(0.18), 0), (t(0.21), t(0.32)), (t(0.19), t(0.32)), (t(0.17), t(0.06))], "wood",
            sides=16 if b.detail else 6, stage=0.9, tint=0.45)
    with b.making("water"):
        b.lathe(t(2.28), t(1.12), t(0.27), [(t(0.18), 0), (t(0.0), t(0.004))], "water", sides=16, stage=0.95)


def rinsing_crane(b, rng):
    """A post on the quay with an arm out over the water, a basket on its rope: group 1 of the work loop, the basket
    dipping into the sea and rising again, the urchins rinsed (the reference's unpacking)."""
    from mathutils import Matrix
    px, py, ay = URCHIN_CRANE
    b.prop("crane post", t(px - 0.06), t(py - 0.06), t(0.04), t(px + 0.06), t(py + 0.06), t(1.6))
    b.log((t(px), t(py), t(0.04)), (t(px), t(py), t(1.55)), t(0.04), sides=8, stage=0.5)
    b.log((t(px), t(py + 0.04), t(1.45)), (t(px), t(ay), t(1.45)), t(0.03), sides=8, stage=0.5)  # its arm north
    b.log((t(px), t(py), t(1.0)), (t(px), t(py - 0.35), t(1.43)), t(0.02), sides=6, stage=0.5)  # a brace
    top, low = 1.42, 0.55
    hook = low + 0.27  # where the rope meets the basket's bail
    b.loop = 2 if b.detail else None  # the rope: paid out with the basket, its whole length from the arm (owner)
    b.tube_path(_T([(px, ay, top), (px, ay, hook)]), t(0.006), "rope", sides=4, stage=0.95)
    b.loop = 1 if b.detail else None
    b.tube_path(_T([(px - 0.115, ay, low + 0.17), (px, ay, hook), (px + 0.115, ay, low + 0.17)]), t(0.005), "rope",
                sides=4, stage=0.95)  # the bail
    with b.making("reed"):
        b.lathe(t(px), t(ay), t(low), [(t(0.1), 0), (t(0.13), t(0.16)), (t(0.12), t(0.18)), (t(0.1), t(0.04))], "thatch",
                sides=14 if b.detail else 6, stage=0.95, tint=0.5)
    if b.detail:
        for i in range(4):
            a = 2 * math.pi * i / 4
            urchin(b, px + 0.05 * math.cos(a), ay + 0.05 * math.sin(a), low + 0.06, 0.07, rng)
    b.loop = None
    if not b.detail:
        return
    drop = low - (WATER - 0.5)  # down until the basket's rim is 30 cm under the water (owner, 2026-11-29: deeper)
    length = top - hook

    def pose(time):
        tt = time % URCHIN_PERIOD
        f = (lambda u: u * u * (3 - 2 * u))
        if tt < 1.3:
            d = f(tt / 1.3)
        elif tt < 2.2:  # under the water, jerked up and down to rinse
            d = 1.0 - 0.05 * math.sin(math.pi * 2 * (tt - 1.3) / 0.45) ** 2
        else:
            d = 1.0 - f(min((tt - 2.2) / 1.3, 1.0))
        down = t(drop) * d
        rope = Matrix.Translation((0, 0, t(top))) @ Matrix.Diagonal((1, 1, (length + drop * d) / length, 1)) \
            @ Matrix.Translation((0, 0, -t(top)))
        return {1: Matrix.Translation((0.0, 0.0, -down)), 2: rope}
    b.loop_anim = (URCHIN_PERIOD, pose)
    b.loop_allow = ("crane post", "quay")


def urchin_story(b, rng, name):
    """East of the hut (x 2.75-3.6, y 1.15-3.85): "shrine" Poseidon's altar as the fishery's; "shells" a heap of
    emptied shells and jars of roe in salt; "sponges" sponges drying on a line, a basket of them."""
    if name == "shrine":
        story(b, rng, "shrine")
    elif name == "shells":
        b.prop("shell heap", t(2.8), t(3.0), 0, t(3.6), t(3.8), t(0.4))
        g = random.Random("shells")
        with b.making("food"):
            b.lathe(t(3.2), t(3.4), 0, [(t(0.36), 0), (t(0.28), t(0.08)), (t(0.15), t(0.17)), (t(0.0), t(0.2))], "urchin",
                    sides=18 if b.detail else 6, stage=0.95, tint=0.85,
                    shape=lambda a: 1.0 + 0.07 * math.sin(3 * a) + 0.04 * math.sin(7 * a))  # broken shell, crushed
        for k in range(48 if b.detail else 4):  # emptied shells on it, their spines gone
            a, r = g.uniform(0, 2 * math.pi), 0.32 * math.sqrt(g.random())
            z = (0.2 - 0.2 * (r / 0.36) ** 1.3) - 0.015
            with b.making("food"):
                b.lathe(t(3.2 + r * math.cos(a)), t(3.4 + r * math.sin(a)), t(z), [(t(0.0), 0), (t(0.04), t(0.004)),
                                                                                 (t(0.05), t(0.025)), (t(0.0), t(0.035))],
                        "urchin", sides=10, stage=0.96, tint=g.uniform(0.5, 0.9))
        for k, (jx, jy) in enumerate(((3.0, 1.35), (3.35, 1.4), (3.15, 1.8))):
            D.amphora(b, jx, jy, scale=0.6, rng=rng, name="roe jar %d" % k)
    else:  # sponges
        b.prop("sponge line", t(2.8), t(2.1), 0, t(3.6), t(3.7), t(1.6))
        for py in (2.15, 3.65):
            b.log((t(3.2), t(py), 0), (t(3.2), t(py), t(1.55)), t(0.03), sides=6, stage=0.9, tint=0.5)
        b.tube_path(_T([(3.2, 2.15, 1.5), (3.2, 2.9, 1.42), (3.2, 3.65, 1.5)]), t(0.006), "rope", sides=4, stage=0.92)
        g = random.Random("sponges")
        for k in range(9):
            y = 2.3 + k * 0.16
            zc = 1.42 + 0.08 * abs((y - 2.9) / 0.75) - 0.18
            b.tube_path(_T([(3.2, y, zc + 0.17), (3.2, y, zc + 0.1)]), t(0.004), "rope", sides=3, stage=0.95)
            with b.making("sponge"):
                b.lathe(t(3.2), t(y), t(zc - 0.04), [(t(0.0), 0), (t(0.05), t(0.03)), (t(0.07), t(0.08)), (t(0.05), t(0.13)),
                                                     (t(0.0), t(0.15))], "sponge", sides=10, stage=0.96, tint=g.uniform(0.3, 0.7),
                        shape=lambda a, s_=g.random(): 1.0 + 0.2 * math.sin(3 * a + 6 * s_))
        b.prop("sponge basket", t(2.85), t(1.3), 0, t(3.25), t(1.7), t(0.35))
        with b.making("reed"):
            b.lathe(t(3.05), t(1.5), 0, [(t(0.15), 0), (t(0.18), t(0.22)), (t(0.17), t(0.24)), (t(0.15), t(0.05))], "thatch",
                    sides=14, stage=0.95, tint=0.45)
        for i in range(4):
            a = 2 * math.pi * i / 4
            with b.making("sponge"):
                b.lathe(t(3.05 + 0.07 * math.cos(a)), t(1.5 + 0.07 * math.sin(a)), t(0.2), [(t(0.0), 0), (t(0.06), t(0.03)),
                                                                                       (t(0.0), t(0.1))], "sponge", sides=10,
                        stage=0.96, tint=0.5)


URCHIN_STORIES = {"shrine": "ołtarzyk Posejdona: brązowy trójząb, ryba na misie, muszle",
                  "shells": "skorupy: kopiec wyczyszczonych skorup, amfory ikry w soli",
                  "sponges": "gąbki: gąbki suszone na sznurze, kosz gąbek"}


def build_urchin(b, rng, story_name, room):
    b.water_north = t(1.0)  # the steps and the rinsing basket over the water (check_models.py WATER_SIDE)
    shore(b, rng, jetty=False)
    urchin_steps(b, rng)
    hut(b, rng, room)
    urchin_catch(b, rng)
    urchin_yard(b, rng)
    rinsing_crane(b, rng)
    urchin_story(b, rng, story_name)
    D.potted_plant(b, 0.2, 0.9, scale=0.35, rng=rng, name="quay plant")
    D.grass(b, rng, 22)
    b.scaffold(height=t(3.2))
