"""Work loops (rule R-020, owner 2026-11-28: "the crane does its work in a looped animation, carrying sacks; a
looped animation is a new rule for the buildings it fits"). A building's moving parts are tagged with a group
(Builder.loop); the model gives a function of time that returns each group's transform (Blender's frame); here
it is sampled at FPS over the loop and written as <model>_loop.bin, the same "BORU" file as a ruin's fall
(bo_collapse.py): frames x groups of 3 x 4 matrices in Godot's axes, group 0 still. building.gdshader plays it
in a loop while the building works (`working`), each building at its own point of the loop.
"""
import pathlib

from mathutils import Matrix

import bo_collapse as C

FPS = 24


def _shifted(m, d):
    """A group's transform about its rest place moved by d (Builder._wonk: the group moved whole by the swell)."""
    if not d:
        return m
    t = Matrix.Translation(d)
    return t @ m @ t.inverted()


def write(b, out_dir, name):
    seconds, fn = b.loop_anim
    frames = []
    groups = None
    for k in range(int(round(seconds * FPS))):
        pose = fn(k / FPS)
        groups = groups or sorted(pose)
        p = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
        frames.append([p @ _shifted(pose[g], getattr(b, "loop_shift", {}).get(g)) @ p.inverted()
                       for g in range(1, max(groups) + 1)])
    C._write_bin(pathlib.Path(out_dir) / (name + "_loop.bin"), frames, max(groups) + 1)


def check(b, step=1.0 / 8, eps=0.01, size=0.005):
    """A work loop's moving parts must not pass through what stands (owner, 2026-11-29: the well sweep's bucket went
    through the haystack): every `step` seconds each group's vertices, where the loop has them, against every prop's
    and solid's box (tiles, shrunk by `eps`); the boxes named in `b.loop_allow` are its own (the post a head turns
    on, the well a bucket dips into). A group shrunk to a point (hidden: a load gone in at a door, a stream not
    running) is not checked. Returns the problems, the first per group and box."""
    from mathutils import Vector
    groups = {}
    for f in b.bm.faces:
        a = f.loops[0][b.col][3]
        if abs(a - 0.25) < 0.05 or abs(a - 0.375) < 0.05:
            g = int(round(f.loops[0][b.pivot].uv[0]))
            for v in f.verts:
                groups.setdefault(g, {})[v] = v.co.copy()  # keyed by the vertex (its index may be stale)
    allow = set(getattr(b, "loop_allow", ()))
    boxes = [(n, o) for n, o in b.props if n not in allow] + [(n, o) for n, o, _ in b.solids if n not in allow]
    seconds, fn = b.loop_anim
    bad, seen = [], set()
    k = 0
    while k * step < seconds:
        tt = k * step
        pose = fn(tt)
        for g, verts in groups.items():
            m = pose.get(g)
            if m is None:
                continue
            pts = [m @ Vector(c) for c in verts.values()]
            lo = [min(p[i] for p in pts) for i in range(3)]
            hi = [max(p[i] for p in pts) for i in range(3)]
            if max(hi[i] - lo[i] for i in range(3)) < size:
                continue
            for name, o in boxes:
                if (g, name) in seen:
                    continue
                if hi[0] < o[0] or lo[0] > o[3] or -lo[1] < o[1] or -hi[1] > o[4] or hi[2] < o[2] or lo[2] > o[5]:
                    continue
                for p in pts:
                    if o[0] + eps < p.x < o[3] - eps and o[1] + eps < -p.y < o[4] - eps and o[2] + eps < p.z < o[5] - eps:
                        seen.add((g, name))
                        bad.append("%s: loop group %d at %.2f s goes into %s (%s m) at (%.2f, %.2f, %.2f) m" % (
                            b.name, g, tt, name, ", ".join("%.2f" % (c / 0.5) for c in o), p.x / 0.5, -p.y / 0.5,
                            p.z / 0.5))
                        break
        k += 1
    return bad
