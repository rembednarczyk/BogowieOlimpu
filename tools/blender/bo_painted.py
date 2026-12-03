"""Figures painted on a flat field (the palace's pediment, docs/STYL-BUDOWLI.md ch. 49; owner 2026-12-03: "popraw
malunki ludzi na górze bardziej na takie realistyczne ludzkie postacie").

Our own drawing (common knowledge of Greek wall and vase painting, no picture copied): figures in natural
proportions (the head an eighth of the standing height), heads in profile with the straight Greek nose, the
eye, the brow and the hair; bodies built from tapered limbs and a torso; long garments with their folds drawn
as dark strokes; every shape edged with a thin dark line, as a painter outlines on plaster.

A figure is a list of pieces (part, outline, edged) in its own units: u across (facing +u), v up from its soles,
1.0 its standing height. `lay` scales, mirrors and paints them on a field in plot metres, one over the other in
the order given.
"""
import math


def smooth(pts, n=3, closed=True):
    """A Catmull-Rom curve through the points (n per span)."""
    out = []
    m = len(pts)
    spans = m if closed else m - 1
    for i in range(spans):
        p0 = pts[(i - 1) % m] if closed or i > 0 else pts[0]
        p1, p2 = pts[i], pts[(i + 1) % m]
        p3 = pts[(i + 2) % m] if closed or i + 2 < m else pts[-1]
        for k in range(n):
            q = k / n
            out.append(tuple(0.5 * (2 * p1[j] + (-p0[j] + p2[j]) * q + (2 * p0[j] - 5 * p1[j] + 4 * p2[j] - p3[j]) * q * q
                                    + (-p0[j] + 3 * p1[j] - 3 * p2[j] + p3[j]) * q ** 3) for j in range(2)))
    if not closed:
        out.append(pts[-1])
    return out


def grow(poly, d):
    """The outline moved out by d (the dark edge round a shape)."""
    n = len(poly)
    area = sum(poly[i][0] * poly[(i + 1) % n][1] - poly[(i + 1) % n][0] * poly[i][1] for i in range(n))
    sgn = 1.0 if area > 0 else -1.0
    out = []
    for i in range(n):
        (x0, y0), (x1, y1), (x2, y2) = poly[i - 1], poly[i], poly[(i + 1) % n]
        nx, ny = 0.0, 0.0
        for (ax, ay), (bx, by) in (((x0, y0), (x1, y1)), ((x1, y1), (x2, y2))):
            L = math.hypot(bx - ax, by - ay) or 1.0
            nx += sgn * (by - ay) / L
            ny -= sgn * (bx - ax) / L
        L = math.hypot(nx, ny) or 1.0
        out.append((x1 + nx / L * d, y1 + ny / L * d))
    return out


def ellipse(cx, cy, rx, ry, rot=0.0, n=16):
    c, s = math.cos(rot), math.sin(rot)
    return [(cx + rx * math.cos(a) * c - ry * math.sin(a) * s, cy + rx * math.cos(a) * s + ry * math.sin(a) * c)
            for a in [2 * math.pi * k / n for k in range(n)]]


