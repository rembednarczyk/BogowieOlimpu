"""People walking the streets (owner, 2026-12-10: "nosiwoda", the first walker with a body; docs/ASSETY.md
"Animacje postaci", docs/STYL-POSTACI.md, R-025). The body is the Quaternius Universal Base Characters male (S-016, CC0),
read from the owner's pack outside the repository (BO_QUATERNIUS), decimated, skinned to two bones a vertex; the
clothes, the hair, the sandals and what a walker carries are ours. The motion is Mixamo's (S-015, R-017): a clip
read from the owner's files outside the repository (BO_MIXAMO, a folder of the packs unpacked), sampled per bone,
retargeted to the UBC skeleton and baked into the work loop (bo_loop.py, the same "BORU" file as the buildings'
loops: one 3 x 4 matrix per bone a frame; building.gdshader blends a vertex's two bones). Only the baked loop and
the built model enter the repository; the raw packs never do.

The clip walks forward (root motion); the bake takes the drift out (a straight line through the hips over the
cycle) and keeps the bob and the sway, so the figure walks on the spot and the game moves it: boot.gd sets the
loop's second from the distance walked (STRIDE tiles a cycle), so the feet do not slide.

Units: the clip and the body in metres, facing -Y, their left +X; the model faces +x (east, as the boats: boot.gd
boat_heading), its middle at the plot's middle, the soles on the ground.
"""
import math
import os
import pathlib

import bpy
from mathutils import Matrix, Quaternion, Vector

import bo_asset as A
import bo_sculpt as S

PREFIX = "mixamorig:"
CLIP_FPS = 30.0


def mixamo_dir():
    d = os.environ.get("BO_MIXAMO")
    if not d or not pathlib.Path(d).is_dir():
        raise RuntimeError("BO_MIXAMO: the folder of the owner's Mixamo packs, unpacked (S-015); the raw clips stay "
                           "outside the repository (R-017)")
    return pathlib.Path(d)


def _q_between(a, b):
    return a.normalized().rotation_difference(b.normalized())


class Clip:
    """One Mixamo clip: the rest pose (bone -> head, tail in metres) and, per frame, each bone's deformation
    (posed world @ rest world inverted) with the walk's drift taken out. `hold` = {bone: direction}: the bone
    points that way in the frame of `hold_frame` (a bone up the chain: the arm stays where it holds a jar while
    the chest turns), the clip's own motion of those bones replaced."""

    def __init__(self, path, bones, hold=None, hold_frame="Spine2"):
        before = set(bpy.data.objects)
        bpy.ops.import_scene.fbx(filepath=str(path))
        new = [o for o in bpy.data.objects if o not in before]
        arm = next(o for o in new if o.type == "ARMATURE")
        act = arm.animation_data.action
        first, last = int(act.frame_range[0]), int(act.frame_range[1])
        self.frames = last - first  # the last frame is the first again (checked 2026-12-10: 0 degrees apart)
        mw = arm.matrix_world.copy()
        self.rest = {}
        rest_w = {}
        for n in bones:
            bone = arm.data.bones[PREFIX + n]
            self.rest[n] = (mw @ bone.head_local, mw @ bone.tail_local)
            rest_w[n] = mw @ bone.matrix_local
        hold = hold or {}
        scene = bpy.context.scene
        hips = []
        posed = []
        for f in range(first, last + 1):
            scene.frame_set(f)
            for n, d in hold.items():  # in chain order: the parent first
                pb = arm.pose.bones[PREFIX + n]
                frame_rot = (mw @ arm.pose.bones[PREFIX + hold_frame].matrix).to_quaternion() @ \
                    (mw @ arm.data.bones[PREFIX + hold_frame].matrix_local).to_quaternion().inverted()
                want = frame_rot @ Vector(d)
                head = mw @ pb.head
                now = (mw @ pb.tail) - head
                r = _q_between(now, want).to_matrix().to_4x4()
                world = mw @ pb.matrix
                world = Matrix.Translation(head) @ r @ Matrix.Translation(-head) @ world
                pb.matrix = mw.inverted() @ world
                bpy.context.view_layer.update()
            posed.append({n: mw @ arm.pose.bones[PREFIX + n].matrix for n in bones})
            hips.append((mw @ arm.pose.bones[PREFIX + "Hips"].head).copy())
        # The drift: a straight line from the first frame's hips to the last's (the same pose a cycle on).
        drift = hips[-1] - hips[0]
        drift.z = 0.0
        self.stride = drift.length  # metres a cycle
        self.deform = []
        for k, pose in enumerate(posed[:-1]):
            back = Matrix.Translation(-drift * (k / self.frames))
            self.deform.append({n: back @ pose[n] @ rest_w[n].inverted() for n in bones})
        for o in new:
            bpy.data.objects.remove(o, do_unlink=True)
        for a in list(bpy.data.actions):
            bpy.data.actions.remove(a)
        for a in list(bpy.data.armatures):
            bpy.data.armatures.remove(a)

    @property
    def seconds(self):
        return self.frames / CLIP_FPS

    def at(self, time, bone):
        f = (time * CLIP_FPS) % self.frames
        f0 = int(math.floor(f))
        w = f - f0
        a, b = self.deform[f0][bone], self.deform[(f0 + 1) % self.frames][bone]
        la, ra, sa = a.decompose()
        lb, rb, sb = b.decompose()
        return Matrix.LocRotScale(la.lerp(lb, w), ra.slerp(rb, w), sa.lerp(sb, w))


