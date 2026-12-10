"""Hermes in flight, a bronze statue in full detail (owner 2026-11-30: "jeden posąg w detalu"; the pose of the
flying messenger after the owner's photograph of a bronze replica: standing on the toes of his left foot on the
breath of a wind's head, the right leg bent back, the right arm raised pointing to the sky, the head turned up to
it, the caduceus in the left hand; the winged cap, wings at his ankles; a round plinth).

The body is modelled as the sculptor would build it in clay, mass by mass: each muscle a metaball element (an
ellipsoid or a capsule) on the figure's skeleton, the masses melting into one surface (Blender's metaballs), the
surface then reduced to the budget (Decimate) and laid into the Builder's mesh shaded smooth. Hair, cap, wings,
caduceus, plinth are built with the usual primitives. Units: metres at life size (1.75 m to the crown), scaled by
`s`; the local frame (r, f, u): r towards the figure's right, f forward, u up; `yaw` turns the figure about its
foot from facing south (+y).
"""
import math

import bo_asset as A
import bo_sculpt as K
from bo_detail import t

SURF = 0.571  # a lone metaball's surface radius per its radius (threshold 0.6, stiffness 2; measured)


class Frame:
    """Local figure coordinates (r, f, u) to plot metres (x east, y south, z up)."""

    def __init__(self, x, y, z, s, yaw):
        self.x, self.y, self.z, self.s = x, y, z, s
        self.F = (math.sin(yaw), math.cos(yaw))
        self.R = (-math.cos(yaw), math.sin(yaw))

    def __call__(self, p):
        r, f, u = p
        s = self.s
        return (self.x + s * (r * self.R[0] + f * self.F[0]), self.y + s * (r * self.R[1] + f * self.F[1]),
                self.z + s * u)

    def vec(self, d):
        r, f, u = d
        return (r * self.R[0] + f * self.F[0], r * self.R[1] + f * self.F[1], u)


def _sub(a, b):
    return tuple(a[i] - b[i] for i in range(3))


def _add(a, b, k=1.0):
    return tuple(a[i] + k * b[i] for i in range(3))


def _lerp(a, b, f):
    return tuple(a[i] + (b[i] - a[i]) * f for i in range(3))


def _len(a):
    return math.sqrt(sum(c * c for c in a))


def _norm(a):
    n = _len(a)
    return tuple(c / n for c in a)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


class Clay:
    """Metaball masses in plot metres, later one surface."""

    def __init__(self, fr):
        self.fr = fr
        self.items = []  # (kind, centre, sizes, x-axis, y-axis, negative)

    def ball(self, c, r, neg=False):
        self.items.append(("BALL", self.fr(c), (r * self.fr.s,) * 3, None, None, neg))

    def cap(self, a, b, r, neg=False):
        """A capsule from a to b (local), its surface radius r (m)."""
        pa, pb = self.fr(a), self.fr(b)
        d = _sub(pb, pa)
        self.items.append(("CAPSULE", _lerp(pa, pb, 0.5), (_len(d) / 2, r * self.fr.s, r * self.fr.s), _norm(d), None, neg))

    def ell(self, c, sx, sy, sz, ax=None, ay=None, neg=False):
        """An ellipsoid of semi-axes sx, sy, sz (m) along ax, ay and their cross (local directions; default r, f)."""
        ax = _norm(self.fr.vec(ax or (1, 0, 0)))
        ay = self.fr.vec(ay or (0, 1, 0))
        ay = _norm(_sub(ay, tuple(ax[i] * sum(ax[j] * ay[j] for j in range(3)) for i in range(3))))
        s = self.fr.s
        self.items.append(("ELLIPSOID", self.fr(c), (sx * s, sy * s, sz * s), ax, ay, neg))

    def surface(self, b, part, tint, resolution, target_tris, cuts=()):
        """The masses as one mesh: metaballs evaluated, decimated to `target_tris`, laid into the Builder (tiles,
        y flipped) shaded smooth. `cuts`: (point, normal) planes in plot metres; everything on the normal's side is
        cut away and the cut closed flat (a socket where a part will be joined), its faces flat-shaded."""
        import bpy
        import bmesh
        from mathutils import Matrix, Quaternion, Vector
        mb = bpy.data.metaballs.new("clay")
        mb.resolution = t(resolution)
        mb.render_resolution = t(resolution)
        mb.threshold = 0.6
        for kind, c, sz, ax, ay, neg in self.items:
            e = mb.elements.new()
            e.type = kind
            e.co = (t(c[0]), -t(c[1]), t(c[2]))
            e.stiffness = 2.0
            e.use_negative = neg
            if kind == "BALL":
                e.radius = t(sz[0]) / SURF
            elif kind == "CAPSULE":
                e.radius = t(sz[1]) / SURF
                e.size_x = t(sz[0])
                d = Vector((ax[0], -ax[1], ax[2]))
                e.rotation = Vector((1, 0, 0)).rotation_difference(d)
            else:  # an ellipsoid: unit radius scaled per axis, turned to its axes
                e.radius = 1.0 / SURF
                e.size_x, e.size_y, e.size_z = t(sz[0]), t(sz[1]), t(sz[2])
                X = Vector((ax[0], -ax[1], ax[2]))
                Y = Vector((ay[0], -ay[1], ay[2]))
                Z = X.cross(Y)
                e.rotation = Matrix((X, Y, Z)).transposed().to_quaternion()
        ob = bpy.data.objects.new("clay", mb)
        bpy.context.scene.collection.objects.link(ob)
        dg = bpy.context.evaluated_depsgraph_get()
        me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
        bpy.data.objects.remove(ob)
        bpy.data.metaballs.remove(mb)
        tmp = bpy.data.objects.new("clay mesh", me)
        bpy.context.scene.collection.objects.link(tmp)
        tris = sum(len(p.vertices) - 2 for p in me.polygons)
        if tris > target_tris:
            mod = tmp.modifiers.new("dec", "DECIMATE")
            mod.ratio = target_tris / tris
            dg = bpy.context.evaluated_depsgraph_get()
            me2 = bpy.data.meshes.new_from_object(tmp.evaluated_get(dg))
        else:
            me2 = me
        src = bmesh.new()
        src.from_mesh(me2)
        bpy.data.objects.remove(tmp)
        caps = set()
        for pnt, nrm in cuts:
            co = Vector((t(pnt[0]), -t(pnt[1]), t(pnt[2])))
            no = Vector((nrm[0], -nrm[1], nrm[2])).normalized()
            geom = src.verts[:] + src.edges[:] + src.faces[:]
            res = bmesh.ops.bisect_plane(src, geom=geom, plane_co=co, plane_no=no, clear_outer=True)
            cut_edges = [e for e in res["geom_cut"] if isinstance(e, bmesh.types.BMEdge)]
            if cut_edges:
                filled = bmesh.ops.holes_fill(src, edges=cut_edges, sides=0)
                for f in filled["faces"]:
                    caps.add(f)
                bmesh.ops.triangulate(src, faces=list(filled["faces"]))
        vmap = {v: b.bm.verts.new(v.co) for v in src.verts}
        faces, flat = [], []
        for f in src.faces:
            try:
                nf = b.bm.faces.new([vmap[v] for v in f.verts])
            except ValueError:
                continue
            (flat if f in caps else faces).append(nf)
        src.free()
        b._tag(faces + flat, part, 0.9, False, False, A.STILL, (0, 0), tint)
        b.smooth.update(faces)
        return faces