def limb(pts, widths, cap=4):
    """A tapered limb along the points (a smooth outline with round ends): widths are full widths at each point."""
    pts = smooth(pts, 3, closed=False) if len(pts) > 2 else list(pts)
    m = len(widths)
    ws = []  # the widths interpolated along the smoothed points
    for i in range(len(pts)):
        f = i * (m - 1) / max(1, len(pts) - 1)
        k = min(m - 2, int(f)) if m > 1 else 0
        r = f - k
        ws.append(widths[k] * (1 - r) + widths[min(m - 1, k + 1)] * r if m > 1 else widths[0])
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(len(pts) - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / L, dx / L
        left.append((x + nx * ws[i] / 2, y + ny * ws[i] / 2))
        right.append((x - nx * ws[i] / 2, y - ny * ws[i] / 2))

    def arc(c, frm, w, sign):
        a0 = math.atan2(frm[1] - c[1], frm[0] - c[0])
        return [(c[0] + w / 2 * math.cos(a0 + sign * math.pi * k / cap), c[1] + w / 2 * math.sin(a0 + sign * math.pi * k / cap))
                for k in range(1, cap)]
    end = arc(pts[-1], left[-1], ws[-1], -1)
    start = arc(pts[0], right[0], ws[0], -1)
    return left + end + right[::-1] + start


def stroke(pts, w):
    """A line of width w along the points (a fold, a strand, a brow), its ends tapered."""
    pts = smooth(pts, 3, closed=False) if len(pts) > 2 else list(pts)
    n = len(pts)
    left, right = [], []
    for i, (x, y) in enumerate(pts):
        a = pts[max(0, i - 1)]
        b = pts[min(n - 1, i + 1)]
        dx, dy = b[0] - a[0], b[1] - a[1]
        L = math.hypot(dx, dy) or 1.0
        f = i / max(1, n - 1)
        ww = w / 2 * (0.35 + 0.65 * math.sin(math.pi * f) ** 0.5)
        left.append((x - dy / L * ww, y + dx / L * ww))
        right.append((x + dy / L * ww, y - dx / L * ww))
    return left + right[::-1]


def _xf(poly, cx, cy, s, rot=0.0):
    c, sn = math.cos(rot), math.sin(rot)
    return [(cx + s * (x * c - y * sn), cy + s * (x * sn + y * c)) for x, y in poly]


# The head in profile facing +u in units of its half-height: the skull behind, the brow, the straight nose, the
# lips, the chin, the jaw back to the ear.
_HEAD = [(0.78, 0.55), (0.86, 0.22), (0.83, 0.1), (1.06, -0.15), (0.88, -0.24), (0.9, -0.33), (0.83, -0.38), (0.88, -0.45),
         (0.79, -0.55), (0.84, -0.7), (0.55, -0.88), (0.12, -0.72), (-0.55, -0.45), (-0.86, 0.08), (-0.7, 0.68), (-0.2, 1.0),
         (0.38, 0.95)]


def head(cx, cy, r, skin, hair="black_paint", woman=False, beard=False, band=None, tilt=0.0):
    """A head in profile (pieces): the face and skull, the hair (a woman's gathered in a knot behind, bound by a
    band), the beard, the ear, the eye and the brow."""
    out = [(skin, _xf(smooth(_HEAD, 3), cx, cy, r, tilt), True)]
    if woman:
        hp = [(0.72, 0.62), (0.4, 0.98), (-0.25, 1.04), (-0.78, 0.75), (-0.98, 0.2), (-0.75, -0.3), (-0.45, -0.52),
              (-0.15, -0.3), (0.05, 0.12), (0.35, 0.4), (0.62, 0.48)]
        out.append((hair, _xf(smooth(hp, 3), cx, cy, r, tilt), True))
        out.append((hair, _xf(ellipse(-0.95, 0.35, 0.32, 0.28), cx, cy, r, tilt), True))  # the knot
        if band:
            out.append((band, _xf(stroke([(0.55, 0.62), (0.0, 0.9), (-0.7, 0.66)], 0.12), cx, cy, r, tilt), False))
    else:  # short curls round the skull, a fringe over the brow
        hp = [(0.76, 0.6), (0.45, 1.0), (-0.25, 1.08), (-0.82, 0.72), (-0.95, 0.1), (-0.72, -0.4), (-0.35, -0.45),
              (-0.2, -0.1), (0.05, 0.3), (0.4, 0.48), (0.7, 0.45)]
        out.append((hair, _xf(smooth(hp, 3), cx, cy, r, tilt), True))
        for k in range(5):  # curls standing out of the outline
            a = math.radians(40 + 30 * k)
            out.append((hair, _xf(ellipse(0.88 * math.cos(a) - 0.15, 0.9 * math.sin(a) + 0.05, 0.17, 0.15), cx, cy, r, tilt), False))
    if beard:
        bp = [(0.74, -0.42), (0.86, -0.62), (0.7, -1.05), (0.35, -1.22), (0.05, -0.95), (-0.05, -0.5), (0.25, -0.35)]
        out.append((hair, _xf(smooth(bp, 3), cx, cy, r, tilt), True))
    if not woman:
        out.append((skin, _xf(ellipse(-0.05, -0.08, 0.13, 0.22), cx, cy, r, tilt), True))  # the ear
    out.append(("black_paint", _xf(ellipse(0.6, 0.12, 0.13, 0.055, -0.1, 10), cx, cy, r, tilt), False))  # the eye
    out.append(("black_paint", _xf(stroke([(0.42, 0.29), (0.62, 0.32), (0.8, 0.25)], 0.07), cx, cy, r, tilt), False))  # the brow
    out.append(("black_paint", _xf(stroke([(0.78, -0.39), (0.86, -0.39)], 0.05), cx, cy, r, tilt), False))  # the lips' line
    return out


def front_head(cx, cy, r, skin, hair="black_paint", crown=None):
    """A head seen from the front (the goddess): the oval face, the hair parted in the middle in waves down to the
    shoulders, the crown, the eyes, brows, the nose's line and the mouth."""
    out = [("black_paint", [(cx + r * x, cy + r * y) for x, y in smooth([(-0.95, 0.2), (-0.8, 0.95), (0, 1.2), (0.8, 0.95), (0.95, 0.2),
                                                                         (1.05, -0.9), (0.85, -1.4), (0.5, -0.8), (-0.5, -0.8), (-0.85, -1.4),
                                                                         (-1.05, -0.9)], 3)], True)]  # the hair behind
    out.append((skin, [(cx + r * x, cy + r * y) for x, y in smooth([(0, 0.95), (0.62, 0.7), (0.7, 0.1), (0.55, -0.55), (0.0, -0.98),
                                                                    (-0.55, -0.55), (-0.7, 0.1), (-0.62, 0.7)], 3)], True))
    for s in (-1, 1):  # the hair's waves from the parting over the temples
        out.append((hair, [(cx + r * s * x, cy + r * y) for x, y in smooth([(0.02, 0.98), (0.45, 0.88), (0.74, 0.45), (0.78, 0.0),
                                                                            (0.62, 0.3), (0.4, 0.55), (0.1, 0.72)], 3)], False))
        out.append(("black_paint", [(cx + r * s * x, cy + r * y) for x, y in ellipse(0.3, 0.12, 0.15, 0.055, 0.0, 10)], False))
        out.append(("black_paint", [(cx + r * s * x, cy + r * y) for x, y in stroke([(0.12, 0.3), (0.3, 0.34), (0.48, 0.28)], 0.06)], False))
    out.append(("black_paint", [(cx + r * x, cy + r * y) for x, y in stroke([(0.04, 0.22), (0.07, -0.22), (-0.06, -0.26)], 0.045)], False))
    out.append(("red_paint", [(cx + r * x, cy + r * y) for x, y in ellipse(0.0, -0.5, 0.17, 0.06, 0.0, 10)], False))
    if crown:  # a crown (polos), a low cylinder seen from the front
        out.append((crown, [(cx + r * x, cy + r * y) for x, y in [(-0.62, 0.78), (0.62, 0.78), (0.72, 1.32), (-0.72, 1.32)]], True))
        for k in range(4):
            out.append(("red_paint", [(cx + r * x, cy + r * y) for x, y in ellipse(-0.45 + 0.3 * k, 1.05, 0.07, 0.07, 0.0, 8)], False))
    return out


def folds(lines, w=0.006, part="black_paint"):
    return [(part, stroke(ln, w), False) for ln in lines]


def wreath(cx, cy, r, part="ochre"):
    """A wreath held out: a ring of leaves and its ribbons."""
    out = [(part, stroke([(cx + r * math.cos(a), cy + r * math.sin(a)) for a in [2 * math.pi * k / 16 for k in range(17)]], r * 0.22), True)]
    for k in range(10):
        a = 2 * math.pi * k / 10 + 0.2
        out.append((part, ellipse(cx + r * 1.05 * math.cos(a), cy + r * 1.05 * math.sin(a), r * 0.28, r * 0.12, a + 1.3, 8), True))
    for s in (-1, 1):
        out.append(("red_paint", stroke([(cx, cy - r), (cx + s * r * 0.4, cy - r * 1.6), (cx + s * r * 0.2, cy - r * 2.2)], r * 0.12), False))
    return out


def goddess(robe="red_paint", over="red_paint", skin="plaster", shield="ochre"):
    """The city's goddess standing from the front in a long peplos with its overfold and belt, a crown on her head,
    the spear upright in her right hand, the left resting on a round shield at her side."""
    p = []
    p += [(skin, limb([(-0.13, 0.775), (-0.2, 0.66), (-0.215, 0.79)], [0.05, 0.04, 0.032]), True)]  # her right arm up to the spear
    p += [("black_paint", stroke([(-0.225, 0.0), (-0.225, 1.08)], 0.016), False)]  # the spear's shaft
    p += [(shield, [(-0.225 + x, 1.08 + y) for x, y in [(-0.022, 0.0), (0.0, 0.08), (0.022, 0.0), (0.0, -0.015)]], True)]
    p += [(skin, ellipse(-0.06, 0.012, 0.04, 0.014), True), (skin, ellipse(0.06, 0.012, 0.04, 0.014), True)]  # her feet
    p += [(skin, limb([(0.0, 0.79), (0.0, 0.87)], [0.05, 0.045]), True)]  # the neck
    pep = [(-0.17, 0.03), (-0.155, 0.3), (-0.125, 0.52), (-0.14, 0.6), (-0.145, 0.72), (-0.13, 0.8), (-0.05, 0.825), (0.0, 0.8),
           (0.05, 0.825), (0.13, 0.8), (0.145, 0.72), (0.14, 0.6), (0.125, 0.52), (0.155, 0.3), (0.17, 0.03), (0.1, 0.018),
           (0.05, 0.032), (0.0, 0.02), (-0.05, 0.032), (-0.1, 0.018)]
    p += [(robe, smooth(pep, 2), True)]
    p += folds([[(-0.1, 0.5), (-0.12, 0.25), (-0.13, 0.04)], [(-0.05, 0.5), (-0.06, 0.25), (-0.065, 0.035)], [(0.0, 0.5), (0.0, 0.25), (0.0, 0.03)],
                [(0.05, 0.5), (0.06, 0.25), (0.065, 0.035)], [(0.1, 0.5), (0.12, 0.25), (0.13, 0.04)]])
    ov = [(-0.15, 0.48), (-0.145, 0.62), (-0.14, 0.76), (-0.12, 0.8), (-0.05, 0.825), (0.0, 0.8), (0.05, 0.825), (0.12, 0.8), (0.14, 0.76),
          (0.145, 0.62), (0.15, 0.48), (0.1, 0.46), (0.05, 0.49), (0.0, 0.46), (-0.05, 0.49), (-0.1, 0.46)]
    p += [(over, smooth(ov, 2), True)]
    p += folds([[(-0.08, 0.7), (-0.1, 0.48)], [(0.0, 0.76), (0.0, 0.47)], [(0.08, 0.7), (0.1, 0.48)], [(-0.04, 0.8), (0.0, 0.76), (0.04, 0.8)]])
    p += [("ochre", stroke([(-0.142, 0.6), (0.0, 0.59), (0.142, 0.6)], 0.018), False)]  # the belt
    p += [(shield, ellipse(0.27, 0.34, 0.15, 0.15, 0.0, 28), True), ("red_paint", stroke([(0.27 + 0.115 * math.cos(a), 0.34 + 0.115 * math.sin(a))
                                                                                       for a in [2 * math.pi * k / 24 for k in range(25)]], 0.016), False)]
    p += [("black_paint", stroke([(0.27 + 0.045 * math.cos(a), 0.34 + 0.045 * math.sin(a)) for a in [2 * math.pi * k / 12 for k in range(13)]], 0.012), False)]
    p += [(skin, limb([(0.13, 0.775), (0.18, 0.62), (0.22, 0.5)], [0.05, 0.04, 0.032]), True)]  # her left arm down to the shield
    p += [(skin, ellipse(0.226, 0.475, 0.022, 0.03, 0.2), True)]
    p += [(over, ellipse(0.13, 0.765, 0.045, 0.035), True), (over, ellipse(-0.13, 0.765, 0.045, 0.035), True)]  # the sleeves' clasps
    p += [(skin, ellipse(-0.214, 0.8, 0.022, 0.03), True)]  # her hand round the shaft
    p += front_head(0.0, 0.93, 0.068, skin, crown="ochre")
    return p


def walker(woman, robe, skin, hair="black_paint", carry=True, beard=False, load=None):
    """A figure walking in profile towards +u, the near arm held out with a wreath: a young woman in a long belted
    chiton, or a young man with a mantle (himation) round his hips and over the far shoulder. `beard` a man of years;
    `load` instead of the wreath: "stone" a squared block on the near shoulder steadied by the near hand, "jar" a
    water jar (hydria) on the head steadied by the near hand, "staff" a tall staff in the near hand, the far hand
    pointing ahead (the founder showing where the walls will run)."""
    p = []
    if load == "staff":  # the far arm raised forward, pointing
        p += [(skin, limb([(-0.01, 0.785), (0.1, 0.8), (0.21, 0.86)], [0.045, 0.035, 0.026]), True)]
        p += [(skin, limb([(0.21, 0.86), (0.27, 0.885)], [0.022, 0.012]), True)]  # the pointing finger
    else:
        p += [(skin, limb([(-0.01, 0.785), (-0.06, 0.635), (-0.05, 0.49)], [0.045, 0.035, 0.026]), True)]  # the far arm
        p += [(skin, ellipse(-0.046, 0.462, 0.02, 0.03, 0.1), True)]
    p += [(skin, limb([(-0.02, 0.5), (-0.065, 0.27), (-0.14, 0.075)], [0.085, 0.052, 0.034]), True)]  # the far leg, behind
    p += [(skin, smooth([(-0.17, 0.07), (-0.15, 0.045), (-0.07, 0.0), (-0.04, 0.006), (-0.065, 0.032), (-0.12, 0.08)], 2), True)]
    torso = [(-0.055, 0.83), (0.035, 0.835), (0.075, 0.77), (0.08, 0.72), (0.06, 0.63), (0.055, 0.56), (0.07, 0.5), (0.04, 0.46),
             (-0.07, 0.46), (-0.095, 0.52), (-0.07, 0.6), (-0.075, 0.7), (-0.075, 0.78)]
    p += [(skin, smooth(torso, 3), True)]
    p += [(skin, limb([(0.01, 0.5), (0.075, 0.28), (0.06, 0.06)], [0.085, 0.052, 0.034]), True)]  # the near leg, forward
    if woman:
        ch = [(-0.07, 0.82), (0.04, 0.828), (0.085, 0.765), (0.09, 0.7), (0.065, 0.6), (0.085, 0.46), (0.115, 0.26), (0.135, 0.045),
              (0.08, 0.04), (0.0, 0.055), (-0.08, 0.045), (-0.17, 0.065), (-0.215, 0.095), (-0.15, 0.2), (-0.105, 0.42), (-0.09, 0.6),
              (-0.088, 0.72)]
        p += [(robe, smooth(ch, 3), True)]
        p += folds([[(0.02, 0.58), (0.07, 0.3), (0.1, 0.06)], [(-0.02, 0.58), (-0.03, 0.3), (-0.06, 0.07)],
                    [(-0.05, 0.56), (-0.1, 0.3), (-0.16, 0.09)], [(0.045, 0.5), (0.085, 0.32), (0.11, 0.1)],
                    [(-0.06, 0.78), (-0.02, 0.68), (0.0, 0.62)], [(0.02, 0.8), (0.05, 0.7)]])
        p += [("red_paint" if robe != "red_paint" else "ochre", stroke([(-0.09, 0.615), (-0.01, 0.6), (0.068, 0.615)], 0.016), False)]
    else:
        him = [(-0.078, 0.8), (-0.035, 0.825), (0.03, 0.7), (0.068, 0.6), (0.075, 0.5), (0.11, 0.36), (0.125, 0.24), (0.04, 0.2),
               (-0.04, 0.23), (-0.12, 0.27), (-0.1, 0.45), (-0.088, 0.6)]
        p += [(robe, smooth(him, 3), True)]
        p += [(robe, smooth([(-0.075, 0.63), (-0.045, 0.62), (-0.055, 0.36), (-0.085, 0.28), (-0.105, 0.38)], 3), True)]  # its end
        p += folds([[(-0.05, 0.79), (0.0, 0.66), (0.05, 0.52)], [(-0.07, 0.7), (-0.02, 0.55), (0.06, 0.4), (0.1, 0.28)],
                    [(-0.08, 0.55), (-0.04, 0.42), (0.0, 0.3), (0.03, 0.22)], [(-0.1, 0.42), (-0.08, 0.3)]])
        p += [("black_paint", stroke([(0.0, 0.69), (0.045, 0.67), (0.072, 0.7)], 0.006), False)]  # the chest's line
    p += [(skin, smooth([(0.035, 0.0), (0.15, 0.0), (0.158, 0.014), (0.1, 0.032), (0.075, 0.065), (0.04, 0.065), (0.03, 0.03)], 2), True)]
    p += [(skin, limb([(-0.005, 0.825), (0.012, 0.885)], [0.048, 0.044]), True)]  # the neck
    p += head(0.018, 0.92, 0.063, skin, hair, woman=woman, band="red_paint" if woman else None, beard=beard)
    if load == "stone":  # the block on the near shoulder, the near arm bent up to steady it
        p += [("plaster", [(-0.09, 0.84), (0.09, 0.84), (0.09, 0.95), (-0.09, 0.95)], True)]
        p += [("black_paint", stroke([(-0.03, 0.845), (-0.03, 0.945)], 0.006), False)]  # its tooled face
        p += [(skin, limb([(0.0, 0.79), (0.075, 0.74), (0.06, 0.86)], [0.045, 0.035, 0.026]), True)]
        p += [(skin, ellipse(0.06, 0.875, 0.022, 0.016, 1.2), True)]
        return p
    if load == "jar":  # the water jar on the head, the near arm raised to its handle
        jar = [(-0.04, 0.985), (0.04, 0.985), (0.075, 1.03), (0.07, 1.09), (0.03, 1.12), (0.022, 1.15), (0.035, 1.16), (-0.035, 1.16),
               (-0.022, 1.15), (-0.03, 1.12), (-0.07, 1.09), (-0.075, 1.03)]
        p += [("red_paint", smooth(jar, 2), True)]
        p += [("black_paint", stroke([(-0.06, 1.06), (0.06, 1.06)], 0.008), False), ("black_paint", stroke([(-0.045, 1.1), (0.045, 1.1)], 0.006), False)]
        p += [(skin, limb([(0.0, 0.79), (0.085, 0.88), (0.07, 1.03)], [0.045, 0.035, 0.026]), True)]
        p += [(skin, ellipse(0.07, 1.045, 0.016, 0.022), True)]
        return p
    if load == "staff":  # the tall staff in the near hand, held a little forward
        p += [("ochre", stroke([(0.15, 0.0), (0.12, 1.02)], 0.014), False)]
        p += [(skin, limb([(0.0, 0.79), (0.07, 0.68), (0.135, 0.6)], [0.045, 0.035, 0.026]), True)]
        p += [(skin, ellipse(0.138, 0.6, 0.02, 0.026), True)]
        return p
    if carry:
        p += [(skin, limb([(0.0, 0.79), (0.11, 0.695), (0.22, 0.74)], [0.045, 0.035, 0.026]), True)]  # the near arm held out
        p += [(skin, ellipse(0.245, 0.75, 0.024, 0.015, 0.4), True)]
        if woman:
            p += [(robe, ellipse(0.025, 0.765, 0.05, 0.04, -0.6), True)]  # the sleeve
        p += wreath(0.27, 0.81, 0.045)
    return p


def recliner(skin, robe, hair="black_paint", beard=True, urn="ochre"):
    """A figure lying in a pediment's corner (a river's god): propped on the far elbow over an urn spilling water,
    the head towards +u, one knee drawn up, a mantle over the legs."""
    p = []
    p += [(urn, smooth([(-0.02, 0.0), (0.12, 0.0), (0.15, 0.05), (0.13, 0.11), (0.08, 0.13), (0.06, 0.15), (0.02, 0.14),
                        (-0.04, 0.1), (-0.05, 0.04)], 2), True)]  # the urn he leans on
    p += [("plaster", smooth([(0.13, 0.02), (0.22, 0.0), (0.35, 0.0), (0.3, 0.025), (0.18, 0.04)], 2), True)]  # its water
    p += [(skin, limb([(-0.04, 0.21), (-0.01, 0.12), (0.08, 0.14)], [0.042, 0.034, 0.026]), True)]  # the far arm on the urn
    torso = [(-0.085, 0.255), (0.02, 0.235), (0.035, 0.17), (-0.02, 0.12), (-0.18, 0.075), (-0.33, 0.045), (-0.43, 0.05),
             (-0.45, 0.125), (-0.37, 0.155), (-0.22, 0.205)]
    p += [(skin, smooth(torso, 3), True)]
    p += [(skin, limb([(-0.38, 0.06), (-0.62, 0.05), (-0.86, 0.03)], [0.08, 0.05, 0.032]), True)]  # the far leg stretched out
    p += [(skin, limb([(-0.37, 0.1), (-0.55, 0.22), (-0.75, 0.05)], [0.08, 0.05, 0.032]), True)]  # the near knee up
    for ax, ay in ((-0.86, 0.03), (-0.75, 0.05)):
        p += [(skin, smooth([(ax + 0.01, ay - 0.025), (ax - 0.09, ay - 0.03), (ax - 0.1, ay - 0.01), (ax - 0.03, ay + 0.02)], 2), True)]
    p += [(robe, smooth([(-0.29, 0.03), (-0.3, 0.13), (-0.42, 0.17), (-0.56, 0.245), (-0.66, 0.17), (-0.7, 0.03), (-0.5, 0.01)], 3), True)]
    p += folds([[(-0.33, 0.12), (-0.45, 0.1), (-0.6, 0.05)], [(-0.4, 0.16), (-0.5, 0.14), (-0.62, 0.1)], [(-0.53, 0.22), (-0.58, 0.12)]])
    p += [("black_paint", stroke([(-0.02, 0.2), (-0.06, 0.17), (-0.12, 0.17)], 0.005), False)]  # the chest's line
    p += [(skin, limb([(-0.02, 0.225), (0.025, 0.275)], [0.046, 0.042]), True)]  # the neck
    p += head(0.04, 0.31, 0.06, skin, hair, woman=False, beard=beard, tilt=0.1)
    p += [(skin, limb([(-0.07, 0.23), (-0.22, 0.17), (-0.43, 0.205)], [0.044, 0.034, 0.026]), True)]  # the near arm on his knee
    p += [(skin, ellipse(-0.45, 0.21, 0.022, 0.016), True)]
    return p


def kneeler(skin, robe, hair="black_paint", beard=False):
    """A mason kneeling towards +u in a pediment's corner, setting a squared stone on a course of the new wall
    with a mallet raised in the near hand: the far knee on the ground, the near knee up, a short tunic (exomis)
    leaving the near shoulder bare, the wall's stones before him."""
    p = []
    for k, (u0, v0) in enumerate(((0.1, 0.0), (0.26, 0.0), (0.42, 0.0), (0.18, 0.11), (0.34, 0.11))):  # the new wall
        p += [("plaster", [(u0, v0), (u0 + 0.155, v0), (u0 + 0.155, v0 + 0.105), (u0, v0 + 0.105)], True)]
    p += [("plaster", [(0.055, 0.25), (0.205, 0.25), (0.205, 0.345), (0.055, 0.345)], True)]  # the stone he sets
    p += [(skin, limb([(-0.17, 0.27), (-0.25, 0.04), (-0.42, 0.03)], [0.08, 0.05, 0.034]), True)]  # the far leg kneeling
    p += [(skin, smooth([(-0.42, 0.005), (-0.52, 0.0), (-0.53, 0.03), (-0.45, 0.05)], 2), True)]
    torso = [(-0.1, 0.62), (-0.01, 0.6), (0.04, 0.53), (0.05, 0.45), (0.02, 0.36), (-0.06, 0.26), (-0.19, 0.24), (-0.22, 0.33),
             (-0.19, 0.47), (-0.17, 0.57)]
    p += [(skin, smooth(torso, 3), True)]
    p += [(skin, limb([(-0.1, 0.3), (0.06, 0.4), (0.06, 0.08)], [0.08, 0.05, 0.034]), True)]  # the near knee up
    p += [(skin, smooth([(0.02, 0.0), (0.15, 0.0), (0.155, 0.015), (0.1, 0.03), (0.07, 0.07), (0.04, 0.065)], 2), True)]
    ex = [(-0.17, 0.5), (-0.1, 0.46), (0.02, 0.43), (0.06, 0.36), (0.09, 0.3), (0.03, 0.27), (-0.08, 0.24), (-0.24, 0.22),
          (-0.25, 0.33), (-0.2, 0.43)]
    p += [(robe, smooth(ex, 3), True)]
    p += folds([[(-0.15, 0.45), (-0.1, 0.35), (-0.05, 0.27)], [(-0.04, 0.42), (0.02, 0.33), (0.05, 0.29)], [(-0.2, 0.38), (-0.18, 0.27)]])
    p += [(skin, limb([(-0.08, 0.59), (0.02, 0.48), (0.07, 0.36)], [0.042, 0.033, 0.025]), True)]  # the far arm to the stone
    p += [(skin, ellipse(0.085, 0.345, 0.02, 0.026), True)]
    p += [(skin, limb([(-0.03, 0.665), (0.0, 0.715)], [0.046, 0.042]), True)]  # the neck
    p += head(0.03, 0.75, 0.06, skin, hair, woman=False, beard=beard, tilt=-0.15)
    p += [(skin, limb([(-0.07, 0.6), (-0.02, 0.76), (0.08, 0.86)], [0.044, 0.034, 0.026]), True)]  # the near arm raised
    p += [("ochre", stroke([(0.07, 0.84), (0.16, 0.97)], 0.014), False)]  # the mallet's handle
    p += [("ochre", ellipse(0.165, 0.985, 0.045, 0.028, 0.95, 12), True)]  # its head
    p += [(skin, ellipse(0.085, 0.865, 0.022, 0.018), True)]
    return p


def height(pieces):
    return max(v for _, poly, _ in pieces for _, v in poly)


def lay(b, pieces, u0, v0, s, mirror, y, top, edge=0.007, step=0.0006, at=0.004, stage=0.92):
    """Paint the pieces on the plane y (plot metres; the paint faces south, +y), the figure's sole at (u0, v0),
    scaled by s, mirrored when `mirror`; shrunk until every point lies under `top(u)` (the field's edge). Each
    piece a hair over the one before, its dark edge under it."""
    from bo_detail import t
    from mathutils import Vector
    from mathutils.geometry import tessellate_polygon
    sgn = -1.0 if mirror else 1.0
    for _ in range(40):  # fit under the field's sloping edges
        if all(v0 + s * v <= top(u0 + sgn * s * u) - 0.03 for _, poly, _ in pieces for u, v in poly):
            break
        s *= 0.97
    k = 0
    for part, poly, edged in pieces:
        shapes = ([("black_paint", grow(poly, edge / s))] if edged else []) + [(part, poly)]
        for pt, pl in shapes:
            pts = []
            for u, v in pl:
                q = (u0 + sgn * s * u, v0 + s * v)
                if not pts or abs(q[0] - pts[-1][0]) + abs(q[1] - pts[-1][1]) > 1e-5:
                    pts.append(q)
            if len(pts) > 2 and abs(pts[0][0] - pts[-1][0]) + abs(pts[0][1] - pts[-1][1]) < 1e-5:
                pts.pop()
            if len(pts) < 3:
                continue
            yy = y + at + step * k
            k += 1
            for tri in tessellate_polygon([[Vector((px, pz, 0.0)) for px, pz in pts]]):
                a_, b_, c_ = (pts[i] for i in tri)
                if (b_[0] - a_[0]) * (c_[1] - a_[1]) - (c_[0] - a_[0]) * (b_[1] - a_[1]) < 0:
                    b_, c_ = c_, b_  # counter-clockwise seen from the south: the face looks at the camera
                if abs((b_[0] - a_[0]) * (c_[1] - a_[1]) - (c_[0] - a_[0]) * (b_[1] - a_[1])) < 1e-9:
                    continue
                b.two_sided.update(b.poly([(t(p_[0]), t(yy), t(p_[1])) for p_ in (a_, b_, c_)], pt, stage=stage, tint=0.5))
    return s
