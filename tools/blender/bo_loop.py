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


def write(b, out_dir, name):
    seconds, fn = b.loop_anim
    frames = []
    groups = None
    for k in range(int(round(seconds * FPS))):
        pose = fn(k / FPS)
        groups = groups or sorted(pose)
        p = Matrix(((1, 0, 0, 0), (0, 0, 1, 0), (0, -1, 0, 0), (0, 0, 0, 1)))
        frames.append([p @ pose[g] @ p.inverted() for g in range(1, max(groups) + 1)])
    C._write_bin(pathlib.Path(out_dir) / (name + "_loop.bin"), frames, max(groups) + 1)