# The skeleton (local metres, life size): the pose of the flying messenger.
J = dict(
    pelvis=(0.0, 0.0, 0.95), waist=(0.0, 0.015, 1.1), chest=(0.0, 0.01, 1.3), neck=(0.0, 0.0, 1.47),
    head=(0.025, 0.03, 1.685),  # its middle over a full neck (owner 2026-11-30: "popraw głowę")
    hipL=(-0.09, 0.0, 0.92), kneeL=(-0.075, 0.035, 0.5), ankleL=(-0.065, -0.005, 0.11),
    heelL=(-0.06, -0.055, 0.075), ballL=(-0.06, 0.085, 0.018), toeL=(-0.06, 0.135, 0.012),
    hipR=(0.09, -0.01, 0.94), kneeR=(0.11, 0.17, 0.6), ankleR=(0.14, -0.22, 0.66),
    shR=(0.2, 0.0, 1.49), elbowR=(0.25, 0.07, 1.77), wristR=(0.215, 0.12, 2.02),  # the elbow a little bent, the
    # forearm leaning in over the head as in the photograph
    shL=(-0.2, 0.0, 1.43), elbowL=(-0.235, -0.06, 1.18), wristL=(-0.255, 0.12, 1.07),
)


def _limb(c, a, b, r0, r1):
    """A limb from a to b tapering from r0 to r1: six short capsules along it (fewer show as beads)."""
    for k in range(6):
        f0, f1 = k / 6, (k + 1) / 6
        c.cap(_lerp(a, b, f0), _lerp(a, b, f1), r0 + (r1 - r0) * (f0 + f1) / 2)


def _muscle(c, a, b, at, off, sx, sy, sz, side=(1, 0, 0)):
    """A muscle's belly along the bone a-b at share `at`, pushed off it by `off` (local), semi-axes along the bone
    sz, across sx, sy."""
    axis = _norm(_sub(b, a))
    cen = _add(_lerp(a, b, at), off)
    ax = _norm(_cross(side, axis)) if abs(sum(side[i] * axis[i] for i in range(3))) < 0.95 else (0, 1, 0)
    ay = _cross(axis, ax)
    # ell's axes: x = ax (across), y = ay, z = their cross (the bone)
    c.ell(cen, sx, sy, sz, ax=ax, ay=ay)


UNFINISHED = {"on": False}
SOCKETS = []  # (centre, axis, radius) of the unfinished statue's cut sockets, plot metres  # the statue still being made: no head, no right arm (they are cast apart)