class Figure:
    """A body on a clip's skeleton, in the builder: `place(p)` takes a clip point (metres) to the model's (tiles,
    y south, the plot's corner the origin); each bone's pieces are one loop group."""

    def __init__(self, b, clip, height, middle):
        self.b = b
        self.clip = clip
        top = max(t.z for _, t in clip.rest.values())
        self.s = height / top
        self.middle = middle
        self.groups = {}

    def place(self, p):  # facing -Y -> facing +x: (x, y) -> (-y, x); metres to tiles; y south
        s = self.s * A.M
        return (self.middle[0] - p[1] * s, self.middle[1] - p[0] * s, p[2] * s)

    def to_bm(self):  # the same as a 4 x 4 into the builder's mesh space (y north): for the loop's matrices
        s = self.s * A.M
        return Matrix.Translation((self.middle[0], -self.middle[1], 0.0)) @ Matrix.Scale(s, 4) @ \
            Matrix.Rotation(math.pi / 2, 4, "Z")

    def group(self, bone):
        if bone not in self.groups:
            self.groups[bone] = len(self.groups) + 1
        return self.groups[bone]

    def on(self, bone):
        """`with fig.on(bone):` the pieces built inside move with the bone."""
        import contextlib
        fig = self

        @contextlib.contextmanager
        def ctx():
            fig.b.loop = fig.group(bone)
            try:
                yield
            finally:
                fig.b.loop = None
        return ctx()

    def ellipsoid(self, c, axis, r_side, r_along, r_front, part, rings=10, segs=12, tint=0.5):
        """An ellipsoid round c (metres, the clip's rest pose): poles along `axis`, `r_front` towards the figure's
        front (-Y), `r_side` across."""
        v = Vector(axis).normalized()
        w = Vector((0.0, -1.0, 0.0))
        w = (w - v * w.dot(v)).normalized() if abs(v.dot(w)) < 0.99 else Vector((0.0, 0.0, 1.0))
        u = v.cross(w).normalized()

        def r(x, y, z):
            return 1.0 / math.sqrt((x / r_side) ** 2 + (y / r_along) ** 2 + (z / r_front) ** 2)
        return S.blob(self.b, tuple(c), tuple(u), tuple(v), tuple(w), r, part, rings=rings, segs=segs, tint=tint,
                      at=self.place)

    def limb(self, a, c, r0, r1, part, segs=10, flat=1.0, tint=0.5):
        """A tapering limb from a to c (metres): an ellipsoid stretched along the segment, r0 at a and r1 at c."""
        a, c = Vector(a), Vector(c)
        mid = (a + c) / 2
        half = (c - a).length / 2
        v = (c - a).normalized()
        w = Vector((0.0, -1.0, 0.0))
        w = (w - v * w.dot(v)).normalized() if abs(v.dot(w)) < 0.99 else Vector((0.0, 0.0, 1.0))
        u = v.cross(w).normalized()

        def r(x, y, z):
            rad = r0 + (r1 - r0) * (0.5 + 0.5 * y)  # y: -1 at a, 1 at c
            return 1.0 / math.sqrt((x / rad) ** 2 + (z / (rad * flat)) ** 2 + (y / (half + rad * 0.6)) ** 2)
        return S.blob(self.b, tuple(mid), tuple(u), tuple(v), tuple(w), r, part, rings=10, segs=segs, tint=tint,
                      at=self.place)

    def loop_anim(self):
        """The builder's work loop: each bone's deformation in the mesh space."""
        W = self.to_bm()
        Wi = W.inverted()
        clip = self.clip
        groups = dict(self.groups)

        def pose(time):
            return {g: W @ clip.at(time, bone) @ Wi for bone, g in groups.items()}
        return clip.seconds, pose


