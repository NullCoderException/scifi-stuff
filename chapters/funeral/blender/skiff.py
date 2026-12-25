"""The boat Hollis goes home in, seen from the seat, and the same boat small enough to have thousands of."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
r = Room('skiff', ['sky', 'lamp'], 61)
L, B = 6.4, 1.05
def shell(u, v, out=0, NS=8):          # u bow-ward, v across; seat at the origin, bow towards +y
    t = u * 2 - 1; w = B * (1 - max(0, t) ** 2.4) ** .7 * (1 - .22 * max(0, -t) ** 3); keel = -.42 + .34 * max(0, t) ** 4; sheer = .34 + .24 * max(0, t) ** 2; a = v * 2 - 1; s = abs(a); lap = ((s * NS) % 1) * .02
    return (math.copysign(w * sin(s * pi / 2) ** .8 + lap + out, a) if w > .002 else 0, 1.7 + t * L / 2 * (1 + .04 * s), keel + (sheer - keel) * (1 - cos(s * pi / 2)) ** .85 + out * .3)
with r.to('B', 2.2):
    r.grid(lambda u, v: shell(u, v, .016), 60, 64, 'oak', '#c9a67a', uv=lambda u, v: (v * 2.6, u * L), angle=.3); r.grid(lambda u, v: shell(u, v), 60, 64, 'oak', '#dcbc8e', uv=lambda u, v: (v * 2.6, u * L), angle=.3, flip=True)
    for s in (0, 1): r.tube([Vector(shell(i / 60, s, .012)) + Vector((0, 0, .02)) for i in range(61)], .034, 'oak', '#8a5a36', n=10)
    for i in range(1, 17): u = i / 17; r.tube([Vector(shell(u, k / 24, -.016)) + Vector((0, 0, .014)) for k in range(1, 24)], .017, 'oak', '#c49a6a', n=6)
    for y, w in ((-.35, 1.9), (1.25, 2.0), (2.9, 1.74)): r.box((0, y, .06), (w, .30, .035), 'oak', '#d2ac78', .008, grain='long')
    for x in (-.3, -.15, 0, .15, .3): r.box((x, 1.3, -.335), (.135, 4.4, .02), 'oak', '#b8946a', .004, grain='long')
    p = Vector(shell(.999, .5)); r.tube([(0, 4.92, -.10), (0, 5.02, .30), (0, 5.0, .78)], .05, 'oak', '#8a5a36', n=10)
    r.lathe([(0, 0), (.09, 0), (.09, .02), (.035, .05), (.03, .62), (.05, .64), (0, .66)], 'brass', n=22) if 0 else None
    with r.at(T(.62, .55, -.32)): r.lathe([(0, 0), (.10, 0), (.10, .02), (.035, .05), (.03, .72), (.05, .74), (0, .76)], 'brass', n=22); 
    with r.at(T(.62, .55, .44), Rot(.55, 'X')): r.tube([(.14 * cos(a), .14 * sin(a), .02) for a in [6.283 * k / 40 for k in range(40)]], .012, 'walnut', '#d09a70', closed=True, n=10); [r.tube([(0, 0, .02), (.14 * cos(a), .14 * sin(a), .02)], .006, 'brass', n=6) for a in [k * 6.283 / 6 for k in range(6)]]; r.lathe([(0, 0), (.025, 0), (.02, .04), (0, .042)], 'brass', n=16)
    for s in (-1, 1): r.tube([(s * .74, -.7, .28), (s * .80, 2.3, .33)], .020, 'oak', '#e0c490', n=8); r.box((s * .81, 2.75, .335), (.13, .9, .016), 'oak', '#e0c490', .006, grain='long')
    # name board inside the bow
    with r.at(T(0, 4.05, .40), Rot(-.2, 'X')): r.box((0, 0, 0), (.62, .03, .13), 'oak', '#e8d2a8', .008); r.tube([(-.24, -.016, 0), (-.24, -.016, 0.001)], .0, 'soot') if 0 else None
    with r.at(T(0, 4.032, .365), Rot(-.2, 'X')): r.text('BOAT 1', .088, 'soot', '#2a2a26', .003)
# the canopy: brass hoops with nothing you can see between them
CZ = lambda u: 1.12 + .10 * sin(pi * u)
def hoop(u): a = Vector(shell(u, 1)); w = a.x; return [(w * cos(pi * k / 28), a.y, a.z + (CZ(u) * (1 - max(0, u * 2 - 1) ** 3 * .75)) * sin(pi * k / 28) ** .8) for k in range(29)]
with r.to('B', 1.5):
    for u in (.06, .24, .42, .60, .78, .92): r.tube(hoop(u), .016, 'brass', n=8, caps=False)
    for k in (7, 14, 21): r.tube([Vector(hoop(.06 + .86 * i / 30)[k]) for i in range(31)], .013, 'brass', n=8)
LAMP = (-.42, 1.25, .078)
with r.at(T(.36, 1.25, .078), Rot(.12)), r.part('folded'):
    for k in range(4): r.grid(lambda u, v, k=k: ((lambda a, b: ((.17 - .008 * k) * math.copysign(abs(cos(a)) ** .35, cos(a)) * b, (.12 - .004 * k) * math.copysign(abs(sin(a)) ** .35, sin(a)) * b, .012 + k * .030 + .013 * (1 - b ** 4)))(6.283 * u, 1 - v)), 28, 8, 'cloth', '#3a68b4', closed_u=True, flip=True)
    for k in range(3): r.tube([(-.05 + .05 * k, -.03, .121), (-.02 + .05 * k, -.028, .124)], .006, 'walnut', '#e8c08c', n=7)
    r.plate([(.03, .02), (.10, .02), (.10, .09), (.03, .09)], [], .001, 'paper', '#e8cf9c') if 0 else r.box((.07, .04, .1225), (.07, .05, .0015), 'paper', '#e8cf9c', 0, rot=.3)
# ---- the boat from outside, light enough to repeat
with r.part('far'):
    r.grid(lambda u, v: shell(u, v, .016, 1e-6), 12, 10, 'oak', '#c9a67a', uv=lambda u, v: (v * 2.6, u * L)); r.grid(lambda u, v: shell(u, v, 0, 1e-6), 12, 10, 'oak', '#dcbc8e', uv=lambda u, v: (v * 2.6, u * L), flip=True)
    for s in (0, 1): r.tube([Vector(shell(i / 12, s)) + Vector((0, 0, .02)) for i in range(13)], .05, 'oak', '#8a5a36', n=4, caps=False)
    for u in (.06, .35, .64, .92): r.tube([hoop(u)[k] for k in range(0, 29, 4)], .022, 'brass', n=3, caps=False)
    r.tube([Vector(hoop(.06 + .86 * i / 8)[14]) for i in range(9)], .02, 'brass', n=3, caps=False)
    for y, w in ((-.35, 1.9), (1.25, 2.0)): r.box((0, y, .06), (w, .30, .035), 'oak', '#d2ac78', 0)
    for x, y, c, h in ((-.35, -.35, '#4a5a7a', 1), (.36, -.30, '#8a5a4a', .94), (.1, 1.25, '#5a6a4a', .72)):       # whoever came
        with r.at(T(x, y, .08)): r.lathe([(.20, 0), (.22, .1), (.19, .38 * h), (.09, .50 * h), (0, .52 * h)], 'cloth', c, n=8); r.lathe([(0, .50 * h), (.085, .56 * h), (.10, .65 * h), (.07, .74 * h), (0, .77 * h)], 'cloth', '#b08a70', n=8)
r.light('SUN', 'sky', (0, 0, 9), 2.2, '#fff0dc', aim=(5, 7, 6.6), angle=.02); r.light('AREA', 'sky', (0, 8, -7), 380, '#86b4ff', 12, aim=(0, 1, 0)); r.light('AREA', 'sky', (2, -6, 6), 60, '#86a8e0', 8, aim=(0, 1, 0))
r.light('POINT', 'lamp', (LAMP[0], LAMP[1], LAMP[2] + .125), 9, kelvin(2700), .02)
r.probe((0, 1.2, .8), (-2, -2, -1), (2, 5, 2)); r.meta.update(cell=1.2, lamp=list(LAMP), path=[[0, 0, 0, .1], [0, .1, 0, .1]])
if __name__ == '__main__': r.main(dict(a=dict(pos=(0, -.35, .98), aim=(0, 4, .55), fov=80), b=dict(pos=(4, -3, 2), aim=(0, 1.5, .3), fov=60), c=dict(pos=(0, 0, 1.0), aim=(0, 1.3, .05), fov=70)), 2048, 256)