def body(c):
    j = J
    unf = UNFINISHED["on"]
    # The trunk: pelvis, belly, ribcage, the muscles over them.
    c.ell((0.0, -0.005, 0.97), 0.14, 0.095, 0.1)
    for sd in (-1, 1):
        c.ell((sd * 0.068, -0.075, 0.895), 0.082, 0.078, 0.1)  # the glutes, round
        c.ell((sd * 0.112, 0.01, 1.07), 0.035, 0.07, 0.085)  # the obliques over the hips
        c.ell((sd * 0.072, 0.065, 1.345), 0.083, 0.035, 0.06, ax=(1, 0, -0.15))  # the pectorals
        c.ell((sd * 0.125, -0.035, 1.25), 0.035, 0.065, 0.12)  # the lats
        c.ell((sd * 0.065, -0.075, 1.32), 0.06, 0.035, 0.11)  # the back's muscles by the blades
    c.ell((0.0, 0.02, 1.13), 0.118, 0.082, 0.12)  # the belly
    for row, uu in enumerate((1.04, 1.11, 1.18)):  # the rectus in its blocks
        for sd in (-1, 1):
            c.ell((sd * 0.035, 0.083, uu), 0.03, 0.016, 0.03)
    c.ell((0.0, 0.0, 1.3), 0.142, 0.098, 0.15)  # the ribcage
    for sd in (-1, 1):
        c.ell((sd * 0.075, -0.085, 1.37), 0.055, 0.025, 0.07, ax=(1, 0, 0.3 * sd))  # the shoulder blades
        c.ell((sd * 0.04, -0.075, 1.1), 0.035, 0.035, 0.11)  # the muscles either side of the spine, low
    c.cap((0.0, -0.118, 1.02), (0.0, -0.113, 1.4), 0.014, neg=True)  # the groove of the spine
    # The shoulders (owner 2026-11-30: "popraw barki"): broad, the trapezius sloping from the neck to each
    # shoulder (the right one raised with the arm), the collarbones standing out over the chest, the deltoids
    # capping the shoulders (in the arms' loop), the hollow under each collarbone.
    for sd, top in ((-1, 1.44), (1, 1.5)):
        c.cap((0.0, -0.025, 1.53), (sd * 0.17, -0.02, top), 0.04)  # the trapezius
        c.cap((sd * 0.015, 0.055, 1.455), (sd * 0.17, 0.025, top - 0.005), 0.0135)  # the collarbone
        c.cap((sd * 0.04, -0.005, 1.6), (sd * 0.018, 0.045, 1.47), 0.021)  # the sterno-mastoid
    c.ell((0.165, 0.01, 1.41), 0.055, 0.07, 0.1, ax=(1, 0, 0.5))  # the armpit under the raised arm: the
    c.cap((0.07, 0.06, 1.36), (0.2, 0.03, 1.53), 0.03)  # pectoral's fold drawn up to the arm
    c.cap((0.12, -0.045, 1.25), (0.19, -0.025, 1.5), 0.036)  # and the lat's fold behind it
    c.ell((-0.135, -0.005, 1.33), 0.05, 0.065, 0.11)  # the left side of the chest under the lowered arm
    c.cap((0.0, -0.01, 1.44), (0.008, 0.006, 1.63), 0.053)  # the neck, full, rising to the head
    # The standing left leg.
    _limb(c, j["hipL"], j["kneeL"], 0.088, 0.055)
    _muscle(c, j["hipL"], j["kneeL"], 0.4, (0.005, 0.03, 0.0), 0.07, 0.068, 0.18)  # the quadriceps
    _muscle(c, j["hipL"], j["kneeL"], 0.3, (-0.03, 0.0, 0.0), 0.05, 0.06, 0.14)  # the outer thigh
    _muscle(c, j["hipL"], j["kneeL"], 0.72, (0.025, 0.015, 0.0), 0.04, 0.035, 0.07)  # the inner vastus by the knee
    _muscle(c, j["hipL"], j["kneeL"], 0.45, (0.0, -0.035, 0.0), 0.055, 0.05, 0.15)  # the hamstrings
    c.ball(_add(j["kneeL"], (0.0, 0.035, 0.0)), 0.026)  # the kneecap
    _limb(c, j["kneeL"], j["ankleL"], 0.048, 0.032)
    _muscle(c, j["kneeL"], j["ankleL"], 0.27, (0.0, -0.038, 0.0), 0.06, 0.052, 0.12)  # the calf, tensed on the toes
    _muscle(c, j["kneeL"], j["ankleL"], 0.3, (0.0, 0.022, 0.0), 0.025, 0.02, 0.1)  # the shin's muscle
    c.ball(j["ankleL"], 0.034)
    c.cap(j["heelL"], j["ballL"], 0.03)  # the foot's mass; its toes in the fine clay (extremities)
    # The right leg bent back in flight.
    _limb(c, j["hipR"], j["kneeR"], 0.088, 0.055)
    _muscle(c, j["hipR"], j["kneeR"], 0.4, (0.0, 0.03, -0.01), 0.07, 0.068, 0.18)
    _muscle(c, j["hipR"], j["kneeR"], 0.45, (0.0, -0.02, -0.035), 0.055, 0.05, 0.15)
    c.ball(_add(j["kneeR"], (0.0, 0.035, -0.01)), 0.026)
    _limb(c, j["kneeR"], j["ankleR"], 0.048, 0.032)
    _muscle(c, j["kneeR"], j["ankleR"], 0.27, (0.0, 0.0, -0.038), 0.058, 0.05, 0.12)  # the calf, hanging
    c.ball(j["ankleR"], 0.034)
    shin = _norm(_sub(j["ankleR"], j["kneeR"]))
    ballR = _add(_add(j["ankleR"], shin, 0.13), (0.0, 0.0, -0.035))
    ballR = _add(_add(j["ankleR"], shin, 0.11), (0.0, 0.0, 0.06))  # the foot pointed back, the sole up and back
    c.cap(_add(j["ankleR"], (0.0, -0.02, 0.0)), ballR, 0.03)  # its toes in the fine clay
    # The arms (owner 2026-11-30: "popraw prawą rękę"): the deltoid in three heads round the shoulder, the upper
    # arm thick under it, biceps in front and triceps behind with their bellies high, the elbow's bones, the
    # forearm swelling below the elbow and slimming to the wrist.
    for sh, el, wr, raised in ((j["shR"], j["elbowR"], j["wristR"], True), (j["shL"], j["elbowL"], j["wristL"], False)):
        sd = 1 if sh[0] > 0 else -1
        up = _norm(_sub(el, sh))
        if unf and raised:  # the right arm not yet joined: the shoulder's round, the stump of the arm
            c.ell(_add(sh, (0.012, 0.0, -0.01)), 0.055, 0.06, 0.065)
            _limb(c, sh, _add(sh, up, 0.14), 0.055, 0.05)  # cut flat at 7 cm (hermes: cuts)
            continue
        for off in ((0.0, 0.035, 0.0), (sd * 0.025, 0.0, 0.01), (0.0, -0.035, 0.0)):  # front, side and back heads
            c.ell(_add(_add(sh, up, 0.045), off), 0.04, 0.04, 0.07, ax=(1, 0, 0), ay=(0, 1, 0))
        _limb(c, sh, el, 0.052, 0.038)
        front = (0.0, 0.026, 0.0) if not raised else (-0.02, 0.022, 0.0)
        back = (0.0, -0.03, 0.0) if not raised else (0.022, -0.026, 0.0)
        _muscle(c, sh, el, 0.55, front, 0.034, 0.032, 0.11)  # the biceps, long, melting into the arm
        _muscle(c, sh, el, 0.4, back, 0.037, 0.033, 0.13)  # the triceps
        c.ball(el, 0.031)
        c.ball(_add(el, _norm(_cross(up, (0, 1, 0))), -0.02 * sd), 0.018)  # the elbow's knob
        fa = _norm(_sub(wr, el))
        _limb(c, el, wr, 0.043, 0.026)
        _muscle(c, el, wr, 0.22, (sd * 0.013, 0.006, 0.0), 0.042, 0.035, 0.085)  # the forearm's belly
        _muscle(c, el, wr, 0.3, (-sd * 0.012, -0.004, 0.0), 0.032, 0.03, 0.08)  # the inner forearm
    # The hands in the fine clay (extremities).


