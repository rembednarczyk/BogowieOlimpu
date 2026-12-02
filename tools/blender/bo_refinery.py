"""The orichalc refinery (P:9; data/buildings.json, data/production.json; docs/STYL-BUDOWLI.md ch. 45).

Mechanics unchanged (data/production.json, data/building_stats.json, data/buildings.json): the refinery 2x2 by a road,
Atlantis only, 16 workers, a risk of fire and of collapse; three metallurgists dig orichalc ore at the rocks within
reach (P:9: rock with red nuggets) and bring 25 units a trip (core/extraction.cpp: a load every 100 units); up to 4
loads wait for the cart (kExtractionStock), which takes them to a tower or a frigate wharf in need, a trade post
exporting it, or a storehouse, never straight to a building site. Pattern (S-008, eZeus buildings/erefinery.cpp,
analysis only): a resource-gathering building like the foundry, the raw ore counted in it, a work overlay.

The same works as the foundry's, so that the metal is made the same way (owner 2026-12-02: "upewnij się, że workflow
wytwarzania orychalku jest spójny ... daj ten sam piec co do brązu"): the foundry's plan, its ore baskets (here lumps
of rock with red nuggets), its domed furnace with the bellows and their beam, the tap hole, the channel and the two
moulds (here molten orichalc, `molten_orichalc`), the ingots waiting for the cart (here orichalc, sparkling red), the
charcoal and the tool rack, and its work loop (bo_foundry.work_loop), all by bo_foundry's own functions. Its own: the
hall in the look of Atlantis (ch. 6: whitewashed brick under brown tiles, a workshop, R-018; a sea-blue dado at the
walls' foot, the door framed in orichalc, an orichalc shell on the east gable) and its stories.
"""
import math
import random

import bo_detail as D
import bo_foundry as FO
import bo_growers as GR
import bo_sculpt as K
from bo_detail import t
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

WALL_Z, WALL_H = FO.WALL_Z, FO.WALL_H
STORIES = {"trident": "ołtarzyk Posejdona: ołtarz z trójzębem z orichalku opartym o niego",
           "scales": "waga: stół z wagą szalkową, samorodki orichalku w misce",
           "shell": "muszla: wielka muszla z orichalku na słupie, znak warsztatu"}


def shell_fan(b, cx, cy, z, size, normal=(0, 1), part="orichalc", stage=0.9, ribs=7, tint=0.6):
    """A scallop shell standing upright on a wall: its hinge at (cx, cy, z), its face out along `normal` (plot x, y:
    (0, 1) south, (1, 0) east), ribs fanned up from the hinge, `size` the longest rib (m)."""
    nx, ny = normal
    sx_, sy_ = ny, -nx  # along the wall
    for k in range(ribs):
        g = math.radians(-75 + 150 * k / (ribs - 1))
        us, uz = math.sin(g), math.cos(g)
        ln = size * (0.78 + 0.22 * (1.0 - abs(k - (ribs - 1) / 2) / ((ribs - 1) / 2)))
        cen = (cx + sx_ * us * ln / 2 + nx * 0.01, cy + sy_ * us * ln / 2 + ny * 0.01, z + uz * ln / 2)
        b.obox(tuple(t(v) for v in cen), (t(sx_ * us * ln / 2), t(sy_ * us * ln / 2), t(uz * ln / 2)),
               (t(sx_ * uz * size * 0.11), t(sy_ * uz * size * 0.11), t(-us * size * 0.11)), (t(nx * 0.01), t(ny * 0.01), 0),
               part, stage=stage, tint=tint + 0.08 * (k % 2))