# The water bearer (walker `water_bearer`, from the fountain, Z:26, Z:91): a young man in a short belted chiton
# with a water jar (hydria) on his head on a ring of cloth, his left hand up steadying it, his right arm swinging.
# Wzorzec (wiedza ogólna, domena publiczna): hydrie z attyckich warsztatów VI w. p.n.e. ze scenami przy studni
# miejskiej, noszenie dzbana na głowie na zwiniętej szmatce. The walk: Mixamo "walking" (Action Adventure Pack).
WATER_BEARER_CLIP = "mx_action/walking.fbx"
WALK_BONES = ("Hips", "Spine", "Spine1", "Spine2", "Neck", "Head", "LeftArm", "LeftForeArm", "LeftHand",
              "RightArm", "RightForeArm", "RightHand", "LeftUpLeg", "LeftLeg", "LeftFoot", "LeftToeBase",
              "RightUpLeg", "RightLeg", "RightFoot", "RightToeBase")
HEIGHT = 1.75  # m, top of the head
MIDDLE = (1.0, 1.0)  # tiles: the middle of the 2 x 2 plot (the fountain's), where the walker's point is
JAR_HOLD = {"LeftArm": (0.55, 0.0, 0.62), "LeftForeArm": (-0.42, 0.0, 0.9), "LeftHand": (-0.1, 0.0, 1.0)}


def _figure(b, hold, clip=WATER_BEARER_CLIP):
    clip = Clip(mixamo_dir() / clip, WALK_BONES, hold=hold, hold_frame="Head")
    return Figure(b, clip, HEIGHT, MIDDLE)


@A.makes("cloth")
def hydria(fig, z):
    """A water jar standing on the head (on the Head bone): a ring of cloth, then the jar, its foot on the ring."""
    d = fig.b.detail
    s = fig.s * A.M
    c = fig.place((0.0, 0.03, 0.0))
    with fig.on("Head"):
        fig.b.lathe(c[0], c[1], z * s, [(0.03 * s, 0.0), (0.065 * s, 0.006 * s), (0.07 * s, 0.018 * s),
                                        (0.04 * s, 0.024 * s)], "linen", sides=12 if d else 6)  # the ring
        base = (z + 0.02) * s
        prof = [(0.055, 0.0), (0.06, 0.02), (0.045, 0.04), (0.11, 0.1), (0.155, 0.19), (0.14, 0.27),
                (0.08, 0.31), (0.045, 0.34), (0.05, 0.38), (0.07, 0.395), (0.06, 0.4)]
        fig.b.lathe(c[0], c[1], base, [(r * s, h * s) for r, h in prof], "orange_clay", sides=20 if d else 8,
                    smooth=3 if d else 0)
        if d:  # the two side handles (lifting) and the back one (pouring)
            for k in (-1, 1):
                pts = [(c[0], c[1] + k * 0.13 * s, base + 0.17 * s), (c[0], c[1] + k * 0.19 * s, base + 0.2 * s),
                       (c[0], c[1] + k * 0.15 * s, base + 0.245 * s)]
                fig.b.tube_path(pts, 0.011 * s, "orange_clay", sides=6)
            pts = [(c[0] - 0.14 * s, c[1], base + 0.25 * s), (c[0] - 0.13 * s, c[1], base + 0.34 * s),
                   (c[0] - 0.05 * s, c[1], base + 0.38 * s)]
            fig.b.tube_path(pts, 0.012 * s, "orange_clay", sides=6)


# The body (owner, 2026-12-10: "zrób szybką próbę", then "przejść na Quaternius"): the Quaternius Universal Base
# Characters male body (S-016, CC0), read from BO_QUATERNIUS (the pack unpacked, outside the repository), decimated.
# Each vertex follows its two bones of most weight (linear blend; the pack's weights, the fingers merged into the
# hand, the clavicle into the chest), so the body bends at the joints without cracks. The Mixamo walk moves the
# bones by a rotation retarget: each UBC bone turns as its Mixamo bone does (world rotation from the rest pose),
# after a fixed turn C taking the UBC bone's rest direction to the Mixamo one; the joints follow by forward
# kinematics down the UBC skeleton, the hips by the Mixamo hips' motion scaled by the hip heights.
UBC_FILE = "Base Characters/Godot - UE/Superhero_Male_FullBody.gltf"
UBC_MAP = {"pelvis": "Hips", "spine_01": "Spine", "spine_02": "Spine1", "spine_03": "Spine2", "neck_01": "Neck",
           "Head": "Head"}
