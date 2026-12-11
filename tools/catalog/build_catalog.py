"""The building catalogue (owner 2026-12-05): one artifact page per volume, each building with its close view, far view,
ruin with its fall and work loop, and the goods it shows when full, read from the model.

A volume holds at most what one artifact version takes (256 MB, 511 files; kept here at 240 MB and 500 files). The
volumes are listed in parts.json: a building already in a volume stays there; a new building goes to the last volume
while it fits, otherwise a new volume starts (owner: "dodaj kolejny jeśli poprzedni już się wypełnił").

Use: python3 tools/catalog/build_catalog.py <repo> <out>; then publish <out>/partN/index.html with its models/ (BUILD.md).
"""
import collections, gzip, json, os, shutil, struct, sys
import numpy as np
R = sys.argv[1]; OUT = sys.argv[2]
STAGE = os.path.join(OUT, "stage"); os.makedirs(STAGE, exist_ok=True)
M = os.path.join(R, "game/models")
P = json.load(open(os.path.join(M, "provenance.json")))
B = {b["id"]: b for b in json.load(open(os.path.join(R, "data/buildings.json")))}
H = {h["level"]: h for h in json.load(open(os.path.join(R, "data/housing.json"))) if h.get("class") == "common"}
groups = collections.OrderedDict()
for k, v in P.items():
    if v.get("building") == "walker":  # people have their own viewer (tools/people, docs/STYL-POSTACI.md)
        continue
    if v.get("lod") == 0 and not v.get("ruin"):
        groups.setdefault(v["building"], []).append(k[:-4])
PICK = {"wall": "wall_straight_new", "tower": "tower_new", "gatehouse": "gatehouse_new",
        "elite_housing": "elite_housing_4_merchant", "hippodrome": "hippodrome_corner"}
TABS = {"population": "Mieszkanie", "husbandry": "Rolnictwo i hodowla", "industry": "Przemysł",
        "distribution": "Handel i magazyny", "hygiene_safety": "Zdrowie i porządek", "administration": "Administracja i drogi",
        "culture": "Kultura", "science": "Nauka", "military": "Wojsko", "aesthetics": "Ozdoby", "mythology": "Mitologia",
        "general": "Ogólne"}
ORDER = list(TABS)

def glb(path):
    d = open(path, "rb").read(); jl = struct.unpack_from("<I", d, 12)[0]; g = json.loads(d[20:20 + jl])
    o = 20 + jl; bl = struct.unpack_from("<I", d, o)[0]; return g, d[o + 8:o + 8 + bl]

def acc(g, b, i):
    a = g["accessors"][i]; bv = g["bufferViews"][a["bufferView"]]
    n = {"SCALAR": 1, "VEC2": 2, "VEC3": 3, "VEC4": 4}[a["type"]]
    dt = {5126: np.float32, 5123: np.uint16, 5121: np.uint8, 5125: np.uint32}[a["componentType"]]
    arr = np.frombuffer(b, dt, a["count"] * n, bv.get("byteOffset", 0) + a.get("byteOffset", 0))
    return arr.reshape(-1, n) if n > 1 else arr

