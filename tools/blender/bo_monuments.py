"""The commemorative monument's further stories (docs/STYL-BUDOWLI.md ch. 75; ch. 72 the base and the first three):
a gilt sphere on a massive die, a bronze lyre, a marble ship's hull with the colony's founder, a herald's staff,
an exedra round a statue, a round choragic monument under a tripod. Each stands on the common marble platform of
bo_aesthetics.build_monument, whose top is `z`, the plot's middle (cx, cy).

Our own shapes (common knowledge, public-domain antiquities as patterns, no shapes taken): honorific pedestals with
reliefs of wreaths; the kithara of the Pythian musicians; ship monuments on stepped bases (the stone prows of
Samothrace and Lindos); the herald's staff (kerykeion) with its two snakes and wings; the semicircular benches
(exedrai) of the sanctuaries round a statue; the round choragic monument of Athens under its tripod. In metres from
the plot's north-west corner, y grows south (toward the camera)."""
import math

import bo_detail as D
import bo_garden as G
import bo_sculpt as K
from bo_detail import t


def _T(pts):
    return [tuple(t(v) for v in p) for p in pts]


def die(b, cx, cy, z, dw, dh, meander=True, body="stone_cool"):
    """A pedestal: a marble base moulding, a body of `body` stone, a marble cornice; a painted meander under the
    cornice on the south and east faces. Returns its top."""
    b.solid("die", t(cx - dw - 0.06), t(cy - dw - 0.06), t(z), t(cx + dw + 0.06), t(cy + dw + 0.06), t(z + dh))
    b.cbox(t(cx - dw - 0.06), t(cy - dw - 0.06), t(z), t(2 * dw + 0.12), t(2 * dw + 0.12), t(0.16), t(0.012), "marble", stage=0.3,
           tint=0.6)
    b.cbox(t(cx - dw), t(cy - dw), t(z + 0.16), t(2 * dw), t(2 * dw), t(dh - 0.3), t(0.012), body, stage=0.32, tint=0.55)
    b.cbox(t(cx - dw - 0.06), t(cy - dw - 0.06), t(z + dh - 0.14), t(2 * dw + 0.12), t(2 * dw + 0.12), t(0.14), t(0.012), "marble",
           stage=0.34, tint=0.62)
    if meander and b.detail:
        D.meander(b, cx - dw + 0.06, cy + dw, 2 * dw - 0.12, z + dh - 0.3, along_x=True, outward=1, unit=0.07, part="red_paint",
                  stage=0.35)
        D.meander(b, cx + dw, cy - dw + 0.06, 2 * dw - 0.12, z + dh - 0.3, along_x=False, outward=1, unit=0.07, part="red_paint",
                  stage=0.35)
    return z + dh


def wreath(b, c, face, r, part="bronze", leaves=22):
    """A laurel wreath in relief on a face: a ring of twigs, pairs of leaves along it pointing the same way round,
    tied at the bottom with a ribbon whose ends hang down. `face` the face's outward axis: (0, 1) south, (1, 0)
    east; c the wreath's middle on the face."""
    fx, fy = face
    ax, ay = (fy, -fx) if fx == 0 else (0.0, 1.0)  # across the face, horizontal

    def on(u, v, out):  # u across the face, v up, out away from it
        return (c[0] + ax * u + fx * out, c[1] + ay * u + fy * out, c[2] + v)
    sd = 6 if b.detail else 4
    ring = [on(r * math.cos(a), r * math.sin(a), 0.03) for a in [-math.pi / 2 + 2 * math.pi * k / 24 for k in range(25)]]
    b.tube_path(_T(ring), t(0.022), part, sides=sd, stage=0.4, caps=False)
    if b.detail:
        for k in range(leaves):
            a = -math.pi / 2 + 2 * math.pi * (k + 0.5) / leaves
            if abs(a + math.pi / 2) < 0.25 or abs(a - 3 * math.pi / 2) < 0.25:  # the tie
                continue
            tg = (-math.sin(a), math.cos(a))
            for side in (-1, 1):  # a leaf to each side of the twig, leaning on round
                rr = r + side * 0.05
                root = on(r * math.cos(a), r * math.sin(a), 0.035)
                tip = on(rr * math.cos(a) + tg[0] * 0.09, rr * math.sin(a) + tg[1] * 0.09, 0.045)
                b.strand(tuple(t(v) for v in root), tuple(t(v) for v in tip), t(0.045), part, stage=0.41, tint=0.55)
    for side in (-1, 1):  # the ribbon's ends
        b.tube_path(_T([on(0.0, -r, 0.035), on(side * 0.08, -r - 0.12, 0.035), on(side * 0.05, -r - 0.28, 0.035)]), t(0.016),
                    part, sides=4, stage=0.41)


