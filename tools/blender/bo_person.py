"""A person built from a generator's card (owner, 2026-12-11: "rób resztę - proponuję, aby postacie te tworzył
deterministyczny generator - z ich historią, wyglądem, płcią, wiekiem i statusem społecznym"; docs/STYL-POSTACI.md
ch. 5, 6 and 12, R-025). bo_people_gen.person(role, k) gives the card (sex, age, height, standing, clothes, hat,
skin, hair, beard, colours, footwear, prop, clip, stoop); this module builds it the way the water bearer is built
(bo_people): the whole Quaternius UBC body of the card's sex (S-016, CC0), skinned to two bones a vertex, then the
clothes in layers over it, the hair and the hat on the head, the prop on its bone, and the Mixamo clip (S-015,
R-017) retargeted and baked into the loop.

Layers are of two kinds (STYL-POSTACI ch. 5): a shell, the body's own triangles chosen by bone and place and set out
along the skin's normals on the same bones (a bodice, a himation's top, a cuirass, a kerchief, a helmet, a beard,
greaves), so it bends with the skin under it; and a tube, rings round the hips open at the hem, weighted to the hips
and the thigh of its side (a skirt, a long robe, a himation's lower part, a loincloth, an apron's front, the
pteruges), so it swings with the legs.

Props (ch. 6): built in the builder's space where their bone is on average over the cycle (the posed mean,
bo_people._mean_matrix), then taken back to the rest pose by that bone's mean matrix, so they ride with it. An arm
that holds something fixed (a jar on the head, a pick on the shoulder, a bowl held out) gets a `hold` in the clip.

Units: as bo_people, body metres facing -Y with the left +X; the builder's mesh space (bm) has the figure facing +x
and its left +y; plot coordinates are tiles with y south. `s` is tiles a real metre of this figure.
"""
import math
import random

from mathutils import Matrix, Vector

import bo_asset as A
import bo_hands as H
import bo_people as P
import bo_people_gen as G

MIDDLE = P.MIDDLE
LOOP_FPS = 24  # bo_loop.FPS

CLIPS = {("walk", "m"): "mx_action/walking.fbx", ("walk", "f"): "mx_fem/walking.fbx",
         ("hold", "m"): "mx_farm/holding walk.fbx", ("hold", "f"): "mx_farm/holding walk.fbx",
         ("run", "m"): "mx_action/running.fbx", ("run", "f"): "mx_fem/running.fbx",
         ("march", "m"): "mx_sword/sword and shield walk.fbx", ("march", "f"): "mx_sword/sword and shield walk.fbx"}
# Standing (STYL-POSTACI ch. 7 point 5): the idle clip that goes with each walk, played while the walker stands.
IDLE_CLIPS = {("walk", "m"): "mx_fem/idle.fbx", ("walk", "f"): "mx_fem/idle.fbx",
              ("hold", "m"): "mx_farm/holding idle.fbx", ("hold", "f"): "mx_farm/holding idle.fbx",
              ("run", "m"): "mx_fem/idle.fbx", ("run", "f"): "mx_fem/idle.fbx",
              ("march", "m"): "mx_fem/idle.fbx", ("march", "f"): "mx_fem/idle.fbx"}
# Chosen 2026-12-11 from the packs' 11 idles by their motion and a look: only the Female Locomotion idle (feet
# 0.21 m apart, the chest turning 3 degrees) and the Farm holding idle stand calmly; the Action and Sword packs'
# idles are fighting stances (the body side on, knees bent, feet 0.5-0.9 m apart). The female idle suits a man too.
WORK_STEP = 1  # the work's frames every 1/24 s: a stroke at full speed (boot.gd work_second)


def _swing(keys):
    """A stroke from keys (u, bend in degrees, {bone: direction}), u from 0 to 1, the last key the first again: the
    bend and each arm bone eased (smoothstep) from key to key (bo_people.Clip swing)."""
    def at(u):
        for (u0, b0, d0), (u1, b1, d1) in zip(keys, keys[1:]):
            if u0 <= u <= u1:
                w = (u - u0) / (u1 - u0)
                w = w * w * (3.0 - 2.0 * w)
                dirs = {n: tuple((Vector(d0[n]).normalized().lerp(Vector(d1[n]).normalized(), w)).normalized())
                        for n in d0}
                return math.radians(b0 + (b1 - b0) * w), dirs
        return math.radians(keys[0][1]), dict(keys[0][2])
    return at


# Our own strokes (no Mixamo clip swings a pick or an axe: the sword packs' slashes turn the chest 120-250 degrees
# and step, measured 2026-12-11): the arms in the chest's rest axes (-y the front, +x the left, +z up) as HOLDS.
# The tool rides on the right hand, its shaft about 50 degrees above the hand's direction (the shoulder carry it is
# built in): the hand back over the shoulder raises it, forward strikes. Keys: low, lift, top (leaning back),
# strike, low. The chop ends with the shaft level (an axe in a trunk at the waist), the pick's with the head on the
# ground a stride ahead.
_TOP = {"RightArm": (-0.25, -0.25, 0.93), "RightForeArm": (-0.05, 0.5, 0.86), "RightHand": (0.0, 0.85, 0.52),
        "LeftArm": (0.1, -0.45, 0.89), "LeftForeArm": (-0.45, 0.25, 0.86), "LeftHand": (-0.35, 0.6, 0.72)}
_CHOP = {"RightArm": (-0.12, -0.8, -0.58), "RightForeArm": (0.0, -0.75, -0.66), "RightHand": (0.05, -0.62, -0.78),
         "LeftArm": (0.02, -0.82, -0.57), "LeftForeArm": (-0.45, -0.65, -0.6), "LeftHand": (-0.5, -0.5, -0.7)}
_PICK = {"RightArm": (-0.1, -0.7, -0.7), "RightForeArm": (0.0, -0.55, -0.83), "RightHand": (0.05, -0.2, -0.98),
         "LeftArm": (0.02, -0.72, -0.69), "LeftForeArm": (-0.45, -0.5, -0.74), "LeftHand": (-0.45, -0.25, -0.86)}


def _lift(low):
    return {n: tuple((Vector(low[n]).normalized() + Vector(_TOP[n]).normalized() * 1.4 + Vector((0.0, -0.6, 0.3)))
                     .normalized()) for n in low}


_HAMMER_LOW = {"RightArm": (-0.2, -0.75, -0.62), "RightForeArm": (0.2, -0.85, -0.5), "RightHand": (0.25, -0.8, -0.55),
               "LeftArm": (0.15, -0.75, -0.65), "LeftForeArm": (-0.15, -0.6, -0.78), "LeftHand": (-0.1, -0.2, -0.97)}
_HAMMER_UP = dict(_HAMMER_LOW, RightArm=(-0.35, -0.55, -0.2), RightForeArm=(0.1, -0.3, 0.95),
                  RightHand=(0.05, 0.1, 0.99))
SWINGS = {
    # an axe in both hands, over the right shoulder and into a trunk at the waist
    "chop": _swing([(0.0, 22.0, _CHOP), (0.3, 6.0, _lift(_CHOP)), (0.55, -6.0, _TOP), (0.7, 26.0, _CHOP),
                    (1.0, 22.0, _CHOP)]),
    # a pick in both hands, over the right shoulder and down into the ground
    "pick": _swing([(0.0, 32.0, _PICK), (0.3, 8.0, _lift(_PICK)), (0.55, -6.0, _TOP), (0.7, 38.0, _PICK),
                    (1.0, 32.0, _PICK)]),
    # a hammer on a chisel: bent over the stone, the left hand holding the chisel down in front, the right striking
    "hammer": _swing([(0.0, 38.0, _HAMMER_LOW), (0.45, 34.0, _HAMMER_UP), (0.62, 40.0, _HAMMER_LOW),
                      (1.0, 38.0, _HAMMER_LOW)]),
}
# The work at a target the simulation keeps a walker at (WalkerJob::Extract: core/src/extraction.cpp), by role:
# the stroke and its seconds. The others have none (the water bearer never stops: a roaming walker).
WORK = {"miner": ("pick", 1.4), "lumberjack": ("chop", 1.3), "stonecutter": ("hammer", 0.8)}
IDLE_STEP = 2  # the idle's frames every 2/24 s: a slow motion, half the file (boot.gd idle_second)
CLIP_NAMES = {"mx_action/idle (5).fbx": "Action Adventure Pack, idle (5)", "mx_fem/idle.fbx": "Female Locomotion Pack, idle",
              "mx_farm/holding idle.fbx": "Farm Pack, holding idle",
              "mx_sword/sword and shield idle (4).fbx": "Sword and Shield Pack, sword and shield idle (4)",
              "mx_action/walking.fbx": "Action Adventure Pack, walking",
              "mx_fem/walking.fbx": "Female Locomotion Pack, walking",
              "mx_farm/holding walk.fbx": "Farm Pack, holding walk",
              "mx_action/running.fbx": "Action Adventure Pack, running",
              "mx_fem/running.fbx": "Female Locomotion Pack, running",
              "mx_sword/sword and shield walk.fbx": "Sword and Shield Pack, sword and shield walk"}