for _s, _S in (("l", "Left"), ("r", "Right")):
    UBC_MAP.update({"upperarm_" + _s: _S + "Arm", "lowerarm_" + _s: _S + "ForeArm", "hand_" + _s: _S + "Hand",
                    "thigh_" + _s: _S + "UpLeg", "calf_" + _s: _S + "Leg", "foot_" + _s: _S + "Foot",
                    "ball_" + _s: _S + "ToeBase"})
UBC_PARENT = {"spine_01": "pelvis", "spine_02": "spine_01", "spine_03": "spine_02", "neck_01": "spine_03",
              "Head": "neck_01"}
for _s in ("l", "r"):
    UBC_PARENT.update({"upperarm_" + _s: "spine_03", "lowerarm_" + _s: "upperarm_" + _s,
                       "hand_" + _s: "lowerarm_" + _s, "thigh_" + _s: "pelvis", "calf_" + _s: "thigh_" + _s,
                       "foot_" + _s: "calf_" + _s, "ball_" + _s: "foot_" + _s})
UBC_ORDER = ("pelvis", "spine_01", "spine_02", "spine_03", "neck_01", "Head", "upperarm_l", "lowerarm_l", "hand_l",
             "upperarm_r", "lowerarm_r", "hand_r", "thigh_l", "calf_l", "foot_l", "ball_l", "thigh_r", "calf_r",
             "foot_r", "ball_r")
UBC_TORSO = ("pelvis", "spine_01", "spine_02", "spine_03")  # under the chiton's bodice
UBC_TOP = 1.81  # m, the top of the head (measured 2026-12-10, the helper Icosphere left out)
SKIN_MIN = 0.02  # a second bone with less of the two weights than this is left out (building.gdshader reads
# the second bone and its weight from UV2.y as bone + weight, the weight at most 0.5)


def quaternius_dir():
    d = os.environ.get("BO_QUATERNIUS")
    if not d or not pathlib.Path(d).is_dir():
        raise RuntimeError("BO_QUATERNIUS: the Universal Base Characters pack unpacked (S-016); it stays outside the "
                           "repository")
    return pathlib.Path(d)


def _ubc_bone(name):
    """A UBC bone's rigid piece: the fingers go with the hand, the clavicle with the chest, the leaves with theirs."""
    for f in ("thumb", "index", "middle", "ring", "pinky"):
        if name.startswith(f):
            return "hand_" + name[-1]
    if name.startswith("clavicle"):
        return "spine_03"
    if name.startswith("ball"):
        return "ball_" + name[-1]
    return name if name in UBC_MAP else "pelvis"