# --- sphere: the city's growth ------------------------------------------------------------------------------------

def sphere(b, rng, cx, cy, z):
    """A massive die with bronze wreaths in relief on its faces, a turned marble collar on it holding a gilt
    sphere: seen over the roofs (ch. 8 point 10)."""
    top = die(b, cx, cy, z, 0.95, 3.0, meander=True)
    for face, c in (((0, 1), (cx, cy + 0.95, z + 1.45)), ((1, 0), (cx + 0.95, cy, z + 1.45))):
        m = b.mark()
        wreath(b, c, face, 0.42)
        b.solid_since("wreath", m)
    m = b.mark()
    sd = 40 if b.detail else 14
    b.lathe(t(cx), t(cy), t(top), [(t(0.62), 0), (t(0.62), t(0.08)), (t(0.5), t(0.14)), (t(0.42), t(0.3)), (t(0.5), t(0.36)),
                                  (t(0.0), t(0.36))], "marble", sides=sd, stage=0.5, tint=0.62)
    R = 0.68
    zc = top + 0.36 + R - 0.06
    prof = [(t(R * math.sin(a)), t(R - R * math.cos(a))) for a in [math.pi * k / 16 for k in range(17)]]
    prof[0], prof[-1] = (t(0.0), prof[0][1]), (t(0.0), prof[-1][1])
    b.lathe(t(cx), t(cy), t(zc - R), prof, "gilt_bronze", sides=sd, stage=0.55, tint=0.6)
    if b.detail:  # a bronze band round its equator, a gilt bud on top
        b.lathe(t(cx), t(cy), t(zc - 0.04), [(t(R + 0.012), 0), (t(R + 0.02), t(0.04)), (t(R + 0.012), t(0.08)), (t(0.0), t(0.08))],
                "bronze", sides=sd, stage=0.56)
    b.lathe(t(cx), t(cy), t(zc + R - 0.02), [(t(0.07), 0), (t(0.08), t(0.06)), (t(0.03), t(0.16)), (t(0.0), t(0.18))], "gilt_bronze",
            sides=12 if b.detail else 6, stage=0.57)
    b.solid_since("sphere", m)


# --- lyre: the Pythian musicians -----------------------------------------------------------------------------------