DIGITS = []  # fingers and toes to draw as smooth tubes (local points, radii): metaballs melt them into mittens


def _finger(c, base, dirs, lengths, r0):
    """A finger or a toe from `base`: phalanges along `dirs` (local directions) of `lengths`, tapering from r0,
    swelling a little at each knuckle; drawn as one smooth tube after the clay (DIGITS), its root sunk in the
    hand's or the foot's clay."""
    pts, rr = [_add(base, _norm(dirs[0]), -r0 * 0.8)], [r0 * 0.95]
    p, r = base, r0
    for d, L in zip(dirs, lengths):
        q = _add(p, _norm(d), L)
        pts += [p, _lerp(p, q, 0.5)]
        rr += [r * 1.06, r * 0.93]
        p, r = q, r * 0.86
    pts.append(p)
    rr.append(r * 0.8)
    DIGITS.append((pts, rr))


def _hand_frame(wr, el, palm_n):
    """A hand's axes at the wrist: a along the forearm, n out of the palm, w across (thumb side by sign)."""
    a = _norm(_sub(wr, el))
    n = _norm(_sub(palm_n, tuple(a[i] * sum(a[k] * palm_n[k] for k in range(3)) for i in range(3))))
    w = _cross(a, n)
    return a, n, w


def extremities(c):
    """Hands and feet with their fingers and toes (owner 2026-11-30: "popraw dłonie i stopy z palcami"), finer
    than the body's clay. Local metres at life size."""
    j = J
    V = lambda a, n, w, ka, kn, kw: tuple(ka * a[i] + kn * n[i] + kw * w[i] for i in range(3))
    # The right hand raised: the palm faces forward, the index finger points to the sky, the other three curled
    # into the palm, the thumb over the middle finger.
    a, n, w = _hand_frame(j["wristR"], j["elbowR"], (0.0, 1.0, 0.0))
    wr = j["wristR"]
    if not UNFINISHED["on"]:  # the right hand (not cast yet on the unfinished statue)
        c.ell(_add(wr, a, 0.048), 0.038, 0.015, 0.046, ax=w, ay=n)  # the palm, flat
        c.ell(_add(_add(wr, a, 0.03), w, -0.026), 0.017, 0.02, 0.026, ax=w, ay=n)  # the ball of the thumb
        for k, (ow, L) in enumerate(((0.024, 0.025), (0.008, 0.027), (-0.008, 0.026), (-0.024, 0.022))):
            base = _add(_add(_add(wr, a, 0.088), w, ow), n, 0.004)
            if k == 0:  # the index finger, straight up
                _finger(c, base, [a, a, a], [0.045, 0.028, 0.022], 0.0105)
            else:  # curled: the first joint forward, then down into the palm
                _finger(c, base, [V(a, n, w, 0.55, 0.83, 0), V(a, n, w, -0.55, 0.83, 0), V(a, n, w, -0.95, -0.15, 0)],
                        [L * 1.05, L * 0.7, L * 0.55], 0.0105 - 0.0006 * k)  # the knuckles a row on top
        _finger(c, _add(_add(wr, a, 0.035), w, -0.034), [V(a, n, w, 0.6, 0.35, 0.72), V(a, n, w, 0.55, 0.65, 0.5)],
                [0.032, 0.026], 0.0105)  # the thumb, over the middle finger
    # The left hand closed round the caduceus' staff: the back of the hand from the wrist to a row of knuckles
    # at the staff, the four fingers wrapped round the staff from there, the thumb round it the other way.
    bot, top = (-0.255, 0.14, 0.93), (-0.335, 0.1, 1.8)
    ax = _norm(_sub(top, bot))
    wl, el = j["wristL"], j["elbowL"]
    fa = _norm(_sub(wl, el))
    tip = _add(wl, fa, 0.085)
    tt = sum((tip[i] - bot[i]) * ax[i] for i in range(3))
    sp = _add(bot, ax, tt)  # the staff's point at the fist
    R = 0.02  # the fingers' axis round the staff
    to_wr = _sub(wl, sp)
    to_wr = _norm(_sub(to_wr, tuple(ax[i] * sum(ax[k] * to_wr[k] for k in range(3)) for i in range(3))))
    knuck = _add(sp, to_wr, R + 0.008)
    acr = _norm(_cross(ax, to_wr))
    hand_n = _norm(_cross(_norm(_sub(knuck, wl)), ax))
    c.ell(_lerp(wl, knuck, 0.55), 0.04, 0.016, 0.042, ax=ax, ay=hand_n)  # the back of the hand
    for k in range(4):
        h = 0.027 - k * 0.018
        c.ball(_add(knuck, ax, h), 0.012)  # the knuckles
        arc = [_add(_add(sp, ax, h), tuple(R * (math.cos(an) * to_wr[i] + math.sin(an) * acr[i]) for i in range(3)))
               for an in (0.0, 1.1, 2.2, 3.2, 4.1)]
        _finger(c, arc[0], [_sub(q, p_) for p_, q in zip(arc, arc[1:])], [_len(_sub(q, p_)) for p_, q in zip(arc, arc[1:])],
                0.0108 - 0.0006 * k)
    th = [_add(_add(sp, ax, 0.045), tuple(R * (math.cos(an) * to_wr[i] - math.sin(an) * acr[i]) for i in range(3)))
          for an in (0.5, 1.6, 2.7, 3.6)]
    _finger(c, _lerp(wl, knuck, 0.3), [_sub(th[0], _lerp(wl, knuck, 0.3))] + [_sub(q, p_) for p_, q in zip(th, th[1:])],
            [_len(_sub(th[0], _lerp(wl, knuck, 0.3)))] + [_len(_sub(q, p_)) for p_, q in zip(th, th[1:])], 0.0115)
    # The feet: the left on its toes on the breath, the right pointed back, its sole up. Five toes each, the big
    # toe the thickest, on the inner side (towards the figure's middle), spread a little.
    for ankle, ball, fwd, down in ((j["ankleL"], j["ballL"], _norm(_sub(j["toeL"], j["heelL"])), (0.0, 0.0, -1.0)),
                                   (j["ankleR"], None, None, None)):
        if ball is None:
            shin = _norm(_sub(j["ankleR"], j["kneeR"]))
            ball = _add(_add(j["ankleR"], shin, 0.11), (0.0, 0.0, 0.06))
            fwd = _norm(_sub(ball, j["ankleR"]))
            down = _norm(_cross(fwd, (1.0, 0.0, 0.0)))
            if down[2] < 0:
                down = tuple(-v for v in down)  # the sole faces up and back: "down" for its toes is up
        inner = 1.0 if ankle[0] < 0 else -1.0  # the figure's middle
        across = _norm(_cross(fwd, down))
        if across[0] * inner < 0:
            across = tuple(-v for v in across)
        c.ell(ball, 0.042, 0.018, 0.03, ax=across, ay=down)  # the ball of the foot
        standing = ankle is j["ankleL"]
        for k, (ow, L, r) in enumerate(((0.03, 0.05, 0.0135), (0.011, 0.045, 0.0098), (-0.005, 0.041, 0.0092),
                                        (-0.02, 0.036, 0.0086), (-0.033, 0.03, 0.008))):
            base = _add(_add(ball, across, ow), fwd, 0.02 - 0.006 * k)
            spread = _norm(_add(fwd, across, 0.06 * (2 - k)))
            dirs = ([_norm(_add(spread, down, 0.12)), _norm(_add(spread, down, -0.05))] if standing  # pressed flat
                    else [spread, _norm(_add(spread, down, 0.35))])  # pointed, curling a little
            _finger(c, base, dirs, [L * 0.55, L * 0.45], r)


