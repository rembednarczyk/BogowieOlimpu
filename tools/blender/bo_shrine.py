"""The Atlantean shrines (P:26-28; docs/gameplay/12-estetyka.md "Piramidy"; data/building_stats.json, data/monuments.json
`shrine`; docs/STYL-BUDOWLI.md ch. 79): three sizes of one monument to a god, built like the other monuments by
artisans from marble, orichalc, wood and, for the small and the great one, sculptures (data/pyramids.json).

Mechanics unchanged (core sanctuary.cpp, L-128): the game shows the share of the loads built in as the model's
building phase (boot.gd `sanctuary_build`), the tiers first, then what stands on them. Sizes: small 3 x 3 tiles (one
tier and one sculpture), shrine 6 x 6 (two tiers and a statue of marble), great 8 x 8 (two tiers, four sculptures);
data/monuments.json `shrine.variants_data`.
Pattern (S-008, eZeus, analysis only; STYL-BUDOWLI ch. 8): the Atlantean monuments as stepped platforms of light
stone with a monument on top. Our own (common knowledge, public-domain antiquities as patterns, no shapes taken):
square stepped terraces faced in courses of three stones (white and black marble, red stone; the old story of the
island's three stones), orichalc on their edges, a band of waves painted along the front; the round open temple
(monopteros) and the round temple with a dome (tholos); the god in bronze or marble with his attribute.

The god (R-024): the player picks it among the gods with a sanctuary in the city; the core keeps it in the building's
`monument`. Each size is two models: the shrine with its pedestals and no god (`BUILD`), and the god on them
(`statue_model`, one per god and size: shrine_<size>_statue_<god>), which the game puts over it in the same place
(boot.gd `shrine_statue`). The gods are the colossi of their sanctuaries (bo_sanctuary.py), built at their own
size on the shrine's pedestal and scaled down to the shrine's, then fitted under the dome and inside the pedestal's
room; Poseidon is this module's `god`.
"""
import contextlib
import math
import random

import bo_atlantis_ae as A
import bo_baths as BA
import bo_detail as D
import bo_garden as G
import bo_hermes as HE
import bo_monuments as MO
import bo_observatory as OB
import bo_sanctuary as SA
import bo_sculpt as K
import bo_sculptor as SC
import bmesh
from bo_asset import makes
from bo_detail import t

PAVE = A.PAVE  # the ground's paving top
STONES = ("black_marble", "marble", "rose_stone")  # the courses from the bottom
SLAB = 1.0


def _T(pts):
    return [(t(x), t(y), t(z)) for x, y, z in pts]


def _waves(b, x0, x1, y, z, h, n, along_x=True, outward=1):
    """A band of white waves curling along a face (south or east), on a blue painted band."""
    L = x1 - x0
    if along_x:
        b.box(t(x0), t(y), t(z - 0.02), t(L), t(0.006 * outward), t(h + 0.04), "blue_paint", stage=0.34, tint=0.55)
    else:
        b.box(t(y), t(x0), t(z - 0.02), t(0.006 * outward), t(L), t(h + 0.04), "blue_paint", stage=0.34, tint=0.55)
    if not b.detail:
        return
    for i in range(n):
        pts = []
        for j in range(9):
            f = j / 8
            u = x0 + L * (i + 0.1 + 0.7 * f) / n
            zz = z + h * math.sin(math.pi * min(1.0, f * 1.25))
            if f > 0.8:
                zz -= h * 0.5 * (f - 0.8) / 0.2
            pts.append((u, y + 0.012 * outward, zz) if along_x else (y + 0.012 * outward, u, zz))
        b.tube_path(_T(pts), t(0.012), "white_paint", sides=4, stage=0.35, caps=False)