def lyre(b, rng, cx, cy, z):
    """A bronze kithara facing south on a die: the soundbox a deep rounded body, two hollow arms curving out and in
    up to the yoke, seven strings from the bridge to the yoke, a gilt rosette on the soundbox; a gilt laurel wreath
    hung on its east arm."""
    top = die(b, cx, cy, z, 0.7, 1.5)
    m = b.mark()
    det = b.detail
    zb = top + 0.1  # the soundbox's foot
    b.cbox(t(cx - 0.6), t(cy - 0.2), t(top), t(1.2), t(0.4), t(0.1), t(0.01), "bronze", stage=0.5, tint=0.4)  # its plinth
    out = []
    for k in range(25):  # the soundbox: flat at the top, its sides bowing out, rounded at the foot
        a = 2 * math.pi * k / 24
        sx = math.cos(a)
        sz = math.sin(a)
        w = 0.62 * (abs(sx) ** 0.8) * (1 if sx >= 0 else -1)
        h = 0.42 * (abs(sz) ** (0.35 if sz > 0 else 0.9)) * (1 if sz >= 0 else -1)
        out.append((cx + w, cy, zb + 0.42 + h))
    K.plate(b, out[:-1], (0.0, 1.0, 0.0), 0.32, "bronze", stage=0.5, tint=0.5)
    for side in (-1, 1):  # the arms: out from the soundbox's top corners, then up and in to the yoke
        pts = [(cx + side * 0.5, cy, zb + 0.76), (cx + side * 0.7, cy, zb + 1.05), (cx + side * 0.78, cy, zb + 1.45),
               (cx + side * 0.7, cy, zb + 1.85), (cx + side * 0.6, cy, zb + 2.15), (cx + side * 0.62, cy, zb + 2.32)]
        b.tube_path(_T(pts), lambda f: t(0.1 - 0.045 * f), "bronze", sides=12 if det else 5, stage=0.52, tint=0.45)
        if det:  # a little volute curling out at each arm's top
            vol = [(cx + side * (0.62 + 0.07 * math.sin(2.2 * math.pi * u) * (1 - 0.5 * u)), cy,
                    zb + 2.32 + 0.07 * (1 - math.cos(2.2 * math.pi * u)) * (1 - 0.5 * u)) for u in [i / 10 for i in range(11)]]
            b.tube_path(_T(vol), t(0.03), "bronze", sides=6, stage=0.53, caps=True)
    zy = zb + 2.08
    b.tube_path(_T([(cx - 0.72, cy, zy), (cx + 0.72, cy, zy)]), t(0.045), "gilt_bronze", sides=12 if det else 5, stage=0.54)  # the yoke
    if det:
        for side in (-1, 1):
            b.lathe(t(cx + side * 0.75), t(cy), t(zy - 0.05), [(t(0.0), 0), (t(0.06), t(0.02)), (t(0.06), t(0.08)), (t(0.0), t(0.1))],
                    "gilt_bronze", sides=10, stage=0.55)
        yb = cy + 0.17  # the bridge on the soundbox's face
        b.cbox(t(cx - 0.26), t(yb - 0.01), t(zb + 0.22), t(0.52), t(0.04), t(0.06), t(0.005), "gilt_bronze", stage=0.55)
        for k in range(7):
            x = cx - 0.21 + 0.07 * k
            b.tube_path(_T([(x, yb + 0.02, zb + 0.28), (x, cy + 0.04, zy - 0.03)]), t(0.006), "gilt_bronze", sides=4, stage=0.56)
        K.revolve(b, (cx, cy + 0.155, zb + 0.55), (0.0, 1.0, 0.0), [(0.0, 0.0), (0.11, 0.006), (0.09, 0.03), (0.0, 0.04)],
                  "gilt_bronze", sides=16, tint=0.6)  # the rosette on the soundbox, above the strings' ends
    b.solid_since("lyre", m)


# --- prow: the colony ---------------------------------------------------------------------------------------------