# The face's features on the head as bumps (+) and dents (-) of its radius, by direction from the head's middle
# (az: degrees to the right of the face's line, el: degrees up from the eyes' level): (az, el, metres, σaz, σel).
FEATURES = [  # owner 2026-11-30: "popraw twarz": the face of a classical youth, the straight Greek profile
    (0, 6, -0.003, 6, 3),  # the nose's root, a little sunk under the brow
    (0, -3, 0.011, 3.4, 5), (0, -10, 0.02, 3.6, 4), (0, -15, 0.012, 4.2, 2.6),  # the nose's narrow ridge to its tip
    (-6.5, -15, 0.006, 3, 2.4), (6.5, -15, 0.006, 3, 2.4),  # the nostrils' wings
    (0, -19.5, -0.006, 6, 1.6),  # under the nose
    (0, -22, -0.0025, 1.6, 2),  # the groove of the upper lip
    (-4, -24, 0.0055, 4, 2), (4, -24, 0.0055, 4, 2),  # the upper lip's bow
    (0, -27, -0.006, 9, 0.9),  # the lips' parting
    (0, -30, 0.006, 7, 2.2),  # the lower lip, full
    (-11, -27.5, -0.004, 2.5, 2.5), (11, -27.5, -0.004, 2.5, 2.5),  # the corners of the mouth
    (0, -34, -0.004, 8, 2),  # the dip under the lower lip
    (0, -41, 0.008, 8, 4.5),  # the chin, small and round
    (-17, 3, -0.014, 7.5, 4.2), (17, 3, -0.014, 7.5, 4.2),  # the eye sockets, deep under the brow
    (-17, 2.5, 0.006, 5, 2.6), (17, 2.5, 0.006, 5, 2.6),  # the eyeballs
    (-17, 6, 0.0035, 6.5, 1.3), (17, 6, 0.0035, 6.5, 1.3),  # the upper lids
    (-16, 11, 0.008, 11, 2.8), (16, 11, 0.008, 11, 2.8),  # the brow ridge, sharp
    (-33, -7, 0.006, 9, 6), (33, -7, 0.006, 9, 6),  # the cheekbones
    (-34, -24, -0.005, 10, 7), (34, -24, -0.005, 10, 7),  # the cheeks' planes falling in
    (-44, -36, 0.006, 6, 5), (44, -36, 0.006, 6, 5),  # the angle of the jaw
    (-90, -3, 0.012, 7, 13), (90, -3, 0.012, 7, 13),  # the ears
]


def head_radius(x, y, z, s):
    """The head's radius (m) in the frame direction (x right, y up, z the face's): a skull fuller behind, the face
    a flatter plane in front (a superellipse there: the classical frontal plane), the jaw narrowing to a small chin,
    the face's features and curls of hair over the back and sides; `s` the statue's scale."""
    az = math.degrees(math.atan2(x, z))
    el = math.degrees(math.asin(max(-1.0, min(1.0, y))))
    across, fwd = (0.072, 0.094) if z >= 0 else (0.074, 0.1)
    up = 0.105 if y >= 0 else 0.096
    if y < -0.2:
        across *= 1.0 - 0.34 * min(1.0, (-y - 0.2) / 0.7)  # the jaw tapering
        fwd *= 1.0 - 0.1 * min(1.0, (-y - 0.2) / 0.7) * (1.0 if z < 0 else 0.0)  # the neck's hollow behind
    pw = 2.0 if z < 0 else 2.6  # the face flattened in front
    r = 1.0 / ((abs(x / across) ** pw + abs(z / fwd) ** pw) ** (2.0 / pw) + (y / up) ** 2) ** 0.5
    for a0, e0, h, sa, se in FEATURES:
        da = (az - a0 + 180.0) % 360.0 - 180.0
        r += h * math.exp(-0.5 * ((da / sa) ** 2 + ((el - e0) / se) ** 2))
    # The hair: curls over the crown, the back and the sides above the ears, a fringe on the forehead, its edge
    # blended (smoothstep) so no step shows.
    def ss(v, a, b_):
        u = min(1.0, max(0.0, (v - a) / (b_ - a)))
        return u * u * (3 - 2 * u)
    front = ss(el, 24.0, 32.0)  # over the forehead, the brow and forehead left bare
    side = ss(abs(az), 36.0, 48.0) * ss(el, -14.0, -6.0)  # the sides above the ears
    back = ss(abs(az), 95.0, 110.0) * ss(el, -36.0, -26.0)  # the back down to the nape
    hair = max(front, side, back)
    if hair > 0.0:
        curl = 0.5 + 0.5 * math.sin(math.radians(az) * 10.0 + 1.1 * math.sin(math.radians(el) * 7.0)) * \
            math.sin(math.radians(el) * 10.0 + 1.3)
        r += hair * (0.008 + 0.01 * curl * curl * (3 - 2 * curl))
    return r * s * 1.06  # a little fuller than life against the broad shoulders, as the sculptors made it


