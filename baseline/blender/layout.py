"""Where every room sits in the hill. One set of axes for the whole museum: x along the cut face, y into the hill, z up from the floor of the great hall. Metres."""
from math import pi, sin, cos
def arch(x0, x1, z0, spring, rise, n=40):
    c, w = (x0 + x1) / 2, (x1 - x0) / 2; return [(x0, z0), (x1, z0)] + [(c + w * cos(pi * k / n), spring + rise * sin(pi * k / n)) for k in range(n + 1)]
HALL = arch(-34, 34, 0, 22, 26, 64); GARDEN = arch(-84, -44, 0, 9, 14); LOST = arch(43, 61, 0, 25, 3, 24); GALLERY = arch(44, 68, 36, 72, 12); CHANGE = arch(-74, -52, 34, 42, 11); BED = arch(-40, -14, 57.5, 64.5, 9)
S0, S1, STEPS = (-11.0, 58.3), (30.0, 0), 230          # the long stair: foot, head, steps
BENCH = (12.0, 15.4)                                  # the landing with the bench, from x to x
RISE = .17; GOING = (S1[0] - S0[0] - (BENCH[1] - BENCH[0])) / STEPS
def stair(x): return S0[1] + max(0, min(x, BENCH[0]) - S0[0] + max(0, x - BENCH[1])) / GOING * RISE
TOP = stair(S1[0])                                    # 97.4: the doorstep on the hill
HOUSE = (52.0, 13.0)
def smooth(a, b, x): t = max(0, min(1, (x - a) / (b - a))); return t * t * (3 - 2 * t)
def ground(x, y=0.0):
    """the snow on top"""
    h = 80 + 17.2 * smooth(-95, 34, x) - 9 * smooth(70, 125, x) + 1.2 * sin(x * .11 + 1) * (1 - smooth(5, 26, x)) + .25 * sin(x * .5 + y * .3) + .5 * sin(y * .16 + x * .05)
    return h + .035 * y * smooth(20, 80, y) * 2 - .3 * (1 - smooth(0, 5, y))