def prow(b, rng, cx, cy, z):
    """A ship of marble on a stepped base of blue-grey stone carved in waves, her bow to the east with a bronze
    ram and painted eyes, her stern curling up; on her deck the bronze founder of the colony."""
    import bo_fishery as F
    import bo_palace as P
    x0, x1 = cx - 1.85, cx + 1.5
    b.solid("sea", t(cx - 1.5), t(cy - 0.75), t(z), t(cx + 1.5), t(cy + 0.75), t(z + 0.5))
    b.cbox(t(cx - 1.5), t(cy - 0.75), t(z), t(3.0), t(1.5), t(0.2), t(0.012), "marble", stage=0.3, tint=0.6)
    b.cbox(t(cx - 1.42), t(cy - 0.67), t(z + 0.2), t(2.84), t(1.34), t(0.3), t(0.012), "stone_cool", stage=0.32, tint=0.55)
    if b.detail:  # waves along the base's south and east faces
        for k in range(9):
            x = cx - 1.3 + 0.3 * k
            pts = [(x + 0.18 * math.cos(math.pi * (1 - u)), cy + 0.685, z + 0.3 + 0.08 * math.sin(math.pi * u)) for u in
                   [i / 6 for i in range(7)]]
            pts += [(x + 0.18 + 0.05 * math.sin(math.pi * u), cy + 0.685, z + 0.3 + 0.08 - 0.06 * u) for u in [0.4, 0.8]]
            b.tube_path(_T(pts), t(0.018), "marble", sides=4, stage=0.33)
    W, DEP, SB = 1.3, 0.9, 0.3  # her beam, depth amidships, the sheer's rise to the bow
    zk = z + 0.44  # her keel amidships, a little into the waves
    m = b.mark()
    F.hull(b, x0, x1, cy, zk, W, DEP, "marble", tint=0.62, sheer=(0.45, SB))
    deck = zk + DEP - 0.1
    b.cbox(t(cx - 1.15), t(cy - 0.4), t(deck - 0.06), t(2.2), t(0.8), t(0.06), t(0.005), "marble", stage=0.5, tint=0.66)
    # the ram: a bronze head swelling out of her forefoot (the bow's bottom) and running forward, a flat face at its tip
    rz = zk + DEP + SB - 0.55 * DEP
    ram = [(x1 - 0.55, cy, zk + 0.5), (x1 - 0.2, cy, rz - 0.02), (x1 + 0.15, cy, rz + 0.02), (x1 + 0.42, cy, rz + 0.03)]
    b.tube_path(_T(ram), lambda f: t(0.08 + 0.07 * math.sin(math.pi * min(1.0, 0.3 + f))), "bronze", sides=12 if b.detail else 4,
                stage=0.52, tint=0.4)
    if b.detail:
        for dz in (-0.06, 0.0, 0.06):  # the three blades across its face
            b.cbox(t(x1 + 0.3), t(cy - 0.1), t(rz + 0.03 + dz - 0.012), t(0.14), t(0.2), t(0.024), t(0.004), "bronze", stage=0.53,
                   tint=0.45)
    # the stern ornament: her stern post rising and curling forward over the deck
    zs = zk + DEP + 0.45
    curl = [(x0 + 0.05, cy, zs - 0.1), (x0 - 0.05, cy, zs + 0.2), (x0 + 0.0, cy, zs + 0.45)]
    curl += [(x0 + 0.2 + 0.18 * math.sin(a), cy, zs + 0.45 + 0.18 * (1 - math.cos(a)) - 0.18 * (a / math.pi) ** 2)
             for a in [math.pi * k / 6 for k in range(1, 8)]]
    b.tube_path(_T(curl), lambda f: t(0.09 - 0.06 * f), "marble", sides=10 if b.detail else 4, stage=0.52, tint=0.62)
    if b.detail:
        for side in (-1, 1):
            F.boat_eye(b, x0, x1, cy, zk + DEP, side, half=W / 2, depth=DEP, sheer=SB, back=0.6, scale=1.6)
    b.solid_since("ship", m)
    m = b.mark()
    if b.detail:
        P.statue(b, cx - 0.2, cy, deck, height=1.8, yaw=0.6)
    else:
        P.figure(b, cx - 0.2, cy, deck, None, 1.8 * 1.95 / 1.75)
    b.solid_since("founder", m)


# --- herald: the alliance -----------------------------------------------------------------------------------------