# Arms held still (Mixamo bones, directions in the rest axes turned with the chest, Spine2): the arm follows what
# it holds (STYL-POSTACI ch. 6 point 3).
HOLDS = {
    "shoulder_r": {"RightArm": (-0.25, -0.3, -0.92), "RightForeArm": (0.3, -0.9, 0.3),
                   "RightHand": (0.1, -0.2, 0.97)},  # the hand at the front of the right shoulder
    "forward_l": {"LeftArm": (0.12, 0.0, -0.99), "LeftForeArm": (0.05, -0.97, -0.2),
                  "LeftHand": (0.0, -0.97, -0.25)},  # the forearm held out in front at the waist
    "hip_l": {"LeftArm": (0.4, 0.05, -0.92), "LeftForeArm": (0.0, -0.75, -0.65),
              "LeftHand": (-0.1, -0.6, -0.8)},  # the arm round a basket on the left hip
    "staff_r": {"RightArm": (-0.1, -0.05, -0.99), "RightForeArm": (-0.05, -0.85, -0.5),
                "RightHand": (-0.05, -0.8, -0.6)},  # the hand still in front of the hip: a pole stays upright
}
# What each hand does with the prop (bo_hands.TASKS, STYL-POSTACI ch. 6 point 10): the task picks the grasp, the
# grasp the fingers and where the thing sits in the hand. wield: a handle in the fist (power grip); carry: a weight
# hanging from the bent fingers (hook grip); steady: the hand lying on a thing carried otherwise, the fingers bent
# to its curvature (radius, m); present: the open hand under it; a hand not named is free (relaxed). A prop whose
# piece rides on a hand must name that hand (grips.py checks it).
W, C = ("wield",), ("carry",)
HANDS = {
    "pickaxe": {"r": W}, "axe": {"r": W}, "bundle": {"r": W}, "staff": {"r": W}, "staff_bag": {"r": W},
    "rod": {"r": W}, "stick": {"r": W}, "crook": {"r": W}, "spear_torch": {"l": W, "r": W}, "javelin": {"r": W},
    "spear_shield": {"l": W, "r": W}, "spear_small_shield": {"l": W, "r": W}, "club": {"r": W},
    "club_wicker": {"l": W, "r": W}, "hammer_chisel": {"l": W, "r": W}, "wheel": {"r": W}, "armillary": {"r": W},
    "shoulder_amphora": {"r": W}, "bow_quiver": {"l": W}, "scroll": {"l": W},
    "shield_spears": {"l": C, "r": W}, "toolbox": {"r": C}, "olive_basket": {"r": C}, "orange_basket": {"r": C},
    "urchin_basket": {"r": C}, "ore_basket": {"r": C}, "bread_basket": {"r": C}, "net_basket": {"l": C, "r": C},
    "bridle": {"r": C}, "oil_amphora": {"r": C}, "wine_jug": {"r": C}, "wool_bale": {"r": C}, "mask": {"r": C},
    "scrolls": {"l": C}, "gear": {"r": C},
    "hydria": {"l": ("steady", 0.155)},  # on the jar's belly, its widest round (bo_people.hydria r 0.155 m)
    "hip_basket": {"l": ("steady", 0.15)}, "discus": {"r": ("steady", 0.11)},
    "phiale": {"l": ("present",)}, "tablet": {"l": ("present",)}, "tablets": {"l": ("present",)},
}


def hands_of(card):
    """The left and right hand's task for a card's prop: (task,) or (task, radius)."""
    h = HANDS.get(card["prop"] or "", {})
    return tuple(h.get(sd, ("free",)) for sd in "lr")


def grasps_of(card):
    """The left and right hand's (fingers, thumb) bends (bo_hands.grasp), for the body's load."""
    return tuple(H.grasp(*task)[1:] for task in hands_of(card))


# A steadying hand on a thing that another bone carries (bo_hands "steady"): the side, the bone and how far the
# hand moves from where it is on average in the walk to lie on it (body metres in the bone's rest frame, +x the
# left, -y forward; P._ubc_pose reach), set by bo_grips (STYL-POSTACI ch. 6 points 9 and 10). The water bearer's
# hand lies on the jar's belly in front of its lifting handle.
STEADY_ON = {"hydria": ("l", "Head", (-0.05, -0.03, 0.0)), "hip_basket": ("l", "pelvis", (0.0, 0.0, 0.0))}

# The prop's hold (HOLDS key, or "jar": the water bearer's, in the head's frame) and the clip it needs.
PROP_HOLD = {"hydria": "jar", "shoulder_amphora": "shoulder_r", "pickaxe": "shoulder_r", "axe": "shoulder_r",
             "bundle": "shoulder_r", "tablets": "forward_l", "phiale": "forward_l", "scroll": "forward_l",
             "scrolls": "forward_l", "tablet": "forward_l", "hip_basket": "hip_l", "staff": "staff_r",
             "staff_bag": "staff_r", "rod": "staff_r", "stick": "staff_r", "crook": "staff_r",
             "spear_torch": "staff_r", "javelin": "staff_r", "spear_shield": "staff_r",
             "spear_small_shield": "staff_r"}

# The hips' rings (height, across, front to back) of a skirt laid over the body, from the waist down (measured
# 2026-12-11 on both bodies with the gap for the cloth; the female hips 3 cm wider); centre y and the belt's oval.
PROFILE = {"m": [(1.05, 0.165, 0.128), (0.95, 0.205, 0.19), (0.8, 0.235, 0.235), (0.66, 0.26, 0.26),
                 (0.58, 0.27, 0.27), (0.4, 0.285, 0.285), (0.07, 0.31, 0.31)],
           "f": [(1.05, 0.165, 0.118), (0.95, 0.225, 0.2), (0.8, 0.25, 0.245), (0.66, 0.265, 0.265),
                 (0.58, 0.275, 0.275), (0.4, 0.29, 0.29), (0.07, 0.31, 0.31)]}
CENTRE_Y = {"m": 0.018, "f": 0.0125}
BELT = {"m": (0.186, 0.148), "f": (0.182, 0.134)}
BUDGET = {True: 6000, False: 2000}  # triangles close and far (STYL-POSTACI ch. 9 point 8)
HEAD_DZ = {"m": 0.0, "f": -0.05}  # the Head joint against the male body's 1.60 m


def _ring_at(sex, z):
    prof = PROFILE[sex]
    for (z0, x0, y0), (z1, x1, y1) in zip(prof, prof[1:]):
        if z1 <= z <= z0:
            f = (z0 - z) / (z0 - z1)
            return x0 + (x1 - x0) * f, y0 + (y1 - y0) * f
    return (prof[0][1], prof[0][2]) if z > prof[0][0] else (prof[-1][1], prof[-1][2])


