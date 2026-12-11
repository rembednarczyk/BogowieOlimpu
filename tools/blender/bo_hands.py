"""The hand's anatomy for the people generator (STYL-POSTACI ch. 6 point 10, owner 2026-12-11: "do generatora modeli
dodaj prawidłową fizjonomię człowieka - jak poprawnie trzyma przedmioty", then "zastanów się jak człowiek opiera
dłoń i trzyma dzban, po co człowiekowi dłoń").

A hand is placed for a task: what it has to do with the thing. The task picks the grasp, the grasp the fingers'
bend and where the thing sits in the hand. Wzorzec: the two prehensile patterns of the hand, power and precision
(J. R. Napier 1956, "The prehensile movements of the human hand", J. Bone Joint Surg. 38-B), and the grasp
taxonomy that splits them by task and object (M. R. Cutkosky 1989, "On grasp choice, grasp models, and the design
of hands for manufacturing tasks", IEEE Trans. Robotics and Automation 5(3)); the hook grip and the flat hand from
the same taxonomy (S-018). No data from the reference game.

Tasks (TASKS): the purpose decides, never the look of the thing.
- wield: a tool or a weapon moved by the hand, force along and across the handle: the power grip, the handle
  across the palm, the four fingers round it, the thumb closing over them.
- carry: a weight hanging from the hand (a basket, a jar on a cord, a bundle): the hook grip, the bail on the
  bent fingers past the palm, the thumb out of it; the arm hangs straight, the weight under the shoulder.
- steady: a thing that something else carries (a jar on the head, a basket on the hip, a disc against the leg):
  the hand lies on it, the palm and the fingers along its surface, bent to its curvature, on the side it would
  tip to; the hand keeps it from falling, it does not take its weight.
- present: a thing shown or offered (a bowl, writing tablets): the open hand under it, the weight on the palm.
- free: nothing to do: the hand relaxed, a little bent, swinging with the walk.
"""
import math

# Finger lengths of the Quaternius UBC hand (mm, bone head to tail, measured 2026-12-11, sp_fit): the middle
# finger's three phalanges and the thumb's three bones; the joints' half thickness under the bones.
PHALANX = (37.5, 30.1, 30.5)
THUMB = (39.5, 35.5, 34.6)
PAD = 8.5  # mm: from a finger's bones to its skin on the palm's side (fits the fist round 16 mm, below)
LIMIT = (90.0, 110.0, 80.0)  # degrees: the knuckle (MCP), the middle (PIP) and the end joint (DIP) at most

TASKS = {"wield": "power", "carry": "hook", "steady": "support", "present": "palm", "free": "relaxed"}

# The grasps: the bend of the four fingers' joints (MCP, PIP, DIP) and of the thumb's three, in degrees; the
# middle of what the hand holds from the hand's joint (m: along the forearm, down at the rest pose; the side
# offset is the same 20 mm towards the middle finger), its radius (m); fitted by sp_fit 2026-12-11 against a
# cylinder through that middle: the widest arc of skin round it with less than 1.5 mm of skin inside.
GRASPS = {
    # a handle of 16 mm radius across the palm: 296 degrees of skin round it
    "power": {"fingers": (50.0, 60.0, 40.0), "thumb": (10.0, 25.0, 20.0), "along": 0.094, "down": 0.037,
              "radius": 0.016},
    # a bail of 8 mm radius in the bent fingers 17 mm past the knuckles: 278 degrees
    "hook": {"fingers": (25.0, 100.0, 70.0), "thumb": (0.0, 5.0, 5.0), "along": 0.133, "down": 0.034,
             "radius": 0.008},
    "palm": {"fingers": (0.0, 0.0, 0.0), "thumb": (0.0, 0.0, 0.0)},
    "relaxed": {"fingers": (15.0, 20.0, 12.0), "thumb": (0.0, 5.0, 5.0)},
}
CLOSED = ("power", "hook")  # the grasps that close round the thing: their fist and wrap are measured (bo_grips)


def conform(radius):
    """The fingers' and the thumb's bend lying on a surface of `radius` metres (the support grasp): each phalanx a
    chord of the circle its skin touches, each joint turned half the arcs of the two bones it joins."""
    def chain(lengths, half=1.0):
        rho = radius * 1000.0 + PAD
        arc = [2.0 * math.degrees(math.asin(min(1.0, l / (2.0 * rho)))) for l in lengths]
        bends = (arc[0] / 2.0, (arc[0] + arc[1]) / 2.0, (arc[1] + arc[2]) / 2.0)
        return tuple(round(min(m, b * half), 1) for b, m in zip(bends, LIMIT))
    return chain(PHALANX), chain(THUMB, 0.5)  # the thumb spread beside the fingers, half as bent


def grasp(task, radius=None):
    """(grasp, fingers, thumb) for a hand's task; radius: the curvature (m) of what a steadying hand lies on."""
    g = TASKS[task]
    if g == "support":
        fingers, thumb = conform(radius or 0.15)
        return g, fingers, thumb
    return g, GRASPS[g]["fingers"], GRASPS[g]["thumb"]


def middle(task):
    """The middle of what the hand holds, (along, down) from the hand's joint (m, the male hand; the female hand
    0.92 of it); the power grip's for the tasks that hold nothing in the fingers."""
    g = GRASPS.get(TASKS[task]) or GRASPS["power"]
    return g.get("along", GRASPS["power"]["along"]), g.get("down", GRASPS["power"]["down"])
