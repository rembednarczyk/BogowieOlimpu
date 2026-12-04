"""Greek capitals painted or cut as straight strokes, as on Attic inscriptions, and Attic (acrophonic) numerals
(docs/STYL-BUDOWLI.md ch. 50 point 4: the tax office's list of dues).

The letters are our own stroke drawings of the Greek alphabet (common knowledge of epigraphic letter forms, no
font taken). Each glyph lives in a box `width` wide and 1 high, its strokes as polylines; a stroke is a thin flat
box laid on a south-facing surface (its normal +y in plot metres). Attic numerals for sums of drachmas: Χ 1000,
Η 100, Δ 10, Π 5, and the drachma sign ├ for each single drachma; 50 and 500 are a Π with a small Δ or Η under its
bar (the "pente" combined with the sign it multiplies).
"""
import math

from bo_detail import t


def _circle(cx, cy, rx, ry, a0=0.0, a1=2 * math.pi, n=10):
    return [(cx + rx * math.cos(a0 + (a1 - a0) * k / n), cy + ry * math.sin(a0 + (a1 - a0) * k / n)) for k in range(n + 1)]


# glyph: (width, [polyline, ...]); a polyline is a list of (u, v) in the glyph's box
GLYPHS = {
    "Α": (0.7, [[(0, 0), (0.35, 1), (0.7, 0)], [(0.15, 0.4), (0.55, 0.4)]]),
    "Β": (0.62, [[(0, 0), (0, 1), (0.45, 1), (0.56, 0.88), (0.56, 0.66), (0.45, 0.54), (0, 0.54)],
                 [(0.45, 0.54), (0.62, 0.42), (0.62, 0.12), (0.5, 0), (0, 0)]]),
    "Γ": (0.55, [[(0, 0), (0, 1), (0.55, 1)]]),
    "Δ": (0.7, [[(0, 0), (0.35, 1), (0.7, 0), (0, 0)]]),
    "Ε": (0.55, [[(0.55, 1), (0, 1), (0, 0), (0.55, 0)], [(0, 0.5), (0.45, 0.5)]]),
    "Ζ": (0.6, [[(0, 1), (0.6, 1), (0, 0), (0.6, 0)]]),
    "Η": (0.62, [[(0, 0), (0, 1)], [(0.62, 0), (0.62, 1)], [(0, 0.5), (0.62, 0.5)]]),
    "Θ": (0.75, [_circle(0.375, 0.5, 0.375, 0.5, n=12), [(0.2, 0.5), (0.55, 0.5)]]),
    "Ι": (0.05, [[(0.025, 0), (0.025, 1)]]),
    "Κ": (0.6, [[(0, 0), (0, 1)], [(0.6, 1), (0, 0.45)], [(0.18, 0.6), (0.62, 0)]]),
    "Λ": (0.7, [[(0, 0), (0.35, 1), (0.7, 0)]]),
    "Μ": (0.8, [[(0, 0), (0, 1), (0.4, 0.4), (0.8, 1), (0.8, 0)]]),
    "Ν": (0.65, [[(0, 0), (0, 1), (0.65, 0), (0.65, 1)]]),
    "Ξ": (0.6, [[(0, 1), (0.6, 1)], [(0.1, 0.5), (0.5, 0.5)], [(0, 0), (0.6, 0)]]),
    "Ο": (0.75, [_circle(0.375, 0.5, 0.375, 0.5, n=12)]),
    "Π": (0.65, [[(0, 0), (0, 1), (0.65, 1), (0.65, 0)]]),
    "Ρ": (0.58, [[(0, 0), (0, 1), (0.42, 1), (0.58, 0.86), (0.58, 0.64), (0.42, 0.5), (0, 0.5)]]),
    "Σ": (0.6, [[(0.6, 1), (0, 1), (0.32, 0.5), (0, 0), (0.6, 0)]]),
    "Τ": (0.7, [[(0, 1), (0.7, 1)], [(0.35, 1), (0.35, 0)]]),
    "Υ": (0.7, [[(0, 1), (0.35, 0.5), (0.7, 1)], [(0.35, 0.5), (0.35, 0)]]),
    "Φ": (0.8, [[(0.4, 0), (0.4, 1)], _circle(0.4, 0.55, 0.4, 0.28, n=12)]),
    "Χ": (0.65, [[(0, 0), (0.65, 1)], [(0, 1), (0.65, 0)]]),
    "Ψ": (0.75, [[(0.375, 0), (0.375, 1)], [(0, 1), (0, 0.7), (0.15, 0.45), (0.6, 0.45), (0.75, 0.7), (0.75, 1)]]),
    "Ω": (0.8, [[(0, 0), (0.22, 0)] + _circle(0.4, 0.55, 0.38, 0.45, -1.2, math.pi + 1.2, n=12)[::-1] + [(0.58, 0), (0.8, 0)]]),
    "├": (0.38, [[(0, 0), (0, 1)], [(0, 0.5), (0.38, 0.5)]]),  # the Attic drachma: one drachma
    "𐅃": (0.65, [[(0, 0), (0, 1), (0.65, 1), (0.65, 0.5)]]),  # the acrophonic five (pente), a Γ with a short leg
    " ": (0.4, []),
}
COMBINED = {"𐅄": "Δ", "𐅅": "Η"}  # 50 and 500: the pente with a small Δ or Η under its bar
GAP = 0.28  # between glyphs, of the letters' height


