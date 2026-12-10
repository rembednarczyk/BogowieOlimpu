#!/usr/bin/env python3
"""Guards for the building models (docs/ASSETY.md, R-017), without Blender:
  - every game/models/*.glb has a provenance entry, and every entry a file;
  - one mesh with one primitive (one draw call), with POSITION, NORMAL, TEXCOORD_0 (palette), TEXCOORD_1 (pivot)
    and COLOR_0 (the masks of the building's parameters);
  - the mesh lies on the ground inside its footprint from data/building_stats.json (x 0..w, z 0..h, y >= 0);
  - the palette of tools/blender/bo_asset.py matches PALETTE in game/shaders/building.gdshader, and so does
    PALETTE_SIZE (the UV slots); the shader reads every colour of it (B-029);
  - the shader's `soft` list (what tears and burns through) is the materials marked `tears` in bo_materials.py;
  - docs/STYL-BUDOWLI.md ch. 27 lists, for each building, every material its models use (from the models' palette
    UVs) and no other (B-036); `--write-materials` rewrites that table from the models;
  - triangles within the budget: the close view (LOD0) at most 120 000, the far view (LOD1) at most 5 000 (owner, 2026-11-28)
    (hundreds of houses at once on the phone, docs/07-TECHNOLOGIA.md).
Exit code 1 on any violation. Usage: python3 tools/checks/check_models.py [repo_root]
"""
import importlib.util
import json
import pathlib
import re
import struct
import sys

EPS = 1e-3
TRIS = {0: 120000, 1: 5000}  # a house's plot (2 x 2 tiles); a bigger building gets TRIS_PER_TILE per tile
TRIS_PER_TILE = {0: 30000, 1: 1250}
# Coast buildings whose model reaches over the water on its north side (the water side, core placement.cpp
# place_on_coast: that row is always water) and down to the water's face (boot.gd: water tiles 0.3 m under the
# ground): how far north and how far down, in tiles (2 m). The fishery's jetty and its moored boat (STYL ch. 25).
WATER_SIDE = {"fishery": (0.8, 0.25), "urchin_quay": (0.5, 0.25), "trireme_wharf": (0.625, 0.25), "frigate_wharf": (0.625, 0.25), "pier": (1.975, 0.25),  # the pier's mole (bo_pier.py); the urchin quay: its steps and rinsing basket
              "water_crossing": (0.0, 0.25), "bridge": (0.0, 0.25)}  # its piles and piers down to the water's bed (bo_crossing.py)


def glb_json(path):
    data = path.read_bytes()
    magic, _version, _length = struct.unpack_from("<III", data, 0)
    if magic != 0x46546C67:
        raise ValueError("not a glb")
    chunk_len, chunk_type = struct.unpack_from("<II", data, 12)
    if chunk_type != 0x4E4F534A:
        raise ValueError("first chunk is not JSON")
    return json.loads(data[20:20 + chunk_len])


def parts_used(path, names, size):
    """The palette parts a model's mesh uses (its UV0.x), by name."""
    data = path.read_bytes()
    n = struct.unpack("<I", data[12:16])[0]
    j = json.loads(data[20:20 + n])
    binoff = 20 + n + 8
    used = set()
    for m in j["meshes"]:
        for p in m["primitives"]:
            a = j["accessors"][p["attributes"]["TEXCOORD_0"]]
            bv = j["bufferViews"][a["bufferView"]]
            off = binoff + bv.get("byteOffset", 0) + a.get("byteOffset", 0)
            st = bv.get("byteStride", 8)
            for i in range(a["count"]):
                u = struct.unpack_from("<f", data, off + i * st)[0]
                used.add(names[min(int(u * size), len(names) - 1)])
    return used