def head(b, hf, s):
    """The head turned up to the raised hand, in its frame hf (the face's direction hf.fa): the radius function
    above sampled finely (5 degrees round, 3.2 degrees up)."""
    K.blob(b, hf(0.0, 0.0, 0.0), hf.ra, hf.ua, hf.fa, lambda x, y, z: head_radius(x, y, z, s), "bronze", rings=84,
           segs=112, tint=0.42)
    b.smooth.update(b.bm.faces[-72 * 56:] if False else [])


class HeadFrame:
    def __init__(self, fr, centre, face, up):
        self.fr = fr
        self.c = centre
        self.fa = _norm(face)
        self.ra = _norm(_cross(self.fa, up))
        self.ua = _cross(self.ra, self.fa)
        self.ra = tuple(-v for v in self.ra)  # the figure's right
        self.ua = _cross(self.fa, self.ra)

    def __call__(self, a, b, cc):
        k = self.fr.s
        return tuple(self.c[i] + k * (a * self.ra[i] + b * self.fa[i] + cc * self.ua[i]) for i in range(3))


def feather(b, fr, root, d, side, nrm, length, width, part="bronze", tint=0.4, curve=0.12):
    """One feather (local frame): a vane, broad near the middle and pointed at its tip, curving a little back, its
    shaft (rachis) standing out along its middle; `d` along it, `side` across, `nrm` its face's normal."""
    pts = []
    m = 6
    for k in range(m + 1):  # the leading side out to the tip, then the trailing side back
        f = k / m
        w = width * math.sin(math.pi * min(1.0, 0.15 + f * 0.95)) * (0.55 if f < 0.2 else 1.0) * 0.5
        pts.append(_add(_add(_add(root, d, length * f), side, w), side, -curve * length * f * f))
    for k in range(m - 1, 0, -1):
        f = k / m
        w = width * math.sin(math.pi * min(1.0, 0.15 + f * 0.95)) * 0.5
        pts.append(_add(_add(_add(root, d, length * f), side, -w * 0.8), side, -curve * length * f * f))
    K.plate(b, [fr(p) for p in pts], _norm(fr.vec(nrm)), 0.0045 * fr.s, part, stage=0.92, tint=tint)
    rach = [fr(_add(_add(root, d, length * f), side, -curve * length * f * f)) for f in (0.0, 0.45, 0.9)]
    b.tube_path([(t(p[0]), t(p[1]), t(p[2])) for p in rach], t(0.0035 * fr.s), part, sides=4, stage=0.93,
                tint=tint * 0.8)


def wing(b, fr, root, out, up, length, part="bronze", n=6, tint=0.4):
    """A small wing of feathers (owner 2026-11-30: "skrzydła z piórami"): the wing's leading edge bowing from the
    root out along `out` and up; the flight feathers hang from it side by side, each overlapping the next, short
    at the root and longest at the tip, turning from hanging down to pointing out along the wing; over their
    roots a row of short covert feathers; a thin bar of the wing's bone along the edge (local directions)."""
    up_ = _norm(_sub(up, tuple(out[i] * sum(out[j] * up[j] for j in range(3)) for i in range(3))))
    nrm = _norm(_cross(out, up_))
    down = tuple(-v for v in up_)

    def edge(f):
        a = 1.15 * f
        return _add(_add(root, out, length * 0.7 * math.sin(a) / math.sin(1.15)), up_, length * 0.32 * math.sin(math.pi * f * 0.9))
    bone = [fr(edge(k / 6)) for k in range(7)]
    b.tube_path([(t(p[0]), t(p[1]), t(p[2])) for p in bone], t(0.006 * fr.s), part, sides=5, stage=0.92, tint=tint * 0.8)
    m = n + 2
    for k in range(m):  # the flight feathers, from the root to the tip, each a hair over the last
        f = k / (m - 1)
        d = _norm(_lerp(down, out, 0.15 + 0.75 * f ** 1.3))
        side = _norm(_cross(nrm, d))
        L = length * (0.42 + 0.5 * f)
        feather(b, fr, _add(edge(0.12 + 0.86 * f), nrm, -0.0025 * k), d, side, nrm, L, L * 0.3, part,
                tint + 0.05 * f, curve=0.08)
    for k in range(m - 2):  # the coverts, short and broad, over the flight feathers' roots
        f = (k + 0.5) / (m - 2)
        d = _norm(_lerp(down, out, 0.1 + 0.6 * f))
        side = _norm(_cross(nrm, d))
        feather(b, fr, _add(edge(0.08 + 0.8 * f), nrm, 0.004), d, side, nrm, length * 0.24, length * 0.12,
                part, tint * 0.85, curve=0.04)