def herald(b, rng, cx, cy, z):
    """A herald's staff (kerykeion) of bronze on a die: the staff gilt at its tip, two snakes winding up it in
    loops facing each other, their heads meeting under a pair of gilt wings spread at its top."""
    top = die(b, cx, cy, z, 0.65, 1.6)
    m = b.mark()
    det = b.detail
    sd = 12 if det else 5
    b.lathe(t(cx), t(cy), t(top), [(t(0.3), 0), (t(0.3), t(0.08)), (t(0.2), t(0.14)), (t(0.16), t(0.24)), (t(0.0), t(0.24))],
            "bronze", sides=24 if det else 8, stage=0.5, tint=0.4)
    z0, z1 = top + 0.24, top + 3.5
    b.tube_path(_T([(cx, cy, z0 - 0.02), (cx, cy, z1)]), t(0.065), "bronze", sides=sd, stage=0.52, tint=0.45)
    b.lathe(t(cx), t(cy), t(z1 - 0.02), [(t(0.09), 0), (t(0.11), t(0.08)), (t(0.06), t(0.2)), (t(0.0), t(0.26))], "gilt_bronze",
            sides=sd, stage=0.53)
    zl = z1 - 0.9  # the snakes' loop top: their bodies cross the staff in turns below
    for side in (-1, 1):
        pts = []
        n = 40 if det else 14
        for i in range(n + 1):
            u = i / n
            zz = z0 + 0.15 + (zl - z0 - 0.15) * u
            ph = 2 * math.pi * 2.5 * u
            amp = 0.1 + 0.22 * u
            pts.append((cx + side * amp * math.sin(ph), cy + 0.09 * math.cos(ph), zz))
        for i in range(1, 9 if det else 4):  # the top loop: out and up, then in to meet the other's head
            a = math.pi * i / (8 if det else 3)
            pts.append((cx + side * (0.32 * math.sin(a) + 0.06 * (1 - math.cos(a)) * 0.0) * (1.0 - 0.6 * (i / 8) ** 3),
                        cy + 0.09 * (1 - i / 8), zl + 0.42 * (1 - math.cos(a)) * 0.5 + 0.1 * a / math.pi))
        b.tube_path(_T(pts), lambda f: t(0.025 + 0.035 * math.sin(math.pi * min(f * 1.1, 1.0)) ** 0.5), "bronze", sides=8 if det else 4,
                    stage=0.54, tint=0.38)
        hx, hy, hz = pts[-1]
        if det:  # the head, looking toward the other's
            K.blob(b, (hx - side * 0.04, hy, hz + 0.02), (-side, 0.0, 0.0), (0.0, 1.0, 0.0), (0.0, 0.0, 1.0),
                   lambda a, e, f: 1.0 / math.sqrt((a / 0.075) ** 2 + (e / 0.04) ** 2 + (f / 0.03) ** 2), "bronze", rings=8, segs=10,
                   tint=0.4)
    zw = z1 - 0.25  # the wings
    for side in (-1, 1):
        if det:
            outline = []
            for k in range(13):  # the leading edge up and out, the feathers' scalloped trailing edge back down
                u = k / 12
                outline.append((cx + side * (0.08 + 0.55 * u), cy, zw + 0.06 + 0.32 * math.sin(math.pi * 0.6 * u) + 0.1 * u))
            for k in range(7):
                u = 1 - k / 6
                outline.append((cx + side * (0.08 + 0.55 * u), cy, zw - 0.1 + 0.18 * u - 0.05 * abs(math.sin(math.pi * 3 * u))))
            K.plate(b, outline, (0.0, 1.0, 0.0), 0.04, "gilt_bronze", stage=0.55, tint=0.6)
            for k in range(4):  # the feathers' grooves, gilt ridges across the wing
                u = 0.3 + 0.18 * k
                b.tube_path(_T([(cx + side * (0.12 + 0.2 * u), cy + 0.022, zw + 0.02),
                                (cx + side * (0.08 + 0.55 * u), cy + 0.022, zw + 0.12 + 0.2 * u)]), t(0.01), "gilt_bronze", sides=4,
                            stage=0.56)
        else:
            b.box(t(cx + (0.08 if side > 0 else -0.63)), t(cy - 0.02), t(zw - 0.05), t(0.55), t(0.04), t(0.35), "gilt_bronze", stage=0.55)
    b.solid_since("staff", m)


# --- exedra: the citizens' contentment ----------------------------------------------------------------------------

