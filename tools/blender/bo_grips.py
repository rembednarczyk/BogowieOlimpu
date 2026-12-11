"""Grip measurement (STYL-POSTACI ch. 6 and 9): how a person's hands hold its prop, over the loop's frames.

Geometry only, no render: for each piece of the prop (a run of faces on one loop group) and each hand, at sampled
frames of the person's loop (walk, idle, work), the hand's skin and the piece are posed by the loop's matrices and
three distances are taken against the piece's surface (a BVH tree):
  gap    the skin's nearest vertex to the surface when none is inside: the hand floats off the thing (0 when touching)
  depth  the deepest skin vertex inside the surface: the thing goes through the hand
  wrap   how far round a handle the hand closes (degrees; 360 a closed fist, about 90-120 a flat hand on it)
  fist   the grip point (Person.grip: the middle of the closed hand) to the surface, signed (inside negative): a
         handle held in the fist passes through it (fist <= 0), one held at the fingertips leaves it outside
A piece farther than REACH from both hands in every frame is not held (a quiver on the back) and is left out.
The worst frame of each number is kept, with its part (walk, idle, work) and second, so a fix can be looked at
in the people viewer at that moment. bo_person.build calls measure(); tools/blender/grips.py prints the table.
"""

import math

import bmesh
from mathutils import Vector
from mathutils.bvhtree import BVHTree

import bo_asset as A

REACH = 0.12  # m: a piece no hand comes this near (the median over the loop) is not held
WRAP_NEAR = 0.012  # m: skin this near a handle's surface holds it
WRAP_ALONG = 0.05  # m: along the handle either side of the grip
DEEP = 0.1  # m: no hand goes deeper into a thing (a point farther under a face is on its other side)
STEP = {"walk": 2, "idle": 4, "work": 2}  # sample every k-th frame of each part of the loop


def _frames(b):
    """The sampled loop frames: (part, frame in the loop, second within its part)."""
    n = b.walk_frames
    out = [("walk", f, f / 24.0) for f in range(0, n, STEP["walk"])]
    m = b.idle_frames
    out += [("idle", n + 1 + k, k * b.idle / max(m, 1)) for k in range(0, m, STEP["idle"])]
    r = getattr(b, "work_frames", 0)
    if r:
        w0 = n + m + 2
        out += [("work", w0 + k, k * b.work / r) for k in range(0, r, STEP["work"])]
    return out


def _signed(tree, q):
    """The distance from q to the surface, negative inside. Inside only where q lies under a face (the way out
    along the face's normal, not past a rim: an open tube's end is not its inside) and nearer than DEEP."""
    loc, nrm, _, dist = tree.find_nearest(q)
    if loc is None:
        return 1e9
    d = q - loc
    if dist > 1e-9 and d.dot(nrm) < 0.0 and -d.normalized().dot(nrm) > 0.7 and dist < DEEP * A.M:
        return -dist
    return dist


def _axis(faces, index):
    """A handle's axis at a face: the face's longest edge, when it is at least 3 times its shortest (the side of a
    thin tube between two rings); None for a face that is not so long and thin."""
    vs = faces[index]
    edges = [vs[(i + 1) % len(vs)] - vs[i] for i in range(len(vs))]
    edges = [e for e in edges if e.length > 1e-9]
    if len(edges) < 3:
        return None
    longest = max(edges, key=lambda e: e.length)
    if longest.length < 3.0 * min(e.length for e in edges):
        return None
    return longest.normalized()


