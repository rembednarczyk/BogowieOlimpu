"""Hand tools of the crafts, shared by the workshops (owner 2026-12-01: "popraw akcesorium młotek we wszystkich
budynkach - zrób go takiego bardziej hefajstosowego"; "dodaj więcej narzędzi jako akcesoria do aplikowalnych
budynków"; docs/STYL-BUDOWLI.md ch. 43).

The smith's hammer is the one the vase painters put in Hephaestus's hand (common knowledge: the Attic vases of the
god at his forge): a forged iron head, a square flat face with its edges eased, a waist, a boss round the eye, and a
wedge-shaped peen across the haft; a long haft of ash, a little thinner towards the hand, wedged in the eye. Tools
hang on a rack of two posts and two rails standing against a wall, by trade. Positions in metres; directions as
plot vectors (x east, y south, z up).
"""
import math

import bo_asset as A
from bo_detail import t


def _norm(v):
    n = math.sqrt(sum(c * c for c in v)) or 1.0
    return tuple(c / n for c in v)


def _cross(a, b):
    return (a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0])


def _prism(b, rings, part, stage, tint):
    """A closed body through rectangular rings (each four points, plot metres), its ends capped."""
    vs = [[b.bm.verts.new((t(p[0]), -t(p[1]), t(p[2]))) for p in ring] for ring in rings]
    faces = []
    for a, c in zip(vs, vs[1:]):
        for i in range(4):
            faces.append(b.bm.faces.new((a[i], a[(i + 1) % 4], c[(i + 1) % 4], c[i])))
    faces.append(b.bm.faces.new(list(reversed(vs[0]))))
    faces.append(b.bm.faces.new(vs[-1]))
    b._tag(faces, part, stage, False, False, A.STILL, (0, 0), tint)
    return faces


HEAD = ((0.0, 0.021, 0.021), (0.005, 0.025, 0.025), (0.032, 0.025, 0.025), (0.05, 0.018, 0.019),
        (0.064, 0.022, 0.025), (0.096, 0.022, 0.025), (0.108, 0.018, 0.017), (0.15, 0.026, 0.003))
# (distance from the face back along the head, half width across the haft, half height along the haft): the face
# with eased edges, its square body, the waist, the boss round the eye, the wedge peen thinning to an edge across