def exedra(b, rng, cx, cy, z):
    """A semicircular marble bench open to the south, its back a low wall with a painted meander, scroll ends; in
    its middle a statue on a pedestal: the citizens sit round their benefactor."""
    import bo_palace as P
    oy = cy + 0.45  # the semicircle's middle
    n = 14 if b.detail else 7
    r_in, r_seat, r_out = 1.0, 1.34, 1.46  # the back's outer face 0.09 m in from the platform's edge (1.55): room for the end piers
    for k in range(n):
        a0 = math.pi + math.pi * k / n
        a1 = math.pi + math.pi * (k + 1) / n
        arc = lambda r, a: (cx + r * math.cos(a), oy + r * math.sin(a))
        seat = [arc(r_in, a0), arc(r_seat, a0), arc(r_seat, a1), arc(r_in, a1)]
        back = [arc(r_seat, a0), arc(r_out, a0), arc(r_out, a1), arc(r_seat, a1)]
        G._slab(b, seat, z, z + 0.42, "marble", 0.4, 0.6 + 0.03 * (k % 2))
        G._slab(b, back, z, z + 1.05, "marble", 0.42, 0.56)
        xs = [p[0] for p in seat + back]
        ys = [p[1] for p in seat + back]
        b.solid("exedra %d" % (k + 1), t(min(xs)), t(min(ys)), t(z), t(max(xs)), t(max(ys)), t(z + 1.05))
    if b.detail:  # a coping on the back wall, a meander painted on its inner face
        for k in range(n):
            a0 = math.pi + math.pi * k / n
            a1 = math.pi + math.pi * (k + 1) / n
            arc = lambda r, a: (cx + r * math.cos(a), oy + r * math.sin(a))
            G._slab(b, [arc(r_seat - 0.03, a0), arc(r_out + 0.03, a0), arc(r_out + 0.03, a1), arc(r_seat - 0.03, a1)], z + 1.05,
                    z + 1.11, "marble", 0.44, 0.66)
            G._slab(b, [arc(r_seat - 0.006, a0 + 0.04), arc(r_seat + 0.01, a0 + 0.04), arc(r_seat + 0.01, a1 - 0.04),
                        arc(r_seat - 0.006, a1 - 0.04)], z + 0.78, z + 0.86, "red_paint", 0.45, 0.5)
    if b.detail:  # the scroll ends: a volute rolled across each end of the seat, on its south face
        for side in (-1, 1):
            x = cx + side * (r_in + r_seat) / 2
            pts = [(x + side * 0.16 * math.sin(a) * (1 - a / 20), oy + 0.015, z + 0.24 + 0.16 * math.cos(a) * (1 - a / 20))
                   for a in [2.4 * math.pi * k / 20 for k in range(21)]]
            b.tube_path(_T(pts), t(0.025), "marble", sides=6, stage=0.46, caps=True)
    # the back wall's two free ends (R-022): marble piers under a gilt palmette, 0.1 m past its inner face (over
    # the seat's end), 0.05 m past its outer one (the platform's edge), 0.3 m over its coping; their south face flush
    # with the seat's end, the scroll in front of it
    for k, side in enumerate((-1, 1)):
        a, c = cx + side * (r_seat - 0.1), cx + side * (r_out + 0.05)
        D.wall_end(b, min(a, c), oy - 0.32, abs(c - a), 0.32, z, 1.41, finial="palmette", name="exedra end %d" % (k + 1),
                   stage=0.47)
    # the benefactor on his pedestal at the semicircle's middle
    top = die(b, cx, oy - 0.45, z, 0.38, 1.15, meander=False)
    m = b.mark()
    if b.detail:
        P.statue(b, cx, oy - 0.45, top, height=2.2, yaw=0.0)
    else:
        P.figure(b, cx, oy - 0.45, top, None, 2.2 * 1.95 / 1.75)
    b.solid_since("statue", m)


# --- rotunda: the games' host -------------------------------------------------------------------------------------