class Person:
    """What the layers and props need: the figure, the body's data, the card."""

    def __init__(self, b, card):
        self.b, self.card, self.sex = b, card, card["sex"]
        hold_key = PROP_HOLD.get(card["prop"])
        hold, frame = (P.JAR_HOLD, "Head") if hold_key == "jar" else (HOLDS.get(hold_key), "Spine2")
        self.clip_file = CLIPS[card["clip"], self.sex]
        self.idle_file = IDLE_CLIPS[card["clip"], self.sex]
        self.hold, self.hold_frame = hold, frame
        self.fig = P.Figure(b, _clip(self.clip_file, hold, frame), 1.0, MIDDLE)
        self.top = P.UBC_TOPS[self.sex]
        self.fig.s = card["height"] / self.top
        self.s = self.fig.s * A.M
        self.joints, self.verts, self.normals, self.tris, self.skin = P._ubc_load(
            0.22 if b.detail else 0.06, self.sex, grasps_of(card))
        self.hands = dict(zip("lr", hands_of(card)))
        self.hz = self.joints["Head"][0].z
        self.dz = HEAD_DZ[self.sex]
        self.cy = CENTRE_Y[self.sex]
        self.rng = random.Random("person %s %d" % (card["role"], card["k"]))
        self.pose = None
        self._mean = {}

    # -- shells and tubes ------------------------------------------------------------------------------------------
    def shell(self, select, gap, part, tint=0.5):
        """The body's triangles for which select(centre, bone) holds, `gap` metres out along the skin's normals,
        on the same bones as the skin under them."""
        fig, b = self.fig, self.b
        made = {}

        def v(i):
            if i not in made:
                q = fig.place(self.verts[i] + self.normals[i] * gap)
                made[i] = b.bm.verts.new((q[0], -q[1], q[2]))
                made[made[i]] = i
            return made[i]

        faces = []
        for idx, owner in self.tris:
            c = sum((self.verts[i] for i in idx), Vector()) / len(idx)
            if not select(c, owner):
                continue
            try:
                f = b.bm.faces.new([v(i) for i in idx])
            except ValueError:
                continue
            with fig.on(owner):
                b._tag([f], part, A.WALLS, False, False, A.STILL, (0, 0), tint)
            faces.append(f)
            b.smooth.add(f)
        P._skin_faces(fig, faces, lambda vert: self.skin[made[vert]])
        return faces

    def tube(self, z_top, z_hem, out, part, arc=None, strips=False, tint=0.5):
        """Rings round the hips from z_top down to z_hem (metres), `out` metres over the PROFILE, open at the
        hem, two-sided; arc = (a0, a1) radians for a part of the round only (an apron: the front, sin < 0)."""
        fig, b = self.fig, self.b
        d = b.detail
        zs = [z_hem] + [z for z, _, _ in reversed(PROFILE[self.sex]) if z_hem < z < z_top] + [z_top]
        if d and len(zs) < 4:  # at least one ring between the ends, for the bend
            zs.insert(1, (zs[0] + zs[1]) / 2)
        n = (20 if d else 8) if arc is None else (8 if d else 4)
        closed = arc is None
        angles = [2 * math.pi * k / n for k in range(n)] if closed else \
            [arc[0] + (arc[1] - arc[0]) * k / n for k in range(n + 1)]
        cx, cy = 0.0, self.cy
        hip = self.joints["thigh_l"][0].z
        knee = self.joints["calf_l"][0].z

        def bones_at(vert):
            p = P._metres(fig, vert.co)
            side = "l" if p.x > 0 else "r"
            down = min(max((hip + 0.05 - p.z) / (hip + 0.05 - knee), 0.0), 1.0)
            w = min(0.9, down ** 0.7 * (0.45 + 0.45 * min(abs(p.x) / 0.1, 1.0)))
            return ("thigh_" + side, "pelvis", 1.0 - w) if w > 0.5 else ("pelvis", "thigh_" + side, w)

        def rings(inset):
            out_rings = []
            for z in zs:
                rx, ry = _ring_at(self.sex, z)
                rx, ry = rx + out - inset, ry + out - inset
                row = []
                for a in angles:
                    q = fig.place((cx + rx * math.cos(a), cy + ry * math.sin(a), z))
                    row.append(b.bm.verts.new((q[0], -q[1], q[2])))
                out_rings.append(row)
            return out_rings
        outer, inner = rings(0.0), rings(0.003)
        faces, seen = [], []
        for k in range(n):
            if strips and k % 2:
                continue
            k1 = (k + 1) % len(angles) if closed else k + 1
            for r0, r1 in zip(outer, outer[1:]):
                seen.append(b.bm.faces.new((r0[k], r0[k1], r1[k1], r1[k])))
            for r0, r1 in zip(inner, inner[1:]):
                faces.append(b.bm.faces.new((r1[k], r1[k1], r0[k1], r0[k])))
            faces.append(b.bm.faces.new((inner[0][k], inner[0][k1], outer[0][k1], outer[0][k])))  # the hem
        faces += seen
        with fig.on("pelvis"):
            b._tag(faces, part, A.WALLS, False, False, A.STILL, (0, 0), tint)
        b.smooth.update(faces)
        P._skin_faces(fig, faces, bones_at)
        return seen  # the outside: patches go there

    def band(self, z0, z1, rx, ry, part, tint=0.5):
        """A stiff oval band round the waist (a belt, a loincloth's rolled top), on the pelvis."""
        fig, b = self.fig, self.b
        c = fig.place((0.0, self.cy, 0.0))
        s = self.s

        def oval(a):
            return 1.0 / math.sqrt((math.cos(a) / (ry / rx)) ** 2 + math.sin(a) ** 2)
        with fig.on("pelvis"):
            b.lathe(c[0], c[1], 0.0, [((rx - 0.014) * s, z0 * s), (rx * s, (z0 + 0.01) * s), (rx * s, (z1 - 0.01) * s),
                                      ((rx - 0.014) * s, z1 * s)], part, sides=20 if b.detail else 10, shape=oval,
                    tint=tint)

    # -- the posed mean of a bone --------------------------------------------------------------------------------
    def mean(self, bone):
        if bone not in self._mean:
            self._mean[bone] = P._mean_matrix(self.pose, self.seconds, self.fig.group(bone))
        return self._mean[bone]

    def bm(self, r):
        """A rest point (body metres) in the builder's mesh space."""
        return self.fig.to_bm() @ Vector(r)

    def posed(self, bone, r):
        """A rest point on `bone`, where it is on average over the walk (bm)."""
        return self.mean(bone) @ self.bm(r)

    def grip(self, side):
        """The middle of what the hand holds, a rest point (body metres): along the forearm past the wrist and under
        the hand as its task's grasp has it (bo_hands.middle): in the fist under the palm (a handle of 16 mm radius,
        the palm's skin 21 mm under the hand's joint) or in the hook of the fingers past the knuckles."""
        hand = self.joints["hand_" + side][0]
        arm = self.joints["lowerarm_" + side][0]
        hs = 1.0 if self.sex == "m" else 0.92
        along, down = H.middle(self.hands[side][0])
        return hand + (hand - arm).normalized() * along * hs + Vector((0.0, -0.02, -down)) * hs

    def piece(self, bone, frame, build, mean=True):
        """Builds `build()` round the bm origin (its axis +z), puts it at `frame` (bm), rides on `bone`: built
        where the bone is on average, then taken back to the rest pose (mean=True), or already at rest."""
        b = self.b
        first = len(b.bm.verts)
        with self.fig.on(bone):
            build()
        back = self.mean(bone).inverted() if mean else Matrix.Identity(4)
        m = back @ frame
        b.bm.verts.ensure_lookup_table()
        for v in b.bm.verts[first:]:
            v.co = m @ v.co


def _frame(o, z, x=(1.0, 0.0, 0.0)):
    """A 4 x 4 frame at o with its +z along z and +x as near x as it can be (bm)."""
    z = Vector(z).normalized()
    x = Vector(x)
    x = (x - z * x.dot(z))
    if x.length < 1e-6:
        x = Vector((0.0, 1.0, 0.0)) - z * z.y
    x.normalize()
    y = z.cross(x)
    m = Matrix.Identity(4)
    for i in range(3):
        m[i][0], m[i][1], m[i][2], m[i][3] = x[i], y[i], z[i], o[i]
    return m


_CLIPS = {}


def _clip(name, hold, frame, turns_of=None, world=False, work=None):
    """A clip, cached; turns_of: another clip whose held bones' turns this one keeps (the idle as the walk), relative
    to the chest or (world) to the world; work: a WORK entry, its stroke made on this clip (the idle)."""
    key = (name, repr(sorted((hold or {}).items())), frame, turns_of and id(turns_of), world, work)
    if key not in _CLIPS:
        turns = (turns_of.held_world if world else turns_of.held) if turns_of and turns_of.held else None
        if work:
            _CLIPS[key] = P.Clip(P.mixamo_dir() / name, P.WALK_BONES, swing=SWINGS[work[0]], swing_seconds=work[1])
        else:
            _CLIPS[key] = P.Clip(P.mixamo_dir() / name, P.WALK_BONES, hold=hold, hold_frame=frame, hold_turns=turns,
                                 turns_in_world=world)
    return _CLIPS[key]


# -- clothes ------------------------------------------------------------------------------------------------------
TORSO = P.UBC_TORSO


@A.makes("cloth", "hide")
def clothes(pp):
    card = pp.card
    wear = card["wear"]
    main, second = card["colours"]
    poor_apron = "linen" if main != "linen" else "wool_grey"
    himation = "himation" in wear
    only_himation = himation and not any(w in wear for w in ("chiton_short", "chiton_long", "exomis", "peplos"))
    cuirass = next((w for w in wear if w.startswith("cuirass")), None)
    skirt_faces = []
    # the top
    if any(w in wear for w in ("chiton_short", "chiton_long", "peplos")):
        pp.shell(lambda c, o: o in TORSO and c.z >= 1.05, P.CHITON_GAP, main)
    elif "exomis" in wear:  # the right shoulder and breast bare
        pp.shell(lambda c, o: o in TORSO and c.z >= 1.05 and not (c.x < -0.03 and c.z > 1.27), P.CHITON_GAP, main)
    if "peplos" in wear:  # the overfold, to the waist, over the bodice
        pp.shell(lambda c, o: o in TORSO and 1.12 <= c.z <= 1.4, 0.026, main, tint=0.4)
    # the skirt
    if "chiton_short" in wear or "exomis" in wear:
        skirt_faces = pp.tube(1.05, 0.58, 0.0, main)
    elif "chiton_long" in wear or "peplos" in wear:
        skirt_faces = pp.tube(1.05, 0.07, 0.0, main)
    elif "loincloth" in wear:
        skirt_faces = pp.tube(0.99, 0.8, 0.0, "linen" if main == "wool_grey" else main)
        pp.band(0.96, 1.03, BELT[pp.sex][0], BELT[pp.sex][1], "linen" if main == "wool_grey" else main, tint=0.4)
    # the himation over it: diagonal over the left shoulder, the right breast bare
    if himation:
        part = main if only_himation else second
        gap = P.CHITON_GAP if only_himation else 0.04
        pp.shell(lambda c, o: (o in TORSO or (o == "upperarm_l" and c.z > 1.3)) and c.z >= 0.98 and
                 c.z < 1.325 + 0.875 * c.x, gap, part)
        hem = 0.3 if only_himation else (0.42 if "chiton_short" in wear else 0.3)
        f = pp.tube(1.05, hem, 0.0 if only_himation else 0.03, part)
        if only_himation:
            skirt_faces = f
    elif cuirass:
        part = "hide" if cuirass == "cuirass_hide" else "linen"
        pp.shell(lambda c, o: o in TORSO and 1.0 <= c.z <= 1.47, 0.03, part, tint=0.35)
        pp.tube(1.02, 0.84, 0.02, part, strips=True, tint=0.4)  # the pteruges
    elif any(w in wear for w in ("chiton_short", "chiton_long", "exomis", "peplos")):
        pp.band(1.02, 1.09, BELT[pp.sex][0], BELT[pp.sex][1], "hide")
    # aprons
    if "apron_hide" in wear or "apron_linen" in wear:
        part = "hide" if "apron_hide" in wear else poor_apron
        pp.tube(1.0, 0.6, 0.022, part, arc=(math.pi * 1.2, math.pi * 1.8))
        if part == "hide":  # the smith's bib
            pp.shell(lambda c, o: o in TORSO and c.y < -0.04 and 1.05 <= c.z <= 1.33, 0.026, part)
    # the legs
    for w, part in (("greaves", "bronze"), ("leg_wraps", "hide")):
        if w in wear:
            pp.shell(lambda c, o: o.startswith("calf") and 0.13 <= c.z <= 0.48, 0.008, part)
    if card["patched"] and skirt_faces and pp.b.detail:  # patches: a few of the skirt's faces another cloth
        patch = "linen" if main == "wool_grey" else "wool_grey"
        for f in pp.rng.sample(skirt_faces, min(3, len(skirt_faces))):
            pp.b._tag([f], patch, A.WALLS, False, False, A.STILL, (0, 0), 0.5)
    if not card["barefoot"]:
        P.sandals(pp.fig, pp.joints)