def _ubc_load(ratio):
    """The UBC male body: rest joints (bone heads and tails, metres) and the decimated mesh's triangles, each with
    its bone; the pack's objects removed again."""
    before = set(bpy.data.objects)
    meshes, mats, imgs = set(bpy.data.meshes), set(bpy.data.materials), set(bpy.data.images)
    bpy.ops.import_scene.gltf(filepath=str(quaternius_dir() / UBC_FILE))
    new = [o for o in bpy.data.objects if o not in before]
    arm = next(o for o in new if o.type == "ARMATURE")
    joints = {n: (arm.matrix_world @ arm.data.bones[n].head_local, arm.matrix_world @ arm.data.bones[n].tail_local)
              for n in UBC_MAP}
    body = next(o for o in new if o.type == "MESH" and o.name.startswith("SuperHero"))
    for m in list(body.modifiers):
        body.modifiers.remove(m)
    dec = body.modifiers.new("dec", "DECIMATE")
    dec.ratio = ratio
    dg = bpy.context.evaluated_depsgraph_get()
    ev = body.evaluated_get(dg)
    me = ev.to_mesh()
    names = {g.index: g.name for g in body.vertex_groups}
    mw = body.matrix_world
    verts = [mw @ v.co for v in me.vertices]
    lift = Vector((0.0, 0.0, 0.01))  # the soles 9.5 mm under the ground in the pack (measured 2026-12-10)
    verts = [v + lift for v in verts]
    joints = {n: (h + lift, t + lift) for n, (h, t) in joints.items()}
    weights = [{names[g.group]: g.weight for g in v.groups} for v in me.vertices]
    normals = [(mw.to_3x3() @ v.normal).normalized() for v in me.vertices]
    skin = []
    for wv in weights:
        acc = {}
        for n, w in wv.items():
            bone = _ubc_bone(n)
            acc[bone] = acc.get(bone, 0.0) + w
        top = sorted(acc.items(), key=lambda kv: (-kv[1], kv[0]))[:2] or [("pelvis", 1.0)]
        w2 = top[1][1] / (top[0][1] + top[1][1]) if len(top) > 1 and top[0][1] + top[1][1] > 0 else 0.0
        skin.append((top[0][0], top[1][0], w2) if w2 >= SKIN_MIN else (top[0][0], None, 0.0))
    tris = []
    for p in me.polygons:
        acc = {}
        for i in p.vertices:
            for n, w in weights[i].items():
                bone = _ubc_bone(n)
                acc[bone] = acc.get(bone, 0.0) + w
        tris.append((tuple(p.vertices), max(acc, key=acc.get)))
    ev.to_mesh_clear()
    for o in new:
        bpy.data.objects.remove(o, do_unlink=True)
    for coll, old in ((bpy.data.meshes, meshes), (bpy.data.materials, mats), (bpy.data.images, imgs)):
        for x in [x for x in coll if x not in old]:
            coll.remove(x)
    for a in list(bpy.data.armatures):
        bpy.data.armatures.remove(a)
    return joints, verts, normals, tris, skin


def _bones_of(fig, b1, b2, w2):
    """A corner's UV2 for a skinned vertex: its first group, and its second group + that one's weight (0.5 at
    most: the first bone is the heavier)."""
    if b2 is None or w2 < SKIN_MIN:
        return (float(fig.group(b1)), 0.0)
    return (float(fig.group(b1)), fig.group(b2) + min(w2, 0.5))


def _skin_faces(fig, faces, bones_at):
    """Sets each corner of `faces` to its vertex's bones: bones_at(vertex) -> (b1, b2, w2)."""
    piv = fig.b.pivot
    for f in faces:
        for loop in f.loops:
            loop[piv].uv = _bones_of(fig, *bones_at(loop.vert))


def _metres(fig, co):
    """A builder vertex (tiles, y north) back to the body's metres (facing -Y): Figure.place inverted."""
    s = fig.s * A.M
    return Vector(((fig.middle[1] + co.y) / s, (fig.middle[0] - co.x) / s, co.z / s))


@A.makes("person")
def ubc_body(fig, verts, tris, skin):
    """The whole UBC body, skinned to two bones a vertex: skin, the hair painted on the head. Nothing cut away:
    the clothes go over it (owner, 2026-12-11: first the whole figure, then its clothes, so the model has no gaps)."""
    b = fig.b
    made = {}
    for bone in UBC_ORDER:
        fig.group(bone)

    def v(i):
        if i not in made:
            q = fig.place(verts[i])
            made[i] = b.bm.verts.new((q[0], -q[1], q[2]))
            made[made[i]] = i
        return made[i]

    faces = []
    for idx, owner in tris:
        c = sum((verts[i] for i in idx), Vector()) / len(idx)
        part = "hair" if owner == "Head" and c.z > 1.6875 - 0.575 * c.y else "skin"  # the hairline: low behind
        try:
            f = b.bm.faces.new([v(i) for i in idx])
        except ValueError:  # a face the decimation left twice
            continue
        with fig.on(owner):
            b._tag([f], part, A.WALLS, False, False, A.STILL, (0, 0))
        faces.append(f)
        b.smooth.add(f)
    _skin_faces(fig, faces, lambda vert: skin[made[vert]])


CHITON_GAP = 0.012  # m, the chiton's bodice off the skin