def hall(b, rng, wall):
    """The hall on the foundry's smithy's plan: whitewashed brick on its footing under brown tiles, its door south
    to the path, a window east; a sea-blue dado at the walls' foot on the faces the camera sees, the door framed in
    orichalc, an orichalc shell on the east gable (under the eaves a band and a shell over the door were in their
    shadow)."""
    x, y, w, d = FO.SMITHY
    DOOR = FO.DOOR
    D.footing(b, x - 0.05, y - 0.05, w + 0.1, d + 0.1, h=WALL_Z, rng=rng)
    wall(b, rng, x, y, w, d, WALL_Z, WALL_H, thick=0.34, part="brick", plaster="plaster",
         doors=[("s", DOOR[0], DOOR[1], DOOR[2])], windows=[("e", "mid", 0.4, 1.1, 0.35)])
    D.tiled_roof(b, x, y, w, d, WALL_Z + WALL_H, 0.7 * D.ROOF_STEEP, rng, along_x=True, overhang=0.25,
                 tiles="roof_brown", gable="plaster")
    face = y + d + 0.035  # the plaster's face on the south wall
    east = x + w + 0.035
    dx0, dx1 = x + DOOR[0], x + DOOR[0] + DOOR[1]
    # Set in the wall, covered by its box (ch. 3 point 6a).
    for bx0, bx1 in ((x - 0.035, dx0 - 0.06), (dx1 + 0.06, x + w + 0.035)):
        b.box(t(bx0), t(face), t(WALL_Z), t(bx1 - bx0), t(0.012), t(0.2), "blue_paint", stage=0.6)
    b.box(t(east), t(y - 0.035), t(WALL_Z), t(0.012), t(d + 0.07), t(0.2), "blue_paint", stage=0.6)
    for jx in (dx0 - 0.06, dx1):  # the orichalc frame: two jambs and a lintel
        b.cbox(t(jx), t(face), t(WALL_Z), t(0.06), t(0.03), t(DOOR[2]), t(0.006), "orichalc", stage=0.85, tint=0.55)
    b.cbox(t(dx0 - 0.09), t(face), t(WALL_Z + DOOR[2]), t(dx1 - dx0 + 0.18), t(0.035), t(0.07), t(0.006), "orichalc",
           stage=0.85, tint=0.6)
    shell_fan(b, east, y + d / 2, WALL_Z + WALL_H + 0.1, 0.28, normal=(1, 0), stage=0.88, ribs=7 if b.detail else 3)
    px0, px1 = FO.PATH
    b.solid("path", t(px0), t(y + d + 0.05), 0, t(px1), t(3.98), t(0.11), block="path")
    g = random.Random(b.name.replace("_lod1", "").replace("_ruin", "") + " path")
    yy = y + d + 0.1
    while yy < 3.75:
        for cx in (px0 + g.uniform(0.02, 0.06), px0 + 0.36 + g.uniform(0.0, 0.03)):
            b.cbox(t(cx), t(yy), 0, t(g.uniform(0.3, 0.33)), t(0.38), t(0.11), t(0.03), "stone_cool", stage=0.1,
                   tint=g.uniform(0.35, 0.65))
        yy += 0.45


def ore_lump(b, x, y, z, s, g, out):
    """A lump of orichalc ore: broken grey rock (ore_rock), angular and flattish, red-gold nuggets of orichalc in its
    upper faces (P:9: rock with red nuggets)."""
    k1, k2, k3 = g.uniform(0, 6.3), g.uniform(0, 6.3), g.uniform(0.15, 0.3)
    flat = g.uniform(0.55, 0.75)
    hz = s * 0.5 * flat
    cz = z + hz * (1.0 + k3) + 0.002 if z <= 0.001 else z + hz * 0.9

    def rfn(u, v, w):
        return s * 0.5 * (1.0 + k3 * math.sin(3 * u + k1) * math.cos(2 * w + k2)) / math.sqrt(u * u + (v / flat) ** 2 + w * w)
    K.blob(b, (x, y, cz), (1, 0, 0), (0, 0, 1), (0, 1, 0), rfn, "ore_rock", rings=3, segs=5, tint=g.uniform(0.1, 0.5))
    for k in range(g.choice((1, 2, 2, 3)) if b.detail else 0):  # the nuggets, small and round, half sunk in the rock
        a = g.uniform(0, 2 * math.pi)
        off = s * g.uniform(0.0, 0.25)
        pr = s * g.uniform(0.12, 0.2)
        K.blob(b, (x + off * math.cos(a), y + off * math.sin(a), cz + hz * 0.85 - off * 0.3), (1, 0, 0), (0, 0, 1),
               (0, 1, 0), lambda u, v, w, pr=pr: pr, "orichalc", rings=3, segs=5, tint=g.uniform(0.4, 0.8))