def smith_hammer(b, face, strike, haft, scale=1.0, haft_len=0.42, part="iron", stage=0.95, tint=0.45):
    """A smith's hammer: `face` the middle of its striking face, `strike` the way the face looks (the blow's
    direction), `haft` the way the haft leaves the eye (towards the hand). Returns the haft's end (the hand)."""
    s_ = _norm(strike)
    h_ = _norm(tuple(haft[i] - s_[i] * sum(haft[k] * s_[k] for k in range(3)) for i in range(3)))  # square to the head
    w_ = _norm(_cross(s_, h_))
    eye_at = 0.08 * scale
    eye = tuple(face[i] - s_[i] * eye_at for i in range(3))
    if b.detail:
        rings = []
        for d, w, h in HEAD:
            c = tuple(face[i] - s_[i] * d * scale for i in range(3))
            rings.append([tuple(c[i] + w_[i] * sw * w * scale + h_[i] * sh * h * scale for i in range(3))
                          for sw, sh in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
        _prism(b, rings, part, stage, tint)
    else:
        mid = tuple(face[i] - s_[i] * 0.075 * scale for i in range(3))
        b.obox(tuple(t(v) for v in mid), tuple(t(s_[i] * 0.075 * scale) for i in range(3)),
               tuple(t(w_[i] * 0.024 * scale) for i in range(3)), tuple(t(h_[i] * 0.022 * scale) for i in range(3)), part,
               stage=stage, tint=tint)
    start = tuple(eye[i] - h_[i] * 0.03 * scale for i in range(3))  # its wedged end shows over the head
    end = tuple(eye[i] + h_[i] * haft_len for i in range(3))
    r0, r1 = 0.014 * scale, 0.011 * scale
    b.tube_path([tuple(t(v) for v in start), tuple(t(v) for v in end)], lambda f: t(r0 + (r1 - r0) * f), "wood",
                sides=8 if b.detail else 4, stage=stage, tint=0.4)
    if b.detail:  # the iron wedge in the eye's top
        wc = tuple(start[i] + h_[i] * 0.002 for i in range(3))
        b.obox(tuple(t(v) for v in wc), tuple(t(w_[i] * 0.004 * scale) for i in range(3)),
               tuple(t(s_[i] * 0.012 * scale) for i in range(3)), tuple(t(h_[i] * 0.004 * scale) for i in range(3)), "iron",
               stage=stage, tint=0.3)
    return end


# --- the tools a rack holds, each hung from a peg at the top rail: (x, v) its place, z its peg, u the rack's run,
# v out of the wall (plot unit vectors); each draws downward from the peg -------------------------------------------

def _p(o, u, v, du, dv, z):
    return (o[0] + u[0] * du + v[0] * dv, o[1] + u[1] * du + v[1] * dv, z)


def _tongs(b, o, u, v, z):
    """Smith's tongs: two long reins of iron from the hand down to the rivet, the jaws closed below it."""
    for s in (-1, 1):
        b.tube_path([tuple(t(c) for c in _p(o, u, v, s * 0.012, 0.03, z)), tuple(t(c) for c in _p(o, u, v, s * 0.006, 0.03, z - 0.36)),
                     tuple(t(c) for c in _p(o, u, v, -s * 0.012, 0.03, z - 0.44)), tuple(t(c) for c in _p(o, u, v, -s * 0.004, 0.03, z - 0.5))],
                    t(0.006), "iron", sides=5, stage=0.95, tint=0.3)
    b.lathe(*[t(c) for c in _p(o, u, v, 0.0, 0.03, z - 0.37)][:2], t(z - 0.375), [(t(0.0), 0), (t(0.011), 0), (t(0.011), t(0.01)), (t(0.0), t(0.01))],
            "iron", sides=6, stage=0.95)  # the rivet


def _bar(b, o, u, v, z, length, w0, w1, part="iron", handle=0.0, tint=0.35):
    """A flat bar hung point down: a chisel, a punch, a file; a wooden handle on its tang if `handle`."""
    top = z
    if handle:
        b.tube_path([tuple(t(c) for c in _p(o, u, v, 0.0, 0.03, z)), tuple(t(c) for c in _p(o, u, v, 0.0, 0.03, z - handle))],
                    lambda f: t(0.014 - 0.004 * f), "wood", sides=6, stage=0.95, tint=0.45)
        top = z - handle
    n = 4
    rings = []
    for k in range(n + 1):
        f = k / n
        zz = top - length * f
        w = w0 + (w1 - w0) * f
        c = _p(o, u, v, 0.0, 0.03, zz)
        rings.append([(c[0] + u[0] * su * w + v[0] * sv * 0.005, c[1] + u[1] * su * w + v[1] * sv * 0.005, zz)
                      for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    _prism(b, rings, part, 0.95, tint)


def _saw(b, o, u, v, z):
    """A hand saw: a tapering blade of iron, its teeth a row of notches, a wooden grip at its top."""
    b.box(*[t(c) for c in _p(o, u, v, -0.03, 0.02, z - 0.1)][:2], t(z - 0.1), t(0.06), t(0.025), t(0.1), "wood", stage=0.95)
    rings = []
    for k, (zz, w) in enumerate(((z - 0.1, 0.05), (z - 0.5, 0.03))):
        c = _p(o, u, v, 0.0, 0.032, zz)
        rings.append([(c[0] + u[0] * su * w + v[0] * sv * 0.002, c[1] + u[1] * su * w + v[1] * sv * 0.002, zz)
                      for su, sv in ((-1, -1), (1, -1), (1, 1), (-1, 1))])
    _prism(b, rings, "iron", 0.95, 0.5)


def _square(b, o, u, v, z):
    """A carpenter's and mason's square of wood hung from its long arm's end, the short arm out from the wall (it
    takes no room along the rack)."""
    for (dv0, dz0, dv1, dz1) in ((0.03, 0.0, 0.03, -0.3), (0.03, -0.3, 0.13, -0.3)):
        a, c = _p(o, u, v, 0.0, dv0, z + dz0), _p(o, u, v, 0.0, dv1, z + dz1)
        b.tube_path([tuple(t(q) for q in a), tuple(t(q) for q in c)], t(0.01), "wood", sides=4, stage=0.95, tint=0.55)


def _plumb(b, o, u, v, z):
    """A plumb line: a cord and its bronze bob."""
    b.tube_path([tuple(t(c) for c in _p(o, u, v, 0.0, 0.03, z)), tuple(t(c) for c in _p(o, u, v, 0.0, 0.03, z - 0.34))], t(0.003),
                "rope", sides=4, stage=0.95)
    c = _p(o, u, v, 0.0, 0.03, z - 0.42)
    b.lathe(t(c[0]), t(c[1]), t(c[2]), [(t(0.0), 0), (t(0.022), t(0.03)), (t(0.02), t(0.06)), (t(0.0), t(0.08))], "bronze", sides=8,
            stage=0.95)


def _adze(b, o, u, v, z):
    """An adze: a haft hung by its end, the iron blade curved across it at the bottom."""
    a, c = _p(o, u, v, 0.0, 0.03, z), _p(o, u, v, 0.0, 0.03, z - 0.42)
    b.tube_path([tuple(t(q) for q in a), tuple(t(q) for q in c)], t(0.012), "wood", sides=6, stage=0.95, tint=0.45)
    b.tube_path([tuple(t(q) for q in _p(o, u, v, 0.0, 0.03, z - 0.4)), tuple(t(q) for q in _p(o, u, v, 0.0, 0.08, z - 0.44)),
                 tuple(t(q) for q in _p(o, u, v, 0.0, 0.11, z - 0.5))], lambda f: t(0.014 - 0.006 * f), "iron", sides=5,
                stage=0.95, tint=0.35)


def _calipers(b, o, u, v, z):
    """Calipers: two bowed iron legs from a rivet at the top."""
    for s in (-1, 1):
        b.tube_path([tuple(t(c) for c in _p(o, u, v, 0.0, 0.03, z)), tuple(t(c) for c in _p(o, u, v, s * 0.06, 0.03, z - 0.12)),
                     tuple(t(c) for c in _p(o, u, v, s * 0.015, 0.03, z - 0.26))], t(0.004), "iron", sides=4, stage=0.95)


def _mallet(b, o, u, v, z):
    """A mason's mallet of wood, its round head below."""
    b.tube_path([tuple(t(c) for c in _p(o, u, v, 0.0, 0.03, z)), tuple(t(c) for c in _p(o, u, v, 0.0, 0.03, z - 0.24))], t(0.011),
                "wood", sides=6, stage=0.95, tint=0.45)
    c = _p(o, u, v, 0.0, 0.03, z - 0.33)
    b.lathe(t(c[0]), t(c[1]), t(c[2]), [(t(0.0), 0), (t(0.045), t(0.01)), (t(0.05), t(0.05)), (t(0.045), t(0.09)), (t(0.0), t(0.1))],
            "wood", sides=10, stage=0.95, tint=0.35)


def _hammer(b, o, u, v, z, part="iron"):
    """A smith's hammer hung by its head, the haft down."""
    smith_hammer(b, _p(o, u, v, 0.065, 0.035, z - 0.02), u, (0.0, 0.0, -1.0), scale=0.85, haft_len=0.36, part=part)  # the
    # head centred on its peg: the face looks along the rack, the peen the other way


TOOLS = {
    "tongs": _tongs,
    "hammer": _hammer,
    "cutter": lambda b, o, u, v, z: _bar(b, o, u, v, z, 0.2, 0.012, 0.02, handle=0.12),  # a hot chisel on its rod
    "punch": lambda b, o, u, v, z: _bar(b, o, u, v, z, 0.16, 0.01, 0.003),
    "file": lambda b, o, u, v, z: _bar(b, o, u, v, z, 0.22, 0.012, 0.007, handle=0.1, tint=0.25),
    "rasp": lambda b, o, u, v, z: _bar(b, o, u, v, z, 0.2, 0.016, 0.01, handle=0.1, tint=0.15),
    "chisel": lambda b, o, u, v, z: _bar(b, o, u, v, z, 0.2, 0.008, 0.012),
    "point": lambda b, o, u, v, z: _bar(b, o, u, v, z, 0.22, 0.01, 0.002),
    "claw": lambda b, o, u, v, z: _bar(b, o, u, v, z, 0.2, 0.008, 0.016, tint=0.45),
    "die": lambda b, o, u, v, z: _bar(b, o, u, v, z, 0.12, 0.012, 0.012, part="bronze", tint=0.5),
    "saw": _saw, "square": _square, "plumb": _plumb, "adze": _adze, "calipers": _calipers, "mallet": _mallet,
}
TRADES = {
    "smith": ("hammer", "tongs", "cutter", "punch", "file"),
    "mint": ("die", "die", "tongs", "punch", "file"),
    "sculptor": ("hammer", "chisel", "punch", "rasp", "calipers"),
    "mason": ("mallet", "point", "claw", "chisel", "square"),
    "builder": ("saw", "adze", "plumb", "chisel", "square"),
}


def tool_rack(b, x, y, z0, along, out, trade, width=0.6, name="tool rack", kinds=None):
    """A rack of two posts and two rails standing against a wall, its tools hung from pegs on the top rail by trade
    (TRADES): `x`, `y` the middle of its back (at the wall, 4 cm off it), `along` "x" or "y" the wall's run, `out`
    +1 or -1 the way it faces (south or east for +1); `kinds` a narrower rack's own pick of the trade's tools."""
    u = (1.0, 0.0, 0.0) if along == "x" else (0.0, 1.0, 0.0)
    v = (0.0, float(out), 0.0) if along == "x" else (float(out), 0.0, 0.0)
    depth, h = 0.14, 1.25
    c0 = (x, y)
    corners = [_p(c0, u, v, su * width / 2, dv, z0) for su in (-1, 1) for dv in (0.0, depth)]
    b.prop(name, t(min(p[0] for p in corners)), t(min(p[1] for p in corners)), t(z0), t(max(p[0] for p in corners)),
           t(max(p[1] for p in corners)), t(z0 + h))
    for su in (-1, 1):  # the posts
        p = _p(c0, u, v, su * (width / 2 - 0.03), 0.03, z0)
        b.box(t(p[0] - 0.025), t(p[1] - 0.025), t(z0), t(0.05), t(0.05), t(h - 0.02), "dark_wood", stage=0.9, tint=0.45)
    for zz in (z0 + 0.45, z0 + h - 0.08):  # the rails
        a, c = _p(c0, u, v, -width / 2 + 0.01, 0.03, zz), _p(c0, u, v, width / 2 - 0.01, 0.03, zz)
        b.box(t(min(a[0], c[0]) - (0.02 if along == "y" else 0)), t(min(a[1], c[1]) - (0.02 if along == "x" else 0)), t(zz),
              t(abs(c[0] - a[0]) + (0.04 if along == "y" else 0)), t(abs(c[1] - a[1]) + (0.04 if along == "x" else 0)), t(0.04),
              "dark_wood", stage=0.9, tint=0.5)
    if not b.detail:
        return
    kinds = kinds or TRADES[trade]
    n = len(kinds)
    for k, kind in enumerate(kinds):
        du = -width / 2 + 0.08 + (width - 0.16) * (k + 0.5) / n
        o = _p(c0, u, v, du, 0.0, z0)
        peg = _p(c0, u, v, du, 0.06, z0 + h - 0.06)
        b.log((t(o[0] + v[0] * 0.03), t(o[1] + v[1] * 0.03), t(z0 + h - 0.06)), (t(peg[0]), t(peg[1]), t(z0 + h - 0.06)), t(0.006),
              sides=4, stage=0.92)
        TOOLS[kind](b, (o[0], o[1]), u, v, z0 + h - 0.09)
