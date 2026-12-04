"""The far view (LOD1) must fit the close one (LOD0): the same outline from above and from both sides the game's
camera sees, so nothing goes missing, floats or moves when the view switches (owner, 2026-11-28: "check how all
buildings fit in the far view, nothing missing, nothing out of place"; docs/STYL-BUDOWLI.md ch. 4). Each model's
silhouettes are drawn at 4 cm a pixel; what the close view covers and the far one does not (missing) and the
reverse (excess), beyond 8 cm of give, is summed per view. A view over LIMIT m² fails.
Conditional props (goods, a granary's bins), wild grass (phase 0.997) and the scaffold (phase 1.0) are left out of both; the
finishing (a story's things, phase 0.975-0.995, bo_asset.Builder.finishing) is compared like the rest (B-042).
The ratchet (B-042): views over LIMIT on 2026-12-04 are listed in lod_fit_baseline.json with their area; such a
view may not grow beyond it, a view fixed must leave the list, and a view not on it may not go over LIMIT.
Usage: python3 tools/checks/check_lod_fit.py [root] [-v] [--write-baseline]   (SAVE=<dir> writes the maps)
"""
import glob
import json
import os
import pathlib
import struct
import sys

import numpy as np
from PIL import Image, ImageDraw

RES = 0.04  # m a pixel
LIMIT = 0.45  # m² missing or excess in one view (the ratchet: 0.31 the worst on 2026-11-28)
SCAFFOLD_PHASE = 0.999  # build phase (R of the vertex colour) from which a vertex is the scaffold (phase 1.0)
GROUND_COVER = (0.996, 0.998)  # wild grass and flowers (bo_asset.GROUND_COVER 0.997): the close view only
BASELINE = pathlib.Path(__file__).with_name("lod_fit_baseline.json")


def _grow(m, n):
    out = m.copy()
    for _ in range(n):
        g = out.copy()
        g[1:] |= out[:-1]
        g[:-1] |= out[1:]
        g[:, 1:] |= out[:, :-1]
        g[:, :-1] |= out[:, 1:]
        out = g
    return out


def acc(g, binb, i):
    a = g['accessors'][i]; bv = g['bufferViews'][a['bufferView']]
    n = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
    dt = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}[a['componentType']]
    off = bv.get('byteOffset',0) + a.get('byteOffset',0)
    arr = np.frombuffer(binb, dt, a['count']*n, off)
    if a.get('normalized'): arr = arr / float(np.iinfo(dt).max)
    return arr.reshape(-1, n) if n > 1 else arr
def load(path):
    d = open(path,'rb').read(); jl = struct.unpack_from('<I', d, 12)[0]; g = json.loads(d[20:20+jl])
    o = 20 + jl; bl = struct.unpack_from('<I', d, o)[0]; binb = d[o+8:o+8+bl]
    pr = g['meshes'][0]['primitives'][0]
    P = acc(g, binb, pr['attributes']['POSITION']) * 2.0  # tiles to metres
    C = acc(g, binb, pr['attributes']['COLOR_0'])
    U2 = acc(g, binb, pr['attributes']['TEXCOORD_1'])
    I = acc(g, binb, pr['indices']).reshape(-1, 3)
    keep = kept(C, U2)
    tri_ok = keep[I].all(axis=1)
    return P, I[tri_ok]
def kept(C, U2):
    """The vertices compared: not the scaffold, not wild grass, not a conditional prop (UV1 x below -0.5: goods,
    bins). The finishing (phase up to 0.995) stays in (B-042: the old 0.99 cut it out of both views)."""
    ground = (C[:, 0] > GROUND_COVER[0]) & (C[:, 0] < GROUND_COVER[1])
    return (C[:, 0] < SCAFFOLD_PHASE) & ~ground & (U2[:, 0] > -0.5)