@D.finishing  # goods and the story come last when it is built (STYL-BUDOWLI ch. 3 point 13)
def story(b, rng, name):
    """South of the furnace, between the orichalc and the path (x 1.45-2.45, y 2.95-3.95), as the foundry's."""
    if name == "trident":  # Poseidon's altar, an orichalc trident leant against it (owner 2026-12-02: "trójząb
        # oprzyj o ołtarzyk")
        ax, ay = 1.6, 3.25  # the altar's north-west corner: 0.5 x 0.36 m, 0.78 m high
        GR._altar(b, ax, ay)
        lean, L = 0.25, 1.4  # from the upright; the shaft rests on the altar's top edge (y 3.64, z 0.78)
        x = ax + 0.25
        fy, fz = 3.64 + 0.78 * math.tan(lean) + 0.02, 0.016 * math.sin(lean) + 0.001  # its butt on the ground
        # in front of the altar, lifted by its tilted end's rim (it went 4 mm under the ground)
        top_y, top_z = fy - L * math.sin(lean), L * math.cos(lean)
        b.prop("trident foot", t(x - 0.03), t(ay + 0.4), 0, t(x + 0.03), t(fy + 0.03), t(0.79))
        b.prop("trident head", t(x - 0.16), t(top_y - 0.1), t(0.79), t(x + 0.16), t(fy), t(top_z + 0.3))
        hx = lambda f: (x, fy + (top_y - fy) * f, fz + (top_z - fz) * f)
        b.log(tuple(t(v) for v in hx(0.0)), tuple(t(v) for v in hx(0.8)), t(0.016), sides=8 if b.detail else 4, stage=0.95)
        ux, uy, uz = 0.0, (top_y - fy) / 1.55, (top_z - fz) / 1.55  # along the shaft
        cx, cy, cz = hx(0.8)
        b.obox((t(cx), t(cy), t(cz)), (t(0.14), 0, 0), (0, t(uz * 0.015), t(-uy * 0.015)), (0, t(uy * 0.015), t(uz * 0.015)),
               "orichalc", stage=0.95, tint=0.6)  # the cross bar
        for k, dx in enumerate((-0.125, 0.0, 0.125)):  # the prongs, the middle one longer, each with a barbed point
            ln = 0.28 if k == 1 else 0.22
            p0 = (cx + dx, cy, cz)
            p1 = (cx + dx, cy + uy * ln, cz + uz * ln)
            b.tube_path([tuple(t(v) for v in p0), tuple(t(v) for v in p1)], t(0.012), "orichalc", sides=6 if b.detail else 3,
                        stage=0.95, tint=0.65)
            if b.detail:
                K.revolve(b, p1, (ux, uy, uz), [(0.022, 0.0), (0.0, 0.06)], "orichalc", sides=6, stage=0.95, tint=0.7)
    elif name == "scales":  # a table with a balance, nuggets of orichalc in a bowl
        sx, sy = 1.95, 3.45
        b.prop("table", t(sx - 0.42), t(sy - 0.3), 0, t(sx + 0.42), t(sy + 0.3), t(0.72))
        for xx in (sx - 0.34, sx + 0.34):
            for yy in (sy - 0.22, sy + 0.22):
                b.box(t(xx - 0.025), t(yy - 0.025), 0, t(0.05), t(0.05), t(0.68), "wood", stage=0.9, tint=0.45)
        b.cbox(t(sx - 0.42), t(sy - 0.3), t(0.68), t(0.84), t(0.6), t(0.04), t(0.008), "wood", stage=0.9, tint=0.55)
        b.prop("balance", t(sx - 0.3), t(sy - 0.08), t(0.72), t(sx + 0.12), t(sy + 0.08), t(1.1))
        b.lathe(t(sx - 0.09), t(sy), t(0.72), [(t(0.05), 0), (t(0.05), t(0.02)), (t(0.012), t(0.03)), (t(0.012), t(0.34)),
                                               (t(0.0), t(0.34))], "bronze", sides=10 if b.detail else 4, stage=0.94)
        b.box(t(sx - 0.25), t(sy - 0.008), t(1.04), t(0.32), t(0.016), t(0.016), "bronze", stage=0.94)  # the beam
        for k, px in enumerate((sx - 0.24, sx + 0.06)):
            if b.detail:
                for dy in (-0.04, 0.04):
                    b.tube_path([(t(px), t(sy), t(1.04)), (t(px), t(sy + dy), t(0.86))], t(0.002), "rope", sides=3,
                                stage=0.95)
            b.lathe(t(px), t(sy), t(0.84), [(t(0.0), 0), (t(0.06), t(0.015)), (t(0.065), t(0.02)), (t(0.0), t(0.018))],
                    "bronze", sides=12 if b.detail else 4, stage=0.95)  # a pan, hung from the beam
        g = random.Random(b.name.replace("_lod1", "") + " nuggets")
        b.prop("bowl", t(sx + 0.16), t(sy - 0.12), t(0.72), t(sx + 0.38), t(sy + 0.1), t(0.8))
        b.lathe(t(sx + 0.27), t(sy - 0.01), t(0.72), [(t(0.05), 0), (t(0.1), t(0.05)), (t(0.11), t(0.07)), (t(0.095), t(0.07)),
                                                      (t(0.07), t(0.03)), (t(0.0), t(0.025))], "roof_tile",
                sides=14 if b.detail else 6, stage=0.95, tint=0.4)
        for k in range(9 if b.detail else 0):
            a, rr = g.uniform(0, 2 * math.pi), g.uniform(0.0, 0.06)
            K.blob(b, (sx + 0.27 + rr * math.cos(a), sy - 0.01 + rr * math.sin(a), 0.765), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda u, v, w: 0.014, "orichalc", rings=3, segs=5, tint=g.uniform(0.5, 0.85))
    else:  # shell: a great shell of orichalc on a post, the works' sign
        sx, sy = 1.95, 3.45
        b.prop("shell sign", t(sx - 0.32), t(sy - 0.1), 0, t(sx + 0.32), t(sy + 0.12), t(1.7))
        b.cbox(t(sx - 0.15), t(sy - 0.08), 0, t(0.3), t(0.16), t(0.12), t(0.015), "stone_cool", stage=0.9, tint=0.5)
        b.box(t(sx - 0.05), t(sy - 0.05), t(0.12), t(0.1), t(0.1), t(1.1), "dark_wood", stage=0.9, tint=0.4)
        shell_fan(b, sx, sy + 0.05, 1.22, 0.42, stage=0.95, ribs=9 if b.detail else 5, tint=0.55)


def build(b, rng, story_name, wall):
    hall(b, rng, wall)
    FO.ore(b, rng, "orichalc", ore_lump)
    FO.furnace(b, rng)
    FO.tapping(b, rng, "orichalc", "molten_orichalc")
    FO.stock(b, rng, "orichalc")
    FO.rack(b, rng)
    FO.charcoal(b, rng)
    story(b, rng, story_name)
    D.grass(b, rng, 10)
    b.scaffold(height=t(3.0))
    FO.work_loop(b)