def tier(b, g, rect, z0, z1, name, stage=0.05, stair=None):
    """A square tier from z0 to z1: its faces in courses of the three stones (black marble at the foot, white marble,
    red stone), the joints offset course on course, a mortar core; a marble coping with an orichalc edge; a band of
    waves along its south and east faces under the coping; its top paved with marble slabs, every seventh of
    turquoise stone. A solid."""
    x0, y0, x1, y1 = rect
    h = z1 - z0
    b.solid(name, t(x0), t(y0), t(z0), t(x1), t(y1), t(z1), block=name)
    if not b.detail:
        for k in range(3):
            zz = z0 + k * (h - 0.15) / 3
            b.box(t(x0), t(y0), t(zz), t(x1 - x0), t(y1 - y0), t((h - 0.15) / 3), STONES[k], stage=stage + 0.03 * k, tint=0.55)
        b.cbox(t(x0 - 0.05), t(y0 - 0.05), t(z1 - 0.15), t(x1 - x0 + 0.1), t(y1 - y0 + 0.1), t(0.15), t(0.015), "marble",
               stage=stage + 0.1, tint=0.62)
        _waves(b, x0 + 0.2, x1 - 0.2, y1, z1 - 0.42, 0.18, 0, True, 1)
        _waves(b, y0 + 0.2, y1 - 0.2, x1, z1 - 0.42, 0.18, 0, False, 1)
        return
    th = 0.3
    b.box(t(x0 + th), t(y0 + th), t(z0), t(x1 - x0 - 2 * th), t(y1 - y0 - 2 * th), t(h - 0.17), "mortar", stage=stage, tint=0.4)
    rows = max(2, round((h - 0.15) / 0.4))
    ch = (h - 0.15) / rows
    for ax, ay, L, along in ((x0, y1 - th, x1 - x0, True), (x0, y0, x1 - x0, True), (x0, y0 + th, y1 - y0 - 2 * th, False),
                             (x1 - th, y0 + th, y1 - y0 - 2 * th, False)):
        for r in range(rows):
            s = 0.0 if r % 2 == 0 else -0.45
            z = z0 + r * ch
            part = STONES[min(r * 3 // rows, 2)]
            while s < L - 1e-6:
                a, ln = max(s, 0.0), min(s + g.uniform(0.8, 1.2), L) - max(s, 0.0)
                if L - (a + ln) < 0.35:
                    ln = L - a
                if along:
                    b.cbox(t(ax + a + 0.004), t(ay), t(z + 0.004), t(ln - 0.008), t(th), t(ch - 0.008), t(0.012), part,
                           stage=stage + 0.04 * r / rows, tint=g.uniform(0.42, 0.66))
                else:
                    b.cbox(t(ax), t(ay + a + 0.004), t(z + 0.004), t(th), t(ln - 0.008), t(ch - 0.008), t(0.012), part,
                           stage=stage + 0.04 * r / rows, tint=g.uniform(0.42, 0.66))
                s = a + ln
    sc = stage + 0.08
    b.cbox(t(x0 - 0.05), t(y0 - 0.05), t(z1 - 0.15), t(x1 - x0 + 0.1), t(0.4), t(0.13), t(0.015), "marble", stage=sc, tint=0.62)
    b.cbox(t(x0 - 0.05), t(y1 - 0.35), t(z1 - 0.15), t(x1 - x0 + 0.1), t(0.4), t(0.13), t(0.015), "marble", stage=sc, tint=0.62)
    b.cbox(t(x0 - 0.05), t(y0 + 0.35), t(z1 - 0.15), t(0.4), t(y1 - y0 - 0.7), t(0.13), t(0.015), "marble", stage=sc, tint=0.62)
    b.cbox(t(x1 - 0.35), t(y0 + 0.35), t(z1 - 0.15), t(0.4), t(y1 - y0 - 0.7), t(0.13), t(0.015), "marble", stage=sc, tint=0.62)
    # the orichalc edge along the coping's south and east faces
    spans = ((x0 - 0.05, stair[0] - 0.02), (stair[1] + 0.02, x1 + 0.04)) if stair else ((x0 - 0.05, x1 + 0.04),)
    for k, (a, e) in enumerate(spans):  # `stair`: the south flight's x span, the edge broken for it
        b.prop(name + " edge s%d" % k, t(a - 0.01), t(y1 + 0.04), t(z1 - 0.16), t(e), t(y1 + 0.07), t(z1 - 0.09))
        b.box(t(a), t(y1 + 0.05), t(z1 - 0.15), t(e - a), t(0.012), t(0.05), "orichalc", stage=sc + 0.5, tint=0.6)
    b.prop(name + " edge e", t(x1 + 0.04), t(y0 - 0.06), t(z1 - 0.16), t(x1 + 0.07), t(y1 + 0.04), t(z1 - 0.09))
    b.box(t(x1 + 0.05), t(y0 - 0.05), t(z1 - 0.15), t(0.012), t(y1 - y0 + 0.09), t(0.05), "orichalc", stage=sc + 0.5, tint=0.6)
    _waves(b, x0 + 0.2, x1 - 0.2, y1, z1 - 0.42, 0.18, max(3, int((x1 - x0) / 0.7)), True, 1)
    _waves(b, y0 + 0.2, y1 - 0.2, x1, z1 - 0.42, 0.18, max(3, int((y1 - y0) / 0.7)), False, 1)
    for i in range(int((x1 - x0 - 0.7) // SLAB)):  # the top's slabs inside the coping
        for j in range(int((y1 - y0 - 0.7) // SLAB)):
            sx, sy = x0 + 0.35 + i * SLAB, y0 + 0.35 + j * SLAB
            b.cbox(t(sx + 0.006), t(sy + 0.006), t(z1 - 0.17), t(SLAB - 0.012), t(SLAB - 0.012), t(0.17), t(0.005),
                   "marble" if (i * 3 + j) % 7 else "teal_stone", stage=sc + 0.02, tint=g.uniform(0.45, 0.68))
    fill_x = (x1 - x0 - 0.7) - int((x1 - x0 - 0.7) // SLAB) * SLAB
    fill_y = (y1 - y0 - 0.7) - int((y1 - y0 - 0.7) // SLAB) * SLAB
    if fill_x > 0.02:  # the strip left by the whole slabs
        b.box(t(x1 - 0.35 - fill_x), t(y0 + 0.35), t(z1 - 0.17), t(fill_x), t(y1 - y0 - 0.7), t(0.17), "marble", stage=sc + 0.02, tint=0.6)
    if fill_y > 0.02:
        b.box(t(x0 + 0.35), t(y1 - 0.35 - fill_y), t(z1 - 0.17), t(x1 - x0 - 0.7 - fill_x), t(fill_y), t(0.17), "marble", stage=sc + 0.02,
              tint=0.6)


def corner_shells(b, rect, z, R=0.32, south_only=False):
    """Orichalc scallops upright on the tier's corners (the Atlantean acroteria, STYL-BUDOWLI ch. 6), their faces out
    along the diagonal."""
    x0, y0, x1, y1 = rect
    corners = ((x0, y1, -1, 1), (x1, y1, 1, 1)) if south_only else ((x0, y0, -1, -1), (x1, y0, 1, -1), (x0, y1, -1, 1), (x1, y1, 1, 1))
    for cx, cy, sx, sy in corners:
        x, y = cx - sx * 0.22, cy - sy * 0.22
        fx, fy = sx / math.sqrt(2), sy / math.sqrt(2)
        b.prop("shell %.1f %.1f" % (x, y), t(x - R * 0.9), t(y - R * 0.9), t(z), t(x + R * 0.9), t(y + R * 0.9), t(z + R * 1.05))
        A.scallop(b, (x, y, z + 0.01), R, (-fy, fx, 0.0), (fx, fy, 0.0), (0.0, 0.0, 1.0), part="orichalc", tint=0.6, amax=75,
                  stage=0.9)


def god(b, cx, cy, z, h, part="bronze", tint=0.36, trident=1.0):
    """Poseidon standing, facing south, bearded, his right hand raised on his trident (gilt on bronze, orichalc on
    marble), his left arm held out."""
    s = h / 1.7
    m = b.mark()
    SC.figure(b, cx, cy, z, h, part=part, robed=False, raised=True, spear=False, tint=tint)
    K.blob(b, (cx, cy + 0.13 * s, z + 1.52 * s), (1, 0, 0), (0, 1, 0), (0, 0, 1),  # the beard
           lambda u, v, w: 1.0 / math.sqrt((u / (0.075 * s)) ** 2 + (v / (0.05 * s)) ** 2 + (w / (0.11 * s)) ** 2), part,
           rings=5 if b.detail else 3, segs=7 if b.detail else 4, stage=0.92, tint=tint - 0.04)
    hx, hy, hz = cx + 0.33 * s, cy, z + 1.84 * s
    top = hz + 0.55 * trident * s
    head = "gilt_bronze" if part == "bronze" else "orichalc"
    b.tube_path(_T([(hx, hy + 0.02, z + 0.05), (hx, hy + 0.02, top)]), t(0.028 * s), part, sides=8 if b.detail else 4, stage=0.92,
                tint=tint + 0.04)
    L = 0.42 * trident * s
    for k in (-1, 0, 1):
        b.tube_path(_T([(hx, hy + 0.02, top - 0.03), (hx + 0.2 * L * k, hy + 0.02, top + 0.12 * L),
                        (hx + 0.21 * L * k, hy + 0.02, top + (0.75 if k == 0 else 0.62) * L)]), t(0.022 * s), head,
                    sides=6 if b.detail else 3, stage=0.93, tint=0.58)
    b.tube_path(_T([(hx - 0.21 * L, hy + 0.02, top + 0.12 * L), (hx + 0.21 * L, hy + 0.02, top + 0.12 * L)]), t(0.022 * s), head,
                sides=6 if b.detail else 3, stage=0.93, tint=0.58)
    b.tube_path(_T([(cx - 0.2 * s, cy + 0.02 * s, z + 1.12 * s), (cx - 0.5 * s, cy + 0.12 * s, z + 1.0 * s)]), t(0.05 * s), part,
                sides=8 if b.detail else 4, stage=0.92, tint=tint)
    b.solid_since("god", m)


def monopteros(b, rng, cx, cy, z, r, n, col_h, col_r):
    """An open round temple: two round marble steps, `n` Atlantean columns on a circle of radius r, a ring
    architrave with a band of waves, a turquoise dome with orichalc ribs straight over it, a marble lantern and the
    god's trident on the top. Returns the steps' top."""
    for k, (rr, top) in enumerate(((r + 0.55, 0.18), (r + 0.32, 0.36))):
        BA._disc_solids(b, "monopteros step", cx, cy, rr, z, z + top, n=24)
        b.lathe(t(cx), t(cy), t(z + (0.18 if k else 0.0)), [(t(rr), 0), (t(rr), t(0.18)), (t(0.0), t(0.18))], "marble",
                sides=40 if b.detail else 12, stage=0.3 + 0.02 * k, tint=0.62 - 0.04 * k)
    zb = z + 0.36
    for k in range(n):
        a = 2 * math.pi * (k + 0.5) / n
        OB.column(b, cx + r * math.cos(a), cy + r * math.sin(a), zb, col_h, col_r, rng)
    r0, r1 = r - 0.24, r + 0.26
    z0, z1 = zb + col_h, zb + col_h + 0.32
    BA._ring_solids(b, "architrave", cx, cy, r0, r1, z0, z1, n=24)
    sides = 72 if b.detail else 20
    OB.band(b, t(cx), t(cy), t(z0), [(t(r0), 0), (t(r1), 0), (t(r1), t(z1 - z0)), (t(r0), t(z1 - z0)), (t(r0), 0)], "marble", sides=sides,
            stage=0.5, tint=0.62)
    if b.detail:
        OB.band(b, t(cx), t(cy), t(z0 + 0.07), [(t(r1 + 0.003), 0), (t(r1 + 0.003), t(0.15))], "blue_paint", sides=sides, stage=0.52, tint=0.55)
        SA._wave_band(b, cx, cy, r1, z0 + 0.08, 0.09, max(16, int(2 * math.pi * r1 / 0.45)))
    lr = 0.3
    top = z1 + 0.25 + 0.75 * r
    b.solid("dome ceiling", t(cx - r0), t(cy - r0), t(z1 - 0.06), t(cx + r0), t(cy + r0), t(z1))
    OB.band(b, t(cx), t(cy), t(z1 - 0.06), [(t(0.0), 0), (t(r0 + 0.02), 0), (t(r0 + 0.02), t(0.06)), (t(0.0), t(0.06))], "dark_wood",
            sides=sides, stage=0.55, tint=0.45)  # the ceiling under the dome
    OB.ring_roof(b, rng, cx, cy, r1 + 0.22, z1 + 0.02, lr + 0.05, top, stage=(0.82, 0.94), bow=-0.5 * r / 1.5, dome=True)
    if b.detail:
        for k in range(8):  # the dome's orichalc ribs over its tiles
            a = 2 * math.pi * (k + 0.5) / 8
            pts = []
            for j in range(13):
                f = j / 12
                rr = r1 + 0.22 - (r1 + 0.22 - lr - 0.05) * f
                zz = z1 + 0.02 + (top - z1 - 0.02) * f + 0.5 * r / 1.5 * math.sin(math.pi * f) + 0.09
                pts.append((cx + rr * math.cos(a), cy + rr * math.sin(a), zz))
            b.tube_path(_T(pts), t(0.04), "orichalc", sides=6, stage=0.95, tint=0.6)
    z_l = top - 0.1
    b.solid("lantern", t(cx - lr), t(cy - lr), t(z1), t(cx + lr), t(cy + lr), t(z_l + 1.3))  # borne by the ceiling
    b.lathe(t(cx), t(cy), t(z_l), [(t(lr), 0), (t(lr), t(0.32)), (t(lr + 0.06), t(0.36)), (t(lr + 0.06), t(0.4)), (t(0.0), t(0.4))],
            "marble", sides=20 if b.detail else 8, stage=0.95, tint=0.66)
    b.lathe(t(cx), t(cy), t(z_l + 0.4), [(t(lr + 0.04), 0), (t(0.17), t(0.14)), (t(0.05), t(0.22)), (t(0.0), t(0.23))], "orichalc",
            sides=20 if b.detail else 8, stage=0.96, tint=0.6)
    SA._trident(b, cx, cy, z_l + 0.6, 0.7, 0.026)
    return zb


@makes("plant")
def topiary_pots(b, rng, spots, z=PAVE, h=1.5, r=0.4):
    """Box clipped into spirals in turquoise pots (bo_atlantis_ae, the topiary garden)."""
    for x, y in spots:
        A._spiral_tree(b, x, y, z, h, r, rng, "topiary %.1f %.1f" % (x, y))


def ground(b, rng, w):
    """The plot's ground paved with irregular slabs of the Atlantean stones (bo_atlantis_ae.pave)."""
    A.pave(b, w, rng)


def build_minor(b, rng):
    """The small shrine (3 x 3 tiles, 6 x 6 m): one tier 0.9 m high with its steps south, on it the open round temple of
    six columns under a turquoise dome, inside it Poseidon in bronze (the sculpture) on a pedestal; topiary in pots
    by the steps."""
    b.wonk = 0.6
    g = random.Random("shrine minor")
    ground(b, rng, 6.0)
    rect = (0.7, 0.45, 5.3, 4.55)
    z1 = 1.02
    tier(b, g, rect, PAVE, z1, "tier 1", stair=(2.2, 3.8))
    SA._stair(b, g, 2.2, 3.8, rect[3], 5.55, PAVE, z1, "stairs")
    corner_shells(b, rect, z1, R=0.26)
    cx, cy = 3.0, 2.5
    zb = monopteros(b, rng, cx, cy, z1, 1.45, 6, 3.0, 0.15)
    zt = MO.die(b, cx, cy, zb, 0.32, 0.55, meander=False, body="teal_stone")
    topiary_pots(b, rng, ((1.2, 5.25), (4.8, 5.25)), h=1.3, r=0.33)
    b.scaffold(height=t(7.2), area=(t(0.5), t(0.25), t(5.5), t(4.75)), base=0.0)
    D.grass(b, rng, n=24)
    return [(cx, cy, zt, 1.75, 1.1, zb + 3.0 + 0.32 - 0.06 - 0.12)]  # inside the columns, under the dome's ceiling


def build_standard(b, rng):
    """The shrine (6 x 6 tiles, 12 x 12 m): two tiers (1.5 m each) with their steps south; on the upper one a round
    basin of water, in it Poseidon in white marble on a tall pedestal of turquoise stone (the statue level,
    data/monuments.json); orichalc scallops on the tiers' corners, topiary in pots on the lower tier and by the
    steps."""
    b.wonk = 0.35
    g = random.Random("shrine standard")
    ground(b, rng, 12.0)
    r1, r2 = (0.8, 0.6, 11.2, 9.8), (2.8, 2.2, 9.2, 7.9)
    z1, z2 = 1.6, 3.1
    tier(b, g, r1, PAVE, z1, "tier 1", stair=(4.6, 7.4))
    tier(b, g, r2, z1, z2, "tier 2", stage=0.2, stair=(5.0, 7.0))
    SA._stair(b, g, 4.6, 7.4, r1[3], 11.5, PAVE, z1, "stairs 1")
    SA._stair(b, g, 5.0, 7.0, r2[3], 9.55, z1, z2, "stairs 2")
    corner_shells(b, r1, z1, R=0.34)
    corner_shells(b, r2, z2, R=0.38)
    cx, cy = 6.0, 4.95
    A.basin(b, "basin", cx, cy, 2.0, z2, z2 + 0.5, wall=0.14)
    A.pool_face(b, cx, cy, 1.87, z2 + 0.42, n=40 if b.detail else 12, ripples=(1, 0.8, math.pi / 2))
    zt = MO.die(b, cx, cy, z2 + 0.06, 0.72, 1.75, body="teal_stone")
    topiary_pots(b, rng, ((2.05, 9.05), (9.95, 9.05), (2.05, 1.35), (9.95, 1.35)), z=z1, h=1.6, r=0.38)
    topiary_pots(b, rng, ((3.7, 11.2), (8.3, 11.2)), h=1.4, r=0.35)
    b.scaffold(height=t(z2 + 1.8 + 4.4 * 1.25), area=(t(cx - 1.2), t(cy - 1.2), t(cx + 1.2), t(cy + 1.2)), base=t(z2))
    D.grass(b, rng, n=40)
    return [(cx, cy, zt, 4.4, 1.8, None)]  # over the basin's water, inside its rim


def build_major(b, rng):
    """The great shrine (8 x 8 tiles, 16 x 16 m): two tiers (1.2 and 1.3 m) with their steps south; on the upper one
    the round temple of the citadel's kind (bo_sanctuary._temple_dome) on a smaller scale: three round steps, ten
    columns, a turquoise ring roof, the drum of the cella with its orichalc door south, the dome with orichalc ribs,
    the lantern and the trident; Poseidon in bronze on a pedestal at each corner of the lower tier (the four
    sculptures); orichalc scallops on the tiers' corners; topiary in pots by the steps."""
    b.wonk = 0.25
    g = random.Random("shrine major")
    ground(b, rng, 16.0)
    r1, r2 = (0.8, 0.6, 15.2, 13.6), (3.4, 2.6, 12.6, 10.9)
    z1, z2 = 1.3, 2.6
    tier(b, g, r1, PAVE, z1, "tier 1", stair=(6.4, 9.6))
    tier(b, g, r2, z1, z2, "tier 2", stage=0.2, stair=(6.8, 9.2))
    SA._stair(b, g, 6.4, 9.6, r1[3], 15.2, PAVE, z1, "stairs 1")
    SA._stair(b, g, 6.8, 9.2, r2[3], 12.3, z1, z2, "stairs 2")
    corner_shells(b, r1, z1, R=0.36)
    corner_shells(b, r2, z2, R=0.4)
    tc = (8.0, 6.6)
    base = z2 + 0.6
    col_top = base + 3.0
    drum_top = col_top + 1.45
    with SA._level(CT_TC=tc, CT_Z2=z2, CT_PODIUM=((3.5, 0.2), (3.28, 0.4), (3.06, 0.6)), CT_BASE=base, CT_COLS=(2.75, 10, 0.21),
                   CT_COL_TOP=col_top, CT_ARCH=(2.5, 3.02, col_top, col_top + 0.34), CT_DRUM=(1.9, 0.28, drum_top),
                   CT_DOME_TOP=drum_top + 1.7):
        SA._temple_dome(b, rng)
    fy = tc[1] + 1.9  # the drum's face: the door's orichalc panels just before it
    b.prop("temple door", t(tc[0] - 0.66), t(fy + 0.005), t(base + 0.02), t(tc[0] + 0.66), t(fy + 0.075), t(base + 2.68))
    spots = []
    for x, y in ((2.1, 1.85), (13.9, 1.85), (2.1, 12.35), (13.9, 12.35)):
        zt = MO.die(b, x, y, z1, 0.42, 0.9, body="teal_stone")
        spots.append((x, y, zt, 2.0, 0.65, None))  # clear of the upper tier and of the corner's scallop
    topiary_pots(b, rng, ((5.3, 15.2), (10.7, 15.2)), h=1.5, r=0.38)
    b.scaffold(height=t(drum_top + 3.0), area=(t(tc[0] - 3.7), t(tc[1] - 3.7), t(tc[0] + 3.7), t(tc[1] + 3.7)), base=t(z2))
    D.grass(b, rng, n=50)
    return spots


BUILD = {"shrine_minor": build_minor, "shrine_standard": build_standard, "shrine_major": build_major}

# The gods (data/gods.json) and their colossi: the function, its standing height (m) and the module constants it
# reads for its place, its pedestal and its height (bo_sanctuary.py). Poseidon and Zeus are built here.
GODS = ("zeus", "poseidon", "hades", "hera", "demeter", "athena", "artemis", "apollo", "atlas", "ares", "hephaestus",
        "aphrodite", "hermes", "dionysus")
COLOSSI = {"dionysus": ("colossus", 3.4, "GOD", "GOD_DIE"), "hermes": ("hermes_colossus", 3.1, "GOD", "GOD_DIE"),
           "aphrodite": ("aphrodite_colossus", 3.4, "GOD", "GOD_DIE"), "ares": ("ares_colossus", 3.4, "ARES_GOD", "GOD_DIE"),
           "hephaestus": ("heph_colossus", 3.4, "HEPH_GOD", "GOD_DIE"), "artemis": ("artemis_colossus", 3.4, "ARTEMIS_GOD", "GOD_DIE"),
           "apollo": ("apollo_colossus", 3.4, "ARTEMIS_GOD", "GOD_DIE"), "athena": ("athena_colossus", 3.4, "ATHENA_GOD", "GOD_DIE"),
           "atlas": ("atlas_colossus", 4.2, "ATLAS_GOD", "ATLAS_DIE"), "demeter": ("demeter_colossus", 3.8, "DEM_GOD", "DEM_DIE"),
           "hera": ("hera_colossus", 4.0, "HERA_GOD", "HERA_DIE"), "hades": ("hades_colossus", 4.6, "HD_GOD", "HD_DIE")}
POSEIDON_H = 3.4  # this module's Poseidon, built at the colossi's size like them
ZEUS_S = 3.0  # the enthroned Zeus's scale (bo_sanctuary._enthroned); seated he stands about 1.35 x it high


@contextlib.contextmanager
def _no_pedestal():
    """The colossus on the shrine's pedestal: its own pedestal (bo_monuments.die) and the wreath on it left out."""
    die, wreath = MO.die, MO.wreath
    MO.die = lambda b, cx, cy, z, dw, dh, **kw: z + dh
    MO.wreath = lambda *a, **kw: None
    try:
        yield
    finally:
        MO.die, MO.wreath = die, wreath


def _native(b, rng, god_id, cx, cy, z):
    """The god at its colossus's size standing on (cx, cy, z). Returns its standing height (m)."""
    if god_id == "poseidon":
        globals()["god"](b, cx, cy, z, POSEIDON_H)
        return POSEIDON_H
    if god_id == "zeus":
        m = b.mark()
        SA._enthroned(b, cx, cy - 0.1 * ZEUS_S, z, ZEUS_S)
        b.solid_since("god", m)
        return 1.35 * ZEUS_S
    if god_id == "hermes" and not b.detail:  # his far view thicker: it stands alone, not among a sanctuary's parts
        m = b.mark()
        HE.hermes(b, cx, cy, z, s=1.8, yaw=0.5, bulk=2.0)
        b.solid_since("colossus", m)
        return COLOSSI["hermes"][1]
    fn, h, at, die = COLOSSI[god_id]
    at_xy = (cx - 0.3, cy) if god_id == "hermes" else (cx, cy)  # Hermes stands 0.3 east of GOD
    with _no_pedestal(), SA._level(PAVE=z, **{at: at_xy, die: (0.3, 0.0)}):
        getattr(SA, fn)(b, rng)
    return h


def _scale_since(b, mark, solids, props, o, f):
    """Everything built since `mark` (faces) and `solids`, `props` (counts) scaled by f about o (x, y, z in m)."""
    ox, oy, oz = t(o[0]), t(o[1]), t(o[2])
    b.bm.faces.ensure_lookup_table()
    vs = {v for i in range(mark, len(b.bm.faces)) for v in b.bm.faces[i].verts}
    for v in vs:
        v.co.x, v.co.y, v.co.z = ox + f * (v.co.x - ox), -oy + f * (v.co.y + oy), oz + f * (v.co.z - oz)
    box = lambda a: (ox + f * (a[0] - ox), oy + f * (a[1] - oy), oz + f * (a[2] - oz), ox + f * (a[3] - ox), oy + f * (a[4] - oy),
                     oz + f * (a[5] - oz))
    b.solids[solids:] = [(n, box(a), blk) for n, a, blk in b.solids[solids:]]
    b.props[props:] = [(n, box(a)) for n, a in b.props[props:]]


def statue(b, rng, god_id, cx, cy, z, h, room, ceiling):
    """The god standing h m high on the pedestal's top (cx, cy, z): its colossus scaled down, then further if it
    reaches more than `room` m out from the axis or over `ceiling` (m over the ground)."""
    m, ns, np_ = b.mark(), len(b.solids), len(b.props)
    f = h / _native(b, rng, god_id, cx, cy, z)
    b.bm.faces.ensure_lookup_table()
    vs = [v.co for i in range(m, len(b.bm.faces)) for v in b.bm.faces[i].verts]
    reach = max(math.hypot(v.x - t(cx), -v.y - t(cy)) for v in vs) / t(1.0)
    top = max(v.z for v in vs) / t(1.0) - z
    f = min(f, room / reach) if reach > 0 else f
    if ceiling is not None and top > 0:
        f = min(f, (ceiling - z) / top)
    _scale_since(b, m, ns, np_, (cx, cy, z), f)


def statue_model(b, rng, size, god_id):
    """The god of a shrine of `size` alone: the shrine is built for its pedestals, collisions and supports, then its
    faces taken away, the god's kept (the game draws the shrine and the god as two models in one place)."""
    spots = BUILD[size](b, rng)
    m = b.mark()
    for x, y, z, h, room, ceiling in spots:
        statue(b, random.Random("shrine god %s %.1f %.1f" % (god_id, x, y)), god_id, x, y, z, h, room, ceiling)
    b.bm.faces.ensure_lookup_table()
    bmesh.ops.delete(b.bm, geom=[b.bm.faces[i] for i in range(m)], context="FACES")
    b.roof_spans = [(a - m, e - m, own) for a, e, own in b.roof_spans if a >= m]  # face ranges: the god's now first
    b.bodies = [{f for f in body if f.is_valid} for body in b.bodies]