# -- the head -----------------------------------------------------------------------------------------------------
def _hairline(pp, c, up=0.0):
    return c.z - pp.dz > 1.6875 + up - 0.575 * c.y


COVERS = ("helmet", "helmet_crest", "cap", "kerchief", "pilos")


@A.makes("person")
def hair(pp):
    """Hair as a shell over the painted hairline (short and parted: a few millimetres; a woman's: thicker) and a
    woman's bun at the nape or her long hair down the back; the beard a shell of the jaw and the chin."""
    card = pp.card
    part = card["hair"]
    fig = pp.fig
    if card["head"] not in COVERS:
        gap = {"short": 0.006, "parted": 0.01, "buzzed": 0.0, "buns": 0.012, "long": 0.012}[card["style"]]
        if gap:
            pp.shell(lambda c, o: o == "Head" and _hairline(pp, c), gap, part)
        hz = pp.hz
        with fig.on("Head"):
            if card["style"] == "buns":  # the knot at the back of the head
                fig.ellipsoid((0.0, 0.118, hz + 0.085), (0, 0, 1), 0.052, 0.045, 0.05, part, rings=6, segs=8)
            elif card["style"] == "long":
                fig.limb((0.0, 0.08, hz + 0.13), (0.0, 0.1, hz - 0.1), 0.085, 0.055, part, segs=8, flat=0.5)
    if card["beard"]:
        pp.shell(lambda c, o: o == "Head" and c.z - pp.dz < 1.665 and c.y < 0.03, 0.008, part)


@A.makes("cloth", "hide", "straw", "plant")
def headwear(pp):
    card = pp.card
    kind = card["head"]
    fig, b, s = pp.fig, pp.b, pp.s
    d = b.detail
    top = pp.top
    hz = pp.hz
    c = fig.place((0.0, 0.007, 0.0))

    def crown(prof, base, part, sides=24):
        with fig.on("Head"):
            b.lathe(c[0], c[1], base * s, [(r * s, h * s) for r, h in prof], part, sides=sides if d else 8)
    if kind == "straw_hat":
        P.straw_hat(fig) if pp.sex == "m" else crown(
            [(0.107, 0.0), (0.205, 0.0), (0.212, 0.007), (0.195, 0.015), (0.115, 0.022), (0.108, 0.068),
             (0.084, 0.11), (0.0, 0.124)], top - 0.088, "straw")
    elif kind == "petasos":  # a wide felt hat, its brim drooping a little
        crown([(0.108, 0.0), (0.19, -0.012), (0.2, -0.006), (0.19, 0.004), (0.115, 0.018), (0.108, 0.06),
               (0.075, 0.09), (0.0, 0.098)], top - 0.08, "hide")
    elif kind == "pilos":  # a felt cone
        crown([(0.102, 0.0), (0.105, 0.012), (0.088, 0.07), (0.05, 0.14), (0.0, 0.175)], top - 0.075, "wool_grey",
              sides=16)
    elif kind == "cap":
        part = "hide" if card["role"] == "miner" else card["colours"][1]
        pp.shell(lambda c, o: o == "Head" and _hairline(pp, c, 0.012), 0.012, part)
    elif kind == "kerchief":  # over the hair and down the nape, knotted behind
        part = card["colours"][1] if card["colours"][1] != card["colours"][0] else "linen"
        pp.shell(lambda c, o: o == "Head" and (_hairline(pp, c) or (c.z - pp.dz > 1.58 and c.y > 0.0)), 0.014, part)
        with fig.on("Head"):
            fig.ellipsoid((0.0, 0.125, hz + 0.02), (0, 0, 1), 0.035, 0.03, 0.025, part, rings=4, segs=6)
    elif kind == "wreath":  # olive leaves round the head
        n = 18 if d else 8
        sc = 1.0 if pp.sex == "m" else 0.95
        with fig.on("Head"):
            for k in range(n):
                a = 2 * math.pi * k / n
                p = (0.098 * sc * math.cos(a), 0.012 + 0.108 * sc * math.sin(a), top - 0.07)
                t = (-math.sin(a), math.cos(a), 0.25)
                fig.ellipsoid(p, t, 0.012, 0.024, 0.006, "olive_leaves", rings=3, segs=4)
    elif kind in ("helmet", "helmet_crest"):  # bronze over the skull, cheek pieces and the nape
        pp.shell(lambda c, o: o == "Head" and (c.z - pp.dz > 1.665 or (abs(c.x) > 0.045 and c.z - pp.dz > 1.565
                                                                        and c.y > -0.07)), 0.014, "bronze")
        if kind == "helmet_crest":
            with fig.on("Head"):
                fig.ellipsoid((0.0, 0.02, top + 0.075), (0, 1, 0), 0.014, 0.135, 0.07, "black_cloth", rings=6,
                              segs=8)
                fig.limb((0.0, 0.01, top - 0.005), (0.0, 0.01, top + 0.03), 0.012, 0.012, "bronze", segs=6)


# -- props --------------------------------------------------------------------------------------------------------
def _hang_grip(pp, side):
    """The grip of a hand (bm, the posed mean) and a hanging frame there."""
    g = pp.posed("hand_" + side, pp.grip(side))
    return g, Matrix.Translation(g)


def _hole(pp, side):
    """The axis of the fist's hole through the grip (bm, the posed mean): the fingers curl round body y at the rest
    pose (bo_hands), so a handle held in the fist or the hook runs along this."""
    h, g = "hand_" + side, pp.grip(side)
    return (pp.posed(h, g + Vector((0.0, 0.05, 0.0))) - pp.posed(h, g)).normalized()


def _bail(b, s, half, z_end, r, part, sides):
    """A carrying handle round the frame's origin: a straight bar along +x through the fist (+-0.045 m), then
    down to its ends at (+-half, 0, z_end) (metres)."""
    pts = [(-half * s, 0.0, z_end * s), (-half * s, 0.0, z_end * 0.45 * s), (-0.07 * s, 0.0, -0.012 * s),
           (-0.045 * s, 0.0, 0.0), (0.045 * s, 0.0, 0.0), (0.07 * s, 0.0, -0.012 * s),
           (half * s, 0.0, z_end * 0.45 * s), (half * s, 0.0, z_end * s)]
    b.tube_path(pts, r * s, part, sides=sides)


def _bail_frame(pp, side, drop=0.0):
    """The grip with +x along the fist's hole, +z up (a bail's frame); drop: metres lower."""
    g, _ = _hang_grip(pp, side)
    return g, _frame(g - Vector((0.0, 0.0, drop * pp.s)), (0.0, 0.0, 1.0), _hole(pp, side))


def _forearm(pp, side):
    """The forearm's direction (bm, the posed mean): elbow to wrist."""
    e = pp.posed("lowerarm_" + side, pp.joints["lowerarm_" + side][0])
    w = pp.posed("hand_" + side, pp.joints["hand_" + side][0])
    return (w - e).normalized()


