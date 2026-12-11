"""The people viewer (owner 2026-12-11: "oddzielna przeglądarka dla modeli" of people, apart from the building
catalogue): one artifact page with every walker that has a body (game/models, provenance `building: "walker"`),
its close and far views and its walk loop played as the game plays it (building.gdshader: two bones a vertex),
and the roster of the walkers still to make, read from docs/STYL-POSTACI.md ("Spis postaci").

Without a third argument the models go into the page itself (base64): one file, about 0.4 MB a figure. With
<files dir> they go next to the page as files (m/<model>.txt: base64 of the close view, far view and loop packed in one file,
written into that dir) and the page fetches them: 98 people are about 40 MB, over a page's 16 MB, so the published viewer uses
this and publishes the files with the page.

Use: python3 tools/people/build_viewer.py <repo> <out.html> [<files dir>]; then publish <out.html> (BUILD.md).
"""
import base64, json, re, shutil, struct, sys, os

R, OUT = sys.argv[1], sys.argv[2]
FILES = sys.argv[3] if len(sys.argv) > 3 else None
M = os.path.join(R, "game/models")
P = json.load(open(os.path.join(M, "provenance.json"), encoding="utf-8"))
boot = open(os.path.join(R, "game/scenes/boot.gd"), encoding="utf-8").read()
shader = open(os.path.join(R, "game/shaders/building.gdshader"), encoding="utf-8").read()
guide = open(os.path.join(R, "docs/STYL-POSTACI.md"), encoding="utf-8").read()


def gd_dict(name):
    m = re.search(r"const %s := \{([^}]*)\}" % name, boot)
    return {k: v for k, v in re.findall(r'"([^"]+)":\s*"?([^",}]+)"?', m.group(1))}


people = json.load(open(os.path.join(M, "people.json"), encoding="utf-8"))  # role -> its people (models.py)
block = shader[shader.index("const vec3 PALETTE["):]
block = block[:block.index(");")]
palette = [[float(x) for x in t] for t in re.findall(r"vec3\(([-\d.]+),\s*([-\d.]+),\s*([-\d.]+)\)", block)]

# The roster: the table rows of "Spis postaci" (| `id` | role | look | prop | clip | state |).
roster = []
sec = guide[guide.index("## 4. Spis postaci"):]
sec = sec[:sec.index("\n## ", 5)]
for row in sec.splitlines():
    cells = [c.strip() for c in row.strip().strip("|").split("|")]
    if len(cells) >= 6 and cells[0].startswith("`"):
        roster.append({"id": cells[0].strip("`"), "role": cells[1], "look": cells[2], "prop": cells[3],
                       "clip": cells[4], "state": cells[5]})


def tris(path):
    d = open(path, "rb").read()
    j = json.loads(d[20:20 + struct.unpack_from("<I", d, 12)[0]])
    return sum(j["accessors"][p["indices"]]["count"] // 3 for m in j["meshes"] for p in m["primitives"])


def b64(path):
    return base64.b64encode(open(path, "rb").read()).decode("ascii")


WEAR = {"chiton_short": "krótki chiton", "chiton_long": "długi chiton", "exomis": "exomis",
        "loincloth": "przepaska", "himation": "himation", "peplos": "peplos", "cuirass_hide": "skórzany pancerz",
        "cuirass_linen": "lniany pancerz", "apron_hide": "skórzany fartuch", "apron_linen": "lniany fartuch",
        "greaves": "nagolenniki", "leg_wraps": "owijacze"}
HEAD = {"straw_hat": "słomkowy kapelusz", "petasos": "petasos", "pilos": "pilos", "kerchief": "chusta",
        "wreath": "wieniec", "cap": "czapka", "helmet": "hełm", "helmet_crest": "hełm z grzebieniem"}
STATUS = {"poor": "ubogi", "common": "średniozamożny", "wealthy": "zamożny"}


def look(c):
    who = ("kobieta" if c["sex"] == "f" else "mężczyzna") + ", %d lat, %.2f m, %s" % (c["age"], c["height"],
                                                                                     STATUS[c["status"]])
    if c["sex"] == "f":
        who = who.replace("ubogi", "uboga").replace("średniozamożny", "średniozamożna").replace("zamożny", "zamożna")
    parts = [who, ", ".join(WEAR.get(w, w) for w in c["wear"])]
    if c["head"]:
        parts.append(HEAD.get(c["head"], c["head"]))
    if c["beard"]:
        parts.append("broda")
    parts.append("boso" if c["barefoot"] else "sandały")
    return "; ".join(parts)


def ship(model):
    """Packs the model's close view, far view and loop into FILES/m/<model>.txt (base64 of three little-endian
    uint32 lengths, then the three files) and gives the page the path: one file a figure keeps a publish under 255."""
    os.makedirs(os.path.join(FILES, "m"), exist_ok=True)
    parts = [open(os.path.join(M, model + suffix), "rb").read() for suffix in (".glb", "_lod1.glb", "_loop.bin")]
    with open(os.path.join(FILES, "m", model + ".txt"), "w", encoding="ascii") as out:  # base64: pages serve text
        out.write(base64.b64encode(struct.pack("<3I", *map(len, parts)) + b"".join(parts)).decode("ascii"))
    path = "m/" + model + ".txt"
    return {"glb": path + "#0", "far": path + "#1", "loop": path + "#2"}


figures = []
for walker, persons in people.items():
    r = next((x for x in roster if x["id"] == walker), {})
    for person in persons:
        model, c = person["model"], person["card"]
        f = os.path.join(M, model + ".glb")
        if not os.path.exists(f):
            continue
        loop = open(os.path.join(M, model + "_loop.bin"), "rb").read()
        frames, chunks, fps = struct.unpack_from("<iii", loop, 4)
        pv = P.get(model + ".glb", {})
        figures.append({"id": model, "walker": walker, "model": model, "role": "%s: %s" % (r.get("role", walker), c["name"]),
                        "look": look(c), "note": c["story"], "animation": pv.get("animation", ""),
                        "tris": tris(f), "tris_far": tris(os.path.join(M, model + "_lod1.glb")),
                        "frames": frames, "groups": chunks - 1, "fps": fps,
                        "cycle": person["cycle"], "stride": person["stride"],
                        "walk_frames": person.get("frames") or frames, "idle_at": person.get("idle_at", 0.0),
                        "idle": person.get("idle", 0.0), "idle_frames": person.get("idle_frames", 0),
                        "work_at": person.get("work_at", 0.0), "work": person.get("work", 0.0),
                        "work_frames": person.get("work_frames", 0),
                        **(ship(model) if FILES else {
                            "glb": b64(f), "far": b64(os.path.join(M, model + "_lod1.glb")),
                            "loop": base64.b64encode(loop).decode("ascii")})})

data = json.dumps({"files": bool(FILES), "figures": figures, "roster": roster, "palette": palette}, ensure_ascii=False).replace("</", "<\\/")
page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewer.template.html"), encoding="utf-8").read()
open(OUT, "w", encoding="utf-8").write(page.replace("/*PEOPLE*/", data))
print("%s: %d figures, %d in the roster, %.1f MB" % (OUT, len(figures), len(roster), os.path.getsize(OUT) / 1e6))