@A.makes("cloth", "hide")
def chiton(fig, joints, verts, normals, tris, skin):
    """The clothes over the body: the chiton's bodice a shell of the chest and the back (the torso's faces above
    the belt, CHITON_GAP out along the skin's normals, on the same bones), a belt on the hips, and the skirt, a tube open at
    the hem, its vertices on the hips and, the lower and the further out, on the thigh of their side, so it
    swings with the legs."""
    b = fig.b
    d = b.detail
    made = {}

    def v(i):
        if i not in made:
            q = fig.place(verts[i] + normals[i] * CHITON_GAP)
            made[i] = b.bm.verts.new((q[0], -q[1], q[2]))
            made[made[i]] = i
        return made[i]

    faces = []
    for idx, owner in tris:
        c = sum((verts[i] for i in idx), Vector()) / len(idx)
        if owner not in UBC_TORSO or c.z < 1.05:  # its lower edge inside the belt (1.02-1.09 m)
            continue
        try:
            f = b.bm.faces.new([v(i) for i in idx])
        except ValueError:
            continue
        with fig.on(owner):
            b._tag([f], "linen", A.WALLS, False, False, A.STILL, (0, 0))
        faces.append(f)
        b.smooth.add(f)
    _skin_faces(fig, faces, lambda vert: skin[made[vert]])
    s = fig.s * A.M
    # The waist is an oval (1.05 m: 0.156 m to the side, 0.119 m front and back about y 0.018, measured
    # 2026-12-11), so the belt and the skirt's top are ovals too; the belt 1.7 cm over the bodice, which turns
    # with the chest under it.
    cx, cy = 0.0, 0.018
    with fig.on("pelvis"):  # the belt goes with the skirt's top under it (on spine_01 the two crossed)
        c = fig.place((cx, cy, 0.0))
        bx, by = 1.0, 0.148 / 0.186  # the belt's radius across the body, and front to back, as a share of it

        def oval(a):  # the builder's angle: cos along the walk (the body's front-back), sin across
            return 1.0 / math.sqrt((math.cos(a) / by) ** 2 + (math.sin(a) / bx) ** 2)
        b.lathe(c[0], c[1], 0.0, [(0.172 * s, 1.02 * s), (0.186 * s, 1.03 * s), (0.186 * s, 1.08 * s),
                                  (0.172 * s, 1.09 * s)], "hide", sides=20 if d else 10, shape=oval)  # the belt
    # the skirt: from under the belt to above the knees, open at the hem, two-sided (the inside seen from below);
    # each ring (across, front to back, height): the top an oval under the belt, the lower ones round
    prof = [(0.27, 0.27, 0.58), (0.26, 0.26, 0.66), (0.235, 0.235, 0.8), (0.205, 0.19, 0.95), (0.165, 0.128, 1.05)]
    sides = 20 if d else 10
    rings = [[Vector((cx + rx * math.cos(2 * math.pi * k / sides), cy + ry * math.sin(2 * math.pi * k / sides), z))
              for k in range(sides)] for rx, ry, z in prof]
    hip = joints["thigh_l"][0].z
    knee = joints["calf_l"][0].z

    def bones_at(vert):
        p = _metres(fig, vert.co)
        side = "l" if p.x > 0 else "r"
        down = min(max((hip + 0.05 - p.z) / (hip + 0.05 - knee), 0.0), 1.0)
        w = min(0.9, down ** 0.7 * (0.45 + 0.45 * min(abs(p.x) / 0.1, 1.0)))
        return ("thigh_" + side, "pelvis", 1.0 - w) if w > 0.5 else ("pelvis", "thigh_" + side, w)

    def ring_verts(inset):
        out = []
        for ring in rings:
            out.append([])
            for p in ring:
                rad = Vector((p.x - cx, p.y - cy, 0.0)).normalized() * inset
                q = fig.place(p - rad)
                out[-1].append(b.bm.verts.new((q[0], -q[1], q[2])))
        return out
    outer, inner = ring_verts(0.0), ring_verts(0.003)  # the inside 3 mm in: the cloth's own back
    faces = []
    for k in range(sides):
        k1 = (k + 1) % sides
        for r0, r1 in zip(outer, outer[1:]):
            faces.append(b.bm.faces.new((r0[k], r0[k1], r1[k1], r1[k])))
        for r0, r1 in zip(inner, inner[1:]):
            faces.append(b.bm.faces.new((r1[k], r1[k1], r0[k1], r0[k])))
        faces.append(b.bm.faces.new((inner[0][k], inner[0][k1], outer[0][k1], outer[0][k])))  # the hem's edge
    with fig.on("pelvis"):
        b._tag(faces, "linen", A.WALLS, False, False, A.STILL, (0, 0))
    b.smooth.update(faces)
    _skin_faces(fig, faces, bones_at)


@A.makes("hide")
def sandals(fig, joints):
    for side in ("l", "r"):
        x = joints["foot_" + side][0].x
        with fig.on("foot_" + side):
            fig.ellipsoid((x, 0.03, 0.007), (0, -1, 0), 0.05, 0.1, 0.006, "hide", rings=4, segs=8)
        with fig.on("ball_" + side):
            fig.ellipsoid((x, -0.14, 0.007), (0, -1, 0), 0.05, 0.08, 0.006, "hide", rings=4, segs=8)


