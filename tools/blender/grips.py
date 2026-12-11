"""Prints how each person holds its prop (bo_grips), without exporting: one Blender run builds the people of the
given roles (all without arguments) close up and prints a GRIP line per held piece, then a summary.

    BO_MIXAMO=... BO_QUATERNIUS=... blender -b --factory-startup --python tools/blender/grips.py -- [role ...]

With BO_GRIPS_JSON=<file> the records go to that file too; with BO_GRIPS_SHOTS=<dir> (under xvfb-run) each held piece
gets three close-ups of the hand at its worst frame (STYL-POSTACI ch. 6)."""

import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import bo_asset as A  # noqa: E402
import bo_people_gen as PG  # noqa: E402
import bo_person as PS  # noqa: E402

# Limits (STYL-POSTACI ch. 6 point 8): the hand off the thing, the thing through the hand, the grip point outside
# a handle, a handle the hand closes less than WRAP_MIN round. BASE: the count of each at the first measurement
# (2026-12-11, 98 people, 112 held pieces: 16, 39, 30, 37), then after the curled fingers and the props' handles
# through the fist (the same day, 104 pieces: only those riding a hand, or an open hand's), then the water
# bearer's hand kept on the jar (bo_people._reach); a ratchet: it only goes
# down, the run fails above it.
LIMITS = {"gap": 0.010, "depth": 0.015, "fist": 0.015}
WRAP_MIN = 200.0
BASE = {"gap": 0, "depth": 1, "fist": 0, "wrap": 0}

args = sys.argv[sys.argv.index("--") + 1:] if "--" in sys.argv else []
rows = []
for card in PG.cards():
    if args and card["role"] not in args and card["model"] not in args:
        continue
    b = A.Builder(card["model"], 2, 2, detail=True)
    PS.build(b, card)
    for rec in getattr(b, "grips", []):
        rows.append(dict(model=card["model"], prop=card["prop"], **rec))
        if os.environ.get("BO_GRIPS_SHOTS"):  # close-ups of each held piece (xvfb-run for the workbench)
            import bo_grips as G
            G.shot(b, rec, os.path.join(os.environ["BO_GRIPS_SHOTS"], "%s_%d" % (card["model"], rec["piece"])),
                   dist=float(os.environ.get("BO_GRIPS_DIST", "0.5")))
free = [(r["model"], r["prop"], r["side"]) for r in rows if r.get("task") == "free"]
for m, prop, side in free:  # a hand holding a piece has a task for it (bo_person.HANDS, STYL-POSTACI ch. 6 point 10)
    print("GRIPS FAIL %s: the %s hand holds %s with no task in bo_person.HANDS" % (m, side, prop))
count = {k: sum(r[k][0] > v for r in rows) for k, v in LIMITS.items()}
count["wrap"] = sum(r["wrap"][0] is not None and r["wrap"][0] < WRAP_MIN for r in rows)
print("GRIPS %d held pieces; gap > 10 mm: %d; depth > 15 mm: %d; fist > 15 mm: %d; wrap < %.0f deg: %d" % (
    len(rows), count["gap"], count["depth"], count["fist"], WRAP_MIN, count["wrap"]))
if os.environ.get("BO_GRIPS_JSON"):
    with open(os.environ["BO_GRIPS_JSON"], "w") as fh:
        json.dump(rows, fh, indent=1)
if free:
    sys.exit(1)
if not args:  # the whole set: the ratchet
    worse = {k: (count[k], BASE[k]) for k in BASE if count[k] > BASE[k]}
    if worse:
        print("GRIPS worse than the base (now, base): %s" % worse)
        sys.exit(1)
    if any(count[k] < BASE[k] for k in BASE):
        print("GRIPS better than the base: lower BASE in tools/blender/grips.py to %s" % count)