def attic_drachmas(n):
    """A sum of drachmas in Attic numerals: Χ 1000, 𐅅 500, Η 100, 𐅄 50, Δ 10, 𐅃 5, ├ 1 (1-9999)."""
    out = []
    for value, sign in ((1000, "Χ"), (500, "𐅅"), (100, "Η"), (50, "𐅄"), (10, "Δ"), (5, "𐅃"), (1, "├")):
        k, n = divmod(n, value)
        out.append(sign * k)
    return "".join(out)


def _width(ch):
    return GLYPHS["𐅃"][0] if ch in COMBINED else GLYPHS[ch][0]


def text_width(text, h):
    """The width (m) of `text` set `h` high."""
    return sum((_width(c) + GAP) * h for c in text) - GAP * h if text else 0.0


def _stroke(b, p0, p1, y, w, part, stage):
    """One stroke from p0 to p1 (x, z in plot metres) on the face y (facing +y), `w` wide."""
    (x0, z0), (x1, z1) = p0, p1
    ln = math.hypot(x1 - x0, z1 - z0)
    if ln < 1e-6:
        return
    dx, dz = (x1 - x0) / ln, (z1 - z0) / ln
    ex = 0.5 * w  # each end runs on by half the width: the strokes meet in a corner
    c = ((x0 + x1) / 2, y + 0.0015, (z0 + z1) / 2)  # a hair off the face: its hand-made swell
    b.obox((t(c[0]), t(c[1]), t(c[2])), (t(dx * (ln / 2 + ex)), 0, t(dz * (ln / 2 + ex))), (0, t(0.0006), 0),
           (t(-dz * w / 2), 0, t(dx * w / 2)), part, stage=stage)


def _glyph(b, ch, x, z, h, y, w, part, stage):
    gw, lines = GLYPHS[ch]
    for line in lines:
        for (u0, v0), (u1, v1) in zip(line, line[1:]):
            _stroke(b, (x + u0 * h, z + v0 * h), (x + u1 * h, z + v1 * h), y, w, part, stage)


def write(b, text, x, z, h, y, part="black_paint", stage=0.74, align="left"):
    """Set `text` on the south-facing face y: its baseline at z, `h` high, starting at x (or ending at x when
    `align` is "right"); strokes an eighth of the height wide. Returns the width set."""
    width = text_width(text, h)
    if align == "right":
        x -= width
    w = max(0.0025, h / 8)
    for ch in text:
        if ch in COMBINED:  # the pente, the small sign under its bar
            _glyph(b, "𐅃", x, z, h, y, w, part, stage)
            _glyph(b, COMBINED[ch], x + 0.13 * h, z + 0.08 * h, 0.5 * h, y, w * 0.8, part, stage)
        else:
            _glyph(b, ch, x, z, h, y, w, part, stage)
        x += (_width(ch) + GAP) * h
    return width


def write_on(b, text, origin, along, up, normal, h, part="black_paint", stage=0.97, lift=0.0008):
    """Set `text` on any flat face (a scroll lying on a desk, a sloping top): its baseline from `origin` (plot
    metres) along the unit vector `along`, the letters rising along `up`, the face's normal `normal` (all plot
    axes, y south); letters `h` high, strokes an eighth of it wide (at least 1.2 mm), `lift` off the face.
    Returns the width set."""
    w = max(0.0012, h / 8)
    x = 0.0

    def stroke(p0, p1):
        (x0, z0), (x1, z1) = p0, p1
        ln = math.hypot(x1 - x0, z1 - z0)
        if ln < 1e-6:
            return
        dx, dz = (x1 - x0) / ln, (z1 - z0) / ln
        ex = 0.5 * w
        mx, mz = (x0 + x1) / 2, (z0 + z1) / 2
        c = [origin[i] + along[i] * mx + up[i] * mz + normal[i] * (lift + 0.0004) for i in range(3)]
        ax = [(along[i] * dx + up[i] * dz) * (ln / 2 + ex) for i in range(3)]
        ay = [normal[i] * 0.0004 for i in range(3)]
        az = [(-along[i] * dz + up[i] * dx) * w / 2 for i in range(3)]
        b.obox(tuple(t(v) for v in c), tuple(t(v) for v in ax), tuple(t(v) for v in ay), tuple(t(v) for v in az), part,
               stage=stage)
    for ch in text:
        gw, lines = GLYPHS[ch]
        for line in lines:
            for (u0, v0), (u1, v1) in zip(line, line[1:]):
                stroke((x + u0 * h, v0 * h), (x + u1 * h, v1 * h))
        x += (gw + GAP) * h
    return x - GAP * h if text else 0.0