def rotunda(b, rng, cx, cy, z):
    """A round choragic monument: a square die, a marble drum on a stepped round stylobate ringed by six Corinthian
    half columns, an entablature with a painted frieze, a shallow roof of marble scales, a finial of acanthus
    holding a gilt tripod (the prize of the games the city held)."""
    import bo_aesthetics as AE
    import bo_palace as P
    top = die(b, cx, cy, z, 0.95, 1.9)
    det = b.detail
    sd = 48 if det else 14
    m = b.mark()
    b.lathe(t(cx), t(cy), t(top), [(t(0.98), 0), (t(0.98), t(0.12)), (t(0.9), t(0.12)), (t(0.9), t(0.24)), (t(0.0), t(0.24))],
            "marble", sides=sd, stage=0.4, tint=0.6)  # the stylobate in two steps
    zs = top + 0.24
    H = 2.3  # the drum and its columns
    b.lathe(t(cx), t(cy), t(zs), [(t(0.68), 0), (t(0.68), t(H)), (t(0.0), t(H))], "marble", sides=sd, stage=0.42, tint=0.58)
    b.solid_since("drum", m)
    for k in range(6):
        a = math.pi / 2 + 2 * math.pi * k / 6 + math.pi / 6
        AE.corinthian(b, cx + 0.72 * math.cos(a), cy + 0.72 * math.sin(a), zs, H, 0.11, rng, group="column %d" % (k + 1))
    m = b.mark()
    ze = zs + H
    b.lathe(t(cx), t(cy), t(ze), [(t(0.88), 0), (t(0.9), t(0.1)), (t(0.9), t(0.42)), (t(1.0), t(0.48)), (t(1.0), t(0.56)), (t(0.0), t(0.56))],
            "marble", sides=sd, stage=0.44, tint=0.62)  # architrave, frieze, cornice
    if det:  # the frieze painted in a band of red with gilt rosettes
        b.lathe(t(cx), t(cy), t(ze + 0.18), [(t(0.906), 0), (t(0.906), t(0.18)), (t(0.0), t(0.18))], "red_paint", sides=sd, stage=0.45)
        for k in range(12):
            a = 2 * math.pi * k / 12
            K.revolve(b, (cx + 0.9 * math.cos(a), cy + 0.9 * math.sin(a), ze + 0.27), (math.cos(a), math.sin(a), 0.0),
                      [(0.0, 0.0), (0.05, 0.004), (0.045, 0.016), (0.0, 0.022)], "gilt_bronze", sides=10)
    zr = ze + 0.56
    roof = [(t(1.0), 0)] + [(t(1.0 - 0.8 * u), t(0.45 * (1 - (1 - u) ** 1.6))) for u in [k / 8 for k in range(1, 9)]] + [(t(0.0), t(0.45))]
    b.lathe(t(cx), t(cy), t(zr), roof, "marble", sides=sd, stage=0.46, tint=0.66,
            shape=(lambda a: 1.0 + 0.012 * abs(math.sin(16 * a))) if det else None)  # the roof's scales
    zf = zr + 0.45
    b.lathe(t(cx), t(cy), t(zf - 0.02), [(t(0.2), 0), (t(0.15), t(0.2)), (t(0.2), t(0.42)), (t(0.56), t(0.55)), (t(0.56), t(0.62)),
                                         (t(0.0), t(0.62))], "marble", sides=32 if det else 10, stage=0.48, tint=0.62)
    if det:  # the finial's acanthus: leaves curling out under its top
        for k in range(10):
            a = 2 * math.pi * k / 10
            ca, sa = math.cos(a), math.sin(a)
            root = (cx + 0.16 * ca, cy + 0.16 * sa, zf + 0.12)
            mid = (cx + 0.32 * ca, cy + 0.32 * sa, zf + 0.38)
            tip = (cx + 0.5 * ca, cy + 0.5 * sa, zf + 0.33)
            b.strand(tuple(t(v) for v in root), tuple(t(v) for v in mid), t(0.12), "marble", stage=0.49, tint=0.6)
            b.strand(tuple(t(v) for v in mid), tuple(t(v) for v in tip), t(0.1), "marble", stage=0.49, tint=0.66)
    b.solid_since("roof", m)
    m = b.mark()
    P.tripod(b, cx, cy, zf + 0.6)
    b.solid_since("tripod", m)


BUILD = {"sphere": sphere, "lyre": lyre, "prow": prow, "herald": herald, "exedra": exedra, "rotunda": rotunda}