def _wrap(tree, faces, hand, c):
    """How far round a handle the hand closes, in degrees: the handle's axis near the grip, the skin within
    WRAP_NEAR of its surface and WRAP_ALONG along it, the widest arc of directions round the axis it covers (360 a
    closed fist, about 90-120 a flat hand laid on it). None when the piece is not a handle there."""
    loc, nrm, index, _ = tree.find_nearest(c)
    if loc is None:
        return None
    axis = _axis(faces, index)
    if axis is None:
        return None
    # the axis through the handle: in from its surface against the normal, as far as the opposite side
    hit = tree.ray_cast(loc - nrm * 1e-5 * A.M, -nrm)
    centre = (loc + hit[0]) / 2 if hit[0] is not None else loc
    u = axis.orthogonal().normalized()
    w = axis.cross(u)
    angles = []
    for h in hand:
        d = h - centre
        along = d.dot(axis)
        if abs(along) > WRAP_ALONG * A.M:
            continue
        hit = tree.find_nearest(h)
        if hit[0] is None or hit[3] > WRAP_NEAR * A.M:
            continue
        r = d - axis * along
        angles.append(math.degrees(math.atan2(r.dot(w), r.dot(u))) % 360.0)
    if not angles:
        return 0.0
    angles.sort()
    gaps = [b - a for a, b in zip(angles, angles[1:])] + [angles[0] + 360.0 - angles[-1]]
    return 360.0 - max(gaps)


def measure(pp, hands, pieces):
    """hands: {side: [rest bm points]}; pieces: [(group, [rest bm points], [polygons])]. Returns one dict per held
    piece: the hand holding it (the nearer over the loop), gap, depth, fist (m) and their worst frames."""
    b = pp.b
    total, pose = b.loop_anim
    grip = {s: pp.bm(pp.grip(s)) for s in hands}
    hand_g = {s: pp.fig.group("hand_" + s) for s in hands}
    mats = [(part, sec, pose(f / 24.0)) for part, f, sec in _frames(b)]
    out = []
    for k, (g, pts, polys) in enumerate(pieces):
        tree, faces = tree_of(pts, polys)  # the piece at rest: the hand is taken into its frame each frame
        best = None
        for side, hv in hands.items():
            gh = hand_g[side]
            rec = {"piece": k, "side": side, "gap": (0.0, None), "depth": (0.0, None), "fist": (-1e9, None),
                   "wrap": (None, None)}
            gaps = []
            for part, sec, M in mats:
                rel = M[g].inverted() @ M[gh]  # the hand in the piece's rest frame
                at = (part, round(sec, 2))
                ds = [_signed(tree, rel @ v) for v in hv]
                gap = max(min(ds), 0.0) / A.M
                depth = max(-min(ds), 0.0) / A.M
                fist = _signed(tree, rel @ grip[side]) / A.M
                gaps.append(gap)
                if gap > rec["gap"][0]:
                    rec["gap"] = (gap, at)
                if depth > rec["depth"][0]:
                    rec["depth"] = (depth, at)
                if fist > rec["fist"][0]:
                    rec["fist"] = (fist, at)
                if part == "walk" or rec["wrap"][1] is None or rec["wrap"][1][0] != "walk":  # the least closed
                    wr = _wrap(tree, faces, [rel @ v for v in hv], rel @ grip[side])
                    if wr is not None and (rec["wrap"][0] is None or wr < rec["wrap"][0]):
                        rec["wrap"] = (wr, at)
            gaps.sort()
            rec["near"] = gaps[len(gaps) // 2]  # the median: the hand that holds it, most of the loop
            if best is None or rec["near"] < best["near"]:
                best = rec
        if best is not None and best["near"] <= REACH:
            out.append(best)
    return out


def tree_of(pts, polys):
    """The piece's surface with its normals made outward (the builder's tubes and lathes wind either way)."""
    bm = bmesh.new()
    vs = [bm.verts.new(p) for p in pts]
    for poly in polys:
        try:
            bm.faces.new([vs[i] for i in poly])
        except ValueError:  # a face twice
            pass
    bmesh.ops.recalc_face_normals(bm, faces=bm.faces[:])
    tree = BVHTree.FromBMesh(bm)
    faces = [[v.co.copy() for v in f.verts] for f in bm.faces]
    bm.free()
    return tree, faces


def line(name, prop, rec):
    def f(key):
        v, at = rec[key]
        return "%s %5.1f mm%s" % (key, v * 1000.0, " (%s %.2f s)" % at if at else "")
    wr, at = rec["wrap"]
    wrap = "wrap %3.0f deg (%s %.2f s)" % (wr, *at) if wr is not None else "wrap   - (not a handle)"
    return "GRIP %-28s %-18s %s piece %d  %s  %s  %s  %s" % (name, prop, rec["side"], rec["piece"], f("gap"),
                                                            f("depth"), f("fist"), wrap)