def footprint(root, building, entry=None):
    if building in ("water_crossing", "bridge", "walker"):  # 1 x its length, one model per length (tools/blender/bo_crossing.py); a person on a 2 x 2 plot (bo_people.py)
        return tuple(entry["footprint"])
    if building == "common_housing":
        return 2, 2
    if building == "horse_ranch_enclosure":  # the ranch's 3x3 enclosure, its own model (tools/blender/bo_ranch.py)
        return 3, 3
    stats = {o["id"]: o for o in json.loads((root / "data" / "building_stats.json").read_text())}
    if stats[building]["size"].endswith("xn r"):  # boulevard, avenue: one model an ornament tile (bo_aesthetics.py)
        return 1, 1
    if stats[building]["size"] == "1xn":  # the wall: one model a tile (tools/blender/bo_walls.py)
        return 1, 1
    if stats[building]["size"] == "m":  # sheep, goats: one meadow tile (tools/blender/bo_asset.footprint)
        return 1, 1
    w, h = re.match(r"\s*(\d+)\s*x\s*(\d+)", stats[building]["size"].replace("×", "x")).groups()
    return int(w), int(h)  # the first "WxH" (tools/blender/bo_asset.footprint): "4×4+ 3×3" the horse ranch


def palette_blender(root):
    text = (root / "tools" / "blender" / "bo_asset.py").read_text()
    body = text[text.index("PALETTE = ["):text.index("]\nPALETTE_INDEX")]
    return re.findall(r'\("(\w+)", \(([\d., ]+)\)\)', body)


def palette_shader(root):
    text = (root / "game" / "shaders" / "building.gdshader").read_text()
    body = text[text.index("const vec3 PALETTE"):]
    body = body[:body.index(");")]
    return re.findall(r"vec3\(([\d., ]+)\),?\s*// (\w+)", body)


def duplicate_aliases(text):
    """Module aliases bound twice in tools/blender/models.py (B-041): the second import rebinds the name, so the
    first building's functions and its list of ruins quietly use the other module."""
    seen, out = {}, []
    for line in text.splitlines():
        m = re.match(r"import (\w+) as (\w+)\s*$", line)  # module level: an import inside a function is its own
        if m:
            mod, alias = m.groups()
            if alias in seen and seen[alias] != mod:
                out.append(f"tools/blender/models.py: alias {alias} names both {seen[alias]} and {mod} (B-041)")
            seen.setdefault(alias, mod)
    return out