@A.makes("food", "reed", "fire")
def basket(pp, side, fill, r=0.12, h=0.18):
    """A round reed basket hanging from a hand by its arched handle, a heap of `fill` in it (bo_people.olive_basket
    made general)."""
    import bo_growers as GR
    b, s = pp.b, pp.s
    d = b.detail
    g, f = _bail_frame(pp, side)
    heap = {"olive": "olive_ripe", "orange": "orange_fruit", "urchin": "urchin", "ore": "ore_rock",
            "bread": "bread", "fish": "fish", "goods": "onion"}[fill]
    rng = random.Random("basket %s" % fill)

    def build():
        top = -0.15 * s
        z0 = top - h * s
        b.lathe(0.0, 0.0, z0, [(r * 0.7 * s, 0.0), (r * 0.92 * s, h * 0.72 * s), (r * s, h * s),
                               (r * 0.87 * s, h * s), (r * 0.7 * s, 0.03 * s)], "thatch", sides=16 if d else 6,
                tint=0.45)
        b.lathe(0.0, 0.0, z0 + (h - 0.04) * s, [(r * 0.83 * s, 0.0), (r * 0.6 * s, 0.035 * s), (0.0, 0.05 * s)],
                heap, sides=14 if d else 5, tint=0.45, shape=lambda a: 1.0 + 0.05 * math.sin(7 * a))
        _bail(b, s, 0.93 * r, top / s, 0.01, "thatch", 6 if d else 3)
        if not d:
            return
        zc = z0 + (h - 0.04) * s
        if fill == "olive":
            for k in range(12):
                a, rr = rng.uniform(0, 2 * math.pi), 0.075 * math.sqrt(rng.random())
                zz = zc + 0.05 * s * (1 - (rr / 0.1) ** 2) - 0.006 * s
                GR.berry(b, rr * s * math.cos(a) / A.M, -rr * s * math.sin(a) / A.M, zz / A.M, 0.012 * pp.fig.s,
                         ("olive_ripe", "olive")[k % 3 == 0], tint=rng.uniform(0.3, 0.7))
        else:
            size = {"orange": 0.036, "urchin": 0.03, "ore": 0.04, "bread": 0.05, "fish": 0.025, "goods": 0.032}[fill]
            for k in range(6):
                a, rr = 2 * math.pi * k / 6 + rng.uniform(-0.3, 0.3), 0.05 + rng.uniform(0, 0.02)
                p = (rr * math.cos(a) * s / A.M, rr * math.sin(a) * s / A.M, (zc + 0.035 * s) / A.M)
                if fill == "fish":
                    _blob(b, p, (math.cos(a + 1.5), math.sin(a + 1.5), 0.0), size * pp.fig.s, 0.09 * pp.fig.s,
                          size * pp.fig.s, heap)
                elif fill == "bread":
                    _blob(b, p, (math.cos(a + 1.5), math.sin(a + 1.5), 0.2), size * pp.fig.s, 0.07 * pp.fig.s,
                          0.035 * pp.fig.s, heap)
                else:
                    _blob(b, p, (0, 0, 1), size * pp.fig.s, size * pp.fig.s * (0.75 if fill == "urchin" else 1.0),
                          size * pp.fig.s, heap if fill != "goods" else ("onion", "carrot")[k % 2])
    pp.piece("hand_" + side, f, build)


def _blob(b, c, axis, r_side, r_along, r_front, part, rings=5, segs=7):
    """An ellipsoid round c (metres in the bm frame being built, y as bm), poles along axis."""
    import bo_sculpt as SC
    v = Vector(axis).normalized()
    w = Vector((0.0, 0.0, 1.0)) if abs(v.z) < 0.9 else Vector((1.0, 0.0, 0.0))
    w = (w - v * w.dot(v)).normalized()
    u = v.cross(w)

    def rf(x, y, z):
        return 1.0 / math.sqrt((x / r_side) ** 2 + (y / r_along) ** 2 + (z / r_front) ** 2)
    SC.blob(b, (c[0], -c[1], c[2]), (u.x, -u.y, u.z), (v.x, -v.y, v.z), (w.x, -w.y, w.z), rf, part,
            rings=rings if b.detail else 3, segs=segs if b.detail else 4, stage=A.WALLS)


def _pole(pp, side, below, above, r, part, top=None, tilt=None):
    """A pole held in a hand: straight up through the grip (tilt: a bm direction instead), `below` and `above`
    metres of it; top: "knob", "hook", "point", "flame"."""
    b, s = pp.b, pp.s
    d = b.detail
    g, _ = _hang_grip(pp, side)
    axis = Vector(tilt).normalized() if tilt else Vector((0.0, 0.0, 1.0))
    if not tilt:
        below = min(below, g.z / s - 0.03)  # off the ground
    f = _frame(g, axis)

    def build():
        b.tube_path([(0.0, 0.0, -below * s), (0.0, 0.0, (above - below) * 0.5 * s), (0.0, 0.0, above * s)], r * s,
                    part, sides=8 if d else 4)  # a middle ring: the ends touch the head and the butt
        if top == "knob":
            b.lathe(0.0, 0.0, above * s, [(r * 1.6 * s, 0.0), (r * 2.0 * s, 0.02 * s), (0.0, 0.04 * s)], part,
                    sides=8 if d else 4)
        elif top == "hook":
            pts = [(-0.085 * s + 0.085 * s * math.cos(math.pi * k / 6), 0.0, above * s + 0.085 * s *
                    math.sin(math.pi * k / 6)) for k in range(7)]
            b.tube_path(pts, r * s, part, sides=6 if d else 3)
        elif top == "point":
            b.lathe(0.0, 0.0, above * s, [(r * 1.4 * s, 0.0), (r * 2.2 * s, 0.05 * s), (0.0, 0.2 * s)], "bronze",
                    sides=6 if d else 3)
            b.lathe(0.0, 0.0, -below * s - 0.08 * s, [(0.0, 0.0), (r * 1.3 * s, 0.06 * s), (r * 1.1 * s, 0.08 * s)],
                    "bronze", sides=6 if d else 3)  # the butt spike
        elif top == "flame":
            b.lathe(0.0, 0.0, above * s, [(r * 2.2 * s, 0.0), (r * 2.4 * s, 0.06 * s), (r * 2.0 * s, 0.08 * s)],
                    "rope", sides=6 if d else 3)
            b.lathe(0.0, 0.0, above * s + 0.08 * s, [(r * 2.0 * s, 0.0), (r * 2.4 * s, 0.05 * s), (0.0, 0.18 * s)],
                    "flame", sides=6 if d else 3, shape=lambda a: 1.0 + 0.25 * math.sin(3 * a))
    pp.piece("hand_" + side, f, build)


def _along_forearm(pp, side, build, off=0.0):
    """A frame at the grip, +z along the forearm (a club, a hammer's handle held out of the fist), +x up."""
    g, _ = _hang_grip(pp, side)
    a = _forearm(pp, side)
    pp.piece("hand_" + side, _frame(g + a * off * pp.s, a, (0.0, 0.0, 1.0)), build)


def _disc(pp, bone, radius, part, rim=None, boss=None, out=0.07, thick=0.025, centre=None):
    """A round shield on a forearm: its face to the outside (away from the body's middle), `out` metres off."""
    b, s = pp.b, pp.s
    d = b.detail
    j = pp.joints
    side = bone[-1]
    mid = centre if centre is not None else (pp.posed(bone, j["lowerarm_" + side][0]) * 0.5 +
                                              pp.posed("hand_" + side, j["hand_" + side][0]) * 0.5)
    body = pp.posed("spine_03", j["spine_03"][0])
    a = _forearm(pp, side)
    n = mid - body
    n.z = 0.0
    n = (n - a * n.dot(a)).normalized()
    f = _frame(mid + n * out * s, n, (0.0, 0.0, 1.0))

    def build():
        b.lathe(0.0, 0.0, -thick * s, [(radius * 0.97 * s, 0.0), (radius * s, thick * 0.5 * s),
                                      (radius * 0.9 * s, thick * s), (radius * 0.4 * s, thick * 1.6 * s),
                                      (0.0, thick * 1.8 * s)], part, sides=24 if d else 8)
        if rim and d:
            b.lathe(0.0, 0.0, -thick * 0.2 * s, [(radius * 0.94 * s, 0.0), (radius * 1.01 * s, thick * 0.5 * s),
                                                 (radius * 0.94 * s, thick * 1.1 * s)], rim, sides=24)
        if boss and d:
            b.lathe(0.0, 0.0, thick * 1.5 * s, [(radius * 0.18 * s, 0.0), (0.0, 0.05 * s)], boss, sides=10)
    pp.piece(bone if bone.startswith("lower") else "lowerarm_" + side, f, build)
    return mid + n * (out - thick) * s, n


def _shield_grip(pp, side, back, n, part="hide"):
    """The hand grip on a shield's back (back: a point of the back face, n: its normal, bm): a bar along the fist's
    hole through the grip, two stays from its ends to the back."""
    b, s = pp.b, pp.s
    g, f = _bail_frame(pp, side)
    nl = f.to_3x3().inverted() @ n  # the normal in the bar's frame

    def build():
        sides = 5 if b.detail else 3
        b.tube_path([(-0.06 * s, 0.0, 0.0), (0.06 * s, 0.0, 0.0)], 0.008 * s, part, sides=sides)
        for k in (-1, 1):
            e = Vector((k * 0.055 * s, 0.0, 0.0))
            far = (f.inverted() @ back - e).dot(nl)
            b.tube_path([tuple(e), tuple(e + nl * far)], 0.007 * s, part, sides=sides)
    pp.piece("hand_" + side, f, build)


