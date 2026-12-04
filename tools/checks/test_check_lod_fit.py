"""Proof for B-042: the far-view check compares a story's finishing (phase 0.975-0.995) and leaves out only the
scaffold (phase 1.0) and conditional props. Fails with the old cut at phase 0.99.
Usage: python3 tools/checks/test_check_lod_fit.py
"""
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import check_lod_fit as F  # noqa: E402

phase = np.array([0.0, 0.5, 0.975, 0.985, 0.995, 1.0, 0.5, 0.997])
C = np.stack([phase, phase, phase, phase], axis=1)
U2 = np.array([[0.0, 0], [0.0, 0], [0.0, 0], [0.0, 0], [0.0, 0], [0.0, 0], [-2.0, 0], [0.0, 0]])  # 7th: a good; 8th: wild grass
k = F.kept(C, U2)
assert k[:5].all(), f"the finishing must be compared in both views (B-042): kept {k.tolist()}"
assert not k[5], "the scaffold (phase 1.0) must stay out"
assert not k[6], "a conditional prop (goods) must stay out"
assert not k[7], "wild grass (bo_asset.GROUND_COVER) is the close view only"
print("test_check_lod_fit: all passed")