def hermes(b, x, y, z, s=0.85, yaw=0.3, unfinished=False, bulk=1.0):
    """The statue: the round plinth, the wind's head, the figure, its cap, its wings, the caduceus. (x, y, z) the
    plinth's foot (plot metres); returns the statue's height over z. `unfinished` (owner 2026-12-01: "bez głowy i
    prawej ręki, dopiero w trakcie powstawania"): the head and the right arm not yet joined, their sockets cut flat
    with a rim where they will be fitted. `bulk` (far view only): the tubes that much thicker and, over 1, the wind's
    head as a lump under the foot, for a small statue whose far view stands alone (bo_shrine)."""
    UNFINISHED["on"] = unfinished
    PL = 0.09  # the plinth's height (m, not scaled)
    b.lathe(t(x), t(y), t(z), [(t(0.34 * s), 0), (t(0.345 * s), t(0.015)), (t(0.33 * s), t(0.03)), (t(0.325 * s), t(0.065)),
                               (t(0.31 * s), t(0.075)), (t(0.3 * s), t(PL)), (t(0.0), t(PL))], "bronze",
            sides=40 if b.detail else 10, stage=0.9, tint=0.3)
    fr = Frame(x, y, z + PL + 0.2 * s, s, yaw)  # the left toe stands 20 cm (life size) over the plinth, on the breath
    if not b.detail:  # far: the pose in plain tubes
        import bo_corral as CO
        T = lambda p: fr(p)
        j = J
        for chain, rr in (((j["ankleL"], j["kneeL"], j["hipL"]), (0.04, 0.05, 0.08)),
                          ((j["ankleR"], j["kneeR"], j["hipR"]), (0.04, 0.05, 0.08)),
                          ((j["pelvis"], j["chest"], j["neck"]), (0.12, 0.13, 0.06)),
                          ((j["shR"], j["elbowR"], j["wristR"]), (0.05, 0.04, 0.03)),
                          ((j["shL"], j["elbowL"], j["wristL"]), (0.05, 0.04, 0.03))):
            if unfinished and chain[0] is j["shR"]:
                continue
            CO.limb(b, [T(p) for p in chain], [r * s * bulk for r in rr], "bronze", tint=0.35, fine=False)
        if not unfinished:
            CO.limb(b, [fr(j["head"]), fr(_add(j["head"], (0.0, 0.0, 0.08)))], [0.1 * s, 0.09 * s], "bronze", tint=0.35,
                    fine=False)
        CO.limb(b, [fr((-0.27, 0.13, 0.94)), fr((-0.33, 0.1, 1.78))], [0.015 * s, 0.015 * s], "bronze", tint=0.3, fine=False)
        CO.limb(b, [(x, y, z + PL), fr(j["toeL"])], [0.1 * s * bulk, 0.05 * s * bulk], "bronze", tint=0.3, fine=False)
        if bulk > 1.0:  # the wind's head under the foot
            CO.limb(b, [fr((-0.05, -0.075, -0.15)), fr((-0.05, 0.05, -0.05))], [0.22 * s, 0.18 * s], "bronze", tint=0.3, fine=False)
        return PL + (0.2 + 2.13) * s
    c = Clay(fr)
    body(c)
    # The head: its frame, facing up and to its right, towards the raised hand.
    hc = J["head"]
    face_dir = fr.vec(_norm((0.35, 0.72, 0.6)))
    hf = HeadFrame(fr, fr(hc), face_dir, (0.0, 0.0, 1.0))
    # The wind's head under the left foot: a face lying up, cheeks puffed, its breath rising in a swirl to the toe.
    # (local u -0.2 is the plinth's top): the head lies back, its face up and forward, the breath from its lips
    wz = -0.2
    wc = (-0.05, -0.075, wz + 0.1)  # under the heel: the toes reach out over its face
    c.ell(wc, 0.14, 0.12, 0.11)  # the skull
    c.ell(_add(wc, (0.0, 0.1, 0.03)), 0.1, 0.06, 0.08, ay=(0, 1, 0.6))  # the face, turned up
    for sd in (-1, 1):
        c.ball(_add(wc, (sd * 0.06, 0.14, 0.04)), 0.045)  # the puffed cheeks
        c.ball(_add(wc, (sd * 0.035, 0.13, 0.1)), 0.012, neg=True)  # the eyes, shut tight
    c.cap(_add(wc, (-0.05, 0.14, 0.11)), _add(wc, (0.05, 0.14, 0.11)), 0.016)  # the frowning brow
    c.ball(_add(wc, (0.0, 0.17, 0.07)), 0.02)  # the nose
    c.ball(_add(wc, (0.0, 0.18, 0.02)), 0.024)  # the pursed lips
    for k in range(11):  # the hair and beard round it, flaring back in locks like flames
        a = math.pi * (-0.15 + 1.3 * k / 10)
        root = _add(wc, (0.13 * math.cos(a), -0.01 + 0.05 * math.sin(a), 0.03 + 0.05 * math.sin(a)))
        tip = _add(root, (0.07 * math.cos(a), -0.06, 0.05))
        c.cap(root, tip, 0.028)
    for k in range(9):  # the breath, a twisted column of cloud from the lips up to the toe
        f = k / 8
        p = _lerp(_add(wc, (0.0, 0.2, 0.04)), (J["ballL"][0], J["ballL"][1] - 0.005, J["ballL"][2] - 0.03), f)
        sw = 0.028 * (1.0 - f) ** 0.7  # the swirl dies out under the ball of the foot: the toes stand free
        c.ball(_add(p, (sw * math.sin(6 * f), sw * math.cos(6 * f) - 0.012 * f, 0.0)), 0.042 - 0.016 * f)
    cuts = []
    if unfinished:  # the neck cut level a little under the jaw, the arm square across 7 cm from the shoulder
        up_arm = _norm(_sub(J["elbowR"], J["shR"]))
        SOCKETS[:] = [(fr((0.007, 0.004, 1.59)), _norm(fr.vec((0.04, 0.03, 1.0))), 0.05),
                      (fr(_add(J["shR"], up_arm, 0.07)), _norm(fr.vec(up_arm)), 0.047)]
        cuts = [(p_, n_) for p_, n_, _ in SOCKETS]
    c.surface(b, "bronze", 0.42, resolution=0.0085, target_tris=42000, cuts=cuts)
    ext = Clay(fr)
    extremities(ext)
    ext.surface(b, "bronze", 0.42, resolution=0.003, target_tris=9000)
    import bo_corral as CO
    for pts, rr in DIGITS:
        CO.limb(b, [fr(p) for p in pts], [r * s for r in rr], "bronze", tint=0.42, fine=True)
        tipr = rr[-1] * s * 1.12  # the rounded pad of its tip, the nail's end
        first = len(b.bm.faces)
        K.blob(b, fr(pts[-1]), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w, r=tipr: r, "bronze", rings=5, segs=8,
               tint=0.42)
        b.bm.faces.ensure_lookup_table()
        b.smooth.update(b.bm.faces[i] for i in range(first, len(b.bm.faces)))
    DIGITS.clear()
    if unfinished:  # the sockets cut flat where the head and the right arm will be joined, a raised rim round each
        for cen, axis, r in SOCKETS:  # a raised rim round each flat cut, a little proud of it, slightly brighter
            # (fresh-filed metal), and a dowel's hole in the middle where the part will be pinned
            K.revolve(b, cen, axis, [(r * 0.8 * s, -0.01 * s), (r * 0.93 * s, -0.01 * s), (r * 0.93 * s, 0.004 * s),
                                     (r * 0.8 * s, 0.004 * s)], "bronze", sides=32, stage=0.92, tint=0.6)
            K.revolve(b, _add(cen, axis, 0.0005), axis, [(r * 0.8 * s, 0.0), (r * 0.8 * s, 0.001 * s), (0.0, 0.001 * s)],
                      "bronze", sides=32, stage=0.92, tint=0.62)  # the filed face of the cut
            K.revolve(b, _add(cen, axis, 0.0012), axis, [(0.009 * s, 0.0), (0.009 * s, 0.0008), (0.0, 0.0008)], "iron",
                      sides=10, stage=0.93, tint=0.2)  # the iron dowel's end
    else:
        first = len(b.bm.faces)
        head(b, hf, s)
        b.bm.faces.ensure_lookup_table()
        b.smooth.update(b.bm.faces[i] for i in range(first, len(b.bm.faces)))
        # The winged cap (petasos): a round crown and a narrow brim, tilted with the head.
        # Seated down on the head (owner 2026-11-30: "osadzenie hełmu bardziej na głowie"): its rim round the head
        # just over the fringe and the ears, tipped back a little, the crown hugging the skull.
        capc = hf(0.0, 0.006, 0.045)
        tilt = _norm(tuple(hf.ua[i] * 0.98 - hf.fa[i] * 0.2 for i in range(3)))
        K.revolve(b, capc, tilt, [(0.112 * s, 0.0), (0.12 * s, 0.006 * s), (0.106 * s, 0.011 * s), (0.103 * s, 0.04 * s),
                                  (0.088 * s, 0.075 * s), (0.055 * s, 0.1 * s), (0.0, 0.11 * s)], "bronze", sides=40,
                  stage=0.92, tint=0.35)
        for sd in (-1, 1):  # its wings, swept up and back
            root_p = hf(sd * 0.1, -0.03, 0.085)
            out = tuple(sd * hf.ra[i] * 0.6 - hf.fa[i] * 0.5 + hf.ua[i] * 0.3 for i in range(3))
            up = tuple(hf.ua[i] * 0.9 - hf.fa[i] * 0.3 + sd * hf.ra[i] * 0.2 for i in range(3))
            wing(b, _Ident(s), root_p, _norm(out), _norm(up), 0.2 * s, n=7, tint=0.35)
    # Wings at the ankles (talaria).
    for ank, sdv in ((J["ankleL"], -1), (J["ankleR"], 1)):
        for sd in (-1, 1):
            root_l = _add(ank, (sd * 0.035, -0.01, 0.01))
            wing(b, fr, root_l, _norm((sd * 0.5, -0.8, 0.3)), _norm((sd * 0.3, -0.4, 0.9)), 0.085, n=5, tint=0.35)
    # The caduceus: the staff through the left fist, two snakes twined up it, a pair of wings at its top.
    bot, top = (-0.255, 0.14, 0.93), (-0.335, 0.1, 1.8)
    K.revolve(b, fr(bot), _norm(fr.vec(_sub(top, bot))), [(0.012 * s, 0.0), (0.011 * s, _len(_sub(top, bot)) * s),
                                                            (0.0, _len(_sub(top, bot)) * s)], "bronze", sides=10,
              stage=0.92, tint=0.4)
    K.blob(b, fr(top), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.022 * s, "bronze", rings=5, segs=8, tint=0.4)
    K.blob(b, fr(bot), (1, 0, 0), (0, 0, 1), (0, 1, 0), lambda u, v, w: 0.018 * s, "bronze", rings=5, segs=8, tint=0.4)
    axis = _norm(_sub(top, bot))
    side = _norm(_cross(axis, (0.0, 1.0, 0.0)))
    side2 = _cross(axis, side)
    L = _len(_sub(top, bot))
    import bo_corral as CO
    for ph in (0.0, math.pi):  # the two snakes, opposite each other, twined up two and a half turns, their heads
        # rearing to face each other under the wings; each a smooth body thickest at a third of its length
        pts, rr = [], []
        for k in range(31):
            f = k / 30
            along = 0.42 + 0.46 * f
            rad = 0.032 + 0.018 * math.sin(math.pi * f)
            a = ph + 2 * math.pi * 2.25 * f
            pts.append(fr(_add(_add(_lerp(bot, top, along), side, rad * math.cos(a)), side2, rad * math.sin(a))))
            rr.append(s * (0.004 + 0.011 * math.sin(math.pi * min(1.0, f * 1.4)) ** 0.6))
        sd = 1 if ph == 0 else -1
        neck = fr(_add(_lerp(bot, top, 0.9), side, 0.05 * sd))
        head_p = fr(_add(_add(_lerp(bot, top, 0.93), side, 0.025 * sd), side2, 0.01))
        pts += [neck, head_p]
        rr += [0.009 * s, 0.012 * s]
        CO.limb(b, pts, rr, "bronze", tint=0.28, fine=True)
    for sd in (-1, 1):
        wing(b, fr, _lerp(bot, top, 0.95), _norm(_add(tuple(sd * v for v in side), axis, 0.3)), _norm(axis), 0.09, n=5,
             tint=0.38)
    return PL + (0.2 + 2.13) * s


class _Ident:
    """A frame for points already in plot metres (the head's own frame)."""

    def __init__(self, s):
        self.s = s

    def __call__(self, p):
        return p

    def vec(self, d):
        return d


def t_(p):
    return (t(p[0]), t(p[1]), t(p[2]))