@A.makes("cloth", "food", "reed", "fire", "hide", "wool", "straw")
def prop(pp):
    """The card's prop on its bone (STYL-POSTACI ch. 4 and 6)."""
    name = pp.card["prop"]
    b, s, fig = pp.b, pp.s, pp.fig
    d = b.detail
    j = pp.joints
    if not name:
        return
    if name == "hydria":
        P.hydria(fig, pp.top + 0.003)
    elif name in ("olive_basket", "orange_basket", "urchin_basket", "ore_basket", "bread_basket"):
        basket(pp, "r", name.split("_")[0])
    elif name == "net_basket":
        basket(pp, "r", "fish")
        g, f = _bail_frame(pp, "l")  # the net, bundled, by its cord in the left hand

        def net():
            _blob(b, (0.0, 0.0, -0.24 * s / A.M), (0, 0, 1), 0.09 * fig.s, 0.14 * fig.s, 0.07 * fig.s, "rope",
                  rings=6, segs=8)
            _bail(b, s, 0.05, -0.12, 0.006, "rope", 5 if d else 3)
        pp.piece("hand_l", f, net)
    elif name == "hip_basket":  # on the left hip under the arm, wide and low
        c = pp.bm((0.285, pp.cy - 0.02, 0.885))

        def build():
            b.lathe(0.0, 0.0, 0.0, [(0.11 * s, 0.0), (0.15 * s, 0.09 * s), (0.135 * s, 0.09 * s),
                                    (0.1 * s, 0.02 * s)], "thatch", sides=14 if d else 6)
            b.lathe(0.0, 0.0, 0.065 * s, [(0.13 * s, 0.0), (0.08 * s, 0.035 * s), (0.0, 0.045 * s)], "onion",
                    sides=12 if d else 5, shape=lambda a: 1.0 + 0.06 * math.sin(5 * a))
        pp.piece("pelvis", Matrix.Translation(c), build, mean=False)
    elif name == "strigil":  # the athlete's oil flask and scraper hanging at the right hip
        c = pp.bm((-0.215, pp.cy, 0.9))

        def build():
            b.lathe(0.0, 0.0, -0.07 * s, [(0.0, 0.0), (0.035 * s, 0.03 * s), (0.032 * s, 0.05 * s),
                                          (0.012 * s, 0.065 * s), (0.016 * s, 0.075 * s), (0.0, 0.078 * s)],
                    "orange_clay", sides=10 if d else 5)
            b.tube_path([(0.04 * s, 0.0, 0.02 * s), (0.05 * s, 0.0, -0.12 * s), (0.02 * s, 0.0, -0.2 * s)],
                        0.008 * s, "bronze", sides=5 if d else 3)
        pp.piece("pelvis", Matrix.Translation(c), build, mean=False)
    elif name in ("staff", "staff_bag", "rod", "stick", "crook"):
        length = {"staff": 1.55, "staff_bag": 1.5, "rod": 1.2, "stick": 1.3, "crook": 1.5}[name]
        _pole(pp, "r", length * 0.6, length * 0.4, 0.014 if name != "rod" else 0.011,
              "wood" if name != "staff" else "dark_wood", top={"staff": "knob", "crook": "hook"}.get(name))
        if name == "staff_bag":  # the herb bag on a strap at the left hip
            c = pp.bm((0.2, pp.cy - 0.03, 0.88))
            pp.piece("pelvis", Matrix.Translation(c), lambda: _blob(b, (0.0, 0.0, 0.0), (0, 0, 1), 0.05 * fig.s,
                                                                    0.08 * fig.s, 0.035 * fig.s, "hide"),
                     mean=False)
    elif name == "spear_torch":
        _pole(pp, "r", 1.0, 1.0, 0.014, "wood", top="point")
        _pole(pp, "l", 0.2, 0.25, 0.016, "dark_wood", top="flame", tilt=_forearm(pp, "l") * 0.3 + Vector((0, 0, 1)))
    elif name in ("spear_shield", "spear_small_shield"):
        big = name == "spear_shield"
        _pole(pp, "r", 1.0, 1.25 if big else 1.0, 0.015, "wood", top="point")
        _shield_grip(pp, "l", *_disc(pp, "lowerarm_l", 0.45 if big else 0.3, "bronze" if big else "hide",
                                     rim="bronze", boss="bronze"))
    elif name == "club_wicker":
        _along_forearm(pp, "r", lambda: b.tube_path([(0.0, 0.0, -0.08 * s), (0.0, 0.0, 0.5 * s)],
                                                    lambda t: (0.015 + 0.03 * t * t) * s, "dark_wood", sides=7 if d else 4))
        _shield_grip(pp, "l", *_disc(pp, "lowerarm_l", 0.34, "thatch"), part="thatch")
    elif name == "club":
        _along_forearm(pp, "r", lambda: b.tube_path([(0.0, 0.0, -0.08 * s), (0.0, 0.0, 0.55 * s)],
                                                    lambda t: (0.015 + 0.032 * t * t) * s, "dark_wood", sides=7 if d else 4))
    elif name == "hammer_chisel":
        def hammer():
            b.tube_path([(0.0, 0.0, -0.06 * s), (0.0, 0.0, 0.3 * s)], 0.014 * s, "wood", sides=6 if d else 3)
            b.tube_path([(-0.06 * s, 0.0, 0.3 * s), (0.06 * s, 0.0, 0.3 * s)], 0.028 * s, "iron", sides=6 if d else 4)
        _along_forearm(pp, "r", hammer)
        _along_forearm(pp, "l", lambda: b.tube_path([(0.0, 0.0, -0.05 * s), (0.0, 0.0, 0.16 * s)],
                                                    lambda t: (0.009 - 0.005 * t) * s, "iron", sides=5 if d else 3))
    elif name == "shield_spears":  # a shield hanging from the left hand, three spears upright in the right
        g, f = _hang_grip(pp, "l")
        out = Vector((0.0, 1.0, 0.0))

        def shield():
            b.lathe(0.0, 0.0, 0.0, [(0.33 * s, 0.0), (0.34 * s, 0.012 * s), (0.3 * s, 0.025 * s), (0.0, 0.04 * s)],
                    "bronze", sides=20 if d else 8)
        pp.piece("hand_l", _frame(g + Vector((0.0, -0.006 * s, -0.335 * s)), out, (0.0, 0.0, 1.0)), shield)  # its rim
        for k, dx in enumerate((-0.04, 0.0, 0.04)):
            gg, _ = _hang_grip(pp, "r")

            def spear(dx=dx):
                b.tube_path([(dx * s, 0.0, -0.6 * s), (dx * s, 0.0, 1.3 * s)], 0.012 * s, "wood", sides=5 if d else 3)
                b.lathe(dx * s, 0.0, 1.3 * s, [(0.02 * s, 0.0), (0.03 * s, 0.05 * s), (0.0, 0.18 * s)], "bronze",
                        sides=5 if d else 3)
            pp.piece("hand_r", _frame(gg, (0.0, 0.0, 1.0)), spear)
    elif name == "toolbox":
        g, f = _hang_grip(pp, "r")

        def build():
            b.box(-0.2 * s, -0.075 * s, -0.33 * s, 0.4 * s, 0.15 * s, 0.17 * s, "wood")
            b.tube_path([(-0.18 * s, 0.0, -0.16 * s), (-0.18 * s, 0.0, 0.0), (0.18 * s, 0.0, 0.0),
                         (0.18 * s, 0.0, -0.16 * s)], 0.01 * s, "wood", sides=5 if d else 3)
            if d:  # a mallet's handle and a saw's back out of it
                b.tube_path([(0.08 * s, 0.03 * s, -0.2 * s), (0.14 * s, 0.03 * s, -0.08 * s)], 0.01 * s, "dark_wood",
                            sides=5)
                b.box(-0.15 * s, -0.04 * s, -0.17 * s, 0.18 * s, 0.006 * s, 0.05 * s, "iron")
        pp.piece("hand_r", f, build)
    elif name in ("oil_amphora", "wine_jug"):  # the amphora by a cord tied round its neck, the jug by its handle
        g, f = _bail_frame(pp, "r")
        jug = name == "wine_jug"
        prof = ([(0.045, 0.0), (0.06, 0.02), (0.11, 0.12), (0.1, 0.2), (0.045, 0.26), (0.05, 0.3), (0.035, 0.32)]
                if jug else
                [(0.0, 0.0), (0.03, 0.03), (0.1, 0.15), (0.13, 0.3), (0.1, 0.4), (0.04, 0.45), (0.04, 0.52),
                 (0.05, 0.53)])
        hgt = prof[-1][1]

        part = "orange_clay" if not jug else "purple_clay"
        cx = 0.17 if jug else 0.0  # the jug beside the fist, its handle's top through it

        def build():
            z0 = -hgt * s - (0.03 if jug else 0.11) * s
            b.lathe(cx * s, 0.0, z0, [(r * s, h * s) for r, h in prof], part, sides=14 if d else 6,
                    smooth=2 if d else 0)
            if jug:
                b.tube_path([(0.125 * s, 0.0, -0.05 * s), (0.11 * s, 0.0, -0.01 * s), (0.075 * s, 0.0, 0.0),
                             (-0.06 * s, 0.0, 0.0), (-0.085 * s, 0.0, -0.035 * s), (-0.07 * s, 0.0, -0.11 * s),
                             (0.08 * s, 0.0, -0.17 * s)], 0.009 * s, part, sides=5 if d else 3)
                return
            for k in (-1, 1):  # the two handles, and the cord from the neck up to the hand
                b.tube_path([(k * 0.04 * s, 0.0, z0 + (hgt - 0.12) * s), (k * 0.07 * s, 0.0, z0 + (hgt - 0.06) * s),
                             (k * 0.04 * s, 0.0, z0 + (hgt - 0.03) * s)], 0.009 * s, part, sides=5 if d else 3)
            _bail(b, s, 0.042, (z0 / s + hgt - 0.05), 0.009, "rope", 5 if d else 3)
        pp.piece("hand_r", f, build)
    elif name == "wool_bale":  # by the cords tied round it, gathered in the fist
        g, f = _bail_frame(pp, "r")

        def build():
            zc = -0.27
            _blob(b, (0.0, 0.0, zc * s / A.M), (1, 0, 0), 0.12 * fig.s, 0.2 * fig.s, 0.13 * fig.s, "wool",
                  rings=6, segs=8)
            for x in (-0.08, 0.08):
                b.tube_path([(x * s, 0.0, (zc - 0.14) * s), (x * s, 0.13 * s, zc * s), (x * s, 0.0, (zc + 0.14) * s),
                             (x * s, -0.13 * s, zc * s), (x * s, 0.0, (zc - 0.14) * s)], 0.008 * s, "rope",
                            sides=4 if d else 3)
            _bail(b, s, 0.08, zc + 0.135, 0.007, "rope", 5 if d else 3)
        pp.piece("hand_r", f, build)
    elif name == "bridle":  # by the crown strap, across the fist, the cheek straps and the bit hanging
        g, f = _bail_frame(pp, "r")

        def build():
            loop = [(0.06 * s * math.sin(2 * math.pi * k / 10), 0.0,
                     -0.23 * s - 0.15 * s * math.cos(2 * math.pi * k / 10)) for k in range(11)]
            b.tube_path(loop, 0.007 * s, "hide", sides=4 if d else 3)
            _bail(b, s, 0.08, -0.085, 0.009, "hide", 6 if d else 3)
            b.tube_path([(0.0, 0.0, -0.08 * s), (0.02 * s, 0.0, -0.22 * s), (0.0, 0.0, -0.36 * s)], 0.007 * s, "hide",
                        sides=4 if d else 3)
            b.tube_path([(0.0, -0.06 * s, -0.34 * s), (0.0, 0.06 * s, -0.34 * s)], 0.008 * s, "bronze",
                        sides=5 if d else 3)
        pp.piece("hand_r", f, build)
    elif name in ("scroll", "scrolls"):  # held out in the left fist, one roll through it or a tied bundle by its cord
        g, f = _bail_frame(pp, "l")

        def build():
            if name == "scroll":
                b.tube_path([(-0.14 * s, 0.0, 0.0), (0.14 * s, 0.0, 0.0)], 0.016 * s, "papyrus", sides=8 if d else 4)
                return
            for k, (y, z) in enumerate(((-0.025, -0.125), (0.025, -0.125), (0.0, -0.085))):
                b.tube_path([(-0.14 * s, y * s, z * s), (0.14 * s, y * s, z * s)], 0.022 * s, "papyrus",
                            sides=8 if d else 4)
            _bail(b, s, 0.06, -0.085, 0.006, "rope", 5 if d else 3)
        pp.piece("hand_l", f, build)
    elif name in ("phiale", "tablet", "tablets"):  # held out on the open left hand
        g, _ = _hang_grip(pp, "l")
        a = _forearm(pp, "l")
        up = Vector((0.0, 0.0, 1.0))

        def build():
            if name == "phiale":
                b.lathe(0.0, 0.0, 0.0, [(0.0, 0.0), (0.06 * s, 0.006 * s), (0.11 * s, 0.03 * s), (0.105 * s, 0.032 * s),
                                        (0.05 * s, 0.012 * s), (0.0, 0.016 * s)], "gilt_bronze", sides=16 if d else 6)
            else:
                n = 1 if name == "tablet" else 3
                for k in range(n):
                    b.box(-0.09 * s, -0.065 * s, (0.012 + 0.022 * k) * s, 0.18 * s, 0.13 * s, 0.02 * s, "wood")
                    if d:
                        b.box(-0.075 * s, -0.05 * s, (0.031 + 0.022 * k) * s, 0.15 * s, 0.1 * s, 0.002 * s,
                              "black_paint")  # the dark wax, a coat in the frame
        pp.piece("hand_l", _frame(g, up, (a.x, a.y, 0.0)), build)
    elif name == "mask":  # in the right hand at the side by its cord, its face out
        import bo_drama
        g, f = _bail_frame(pp, "r")

        def build():
            # facing south (bm -y): the figure's right, outwards
            detail, b.detail = b.detail, False  # the mask's plain face: its features cost 1 000-1 400 triangles
            bo_drama.mask(b, 0.0, -0.03 * fig.s, -0.27 * fig.s, ("tragic", "comic", "satyr")[pp.card["k"] % 3],
                          s=fig.s, part="linen", stage=A.WALLS)
            b.detail = detail
            _bail(b, s, 0.06, -0.15, 0.005, "rope", 5 if d else 3)
        pp.piece("hand_r", f, build)
    elif name == "discus":
        g, _ = _hang_grip(pp, "r")
        a = _forearm(pp, "r")
        n = a.cross(Vector((0.0, 0.0, 1.0)))
        if n.length < 1e-3:
            n = Vector((0.0, 1.0, 0.0))
        pp.piece("hand_r", _frame(g + a * 0.055 * s + n * 0.004 * s, n, a), lambda: b.lathe(
            0.0, 0.0, -0.022 * s, [(0.0, 0.0), (0.08 * s, 0.006 * s), (0.11 * s, 0.022 * s), (0.08 * s, 0.038 * s),
                                   (0.0, 0.044 * s)], "bronze", sides=16 if d else 6))
    elif name in ("pickaxe", "axe", "bundle"):  # over the right shoulder, the hand at its front
        g, _ = _hang_grip(pp, "r")
        sh = pp.posed("upperarm_r", j["upperarm_r"][0]) + Vector((0.0, 0.0, 0.07 * s))
        along = (sh - g).normalized()
        length = (sh - g).length / s
        f = _frame(g, along, (0.0, 0.0, 1.0))

        def build():
            tail = length + (0.35 if name != "bundle" else 0.45)
            b.tube_path([(0.0, 0.0, -0.08 * s), (0.0, 0.0, tail * s)], 0.016 * s, "wood", sides=6 if d else 3)
            if name == "pickaxe":
                b.tube_path([(-0.22 * s, 0.0, tail * s - 0.02 * s), (0.0, 0.0, tail * s + 0.04 * s),
                             (0.22 * s, 0.0, tail * s - 0.02 * s)], lambda t: (0.006 + 0.016 * math.sin(math.pi * t)) * s,
                            "iron", sides=5 if d else 3)
            elif name == "axe":
                b.box(0.0, -0.03 * s, tail * s - 0.12 * s, 0.14 * s, 0.02 * s, 0.1 * s, "iron")
            else:
                _blob(b, (0.0, 0.0, (tail - 0.06) * s / A.M), (0, 0, 1), 0.14 * fig.s, 0.14 * fig.s, 0.12 * fig.s,
                      pp.card["colours"][1], rings=6, segs=8)
        pp.piece("hand_r" if pp.card["role"] in WORK else "spine_03", f, build)  # the hand swings it at work
    elif name == "shoulder_amphora":
        g, _ = _hang_grip(pp, "r")  # on the shoulder, the hand round its near handle, the neck forward
        sh = pp.posed("upperarm_r", j["upperarm_r"][0])
        along = _hole(pp, "r")
        if (sh - g).dot(along) > 0:
            along = -along
        f = _frame(Vector((0.0, 0.0, 0.0)), along, (0.0, 0.0, 1.0))
        y = f.col[1].xyz
        k = 1 if y.z < 0 else -1  # the jar's axis above the handle in the hand
        f = _frame(g - along * 0.47 * s - y * k * 0.095 * s, along, (0.0, 0.0, 1.0))
        prof = [(0.0, 0.0), (0.035, 0.035), (0.11, 0.17), (0.125, 0.3), (0.085, 0.43), (0.04, 0.48), (0.04, 0.56),
                (0.05, 0.57)]

        def build():
            b.lathe(0.0, 0.0, 0.0, [(r * s, h * s) for r, h in prof], "orange_clay", sides=14 if d else 6,
                    smooth=2 if d else 0)
            for kk in (-1, 1):
                b.tube_path([(0.0, kk * 0.04 * s, 0.53 * s), (0.0, kk * 0.095 * s, 0.51 * s),
                             (0.0, kk * 0.095 * s, 0.43 * s), (0.0, kk * 0.075 * s, 0.39 * s)],
                            0.012 * s, "orange_clay", sides=5 if d else 3)
        pp.piece("hand_r", f, build)
    elif name == "javelin":
        fwd = Vector((0.45, 0.0, 0.9))
        _pole(pp, "r", 0.8, 0.8, 0.011, "wood", top="point", tilt=fwd)
    elif name == "armillary":  # held up on its stand in the right hand
        g, f = _hang_grip(pp, "r")

        def build():
            b.tube_path([(0.0, 0.0, -0.06 * s), (0.0, 0.0, 0.08 * s)], 0.012 * s, "bronze", sides=6 if d else 3)
            c = 0.2 * s
            n = 16 if d else 8
            for ax in ("x", "y", "z"):
                pts = []
                for k in range(n + 1):
                    a = 2 * math.pi * k / n
                    u, v = 0.11 * s * math.cos(a), 0.11 * s * math.sin(a)
                    pts.append({"x": (0.0, u, c + v), "y": (u, 0.0, c + v), "z": (u, v, c)}[ax])
                b.tube_path(pts, 0.006 * s, "bronze", sides=4 if d else 3, caps=False)
            b.lathe(0.0, 0.0, c - 0.025 * s, [(0.0, 0.0), (0.025 * s, 0.025 * s), (0.0, 0.05 * s)], "gilt_bronze",
                    sides=8 if d else 4)
        pp.piece("hand_r", f, build)
    elif name == "gear":
        g, _ = _hang_grip(pp, "r")
        f = _frame(g + Vector((0.0, 0.0, -0.15 * s)), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        pp.piece("hand_r", f, lambda: b.lathe(0.0, 0.0, -0.015 * s, [(0.03 * s, 0.0), (0.15 * s, 0.0),
                                                                     (0.15 * s, 0.03 * s), (0.03 * s, 0.03 * s)],
                                              "bronze", sides=48 if d else 12,
                                              shape=lambda a: 1.0 + (0.13 if math.sin(12 * a) > 0 else 0.0)))
    elif name == "wheel":  # a chariot wheel held by its rim at the right side
        g, _ = _hang_grip(pp, "r")
        r = min(0.31, g.z / s - 0.05)
        f = _frame(g + Vector((0.0, -0.02 * s, -r * s)), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0))
        n = 20 if d else 8

        def build():
            rim = [(r * s * math.cos(2 * math.pi * k / n), r * s * math.sin(2 * math.pi * k / n), 0.0)
                   for k in range(n + 1)]
            b.tube_path(rim, 0.02 * s, "wood", sides=6 if d else 3, caps=False)
            b.lathe(0.0, 0.0, -0.08 * s, [(0.05 * s, 0.0), (0.05 * s, 0.16 * s)], "dark_wood", sides=8 if d else 4)
            for k in range(6):
                a = math.pi * k / 3
                b.tube_path([(0.04 * s * math.cos(a), 0.04 * s * math.sin(a), 0.0),
                             ((r - 0.02) * s * math.cos(a), (r - 0.02) * s * math.sin(a), 0.0)], 0.012 * s, "wood",
                            sides=4 if d else 3)
        pp.piece("hand_r", f, build)
    elif name == "bow_quiver":
        g, _ = _hang_grip(pp, "l")

        def bow():
            pts = [(0.06 * s * math.sin(math.pi * k / 8) - 0.06 * s, 0.0, (-0.55 + 1.1 * k / 8) * s) for k in range(9)]
            b.tube_path(pts, lambda t: (0.008 + 0.006 * math.sin(math.pi * t)) * s, "dark_wood", sides=5 if d else 3)
            b.tube_path([(-0.06 * s, 0.0, -0.55 * s), (-0.06 * s, 0.0, 0.55 * s)], 0.002 * s, "rope", sides=3)
        pp.piece("hand_l", _frame(g, (0.0, 0.0, 1.0)), bow)
        c = pp.bm((-0.02, 0.2 + pp.cy, 1.22 if pp.sex == "m" else 1.18))
        f = _frame(c, pp.fig.to_bm().to_3x3() @ Vector((-0.35, 0.0, 0.94)))

        def quiver():
            b.lathe(0.0, 0.0, -0.3 * s, [(0.045 * s, 0.0), (0.05 * s, 0.5 * s), (0.04 * s, 0.5 * s)], "hide",
                    sides=10 if d else 4)
            if d:
                for k in range(4):
                    a = 2 * math.pi * k / 4
                    b.tube_path([(0.02 * s * math.cos(a), 0.02 * s * math.sin(a), 0.15 * s),
                                 (0.02 * s * math.cos(a), 0.02 * s * math.sin(a), 0.3 * s)], 0.004 * s, "wood",
                                sides=3)
                    b.lathe(0.02 * s * math.cos(a), 0.02 * s * math.sin(a), 0.3 * s,
                            [(0.012 * s, 0.0), (0.0, 0.05 * s)], "linen", sides=3)  # the fletching
        pp.piece("spine_03", f, quiver, mean=False)
    else:
        raise ValueError("no prop %r" % name)


