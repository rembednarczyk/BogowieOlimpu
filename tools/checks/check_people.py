"""The people generator's guard (docs/STYL-POSTACI.md ch. 12, R-025): the cards of tools/blender/bo_people_gen.py
are deterministic, and the models in game/models were built from these very cards.

1. The golden hash: SHA-256 of all cards (bo_people_gen.digest()). It changes only by hand, with the reason in the
   commit (a new role, a changed pick, a new story line): a change here means every person may look different.
2. game/models/people.json holds, per walker role, the cards the models were built from; they must equal the
   generator's cards (else the models are stale: export them again, BUILD.md).

Use: python3 tools/checks/check_people.py <repo>
"""
import json
import os
import sys

GOLDEN = "c23621278a5c95ca974b6a2832aec95b342118b6f922abcba7914837f8bf58ec"  # 2026-12-11: 49 roles x 2 people

R = sys.argv[1] if len(sys.argv) > 1 else "."
sys.path.insert(0, os.path.join(R, "tools", "blender"))
import bo_people_gen as G  # noqa: E402

bad = []
got = G.digest()
if got != GOLDEN:
    bad.append("the cards' hash is %s, the golden one %s: a changed generator changes the people; set GOLDEN by "
               "hand with the reason and export the people again" % (got, GOLDEN))
people = json.load(open(os.path.join(R, "game", "models", "people.json"), encoding="utf-8"))
built = {p["model"]: p["card"] for ps in people.values() for p in ps}
for card in G.cards():
    if card["model"] not in built:
        bad.append("%s: no model (export it)" % card["model"])
    elif built[card["model"]] != card:
        bad.append("%s: built from another card (export it again)" % card["model"])
for m in built:
    if not os.path.exists(os.path.join(R, "game", "models", m + ".glb")):
        bad.append("%s: in people.json, no .glb" % m)
for line in bad:
    print("FAIL", line)
print("check_people: %d cards, %d violation(s)" % (len(G.cards()), len(bad)))
sys.exit(1 if bad else 0)