VIEWS = {"top": np.array([0, -1, 0.0]), "front": np.array([-1, -0.9, -1.0]), "back": np.array([1, -0.9, 1.0])}
def basis(v):
    v = v / np.linalg.norm(v); up = np.array([0, 1.0, 0]) if abs(v[1]) < 0.99 else np.array([0, 0, 1.0])
    r = np.cross(up, v); r /= np.linalg.norm(r); u = np.cross(v, r); return r, u
def mask(P, I, view, box):
    r, u = basis(VIEWS[view]); X = P @ r; Y = P @ u
    x0, y0, w, h = box
    img = Image.new('1', (w, h), 0); d = ImageDraw.Draw(img)
    px = (X - x0) / RES; py = (Y - y0) / RES
    for a, b, c in I:
        d.polygon([(px[a], py[a]), (px[b], py[b]), (px[c], py[c])], fill=1)
    return np.array(img, bool)
def compare(root, name):
    P0, I0 = load(root / 'game' / 'models' / f'{name}.glb')
    P1, I1 = load(root / 'game' / 'models' / f'{name}_lod1.glb')
    out = []
    for view in VIEWS:
        r, u = basis(VIEWS[view])
        allp = np.vstack([P0, P1]); X = allp @ r; Y = allp @ u
        x0, y0 = X.min() - 0.1, Y.min() - 0.1
        box = (x0, y0, int((X.max() - x0 + 0.1) / RES), int((Y.max() - y0 + 0.1) / RES))
        m0, m1 = mask(P0, I0, view, box), mask(P1, I1, view, box)
        tol = 2  # 8 cm: the far view may be a little simpler
        miss = m0 & ~_grow(m1, tol)
        extra = m1 & ~_grow(m0, tol)
        out.append((view, round(miss.sum() * RES * RES, 2), round(extra.sum() * RES * RES, 2)))
        if os.environ.get("SAVE"):  # a map of it: grey both, red missing in the far view, blue only in the far view
            vis = np.zeros(m0.shape + (3,), np.uint8)
            vis[m0 & m1] = (200, 200, 200)
            vis[miss] = (230, 40, 40)
            vis[extra] = (40, 90, 230)
            Image.fromarray(vis).save(os.environ["SAVE"] + f"/fit_{name}_{view}.png")
    return out


def main():
    args = [a for a in sys.argv[1:] if not a.startswith("-")]
    root = pathlib.Path(args[0] if args else ".")
    names = sorted(os.path.basename(p)[:-9] for p in glob.glob(str(root / "game" / "models" / "*_lod1.glb")))
    base = json.loads(BASELINE.read_text()) if BASELINE.exists() else {}
    bad, over = [], {}
    worst = (0.0, "")
    for n in names:
        for view, miss, extra in compare(root, n):
            key, area = f"{n} {view}", max(miss, extra)
            if "-v" in sys.argv:
                print(f"{n:30s} {view:5s} missing {miss:5.2f} m2  excess {extra:5.2f} m2")
            if area > LIMIT:
                over[key] = area
                if key not in base:
                    bad.append(f"{key}: missing {miss} m2, excess {extra} m2 (limit {LIMIT})")
                elif area > base[key] + 0.01:
                    bad.append(f"{key}: {area} m2, grew over the baseline {base[key]} m2 (lod_fit_baseline.json)")
            else:
                worst = max(worst, (area, key))
    if "--write-baseline" in sys.argv:
        BASELINE.write_text(json.dumps(dict(sorted(over.items())), indent=1) + "\n")
        print(f"check_lod_fit: baseline written, {len(over)} view(s)")
        return
    for key in sorted(set(base) - set(over)):
        bad.append(f"{key}: within the limit now, remove it from lod_fit_baseline.json (the ratchet)")
    for line in bad:
        print(line)
    print(f"check_lod_fit: {len(names)} far views, worst {worst[0]} m2 ({worst[1]}) outside the baseline, "
          f"{len(over)} on the baseline, {len(bad)} violation(s)")
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