def main():
    args = [a for a in sys.argv[1:] if a != "-v"]
    root = pathlib.Path(args[0] if args else ".")
    errors = []
    script = root / "tools" / "blender" / "models.py"
    if script.exists():
        errors += duplicate_aliases(script.read_text())
    models = root / "game" / "models"
    provenance = json.loads((models / "provenance.json").read_text())
    files = sorted(p.name for p in models.glob("*.glb"))
    sizes = []
    for name in files:
        if name not in provenance:
            errors.append(f"{name}: no provenance entry (R-017)")
    for name in provenance:
        if name not in files:
            errors.append(f"provenance.json: {name} has no file")
    for name in files:
        entry = provenance.get(name, {})
        g = glb_json(models / name)
        meshes = g.get("meshes", [])
        if len(meshes) != 1 or len(meshes[0]["primitives"]) != 1:
            errors.append(f"{name}: {len(meshes)} meshes; one mesh with one primitive (one draw call) expected")
            continue
        attrs = meshes[0]["primitives"][0]["attributes"]
        for a in ("POSITION", "NORMAL", "TEXCOORD_0", "TEXCOORD_1", "COLOR_0"):
            if a not in attrs:
                errors.append(f"{name}: no {a}")
        prim = meshes[0]["primitives"][0]
        tris = (g["accessors"][prim["indices"]]["count"] if "indices" in prim else g["accessors"][attrs["POSITION"]]["count"]) // 3
        lod = entry.get("lod", 0)
        sizes.append(f"{name} {tris}")
        fw, fh = entry.get("footprint", [2, 2])
        budget = max(TRIS[lod], TRIS_PER_TILE[lod] * fw * fh)
        if tris > budget:
            errors.append(f"{name}: {tris} triangles > {budget} for LOD{lod} ({fw}x{fh} tiles)")
        if "building" not in entry:
            continue
        w, h = footprint(root, entry["building"], entry)
        if name.startswith("column_arch"):  # the arch between two columns (STYL-BUDOWLI ch. 76): over two plots
            w, h = 2, 1
        acc = g["accessors"][attrs["POSITION"]]
        lo, hi = acc["min"], acc["max"]
        north, down = WATER_SIDE.get(entry["building"], (0.0, 0.0))
        if lo[0] < -EPS or lo[2] < -north - EPS or hi[0] > w + EPS or hi[2] > h + EPS or lo[1] < -down - EPS:
            errors.append(f"{name}: bounds {lo}..{hi} leave the {w}x{h} footprint or go under the ground")
        if entry.get("ruin"):  # its fall (tools/blender/bo_collapse.py) beside it: "BORU", frames, chunks, fps, rows
            fall = models / name.replace(".glb", ".bin")
            data = fall.read_bytes() if fall.exists() else b""
            if data[:4] != b"BORU":
                errors.append(f"{name}: no fall {fall.name} (BORU)")
            else:
                frames, chunks, _fps = struct.unpack_from("<iii", data, 4)
                if len(data) != 16 + frames * chunks * 48:
                    errors.append(f"{fall.name}: {len(data)} bytes, {frames} frames x {chunks} chunks expected")
        loop = models / name.replace(".glb", "_loop.bin")
        if loop.exists():  # a work loop (R-020, tools/blender/bo_loop.py): "BORU", frames, groups, fps, rows
            data = loop.read_bytes()
            frames, groups, _fps = struct.unpack_from("<iii", data, 4) if data[:4] == b"BORU" else (0, 0, 0)
            if data[:4] != b"BORU" or len(data) != 16 + frames * groups * 48 or frames < 2:
                errors.append(f"{loop.name}: not a work loop (BORU, {frames} frames x {groups} groups)")
        if entry.get("footprint") != [w, h]:
            errors.append(f"{name}: provenance footprint {entry.get('footprint')} is not {w}x{h}")
    pb = palette_blender(root)
    ps = palette_shader(root)
    size_b = re.search(r"^PALETTE_SIZE = (\d+)", (root / "tools" / "blender" / "bo_asset.py").read_text(), re.M)
    size_s = re.search(r"const int PALETTE_SIZE = (\d+);", (root / "game" / "shaders" / "building.gdshader").read_text())
    if not size_b or not size_s or size_b.group(1) != size_s.group(1):
        errors.append(f"PALETTE_SIZE differs: blender {size_b and size_b.group(1)} shader {size_s and size_s.group(1)}")
    elif len(pb) > int(size_b.group(1)):
        errors.append(f"{len(pb)} colours do not fit PALETTE_SIZE {size_b.group(1)}")
    # B-029: the shader read a part through a clamp to a fixed last index (46), so the colours added after it
    # came out black; the clamp must follow the palette's own length.
    shader = (root / "game" / "shaders" / "building.gdshader").read_text()
    for m in re.finditer(r"clamp\(int\(UV\.x \* float\(PALETTE_SIZE\)\), 0, (.+?)\);", shader):
        if m.group(1).strip() != "PALETTE.length() - 1":
            errors.append(f"building.gdshader clamps the palette part to {m.group(1).strip()}, not PALETTE.length() - 1")
    if [n for n, _ in pb] != [n for _, n in ps]:
        errors.append(f"palette names differ: blender {[n for n, _ in pb]} shader {[n for _, n in ps]}")
    else:
        for (n, cb), (cs, _) in zip(pb, ps):
            if [float(v) for v in cb.split(",")] != [float(v) for v in cs.split(",")]:
                errors.append(f"palette {n}: blender ({cb}) shader ({cs})")
    # Every material is written down (owner, 2026-11-29: "make sure all the materials are listed"): each line of
    # bo_materials.MATERIALS has its row in docs/STYL-BUDOWLI.md ch. 12, and no row names a material it lacks.
    style = (root / "docs" / "STYL-BUDOWLI.md").read_text()
    if "## 12." in style and "## 13." in style:
        ch12 = style[style.index("## 12."):style.index("## 13.")]
        listed = set(re.findall(r"^\| `(\w+)`", ch12, re.M))
        table = re.findall(r'^\s*"(\w+)": dict\(cls=', (root / "tools" / "blender" / "bo_materials.py").read_text(), re.M)
        for n in table:
            if n not in listed:
                errors.append(f"material {n}: no row in docs/STYL-BUDOWLI.md ch. 12")
        for n in sorted(listed - set(table)):
            errors.append(f"docs/STYL-BUDOWLI.md ch. 12 lists {n}, not in tools/blender/bo_materials.py")
    else:
        errors.append("docs/STYL-BUDOWLI.md: chapter 12 (materials) not found")
    # Every material of the palette has its line in the game's material table (R-019): thickness, density, class.
    spec = importlib.util.spec_from_file_location("bo_materials", root / "tools" / "blender" / "bo_materials.py")
    mats = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mats)
    for n, _ in pb:
        m = mats.MATERIALS.get(n)
        if m is None:
            errors.append(f"material {n}: no line in tools/blender/bo_materials.py (R-019)")
        elif m["cls"] not in mats.CLASSES or m["thickness"] < 0 or m["density"] <= 0:
            errors.append(f"material {n}: class {m['cls']}, thickness {m['thickness']}, density {m['density']}")
    for n in mats.MATERIALS:
        if n not in [x for x, _ in pb]:
            errors.append(f"material {n}: in bo_materials.py but not in the palette")
    # What tears and burns through (owner, 2026-11-29: the stalls' saffron and purple awnings did not): the shader's
    # `soft` list is the materials marked `tears`.
    names = [x for x, _ in pb]
    soft = re.search(r"bool soft = ((?:part == \d+(?: \|\| )?)+);", shader)
    want = sorted(i for i, x in enumerate(names) if mats.MATERIALS.get(x, {}).get("tears"))
    got = sorted(int(v) for v in re.findall(r"part == (\d+)", soft.group(1))) if soft else None
    if got != want:
        errors.append(f"building.gdshader soft = {got}, the materials that tear (bo_materials.py `tears`) are {want}")
    # Each building's materials written down (owner, 2026-11-29: "check back that every building has its materials"):
    # ch. 27 has a row per building with every material its close-view models use, read from their palette UVs.
    size = int(size_b.group(1)) if size_b else 64
    prov = json.loads((models / "provenance.json").read_text()) if (models / "provenance.json").exists() else {}
    by_building = {}
    for name in files:
        e = prov.get(name, {})
        if e.get("lod") != 0 or name.endswith("_ruin.glb"):
            continue
        by_building.setdefault(e.get("building", "?"), set()).update(parts_used(models / name, names, size))
    rows = ["| `%s` | %s |" % (bld, ", ".join("`%s`" % x for x in sorted(used))) for bld, used in sorted(by_building.items())]
    begin, end = "<!-- materials:begin -->", "<!-- materials:end -->"
    if "--write-materials" in sys.argv and begin in style:
        head = "| Budynek | Materiały (z modeli z bliska, wszystkie historie) |\n|---|---|\n"
        style = style[:style.index(begin) + len(begin)] + "\n" + head + "\n".join(rows) + "\n" + style[style.index(end):]
        (root / "docs" / "STYL-BUDOWLI.md").write_text(style)
    if begin in style and end in style:
        have = {r.split("|")[1].strip(): r for r in style[style.index(begin):style.index(end)].splitlines()
                if r.startswith("| `")}
        for r in rows:
            bld = r.split("|")[1].strip()
            if have.get(bld) != r:
                errors.append(f"docs/STYL-BUDOWLI.md ch. 27: {bld} uses {r.split('|')[2].strip()} (run check_models.py --write-materials)")
        for bld in sorted(set(have) - {r.split("|")[1].strip() for r in rows}):
            errors.append(f"docs/STYL-BUDOWLI.md ch. 27 lists {bld}, which has no model")
    else:
        errors.append("docs/STYL-BUDOWLI.md: chapter 27 (each building's materials) not found")
    if "-v" in sys.argv:
        print("\n".join(sizes))
    for e in errors:
        print(e)
    print(f"check_models: {len(files)} model(s), {len(errors)} violation(s)")
    return 1 if errors else 0


if __name__ == "__main__":
    sys.exit(main())