def _ubc_pose(fig, joints):
    """The loop: per UBC bone, T(joint now) @ R(Mixamo bone) @ C @ T(-joint at rest), in the builder's space."""
    clip = fig.clip
    W = fig.to_bm()
    Wi = W.inverted()
    C = {}
    for n, m in UBC_MAP.items():
        if n in ("pelvis", "Head"):
            C[n] = Quaternion()
        else:
            h, t = joints[n]
            mh, mt = clip.rest[m]
            C[n] = _q_between(t - h, mt - mh)
    mix_hips = clip.rest["Hips"][0]
    k = joints["pelvis"][0].z / mix_hips.z
    groups = dict(fig.groups)

    def pose(time):
        Q = {n: clip.at(time, m).to_quaternion() @ C[n] for n, m in UBC_MAP.items()}
        J = {"pelvis": joints["pelvis"][0] + (clip.at(time, "Hips") @ mix_hips - mix_hips) * k}
        for n in UBC_ORDER[1:]:
            p = UBC_PARENT[n]
            J[n] = J[p] + Q[p] @ (joints[n][0] - joints[p][0])
        out = {}
        for n, g in groups.items():
            M = Matrix.Translation(J[n]) @ Q[n].to_matrix().to_4x4() @ Matrix.Translation(-joints[n][0])
            out[g] = W @ M @ Wi
        return out
    return clip.seconds, pose, k


def water_bearer(b, rng):
    fig = _figure(b, JAR_HOLD)
    fig.s = HEIGHT / UBC_TOP
    joints, verts, normals, tris, skin = _ubc_load(0.25 if b.detail else 0.08)
    ubc_body(fig, verts, tris, skin)  # first the whole body, then its clothes over it
    chiton(fig, joints, verts, normals, tris, skin)
    sandals(fig, joints)
    hydria(fig, UBC_TOP + 0.003)
    s = fig.s * A.M
    b.prop("water_bearer", MIDDLE[0] - 0.4, MIDDLE[1] - 0.4, 0.0, MIDDLE[0] + 0.4, MIDDLE[1] + 0.4, 2.3 * s)
    seconds, pose, k = _ubc_pose(fig, joints)
    b.loop_anim = (seconds, pose)
    b.loop_allow = ("water_bearer",)
    b.animation = ("Mixamo, Action Adventure Pack, walking (S-015): przeniesiona na szkielet Quaternius UBC "
                   "(S-016), wypieczona do pętli; ciało Quaternius UBC (S-016, CC0); surowe pliki poza repo (R-017)")
    b.stride = fig.clip.stride * k * fig.s * A.M
    print("WALKER", b.name, "cycle %.3f s, stride %.3f tiles" % (seconds, b.stride))


# The grower (walker `grower`, from the growers' lodge to the olive trees and back, off the roads, Z:26, Z:42): a
# man in a short belted chiton and a wide straw hat, a round reed basket of olives in his right hand at his side.
# Wzorzec (wiedza ogólna, domena publiczna): zbiór oliwek na wazach attyckich VI w. p.n.e. (kosze, kapelusze od
# słońca); kosz taki sam jak w chacie ogrodników (bo_growers.basket). The walk: Mixamo "holding walk" (Farm Pack),
# the arms low at the sides, as with a load in each hand.
GROWER_CLIP = "mx_farm/holding walk.fbx"
GRIP_R = Vector((-0.80, 0.045, 1.43))  # m, the rest pose: the right hand's middle, where the handle is held


@A.makes("straw")
def straw_hat(fig):
    """A wide hat of plaited straw on the head (on the Head bone): a flat brim 0.22 m round, a low round crown."""
    d = fig.b.detail
    s = fig.s * A.M
    c = fig.place((0.0, 0.007, 0.0))
    prof = [(0.112, 0.0), (0.215, 0.0), (0.222, 0.007), (0.205, 0.015), (0.12, 0.022), (0.113, 0.07),
            (0.088, 0.113), (0.0, 0.128)]
    with fig.on("Head"):
        fig.b.lathe(c[0], c[1], 1.722 * s, [(r * s, h * s) for r, h in prof], "straw", sides=24 if d else 8)


