"""The game's building models, built in code (docs/ASSETY.md, R-017): stylized realism from Greek domestic and
public architecture (rammed earth and mudbrick on stone footings, lime plaster, terracotta tiles, timber), our own
shapes, nothing from the reference game.

Before building a new model or checking one: read docs/STYL-BUDOWLI.md (the style, the build steps of ch. 3, the
known faults of ch. 4, the stories, the materials, the chapter of the building's category) and go through ch. 3
point by point.

Usage: blender -b --factory-startup --python tools/blender/models.py -- [out_dir] [model ...]
Writes <out_dir>/<model>.glb (default game/models) and game/models/provenance.json.
"""
import json
import os
import pathlib
import re
import sys

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import math  # noqa: E402
import random  # noqa: E402

import bo_asset as A  # noqa: E402
import bo_detail as D  # noqa: E402
import bo_story as S  # noqa: E402
import bo_collapse as C  # noqa: E402
import bo_sculpt as K  # noqa: E402
from bo_detail import t  # noqa: E402
from bo_asset import FOUNDATION, WALLS, ROOF, M  # noqa: E402
from bo_asset import makes  # noqa: E402  (B-036: where a material of a thing may be used)

MODELS = {}

# The proportions under comparison (owner, 2026-11-28, docs/STYL-BUDOWLI.md): "A" the houses as they are, "B"
# nearer the reference's sprites (eZeus): low and squat up to level 5 (roofs at the plans' rise, the row house's
# storeys lower), rising only at levels 6-7. BO_PROPORTION=B exports B; A stays the game's until the owner picks.
PROFILE = os.environ.get("BO_PROPORTION", "B")  # B chosen by the owner, 2026-11-28
LOW_STOREYS = {"A": (2.3, 2.1, 1.9), "B": (2.0, 1.85, 1.7), "C": (2.0, 1.85, 1.7)}  # the row house: storeys, doors
# "C": B and the flat and the city house with lower storeys too (ground floor, upper floor: how much lower).
HIGH_DROP = {6: (-0.25, -0.2), 7: (-0.3, -0.25)}


def model(name, building, note):
    def wrap(fn):
        MODELS[name] = (fn, building, note)
        return fn
    return wrap


# The seven levels of the common house (data/housing.json), each its own silhouette on a 2x2 plot (4 x 4 m):
# the level reads from afar (docs/08-OPRAWA.md). Built brick by brick and tile by tile (bo_detail); b.detail
# False gives the far view (LOD1). Positions in metres from the plot's north-west corner.
def _room(b, rng, x, y, w, d, z, h, thick=0.38, part="mudbrick", plaster=None, doors=(), windows=(), stage=(0.08, 0.5),
          block=None, ornate=False, group="main", wreath=False):
    """Four walls of a room; doors and windows as (side, at[, w]) with side "n", "s", "w" or "e"."""
    walls = {"n": D.Wall(x, y, w, "x", z, h, thick), "s": D.Wall(x, y + d, w, "x", z, h, thick, outward=-1),
             "w": D.Wall(x, y + thick, d - 2 * thick, "y", z, h, thick),
             "e": D.Wall(x + w, y + thick, d - 2 * thick, "y", z, h, thick, outward=-1)}
    for side, at, *rest in doors:
        walls[side].door(at, *rest)
    for side, at, *rest in windows:
        walls[side].window(at, *rest)
    # An opening stays in its own wall: in the front and back walls (their full width) clear of the side walls'
    # thickness at both ends, in the side walls within their length (2026-11-29: the works office's door ran into
    # the east wall and left a slit at the corner).
    for msg in D.openings_in_corners(walls, thick, w) + D.side_windows_off_centre(walls):
        if os.environ.get("BO_AUDIT"):  # the audit lists every one
            print("CORNER" if "corner" in msg else "SIDEWIN", b.name + ": " + msg)
        else:
            raise ValueError(b.name + ": " + msg)
    for wall in walls.values():
        wall.ornate = ornate
        wall.wreath = wreath
        D.brick_wall(b, wall, rng, part=part, stage=stage, plaster=plaster, block=block, group=group)


def _dress(b, story, level, rng):
    b.mirror = S.STORIES[story]["mirror"]
    left = S.dress(b, story, level, rng)
    if left:
        print("NO ROOM in %s for %s" % (b.name, ", ".join(left)))


_acroteria = D.acroteria  # palmettes on the gables (bo_detail)


# The goods a level needs to grow (data/housing.json: Fd food from level 2, W water from 3, Fl fleece from 4, Oil
# olive oil from 6) stand by the house from that level on; those it keeps show only while it holds them.

@model("common_housing_2", "common_housing", "chata z gliny: cegła suszona na kamiennym cokole, strzecha ze źdźbłami na okapie, drewno ułożone przy ścianie, pieniek z siekierą; worki ze zbożem i kosz cebuli, gdy dom ma żywność")
def hut(b, rng, story=None):
    acc = S.STORIES[story]["accent"] if story else {}
    D.footing(b, 0.5, 0.7, 3.0, 2.6, h=0.25, rng=rng)
    _room(b, rng, 0.6, 0.8, 2.8, 2.4, 0.25, 1.9, thick=0.36, doors=[("s", 0.9, 0.8, 1.6)], plaster=acc.get("walls"),
          windows=[("e", "mid", 0.40, 0.95, 0.35)])
    D.thatch_roof(b, 0.6, 0.8, 2.8, 2.4, 2.15, 1.35 * D.ROOF_STEEP, rng, hip=0.3, overhang=0.35)
    D.woodpile(b, 3.55, 0.85, rng, along_x=False, length=1.0)
    D.pithos(b, 0.3, 3.62, scale=0.9, rng=rng, lid=True)
    with D.goods(b, "food"):
        D.sack(b, 0.95, 3.72, scale=0.8, rng=rng)
        D.sack(b, 1.36, 3.74, scale=0.72, rng=rng, name="sack 2")
        D.basket(b, 2.85, 3.72, "onions", rng=rng)
    if story:
        S.slot(b, "north", 0.5, 0.02, 3.5, 0.66)
        S.slot(b, "west", 0.02, 0.75, 0.47, 3.25, "strip")
        S.slot(b, "east", 3.53, 1.95, 3.98, 3.3, "strip")
        _dress(b, story, 2, rng)
    D.grass(b, rng, 38)
    b.scaffold(height=2.4 * M)


@model("common_housing_1", "common_housing", "namiot: drewniany szkielet obciągnięty płótnem i skórami, palenisko, drewno i pitos")
def shelter(b, rng, story=None):
    """Level 1: a small shelter of cloth and hides, of a family's own shape (owner, 2026-11-28: smaller, of
    different sizes and shapes, at most half the plot with its eaves, nothing like an army's tents): the
    shepherds a round tent of hides on poles, the potters a lean-to open at the front over their work, the
    gardeners (and the plain house) a small ridge tent. Set off the plot's middle, the yard round it."""
    roof_part, wall_part = S.STORIES[story]["accent"]["tent"] if story else ("linen", "hide")
    if story == "shepherds":
        box, door = _round_tent(b, rng, 2.15, 1.85, 1.3, 1.95, roof_part, wall_part)
    elif story == "potters":
        box, door = _lean_to(b, rng, 0.55, 0.75, 3.35, 2.35, 2.05, 1.45, roof_part, wall_part)
    elif story == "gardeners":
        box, door = _ridge_tent(b, rng, 1.25, 0.85, 3.45, 2.65, 1.3, 2.15, roof_part, wall_part)
    else:
        box, door = _ridge_tent(b, rng, 0.9, 0.9, 3.3, 2.9, 1.35, 2.25, roof_part, wall_part)
    D.woodpile(b, 0.02, 1.2, rng, along_x=False, length=0.85, depth=0.3, height=0.5, block=False)
    D.pithos(b, 0.3, 3.7, scale=0.8, rng=rng, lid=True)
    if story:  # the ground round the shelter, the door's way kept clear
        bx0, by0, bx1, by1 = box
        if by0 > 0.45:
            S.slot(b, "north", 0.1, 0.02, 3.9, by0 - 0.1)
        if by1 < 3.55:
            S.slot(b, "south west", 0.45, by1 + 0.1, door - 0.5, 3.98)
            S.slot(b, "south east", door + 0.5, by1 + 0.1, 3.95, 3.98)
        if 4.0 - bx1 > 0.3:
            S.slot(b, "east", bx1 + 0.08, by0, 3.98, by1, "strip")
        if bx0 > 0.6:
            S.slot(b, "west", 0.35, by0, bx0 - 0.08, by1, "strip")
        _dress(b, story, 1, rng)
    D.grass(b, rng, 40)


def _fire(b, x, y):
    if not b.detail:  # the far view: the hearth's ring of stones and its ash, in fewer sides
        b.lathe(t(x), t(y), 0, [(t(0.24), 0), (t(0.26), t(0.04)), (t(0.19), t(0.06))], "stone", sides=8, stage=0.2)
        return
    if b.detail:
        b.lathe(t(x), t(y), 0, [(t(0.24), 0), (t(0.26), t(0.04)), (t(0.19), t(0.06))], "stone", sides=20, stage=0.2)
@makes("cloth", "hide")