def build(b, card):
    """The model of a card (bo_people_gen.person)."""
    pp = Person(b, card)
    fig = pp.fig
    P.ubc_body(fig, pp.verts, pp.tris, pp.skin, skin_part=card["skin"], hair_part=card["hair"], head_dz=pp.dz)
    clothes(pp)
    hair(pp)
    headwear(pp)
    seconds, pose, k = P._ubc_pose(fig, pp.joints, bend=card["bend"])
    reach = None
    if card["prop"] in STEADY_ON:  # the steadying hand stays on the thing: where it is on average in the walk, moved
        side, bone, off = STEADY_ON[card["prop"]]
        at, turn = P.reach_ref(pose, seconds, side, bone)
        reach = (side, bone, at + Vector(off), turn)
        seconds, pose, k = P._ubc_pose(fig, pp.joints, bend=card["bend"], reach=reach)
    pp.pose, pp.seconds = pose, seconds
    first_face = len(b.bm.faces)
    prop(pp)
    b.bm.faces.ensure_lookup_table()
    held = {}  # the prop's faces by loop group (bo_grips): its points at rest and its polygons
    for f in b.bm.faces[first_face:]:
        g = int(round(f.loops[0][b.pivot].uv[0]))
        if g not in fig.groups.values():
            continue
        pts, polys, at = held.setdefault(g, ([], [], {}))
        idx = []
        for v in f.verts:
            if v not in at:
                at[v] = len(pts)
                pts.append(v.co.copy())
            idx.append(at[v])
        polys.append(idx)
    s = pp.s
    b.prop(card["model"][len("walker_"):], MIDDLE[0] - 0.55, MIDDLE[1] - 0.55, 0.0, MIDDLE[0] + 0.55,
           MIDDLE[1] + 0.55, 2.9 * s)
    tris = sum(len(f.verts) - 2 for f in b.bm.faces)
    budget = BUDGET[b.detail]
    if tris > budget:  # STYL-POSTACI ch. 9 point 8
        raise ValueError("%s: %d triangles, the budget is %d (STYL-POSTACI ch. 9 point 8)" % (b.name, tris, budget))
    # The loop: the walk (n frames) and its first frame again, then the idle (m frames) and its first frame again;
    # each part plays inside its own frames, so the mix of two frames never crosses from one into the other.
    walk_clip = fig.clip
    fig.clip = _clip(pp.idle_file, pp.hold, pp.hold_frame, turns_of=walk_clip,  # the held arm as in the walk
                     world=PROP_HOLD.get(card["prop"]) == "staff_r")  # a staff upright
    idle_seconds, idle_pose, _ = P._ubc_pose(fig, pp.joints, bend=card["bend"], reach=reach)
    work = WORK.get(card["role"])
    if work:  # the stroke at the target, made on the idle (its legs), the tool in the hands
        fig.clip = _clip(pp.idle_file, None, "Spine2", work=work)
        work_seconds, work_pose, _ = P._ubc_pose(fig, pp.joints, bend=card["bend"])
        fig.clip = walk_clip
        r = int(round(work_seconds * LOOP_FPS / WORK_STEP))  # the whole clip: the idle's legs come round too
    fig.clip = walk_clip
    n = int(round(seconds * LOOP_FPS))
    m = int(round(idle_seconds * LOOP_FPS / IDLE_STEP))

    def parts(t):
        f = int(round(t * LOOP_FPS))
        if f < n:
            return pose(f / LOOP_FPS)
        if f == n:
            return pose(0.0)
        if f <= n + m + 1:
            return idle_pose(((f - n - 1) % m) * IDLE_STEP / LOOP_FPS)
        return work_pose(((f - n - m - 2) % r) * WORK_STEP / LOOP_FPS)  # the work, its first frame again last

    total = n + m + 2 + (r + 1 if work else 0)
    b.loop_anim = (total / LOOP_FPS, parts)
    b.walk_frames, b.idle_at, b.idle, b.idle_frames = n, (n + 1) / LOOP_FPS, m * IDLE_STEP / LOOP_FPS, m
    if work:
        b.work_at, b.work, b.work_frames = (n + m + 2) / LOOP_FPS, r * WORK_STEP / LOOP_FPS, r
    b.loop_allow = (card["model"][len("walker_"):],)
    if b.detail and held:  # the grip over the loop (STYL-POSTACI ch. 6), printed and kept for grips.py
        import bo_grips as G
        grasp = {sd: H.TASKS[task[0]] for sd, task in pp.hands.items()}
        b.grips = G.measure(pp, fig.hand_rest, [(g, pts, polys) for g, (pts, polys, _) in sorted(held.items())],
                            fists="".join(sd for sd in "lr" if grasp[sd] in H.CLOSED),
                            rests="".join(sd for sd in "lr" if grasp[sd] in ("support", "palm")))
        for rec in b.grips:  # a hand holding a piece has a task for it (STYL-POSTACI ch. 6 point 10)
            rec["task"] = pp.hands[rec["side"]][0]
        b.grip_person = pp  # for grips.py's close-ups (bo_grips.shot)
        b.grip_faces = [f for f in b.bm.faces[first_face:]]
        for rec in b.grips:
            print(G.line(b.name, card["prop"], rec))
    b.animation = ("Mixamo, %s (S-015): przeniesiona na szkielet Quaternius UBC (S-016), wypieczona do pętli; ciało "
                   "Quaternius UBC (S-016, CC0); surowe pliki poza repo (R-017); karta z generatora postaci "
                   "(bo_people_gen.py); postój: %s%s" % (CLIP_NAMES[pp.clip_file], CLIP_NAMES[pp.idle_file],
                                                       "; praca: własny zamach (bo_person.SWINGS %s) na nogach postoju"
                                                       % work[0] if work else ""))
    b.stride = fig.clip.stride * k * fig.s * A.M
    b.cycle = seconds
    print("WALKER", b.name, "cycle %.3f s, stride %.3f tiles, idle %.3f s%s" % (
        seconds, b.stride, b.idle, ", work %.3f s" % b.work if work else ""))


def note(card):
    """The model's note for provenance.json: who it is."""
    return "%s (spacerujący `%s`): %s" % (card["name"], card["role"], card["story"])