def _mean_matrix(pose, seconds, group, n=24):
    """A group's matrix averaged over the cycle: the mean place, the mean turn."""
    ms = [pose(seconds * k / n)[group] for k in range(n)]
    loc = sum((m.to_translation() for m in ms), Vector()) / n
    q0 = ms[0].to_quaternion()
    acc = Vector((0.0, 0.0, 0.0, 0.0))
    for m in ms:
        q = m.to_quaternion()
        if q.dot(q0) < 0:
            q.negate()
        acc += Vector(q)
    q = Quaternion(acc.normalized())
    return Matrix.Translation(loc) @ q.to_matrix().to_4x4()


@A.makes("food", "reed")
def olive_basket(fig, pose, seconds):
    """A round reed basket of olives hanging from the right hand by its arched handle (on hand_r). Built hanging
    straight down where the hand is on average over the walk, then taken back to the rest pose by that average
    matrix, so it hangs and swings with the hand."""
    import bo_growers as G
    b = fig.b
    d = b.detail
    s = fig.s * A.M
    g = fig.group("hand_r")
    M = _mean_matrix(pose, seconds, g)
    q = fig.place(GRIP_R)
    grip = M @ Vector((q[0], -q[1], q[2]))  # the builder's mesh space (y north)
    gx, gy, gz = grip.x, -grip.y, grip.z  # the plot (y south), tiles
    first = len(b.bm.verts)
    top = gz - 0.15 * s  # the rim: the handle rises 0.15 m over it
    z0 = top - 0.18 * s
    with fig.on("hand_r"):
        b.lathe(gx, gy, z0, [(0.085 * s, 0.0), (0.11 * s, 0.13 * s), (0.12 * s, 0.18 * s), (0.105 * s, 0.18 * s),
                             (0.085 * s, 0.03 * s)], "thatch", sides=16 if d else 6, tint=0.45)
        b.lathe(gx, gy, z0 + 0.14 * s, [(0.1 * s, 0.0), (0.075 * s, 0.035 * s), (0.0, 0.05 * s)], "olive_ripe",
                sides=14 if d else 5, tint=0.45, shape=lambda a: 1.0 + 0.05 * math.sin(7 * a))
        arc = [(gx + 0.112 * s * math.cos(math.pi * k / 8), gy, top + 0.15 * s * math.sin(math.pi * k / 8))
               for k in range(9)]  # the handle: an arch front to back (x is the walk)
        b.tube_path(arc, 0.008 * s, "thatch", sides=6 if d else 3)
        if d:
            rng = __import__("random").Random("grower basket")
            for k in range(12):
                a, r = rng.uniform(0, 2 * math.pi), 0.075 * math.sqrt(rng.random())
                zz = z0 + 0.14 * s + 0.05 * s * (1 - (r / 0.1) ** 2) - 0.006 * s
                G.berry(b, (gx + r * s * math.cos(a)) / A.M, (gy + r * s * math.sin(a)) / A.M, zz / A.M,
                        0.012 * fig.s, ("olive_ripe", "olive")[k % 3 == 0], tint=rng.uniform(0.3, 0.7))
    Mi = M.inverted()
    b.bm.verts.ensure_lookup_table()
    for v in b.bm.verts[first:]:
        v.co = Mi @ v.co


def grower(b, rng):
    fig = _figure(b, None, GROWER_CLIP)
    fig.s = HEIGHT / UBC_TOP
    joints, verts, normals, tris, skin = _ubc_load(0.25 if b.detail else 0.08)
    ubc_body(fig, verts, tris, skin)  # first the whole body, then its clothes over it
    chiton(fig, joints, verts, normals, tris, skin)
    sandals(fig, joints)
    straw_hat(fig)
    seconds, pose, k = _ubc_pose(fig, joints)
    olive_basket(fig, pose, seconds)
    s = fig.s * A.M
    b.prop("grower", MIDDLE[0] - 0.4, MIDDLE[1] - 0.4, 0.0, MIDDLE[0] + 0.4, MIDDLE[1] + 0.4, 2.3 * s)
    b.loop_anim = (seconds, pose)
    b.loop_allow = ("grower",)
    b.animation = ("Mixamo, Farm Pack, holding walk (S-015): przeniesiona na szkielet Quaternius UBC (S-016), "
                   "wypieczona do pętli; ciało Quaternius UBC (S-016, CC0); surowe pliki poza repo (R-017)")
    b.stride = fig.clip.stride * k * fig.s * A.M
    print("WALKER", b.name, "cycle %.3f s, stride %.3f tiles" % (seconds, b.stride))
