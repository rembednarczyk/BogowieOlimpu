"""The people viewer (owner 2026-12-11: "oddzielna przeglądarka dla modeli" of people, apart from the building
catalogue): one artifact page with every walker that has a body (game/models, provenance `building: "walker"`),
its close and far views and its walk loop played as the game plays it (building.gdshader: two bones a vertex),
and the roster of the walkers still to make, read from docs/STYL-POSTACI.md ("Spis postaci").

The models go into the page itself (base64), so the page is one file: a figure is about 0.5 MB.

Use: python3 tools/people/build_viewer.py <repo> <out.html>; then publish <out.html> (BUILD.md).
"""
import base64, json, re, struct, sys, os

R, OUT = sys.argv[1], sys.argv[2]
M = os.path.join(R, "game/models")
P = json.load(open(os.path.join(M, "provenance.json"), encoding="utf-8"))
boot = open(os.path.join(R, "game/scenes/boot.gd"), encoding="utf-8").read()
shader = open(os.path.join(R, "game/shaders/building.gdshader"), encoding="utf-8").read()
guide = open(os.path.join(R, "docs/STYL-POSTACI.md"), encoding="utf-8").read()


def gd_dict(name):
    m = re.search(r"const %s := \{([^}]*)\}" % name, boot)
    return {k: v for k, v in re.findall(r'"([^"]+)":\s*"?([^",}]+)"?', m.group(1))}


walkers = gd_dict("PEOPLE_WALKERS")  # walker -> model
stride = {k: float(v) for k, v in gd_dict("WALKER_STRIDE").items()}
cycle = {k: float(v) for k, v in gd_dict("WALKER_CYCLE").items()}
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


figures = []
for walker, model in walkers.items():
    f = os.path.join(M, model + ".glb")
    if not os.path.exists(f):
        continue
    loop = open(os.path.join(M, model + "_loop.bin"), "rb").read()
    frames, chunks, fps = struct.unpack_from("<iii", loop, 4)
    pv = P.get(model + ".glb", {})
    r = next((x for x in roster if x["id"] == walker), {})
    figures.append({"id": walker, "model": model, "role": r.get("role", walker), "look": r.get("look", ""),
                    "note": pv.get("note", ""), "animation": pv.get("animation", ""),
                    "tris": tris(f), "tris_far": tris(os.path.join(M, model + "_lod1.glb")),
                    "frames": frames, "groups": chunks - 1, "fps": fps,
                    "cycle": cycle[model], "stride": stride[model],
                    "glb": b64(f), "far": b64(os.path.join(M, model + "_lod1.glb")),
                    "loop": base64.b64encode(loop).decode("ascii")})

data = json.dumps({"figures": figures, "roster": roster, "palette": palette}, ensure_ascii=False).replace("</", "<\\/")
page = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "viewer.template.html"), encoding="utf-8").read()
open(OUT, "w", encoding="utf-8").write(page.replace("/*PEOPLE*/", data))
print("%s: %d figures, %d in the roster, %.1f MB" % (OUT, len(figures), len(roster), os.path.getsize(OUT) / 1e6))
