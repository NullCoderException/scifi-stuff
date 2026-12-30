"""Things carried or repeated: the storm lantern. `blender -b -P props.py -- bake` writes it out as a room of moving parts."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
def lantern(r, lit=False, body='#3f5a52', n=28):
    """a storm lantern standing on z=0, 30 cm to the top of its handle"""
    P = 'paintmetal'
    r.lathe([(0, 0), (.066, 0), (.072, .006), (.072, .040), (.064, .052), (.046, .060), (.046, .066), (0, .066)], P, body, n=n); r.lathe([(.040, .066), (.044, .070), (.044, .084), (.034, .092), (.012, .094), (0, .094)], 'brass', n=n)
    with r.at(T(.050, 0, .058)): r.lathe([(0, 0), (.011, 0), (.011, .010), (0, .012)], 'brass', n=12)
    r.lathe([(.040, .205), (.044, .210), (.040, .222), (.030, .236), (.030, .252), (.036, .256), (.022, .270), (0, .273)], P, body, n=n)
    for a in (0, pi):
        with r.at(Rot(a)): r.tube([(.064, 0, .030), (.084, 0, .055), (.086, 0, .14), (.078, 0, .215), (.036, 0, .243)], .0065, P, body, n=10)
    for a in range(4): r.tube([(.047 * cos(b), .047 * sin(b), .105 + .085 * k / 8) for k in range(9) for b in [a * pi / 2 + pi / 4]], .0011, 'brass', n=5, caps=False)
    for z in (.118, .172): r.tube([(.0475 * cos(b), .0475 * sin(b), z) for b in [6.283 * k / 24 for k in range(24)]], .0011, 'brass', closed=True, n=5)
    r.tube([(.083 * cos(t), .0, .215 + .098 * sin(t) * 1.0) for t in [pi * k / 18 for k in range(19)]], .0016, 'soot', '#9a9a9a', n=6); r.tube([(.018 * cos(t), 0, .313) for t in (0, pi)], .005, 'walnut', '#d09a6a', n=10)
    glass = [(.034, .094), (.040, .11), (.0435, .14), (.040, .175), (.031, .205)]
    if lit is None: return glass
    r.box((0, 0, .098), (.013, .003, .012), 'cloth', '#d8ccb0', 0)
    if lit: r.lathe([(0, .100), (.0045, .106), (.0062, .116), (.0045, .130), (.0016, .144), (0, .150)], 'glaze', '#ffb34e', n=12, light='flame')
    return glass
if __name__ == '__main__':
    r = Room('props', ['key'], 3)
    with r.part('lantern'): g = lantern(r, True)
    with r.part('glass'): r.lathe(g, 'glaze', '#ffffff', n=28, solid=False)
    r.glows('flame', 'key', 1, 60); r.box((0, 0, -.5), (2, 2, .1), 'limestone'); r.light('AREA', 'key', (.6, -1, 1), 30, kelvin(3500), .5, aim=(0, 0, .1)); r.probe((0, 0, .5), (-1, -1, 0), (1, 1, 1))
    r.main(dict(a=dict(pos=(.25, -.5, .3), aim=(0, 0, .15), fov=40)), 64, 16)
