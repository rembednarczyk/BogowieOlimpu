"""People walking the streets (owner, 2026-12-10: "nosiwoda", the first walker with a body; docs/ASSETY.md
"Animacje postaci", STYL-BUDOWLI ch. 87). The body is ours: sculpted pieces (bo_sculpt.blob) laid on the bones of
a Mixamo skeleton in its rest pose, each piece rigid on one bone. The motion is Mixamo's (S-015, R-017): a clip
read from the owner's files outside the repository (BO_MIXAMO, a folder of the packs unpacked), sampled per bone
and baked into the work loop (bo_loop.py, the same "BORU" file as the buildings' loops: one 3 x 4 matrix per
bone a frame). Only the baked loop enters the repository; the raw clips never do.

The clip walks forward (root motion); the bake takes the drift out (a straight line through the hips over the
cycle) and keeps the bob and the sway, so the figure walks on the spot and the game moves it: boot.gd sets the
loop's second from the distance walked (STRIDE tiles a cycle), so the feet do not slide.

Units: the clip in metres, facing -Y, its left +X; the model faces +x (east, as the boats: boot.gd boat_heading),
its middle at the plot's middle, the soles on the ground.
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


def _figure(b, hold):
    clip = Clip(mixamo_dir() / WATER_BEARER_CLIP, WALK_BONES, hold=hold, hold_frame="Head")
    return Figure(b, clip, HEIGHT, MIDDLE)


def _rest_tail(fig, bone):
    """Where a held bone's tail lies in the rest pose's own space: the pieces are built in the rest pose, so a
    held arm is built along the straight T-pose line and moved by the clip."""
    return fig.clip.rest[bone]


@A.makes("person", "cloth", "hide")
def body(fig, rng):
    """A young man's body on the clip's skeleton (rest pose, metres): skin, a short chiton to above the knees,
    a leather belt, sandals."""
    R = fig.clip.rest
    d = fig.b.detail
    segs = 12 if d else 6
    with fig.on("Hips"):
        fig.ellipsoid((0.0, 0.01, 1.0), (0, 0, 1), 0.165, 0.12, 0.115, "linen", segs=segs)
        # the skirt: wide enough round the thighs at their full swing (25 degrees at the knee)
        c = fig.place((0.0, 0.015, 0.0))
        s = fig.s * A.M
        prof = [(0.12 * s, 0.56 * s), (0.215 * s, 0.6 * s), (0.2 * s, 0.75 * s), (0.17 * s, 0.95 * s), (0.15 * s, 1.07 * s)]
        fig.b.lathe(c[0], c[1], 0.0, prof, "linen", sides=16 if d else 8, smooth=4 if d else 0)
        fig.b.lathe(c[0], c[1], 0.0, [(0.152 * s, 1.04 * s), (0.158 * s, 1.06 * s), (0.158 * s, 1.09 * s),
                                      (0.15 * s, 1.11 * s)], "hide", sides=16 if d else 8)  # the belt
    with fig.on("Spine1"):
        fig.ellipsoid((0.0, 0.03, 1.31), (0, 0, 1), 0.165, 0.2, 0.105, "linen", segs=segs)
    with fig.on("Spine2"):
        fig.ellipsoid((0.0, 0.04, 1.42), (0, 0, 1), 0.185, 0.08, 0.1, "linen", segs=segs)  # the shoulders' cloth
    with fig.on("Neck"):
        fig.limb(R["Neck"][0], R["Neck"][1], 0.05, 0.048, "skin", segs=segs)
    with fig.on("Head"):
        h0, h1 = R["Head"]
        fig.ellipsoid((0.0, 0.02, 1.71), (0, 0, 1), 0.08, 0.11, 0.095, "skin", segs=segs)
        fig.ellipsoid((0.0, -0.07, 1.705), (0, 0, 1), 0.016, 0.03, 0.025, "skin", rings=6, segs=6)  # the nose
        fig.ellipsoid((0.0, 0.035, 1.745), (0, 0.3, 1), 0.088, 0.1, 0.092, "hair", segs=segs)  # short hair
    for side in ("Left", "Right"):
        with fig.on(side + "Arm"):
            a, c = R[side + "Arm"]
            fig.ellipsoid(a, (1, 0, 0), 0.06, 0.07, 0.06, "skin", segs=segs)  # the shoulder's round
            fig.limb(a, c, 0.048, 0.037, "skin", segs=segs)
        with fig.on(side + "ForeArm"):
            a, c = R[side + "ForeArm"]
            fig.ellipsoid(a, (1, 0, 0), 0.037, 0.037, 0.037, "skin", rings=6, segs=8)  # the elbow
            fig.limb(a, c, 0.036, 0.026, "skin", segs=segs)
        with fig.on(side + "Hand"):
            a, c = R[side + "Hand"]
            mid = (a + (c - a) * 0.9)
            fig.ellipsoid(mid, tuple(c - a), 0.045, 0.06, 0.02, "skin", rings=6, segs=8)
        with fig.on(side + "UpLeg"):
            a, c = R[side + "UpLeg"]
            fig.limb(a, c, 0.075, 0.05, "skin", segs=segs)
        with fig.on(side + "Leg"):
            a, c = R[side + "Leg"]
            fig.ellipsoid(a, (0, 0, 1), 0.05, 0.05, 0.05, "skin", rings=6, segs=8)  # the knee
            fig.limb(a, c, 0.048, 0.032, "skin", segs=segs)
        with fig.on(side + "Foot"):
            a, c = R[side + "Foot"]
            fig.ellipsoid((a.x, a.y - 0.02, 0.045), (0, -1, 0), 0.036, 0.09, 0.04, "skin", rings=6, segs=8)
            fig.ellipsoid((a.x, a.y - 0.06, 0.008), (0, -1, 0), 0.045, 0.14, 0.009, "hide", rings=4, segs=8)  # sole
        with fig.on(side + "ToeBase"):
            a, c = R[side + "ToeBase"]
            fig.ellipsoid((a.x, a.y - 0.035, 0.022), (0, -1, 0), 0.04, 0.05, 0.022, "skin", rings=6, segs=8)
            fig.ellipsoid((a.x, a.y - 0.04, 0.006), (0, -1, 0), 0.046, 0.06, 0.007, "hide", rings=4, segs=8)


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


def water_bearer(b, rng):
    fig = _figure(b, JAR_HOLD)
    top = max(fig.clip.rest["Head"][1].z, 1.8)
    body(fig, rng)
    hydria(fig, 1.83 + 0.005)
    s = fig.s * A.M
    b.prop("water_bearer", MIDDLE[0] - 0.4, MIDDLE[1] - 0.4, 0.0, MIDDLE[0] + 0.4, MIDDLE[1] + 0.4, 2.3 * s)
    seconds, pose = fig.loop_anim()
    b.loop_anim = (seconds, pose)
    b.loop_allow = ("water_bearer",)
    b.animation = "Mixamo, Action Adventure Pack, walking (S-015): wypieczona do pętli, surowy klip poza repo (R-017)"
    b.stride = fig.clip.stride * fig.s * A.M  # tiles a cycle (boot.gd WALKER_STRIDE)
    print("WALKER", b.name, "cycle %.3f s, stride %.3f tiles" % (seconds, b.stride))