def _ridge_tent(b, rng, x0, y0, x1, y1, eave, ridge, roof_part, wall_part):
    """A small ridge tent: forked posts at the ends, a ridge pole, the cloth over it, hide walls, the door flap
    rolled up in the south side, guy ropes to pegs. Returns its box with eaves and its door's x."""
    b.solid("tent", t(x0 - 0.17), t(y0 - 0.14), 0, t(x1 + 0.17), t(y1 + 0.14), t(ridge + 0.2))
    mid, dc = (y0 + y1) / 2, (x0 + x1) / 2
    posts = 3  # the far view the same posts as the close one, fewer sides
    for i in range(posts + 1):  # the side posts along both eaves
        px = x0 + (x1 - x0) * i / posts
        for py in (y0, y1):
            b.log((t(px), t(py), 0), (t(px), t(py), t(eave - 0.03)), t(0.045), sides=12 if b.detail else 5, stage=0.15,
                  tint=rng.uniform(0.3, 0.7))  # under the eave pole: nothing comes out through the cloth (ch. 3 4a)
    for px in (x0 - 0.02, x1 + 0.02):  # the forked posts and the ridge pole
        b.log((t(px), t(mid), 0), (t(px), t(mid), t(ridge - 0.04)), t(0.06), sides=14 if b.detail else 6, stage=0.2)
        if b.detail:  # the fork holding the ridge pole, its tips under the cloth
            for side in (-1, 1):
                b.tube_path([(t(px), t(mid), t(ridge - 0.1)), (t(px), t(mid + side * 0.06), t(ridge - 0.04))],
                            t(0.024), "bark", sides=8, stage=0.2)
    b.log((t(x0 - 0.12), t(mid), t(ridge)), (t(x1 + 0.12), t(mid), t(ridge)), t(0.05), sides=14 if b.detail else 6,
          stage=0.3)
    for py in (y0, y1):
        b.log((t(x0 - 0.08), t(py), t(eave)), (t(x1 + 0.08), t(py), t(eave)), t(0.035), sides=12 if b.detail else 5,
              stage=0.35)
    nu, nv = (36, 12) if b.detail else (12, 3)
    wave = {-1: rng.uniform(0, 6), 1: rng.uniform(0, 6)}

    def roof(side):
        def fn(u, v):  # over the ridge pole and the eave pole (7 and 5 cm over their axes), sagging between
            ey = y0 if side < 0 else y1
            vp = abs(ey - mid) / (abs(ey - mid) + 0.1)  # where the eave pole is
            x = x0 - 0.1 + (x1 - x0 + 0.2) * u
            y = mid + (ey + side * 0.1 - mid) * v
            sag = 0.07 * math.sin(math.pi * min(v / vp, 1.0)) * (0.6 + 0.4 * abs(math.sin(u * math.pi * 3)))
            z = ridge + 0.07 + (eave + 0.05 - ridge - 0.07) * v / vp - sag + 0.013 * math.sin(u * 36.0 + wave[side]) * v
            return (t(x), t(y), t(z))
        return fn
    for side in (-1, 1):
        b.roof_surface(roof(side), nu, nv, roof_part, stage=0.7, tint=rng.uniform(0.35, 0.65))

    def wall(xa, ya, xb, yb, top0, top1):
        def fn(u, v):
            x, y = xa + (xb - xa) * u, ya + (yb - ya) * u
            top = top0 + (top1 - top0) * (1 - abs(2 * u - 1)) if top1 != top0 else top0
            nx, ny = (yb - ya), -(xb - xa)
            ln = max(math.hypot(nx, ny), 1e-6)
            out = 0.028 * math.sin(u * 40.0 + xa * 3.0) * (1.0 - v * 0.7) + 0.05 * (1.0 - v) ** 3
            return (t(x + nx / ln * out), t(y + ny / ln * out), t(top * v + 0.01))
        return fn
    b.surface(wall(x0, y0, x1, y0, eave, eave), nu, nv // 2 + 1, wall_part, stage=0.5, tint=rng.uniform(0.3, 0.7))
    b.surface(wall(x0, y0, x0, y1, eave, ridge), nu // 2, nv // 2 + 1, "linen", stage=0.55, tint=0.4)
    b.surface(wall(x1, y1, x1, y0, eave, ridge), nu // 2, nv // 2 + 1, "linen", stage=0.55, tint=0.6)
    for xa, xb in ((x0, dc - 0.38), (dc + 0.38, x1)):  # the south side, the door between
        b.surface(wall(xb, y1, xa, y1, eave, eave), max(2, nu // 3), nv // 2 + 1, wall_part, stage=0.5,
                  tint=rng.uniform(0.3, 0.7))
    if b.detail:
        b.tube_path([(t(dc - 0.42), t(y1 + 0.06), t(eave - 0.11)), (t(dc + 0.42), t(y1 + 0.06), t(eave - 0.11))], t(0.055),
                    wall_part, sides=14, stage=0.75)
        for cx, cy, gx, gy in ((x0, y0, x0 - 0.3, y0 - 0.4), (x1, y0, x1 + 0.3, y0 - 0.4), (x0, y1, x0 - 0.3, y1 + 0.4),
                               (x1, y1, x1 + 0.3, y1 + 0.4)):  # guy ropes to pegs
            gx, gy = min(max(gx, 0.08), 3.92), min(max(gy, 0.08), 3.92)
            b.tube_path([(t(cx), t(cy), t(eave)), (t(gx), t(gy), t(0.06))], t(0.008), "rope", sides=6, stage=0.8)
            b.log((t(gx), t(gy), 0), (t(gx), t(gy), t(0.12)), t(0.02), sides=8, stage=0.8)
            b.prop("peg %.1f %.1f" % (gx, gy), t(gx - 0.03), t(gy - 0.03), 0, t(gx + 0.03), t(gy + 0.03), t(0.13))
    _fire(b, dc, mid)
    return (x0 - 0.17, y0 - 0.14, x1 + 0.17, y1 + 0.14), dc
@makes("cloth", "hide")


def _round_tent(b, rng, cx, cy, r, h, roof_part, wall_part):
    """A round herdsman's hut: bent poles from a ring on the ground arched to a low dome, hides drawn over them
    in two bands (cloth above, darker hides low), sagging between the poles, a smoke hole at the top with a
    rope ring, the door a gap on the south with its flap folded back, stones on the hem."""
    b.solid("tent", t(cx - r - 0.06), t(cy - r - 0.06), 0, t(cx + r + 0.06), t(cy + r + 0.06), t(h + 0.1))
    n = 10 if b.detail else 6
    door, gap = math.pi / 2, 0.34  # the door faces south (+y)

    def dome(a, vv, out=0.0):  # vv 0 at the top, 1 at the ground: a low dome, a little bulging
        q = vv * math.pi / 2
        rr = 0.14 + (r - 0.14) * math.sin(q) ** 0.85 + out
        return (cx + rr * math.cos(a), cy + rr * math.sin(a), 0.035 + (h - 0.035) * math.cos(q))
    for k in range(n):  # the bent poles
        a = door + gap + (2 * math.pi - 2 * gap) * (k + 0.5) / n
        pts = [dome(a, 1.0 - m / 8, -0.01 if b.detail else -0.08) for m in range(9 if b.detail else 7)]  # far:
        # under the coarse hides, short of the smoke hole (the far view closes it)
        b.tube_path([tuple(t(v) for v in q) for q in pts], t(0.025), "bark", sides=6 if b.detail else 4, stage=0.2)
    for side in (-1, 1):  # the door frame
        a = door + side * gap
        pts = [dome(a, 1.0 - m / 8, -0.01 if b.detail else -0.08) for m in range(7)]
        b.tube_path([tuple(t(v) for v in q) for q in pts], t(0.03), "dark_wood", sides=6 if b.detail else 4, stage=0.2)
    nu, nv = (40, 14) if b.detail else (14, 8)  # far: 4 rows a band, so the dome reads round and over its poles

    def cover(v0, v1):
        def fn(u, v):
            vv = v0 + (v1 - v0) * v
            a = door + gap + (2 * math.pi - 2 * gap) * u
            sag = -0.05 * math.sin(math.pi * vv) * abs(math.cos(n * math.pi * u)) * min(1.0, u * n, (1.0 - u) * n)
            # between the poles, none on them nor at the door's frame
            return tuple(t(c) for c in dome(a, vv, sag + 0.03))
        return fn
    b.roof_surface(cover(0.12, 0.55), nu, nv // 2, roof_part, stage=0.7, tint=rng.uniform(0.4, 0.7))
    b.roof_surface(cover(0.55, 1.0), nu, nv // 2, wall_part, stage=0.5, tint=rng.uniform(0.3, 0.6))
    k_ = 16 if b.detail else 6  # the smoke hole's rim (the far view too: no hole open to the sky)
    ring = [tuple(t(c) for c in dome(2 * math.pi * k / k_, 0.12, 0.02)) for k in range(k_ + 1)]
    first = b.mark()  # the rope round the smoke hole is the hides' own hem: on the hides, through no roof
    b.tube_path(ring, t(0.02 if b.detail else 0.05), "rope", sides=6 if b.detail else 4, stage=0.72, caps=False)
    b.roof_span(first)
    if b.detail:
        for side in (-1, 1):  # the door flap, folded back on each side
            a = door + side * (gap + 0.02)
            def flap(u, v, a=a, side=side):
                return tuple(t(c) for c in dome(a + side * 0.3 * u, 0.5 + 0.5 * v, 0.05))
            b.surface(flap, 3, 4, wall_part, stage=0.75, tint=0.25)
        for k in range(14):  # stones holding the hem down
            a = door + gap + 0.1 + (2 * math.pi - 2 * gap - 0.2) * k / 13
            b.lathe(t(cx + (r + 0.03) * math.cos(a)), t(cy + (r + 0.03) * math.sin(a)), 0,
                    [(t(0.05), 0), (t(0.055), t(0.04)), (t(0.02), t(0.06))], "stone", sides=8, stage=0.6,
                    tint=rng.uniform(0.3, 0.7))
    _fire(b, cx, cy)
    return (cx - r - 0.06, cy - r - 0.06, cx + r + 0.06, cy + r + 0.06), cx
@makes("cloth", "hide")


def _lean_to(b, rng, x0, y0, x1, y1, hb, hf, roof_part, wall_part):
    """A lean-to, open at the front over the work: posts at the back and the front, the cloth roof falling from
    the back to the front, a hide wall at the back and the two sides cut to the slope, the front open."""
    b.solid("tent", t(x0 - 0.06), t(y0 - 0.06), 0, t(x1 + 0.06), t(y1 + 0.2), t(hb + 0.12))
    posts = 3  # the far view the same posts as the close one, fewer sides
    for i in range(posts + 1):
        px = x0 + (x1 - x0) * i / posts
        for py, ph in ((y0, hb), (y1, hf)):
            b.log((t(px), t(py), 0), (t(px), t(py), t(ph - 0.04)), t(0.045), sides=10 if b.detail else 4, stage=0.15,
                  tint=rng.uniform(0.3, 0.7))  # under the beam: nothing comes out through the cloth (ch. 3 4a)
    for py, ph in ((y0, hb), (y1, hf)):
        b.log((t(x0 - 0.1), t(py), t(ph)), (t(x1 + 0.1), t(py), t(ph)), t(0.04), sides=10 if b.detail else 4, stage=0.3)
    nu, nv = (36, 10) if b.detail else (12, 3)
    ph_ = rng.uniform(0, 6)

    def roof(u, v):  # from the back (v 0) to past the front, 6 cm over the beams' axes, sagging between them
        x = x0 - 0.1 + (x1 - x0 + 0.2) * u
        y = y0 - 0.04 + (y1 + 0.16 - y0 + 0.04) * v
        vb, vf = 0.04 / (y1 + 0.2 - y0), (y1 - y0 + 0.04) / (y1 + 0.2 - y0)  # over the back beam, the front beam
        f = (v - vb) / (vf - vb)
        z = hb + 0.06 + (hf - hb) * f - 0.06 * math.sin(math.pi * min(max(f, 0.0), 1.0)) * (0.6 + 0.4 * abs(math.sin(u * math.pi * 3)))
        return (t(x), t(y), t(z + 0.012 * math.sin(u * 30.0 + ph_) * v))
    b.roof_surface(roof, nu, nv, roof_part, stage=0.7, tint=rng.uniform(0.4, 0.7))

    def back(u, v):
        x = x0 + (x1 - x0) * u
        return (t(x), t(y0 - 0.03 - 0.025 * math.sin(u * 34.0) * (1 - v)), t(0.01 + hb * v))
    b.surface(back, nu, nv // 2 + 1, wall_part, stage=0.5, tint=rng.uniform(0.3, 0.6))
    for xs in (x0, x1):
        def side(u, v, xs=xs):
            y = y0 + (y1 - y0) * u
            top = hb + (hf - hb) * u
            return (t(xs + (0.025 if xs == x1 else -0.025) * math.sin(u * 20.0) * (1 - v)), t(y), t(0.01 + top * v))
        b.surface(side, nu // 3, nv // 2 + 1, wall_part, stage=0.52, tint=rng.uniform(0.3, 0.6))
    b.box(t(x0 + 0.15), t(y0 + 0.1), 0, t(x1 - x0 - 0.3), t(0.3), t(0.42), "wood", stage=0.8, tint=0.4)  # the bench
    if b.detail:  # the pots on the bench: where the work is done
        for k in range(6):
            b.lathe(t(x0 + 0.3 + k * (x1 - x0 - 0.6) / 5), t(y0 + 0.25), t(0.42),
                    [(t(0.05), 0), (t(0.07), t(0.06)), (t(0.045), t(0.12)), (t(0.05), t(0.14))], "roof_tile", sides=12,
                    stage=0.8, tint=rng.uniform(0.3, 0.8), smooth=2)
    _fire(b, x1 - 0.45, (y0 + y1) / 2 + 0.2)
    return (x0 - 0.06, y0 - 0.06, x1 + 0.06, y1 + 0.2), (x0 + x1) / 2


@model("common_housing_3", "common_housing", "lepianka: bielony dom pod dachówką, murek z bramką; zboże, figi, hydria z wodą, zioła w donicy")
def cabin(b, rng, story=None):
    acc = S.STORIES[story]["accent"] if story else {}
    D.footing(b, 0.35, 0.35, 3.3, 2.6, h=0.3, rng=rng)
    _room(b, rng, 0.4, 0.4, 3.2, 2.5, 0.3, 2.2, plaster="plaster", doors=[("s", 1.2, 0.85, 1.75)],
          windows=[("s", 2.3), ("e", "mid"), ("w", "mid")])
    ridge = D.tiled_roof(b, 0.4, 0.4, 3.2, 2.5, 2.5, 0.85, rng, along_x=True, overhang=0.3)
    D.chimney_pot(b, 2.75, 1.65, ridge(2.75), rng, scale=0.9)
    for k, (x, length) in enumerate(((0.25, 1.1), (2.35, 1.4))):  # the yard's low wall, a gate between
        D.brick_wall(b, D.Wall(x, 3.55, length, "x", 0.0, 0.8, 0.28), rng, plaster="plaster", stage=(0.05, 0.4), both=True)
        for j, px in enumerate((x, x + length - 0.32)):  # R-022: its four free ends (the gate's two and the outer
            # two, short of the plot's edge) on plastered piers under a stone coping, a pot of herbs on each
            D.wall_end(b, px, 3.5, 0.32, 0.38, 0.0, 1.1, finial="pot", name="yard wall pier %d" % (2 * k + j),
                       part="plaster", stage=0.4, tint=0.55, cap="stone")
    with D.goods(b, "food"):
        D.sack(b, 0.6, 3.25, scale=0.7, rng=rng)
        D.basket(b, 1.0, 3.25, "figs", scale=0.8, rng=rng)
    if acc.get("pergola"):  # the gardeners' vine over the door: the jar steps aside, the herbs go to the beds
        D.hydria(b, 3.0, 3.25, scale=0.9, rng=rng)
        D.pergola(b, 1.45, 2.94, 2.62, 3.42, 2.05, rng)  # its posts clear of the wall's gate piers (R-022)
    else:
        D.hydria(b, 2.6, 3.2, scale=0.9, rng=rng)  # 5 cm north, clear of the wall's piers (R-022)
        D.potted_plant(b, 3.3, 3.2, scale=0.8, rng=rng)
    D.ivy(b, 3.6, 0.75, 0.8, 0.3, 1.9, rng, along_x=False, out=1)  # on the east wall, short of its window
    if story:
        S.slot(b, "north", 0.4, 0.02, 3.6, 0.33, "strip")
        S.slot(b, "west", 0.02, 0.4, 0.33, 2.9, "strip")
        S.slot(b, "east", 3.71, 1.6, 3.98, 2.95, "strip")
        _dress(b, story, 3, rng)
    D.grass(b, rng, 34)
    b.scaffold(height=2.9 * M)


@model("common_housing_4", "common_housing", "zagroda chłopska: dom na planie L z dziedzińcem; zboże, cebula, bele wełny, hydria")
def homestead(b, rng, story=None):
    D.footing(b, 0.25, 0.25, 3.5, 2.0, h=0.45, rng=rng)
    _room(b, rng, 0.3, 0.3, 3.4, 1.9, 0.45, 2.3, plaster="plaster", doors=[("s", 0.6, 0.85, 1.8)],
          wreath=story in (None, "shepherds"),  # the awning and the vine take the wreath's place
          windows=[("s", 1.8), ("w", "mid"), ("n", 1.6)])
    D.footing(b, 2.25, 2.15, 1.5, 1.6, h=0.4, rng=rng, group="wing")
    _room(b, rng, 2.3, 2.2, 1.4, 1.5, 0.4, 1.92, plaster="plaster", doors=[("w", 0.04, 0.66, 1.7)],  # in its 0.74 m wall
          # (1.92 m: their tops under the bowed lean-to's troughs, ch. 3 point 4b)
          windows=[("s", 0.5), ("e", 0.15)], stage=(0.15, 0.55), group="wing")
    ridge = D.tiled_roof(b, 0.3, 0.3, 3.4, 1.9, 2.75, 0.75, rng, along_x=True, overhang=0.16)
    D.chimney_pot(b, 1.1, 1.25, ridge(1.1), rng)
    D.shed_roof(b, 2.3, 2.2, 1.4, 1.5, 2.4, 2.58, rng, falls="s", overhang=0.18, group="wing")  # its top under the
    # main roof's eave (ch. 3 point 4b: the roofs do not cut through each other)
    D.brick_wall(b, D.Wall(0.2, 3.65, 2.0, "x", 0.0, 1.0, 0.28), rng, plaster="plaster", stage=(0.05, 0.4), both=True)
    D.brick_wall(b, D.Wall(0.2, 2.35, 1.3, "y", 0.0, 1.0, 0.28), rng, plaster="plaster", stage=(0.05, 0.4), both=True)
    with D.goods(b, "food"):
        D.sack(b, 0.75, 2.55, scale=0.75, rng=rng)
        D.sack(b, 1.12, 2.52, scale=0.7, rng=rng, name="sack 2")
        D.basket(b, 0.8, 3.3, "onions", scale=0.8, rng=rng)
    with D.goods(b, "fleece"):
        D.wool_bale(b, 1.6, 2.55, scale=0.9, rng=rng)
        D.wool_bale(b, 1.55, 3.1, scale=0.8, rng=rng, name="wool 2")
    D.hydria(b, 2.0, 3.35, scale=0.8, rng=rng)
    if story == "shepherds":  # the line carries the family's dyed wool, not the washing
        for i, (px, py) in enumerate(((0.58, 2.32), (0.58, 3.56))):
            b.prop("skein post %d" % (i + 1), t(px - 0.04), t(py - 0.04), 0, t(px + 0.04), t(py + 0.04), t(1.9))
            b.log((t(px), t(py), 0), (t(px), t(py), t(1.9)), t(0.03), sides=8, stage=0.9, tint=0.4)
        S.skeins(b, (0.58, 2.36, 1.82), (0.58, 3.52, 1.82), rng)  # the pole from post to post
    else:
        D.laundry_line(b, (0.58, 2.32), (0.58, 3.56), 1.85, rng)
    if story == "potters":
        S.awning(b, 0.78, 1.9, 2.2, 2.62, 0.55, 0.3, rng, pots=4)
    elif story == "gardeners":
        S.vine_canopy(b, 0.76, 1.95, 2.2, 2.45, 0.5, rng, root=(0.72, 2.31))
    if story:
        b.mirror = S.STORIES[story]["mirror"]
    D.grass(b, rng, 30)
    b.scaffold(height=3.2 * M)


@model("common_housing_6", "common_housing", "kamienica czynszowa: kamienny parter, piętro w tynku, balkon z toczonymi tralkami na wspornikach; zboże, wełna, krosno, hydria, pitos i amfora oliwy")
def row_house(b, rng, story=None):
    low = False  # level 6 since 2026-11-28 (swapped with the flat): full storeys in every profile
    hg, hu, hd = LOW_STOREYS["A"]
    zu = 0.3 + hg  # the upper floor's foot
    D.footing(b, 0.35, 0.35, 3.3, 3.1, h=0.3, rng=rng)
    _room(b, rng, 0.4, 0.4, 3.2, 3.0, 0.3, hg, thick=0.45, part="stone", block=(0.62, 0.32),
          doors=[("s", 0.6, 0.9, hd)], windows=[("s", 2.2, 0.4, 1.2, 0.45), ("e", "mid", 0.4, 1.2, 0.45)])
    _room(b, rng, 0.4, 0.4, 3.2, 3.0, zu, hu, plaster="plaster", doors=[("s", 1.2, 0.8, hd)],
          windows=[("s", 0.4), ("s", 2.37), ("e", "mid"), ("w", "mid"), ("n", 1.5)], stage=(0.5, 0.68))  # clear of the corners
    # The balcony in front of the upper floor's door: a floor on beams and carved consoles, closed on its three
    # open sides by a railing of turned balusters between corner posts, all of it on the floor.
    fx0, fx1, fy0, fy1, fz = 0.45, 3.55, 3.40, 3.92, zu + 0.05  # the floor's top
    b.box(t(fx0), t(3.36), t(fz - 0.05), t(fx1 - fx0), t(fy1 - 3.36), t(0.05), "wood", stage=0.56, tint=0.5)
    b.solid("balcony", t(fx0), t(3.36), t(fz - 0.05), t(fx1), t(fy1), t(fz), block="balcony")
    if b.detail:
        for i in range(5):  # beams out of the wall, each on a console
            bx = fx0 + 0.06 + i * (fx1 - fx0 - 0.2) / 4
            b.box(t(bx), t(3.3), t(fz - 0.15), t(0.08), t(fy1 - 3.32), t(0.1), "dark_wood", stage=0.55)
        # (2026-11-28) No struts under it: the balcony hangs from the wall above, see the ties after the railing.
        for i in range(10):  # the planks
            b.box(t(fx0 + i * (fx1 - fx0) / 10 + 0.004), t(3.4), t(fz), t((fx1 - fx0) / 10 - 0.008), t(fy1 - 3.4),
                  t(0.012), "wood", stage=0.56, tint=rng.uniform(0.3, 0.7))
    top = fz + 0.85
    posts = [(fx0 + 0.04, fy1 - 0.04), (fx1 - 0.04, fy1 - 0.04), (fx0 + 0.04, fy0 + 0.04), (fx1 - 0.04, fy0 + 0.04)]
    for px, py in posts:  # the corner posts and the posts against the wall
        b.cbox(t(px - 0.04), t(py - 0.04), t(fz), t(0.08), t(0.08), t(top - fz + 0.05), t(0.01), "dark_wood", stage=0.6)
        b.solid("balcony post", t(px - 0.04), t(py - 0.04), t(fz), t(px + 0.04), t(py + 0.04), t(top + 0.05), block="balcony")
    b.solid("balcony rail", t(fx0), t(fy1 - 0.08), t(top - 0.02), t(fx1), t(fy1), t(top + 0.05), block="balcony")
    for sx in (fx0, fx1 - 0.08):  # the ends' rails over their balusters
        b.solid("balcony end rail", t(sx), t(fy0), t(top - 0.02), t(sx + 0.08), t(fy1 - 0.08), t(top + 0.05), block="balcony")
    rails = [(fx0, fy1 - 0.08, fx1 - fx0, 0.08), (fx0, fy0, 0.08, fy1 - fy0), (fx1 - 0.08, fy0, 0.08, fy1 - fy0)]
    for rx, ry, rw, rd in rails:  # the handrail and the bottom rail on all three sides
        b.cbox(t(rx), t(ry), t(top - 0.02), t(rw), t(rd), t(0.07), t(0.012), "dark_wood", stage=0.61)
        b.box(t(rx + 0.01), t(ry + 0.01), t(fz), t(rw - 0.02), t(rd - 0.02), t(0.05), "dark_wood", stage=0.6)
    balusters = []
    n_front = 12 if b.detail else 4
    for i in range(n_front):  # the front, between the corner posts
        balusters.append((fx0 + 0.16 + i * (fx1 - fx0 - 0.32) / (n_front - 1), fy1 - 0.04))
    n_side = 2
    for i in range(n_side):  # the two ends
        py = fy0 + 0.17 + i * (fy1 - fy0 - 0.34) / max(n_side - 1, 1)
        balusters += [(fx0 + 0.04, py), (fx1 - 0.04, py)]
    # The balcony hung from the building (owner, 2026-11-28: the struts below leaned out): iron ties from plates
    # in the wall under the frieze down to the front rail, clear of the door and the windows of the upper floor.
    for tx in (fx0 + 0.04, 1.4, 2.62, fx1 - 0.04):
        anchor = (tx, 3.43, zu + hu - 0.42)
        foot = (tx, fy1 - 0.04, top + 0.02)
        b.tube_path([tuple(t(v) for v in anchor), tuple(t(v) for v in foot)], t(0.012), "iron", sides=6, stage=0.62)
        b.box(t(tx - 0.04), t(3.4), t(zu + hu - 0.47), t(0.08), t(0.04), t(0.1), "iron", stage=0.62)  # the wall plate
    for bx_, by_ in balusters:
        assert fx0 + 0.035 <= bx_ <= fx1 - 0.035 and fy0 + 0.035 <= by_ <= fy1 - 0.035, "a baluster off the balcony"
        if b.detail:
            D.baluster(b, bx_, by_, fz + 0.05, top - fz - 0.07, stage=0.6)
        else:
            b.box(t(bx_ - 0.02), t(by_ - 0.02), t(fz + 0.05), t(0.04), t(0.04), t(top - fz - 0.07), "wood", stage=0.6)
    if story == "potters":  # painted amphorae for sale on the balcony, an awning over it
        for x in (0.75, 3.2):
            D.amphora(b, x, 3.62, scale=0.55, rng=rng, z=fz, name="balcony amphora %d" % int(x * 10))
        S.awning(b, 0.5, 3.5, 3.4, zu + hu - 0.1, 0.52, 0.3 if not low else 0.18, rng, pots=5)  # clear of the rail
    elif b.detail:
        for x, s_ in ((0.75, 0.5), (3.2, 0.45)):  # potted herbs on the balcony, clear of the door
            D.potted_plant(b, x, 3.62, scale=s_, rng=rng, z=fz, name="balcony plant %d" % int(x * 10))
    if story == "shepherds":  # dyed wool thrown over the balcony's rail to dry
        S.skeins(b, (0.65, 3.95, top + 0.03), (3.35, 3.95, top + 0.03), rng, pole=False, drop=0.5, pad=0.03)
    elif story == "gardeners":  # a vine from the ground over a frame above the balcony
        S.vine_canopy(b, 0.5, 3.5, 3.4, zu + hu - 0.2, 0.52, rng, root=(3.7, 3.56))
    # Level 6 (2026-11-28): a step above the flat in detail too: a painted frieze under a cornice, a meander
    # on the front, antefixes along the eaves and acroteria on the gables.
    b.box(t(0.37), t(0.37), t(zu + hu - 0.3), t(3.26), t(3.06), t(0.16), "red_paint", stage=0.66, plaster=True)
    if b.detail:
        D.meander(b, 0.45, 3.425, 3.15, zu + hu - 0.295, along_x=True, outward=1, unit=0.055, part="ochre", stage=0.67)
        D.cornice(b, 0.4, 0.4, 3.2, 3.0, zu + hu - 0.14, stage=0.68)
    ridge = D.tiled_roof(b, 0.4, 0.4, 3.2, 3.0, zu + hu, 0.95, rng, along_x=True, overhang=0.3, antefix=True)
    if b.detail:
        _acroteria(b, 0.4, 0.4, 3.2, 3.0, zu + hu, 0.95 * D.ROOF_STEEP, 0.3, size=0.38)
    D.chimney_pot(b, 0.95, 1.9, ridge(0.95), rng, scale=1.1)
    with D.goods(b, "food"):
        D.sack(b, 2.3, 3.72, scale=0.65, rng=rng)
        D.basket(b, 2.75, 3.72, "carrots", scale=0.7, rng=rng)
    with D.goods(b, "fleece"):
        D.wool_bale(b, 0.5, 3.75, scale=0.7, rng=rng)
        D.loom(b, 0.0, 1.0, along_x=False, rng=rng, toward=True)  # its top leaning on the west wall
    D.hydria(b, 3.32, 3.72, scale=0.8, rng=rng)
    with D.goods(b, "olive_oil"):  # level 6 needs olive oil: the jars along the east wall
        D.pithos(b, 3.82, 1.0, scale=0.42, rng=rng, lid=True)
        D.amphora(b, 3.84, 1.55, scale=0.48, rng=rng)
    D.flower_box(b, 3.6, 2.02, zu + 0.81, 0.51, rng, along_x=False, out=1)  # under the upper east window
    if story:
        b.mirror = S.STORIES[story]["mirror"]
    D.grass(b, rng, 28)
    b.scaffold(height=5.2 * M)


@model("common_housing_5", "common_housing", "mieszkanie: piętrowy blok i skrzydła wokół dziedzińca ze studnią; gzyms, meander, antefiksy i akroteria; zboże, oliwki, wełna")
def flat(b, rng, story=None):
    d1, d2 = HIGH_DROP[6] if PROFILE == "C" else (0.0, 0.0)  # C: lower storeys

    def up(z):  # a height on the upper floor
        return z + d1

    def top(z):  # a height at the roof
        return z + d1 + d2
    wz = 1.05 if PROFILE != "C" else 0.9  # the upper windows sit lower in a lower storey (their pediments below the eaves)
    D.footing(b, 0.3, 0.3, 3.4, 1.6, h=0.35, rng=rng)
    _room(b, rng, 0.35, 0.35, 3.3, 1.5, 0.35, up(2.2), plaster="plaster", doors=[("s", 1.3, 0.9, 1.85 if d1 == 0 else 1.7)],
          wreath=d1 == 0,
          windows=[("s", 0.45), ("s", 2.45), ("n", 0.9), ("n", 2.3)])  # clear of the east corner
    _room(b, rng, 0.35, 0.35, 3.3, 1.5, up(2.55), 2.0 + d2, plaster="plaster", windows=[("s", 0.5, 0.45, wz), ("s", 1.5, 0.45, wz), ("s", 2.45, 0.45, wz),
          ("w", "mid"), ("e", "mid")], stage=(0.5, 0.66), ornate=True)  # side windows in the
    # middle of their walls (between the corners, 0.74 m): 2026-11-28, they stood at the south corner
    b.box(t(0.32), t(0.32), t(up(2.5)), t(3.36), t(1.56), t(0.12), "ochre", stage=0.5, plaster=True)  # the band
    if b.detail:
        D.meander(b, 0.4, 1.875, 3.2, up(2.505), along_x=True, outward=1, unit=0.055, part="stone", stage=0.52)
        D.cornice(b, 0.35, 0.35, 3.3, 1.5, top(4.43), stage=0.62)
    for x in (0.35, 2.6):  # the wings, each on its own stone footing (2026-11-28: they hung 30 cm over the ground)
        wing = "west wing" if x < 1 else "east wing"
        D.footing(b, x - 0.05, 1.85, 1.15, 1.9, h=0.3, rng=rng, group=wing)
        _room(b, rng, x, 1.85, 1.05, 1.85, 0.3, 1.75, plaster="plaster", doors=[("e" if x < 1 else "w", 0.25, 0.75, 1.6)],
              windows=[("s", 0.4, 0.25)], stage=(0.15, 0.55), group=wing)  # both clear of the corners (1.09 m, 0.29 m)
        D.shed_roof(b, x, 1.85, 1.05, 1.85, 2.05, 2.47, rng, falls="s", overhang=0.12, group=wing)
    ridge = D.tiled_roof(b, 0.35, 0.35, 3.3, 1.5, top(4.57), 0.7, rng, along_x=True, overhang=0.16, antefix=True)
    D.chimney_pot(b, 2.55, 1.1, ridge(2.55), rng)
    if b.detail:
        _acroteria(b, 0.35, 0.35, 3.3, 1.5, top(4.57), 0.7 * D.ROOF_STEEP, 0.16)
    b.box(t(1.7), t(2.6), 0, t(0.6), t(0.6), t(0.15), "stone", stage=0.05)  # the yard's paving and its well
    b.solid("well", t(1.7), t(2.6), 0, t(2.3), t(3.2), t(1.4))
    with b.making("water"):
        b.lathe(t(2.0), t(2.9), 0, [(t(0.28), 0), (t(0.29), t(0.5)), (t(0.31), t(0.55)), (t(0.2), t(0.55))], "stone",
                sides=24 if b.detail else 6, stage=0.3, top="water")
    if b.detail:  # the well's frame, its beam and the rope to the bucket
        for px in (1.74, 2.26):
            b.log((t(px), t(2.9), t(0.55)), (t(px), t(2.9), t(1.3)), t(0.025), sides=8, stage=0.35)
        b.log((t(1.7), t(2.9), t(1.3)), (t(2.3), t(2.9), t(1.3)), t(0.03), sides=10, stage=0.35)
        b.tube_path([(t(2.0), t(2.9), t(1.28)), (t(2.0), t(2.9), t(0.8))], t(0.006), "rope", sides=5, stage=0.35)
        with b.making("water"):
            b.lathe(t(2.0), t(2.9), t(0.66), [(t(0.07), 0), (t(0.09), t(0.14))], "wood", sides=14, stage=0.35, top="water")
    with D.goods(b, "food"):
        D.sack(b, 1.62, 2.15, scale=0.6, rng=rng)
        D.basket(b, 2.38, 2.15, "olives", scale=0.6, rng=rng)
    with D.goods(b, "fleece"):
        D.wool_bale(b, 1.62, 3.45, scale=0.6, rng=rng)
    D.pithos(b, 2.35, 3.42, scale=0.55, rng=rng, lid=True, name="water jar")  # level 5 holds no oil (data/housing.json)
    for i, at in enumerate((0.5, 1.5, 2.45)):  # flowers under the upper windows
        D.flower_box(b, 0.35 + at - 0.03, 1.85, up(3.36) + wz - 1.05, 0.51, rng, name="flower box %d" % (i + 1))
    D.ivy(b, 3.65, 0.7, 1.05, 0.35, up(2.5), rng, along_x=False, out=1)
    D.hydria(b, 1.99, 2.25, scale=0.55, rng=rng)
    if story == "shepherds":  # dyed wool on a pole across the courtyard, wing to wing
        S.skeins(b, (1.445, 2.45, 1.95), (2.555, 2.45, 1.95), rng)  # the pole set into the two wing walls
    elif story == "potters":  # a striped awning over the courtyard on two poles, pots hung from it
        S.awning(b, 1.68, 2.32, 1.85, up(2.95), 0.7, 0.3, rng, poles=True, pots=3)  # between the wings' eaves, before the well
    elif story == "gardeners":  # the courtyard under a vine
        # Between the wings' eaves (their lean-tos reach 0.2 m over the courtyard: the posts went through them,
        # found by the roofs' collision, 2026-11-29), its posts before the well; C: under the lower flower boxes.
        D.pergola(b, 1.68, 1.88, 2.32, 2.56, 2.75 if d1 == 0 else 2.68, rng)
    if story:
        b.mirror = S.STORIES[story]["mirror"]
    D.grass(b, rng, 30)
    b.scaffold(height=5.0 * M)


@model("common_housing_7", "common_housing", "dom miejski: portyk na kolumnach doryckich z fryzem tryglifów, gzyms, meander, antefiksy i akroteria, obramienia okien; dobra na portyku")
def city_house(b, rng, story=None):
    d1, d2 = HIGH_DROP[7] if PROFILE == "C" else (0.0, 0.0)  # C: lower storeys

    def up(z):  # a height on the upper floor (and the porch's top, which meets it)
        return z + d1

    def top(z):  # a height at the roof
        return z + d1 + d2
    D.footing(b, 0.25, 0.25, 3.5, 2.5, h=0.55, rng=rng)
    _room(b, rng, 0.3, 0.3, 3.4, 2.4, 0.55, up(2.4), thick=0.42, part="stone", block=(0.58, 0.3), wreath=d1 == 0,
          doors=[("s", 1.25, 0.95, 2.0 if d1 == 0 else 1.85)], windows=[("e", "mid", 0.4, 1.3, 0.5), ("w", "mid", 0.4, 1.3, 0.5)])
    _room(b, rng, 0.3, 0.3, 3.4, 2.4, up(2.95), 2.2 + d2, plaster="plaster", windows=[("s", 0.6), ("s", 1.5), ("s", 2.4),
          ("e", "mid"), ("w", "mid"), ("n", 1.5)], stage=(0.5, 0.68), ornate=True)
    b.box(t(0.27), t(0.27), t(up(2.85)), t(3.46), t(2.46), t(0.16), "red_paint", stage=0.5, plaster=True)  # red frieze
    if b.detail:
        D.meander(b, 0.32, 2.745, 3.36, up(2.865), along_x=True, outward=1, unit=0.06, part="ochre", stage=0.52)
        D.cornice(b, 0.3, 0.3, 3.4, 2.4, top(5.0), stage=0.66)
    b.box(t(0.3), t(2.7), 0, t(3.4), t(1.1), t(0.55), "stone", stage=0.05)  # the porch's floor and steps
    b.solid("porch floor", t(0.3), t(2.7), 0, t(3.7), t(3.8), t(0.55), block="porch")
    b.box(t(1.0), t(3.8), 0, t(2.0), t(0.15), t(0.28), "stone", stage=0.06)
    for x in (0.75, 1.9, 3.05):
        D.doric_column(b, x, 3.45, 0.55, up(2.25), radius=0.15, stage=0.45)
    b.box(t(0.4), t(3.2), t(up(2.8)), t(3.2), t(0.5), t(0.16), "stone", stage=0.5)  # the architrave
    b.solid("architrave", t(0.4), t(3.2), t(up(2.8)), t(3.6), t(3.7), t(up(2.96)), block="porch")
    if b.detail:  # the Doric frieze over it: triglyphs (three grooved bars) and painted metopes between
        n = 7
        for i in range(n):
            fx = 0.4 + i * 3.2 / (n - 1) - 0.08
            for g in range(3):
                b.box(t(fx + g * 0.055), t(3.66), t(up(2.96)), t(0.04), t(0.04), t(0.2), "stone", stage=0.52)
            if i < n - 1:
                b.box(t(fx + 0.17), t(3.68), t(up(2.98)), t(3.2 / (n - 1) - 0.18), t(0.02), t(0.16), "blue_paint", stage=0.52,
                      tint=0.4)
        b.box(t(0.36), t(3.18), t(up(3.16)), t(3.28), t(0.56), t(0.05), "stone", stage=0.53)
    else:
        b.box(t(0.4), t(3.2), t(up(2.96)), t(3.2), t(0.5), t(0.2), "stone", stage=0.52)
    D.shed_roof(b, 0.3, 2.7, 3.4, 1.0, up(3.21), up(3.62), rng, falls="s", overhang=0.12, gable="stone", stage=(0.62, 0.7),
                antefix=True, group="porch")
    if story == "gardeners":  # the vine thrown over the porch roof, hanging down its eave
        S.roof_vine(b, 0.3, 3.7, 2.95, 3.8, rng)
    ridge = D.tiled_roof(b, 0.3, 0.3, 3.4, 2.4, top(5.15), 1.0, rng, along_x=True, overhang=0.16, antefix=True)
    D.chimney_pot(b, 2.65, 1.5, ridge(2.65), rng, scale=1.15)
    if b.detail:
        _acroteria(b, 0.3, 0.3, 3.4, 2.4, top(5.15), 1.0 * D.ROOF_STEEP, 0.16, size=0.42)
    with D.goods(b, "olive_oil"):
        D.pithos(b, 1.32, 3.0, scale=0.5, rng=rng, z=0.55, lid=True)
        D.amphora(b, 2.8, 3.0, scale=0.6, rng=rng, z=0.55)
    with D.goods(b, "food"):
        D.basket(b, 0.65, 2.98, "figs", scale=0.55, rng=rng, z=0.55)
    with D.goods(b, "fleece"):
        D.wool_bale(b, 3.25, 2.98, scale=0.55, rng=rng, z=0.55)
    D.potted_plant(b, 0.6, 3.9, scale=0.35, rng=rng)  # on the ground before the porch, clear of its floor
    D.potted_plant(b, 3.4, 3.9, scale=0.35, rng=rng, name="plant 2")
    if story == "shepherds":  # dyed cloths hung between the columns under the architrave
        for i, (a, c) in enumerate(((0.75, 1.9), (1.9, 3.05))):
            S.swag(b, (a + 0.2, 3.73, up(2.78)), (c - 0.2, 3.73, up(2.78)), 0.4, S.DYES[i * 2], rng, name="swag %d" % (i + 1))
    elif story == "potters":  # pots and plates hung between the columns, a striped awning out from the
        for i, (a, c) in enumerate(((0.75, 1.9), (1.9, 3.05))):  # architrave over the steps, two kraters
            S.hanging_pots(b, a + 0.24, c - 0.24, 3.45, up(2.8), rng, name="hung pots %d" % (i + 1))
        S.awning(b, 0.45, 3.55, 3.68, up(2.78), 0.29, 0.2, rng, pots=6, name="porch awning")  # on the architrave's face
        for i, x in enumerate((0.40, 3.60)):  # in the gap between the end columns and the porch's edges
            S.krater(b, x, 3.45, 0.55, rng, scale=0.55, name="krater %d" % (i + 1))
    elif story == "gardeners":  # the vine up the outer columns, along the architrave and over the porch roof
        for x in (0.75, 3.05):
            S.column_vine(b, x, 3.45, 0.6, up(2.75), 0.15, rng)
            S.vine_stem(b, [(x + 0.12, 3.6, up(2.75)), (x + 0.1, 3.76, up(2.95)), (x + 0.08, 3.8, up(3.2))], rng)
        S.garland(b, 0.4, 3.6, 3.72, up(2.92), rng)
    if story:
        b.mirror = S.STORIES[story]["mirror"]
    for i, at in enumerate((0.6, 1.5, 2.4)):
        D.flower_box(b, 0.3 + at - 0.03, 2.7, up(3.78), 0.51, rng, name="flower box %d" % (i + 1))
    D.grass(b, rng, 26)
    b.scaffold(height=5.8 * M)


@model("fountain", "fountain", "fontanna: brukowany krąg, basen z kamiennych bloków pod marmurową koroną, słup z czaszą; woda płynie w pętli, gdy pracuje")
def fountain(b, rng, story=None):
    import bo_fountain as F
    F.build(b, rng, story)


@model("granary", "granary", "spichlerz: kryta hala z patyną na dachu, przed nią dziedziniec z 8 przegrodami żywności widocznymi z góry")
def granary(b, rng, story=None):
    """The granary (4 x 4 tiles, 8 x 8 m; owner, 2026-11-28: every kind of food visible from above, 8 slots, how
    full at a glance; layout 2 rows of 4, decided 2026-11-28). At the back a hall of plastered mudbrick under a
    roof of copper-patina tiles (stores, R-018), two doors to the yard; before it a paved yard in a low stone
    wall, its 8 bins with stone curbs in two rows of four either side of an aisle with a gate at each end. A
    bin's food lies in 4 strips, one per load (bo_food.py), shown by the instance's `store` (boot.gd).
    Its stories (docs/STYL-BUDOWLI.md ch. 5, 2026-11-28; the bins the same in each): "timber" a hall of boards
    on its stone socle, a ramp of sacks at the west gate; "stone" a hall of dressed stone, its yard wall higher
    and crenellated; "crane" a loft door high in the hall's front and a wooden crane in the aisle hoisting a net
    of sacks to it."""
    import bo_food as F
    D.footing(b, 0.35, 0.35, 7.3, 2.55, h=0.3, rng=rng, group="hall")
    # The hall: as tall against the houses as the reference's granary (S-008: 60 px against the top house's 68,
    # 0.88 of it; docs/STYL-BUDOWLI.md ch. 7): walls 3.6 m, its ridge about 6.4 m.
    zh, hh, rise = 0.3, 3.6, 1.35  # tiled_roof makes it steep (ROOF_STEEP)
    walls = {"timber": dict(part="wood", block=(1.3, 0.22)), "stone": dict(part="stone", block=(0.6, 0.32))}.get(
        story, dict(plaster="plaster"))
    windows = [("n", 1.2), ("n", 3.6), ("n", 6.0)] + ([("s", 6.0, 0.8, 2.6, 0.9)] if story == "crane" else [])  # clear of the east corner
    _room(b, rng, 0.4, 0.4, 7.2, 2.45, zh, hh, thick=0.4, doors=[("s", 1.6, 1.1, 2.2), ("s", 4.9, 1.1, 2.2)],
          windows=windows, group="hall", **walls)
    # Its ornament, plain as a store's (R-018 point 5a): a painted key under the eaves, antefixes along them,
    # palmettes on the gables.
    if b.detail:
        D.meander(b, 0.45, 2.875, 7.1, zh + hh - 0.3, along_x=True, outward=1, unit=0.07, part="ochre", stage=0.6)
    D.tiled_roof(b, 0.4, 0.4, 7.2, 2.45, zh + hh, rise, rng, along_x=True, overhang=0.35, tiles="roof_patina",
                 antefix=True, group="hall")
    if b.detail:
        _acroteria(b, 0.4, 0.4, 7.2, 2.45, zh + hh, rise * D.ROOF_STEEP, 0.35, size=0.4)
    # The yard: paving, a low stone wall, gates at the aisle's ends.
    b.solid("yard", t(0.4), t(2.85), 0, t(7.6), t(7.6), t(0.12), block="yard")
    b.box(t(0.4), t(2.85), 0, t(7.2), t(4.75), t(0.12), "stone", stage=0.05)
    aisle = (4.75, 5.55)
    gate_pier = 0.36  # each gate's piers along the wall (R-022)
    for x0, y0, length, axis in ((0.4, 7.35, 7.2, "x"), (0.4, 2.85, aisle[0] - 2.85, "y"),
                                 (0.4, aisle[1], 7.35 - aisle[1], "y"), (7.35, 2.85, aisle[0] - 2.85, "y"),
                                 (7.35, aisle[1], 7.35 - aisle[1], "y")):
        wall_h = 1.15 if story == "stone" else 0.85
        D.brick_wall(b, D.Wall(x0, y0, length, axis, 0.12, wall_h, 0.25), rng, part="stone", block=(0.5, 0.28),
                     stage=(0.05, 0.35), both=True, group="yard")
        if story == "stone":  # crenellations along its top: a merlon every 0.6 m (the far view too)
            lo = gate_pier if axis == "y" and abs(y0 - aisle[1]) < 1e-6 else 0.0  # clear of the gate's piers
            hi = length - (gate_pier if axis == "y" and abs(y0 + length - aisle[0]) < 1e-6 else 0.0)
            n = max(1, int((hi - lo) / 0.6))
            for k in range(n):
                along = lo + (k + 0.5) * (hi - lo) / n
                mx, my = (x0 + along, y0 + 0.125) if axis == "x" else (x0 + 0.125, y0 + along)
                b.cbox(t(mx - 0.15), t(my - 0.13), t(0.12 + wall_h), t(0.3), t(0.26), t(0.28), t(0.02), "stone",
                       stage=0.4)
    # The gates' four free wall ends (R-022): stone piers under a marble urn, 0.1 m past the wall's outer face,
    # 0.03 m past its inner one (the bins' curbs 4 cm inside it), 0.3 m over its top (over the merlons in "stone").
    pier_h = wall_h + 0.3 + (0.28 if story == "stone" else 0.0)
    for k, (px, py) in enumerate(((0.3, aisle[0] - gate_pier), (0.3, aisle[1]), (7.32, aisle[0] - gate_pier),
                                  (7.32, aisle[1]))):
        D.wall_end(b, px, py, 0.38, gate_pier, 0.12, pier_h, finial="urn", name="gate pier %d" % (k + 1), part="stone",
                   stage=0.4, tint=0.55)
    pitch, x_in = (7.35 - 0.65) / 4, 0.65
    rows = ((3.0, aisle[0] - 0.05), (aisle[1] + 0.05, 7.3))
    for r, (y0, y1) in enumerate(rows):
        for c in range(4):
            slot = r * 4 + c
            bx0, bx1 = x_in + c * pitch + 0.04, x_in + (c + 1) * pitch - 0.04
            curb, ch = 0.12, 0.38
            for cx, cy, sx, sy in ((bx0, y0, bx1 - bx0, curb), (bx0, y1 - curb, bx1 - bx0, curb),
                                   (bx0, y0 + curb, curb, y1 - y0 - 2 * curb), (bx1 - curb, y0 + curb, curb, y1 - y0 - 2 * curb)):
                b.cbox(t(cx), t(cy), t(0.12), t(sx), t(sy), t(ch), t(0.02), "stone", stage=0.3)
            b.box(t(bx0 + curb), t(y0 + curb), t(0.12), t(bx1 - bx0 - 2 * curb), t(y1 - y0 - 2 * curb), t(0.04),
                  "dark_wood", stage=0.32)  # the bin's boarded floor, off the paving
            ix, iy, iw, idp = bx0 + curb + 0.02, y0 + curb + 0.02, bx1 - bx0 - 2 * curb - 0.04, y1 - y0 - 2 * curb - 0.04
            z = 0.16
            for load in range(1, 5):  # one strip per load, west to east
                sx0 = ix + (load - 1) * iw / 4
                if b.detail:
                    for f, food in enumerate(F.FOODS):
                        b.store = (slot, f, load)
                        F.strip(b, food, sx0, iy, z, iw / 4, idp, rng)
                        b.store = None
                else:  # the far view: a block per strip in the colour of what the slot holds
                    b.store = (slot, 99, load)
                    b.box(t(sx0 + 0.01), t(iy), t(z), t(iw / 4 - 0.02), t(idp), t(0.12), "grain", stage=0.99)
                    b.store = None
    # Life by it (R-018 point 6): ivy up the hall's east end, a jar of water and a pot of herbs by a gate.
    D.ivy(b, 7.6, 0.7, 1.6, 0.3, 3.0, rng, along_x=False, out=1)
    west = story not in ("timber",)  # the timber granary's ramp takes the west end of the aisle
    D.hydria(b, 0.95 if west else 6.95, 5.15, scale=0.85, rng=rng, z=0.12)
    D.potted_plant(b, 1.4 if west else 6.5, 5.2, scale=0.75, rng=rng, z=0.12)
    if story == "timber":  # the big thing at the front: a ramp of planks from the gate and sacks heaped by it
        b.solid("ramp", t(0.45), t(4.8), t(0.12), t(2.4), t(5.5), t(0.3), block="ramp")
        b.box(t(0.45), t(4.8), t(0.12), t(1.95), t(0.7), t(0.18), "wood", stage=0.5)  # the platform
        for k, (sx, sy, sz) in enumerate(((0.7, 4.98, 0.3), (1.15, 4.98, 0.3), (1.6, 4.98, 0.3), (0.92, 5.3, 0.3),
                                           (1.37, 5.3, 0.3), (1.15, 5.14, 0.69))):
            D.sack(b, sx, sy, scale=0.62, rng=rng, name="ramp sack %d" % k, z=sz)
    elif story != "crane":  # sacks waiting in the aisle to be emptied into a bin
        D.sack(b, 6.95 if west else 1.0, 5.15, scale=0.75, rng=rng, z=0.12)
        D.sack(b, 6.5 if west else 1.45, 5.2, scale=0.65, rng=rng, name="sack 2", z=0.12)
    if story == "crane":
        _granary_crane(b, rng)
    D.grass(b, rng, 20)
    b.scaffold(height=5.8 * M)


def _granary_crane(b, rng):
    """The crane story's big thing (2026-11-28; owner: a wooden mechanism, a windlass, at work in a loop): a mast
    by the east gate, a jib on a turning collar with a pulley at its end, the rope down to a net of sacks, and a
    windlass on two trestles in the aisle, a spoked wheel on its drum. Its work loop (R-020, 10 s): the net rises
    from the aisle to the loft door's height, the jib swings to the door (a quarter turn), the sacks go in, the
    jib swings back and the empty rope comes down for the next load. Groups: 1 the jib, 2 the rope, 3 the load,
    4 the windlass's drum and wheel."""
    import math as m_
    from mathutils import Matrix
    mx, my = 6.8, 5.15  # the mast (metres), under the loft door's middle (x 6.4-7.2 m) when the jib swings to it
    top, reach = 4.35, 1.8  # the collar's height; the jib's reach (to the west at rest, over the aisle)
    px, py, pz = mx - reach, my, top + 0.4  # the pulley at the jib's end
    ground = 0.12
    lift = 2.6  # to the loft door's sill (2.6 m) from the aisle's paving
    b.cbox(t(mx - 0.2), t(my - 0.2), t(ground), t(0.4), t(0.4), t(0.3), t(0.03), "stone", stage=0.4)  # its foot
    b.solid("crane", t(mx - 0.2), t(my - 0.2), t(ground), t(mx + 0.2), t(my + 0.2), t(top), block="crane")
    b.log((t(mx), t(my), t(ground + 0.3)), (t(mx), t(my), t(top + 0.12)), t(0.08), sides=8, stage=0.5)  # the mast
    for k in range(4):  # struts from the foot up the mast
        a = k * m_.pi / 2 + m_.pi / 4
        b.log((t(mx + 0.32 * m_.cos(a)), t(my + 0.32 * m_.sin(a)), t(ground)), (t(mx), t(my), t(1.3)), t(0.035),
              sides=6, stage=0.5)
    # 1: the jib on its collar, a brace under it, the pulley's cheeks.
    b.loop = 1
    b.column(t(mx), t(my), t(top), t(0.12), t(0.16), "dark_wood", sides=10, stage=0.55)
    b.log((t(mx + 0.25), t(my), t(top + 0.1)), (t(px), t(py), t(pz)), t(0.06), sides=8, stage=0.55)
    b.log((t(mx), t(my), t(top - 0.7)), (t(mx - 0.9), t(my), t(top + 0.27)), t(0.035), sides=6, stage=0.56)
    b.box(t(mx + 0.25), t(my - 0.12), t(top + 0.02), t(0.25), t(0.24), t(0.22), "stone", stage=0.56)  # a counterweight
    if b.detail:
        for side in (-1, 1):
            b.box(t(px - 0.07), t(py + side * 0.05 - 0.01), t(pz - 0.12), t(0.14), t(0.02), t(0.16), "dark_wood", stage=0.57)
        b.log((t(px), t(py - 0.04), t(pz - 0.05)), (t(px), t(py + 0.04), t(pz - 0.05)), t(0.06), sides=10, stage=0.57)
    # 2: the rope, from the pulley down to the load's ring.
    b.loop = 2
    load_top = ground + 0.62
    b.tube_path([(t(px), t(py), t(pz - 0.05)), (t(px), t(py), t(load_top))], t(0.012), "rope", sides=5, stage=0.9)
    # 3: the load: a hook and a net of three sacks, waiting on the paving.
    b.loop = 3
    b.lathe(t(px), t(py), t(load_top - 0.06), [(t(0.025), 0), (t(0.025), t(0.06))], "iron", sides=6, stage=0.9)
    for k, (dx, dy, dz) in enumerate(((-0.13, 0.0, 0.0), (0.13, 0.0, 0.0), (0.0, 0.0, 0.24))):
        with b.making("cloth"):
            b.lathe(t(px + dx), t(py + dy), t(ground + dz), [(t(0.09), 0), (t(0.16), t(0.12)), (t(0.13), t(0.26)),
                                                             (t(0.05), t(0.32))], "linen", sides=10, stage=0.9,
                    tint=rng.uniform(0.3, 0.7))
    if b.detail:
        b.tube_path([(t(px - 0.25), t(py), t(ground + 0.05)), (t(px), t(py), t(load_top - 0.06)),
                     (t(px + 0.25), t(py), t(ground + 0.05))], t(0.01), "rope", sides=4, stage=0.9)
    # The windlass in the aisle, west of the mast: two trestles, and (4) its drum with a spoked wheel and handles.
    b.loop = None
    wx, wz, half = 6.3, 0.75, 0.28
    for side in (-1, 1):
        y = my + side * half
        b.log((t(wx - 0.22), t(y), t(ground)), (t(wx), t(y), t(wz + 0.05)), t(0.035), sides=6, stage=0.5)
        b.log((t(wx + 0.22), t(y), t(ground)), (t(wx), t(y), t(wz + 0.05)), t(0.035), sides=6, stage=0.5)
    b.loop = 4
    b.log((t(wx), t(my - half - 0.04), t(wz)), (t(wx), t(my + half + 0.04), t(wz)), t(0.07), sides=10, stage=0.55)
    wr = 0.3
    rim = [(t(wx), t(my + half + 0.1), t(wz + wr * m_.cos(2 * m_.pi * k / 12))) for k in range(0)]
    ring = [(t(wx + wr * m_.cos(2 * m_.pi * k / 16)), t(my + half + 0.1), t(wz + wr * m_.sin(2 * m_.pi * k / 16)))
            for k in range(17)]
    b.tube_path(ring, t(0.025), "wood", sides=6, stage=0.56, caps=False)
    for k in range(4):  # spokes, their ends out as handles
        a = k * m_.pi / 4
        p0 = (t(wx + (wr + 0.12) * m_.cos(a)), t(my + half + 0.1), t(wz + (wr + 0.12) * m_.sin(a)))
        p1 = (t(wx - (wr + 0.12) * m_.cos(a)), t(my + half + 0.1), t(wz - (wr + 0.12) * m_.sin(a)))
        b.log(p0, p1, t(0.022), sides=6, stage=0.56)
    b.loop = None
    del rim

    period = 10.0
    lift_t = t(lift)
    pivot = (t(mx), -t(my))  # Blender's frame: y is -y
    pulley = (t(px), -t(py), t(pz - 0.05))
    rope_len = t(pz - 0.05 - load_top)
    drum = (t(wx), -t(my), t(wz))

    def ease(f):
        f = min(max(f, 0.0), 1.0)
        return f * f * (3 - 2 * f)

    def pose(time):
        tt = time % period
        h = lift_t * (ease(tt / 2.5) if tt < 5.5 else 1.0 - ease((tt - 7.5) / 2.0))
        turn = -m_.pi / 2 * (ease((tt - 2.5) / 2.0) if tt < 5.5 else 1.0 - ease((tt - 5.5) / 2.0))
        shown = tt < 5.2 or tt > 9.6  # the sacks go in at the door; a new load is ready in the aisle
        slew = (Matrix.Translation((pivot[0], pivot[1], 0)) @ Matrix.Rotation(turn, 4, "Z")
                @ Matrix.Translation((-pivot[0], -pivot[1], 0)))
        k = (rope_len - h) / rope_len
        rope = (slew @ Matrix.Translation(pulley) @ Matrix.Diagonal((1, 1, k, 1)) @ Matrix.Translation(
            tuple(-c for c in pulley)))
        load = slew @ Matrix.Translation((0, 0, h))
        if not shown:
            centre = (t(px), -t(py), t(ground + 0.2) + h)
            load = Matrix.Translation(centre) @ Matrix.Diagonal((0.001, 0.001, 0.001, 1)) @ Matrix.Translation(
                tuple(-c for c in centre)) @ load
        wheel = Matrix.Translation(drum) @ Matrix.Rotation(h / t(0.07), 4, "Y") @ Matrix.Translation(
            tuple(-c for c in drum))
        return {1: slew, 2: rope, 3: load, 4: wheel}
    b.loop_anim = (period, pose)
    b.loop_allow = ("crane",)  # the collar turns on its own mast



@model("storehouse", "storehouse", "magazyn: osiem otwartych przegród z towarem widocznym z góry, kantor z dachem z patyny w tylnym narożniku")
def storehouse(b, rng, story=None):
    """The storehouse (3 x 3 tiles, 6 x 6 m; data/building_stats.json: 12 workers; Z:68-69; doc 19: 8 slots x 4
    loads, a sculpture a slot): as the reference lays it (S-008, eZeus ewarehouse.cpp: eight of the nine tiles are
    its spaces, the ninth the building), eight open bays of 2 x 2 m in low walls, open to the sky so the camera sees
    every good from above (docs/STYL-BUDOWLI.md ch. 14), and in the back corner (north-west, away from the camera)
    the clerk's office under a roof of copper-patina tiles (stores, R-018). A bay holds one good: each load a
    quarter of it, in the good's shape and colour (bo_goods.py); a sculpture the whole bay. Stories (ch. 5):
    "timber" an office of boards and fences of planks between the bays, a weighing beam at its door; "stone" an
    office of dressed stone, the bays' walls higher, a stele with the accounts; "crane" a two-storey office with a
    loft door and a wall crane hoisting a crate from the next bay in a work loop (R-020)."""
    import bo_goods as GD
    W = 6.0
    b.box(t(0.05), t(0.05), 0, t(W - 0.1), t(W - 0.1), t(0.12), "stone", stage=0.02, tint=0.45)
    b.solid("yard", t(0.05), t(0.05), 0, t(W - 0.05), t(W - 0.05), t(0.12), block="yard")
    z0 = 0.12
    # The office in the north-west tile on a stone socle (docs/STYL-BUDOWLI.md ch. 3 point 2, as the granary's
    # hall): walls, a door to the porch on its south, a window east; the crane's a storey higher with a loft door
    # east, toward its crane.
    zw = 0.3  # the socle's top: the walls stand on it
    D.footing(b, 0.15, 0.15, 1.6, 1.4, h=zw, rng=rng, group="office")
    hw = 3.2 if story == "crane" else 2.3
    walls = {"timber": dict(part="wood", block=(1.1, 0.2)), "stone": dict(part="stone", block=(0.55, 0.3))}.get(
        story, dict(plaster="plaster"))
    windows = [("e", 0.18, 0.44, 1.0, 0.45)] + ([("e", 0.14, 0.52, 1.95, 0.9)] if story == "crane" else [])
    _room(b, rng, 0.15, 0.15, 1.6, 1.4, zw, hw, thick=0.3, doors=[("s", 0.45, 0.7, 1.75)], windows=windows,
          group="office", **walls)
    # Its ornament, plain as a store's (ch. 14 point 7a, as the granary's): a painted key under the eaves on the
    # faces the camera sees (the east one only where no crane beam runs through it), antefixes along the eaves in
    # both views, palmettes on the gables.
    if b.detail:
        D.meander(b, 0.2, 1.575, 1.5, zw + hw - 0.25, along_x=True, outward=1, unit=0.06, part="ochre", stage=0.6)
        if story != "crane":
            D.meander(b, 1.775, 0.2, 1.3, zw + hw - 0.25, along_x=False, outward=1, unit=0.06, part="ochre",
                      stage=0.6)
    D.tiled_roof(b, 0.15, 0.15, 1.6, 1.4, zw + hw, 0.55, rng, along_x=True, overhang=0.18, tiles="roof_patina",
                 antefix=True, group="office")
    if b.detail:
        _acroteria(b, 0.15, 0.15, 1.6, 1.4, zw + hw, 0.55 * D.ROOF_STEEP, 0.18, size=0.24)
    # The bays: low walls round each 2 x 2 m tile but the office's, each wall once; a boarded floor.
    curb = 0.12
    ch = 0.55 if story == "stone" else 0.38
    edges = set()
    bays = [(c, r) for r in range(3) for c in range(3) if (c, r) != (0, 0)]
    for c, r in bays:
        x0, y0 = c * 2.0, r * 2.0
        edges |= {("x", x0, y0), ("x", x0, y0 + 2.0), ("y", x0, y0), ("y", x0 + 2.0, y0)}
    for axis, ex, ey in sorted(edges):
        lo, hi = 0.05, W - 0.05
        if axis == "x":  # along x at y = ey
            y = min(max(ey - curb / 2, lo), hi - curb)
            x_a, x_b = max(ex, lo), min(ex + 2.0, hi)
            if story == "timber":
                _fence(b, x_a, y + curb / 2, x_b, y + curb / 2, z0, ch + 0.2)
            else:
                b.cbox(t(x_a), t(y), t(z0), t(x_b - x_a), t(curb), t(ch), t(0.02), "stone", stage=0.3,
                       tint=rng.uniform(0.35, 0.6))
        else:
            x = min(max(ex - curb / 2, lo), hi - curb)
            y_a, y_b = max(ey, lo), min(ey + 2.0, hi)
            if story == "timber":
                _fence(b, x + curb / 2, y_a, x + curb / 2, y_b, z0, ch + 0.2)
            else:
                b.cbox(t(x), t(y_a), t(z0), t(curb), t(y_b - y_a), t(ch), t(0.02), "stone", stage=0.3,
                       tint=rng.uniform(0.35, 0.6))
    for slot, (c, r) in enumerate(bays):
        x0, y0 = c * 2.0, r * 2.0
        ix, iy = x0 + 0.1 + (0.05 if c == 0 else 0), y0 + 0.1 + (0.05 if r == 0 else 0)
        iw, idp = x0 + 2.0 - 0.1 - (0.05 if c == 2 else 0) - ix, y0 + 2.0 - 0.1 - (0.05 if r == 2 else 0) - iy
        b.box(t(ix), t(iy), t(z0), t(iw), t(idp), t(0.03), "dark_wood", stage=0.32, tint=0.45)
        z = z0 + 0.03
        for q in range(4):  # one quarter a load: north-west, north-east, south-west, south-east
            cx0, cy0 = ix + (q % 2) * iw / 2, iy + (q // 2) * idp / 2
            if not b.detail:
                b.store = (slot, 99, q + 1)
                b.box(t(cx0 + 0.04), t(cy0 + 0.04), t(z), t(iw / 2 - 0.08), t(idp / 2 - 0.08), t(0.22), "grain",
                      stage=0.99)
                b.store = None
                continue
            for good in GD.GOODS:
                if good == "sculpture":
                    continue
                b.store = (slot, GD.code(good), q + 1)
                GD.cell(b, good, cx0, cy0, z, iw / 2, idp / 2, rng)
                b.store = None
        if b.detail:  # a sculpture: the whole bay, one to a bay
            b.store = (slot, GD.code("sculpture"), 1)
            GD.sculpture(b, ix + iw / 2, iy + idp / 2, z, rng)
            b.store = None
    # The porch before the office's door (y 1.6-1.9): a water jar, the story's thing.
    # West of the door (x 0.6-1.3 m) the jar and a pot of herbs, east of it the story's thing by the fence (x 2 m):
    # the camera looks from the south-east, so nothing stands before the door.
    D.hydria(b, 0.46, 1.76, scale=0.5, rng=rng, z=z0)
    D.potted_plant(b, 0.2, 1.76, scale=0.35, rng=rng, z=z0)  # a pot of herbs in the porch's corner
    if story == "timber":
        _weighing_beam(b, 1.61, 1.74, z0, arm=0.26)  # its pan clear of the fence (its solid, 2026-11-29)
    elif story == "stone":
        _accounts_stele(b, 1.05, 1.62, z0)
    elif story == "crane":
        _storehouse_crane(b, rng, z0, hw, zw)
    D.ivy(b, 0.15, 0.15, 1.2, zw, zw + hw - 0.6, rng, along_x=False, out=-1)
    D.grass(b, rng, 12)  # last: on the free ground at the plot's edge
    b.scaffold(height=t(zw + hw + 0.9))


@D.finishing
def _accounts_stele(b, x, y, z):
    """A marble stele with the store's accounts painted on it, by the office door."""
    b.prop("stele", t(x), t(y), t(z), t(x + 0.28), t(y + 0.12), t(z + 1.01))
    b.cbox(t(x), t(y), t(z), t(0.28), t(0.12), t(0.95), t(0.015), "marble", stage=0.6, tint=0.55)
    b.prism(t(x), t(y), t(z + 0.95), t(0.28), t(0.12), t(0.06), "marble", stage=0.6)  # the stele's pediment
    if b.detail:  # its lines of accounts, painted
        for k in range(5):
            b.box(t(x + 0.04), t(y + 0.125), t(z + 0.35 + k * 0.1), t(0.2), t(0.004), t(0.02), "dark_wood", stage=0.61)


def _fence(b, xa, ya, xb, yb, z, h):
    """A fence of planks between two bays: posts every metre, two rails, boards along them; a solid along it."""
    L = math.hypot(xb - xa, yb - ya)
    b.solid("fence", t(min(xa, xb) - 0.045), t(min(ya, yb) - 0.045), t(z), t(max(xa, xb) + 0.045),
            t(max(ya, yb) + 0.045), t(z + h), block="fence")
    n = max(1, round(L / 1.0))
    ux, uy = (xb - xa) / L, (yb - ya) / L
    for k in range(n + 1):
        px, py = xa + ux * L * k / n, ya + uy * L * k / n
        px = min(max(px, 0.09), 5.91)
        py = min(max(py, 0.09), 5.91)
        b.box(t(px - 0.04), t(py - 0.04), t(z), t(0.08), t(0.08), t(h), "wood", stage=0.3, tint=0.45)
    for zz in (0.12, h - 0.1):
        if abs(ux) > 0.5:
            b.box(t(min(xa, xb) + 0.04), t(ya - 0.025), t(z + zz), t(L - 0.08), t(0.05), t(0.07), "wood", stage=0.31)
        else:
            b.box(t(xa - 0.025), t(min(ya, yb) + 0.04), t(z + zz), t(0.05), t(L - 0.08), t(0.07), "wood", stage=0.31)


@D.finishing
def _weighing_beam(b, x, y, z, arm=0.35):
    """A weighing beam by the office door: a post, the beam across it (`arm` each side), a pan on chains at each
    end."""
    pan = arm - 0.03
    b.prop("weighing beam", t(x - pan - 0.11), t(y - 0.11), t(z), t(x + pan + 0.11), t(y + 0.11), t(z + 1.25))
    b.box(t(x - 0.04), t(y - 0.04), t(z), t(0.08), t(0.08), t(1.25), "dark_wood", stage=0.6)
    b.log((t(x - arm), t(y), t(z + 1.2)), (t(x + arm), t(y), t(z + 1.2)), t(0.025), sides=6, stage=0.6)
    for s_ in (-1, 1):
        px = x + s_ * pan
        if b.detail:
            for k in range(3):
                a = 2 * math.pi * k / 3
                b.tube_path([(t(px), t(y), t(z + 1.19)), (t(px + 0.08 * math.cos(a)), t(y + 0.08 * math.sin(a)), t(z + 0.8))],
                            t(0.005), "iron", sides=4, stage=0.6)
        b.lathe(t(px), t(y), t(z + 0.76), [(t(0.04), 0), (t(0.1), t(0.04))], "bronze", sides=10 if b.detail else 6,
                stage=0.6)


def _storehouse_crane(b, rng, z0, hw, zw):
    """The crane story's big thing (R-020): a wall crane over the office's loft door: a hoist beam out east from the
    wall top over the next bay, a pulley at its end; its rope lifts a crate from that bay to the door,
    the crate runs in on the beam, the empty rope comes down again (10 s). Groups: 1 the rope, 2 the crate."""
    from mathutils import Matrix
    wall_x, y = 1.75, 0.85  # the office's east face; the loft door's middle
    top = zw + hw - 0.15  # the walls stand on the socle (zw), the crate in the bay on the yard (z0)
    px = 3.0  # the pulley, over the bay (1, 0)
    # A hoist beam, as on old granaries: cantilevered out through the wall under the eaves, its tail inside lying
    # across the walls to the west wall (inner face x 0.45 m), no brace under it: the wall below is all loft door
    # and open shutters, which a brace would cross.
    b.box(t(0.45), t(y - 0.08), t(top - 0.1), t(px + 0.12 - 0.45), t(0.16), t(0.16), "dark_wood", stage=0.62)
    b.solid("hoist beam", t(0.45), t(y - 0.08), t(top - 0.18), t(px + 0.12), t(y + 0.08), t(top + 0.06), block="office")
    b.log((t(px), t(y - 0.06), t(top - 0.12)), (t(px), t(y + 0.06), t(top - 0.12)), t(0.06), sides=10 if b.detail else 6,
          stage=0.63)
    floor = z0 + 0.03
    crate_h = 0.4
    b.loop = 1
    b.tube_path([(t(px), t(y), t(top - 0.15)), (t(px), t(y), t(floor + crate_h + 0.12))], t(0.012), "rope", sides=5,
                stage=0.9)
    b.loop = 2
    b.cbox(t(px - 0.25), t(y - 0.22), t(floor), t(0.5), t(0.44), t(crate_h), t(0.02), "wood", stage=0.9, tint=0.55)
    if b.detail:
        for zz in (0.06, crate_h - 0.1):
            b.box(t(px - 0.26), t(y - 0.23), t(floor + zz), t(0.52), t(0.46), t(0.04), "dark_wood", stage=0.9)
    b.lathe(t(px), t(y), t(floor + crate_h), [(t(0.02), 0), (t(0.02), t(0.12))], "iron", sides=6, stage=0.9)
    b.loop = None
    period = 10.0
    door_z = zw + 1.95  # the loft door's sill
    lift = t(door_z - floor)
    run = t(px - wall_x - 0.3)  # to the door's face, the crate (0.52 m with its bands) still outside the wall's box (bo_loop.check)
    pulley = (t(px), -t(y), t(top - 0.15))
    rope_len = t(top - 0.15 - (floor + crate_h + 0.12))

    def ease(f):
        f = min(max(f, 0.0), 1.0)
        return f * f * (3 - 2 * f)

    def pose(time):
        tt = time % period
        h = lift * (ease(tt / 3.0) if tt < 6.0 else 1.0 - ease((tt - 7.0) / 2.5))
        slide = run * (ease((tt - 3.2) / 2.0) if tt < 6.0 else 0.0)  # in along the beam to the door
        k = max((rope_len - h) / rope_len, 0.02)
        rope = Matrix.Translation((-slide, 0, 0)) @ Matrix.Translation(pulley) @ Matrix.Diagonal((1, 1, k, 1)) @ \
            Matrix.Translation(tuple(-c for c in pulley))
        crate = Matrix.Translation((-slide, 0, h))
        if 5.4 < tt < 9.4:  # taken in at the door; a new crate waits in the bay
            centre = (t(px) - slide, -t(y), t(floor + 0.2) + h)
            crate = Matrix.Translation(centre) @ Matrix.Diagonal((0.001, 0.001, 0.001, 1)) @ Matrix.Translation(
                tuple(-c for c in centre)) @ crate
        return {1: rope, 2: crate}
    b.loop_anim = (period, pose)
    b.loop_allow = ("hoist beam",)  # the rope runs from the pulley at the beam's end


import bo_guild as _GU


@model("artisans_guild", "artisans_guild", "gildia rzemieślników: dom cechu z kamienia łamanego pod brązową dachówką z wieńcem nad drzwiami, żuraw z dwóch nóg z bloczkiem i kołowrotem, który podnosi i opuszcza marmurowy bęben kolumny w pętli pracy; dachówki na palecie, belki, leżące bębny, stojak z narzędziami")
def artisans_guild(b, rng, story=None):
    _GU.build(b, rng, story or "plans", _room)


for _story, _note in _GU.STORIES.items():
    MODELS["artisans_guild_" + _story] = ((lambda b, rng, story=_story: artisans_guild(b, rng, story)),
                                          "artisans_guild", MODELS["artisans_guild"][2] + "; historia: " + _note)


import bo_blackmarble as _BM


@model("black_marble_workshop", "black_marble_workshop", "warsztat czarnego marmuru: dom z kamienia łamanego pod brązową dachówką, ościeża drzwi i narożniki z czarnego marmuru; blok czarnego marmuru na saniach z wałkami cięty na płyty (płyt ubywa z każdym miesiącem pracy), przed nim ława, na której kamień szlifierski poleruje płytę w pętli pracy, dzban wody; wypolerowane bloki na płozach według zapasu, stojak z narzędziami")
def black_marble_workshop(b, rng, story=None):
    _BM.build(b, rng, story or "obelisk", _room)


for _story, _note in _BM.STORIES.items():
    MODELS["black_marble_workshop_" + _story] = ((lambda b, rng, story=_story: black_marble_workshop(b, rng, story)),
                                                 "black_marble_workshop", MODELS["black_marble_workshop"][2] + "; historia: " + _note)


import bo_refinery as _RF


@model("refinery", "refinery", "rafineria orichalku (Atlantyda): ten sam warsztat co odlewnia w wyglądzie Atlantydy: dom z bielonej cegły pod brązową dachówką z błękitnym cokołem, drzwiami w ramie z orichalku i muszlą na szczycie; kosze rudy z czerwonymi samorodkami według kursów, ten sam kopulasty piec z miechem w pętli pracy, spust płynnego orichalku do form, skrzące czerwone sztaby orichalku według zapasu, węgiel drzewny")
def refinery(b, rng, story=None):
    _RF.build(b, rng, story or "trident", _room)


for _story, _note in _RF.STORIES.items():
    MODELS["refinery_" + _story] = ((lambda b, rng, story=_story: refinery(b, rng, story)),
                                    "refinery", MODELS["refinery"][2] + "; historia: " + _note)


import bo_ranch as _RA


@model("horse_ranch", "horse_ranch", "stadnina: długa stajnia z bielonej cegły mułowej pod strzechą z trojgiem drzwi, kamienne koryto, przy którym gniady koń pije w pętli pracy, worki pszenicy według zapasu, drabina z sianem; wybieg osobnym modelem")
def horse_ranch(b, rng, story=None):
    _RA.build(b, rng, story or "poseidon", _room)


for _story, _note in _RA.STORIES.items():
    MODELS["horse_ranch_" + _story] = ((lambda b, rng, story=_story: horse_ranch(b, rng, story)),
                                       "horse_ranch", MODELS["horse_ranch"][2] + "; historia: " + _note)


@model("horse_ranch_enclosure", "horse_ranch_enclosure", "wybieg stadniny (3 x 3 pola obok stadniny, bramą do niej): ogrodzenie ze słupów i dwóch żerdzi, drabina z sianem, koryto, do sześciu koni czekających według zapasu")
def horse_ranch_enclosure(b, rng):
    _RA.build_enclosure(b, rng)


import bo_chariots as _CH


@model("chariot_factory", "chariot_factory", "wytwórnia rydwanów (Atlantyda): hala z bielonej cegły pod brązową dachówką z błękitnym cokołem, drzwiami w ramie z orichalku i muszlą na szczycie; pudło rydwanu na kozłach i koło obracające się na stojaku kołodzieja w pętli pracy; drewno, konie przywiązane do żerdzi i gotowe rydwany postawione na sztorc według zapasu")
def chariot_factory(b, rng, story=None):
    _CH.build(b, rng, story or "prize", _room)


for _story, _note in _CH.STORIES.items():
    MODELS["chariot_factory_" + _story] = ((lambda b, rng, story=_story: chariot_factory(b, rng, story)),
                                           "chariot_factory", MODELS["chariot_factory"][2] + "; historia: " + _note)


import bo_palace as _PA


@model("palace", "palace", "pałac: sala z niebiesko-szarych ciosów na podium z trzech stopni, olbrzymi portyk jońskich kolumn pod frontonem z błękitnym polem i dachem ze złotej dachówki, dwa pawilony z własnymi frontonami, loggie z tarasem i balustradą, złocone akroteria; dziedziniec z rozetą z barwnych kamieni, cztery maszty z proporcami powiewającymi w pętli pracy, latarnie ze złoconymi kulami, cyprysy")
def palace(b, rng, story=None):
    _PA.build(b, rng, story or "founder", _room)


for _story, _note in _PA.STORIES.items():
    MODELS["palace_" + _story] = ((lambda b, rng, story=_story: palace(b, rng, story)),
                                  "palace", MODELS["palace"][2] + "; historia: " + _note)


import bo_observatory as _OB


@model("observatory", "observatory", "obserwatorium (Atlantyda): okrągła budowla na podium z trzech stopni, kolumnada wokół bębna z marmurowych ciosów pod pierścieniowym dachem z turkusowej dachówki, orichalkowe drzwi, na szczycie taras ze sferą armilarną, która obraca się w pętli pracy; ogród z cyprysami i basenem z muszlą")
def observatory(b, rng, story=None):
    _OB.build(b, rng, story or "apollo")


for _story, _note in _OB.STORIES.items():
    MODELS["observatory_" + _story] = ((lambda b, rng, story=_story: observatory(b, rng, story)),
                                       "observatory", MODELS["observatory"][2] + "; historia: " + _note)


def flat_bold(b, rng, story=None):
    """A trial (owner, 2026-11-28: bolder massing, as the reference's stepped houses): the flat as three volumes
    side by side, each its own height and roof: a one-storey west room under a lean-to, a three-storey middle
    house with a steep gable and deep eaves, a two-storey east wing under a lean-to against it; a wooden
    balcony on the middle house hung from its wall. Exported only with BO_BOLD=1, not in the game."""
    # West room: one storey.
    D.footing(b, 0.25, 0.55, 1.2, 2.8, h=0.3, rng=rng, group="west")
    _room(b, rng, 0.3, 0.6, 1.1, 2.7, 0.3, 2.0, plaster="plaster", doors=[("s", 0.15, 0.75, 1.65)],
          windows=[("w", 0.8)], stage=(0.1, 0.5), group="west")
    D.shed_roof(b, 0.3, 0.6, 1.1, 2.7, 2.3, 2.85, rng, falls="w", overhang=0.3, group="west")
    # Middle house: three storeys, the tallest part.
    D.footing(b, 1.35, 0.35, 1.5, 3.0, h=0.3, rng=rng)
    _room(b, rng, 1.4, 0.4, 1.4, 2.9, 0.3, 2.0, thick=0.42, part="stone", block=(0.55, 0.3),
          doors=[("s", 0.27, 0.85, 1.75)], wreath=True)
    _room(b, rng, 1.4, 0.4, 1.4, 2.9, 2.3, 1.8, plaster="plaster", doors=[("s", 0.32, 0.75, 1.65)],
          windows=[("n", 0.5)], stage=(0.45, 0.6))
    _room(b, rng, 1.4, 0.4, 1.4, 2.9, 4.1, 1.3, plaster="plaster", windows=[("s", 0.48, 0.42, 0.5, 0.45)],
          stage=(0.6, 0.66), ornate=True)
    b.box(t(1.37), t(0.37), t(4.05), t(1.46), t(2.96), t(0.12), "red_paint", stage=0.6, plaster=True)  # a red band
    ridge = D.tiled_roof(b, 1.4, 0.4, 1.4, 2.9, 5.4, 0.8, rng, along_x=False, overhang=0.34, antefix=True)
    D.chimney_pot(b, 2.1, 1.2, ridge(1.2), rng, scale=1.1)
    # East wing: two storeys.
    D.footing(b, 2.85, 0.85, 0.9, 2.2, h=0.3, rng=rng, group="east")
    _room(b, rng, 2.85, 0.9, 0.85, 2.1, 0.3, 1.9, plaster="plaster", doors=[("s", 0.05, 0.7, 1.6)],
          windows=[("e", 0.7)], stage=(0.15, 0.5), group="east")
    _room(b, rng, 2.85, 0.9, 0.85, 2.1, 2.2, 1.6, plaster="plaster", windows=[("s", 0.2, 0.4), ("e", 0.6)],
          stage=(0.45, 0.6), group="east")
    D.shed_roof(b, 2.85, 0.9, 0.85, 2.1, 3.8, 4.25, rng, falls="e", overhang=0.22, group="east")
    # The balcony before the middle house's upper door, hung from its wall by iron ties.
    fx0, fx1, fy0, fy1, fz = 1.45, 2.75, 3.3, 3.75, 2.35
    b.box(t(fx0), t(fy0), t(fz - 0.05), t(fx1 - fx0), t(fy1 - fy0), t(0.05), "wood", stage=0.62)
    b.solid("balcony", t(fx0), t(fy0 + 0.0), t(fz - 0.05), t(fx1), t(fy1), t(fz), block="balcony")
    top = fz + 0.8
    for px in (fx0 + 0.04, fx1 - 0.04):
        for py in (fy0 + 0.04, fy1 - 0.04):
            b.cbox(t(px - 0.035), t(py - 0.035), t(fz), t(0.07), t(0.07), t(top - fz + 0.04), t(0.01), "dark_wood", stage=0.63)
            b.solid("balcony post", t(px - 0.035), t(py - 0.035), t(fz), t(px + 0.035), t(py + 0.035), t(top + 0.04), block="balcony")
    for rx, ry, rw, rd in ((fx0, fy1 - 0.07, fx1 - fx0, 0.07), (fx0, fy0, 0.07, fy1 - fy0), (fx1 - 0.07, fy0, 0.07, fy1 - fy0)):
        b.cbox(t(rx), t(ry), t(top - 0.02), t(rw), t(rd), t(0.06), t(0.01), "dark_wood", stage=0.64)
        b.box(t(rx + 0.01), t(ry + 0.01), t(fz), t(rw - 0.02), t(rd - 0.02), t(0.04), "dark_wood", stage=0.63)
    b.solid("balcony rail", t(fx0), t(fy1 - 0.07), t(top - 0.02), t(fx1), t(fy1), t(top + 0.04), block="balcony")
    for sx in (fx0, fx1 - 0.08):  # the ends' rails over their balusters
        b.solid("balcony end rail", t(sx), t(fy0), t(top - 0.02), t(sx + 0.08), t(fy1 - 0.07), t(top + 0.04), block="balcony")
    if b.detail:
        for i in range(9):
            D.baluster(b, fx0 + 0.15 + i * (fx1 - fx0 - 0.3) / 8, fy1 - 0.035, fz + 0.04, top - fz - 0.06, stage=0.63)
        for py in (fy0 + 0.16, fy0 + 0.3):
            for px in (fx0 + 0.035, fx1 - 0.035):
                D.baluster(b, px, py, fz + 0.04, top - fz - 0.06, stage=0.63)
    for tx in (fx0 + 0.04, fx1 - 0.04):
        b.tube_path([(t(tx), t(3.33), t(3.95)), (t(tx), t(fy1 - 0.04), t(top + 0.02))], t(0.012), "iron", sides=6, stage=0.64)
        b.box(t(tx - 0.04), t(3.3), t(3.9), t(0.08), t(0.04), t(0.1), "iron", stage=0.64)
    if b.detail:
        D.potted_plant(b, fx0 + 0.25, fy0 + 0.22, scale=0.45, rng=rng, z=fz, name="balcony plant")
    # Life by the house: the level's goods, water, greenery.
    with D.goods(b, "food"):
        D.sack(b, 0.55, 3.72, scale=0.6, rng=rng)
        D.basket(b, 1.0, 3.72, "olives", scale=0.6, rng=rng)
    with D.goods(b, "fleece"):
        D.wool_bale(b, 3.2, 3.6, scale=0.6, rng=rng)
    D.hydria(b, 3.6, 3.62, scale=0.55, rng=rng)
    D.flower_box(b, 2.85 + 0.2 - 0.03, 3.0, 3.13, 0.46, rng, name="flower box")
    D.ivy(b, 3.7, 1.0, 0.6, 0.3, 2.0, rng, along_x=False, out=1)
    D.grass(b, rng, 26)
    b.scaffold(height=6.2 * M)


if os.environ.get("BO_BOLD"):
    MODELS["common_housing_5_bold"] = (flat_bold, "common_housing", "mieszkanie, próba śmielszej bryły (poza grą)")


def _stories():
    """Every level in each family's version: common_housing_<level>_<story> (boot.gd picks it by the id)."""
    for level, fn in ((1, shelter), (2, hut), (3, cabin), (4, homestead), (5, flat), (6, row_house), (7, city_house)):
        base = MODELS["common_housing_%d" % level]
        for story, spec in S.STORIES.items():
            MODELS["common_housing_%d_%s" % (level, story)] = (
                (lambda b, rng, fn=fn, story=story: fn(b, rng, story)), "common_housing",
                base[2] + "; historia: " + spec["name"])


_stories()


GRANARY_STORIES = {"timber": "drewniany: hala z desek, rampa z workami", "stone": "kamienny: hala z ciosów, mur z blankami",
                   "crane": "z żurawiem: drzwi na strych i żuraw z workami"}
for _story, _note in GRANARY_STORIES.items():
    MODELS["granary_" + _story] = ((lambda b, rng, story=_story: granary(b, rng, story)), "granary",
                                   MODELS["granary"][2] + "; historia: " + _note)
import bo_fountain as _F
for _story, _note in _F.STORIES.items():
    MODELS["fountain_" + _story] = ((lambda b, rng, story=_story: fountain(b, rng, story)), "fountain",
                                    MODELS["fountain"][2] + "; historia: " + _note)
STOREHOUSE_STORIES = {"timber": "drewniany: kantor z desek, płoty między przegrodami, waga przy drzwiach",
                      "stone": "kamienny: kantor z ciosów, wyższe murki, stela z rachunkami",
                      "crane": "z żurawiem: piętrowy kantor z drzwiami na strych i żurawiem ściennym"}
for _story, _note in STOREHOUSE_STORIES.items():
    MODELS["storehouse_" + _story] = ((lambda b, rng, story=_story: storehouse(b, rng, story)), "storehouse",
                                      MODELS["storehouse"][2] + "; historia: " + _note)
import bo_market as _M
import bo_farm as _FA

FARM_STORIES = {"old": "stara zagroda: stóg siana i żuraw studni", "young": "młode gospodarstwo: nowy płot wokół pól i sadzonki",
                "wealthy": "zamożny gospodarz: wóz, murowana brama z malowanym nadprożem i ceglany murek wokół pól"}
FARM_CROPS = {"wheat_farm": "wheat", "carrot_farm": "carrots", "onion_farm": "onions"}


def farm(b, rng, crop, story):
    """A farm (docs/STYL-BUDOWLI.md ch. 19; 3 x 3, 6 x 6 m): at the back a farmhouse of mudbrick on a stone socle
    under thatch (farms, ch. 2), its door to the fields; beside it the yard with the story's big thing; the fields
    of the crop in five plots before them, toward the camera (bo_farm)."""
    wealthy = story == "wealthy"
    D.footing(b, 0.3, 0.25, 3.2, 1.6, h=0.25, rng=rng)
    _room(b, rng, 0.35, 0.3, 3.1, 1.5, 0.25, 1.9, thick=0.34, doors=[("s", 1.1, 0.8, 1.6)],
          windows=[("e", 0.2, 0.4, 0.95, 0.35), ("s", 2.2, 0.4, 0.95, 0.35)], wreath=wealthy)
    if wealthy:  # a wealthy farmer's house under terracotta (owner, 2026-11-29), antefixes, a smoke pot on the ridge
        ridge = D.tiled_roof(b, 0.35, 0.3, 3.1, 1.5, 2.15, 0.75, rng, along_x=True, overhang=0.28, antefix=True)
        D.chimney_pot(b, 2.6, 1.05, ridge(2.6), rng, scale=0.8)
        # The ornament of a wealthy house (STYL-BUDOWLI.md ch. 2 point 3, as on the town houses of levels 3-5; owner,
        # 2026-11-29): a painted key along the east gable wall under the roof (the front's top is under the deep
        # eaves, out of the camera's sight), palmettes on the gables, a box of flowers under the front window.
        if b.detail:
            D.meander(b, 3.475, 0.3, 1.5, 1.86, along_x=False, outward=1, unit=0.055, part="ochre", stage=0.67)
            _acroteria(b, 0.35, 0.3, 3.1, 1.5, 2.15, 0.75 * D.ROOF_STEEP, 0.28, size=0.3)
        D.flower_box(b, 2.52, 1.8, 0.96, 0.46, rng, name="window flowers")
    else:
        D.thatch_roof(b, 0.35, 0.3, 3.1, 1.5, 2.15, 1.0 * D.ROOF_STEEP, rng, hip=0.3, overhang=0.28)
    D.ivy(b, 0.35, 0.6, 0.8, 0.25, 1.8, rng, along_x=False, out=-1)
    _farm_life(b, rng, crop)
    # A hoe and a sickle hung by the door; a sack of seed by it.
    b.prop("hoe", t(0.55), t(1.86), t(0.0), t(0.75), t(1.95), t(1.45))
    b.tube_path([(t(0.6), t(1.9), t(0.0)), (t(0.68), t(1.9), t(1.4))], t(0.018), "wood", sides=5, stage=0.95)
    b.box(t(0.56), t(1.88), t(0.0), t(0.12), t(0.05), t(0.12), "iron", stage=0.95)
    D.sack(b, 2.7, 1.98, scale=0.55, rng=rng, name="seed sack")
    _farm_story(b, rng, story)
    _FA.ground(b, rng)
    _FA.crops(b, crop)
    D.grass(b, rng, 22)
    b.scaffold(height=t(2.9))


def _farm_life(b, rng, crop):
    """Life at the farmhouse (STYL-BUDOWLI.md ch. 2 points 2 and 4, ch. 19 point 5): washing on a line in the
    lee of its east wall, the crop it grows by the door (a basket of it, a sheaf of wheat), a pot of flowers at its
    corner; all west of the door or beside the house, the way to the door free (ch. 3 point 13b)."""
    D.laundry_line(b, (3.58, 0.32), (3.58, 1.72), 1.55, rng)
    if crop == "wheat":
        _FA.sheaf(b, 1.05, 1.98)
    else:
        D.basket(b, 1.05, 1.975, crop, scale=0.42, rng=rng, name="crop basket")
    D.potted_plant(b, 0.15, 1.93, scale=0.38, rng=rng, name="corner pot")
@makes("straw", "plant")


def _farm_story(b, rng, story):
    """The story's big thing in the yard (x 3.7-5.9 m, y 0.1-1.9 m), beside the farmhouse."""
    if story == "old":  # a haystack round its pole; a well with a sweep over it
        b.prop("haystack", t(3.75), t(0.4), t(0.0), t(4.85), t(1.5), t(1.6))
        b.lathe(t(4.3), t(0.95), t(0.0), [(t(0.55), 0), (t(0.6), t(0.4)), (t(0.45), t(0.9)), (t(0.15), t(1.25)),
                                         (t(0.0), t(1.35))], "hay", sides=14 if b.detail else 7, stage=0.9, tint=0.6,
                shape=(lambda a: 1.0 + 0.05 * math.sin(6 * a)) if b.detail else None)
        b.tube_path([(t(4.3), t(0.95), t(1.2)), (t(4.32), t(0.95), t(1.6))], t(0.025), "wood", sides=5, stage=0.9)
        _FA.well_sweep(b, rng)
    elif story == "young":  # a new fence round the fields, saplings staked in the yard
        x0, y0, x1, y1 = _FA.FIELD
        runs = [((x0, y1 + 0.05), (x1, y1 + 0.05)), ((x0 - 0.04, y0), (x0 - 0.04, y1)), ((x1 + 0.04, y0), (x1 + 0.04, y1))]
        for (ax, ay), (bx, by) in runs:
            fx0, fy0 = min(max(min(ax, bx), 0.05), 5.95), min(max(min(ay, by), 0.05), 5.95)
            fx1, fy1 = min(max(max(ax, bx), 0.05), 5.95), min(max(max(ay, by), 0.05), 5.95)
            b.solid("fence", t(fx0 - 0.035), t(fy0 - 0.035), t(0.0), t(fx1 + 0.035), t(fy1 + 0.035), t(0.8), block="fence")
            L = math.hypot(bx - ax, by - ay)
            n = max(1, round(L / 1.0))
            for k in range(n + 1):
                px, py = ax + (bx - ax) * k / n, ay + (by - ay) * k / n
                px, py = min(max(px, 0.05), 5.95), min(max(py, 0.05), 5.95)
                b.box(t(px - 0.035), t(py - 0.035), t(0.0), t(0.07), t(0.07), t(0.8), "wood", stage=0.5, tint=0.75)
            for zz in (0.3, 0.65):
                if ay == by:
                    b.box(t(ax), t(min(ay, 5.93) - 0.02), t(zz), t(L), t(0.04), t(0.06), "wood", stage=0.5, tint=0.8)
                else:
                    b.box(t(min(max(ax, 0.07), 5.93) - 0.02), t(ay), t(zz), t(0.04), t(L), t(0.06), "wood", stage=0.5,
                          tint=0.8)
        for i, (x, y) in enumerate(((4.0, 0.55), (4.85, 1.35), (5.55, 0.6))):
            b.prop("sapling %d" % i, t(x - 0.3), t(y - 0.3), t(0.0), t(x + 0.3), t(y + 0.3), t(1.7))
            b.tube_path([(t(x), t(y), t(0.0)), (t(x + 0.02), t(y), t(1.3))], t(0.03), "bark", sides=6, stage=0.9)
            b.box(t(x + 0.06), t(y - 0.015), t(0.0), t(0.03), t(0.03), t(1.1), "wood", stage=0.9, tint=0.75)  # its stake
            K.blob(b, (x + 0.02, y, 1.4), (1, 0, 0), (0, 0, 1), (0, 1, 0),
                   lambda a, e, f: 0.27 * (1.0 + 0.12 * math.sin(5 * a + 2 * f)), "leaves", rings=6 if b.detail else 3,
                   segs=8 if b.detail else 5, tint=0.5)
        D.potted_plant(b, 4.4, 1.6, scale=0.45, rng=rng, name="seedling 1")
        D.potted_plant(b, 5.75, 1.65, scale=0.45, rng=rng, name="seedling 2")
    else:  # wealthy: a cart in the yard; a gate of two stone pillars under a painted lintel to the fields
        import bo_market as M
        b.solid("cart", t(4.0), t(0.62), t(0.0), t(5.3), t(1.38), t(0.53), block="cart")  # its bed on its wheels
        b.cbox(t(4.0), t(0.62), t(0.45), t(1.3), t(0.76), t(0.08), t(0.01), "wood", stage=0.6, tint=0.55)
        for yy in (0.62, 1.31):
            b.box(t(4.0), t(yy), t(0.53), t(1.3), t(0.07), t(0.3), "wood", stage=0.6, tint=0.5)
        for yy in (0.7, 1.24):  # the shafts, forward to the yard's east
            b.tube_path([(t(5.3), t(yy), t(0.5)), (t(5.8), t(yy), t(0.35))], t(0.025), "wood", sides=5, stage=0.6)
        b.prop("shafts", t(5.3), t(0.66), t(0.3), t(5.83), t(1.28), t(0.53))
        for yy, s in ((0.56, -1), (1.38, 1)):
            M._wheel(b, 4.65, yy, 0.44, (0.0, s, 0.0), r=0.4)  # the rim (3.5 cm) above the ground
            b.prop("wheel %d" % int(yy * 10), t(4.2), t(yy - 0.06 if s < 0 else 1.38), t(0.03), t(5.1),
                   t(0.62 if s < 0 else yy + 0.06), t(0.88))  # on its axle under the cart's bed
        if b.detail:
            for k in range(3):  # sacks of the harvest on it
                D.sack(b, 4.3 + k * 0.38, 0.98, scale=0.55, rng=rng, z=0.53, name="cart sack %d" % k)
        for x in (3.8, 5.75):
            b.prop("pillar %d" % int(x * 10), t(x - 0.15), t(1.72), t(0.0), t(x + 0.15), t(2.0), t(1.85))
            b.cbox(t(x - 0.15), t(1.72), t(0.0), t(0.3), t(0.28), t(1.85), t(0.02), "stone", stage=0.4, tint=0.55)
        b.cbox(t(3.65), t(1.74), t(1.85), t(2.25), t(0.24), t(0.15), t(0.015), "stone", stage=0.45, tint=0.5)
        b.prop("lintel", t(3.65), t(1.72), t(1.85), t(5.9), t(2.0), t(2.02))  # on the pillars, its meander
        if b.detail:
            D.meander(b, 3.75, 1.985, 2.05, 1.9, along_x=True, outward=1, unit=0.05, part="ochre", stage=0.5)
        _farm_wall(b, rng)


def _farm_wall(b, rng):
    """The wealthy farmer's wall (owner, 2026-11-29: "a brick one suits wealth better"): a low wall of fired brick
    round the fields on the west, south and east, 0.6 m high, 14 cm thick, a stone coping on it; the fields open to
    the yard through the gate. The west and east runs reach the south corners, the south run between them."""
    h, th = 0.6, 0.14
    y0, y1 = _FA.FIELD[1], 5.99
    walls = [D.Wall(0.02, y0, y1 - y0, "y", 0.0, h, thick=th),  # west, its thickness inward (+x)
             D.Wall(5.98, y0, y1 - y0, "y", 0.0, h, thick=th, outward=-1),  # east
             D.Wall(0.02 + th, y1, 5.96 - 2 * th, "x", 0.0, h, thick=th, outward=-1)]  # south, between them
    for k, w in enumerate(walls):
        D.brick_wall(b, w, rng, part="brick", stage=(0.2, 0.4), block=(0.28, 0.065), group="farm wall")
        a, c = w.frame(-0.02, -0.02, h), w.frame(w.length + 0.02, th + 0.02, h)
        b.cbox(t(min(a[0], c[0])), t(min(a[1], c[1])), t(h), t(abs(c[0] - a[0])), t(abs(c[1] - a[1])), t(0.06),
               t(0.012), "stone", stage=0.42, tint=rng.uniform(0.4, 0.6))  # the coping
    # R-022 (owner 2026-12-06: no wall ends bare): the west run's north end is free (the east run's meets the gate
    # pillar), a stone pier as the gate's pillars with a pot of herbs, 0.26 m over the wall's coping; the wall's end
    # in the pier, the pier 16 cm proud of its inner face, its outer face kept on the plot (the plinth at x 0).
    D.wall_end(b, 0.04, y0 - 0.02, 0.28, 0.36, 0.0, h + 0.06 + 0.26, finial="pot", name="farm wall end", part="stone",
               stage=0.42, tint=0.55, cap="stone")


for _ftype, _crop in FARM_CROPS.items():
    for _story, _note in FARM_STORIES.items():
        MODELS[_ftype + "_" + _story] = ((lambda b, rng, crop=_crop, story=_story: farm(b, rng, crop, story)), _ftype,
                                         "gospodarstwo (%s); historia: %s" % (_crop, _note))


@model("common_agora", "common_agora", "agora zwykła: plac z płyt wapienia z barwnym wzorem na 3 stoiska, droga wzdłuż boku")
def common_agora(b, rng):
    _M.agora(b, rng, grand=False)


@model("grand_agora", "grand_agora", "wielka agora: plac z płyt wapienia z barwnym wzorem na 6 stoisk, droga przez środek")
def grand_agora(b, rng):
    _M.agora(b, rng, grand=True)


for _stype, _good in _M.STALLS.items():
    for _story, _note in _M.STORIES.items():
        MODELS[_stype + "_" + _story] = ((lambda b, rng, st=_stype, story=_story: _M.stall(b, rng, st, story)), _stype,
                                         "stoisko (%s); historia: %s" % (_good, _note))
import bo_roadblock as _R


@model("roadblock", "roadblock", "blokada drogi: belka w poprzek drogi między dwoma kamiennymi słupkami")
def roadblock(b, rng, story=None):
    _R.build(b, rng, story)


for _story, (_note, _fn) in _R.STORIES.items():
    MODELS["roadblock_" + _story] = ((lambda b, rng, story=_story: roadblock(b, rng, story)), "roadblock",
                                     MODELS["roadblock"][2] + "; historia: " + _note)
import bo_works as _W


@model("maintenance_office", "maintenance_office", "biuro utrzymania: kantor z niebieskoszarego kamienia pod dachówką łupkową, ściernica z kołem w pętli pracy, wolna ścieżka do drzwi")
def maintenance_office(b, rng, story=None):
    _W.build(b, rng, story or "fire", _room)


for _story, _note in _W.STORIES.items():
    MODELS["maintenance_office_" + _story] = ((lambda b, rng, story=_story: maintenance_office(b, rng, story)),
                                              "maintenance_office", MODELS["maintenance_office"][2] + "; historia: " + _note)
import bo_watch as _WP


@model("watchpost", "watchpost", "strażnica: wieża z niebieskoszarego kamienia z galerią pod dachówką łupkową, proporzec na maszcie w pętli pracy, ława przy drzwiach")
def watchpost(b, rng, story=None):
    _WP.build(b, rng, story or "arms", _room)


for _story, _note in _WP.STORIES.items():
    MODELS["watchpost_" + _story] = ((lambda b, rng, story=_story: watchpost(b, rng, story)),
                                     "watchpost", MODELS["watchpost"][2] + "; historia: " + _note)
import bo_infirmary as _IN


@model("infirmary", "infirmary", "lecznica: niska hala chorych z portykiem doryckim pod dachówką łupkową, dziedziniec w murku z bramą, kocioł z mieszadłem w pętli pracy, źródło z wylotem z brązu, laska z wężem")
def infirmary(b, rng, story=None):
    _IN.build(b, rng, story or "herbs", _room)


for _story, _note in _IN.STORIES.items():
    MODELS["infirmary_" + _story] = ((lambda b, rng, story=_story: infirmary(b, rng, story)),
                                     "infirmary", MODELS["infirmary"][2] + "; historia: " + _note)
import bo_hunt as _HU


@model("boar_hunters_lodge", "boar_hunters_lodge", "chata myśliwych: chata z desek na kamiennym cokole pod strzechą, rzeźnia z dzikiem na szubienicy, tasak w pętli pracy, czaszka dzika")
def boar_hunters_lodge(b, rng, story=None):
    _HU.build(b, rng, story or "trophies", _room)


for _story, _note in _HU.STORIES.items():
    MODELS["boar_hunters_lodge_" + _story] = ((lambda b, rng, story=_story: boar_hunters_lodge(b, rng, story)),
                                              "boar_hunters_lodge", MODELS["boar_hunters_lodge"][2] + "; historia: " + _note)
@model("hunting_lodge", "hunting_lodge", "chata łowiecka (dodatek): jak chata myśliwych, z łanią na szubienicy, głową jelenia z porożem i wózkiem z dziczyzną i wieprzowiną")
def hunting_lodge(b, rng, story=None):
    _HU.build(b, rng, story or "trophies", _room, prey="deer")


for _story, _note in _HU.DEER_STORIES.items():
    MODELS["hunting_lodge_" + _story] = ((lambda b, rng, story=_story: hunting_lodge(b, rng, story)),
                                         "hunting_lodge", MODELS["hunting_lodge"][2] + "; historia: " + _note)
import bo_wharf as _WH


@model("trireme_wharf", "trireme_wharf", "stocznia trier: nabrzeże z kamienia, brukowana pochylnia schodząca do wody, triera na klockach w etapach (stępka, wręgi, poszycie, gotowa smołowana z taranem, oczami, wysięgnikiem wioseł i rufą), brama z bloczkiem podnosząca deskę w pętli pracy, sterty desek i zbroje według zapasu, stojak wioseł, szopa cieśli")
def trireme_wharf(b, rng, story=None):
    _WH.build(b, rng, story or "anchors", _room)


for _story, _note in _WH.STORIES.items():
    MODELS["trireme_wharf_" + _story] = ((lambda b, rng, story=_story: trireme_wharf(b, rng, story)),
                                         "trireme_wharf", MODELS["trireme_wharf"][2] + "; historia: " + _note)


@model("frigate_wharf", "frigate_wharf", "stocznia fregat (Atlantyda): pochylnia i nabrzeże jak w stoczni trier, fregata w etapach (stępka, wręgi, poszycie, gotowa w perłowej bieli i błękicie z orichalkiem, spiralą rufy i syfonem ognia Atlantydy, gdy jest orichalk), szopa z bielonej cegły z błękitnym cokołem i muszlą z orichalku, sztaby orichalku na palecie")
def frigate_wharf(b, rng, story=None):
    _WH.build(b, rng, story or "beacon", _room, kind="frigate")


for _story, _note in _WH.FRIGATE_STORIES.items():
    MODELS["frigate_wharf_" + _story] = ((lambda b, rng, story=_story: frigate_wharf(b, rng, story)),
                                         "frigate_wharf", MODELS["frigate_wharf"][2] + "; historia: " + _note)
import bo_fishery as _FI


@model("fishery", "fishery", "łowisko: chata rybaków pod strzechą, nabrzeże z kamienia, pomost nad wodą, łódź na pochylni lub przy pomoście, kosze ryb, sieć suszona w pętli pracy")
def fishery(b, rng, story=None):
    _FI.build(b, rng, story or "smoke", _room)


@model("urchin_quay", "urchin_quay", "nabrzeże jeżowców: chata pod strzechą, nabrzeże ze schodami do wody, kosze jeżowców według zapasu, stół do oczyszczania, kosz płukany w morzu w pętli pracy")
def urchin_quay(b, rng, story=None):
    _FI.build_urchin(b, rng, story or "shells", _room)


for _story, _note in _FI.URCHIN_STORIES.items():
    MODELS["urchin_quay_" + _story] = ((lambda b, rng, story=_story: urchin_quay(b, rng, story)),
                                       "urchin_quay", MODELS["urchin_quay"][2] + "; historia: " + _note)


@model("trireme", "trireme_wharf", "triera na wodzie (spacerujący `trireme`): gotowa triera z postawionymi żaglami, wiosła w wodzie, wiosłowanie w pętli")
def trireme(b, rng):
    _WH.trireme_at_sea(b, rng)


@model("frigate", "frigate_wharf", "fregata na wodzie (spacerujący `frigate`): gotowa fregata z postawionymi żaglami w błękitne pasy, syfon ognia Atlantydy (przegroda 4), wiosła w wodzie, wiosłowanie w pętli")
def frigate(b, rng):
    _WH.trireme_at_sea(b, rng, kind="frigate")


@model("trade_ship", "pier", "statek handlowy na wodzie (spacerujący `trade_ship`): krągły kadłub smołowany pod linią wody, czerwona listwa, oczy na dziobie, rufa zawinięta do przodu, dwa wiosła sterowe, ładownia z amforami wina i oliwy oraz skrzyniami, maszt z szerokim żaglem wypełnianym wiatrem w pętli")
def trade_ship(b, rng):
    _PI.trade_ship(b, rng)


import bo_people as _PE


import bo_people_gen as _PG  # noqa: E402
import bo_person as _PS  # noqa: E402


def _write_people(provenance):
    """game/models/people.json: per walker role its people built (model, tiles a cycle, the cycle in seconds,
    the walk's frames in the loop, where the idle part starts, its length in seconds and its frames, the work part
    the same way when the role works at a target, the card), read by boot.gd (a walker takes one by its id) and the people viewer."""
    people = {}
    for card in _PG.cards():
        walk = provenance.get(card["model"] + ".glb", {}).get("walk")
        if walk:
            people.setdefault(card["role"], []).append(dict(
                model=card["model"], stride=walk["stride"], cycle=walk["cycle"], frames=walk.get("frames", 0),
                idle_at=walk.get("idle_at", 0.0), idle=walk.get("idle", 0.0),
                idle_frames=walk.get("idle_frames", 0), **({k: walk[k] for k in ("work_at", "work", "work_frames")}
                                                           if "work_frames" in walk else {}), card=card))
    (A.REPO / "game" / "models" / "people.json").write_text(json.dumps(people, ensure_ascii=False, indent=1) + "\n")


def _person_model(card):
    def fn(b, rng):
        _PS.build(b, card)
    return fn


# The people (STYL-POSTACI ch. 4 and 12): bo_people_gen.VARIANTS persons a walker role, each from its card.
for _card in _PG.cards():
    model(_card["model"], "walker", _PS.note(_card))(_person_model(_card))


@model("fishery_boat", "fishery", "łódź rybacka na połowie (spacerujący rybak): kadłub, maszt z reją, żagiel rozwijany pasami i wypełniany wiatrem w pętli")
def fishery_boat(b, rng):
    _FI.fishing_boat(b, rng)


for _story, _note in _FI.STORIES.items():
    MODELS["fishery_" + _story] = ((lambda b, rng, story=_story: fishery(b, rng, story)),
                                   "fishery", MODELS["fishery"][2] + "; historia: " + _note)
import bo_orchard as _OR


@model("orange_tenders_lodge", "orange_tenders_lodge", "chata sadowników pomarańczy: dom z cegły suszonej pod strzechą, skrzynie pomarańczy według zapasu, bezmian z koszem pomarańczy w pętli pracy, drabina")
def orange_tenders_lodge(b, rng, story=None):
    _OR.build(b, rng, story or "hera", _room)


for _story, _note in _OR.STORIES.items():
    MODELS["orange_tenders_lodge_" + _story] = ((lambda b, rng, story=_story: orange_tenders_lodge(b, rng, story)),
                                                "orange_tenders_lodge", MODELS["orange_tenders_lodge"][2] + "; historia: " + _note)


@model("orange_tree", "orange_tree", "drzewo pomarańczowe: krótki pień, gęsta okrągła korona, owoce według dojrzałości (6 faz: bez owoców, kwiat, zielone, zielone i pomarańczowe, pomarańczowe, dojrzałe z opadłymi)")
def orange_tree(b, rng):
    _OR.orange_tree(b, rng)


import bo_growers as _GR


@model("growers_lodge", "growers_lodge", "chata ogrodników: dom z cegły suszonej pod strzechą, kosze oliwek i winogron według zapasu, sito z oliwkami na trójnogu w pętli pracy, drabina")
def growers_lodge(b, rng, story=None):
    _GR.build(b, rng, story or "athena", _room)


for _story, _note in _GR.STORIES.items():
    MODELS["growers_lodge_" + _story] = ((lambda b, rng, story=_story: growers_lodge(b, rng, story)),
                                         "growers_lodge", MODELS["growers_lodge"][2] + "; historia: " + _note)


@model("olive_tree", "olive_tree", "drzewo oliwne: skręcony pień, otwarta szarozielona korona, oliwki według dojrzałości (6 faz: bez owoców, kwiat, małe zielone, zielone, zielone i czarne, czarne z opadłymi)")
def olive_tree(b, rng):
    _GR.olive_tree(b, rng)


@model("grapevine", "grapevine", "winorośl: kratownica z dwóch słupków i dwóch sznurów, sękaty pień, ramiona wzdłuż sznura, kiście według dojrzałości (6 faz: bez kiści, kwiat, małe zielone, zielone, zielone i fioletowe, fioletowe)")
def grapevine(b, rng):
    _GR.grapevine(b, rng)


import bo_press as _PR


@model("olive_press", "olive_press", "tłocznia oliwy: warsztat pod brązową dachówką, prasa belkowa pod przybudówką, kruszarka z dwoma kamieniami w pętli pracy, kosze oliwek i amfory oliwy według zapasu")
def olive_press(b, rng, story=None):
    _PR.build(b, rng, story or "vats", _room)


for _story, _note in _PR.STORIES.items():
    MODELS["olive_press_" + _story] = ((lambda b, rng, story=_story: olive_press(b, rng, story)),
                                       "olive_press", MODELS["olive_press"][2] + "; historia: " + _note)


import bo_winery as _WI


@model("winery", "winery", "winiarnia: warsztat pod brązową dachówką, kamienna kadź do deptania winogron z drążkiem i linami pod przybudówką, moszcz spływający do kadzi w ziemi, otwarty dzban fermentującego moszczu z mieszadłem w pętli pracy, kosze winogron i amfory wina według zapasu")
def winery(b, rng, story=None):
    _WI.build(b, rng, story or "dolia", _room)


for _story, _note in _WI.STORIES.items():
    MODELS["winery_" + _story] = ((lambda b, rng, story=_story: winery(b, rng, story)),
                                  "winery", MODELS["winery"][2] + "; historia: " + _note)


import bo_carding as _CA


@model("carding_shed", "carding_shed", "zgrzeblarnia: magazyn wełny z cegły suszonej pod strzechą, zagroda z plecionek z owcą strzyżoną nożycami w pętli pracy, ława z grzebieniami gręplarskimi, bele runa według zapasu")
def carding_shed(b, rng, story=None):
    _CA.build(b, rng, story or "dyes", _room)


for _story, _note in _CA.STORIES.items():
    MODELS["carding_shed_" + _story] = ((lambda b, rng, story=_story: carding_shed(b, rng, story)),
                                        "carding_shed", MODELS["carding_shed"][2] + "; historia: " + _note)


@model("sheep", "sheep", "owca na łące: runo w trzech stanach (ostrzyżona, podrośnięta, pełna), skubie trawę w pętli")
def sheep(b, rng):
    _CA.sheep_model(b, rng)


import bo_dairy as _DA


@model("dairy", "dairy", "mleczarnia: chłodna izba serowni z kamienia polnego pod strzechą, zagroda z plecionek z kozą dojoną do skopka (koza skubie siano w pętli pracy), kocioł mleka nad ogniem z mieszadłem w pętli, stół z serem ociekającym w koszykach, pary krążków sera na regale według zapasu")
def dairy(b, rng, story=None):
    _DA.build(b, rng, story or "whey", _room)


for _story, _note in _DA.STORIES.items():
    MODELS["dairy_" + _story] = ((lambda b, rng, story=_story: dairy(b, rng, story)),
                                 "dairy", MODELS["dairy"][2] + "; historia: " + _note)


@model("goat", "goat", "koza na łące: krótka sierść, rogi odgięte do tyłu, bródka, wymię w dwóch stanach (wydojona, pełna), skubie trawę w pętli")
def goat(b, rng):
    _DA.goat_model(b, rng)


import bo_corral as _CO


@model("corral", "corral", "zagroda bydła: dom pasterza z tynkowanej cegły pod dachówką, sekcja bydła w murach z bramą, żłób pod daszkiem z trzema miejscami (krowa i siano na każdym według obłożenia zagrody), kamienne koryto z wodą, dziedziniec w niskim murze z belami siana, wiatą z udźcami wołowiny według zapasu i pieńkiem rzeźnika z tasakiem w pętli pracy")
def corral(b, rng, story=None):
    _CO.build(b, rng, story or "hera", _room)


for _story, _note in _CO.STORIES.items():
    MODELS["corral_" + _story] = ((lambda b, rng, story=_story: corral(b, rng, story)),
                                  "corral", MODELS["corral"][2] + "; historia: " + _note)


import bo_masonry as _MA


@model("masonry_shop", "masonry_shop", "kamieniarnia: wiata z brązowej dachówki na murze z kamienia łamanego i dwóch słupach, pod nią blok marmuru na podkładach cięty na płyty (płyt ubywa z każdym miesiącem pracy), piła ramowa pod murem, dzban wody; przed wiatą ława kamieniarska z płytą, młotek uderza w dłuto w pętli pracy, odpryski marmuru; ociosane bloki marmuru na płozach według zapasu")
def masonry_shop(b, rng, story=None):
    _MA.build(b, rng, story or "capital")


for _story, _note in _MA.STORIES.items():
    MODELS["masonry_shop_" + _story] = ((lambda b, rng, story=_story: masonry_shop(b, rng, story)),
                                        "masonry_shop", MODELS["masonry_shop"][2] + "; historia: " + _note)


import bo_timber as _TM


@model("timber_mill", "timber_mill", "tartak: chata z tynkowanej cegły pod brązową dachówką, kłody od drwali na legarach (dwie na kurs, do trzech kursów), kłoda na wysokich kozłach rozpiłowywana na deski piłą ramową w pętli pracy, wióry i trociny pod nią; tarcica na wóz w stosach na krzyż według zapasu, drewno opałowe i pieniek z siekierą")
def timber_mill(b, rng, story=None):
    _TM.build(b, rng, story or "wheel", _room)


for _story, _note in _TM.STORIES.items():
    MODELS["timber_mill_" + _story] = ((lambda b, rng, story=_story: timber_mill(b, rng, story)),
                                       "timber_mill", MODELS["timber_mill"][2] + "; historia: " + _note)


import bo_foundry as _FO


@model("foundry", "foundry", "odlewnia: kuźnia z kamienia łamanego pod brązową dachówką, kosze rudy miedzi od górników (jeden na kurs, do trzech), gliniany piec szybowy z żarem w gardzieli, dwa miechy ze skóry koziej dmuchające na zmianę w pętli pracy; sztaby brązu w kształcie skóry wołu na wóz według zapasu, kopiec węgla drzewnego i kosz węgla")
def foundry(b, rng, story=None):
    _FO.build(b, rng, story or "tripod", _room)


for _story, _note in _FO.STORIES.items():
    MODELS["foundry_" + _story] = ((lambda b, rng, story=_story: foundry(b, rng, story)),
                                   "foundry", MODELS["foundry"][2] + "; historia: " + _note)


import bo_mint as _MI


@model("mint", "mint", "mennica: mały dom z niebieskoszarego kamienia pod brązową dachówką z portykiem czterech kolumn od strony kamery; pod portykiem kowadło z matrycą i stemplem, młot bije w pętli pracy, kociołek srebra na żarze, stół z krążkami i monetami, gdy mennica ma srebro na bicie; przed portykiem kosze rudy srebra według zapasu")
def mint(b, rng, story=None):
    _MI.build(b, rng, story or "owl", _room)


for _story, _note in _MI.STORIES.items():
    MODELS["mint_" + _story] = ((lambda b, rng, story=_story: mint(b, rng, story)),
                                "mint", MODELS["mint"][2] + "; historia: " + _note)


import bo_tax as _TX


@model("tax_office", "tax_office", "urząd podatkowy: mały dom z niebieskoszarych ciosów pod dachówką łupkową, frontem jak świątynka: przedsionek między przedłużonymi ścianami, dwie jońskie kolumny, belka z meandrem, brązowa moneta we frontonie, złocone akroteria; pod przedsionkiem stół z tabliczkami woskowymi; na podwórzu waga belkowa ważąca monety w pętli pracy i otwarta skrzynia z monetami")
def tax_office(b, rng, story=None):
    _TX.build(b, rng, story or "abacus", _room)


for _story, _note in _TX.STORIES.items():
    MODELS["tax_office_" + _story] = ((lambda b, rng, story=_story: tax_office(b, rng, story)),
                                      "tax_office", MODELS["tax_office"][2] + "; historia: " + _note)
import bo_pier as _PI


@model("pier", "pier", "molo handlowe: kamienne nabrzeże, molo z ciosów wysunięte w morze z czterema kamiennymi pachołkami i żurawiem obrotowym przenoszącym skrzynię ze statku na molo w pętli pracy, długi skład z tynkowanej cegły pod dachówką z patyny z meandrem i palmetami, osiem otwartych przegród z każdym towarem i żywnością widocznymi z góry według zapasu")
def pier(b, rng, story=None):
    _PI.build(b, rng, story or "hermes", _room)


for _story, _note in _PI.STORIES.items():
    MODELS["pier_" + _story] = ((lambda b, rng, story=_story: pier(b, rng, story)),
                                "pier", MODELS["pier"][2] + "; historia: " + _note)
import bo_trading as _TP


@model("trading_post", "trading_post", "faktoria lądowa: brukowany plac, długi skład z tynkowanej cegły pod dachówką z patyny z meandrem i palmetami, wózek ze skrzynią i wielki bezmian na ramie ważący ją w pętli pracy (przesuwnik wysuwa się po ramieniu, belka przechyla się i unosi skrzynię), osiem otwartych przegród z każdym towarem i żywnością widocznymi z góry według zapasu")
def trading_post(b, rng, story=None):
    _TP.build(b, rng, story or "horse", _room)


for _story, _note in _TP.STORIES.items():
    MODELS["trading_post_" + _story] = ((lambda b, rng, story=_story: trading_post(b, rng, story)),
                                        "trading_post", MODELS["trading_post"][2] + "; historia: " + _note)
import bo_library as _LB


@model("bibliotheke", "bibliotheke", "biblioteka (Atlantyda): sala z marmurowych ciosów pod turkusową dachówką, szczytem do drogi, z muszlą z orichalku w szczycie; portyk z dwiema kolumnami atlantydzkimi między antami pod belką z malowanymi falami, drzwi w ramie z orichalku; przed portykiem pochyły pulpit z rozwiniętym zwojem, którego dwa drążki obracają się i przewijają go w pętli pracy; ława czytelników i stela katalogu z imionami autorów, donice z kwiatami, bluszcz")
def bibliotheke(b, rng, story=None):
    _LB.build(b, rng, story or "scribe", _room)


for _story, _note in _LB.STORIES.items():
    MODELS["bibliotheke_" + _story] = ((lambda b, rng, story=_story: bibliotheke(b, rng, story)),
                                       "bibliotheke", MODELS["bibliotheke"][2] + "; historia: " + _note)
import bo_university as _UN


@model("university", "university", "uniwersytet (Atlantyda): sala uczonych z marmurowych ciosów pod turkusową dachówką wzdłuż północnej strony, muszla z orichalku we wschodnim szczycie; po bokach dziedzińca kryte krużganki z kolumnami atlantydzkimi pod dachami jednospadowymi, fale na belce; na dziedzińcu model nieba, w którym Księżyc, Wenus, Słońce i Mars krążą wokół Ziemi w pętli pracy, i okrągły basen z muszlą; cyprys, laury w donicach, bluszcz")
def university(b, rng, story=None):
    _UN.build(b, rng, story or "dioptra", _room)


for _story, _note in _UN.STORIES.items():
    MODELS["university_" + _story] = ((lambda b, rng, story=_story: university(b, rng, story)),
                                      "university", MODELS["university"][2] + "; historia: " + _note)


import bo_laboratory as _LA


@model("laboratory", "laboratory", "laboratorium (Atlantyda): sala wynalazców z marmurowych ciosów pod turkusową dachówką wzdłuż północnej strony, muszla z orichalku we wschodnim szczycie; na zachód od dziedzińca otwarta pracownia na sześciu kolumnach atlantydzkich z ławą kół zębatych i przyrządów oraz kulą Herona wirującą nad ogniem; na wschodzie kamienne koryto z wodą, w nim koło wodne, którego wał obraca wielkie koło zębate i zębnik (pętla pracy); dziedziniec z marmuru i turkusowego kamienia, cyprys, laury, bluszcz")
def laboratory(b, rng, story=None):
    _LA.build(b, rng, story or "screw", _room)


for _story, _note in _LA.STORIES.items():
    MODELS["laboratory_" + _story] = ((lambda b, rng, story=_story: laboratory(b, rng, story)),
                                      "laboratory", MODELS["laboratory"][2] + "; historia: " + _note)

import bo_inventors as _IW


@model("inventors_workshop", "inventors_workshop", "warsztat wynalazców (Atlantyda): sala z marmurowych ciosów pod turkusową dachówką i wieża z płaskim tarasem w północno-wschodnim narożniku; na tarasie koło wiatrowe Herona z żaglami z białego i błękitnego lnu, zwrócone do kamery; jego wał biegnie w dół wieży, wał poprzeczny do kołyski, na której machają lniane skrzydła Dedala; dwa brązowe koła zębate na froncie sali; brązowy gołąb Archytasa lata po drucie od wieży do masztu (wszystko w pętli pracy); otwarta szopa z ławą uczniów, dziedziniec z marmuru i turkusowego kamienia, cyprys, laur, bluszcz")
def inventors_workshop(b, rng, story=None):
    _IW.build(b, rng, story or "pump", _room)


for _story, _note in _IW.STORIES.items():
    MODELS["inventors_workshop_" + _story] = ((lambda b, rng, story=_story: inventors_workshop(b, rng, story)),
                                              "inventors_workshop", MODELS["inventors_workshop"][2] + "; historia: " + _note)

import bo_museum as _MU


@model("museum", "museum", "muzeum (Atlantyda): na podstawie z trzech stopni perystyl 7 × 5 masywnych kolumn jońskich z marmuru z niebieską malowaną opaską wokół celli z marmurowych ciosów z drzwiami z orichalku pod wieńcem; belkowanie wokół: architraw z trzech pasów, fryz z pierścieniami Atlantydy i turkusowymi listwami, niebieski pas z białym meandrem, kostki i gzyms; dach dwuspadowy z turkusowej dachówki z antefiksami, fronton malowany na niebiesko z pierścieniami Atlantydy, marmurowe akroteria; szerokie marmurowe schody z policzkami; przed nimi wielka tarcza z morza z kołami zębatymi i wskazówkami Słońca i Księżyca (pętla pracy) i basen z dwiema muszlami; cyprysy, laury i kwiaty w donicach")
def museum(b, rng, story=None):
    _MU.build(b, rng, story or "ketos", _room)


for _story, _note in _MU.STORIES.items():
    MODELS["museum_" + _story] = ((lambda b, rng, story=_story: museum(b, rng, story)),
                                  "museum", MODELS["museum"][2] + "; historia: " + _note)

import bo_sanctuary as _SA


@model("sanctuary_dionysus", "sanctuary_dionysus", "gaj Dionizosa (sanktuarium 10 × 6): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką; z tyłu na trzech marmurowych stopniach świątynia: marmurowa cella pod złotą dachówką, szczytem na południe, portyk z czterema kolumnami jońskimi, belka z meandrem, złote grono w tympanonie, akroteria; po bokach pergole na dębowych słupach z winoroślą i gronami; przed stopniami długi ołtarz z kantarosem i gronami, po bokach stopni brązowe menady na cokołach; przy wejściu kolosalny brązowy Dionizos z tyrsem i kantarosem; brązowy krater wina i amfory, laury w donicach, bluszcz")
def sanctuary_dionysus(b, rng):
    _SA.BUILD["sanctuary_dionysus"](b, rng, _room)


@model("sanctuary_hermes", "sanctuary_hermes", "schronienie Hermesa (sanktuarium 12 × 6): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką; pośrodku z tyłu na trzech marmurowych stopniach świątynia pod złotą dachówką, portyk z czterema kolumnami jońskimi, złoty kaduceusz w tympanonie; po bokach portyki dla podróżnych z marmurowych ciosów, otwarte na południe na trzech kolumnach doryckich, z ławą, tobołkiem, amforą i laską; przed stopniami ołtarz z czarą do libacji i kadzielnicą, po bokach stopni dwie marmurowe hermy; przy wejściu brązowy Hermes w locie na wysokim cokole; kopiec kamieni podróżnych, laury w donicach")
def sanctuary_hermes(b, rng):
    _SA.BUILD["sanctuary_hermes"](b, rng, _room)


@model("sanctuary_aphrodite", "sanctuary_aphrodite", "sanktuarium Afrodyty (14 × 6): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką; pośrodku z tyłu na trzech marmurowych stopniach świątynia pod złotą dachówką, portyk z czterema kolumnami jońskimi, złota muszla w tympanonie; od zachodu ogród różany w czterech podniesionych grządkach z mirtem i marmurowa czasza z gołębiami na skrzyżowaniu ścieżek; od wschodu okrągły basen z wodą i wielką marmurową muszlą przegrzebka, gołębie na brzegu; przed stopniami ołtarz z czarą płatków róż i kadzielnicą; sześć marmurowych Charyt na cokołach; przy wejściu brązowa Afrodyta ze złotym jabłkiem na wysokim cokole; marmurowa ława pod mirtami z gołębiami, mirty w donicach")
def sanctuary_aphrodite(b, rng):
    _SA.BUILD["sanctuary_aphrodite"](b, rng, _room)


@model("sanctuary_ares", "sanctuary_ares", "sanktuarium Aresa (13 × 8): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką; pośrodku na trzech marmurowych stopniach świątynia pod złotą dachówką, portyk z czterema kolumnami jońskimi, złota tarcza na skrzyżowanych włóczniach w tympanonie; od zachodu marmurowy mur z sześcioma brązowymi tarczami wotywnymi i przed nim tropajon ze zbroją, hełmem, tarczą i włóczniami; od wschodu na długim cokole brązowy zaprzęg boga: dwa konie przed rydwanem; przed stopniami ołtarz z hełmem z czerwonym grzebieniem i czarą do libacji; po bokach stopni dwaj brązowi hoplici z włócznią i tarczą; przy wejściu brązowy Ares w hełmie z włócznią i tarczą na wysokim cokole; laury w donicach, cyprysy w przednich narożnikach")
def sanctuary_ares(b, rng):
    _SA.BUILD["sanctuary_ares"](b, rng, _room)


@model("sanctuary_hephaestus", "sanctuary_hephaestus", "sanktuarium Hefajstosa (13 × 8): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką; pośrodku na trzech marmurowych stopniach świątynia pod złotą dachówką, portyk z czterema kolumnami jońskimi, złoty młot i kleszcze w tympanonie; od zachodu kuźnia boga w portyku z marmurowych ciosów na trzech kolumnach doryckich: palenisko z żarem i płomieniami, miech ze skóry, kowadło na dębowym pniu z młotem i kleszczami, stos brązowych sztab; od wschodu trzy złocone trójnogi na długim cokole; przed stopniami ołtarz z ogniem i sztabą brązu; sześć złotych służebnic na cokołach; przy wejściu brązowy Hefajstos w czapce kowala z uniesionym młotem i kleszczami na wysokim cokole; laury w donicach, cyprysy w przednich narożnikach")
def sanctuary_hephaestus(b, rng):
    _SA.BUILD["sanctuary_hephaestus"](b, rng, _room)


@model("sanctuary_artemis", "sanctuary_artemis", "sanktuarium Artemidy (16 × 10): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką; pośrodku na trzech marmurowych stopniach świątynia pod złotą dachówką, portyk z czterema kolumnami jońskimi, złoty sierp księżyca w tympanonie; od zachodu święty gaj cyprysów i mirtów w grządce z marmurowym obrzeżem; od wschodu marmurowy mur z trofeami łowów, głowami jeleni i dzików na deskach, cyprysy za nim; ołtarz między dwiema płonącymi pochodniami z brązu; sześć marmurowych łowczyń z brązowymi łukami i kołczanami na cokołach; przy wejściu brązowa Artemida z łukiem, kołczanem i złotym sierpem na czole na wysokim cokole; laury w donicach, cyprysy w przednich narożnikach")
def sanctuary_artemis(b, rng):
    _SA.BUILD["sanctuary_artemis"](b, rng, _room)


@model("sanctuary_apollo", "sanctuary_apollo", "sanktuarium Apollina (16 × 10): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką; pośrodku na trzech marmurowych stopniach świątynia pod złotą dachówką, portyk z czterema kolumnami jońskimi, złote słońce w wieńcu laurowym w tympanonie; od zachodu wyrocznia: okrągła marmurowa platforma z omfalosem w rzeźbionej sieci i złotym trójnogiem, wokół pięć drzew laurowych w obrzeżonych grządkach; od wschodu święte źródło: marmurowy mur z brązowym wylotem, z którego woda leje się do okrągłego basenu, cyprysy za murem; przed stopniami ołtarz z czarą do libacji i kadzielnicą; sześć marmurowych Muz na cokołach, co druga z brązową kitarą; przy wejściu brązowy Apollo w długiej szacie z kitarą i złotym wieńcem laurowym na wysokim cokole; laury w donicach, cyprysy w przednich narożnikach")
def sanctuary_apollo(b, rng):
    _SA.BUILD["sanctuary_apollo"](b, rng, _room)


@model("sanctuary_athena", "sanctuary_athena", "sanktuarium Ateny (16 × 12): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką, przednie narożniki wolne na gaj oliwny bogini; pośrodku na trzech marmurowych stopniach świątynia pod złotą dachówką, portyk z czterema kolumnami jońskimi, złota sowa w tympanonie; od zachodu portyk dziewcząt: wysoki podest z marmurowych ciosów, tylna ściana, sześć marmurowych dziewcząt w długich szatach niesie na głowach belki i płaski dach z meandrem; od wschodu święta oliwka w niskim ogrodzeniu z ciosów z bramą od południa; przed stopniami ołtarz z czarą do libacji i kadzielnicą, po bokach dwie brązowe sowy na kolumnach doryckich; przy wejściu brązowa Atena w długiej szacie, w hełmie z grzebieniem, z uniesioną włócznią i tarczą ze złotą głową Gorgony na wysokim cokole; oliwki w donicach, cyprysy w tylnych narożnikach")
def sanctuary_athena(b, rng):
    _SA.BUILD["sanctuary_athena"](b, rng, _room)


@model("sanctuary_atlas", "sanctuary_atlas", "sanktuarium Atlasa (14 × 14): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką; pośrodku na trzech marmurowych stopniach świątynia pod złotą dachówką, portyk z czterema kolumnami jońskimi, złota kula nieba z pasem zodiaku w tympanonie; po bokach z tyłu dwa portyki dla pielgrzymów; przed stopniami ołtarz z misą złotych jabłek i kadzielnicą, po bokach urny z kwiatami; przy wejściu brązowy Atlas na wysokim cokole dźwiga na uniesionych dłoniach niebieską kulę nieba ze złotymi gwiazdami, obręczą równika z orichalku i pasem zodiaku; od zachodu ogród Hesperyd w niskim murze z ciosów, brama między filarami ze złoconymi palmetami, drzewo złotych jabłek z brązowym wężem na pniu i cztery marmurowe Hesperydy na cokołach; od wschodu wotywny stos bloków białego i czarnego marmuru od kamieniarzy z bębnem kolumny i kapitelem; cyprysy i donice")
def sanctuary_atlas(b, rng):
    _SA.BUILD["sanctuary_atlas"](b, rng, _room)


@model("sanctuary_demeter", "sanctuary_demeter", "sanktuarium Demeter (18 × 12): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką; pośrodku na trzech marmurowych stopniach świątynia pod złotą dachówką, portyk z czterema kolumnami jońskimi, złoty snop w tympanonie; po bokach z tyłu dwa portyki; przed stopniami ołtarz z glinianym kernosem z ziarnem w kubeczkach i snopem, po bokach urny z makami; od zachodu święte pole w marmurowym krawężniku z dojrzałą pszenicą w zagonach, makami na skrajach i snopami w narożnikach; od wschodu okrągłe klepisko z płyt w wieńcu kamieni ze stosem ziarna, drewnianą szuflą i dziesięcioma snopami; przy wejściu brązowa Demeter w długiej szacie z płonącą pochodnią w uniesionej ręce i złotymi kłosami w lewej na wysokim cokole; wzdłuż drogi do niej dziesięć marmurowych dziewcząt z koszami pierwocin na głowach; cyprysy")
def sanctuary_demeter(b, rng):
    _SA.BUILD["sanctuary_demeter"](b, rng, _room)


@model("sanctuary_hera", "sanctuary_hera", "sanktuarium Hery (20 × 12): cała działka wyłożona marmurem z rombami z porfiru i różowego kamienia i turkusową obwódką, przednie narożniki wolne na dwa gaje pomarańczy bogini; pośrodku na trzech marmurowych stopniach świątynia pod złotą dachówką, portyk z czterema kolumnami jońskimi, złoty paw w tympanonie; po bokach z tyłu dwa portyki; przed stopniami ołtarz ze złożonym purpurowym peplosem i misą granatów, po bokach urny z białymi liliami; od zachodu na marmurowym podeście dach na czterech kolumnach doryckich nad wielkim krosnem z tkanym purpurowym peplosem, glinianymi ciężarkami, stołkiem i koszem wełny; od wschodu zagroda świętych krów Hery w niskim murze z bramą między filarami ze złotymi palmetami, żłób z sianem, trzy krowy i cielę; przy wejściu brązowa Hera w długiej szacie, w złotej koronie, z berłem zakończonym lotosem i kukułką i złotym granatem w dłoni na wysokim cokole; wzdłuż drogi do niej sześć malowanych marmurowych pawi z rozpostartymi ogonami; cyprysy")
def sanctuary_hera(b, rng):
    _SA.BUILD["sanctuary_hera"](b, rng, _room)


@model("sanctuary_hades", "sanctuary_hades", "sanktuarium Hadesa (21 × 14) na trzech poziomach: przedni dziedziniec wyłożony marmurem z rombami i turkusową obwódką, przednie narożniki wolne na złoża srebra; szerokie marmurowe schody na środkowy taras z niebieskoszarych ciosów na cokole z czarnego marmuru, z marmurowym gzymsem i malowanym meandrem; na nim ołtarz z czarną misą granatów i srebrną misą oboli, dwa portyki, od zachodu łąka asfodeli i narcyzów, od wschodu trzy granatowce Persefony; drugie schody na górny taras ze świątynią większą od pozostałych, pod złotą dachówką, ze złotym bidentem i kluczem w tympanonie; na dziedzińcu brązowy Hades z brodą, z bidentem i złotym kluczem, obok niego siedzący trójgłowy Cerber w złotych obrożach, na szerokim cokole; od zachodu Styks: okrągła sadzawka w czarnym marmurze z łodzią przewoźnika, za nią w ścianie tarasu wylot groty z bladym oparem; od wschodu złoty róg obfitości z pierścieniami z orichalku sypiący srebro i złote monety; cztery pochodnionośne postacie z czarnego marmuru przy schodach, cyprysy")
def sanctuary_hades(b, rng):
    _SA.BUILD["sanctuary_hades"](b, rng, _room)


@model("sanctuary_poseidon", "sanctuary_poseidon", "sanktuarium Posejdona (21 × 14) na trzech poziomach, woda spływa po nich: na górnym tarasie świątynia pod złotą dachówką ze złotym trójzębem i delfinami w tympanonie, przed nią ołtarz z tuńczykiem i konchą; z czoła górnego tarasu nurkujący delfin z brązu tryska do długiego kanału na środkowym tarasie, kanał przelewa się przez krawędź tarasu dziewięcioma strugami do wielkiego okrągłego basenu dziedzińca; w basenie na skale brązowy Posejdon z brodą i złotym trójzębem, wokół niego osiem skaczących delfinów z brązu; podwójne schody na każdy poziom, cztery konie z brązu na cokołach przy dolnych schodach; dwa portyki i dwa gaje pinii na środkowym tarasie")
def sanctuary_poseidon(b, rng):
    _SA.BUILD["sanctuary_poseidon"](b, rng, _room)


@model("sanctuary_zeus", "sanctuary_zeus", "sanktuarium Zeusa (24 × 16), góra boga na czterech poziomach: dziedziniec i trzy tarasy po 1,5 m, jedna oś schodów na szczyt; na szczycie największa świątynia pod złotą dachówką ze złotym piorunem i orłami w tympanonie, przed nią ołtarz z ogniem na kopcu popiołu i złotą fialą, w narożnikach cztery złote orły na kolumnach jońskich; na drugim tarasie cztery skrzydlate Nike na kolumnach, na zachodzie dąb wyroczni otoczony sześcioma złotymi trójnogami, na wschodzie gaj trzech dębów; na pierwszym dwa portyki i rzędy cyprysów; na dziedzińcu Zeus na tronie z kości słoniowej i złota (Nike na dłoni, berło z orłem), po bokach dwa rzędy po siedem posągów Zeusa z brązu z piorunem")
def sanctuary_zeus(b, rng):
    _SA.BUILD["sanctuary_zeus"](b, rng, _room)


@model("sanctuary_poseidon_citadel", "sanctuary_poseidon_citadel", "cytadela Posejdona z dodatku (20 × 20), wyspa w pierścieniach wody i lądu: brukowany plac z fontannami w narożnikach, zewnętrzna fosa w marmurowym krawężniku z brązowym zwieńczeniem, pierścień tarasu na 1,8 m i wyspa na 3,6 m w warstwach białego, czarnego i czerwonego kamienia pod brązem i orichalkiem, wewnętrzna fosa; schody-mosty od południa; na wyspie okrągła świątynia z dwunastoma kolumnami, turkusowym dachem i kopułą z żebrami z orichalku, trójząb na latarni, ołtarz z tuńczykiem i konchą; przed świątynią Posejdon w rydwanie-muszli z orichalku zaprzężonym w cztery skrzydlate konie z brązu; na tarasie dwie Nereidy z delfinami z orichalku i strzyżone drzewka w turkusowych donicach")
def sanctuary_poseidon_citadel(b, rng):
    _SA.BUILD["sanctuary_poseidon_citadel"](b, rng, _room)


import bo_shrine as _SH


@model("shrine_minor", "shrine_minor", "mała kaplica Atlantydy (3 × 3): taras 0,9 m z trzech kamieni (czarny i biały marmur, czerwony kamień) z krawędzią z orichalku i malowanym pasem fal, schody od południa; na nim okrągła otwarta świątynia z sześciu kolumn pod turkusową kopułą z żebrami z orichalku, latarnia z trójzębem; w środku cokół z turkusowego kamienia pod posąg boga (osobny model); muszle z orichalku na narożach tarasu, strzyżone spirale w turkusowych donicach")
def shrine_minor(b, rng):
    _SH.BUILD["shrine_minor"](b, rng)


@model("shrine_standard", "shrine_standard", "kaplica Atlantydy (6 × 6): dwa tarasy po 1,2 m z trzech kamieni z krawędziami z orichalku i pasami fal, schody od południa; na górnym okrągły basen z wodą i wysoki cokół z turkusowego kamienia pod posąg boga (osobny model); muszle z orichalku na narożach tarasów, strzyżone spirale w turkusowych donicach")
def shrine_standard(b, rng):
    _SH.BUILD["shrine_standard"](b, rng)


@model("shrine_major", "shrine_major", "wielka kaplica Atlantydy (8 × 8): dwa tarasy z trzech kamieni z krawędziami z orichalku i pasami fal, schody od południa; na górnym okrągła świątynia jak w cytadeli: trzy okrągłe stopnie, dziesięć kolumn, turkusowy dach pierścieniowy, bęben celli z drzwiami z orichalku, kopuła z żebrami z orichalku, latarnia z trójzębem; na narożach dolnego tarasu cztery cokoły pod posągi boga (osobne modele); muszle z orichalku, strzyżone spirale w donicach")
def shrine_major(b, rng):
    _SH.BUILD["shrine_major"](b, rng)


_SHRINE_GOD_PL = {"zeus": "Zeus na tronie", "poseidon": "Posejdon z trójzębem", "hades": "Hades z dwuzębem i Cerberem",
                  "hera": "Hera z berłem", "demeter": "Demeter ze snopem", "athena": "Atena z włócznią i tarczą",
                  "artemis": "Artemida z łukiem", "apollo": "Apollo z kitarą", "atlas": "Atlas z kulą nieba",
                  "ares": "Ares w zbroi", "hephaestus": "Hefajstos z młotem", "aphrodite": "Afrodyta",
                  "hermes": "Hermes w locie", "dionysus": "Dionizos z tyrsem i kantarosem"}
for _size in ("shrine_minor", "shrine_standard", "shrine_major"):
    for _god in _SH.GODS:
        MODELS[_size + "_statue_" + _god] = ((lambda b, rng, size=_size, god=_god: _SH.statue_model(b, rng, size, god)), _size,
                                              "posąg boga kaplicy (R-024): " + _SHRINE_GOD_PL[_god] + ", kolos jego sanktuarium "
                                              "w skali kaplicy, na jej cokole; rysowany przez grę nad modelem kaplicy")

import bo_sky as _SK


@model("monument_to_the_sky_small", "monument_to_the_sky_small", "mała kolumna nieba Atlantydy (5 × 5): dwa tarasy z trzech kamieni (czarny i biały marmur, czerwony kamień) z krawędziami z orichalku i pasami fal, schody od południa; na górnym cokół z turkusowego kamienia i marmurowa kolumna 4,6 m z dwoma pierścieniami z orichalku, na niej w czaszy z orichalku błękitna kula nieba ze złoconymi gwiazdami; muszle z orichalku na narożach, strzyżone spirale w turkusowych donicach")
def monument_to_the_sky_small(b, rng):
    _SK.BUILD["monument_to_the_sky_small"](b, rng)


@model("monument_to_the_sky_standard", "monument_to_the_sky_standard", "kolumna nieba Atlantydy (6 × 6): dwa tarasy z trzech kamieni z krawędziami z orichalku i pasami fal, schody od południa; na górnym okrągły basen z wodą, w nim cokół z czterema brązowymi delfinami nurkującymi do wody i kolumna 5,6 m z trzema pierścieniami z orichalku, na niej kula nieba w czaszy; muszle z orichalku, strzyżone spirale w donicach")
def monument_to_the_sky_standard(b, rng):
    _SK.BUILD["monument_to_the_sky_standard"](b, rng)


@model("monument_to_the_sky_grand", "monument_to_the_sky_grand", "wielka kolumna nieba Atlantydy (8 × 8): trzy tarasy z trzech kamieni z krawędziami z orichalku i pasami fal, schody od południa; na górnym basen z cokołem i czterema nurkującymi delfinami, kolumna 7,2 m z czterema pierścieniami z orichalku, na niej sfera armilarna z orichalku (południk, równik, zodiak, oś) wokół kuli nieba; na narożach środkowego tarasu cztery małe kolumny z kulami z orichalku w turkusowych pasach; muszle z orichalku, strzyżone spirale w donicach")
def monument_to_the_sky_grand(b, rng):
    _SK.BUILD["monument_to_the_sky_grand"](b, rng)

import bo_pyramid as _PY


@model("pyramid_modest", "pyramid_modest", "mały grobowiec schodkowy Atlantydy (3 × 3): dwa tarasy z trzech kamieni (czarny i biały marmur, czerwony kamień) z krawędziami z orichalku i pasami fal, jedne schody na osi od południa; na szczycie grobowiec z marmurowych ciosów na stopniu, drzwi z orichalku nabijane guzami z muszlą nad nadprożem, fryz fal, schodkowy dach z turkusowego kamienia i wieczny płomień z orichalku na wierzchołku; muszle z orichalku na narożach, strzyżone spirale w turkusowych donicach")
def pyramid_modest(b, rng):
    _PY.BUILD["pyramid_modest"](b, rng)


@model("pyramid_standard", "pyramid_standard", "grobowiec schodkowy Atlantydy (5 × 5): trzy tarasy z trzech kamieni z krawędziami z orichalku i pasami fal, schody na osi od południa; na szczycie grobowiec na dwóch stopniach, drzwi z orichalku, fryz fal, schodkowy turkusowy dach z płomieniem z orichalku; po bokach drzwi dwa brązowe znicze z żarem; muszle z orichalku, strzyżone spirale w donicach")
def pyramid_standard(b, rng):
    _PY.BUILD["pyramid_standard"](b, rng)


@model("pyramid_great", "pyramid_great", "wielki grobowiec schodkowy Atlantydy (7 × 7): cztery tarasy z trzech kamieni z krawędziami z orichalku i pasami fal, schody na osi od południa; na szczycie grobowiec na trzech stopniach z przedsionkiem dwóch kolumn Atlantydy, drzwi z orichalku, fryz fal, schodkowy turkusowy dach z płomieniem z orichalku; znicze z żarem przy przedsionku i przy drugich schodach; muszle z orichalku, strzyżone spirale w donicach")
def pyramid_great(b, rng):
    _PY.BUILD["pyramid_great"](b, rng)


@model("pyramid_majestic", "pyramid_majestic", "królewski grobowiec schodkowy Atlantydy (9 × 9), najwyższy pomnik Atlantydy: pięć tarasów z trzech kamieni z krawędziami z orichalku i pasami fal, schody na osi od południa; na szczycie grobowiec na trzech stopniach z przedsionkiem dwóch kolumn, drzwi z orichalku, fryz fal, schodkowy turkusowy dach z dwunastu warstw i płomień z orichalku; sześć zniczy z żarem wzdłuż drogi na szczyt; muszle z orichalku, strzyżone spirale w donicach")
def pyramid_majestic(b, rng):
    _PY.BUILD["pyramid_majestic"](b, rng)

import bo_olympus as _OL


@model("altar_of_olympus", "altar_of_olympus", "ołtarz olimpijski Atlantydy (8 × 8): trzy niskie i szerokie tarasy z trzech kamieni (czarny i biały marmur, czerwony kamień) z krawędziami z orichalku i pasami fal, szerokie schody od południa; na górnym długi ołtarz na dwóch marmurowych stopniach z wiecznym ogniem na całej długości, wokół dwanaście złoconych posągów bogów olimpijskich na turkusowych cokołach (Zeus z piorunem, Posejdon z trójzębem, Atena i Ares z włóczniami); złocone trójnogi przy górnych schodach, brązowe znicze z żarem przy środkowych; muszle z orichalku na narożach, strzyżone spirale w turkusowych donicach")
def altar_of_olympus(b, rng):
    _OL.BUILD["altar_of_olympus"](b, rng)


@model("temple_of_olympus", "temple_of_olympus", "świątynia olimpijska Atlantydy (8 × 8): dwa wysokie tarasy z trzech kamieni z krawędziami z orichalku i pasami fal, schody od południa; na górnym świątynia otoczona kolumnadą (6 × 8 kolumn Atlantydy) na trzech marmurowych stopniach, cella z marmurowych ciosów z cedrowymi drzwiami nabijanymi orichalkiem, belkowanie z pasem fal, dach z turkusowej dachówki, złocony tympanon z piorunem i orłami z orichalku, złocone palmety; złocone Nike na kolumnach przy górnych schodach, złocone trójnogi przed świątynią; muszle z orichalku, strzyżone spirale w donicach")
def temple_of_olympus(b, rng):
    _OL.BUILD["temple_of_olympus"](b, rng)


@model("pyramid_of_the_pantheon", "pyramid_of_the_pantheon", "grobowiec wszystkich bogów Atlantydy (11 × 9): dwa tarasy z trzech kamieni z krawędziami z orichalku i pasami fal, schody od południa; na górnym szeroki grobowiec z marmurowych ciosów z przedsionkiem dwóch kolumn, drzwiami z orichalku, fryzem fal, schodkowym turkusowym dachem i płomieniem z orichalku; wokół czternastu bogów (kolosy sanktuariów w skali 1,8 m) na turkusowych cokołach: Zeus i Hera przy przedsionku, dwunastu na dolnym tarasie; muszle, bukszpan")
def pyramid_of_the_pantheon(b, rng):
    _OL.BUILD["pyramid_of_the_pantheon"](b, rng)

import bo_wonders as _WO


@model("observatory_kosmika", "observatory_kosmika", "wieża niebios Atlantydy (9 × 9): dwa tarasy z trzech kamieni z krawędziami z orichalku i pasami fal, schody od południa; na górnym ośmioboczna marmurowa wieża na ośmiobocznym stopniu: dolna kondygnacja z czarną stopą, drzwiami z orichalku i pasem fal, gzyms z krawędzią z orichalku, węższa górna kondygnacja z zegarem słonecznym od południa, stożkowy dach z turkusowego kamienia, na szczycie gwiazda niebios z orichalku; złocone trójnogi przy drzwiach; muszle, bukszpan")
def observatory_kosmika(b, rng):
    _WO.BUILD["observatory_kosmika"](b, rng)


@model("museum_atlantika", "museum_atlantika", "sala cudów Atlantydy (8 × 8): dwa tarasy z trzech kamieni, schody od południa; na górnym sala z marmurowych ciosów z portykiem czterech kolumn Atlantydy, drzwiami z orichalku, fryzem fal, płaskim dachem i turkusową kopułą z żebrami z orichalku; przed nią na turkusowych cokołach cuda: wielka muszla z orichalku, globus nieba, dwie wielkie amfory; muszle, bukszpan")
def museum_atlantika(b, rng):
    _WO.BUILD["museum_atlantika"](b, rng)

import bo_heros_hall as _HH


@model("heros_hall", "heros_hall", "dom herosa: cella z niebieskoszarych ciosów pod złotą dachówką, szczytem na południe, portyk z dwiema kolumnami doryckimi między antami, belka z meandrem, złoty wieniec laurowy w tympanonie, akroteria, dwa marmurowe stopnie; dziedziniec z nieregularnych płyt, na osi cokół z posągiem herosa z brązu (historia: heros, który w sali zamieszkał) albo złoty trójnóg, gdy sala czeka na herosa; marmurowy stół ofiarny z kantarosem i fialą, amfora wina; cyprysy, laur, laury w donicach w portyku, bluszcz")
def heros_hall(b, rng, story=None):
    _HH.build(b, rng, story, _room)


for _story, _note in _HH.STORIES.items():
    MODELS["heros_hall_" + _story] = ((lambda b, rng, story=_story: heros_hall(b, rng, story)),
                                      "heros_hall", MODELS["heros_hall"][2] + "; historia: " + _note)

import bo_baths as _BA


@model("baths", "baths", "łaźnie (Atlantyda, ozdoba 4 × 4): działka wyłożona nieregularnymi płytami; z tyłu okrągła sala z niebiesko-szarych ciosów na okrągłym stopniu pod kopułą z turkusowej dachówki z latarnią, okrągłymi okienkami i iglicą z orichalku, drzwi z orichalku pod wieńcem, pas fal i obramienie z orichalku pod kopułą; na zachód od niej piec z cegły z ogniem w palenisku i terakotowym kominem, drwa przed nim; z przodu basen pod gołym niebem z kamienia pod marmurowym obramieniem, na dnie pod wodą trzy pierścienie Atlantydy, woda z muszli z orichalku na marmurowym słupku; cyprysy w donicach w tylnych narożnikach, laur i kwiaty w donicach")
def baths(b, rng, story=None):
    _BA.build(b, rng, story or "labrum", _room)


for _story, _note in _BA.STORIES.items():
    MODELS["baths_" + _story] = ((lambda b, rng, story=_story: baths(b, rng, story)),
                                 "baths", MODELS["baths"][2] + "; historia: " + _note)

import bo_college as _CL


@model("college", "college", "kolegium: sala z niebieskoszarych ciosów pod dachówką łupkową, portyk z czterema kolumnami jońskimi między antami, belka z meandrem; na dziedzińcu kamienna eksedra z marmurowym siedziskiem i taca z piaskiem na kozłach, w której brązowy cyrkiel kreśli okrąg w pętli pracy; cyprys i laury w donicach")
def college(b, rng, story=None):
    _CL.build(b, rng, story or "athena", _room)


for _story, _note in _CL.STORIES.items():
    MODELS["college_" + _story] = ((lambda b, rng, story=_story: college(b, rng, story)),
                                   "college", MODELS["college"][2] + "; historia: " + _note)


import bo_podium as _PD


@model("podium", "podium", "podium: kamienna mównica z trzech stopni (dwa z niebieskoszarego kamienia, górny z marmurowych płyt), z tyłu murek z marmurowym zwieńczeniem, meandrem i napisem ΛΟΓΟΣ, na górze marmurowy pulpit z rozwiniętym zwojem i zegar wodny wypływowy w pętli pracy (dzban opróżnia się przez brązowy wylew do misy, strumień skraca się z opadaniem wody, hydria na czopach napełnia dzban, misa spływa rurą do garnka w ziemi); przed mównicą ława słuchaczy")
def podium(b, rng, story=None):
    _PD.build(b, rng, story or "olive")


for _story, _note in _PD.STORIES.items():
    MODELS["podium_" + _story] = ((lambda b, rng, story=_story: podium(b, rng, story)),
                                  "podium", MODELS["podium"][2] + "; historia: " + _note)


import bo_gymnasium as _GY


@model("gymnasium", "gymnasium", "gimnazjon: okrągła arena z rozluźnionego piasku grabionego w kręgi w kamiennym krawężniku z kilofem; od północy eksedra w półpierścieniu: łukowa ściana z niebieskoszarych ciosów z pilastrami, marmurowa ława, sześć kolumn doryckich pod łukową belką z tryglifami, dach z łupkowej dachówki; drewniana rama z workiem treningowym ze skóry, który w pętli pracy waha się jak wahadło tłumione (okres 2 s); cyprys, laury w donicach, bluszcz")
def gymnasium(b, rng, story=None):
    _GY.build(b, rng, story or "loutron", _room)


for _story, _note in _GY.STORIES.items():
    MODELS["gymnasium_" + _story] = ((lambda b, rng, story=_story: gymnasium(b, rng, story)),
                                     "gymnasium", MODELS["gymnasium"][2] + "; historia: " + _note)
import bo_drama as _DR


@model("drama_school", "drama_school", "szkoła dramatu: sala z niebieskoszarych ciosów pod dachówką łupkową na cokole wysokości sceny, drzwi na scenę, nad nimi maska tragiczna i komiczna, malowane tablice morza i świątyni; przed salą scena z kamienia z podłogą z desek i stopniami; na jej końcach dwa periakty, trójgraniaste graniastosłupy z malowanymi scenami (morze ze statkiem, gaj, miasto ze świątynią), które w pętli pracy obracają się razem o jedną trzecią obrotu trzy razy; ława nauczyciela ze zwojem roli, laury, cyprys, bluszcz")
def drama_school(b, rng, story=None):
    _DR.build(b, rng, story or "dionysus", _room)


for _story, _note in _DR.STORIES.items():
    MODELS["drama_school_" + _story] = ((lambda b, rng, story=_story: drama_school(b, rng, story)),
                                        "drama_school", MODELS["drama_school"][2] + "; historia: " + _note)
import bo_theater as _TH


@model("theater", "theater", "teatr: od północy skene z niebieskoszarych ciosów pod dachówką łupkową na cokole wysokości logejonu, troje drzwi na logejon (środkowe największe), nad nimi maska tragiczna i komiczna, malowane tablice morza i świątyni między drzwiami; przed nią proskenion z piętnastoma kolumienkami doryckimi i malowanymi tablicami, na nim logejon z desek i dwa periakty, trójgraniaste graniastosłupy z malowanymi scenami (morze ze statkiem, gaj, miasto ze świątynią), które w pętli pracy obracają się razem o jedną trzecią obrotu trzy razy; pośrodku okrągła orchestra z piasku w kamiennym krawężniku; od południa widownia w półokręgu w dwóch piętrach rozdzielonych obejściem (diazoma), cztery rzędy na dole z marmurowym rzędem honorowym i trzema przejściami, trzy na górze z czterema, mur tylny i mury boczne; ścieżka z płyt od drogi do parodosu zachodniego, zwój roli na logejonie, dwa cyprysy, laury, bluszcz")
def theater(b, rng, story=None):
    _TH.build(b, rng, story or "dionysus", _room)


for _story, _note in _TH.STORIES.items():
    MODELS["theater_" + _story] = ((lambda b, rng, story=_story: theater(b, rng, story)),
                                   "theater", MODELS["theater"][2] + "; historia: " + _note)
import bo_stadium as _SD


@model("stadium", "stadium", "stadion: bieżnia z piasku wzdłuż działki, na obu końcach marmurowy próg startowy z dwoma rowkami, przy wschodnim hysplex (sześć słupków, pięć belek opadających naraz w pętli pracy), od północy pięć rzędów siedzisk z niebieskoszarego kamienia pod murem z ciosów, pierwszy z marmuru, dwa przejścia ze stopniami, pośrodku marmurowa trybuna sędziów z czterema tronami, wzdłuż bieżni kamienne kanały z wodą i baseny, od południa trawnik z bramą z dwóch marmurowych filarów i nadprożem z napisem ΣΤΑΔΙΟΝ, ścieżka z płyt, cyprysy, laury")
def stadium(b, rng, story=None):
    _SD.build(b, rng, story or "apollo")


for _story, _note in _SD.STORIES.items():
    MODELS["stadium_" + _story] = ((lambda b, rng, story=_story: stadium(b, rng, story)),
                                   "stadium", MODELS["stadium"][2] + "; historia: " + _note)
import bo_hippodrome as _HI

for _piece in _HI.PIECES:  # the hippodrome's stades (STYL-BUDOWLI ch. 66): the game picks one by its neighbours
    MODELS["hippodrome_" + _piece] = ((lambda b, rng, piece=_piece: _HI.build(b, rng, piece)), "hippodrome",
                                      "hipodrom (Atlantyda), kawałek toru 4 × 4: " + _HI.NOTES[_piece])
import bo_walls as _WA

for _piece in _WA.PIECES:  # the city wall (STYL-BUDOWLI ch. 69): the game picks a piece by its neighbours and turns it
    for _story, _note in _WA.STORIES.items():
        MODELS["wall_%s_%s" % (_piece, _story)] = (
            (lambda b, rng, piece=_piece, story=_story: _WA.build_wall(b, rng, piece, story)), "wall",
            "mur, płytka 2 × 2 m: blok z ciosów z szarego wapienia 4 m wysokości, chodnik z płyt, przedpiersie z blankami po stronach bez sąsiada; "
            "kawałek: %s; historia: %s" % (_WA.NOTES[_piece], _note))
for _story, _note in _WA.STORIES.items():
    MODELS["tower_" + _story] = ((lambda b, rng, story=_story: _WA.build_tower(b, rng, story, False)), "tower",
                                 "wieża 2 × 2 na murze: ciosy do 7,2 m, gzyms między kondygnacjami, strzelnice w dole, okna z okiennicami "
                                 "w górze, dach dwuspadowy z dachówki z kamiennymi szczytami; historia: " + _note)
    MODELS["tower_atlantean_" + _story] = ((lambda b, rng, story=_story: _WA.build_tower(b, rng, story, True)), "tower",
                                           "wieża Atlantydy 2 × 2: niebiesko-szare ciosy, pas z orichalku, turkusowy dach z antefiksami, "
                                           "syfony ognia Atlantydy z orichalku w oknach od południa i wschodu; historia: " + _note)
    MODELS["gatehouse_" + _story] = ((lambda b, rng, story=_story: _WA.build_gate(b, rng, story)), "gatehouse",
                                     "brama 5 × 3: dwie wieże z ciosów po bokach drogi pod dachami dwuspadowymi, przejazd pod łukiem z klinów "
                                     "z marmurowym zwornikiem i sklepieniem, chodnik z przedpiersiami nad nim, otwarte dębowe skrzydła okute żelazem; "
                                     "historia: " + _note)
    MODELS["gatehouse_atlantean_" + _story] = ((lambda b, rng, story=_story: _WA.build_gate(b, rng, story, True)), "gatehouse",
                                               "brama Atlantydy 5 × 3: dwie wieże z niebiesko-szarych ciosów z pasem z orichalku i marmurowymi "
                                               "gzymsami pod turkusowymi dachami z antefiksami, niebieskie okiennice, łuk przejazdu z klinów na "
                                               "przemian z marmuru i turkusowego kamienia ze zwornikiem z orichalku, skrzydła okute orichalkiem; "
                                               "historia: " + _note)
import bo_aesthetics as _AE

for _kind, _stories in _AE.STORIES.items():  # the Greek decorations (STYL-BUDOWLI ch. 70): a story by the building's id
    for _story, _note in _stories.items():
        MODELS["%s_%s" % (_kind, _story)] = ((lambda b, rng, kind=_kind, story=_story: _AE.build(b, rng, kind, story)), _kind,
                                             _AE.NOTES[_kind] + "; historia: " + _note)
MODELS["column_arch"] = ((lambda b, rng: _AE.build_arch(b, rng)), "column",
                         "łuk łączący dwie sąsiednie kolumny (Z:154): półkolisty marmurowy łuk od abakusa do abakusa, zwornik "
                         "ze złotą rozetą, girlanda laurowa z czerwonymi wstążkami; gra stawia go między każdą parą kolumn obok siebie")
import bo_atlantis_ae as _AA

for _kind, _stories in _AA.STORIES.items():  # the Atlantean decorations (STYL-BUDOWLI ch. 73)
    for _story, _note in _stories.items():
        MODELS["%s_%s" % (_kind, _story)] = ((lambda b, rng, kind=_kind, story=_story: _AA.build(b, rng, kind, story)), _kind,
                                             _AA.NOTES[_kind] + "; historia: " + _note)
import bo_elite as _EL

# The elite house (STYL-BUDOWLI ch. 67): the vacant plot and four levels, each with three stories.
MODELS["elite_housing_0"] = ((lambda b, rng: _EL.build(b, rng, 0, None, _room)), "elite_housing",
                             "dom elity, pusta działka: biała balustrada z bramą, cyprysy, cokół domu i stos ciosów")
for _lv, _lname in _EL.LEVELS.items():
    for _story, _note in _EL.STORIES.items():
        MODELS["elite_housing_%d_%s" % (_lv, _story)] = (
            (lambda b, rng, lv=_lv, story=_story: _EL.build(b, rng, lv, story, _room)), "elite_housing",
            "dom elity poziom %d (%s): %s; historia: %s" % (_lv, _lname, _EL.LEVEL_NOTES[_lv], _note))
import bo_crossing as _XC


def _crossing(n):
    kind = ("mała: kładka z desek na palach, pomost na wysokości gruntu, poręcz z żerdzi na słupkach, kamienne progi na obu końcach"
            if n <= _XC.SMALL_MAX else
            "duża: kamienny most z %d łukami na filarach z cokołem, pomost wznoszący się garbem nad środek, bruk, attyki z gzymsem, słupki na końcach" % (n // 2))
    MODELS["water_crossing_%d" % n] = ((lambda b, rng, n=n: _XC.build(b, rng, n)), "water_crossing",
                                       "przeprawa przez %d %s wody, %s" % (n, "kafel" if n == 1 else ("kafle" if n < 5 else "kafli"), kind))


for _n in range(1, 9):  # core city.h kMaxCrossingSpan
    _crossing(_n)


def _bridge(n):
    MODELS["bridge_%d" % n] = ((lambda b, rng, n=n: _XC.build(b, rng, n, kind="atlantean")), "bridge",
                               "most Atlantydy przez %d %s wody: biały marmurowy most z %d %s, kliny na przemian z marmuru i turkusowego kamienia, zwornik z orichalku, pomost garbem (%.2f m), bruk z niebieskoszarego kamienia, attyki z turkusowym gzymsem, na nich błękitny pas z białą falą, muszle z orichalku nad filarami, kule z orichalku na słupkach" % (
                                   n, "kafel" if n == 1 else ("kafle" if n < 5 else "kafli"), max(1, n // 2),
                                   "łukiem" if max(1, n // 2) == 1 else "łukami", _XC.rise(n, "atlantean")))


for _n in range(1, 9):  # the Atlantean bridge (P:19): ships always pass, an arch at every length
    _bridge(_n)


import bo_sculptor as _SC


@model("sculpture_studio", "sculpture_studio", "pracownia rzeźbiarska: wiata z brązowej dachówki na murze z kamienia łamanego, pod nią stół z glinianymi modelami i połówkami formy oraz ława, na której młot cyzeluje odlane ramię w pętli pracy; na środku posąg z brązu bez prawego ramienia na kamiennym cokole z drabiną; sztaby brązu według zapasu, gotowe posągi owinięte liną czekają na wóz")
def sculpture_studio(b, rng, story=None):
    _SC.build(b, rng, story or "hephaestus")


for _story, _note in _SC.STORIES.items():
    MODELS["sculpture_studio_" + _story] = ((lambda b, rng, story=_story: sculpture_studio(b, rng, story)),
                                            "sculpture_studio", MODELS["sculpture_studio"][2] + "; historia: " + _note)


import bo_armory as _AR


@model("armory", "armory", "zbrojownia: otwarta kuźnia na całą szerokość działki, mur z kamienia łamanego z tyłu, dach z brązowej dachówki na belce i dwóch słupach; w środku palenisko z kopcem żarzących się węgli i miechem, kowadło, na którym młot kuje rozgrzany miecz trzymany w szczypcach, z iskrami w pętli pracy, i kamienne koryto z wodą; przed nią sztaby brązu według zapasu i gotowe hełmy korynckie z tarczami czekające na wóz")
def armory(b, rng, story=None):
    _AR.build(b, rng, story or "panoply")


for _story, _note in _AR.STORIES.items():
    MODELS["armory_" + _story] = ((lambda b, rng, story=_story: armory(b, rng, story)),
                                  "armory", MODELS["armory"][2] + "; historia: " + _note)


@model("cattle", "cattle", "krowa na łące, maść ruda: krępy tułów, rogi łukiem w górę, wymię, chwost na ogonie, skubie trawę i macha ogonem w pętli")
def cattle(b, rng):
    _CO.cattle_model(b, rng, "brown")


for _coat, _note in (("brown", "krowa maści rudej"), ("black", "krowa maści czarnej"), ("fawn", "krowa maści płowej"),
                     ("bull", "byk: masywniejszy, kłąb mięśni nad łopatkami, krótka gruba szyja, krótkie grube rogi, maść czarna")):
    MODELS["cattle_" + _coat] = ((lambda b, rng, coat=_coat: _CO.cattle_model(b, rng, coat)), "cattle",
                                 "bydło na łące: " + _note + "; skubie trawę i macha ogonem w pętli")


RUINED = ("storehouse", "storehouse_timber", "storehouse_stone", "storehouse_crane",
          "granary", "granary_timber", "granary_stone", "granary_crane",
          "fountain", "fountain_bowls", "fountain_dolphin", "fountain_amphora") + tuple(
    f + "_" + st for f in FARM_CROPS for st in FARM_STORIES) + ("common_agora", "grand_agora", "roadblock") + tuple(
    "roadblock_" + st for st in _R.STORIES) + tuple(k + "_" + st for k in _M.STALLS for st in _M.STORIES) + (
    "maintenance_office",) + tuple("maintenance_office_" + st for st in _W.STORIES) + ("watchpost",) + tuple(
    "watchpost_" + st for st in _WP.STORIES) + ("infirmary",) + tuple("infirmary_" + st for st in _IN.STORIES) + (
    "boar_hunters_lodge",) + tuple("boar_hunters_lodge_" + st for st in _HU.STORIES) + ("hunting_lodge",) + tuple(
    "hunting_lodge_" + st for st in _HU.DEER_STORIES) + ("fishery",) + tuple("fishery_" + st for st in _FI.STORIES) + (
    "urchin_quay",) + tuple("urchin_quay_" + st for st in _FI.URCHIN_STORIES) + ("orange_tenders_lodge",) + tuple(
    "orange_tenders_lodge_" + st for st in _OR.STORIES) + ("growers_lodge",) + tuple(
    "growers_lodge_" + st for st in _GR.STORIES) + ("olive_press",) + tuple(
    "olive_press_" + st for st in _PR.STORIES) + ("winery",) + tuple(
    "winery_" + st for st in _WI.STORIES) + ("carding_shed",) + tuple(
    "carding_shed_" + st for st in _CA.STORIES) + ("dairy",) + tuple(
    "dairy_" + st for st in _DA.STORIES) + ("corral",) + tuple(
    "corral_" + st for st in _CO.STORIES) + ("masonry_shop",) + tuple(
    "masonry_shop_" + st for st in _MA.STORIES) + ("timber_mill",) + tuple(
    "timber_mill_" + st for st in _TM.STORIES) + ("foundry",) + tuple(
    "foundry_" + st for st in _FO.STORIES) + ("mint",) + tuple(
    "mint_" + st for st in _MI.STORIES) + ("sculpture_studio",) + tuple(
    "sculpture_studio_" + st for st in _SC.STORIES) + ("armory",) + tuple(
    "armory_" + st for st in _AR.STORIES) + ("observatory",) + tuple("observatory_" + st for st in _OB.STORIES) + (
    "artisans_guild",) + tuple("artisans_guild_" + st for st in _GU.STORIES) + ("black_marble_workshop",) + tuple(
    "black_marble_workshop_" + st for st in _BM.STORIES) + ("refinery",) + tuple("refinery_" + st for st in _RF.STORIES) + ("horse_ranch",) + tuple(
    "horse_ranch_" + st for st in _RA.STORIES) + ("chariot_factory",) + tuple("chariot_factory_" + st for st in _CH.STORIES) + (
    "trireme_wharf",) + tuple("trireme_wharf_" + st for st in _WH.STORIES) + ("frigate_wharf",) + tuple(
    "frigate_wharf_" + st for st in _WH.FRIGATE_STORIES) + ("palace",) + tuple("palace_" + st for st in _PA.STORIES) + (
    "tax_office",) + tuple("tax_office_" + st for st in _TX.STORIES) + ("pier",) + tuple("pier_" + st for st in _PI.STORIES) + ("trading_post",) + tuple("trading_post_" + st for st in _TP.STORIES) + ("college",) + tuple("college_" + st for st in _CL.STORIES) + ("podium",) + tuple("podium_" + st for st in _PD.STORIES) + ("gymnasium",) + tuple("gymnasium_" + st for st in _GY.STORIES) + ("drama_school",) + tuple("drama_school_" + st for st in _DR.STORIES) + ("theater",) + tuple("theater_" + st for st in _TH.STORIES) + ("stadium",) + tuple("stadium_" + st for st in _SD.STORIES) + ("bibliotheke",) + tuple("bibliotheke_" + st for st in _LB.STORIES) + ("university",) + tuple("university_" + st for st in _UN.STORIES) + ("laboratory",) + tuple("laboratory_" + st for st in _LA.STORIES) + ("inventors_workshop",) + tuple("inventors_workshop_" + st for st in _IW.STORIES) + ("museum",) + tuple("museum_" + st for st in _MU.STORIES) + ("heros_hall",) + tuple("heros_hall_" + st for st in _HH.STORIES) + ("sanctuary_dionysus", "sanctuary_hermes", "sanctuary_aphrodite", "sanctuary_ares", "sanctuary_hephaestus", "sanctuary_artemis", "sanctuary_apollo", "sanctuary_athena", "sanctuary_atlas", "sanctuary_demeter", "sanctuary_hera", "sanctuary_hades", "sanctuary_poseidon", "sanctuary_zeus", "sanctuary_poseidon_citadel", "shrine_minor", "shrine_standard", "shrine_major", "monument_to_the_sky_small", "monument_to_the_sky_standard", "monument_to_the_sky_grand", "pyramid_modest", "pyramid_standard", "pyramid_great", "pyramid_majestic", "altar_of_olympus", "temple_of_olympus", "pyramid_of_the_pantheon", "observatory_kosmika", "museum_atlantika") + tuple(
    "elite_housing_%d_%s" % (lv, st) for lv in _EL.LEVELS for st in _EL.STORIES)  # buildings beyond the houses with a full model, so with a ruin (R-018 point 10)


def main():
    args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
    out_dir = pathlib.Path(args[0]) if args else A.REPO / "game" / "models"
    names = args[1:] or sorted(MODELS)
    provenance_path = A.REPO / "game" / "models" / "provenance.json"
    provenance = json.loads(provenance_path.read_text()) if provenance_path.exists() else {}
    for name in names:
        fn, building, note = MODELS[name]
        if building == "walker" and not (os.environ.get("BO_MIXAMO") and os.environ.get("BO_QUATERNIUS")):  # a person needs the owner's clips and the body pack (R-017)
            print("SKIP", name, "(BO_MIXAMO or BO_QUATERNIUS not set: the packs stay outside the repository; the model in game/models stays)")
            continue
        w, h = (1, int(name.rsplit("_", 1)[1])) if building in ("water_crossing", "bridge") else (2, 2) if building == "walker" else A.footprint(building)  # 1 x its length; a person on a 2 x 2 plot (bo_people.MIDDLE)
        if name == "column_arch":  # from the west column's middle to the east one's: over two plots
            w, h = 2, 1
        views = ((True, ""), (False, "_lod1")) if building in ("common_housing", "granary", "fountain", "storehouse", "roadblock", "common_agora", "grand_agora", "maintenance_office", "watchpost", "infirmary", "boar_hunters_lodge", "hunting_lodge", "fishery", "urchin_quay", "orange_tenders_lodge", "orange_tree", "growers_lodge", "olive_tree", "grapevine", "olive_press", "winery", "carding_shed", "sheep", "dairy", "goat", "corral", "cattle", "masonry_shop", "timber_mill", "foundry", "mint", "sculpture_studio", "armory", "observatory", "artisans_guild", "black_marble_workshop", "refinery", "horse_ranch", "horse_ranch_enclosure", "chariot_factory", "trireme_wharf", "frigate_wharf", "palace", "tax_office", "pier", "trading_post", "college", "podium", "gymnasium", "drama_school", "theater", "stadium", "bibliotheke", "university", "laboratory", "inventors_workshop", "museum", "baths", "heros_hall", "sanctuary_dionysus", "sanctuary_hermes", "sanctuary_aphrodite", "sanctuary_ares", "sanctuary_hephaestus", "sanctuary_artemis", "sanctuary_apollo", "sanctuary_athena", "sanctuary_atlas", "sanctuary_demeter", "sanctuary_hera", "sanctuary_hades", "sanctuary_poseidon", "sanctuary_zeus", "sanctuary_poseidon_citadel", "shrine_minor", "shrine_standard", "shrine_major", "monument_to_the_sky_small", "monument_to_the_sky_standard", "monument_to_the_sky_grand", "pyramid_modest", "pyramid_standard", "pyramid_great", "pyramid_majestic", "altar_of_olympus", "temple_of_olympus", "pyramid_of_the_pantheon", "observatory_kosmika", "museum_atlantika", "hippodrome", "elite_housing", "wall", "tower", "gatehouse", "column", "park", "bench", "flower_garden", "gazebo", "hedge_maze", "fish_pond", "boulevard", "avenue", "commemorative_monument", "bird_bath", "short_obelisk", "tall_obelisk", "water_park", "shell_garden", "sundial", "dolphin_sculpture", "orrery", "spring", "topiary", "stone_circle", "water_crossing", "bridge", "walker") or building in _M.STALLS or building in FARM_CROPS else ((True, ""),)
        for detail, suffix in views:  # the close view and, for the houses, the far view
            try:  # BO_KEEP_GOING=1: a violation is printed (FAIL) and the run goes on (the audit of all models)
                A.reset()
                level = int(name.split("_")[2]) if name.startswith("common_housing_") else 0
                D.ROOF_STEEP = 1.0 if PROFILE in ("B", "C") and 1 <= level <= 5 else 1.4  # B, C: low roofs up to level 5
                b = A.Builder(name + suffix, w, h, detail=detail)
                b.misplaced = set()
                fn(b, random.Random(name))  # the same bricks every run
                # Every piece has its collision (owner, 2026-11-29): a prop, a solid or a roof holds it (Builder.uncovered).
                # BO_AUDIT=1 lists the pieces without one instead of exporting, BO_AUDIT=2 with where they are.
                where = {} if os.environ.get("BO_AUDIT") == "2" else None
                loose = b.uncovered(where=where) if detail else {}
                if os.environ.get("BO_AUDIT"):
                    if not detail:  # the far view: its materials too
                        print("DOMAIN", name + suffix, json.dumps(sorted(b.misplaced)))
                    if detail:
                        print("AUDIT", name, json.dumps(loose, sort_keys=True))
                        for part, at in sorted((where or {}).items()):
                            print("  ", part, at[:6])
                        print("DOMAIN", name, json.dumps(sorted(b.misplaced)))
                        fspots = {}
                        print("FILMS", name, json.dumps(b.solid_paint(where=fspots), sort_keys=True),
                              json.dumps({k: v[:4] for k, v in fspots.items()}) if os.environ.get("BO_AUDIT") == "2" else "")
                        print("FLOOR", name, json.dumps(b.bare_ground()))
                    if os.environ.get("BO_AUDIT") == "3":  # the plan of what stands where (metres): to place new props
                        for pn, pa in b.props + [(n_, a_) for n_, a_, _ in b.solids]:
                            print("  BOX %-28s x %.2f-%.2f y %.2f-%.2f z %.2f-%.2f" % (pn[:28], pa[0] / A.M, pa[3] / A.M, pa[1] / A.M,
                                                                                     pa[4] / A.M, pa[2] / A.M, pa[5] / A.M))
                        spots = {}
                        print("COATS", name, json.dumps(b.unlaid_coats(where=spots), sort_keys=True),
                              json.dumps({k: v[:4] for k, v in spots.items()}) if os.environ.get("BO_AUDIT") == "2" else "")
                    continue
                if loose:
                    raise ValueError("%s: pieces with no collision box (prop, solid or roof): %s" % (name, loose))
                # A coat lies on something (B-036): paint, plaster, mortar or glaze with no solid piece under it is a
                # thing given a colour, not its material (STYL-BUDOWLI ch. 12 point 8a). BO_AUDIT=1 lists them (COATS).
                bare = b.unlaid_coats(where=(spots := {})) if detail else {}
                if bare:
                    raise ValueError("%s: coats laid on nothing (STYL-BUDOWLI ch. 12 point 8a): %s at %s" % (name, bare, spots))
                ground = b.bare_ground() if detail else []
                if ground:  # bare earth under an open roof (owner 2026-12-01; STYL-BUDOWLI ch. 3 point 5a)
                    raise ValueError("%s: bare ground under an open roof, lay a floor (STYL-BUDOWLI ch. 3 point 5a): %s" % (name, ground))
                films = b.solid_paint(where=(fspots := {})) if detail else {}
                if films:  # paint made of wood or metal: a thin skin lying on another piece (B-036)
                    raise ValueError("%s: paint made of a solid material (STYL-BUDOWLI ch. 12 point 8a): %s at %s" % (name, films, fspots))
                loop = b.loop_anim if detail else None
                if loop:  # its moving parts pass through nothing that stands (bo_loop.check)
                    import bo_loop
                    clash = bo_loop.check(b)
                    if clash:
                        raise ValueError("; ".join(clash))
                A.export(b.finish(), out_dir / (name + suffix + ".glb"))
                if loop:  # its work loop (R-020)
                    import bo_loop
                    b.loop_anim = loop
                    bo_loop.write(b, out_dir, name)
                provenance[name + suffix + ".glb"] = {"building": building, "footprint": [w, h], "lod": 0 if detail else 1,
                                                      "source": "tools/blender/models.py",
                                                      "author": "Bogowie Olimpu (model ze skryptu)",
                                                      "license": "własny (R-017)", "note": note}
                if getattr(b, "animation", None):  # a person's walk: the motion is Mixamo's (bo_people.py)
                    provenance[name + suffix + ".glb"]["animation"] = b.animation
                if getattr(b, "stride", None) and detail:  # a walker: tiles a cycle and the cycle (boot.gd, people.json)
                    provenance[name + suffix + ".glb"]["walk"] = {"stride": round(b.stride, 3),
                                                                  "cycle": round(b.cycle, 3)}
                    if getattr(b, "walk_frames", None):  # the loop's walk frames and its idle part (bo_person)
                        provenance[name + suffix + ".glb"]["walk"].update(
                            frames=b.walk_frames, idle_at=round(b.idle_at, 6), idle=round(b.idle, 6),
                            idle_frames=b.idle_frames)
                    if getattr(b, "work_frames", None):  # the work part after the idle (bo_person WORK)
                        provenance[name + suffix + ".glb"]["walk"].update(
                            work_at=round(b.work_at, 6), work=round(b.work, 6), work_frames=b.work_frames)
            except ValueError as e:
                if not os.environ.get("BO_KEEP_GOING"):
                    raise
                print("FAIL", name + suffix, str(e).replace("\n", " ")[:600], flush=True)
        if os.environ.get("BO_AUDIT"):
            continue
        # The house of each level fallen (bo_collapse.py); a shelter by its own look (its tents differ).
        if os.environ.get("BO_SKIP_RUINS"):  # the audit of all: the ruins take long
            continue
        if re.fullmatch(r"common_housing_\d+", name) or re.fullmatch(r"common_housing_1_[a-z]+", name) \
                or name in RUINED:
            A.reset()
            b = A.Builder(name + "_ruin", w, h, detail=True)
            fn(b, random.Random(name))
            b.check_props()
            A.export(C.ruin(b, out_dir, name), out_dir / (name + "_ruin.glb"))
            provenance[name + "_ruin.glb"] = {"building": building, "ruin": True, "footprint": [w, h], "lod": 0,
                                              "source": "tools/blender/bo_collapse.py",
                                              "author": "Bogowie Olimpu (model ze skryptu)",
                                              "license": "własny (R-017)", "note": "ruina po zawaleniu, " + note}
    if out_dir.resolve() == (A.REPO / "game" / "models").resolve() and not os.environ.get("BO_AUDIT"):
        provenance_path.write_text(json.dumps(dict(sorted(provenance.items())), ensure_ascii=False, indent=1) + "\n")
        _write_people(provenance)


main()