def store_full(path):
    """The four packed slot values (uStore) with each store slot holding the good most of its props want, at the
    most loads they show: the building full (the shader's slot code -uv2.x - 1000 = slot*1000 + good*10 + load)."""
    g, b = glb(path)
    pr = g["meshes"][0]["primitives"][0]
    if "TEXCOORD_1" not in pr["attributes"]:
        return None
    u = acc(g, b, pr["attributes"]["TEXCOORD_1"])[:, 0]
    codes = np.unique(np.floor(-u[u < -999.5] + 0.5).astype(int) - 1000)
    if not len(codes):
        return None
    want = collections.defaultdict(collections.Counter); most = collections.defaultdict(int)
    for c in codes:
        c = int(c); slot, food, load = c // 1000, (c % 1000) // 10, c % 10
        if food != 99: want[slot][food] += 1
        most[slot] = max(most[slot], load)
    packed = [0, 0, 0, 0]
    for slot in sorted(most):
        if slot > 7: continue
        food = want[slot].most_common(1)[0][0] if want[slot] else 0
        packed[slot // 2] += ((food + 1) * 5 + min(most[slot], 4)) * (256 if slot % 2 else 1)
    return packed

def pack(src, dst):
    data = open(src, "rb").read()
    open(os.path.join(STAGE, dst + ".gz.wasm"), "wb").write(gzip.compress(data, 9, mtime=0))

def fall_half(src, dst):
    """A ruin's fall at half its frame rate in half floats ("BORH"; the page widens them back): the catalogue's size."""
    d = open(src, "rb").read()
    fr, ch, fps = struct.unpack_from("<iii", d, 4)
    a = np.frombuffer(d, np.float32, fr * ch * 12, 16).reshape(fr, ch * 12)
    keep = list(range(0, fr, 2))
    if keep[-1] != fr - 1: keep.append(fr - 1)  # the rubble at rest stays the last frame
    a = a[keep].astype(np.float16)
    out = b"BORH" + struct.pack("<iii", len(keep), ch, max(fps // 2, 1)) + a.tobytes()
    open(os.path.join(STAGE, dst + ".gz.wasm"), "wb").write(gzip.compress(out, 9, mtime=0))

entries = []
def add(eid, rep, name, tab, variants):
    f = os.path.join(M, rep + ".glb")
    if not os.path.exists(f): return
    pv = P[rep + ".glb"]
    e = {"id": eid, "model": rep, "name": name, "tab": tab, "note": pv.get("note", ""), "size": pv.get("footprint"),
         "variants": variants}
    pack(f, rep)
    if os.path.exists(os.path.join(M, rep + "_lod1.glb")): pack(os.path.join(M, rep + "_lod1.glb"), rep + "_lod1"); e["far"] = True
    if os.path.exists(os.path.join(M, rep + "_ruin.glb")) and os.path.exists(os.path.join(M, rep + "_ruin.bin")):
        pack(os.path.join(M, rep + "_ruin.glb"), rep + "_ruin"); fall_half(os.path.join(M, rep + "_ruin.bin"), rep + "_ruin_fall"); e["ruin"] = True
    if os.path.exists(os.path.join(M, rep + "_loop.bin")):
        pack(os.path.join(M, rep + "_loop.bin"), rep + "_loop"); e["loop"] = True
    s = store_full(f)
    if s: e["store"] = s
    entries.append(e)

for b, ns in groups.items():
    if b == "common_housing":
        for lv in range(1, 8):
            add("common_housing_%d" % lv, "common_housing_%d" % lv, "dom zwykły, poziom %d: %s" % (lv, H[lv]["name_pl"]),
                "population", sum(1 for n in ns if n.startswith("common_housing_%d" % lv) and n != "common_housing_5_bold"))
        continue
    rep = PICK.get(b) or (b if b in ns else sorted(ns)[0])
    meta = B.get(b, {})
    name = meta.get("name_pl") or {"horse_ranch_enclosure": "wybieg stadniny"}.get(b, b)
    tab = meta.get("tab") or ("military" if b == "horse_ranch_enclosure" else "general")
    add(b, rep, name, tab, len(ns))
entries.sort(key=lambda e: (ORDER.index(e["tab"]), e["id"] if e["tab"] == "population" else e["name"]))

# Files of each entry and their size.
# A file over CHUNK goes up in pieces (an artifact takes at most 15 MB per binary file): <name>.gz.wasm holds the first
# piece, <name>.pK.gz.wasm the rest; the page joins them (CAT.split: file -> number of pieces).
CHUNK = 14_000_000
split = {}
for f in sorted(os.listdir(STAGE)):
    if not f.endswith(".gz.wasm") or ".p" in f[:-8].rsplit("_", 1)[-1]: continue
    d = open(os.path.join(STAGE, f), "rb").read()
    if len(d) <= CHUNK: continue
    pieces = [d[i:i + CHUNK] for i in range(0, len(d), CHUNK)]
    for k, piece in enumerate(pieces):
        open(os.path.join(STAGE, f if k == 0 else f[:-8] + ".p%d.gz.wasm" % k), "wb").write(piece)
    split[f] = len(pieces)
def files_of(e):
    fs = [e["model"]] + [e["model"] + s for s, k in (("_lod1", "far"), ("_ruin", "ruin"), ("_ruin_fall", "ruin"), ("_loop", "loop")) if e.get(k)]
    return [f + ".gz.wasm" for f in fs] + [f + ".p%d.gz.wasm" % k for f in fs for k in range(1, split.get(f + ".gz.wasm", 1))]
size = {e["id"]: sum(os.path.getsize(os.path.join(STAGE, f)) for f in files_of(e)) for e in entries}

# Volumes: earlier placements stay, new buildings fill the last volume, then a new one.
HERE = os.path.dirname(os.path.abspath(__file__))
REG = os.environ.get("BO_CATALOG_PARTS") or os.path.join(HERE, "parts.json")  # another registry: a dry run
parts = json.load(open(REG, encoding="utf-8")) if os.path.exists(REG) else []
placed = {i: k for k, p in enumerate(parts) for i in p["ids"]}
LIMIT_BYTES, LIMIT_FILES = float(os.environ.get("BO_CATALOG_MB", 240)) * 1e6, 500  # one artifact version: 256 MB, 511 files (index.html counts too)
def load(k):
    ids = [i for i in parts[k]["ids"] if i in size]
    return sum(size[i] for i in ids), sum(len(files_of(next(e for e in entries if e["id"] == i))) for i in ids)
for e in entries:
    if e["id"] in placed: continue
    if not parts:
        parts.append({"title": "budynki 1", "url": "", "ids": []})
    b, n = load(len(parts) - 1)
    if b + size[e["id"]] > LIMIT_BYTES or n + len(files_of(e)) > LIMIT_FILES:
        parts.append({"title": "budynki %d" % (len(parts) + 1), "url": "", "ids": []})
        print("new volume", len(parts), "from", e["id"])
    parts[-1]["ids"].append(e["id"]); placed[e["id"]] = len(parts) - 1
json.dump(parts, open(REG, "w", encoding="utf-8"), ensure_ascii=False, indent=1)

template = open(os.path.join(HERE, "index.template.html"), encoding="utf-8").read()
links = [{"title": p["title"], "url": p["url"]} for p in parts]
for k, p in enumerate(parts):
    d = os.path.join(OUT, "part%d" % (k + 1)); os.makedirs(os.path.join(d, "models"), exist_ok=True)
    mine = [e for e in entries if placed[e["id"]] == k]
    for e in mine:
        for f in files_of(e): shutil.copyfile(os.path.join(STAGE, f), os.path.join(d, "models", f))
    mine_split = {f: n for f, n in split.items() if any(f in files_of(e) for e in mine)}
    data = json.dumps({"tabs": TABS, "entries": mine, "part": k, "parts": links, "split": mine_split}, ensure_ascii=False).replace("</", "<\\/")
    page = template.replace("/*CATALOG*/", data)
    if len(parts) > 1:
        page = page.replace("<title>Katalog budynków</title>", "<title>Katalog budynków %d</title>" % (k + 1), 1)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page)
    b, n = load(k)
    if b > 256e6 or n + 1 > 511:
        print("WARNING part%d is over one artifact version (256 MB, 511 files): move its newest buildings to a new volume in parts.json" % (k + 1))
    print("part%d: %d buildings, %d files, %.0f MB%s" % (k + 1, len(mine), n + 1, b / 1e6, "" if p["url"] else " (not published yet)"))
