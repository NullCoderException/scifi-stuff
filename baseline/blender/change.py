"""The changing room. It takes about a year."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
r = Room('change', ['day', 'storm'], 41); CX, R0, Z0, SPR, HT = -63.0, 11.0, 34.0, 42.0, 11.0; ROSE, PALE = '#e8a898', '#fbe8dc'
with r.at(T(CX, 0, Z0)):
    S = SPR - Z0
    with r.to('A'):
        r.lathe([(0, 0), (R0, 0)], 'oak', '#d8a878', n=72, a0=0, a1=pi, solid=False); r.lathe_at((0, 0, 0), [(R0, 0), (R0, S)], 'ashlar', ROSE, n=72) if 0 else r.lathe([(R0 + .02, S + .02), (R0 + .02, 0)], 'ashlar', ROSE, n=72, a0=0, a1=pi, solid=False)
        r.grid(lambda u, v: (R0 * cos(pi * u) * cos(pi / 2 * v), R0 * sin(pi * u) * cos(pi / 2 * v), S + HT * sin(pi / 2 * v)), 60, 24, 'ashlar', PALE)
    with r.to('V'):
        for k in range(1, 12):
            a = pi * k / 12; r.sweep([(-.10, -.12), (.10, -.12), (.10, .1), (-.10, .1)], [((R0 - .1) * cos(a) * cos(pi / 2 * t), (R0 - .1) * sin(a) * cos(pi / 2 * t), S + (HT - .1) * sin(pi / 2 * t)) for t in [j / 24 * .86 for j in range(25)]], 'ashlar', '#e8b85a', side=lambda i, a=a: (-sin(a), cos(a), 0))
        r.lathe([(R0 - .05, S - .3), (R0 - .4, S - .1), (R0 - .4, S + .05), (R0, S + .15)], 'ashlar', PALE, n=72, a0=0, a1=pi, solid=False)
    # drawers right round the wall: wings on the left, languages on the right
    with r.to('A', 1.2): r.lathe([(R0 - .55, 0), (R0 - .55, 6.9), (R0, 6.9)], 'walnut', '#ffffff', n=72, a0=0, a1=pi, solid=False)
    N, M = 60, 11
    with r.to('V'):
        for i in range(N):
            for j in range(M):
                a = pi * (i + .5) / N
                with r.at(Rot(a - pi / 2), T(0, R0 - .56, .35 + j * .59)):
                    peg = (i, j) == (38, 2); w = pi * (R0 - .55) / N; r.box((0, -.02, .28), (w - .05, .06, .53), 'walnut', ['#e8b890', '#d8a478', '#f0c8a0'][(i * 7 + j * 3) % 3], .012, seg=1)
                    r.box((0, -.056, .36), (.20, .012, .09), 'brass', bevel=0); r.box((0, -.064, .36), (.17, .006, .065), 'paper', '#ffffff', 0); r.lathe_at((0, -.05, .17), [(0, 0), (.022, 0), (.012, .015), (.03, .035), (.024, .055), (0, .06)], 'brass', n=8, rot=(pi / 2, 'X'))
    a = pi * 38.5 / N
    with r.at(Rot(a - pi / 2), T(0, R0 - .56 - .30, .35 + 2 * .59)):      # hers, left a little open
        with r.to('B', 2): r.box((0, .02, .27), (.50, .04, .50), 'walnut', '#e8b890', .012); [r.box((s * .235, .16, .22), (.02, .30, .38), 'walnut', '#e8b890', 0) for s in (-1, 1)]; r.box((0, .16, .03), (.46, .30, .02), 'walnut', '#e8b890', 0); r.box((0, -.01, .36), (.20, .012, .09), 'brass', bevel=0); r.box((0, -.02, .36), (.17, .006, .065), 'paper', '#ffffff', 0); r.lathe_at((0, -.01, .17), [(0, 0), (.022, 0), (.012, .015), (.03, .035), (.024, .055), (0, .06)], 'brass', n=12, rot=(pi / 2, 'X'))
        r.mesh([(-.22, .02, .34), (.22, .02, .34), (.22, .29, .34), (-.22, .29, .34)], [(0, 1, 2, 3)], 'glaze', '#a8c8ff', light='storm'); r.light('POINT', 'storm', (0, .1, .75), 60, '#9ab8ff', .1)
        p = r.stack[-1] @ Vector((0, .12, .5)); r.meta['drawer'] = list(p)
    # tall windows let into the dome
    for k in (3, 6, 9):
        a = pi * k / 12 + pi / 24 * 0
    # the big chair, on a round dais, under a round lamp
    with r.to('B', 1.4), r.at(T(0, 4.6, 0)):
        r.lathe([(0, 0), (2.6, 0), (2.6, .14), (2.55, .16), (2.1, .16), (2.1, .30), (2.05, .32), (0, .32)], 'ashlar', PALE, n=72)
        with r.at(T(-.9, 0, .32), Rot(.5)):
            r.lathe([(0, 0), (.36, 0), (.38, .03), (.10, .08), (.07, .12), (.07, .40), (0, .40)], 'brass', n=36); r.box((0, 0, .50), (.66, .64, .20), 'cloth', '#4a8a86', .08, seg=5); r.box((0, .34, .98), (.66, .18, .92), 'cloth', '#4a8a86', .085, seg=5); [r.box((s * .38, .02, .70), (.13, .60, .12), 'cloth', '#4a8a86', .05, seg=4) for s in (-1, 1)]; [r.tube([(s * .38, -.2, .42), (s * .38, -.2, .66)], .02, 'brass', n=8) for s in (-1, 1)]; r.box((0, -.52, .20), (.46, .28, .05), 'brass', bevel=.015); r.box((0, .30, 1.52), (.40, .14, .18), 'cloth', '#4a8a86', .06, seg=4)
        with r.at(T(1.0, -.5, .32), Rot(-.25)):       # the table with the form on it
            table(r, 1.3, .72, .76, 'oak', '#e8c088', 'walnut'); r.box((-.12, -.08, .763), (.24, .33, .004), 'paper', '#ffffff', 0, rot=.12); r.box((-.10, -.07, .767), (.24, .33, .003), 'paper', '#fffaf0', 0, rot=.05); [r.box((-.10, .05 - k * .035, .770), (.16 - (k % 3) * .02, .004, .001), 'soot', bevel=0, rot=.05) for k in range(8)]
            with r.at(T(.36, .12, .76), Rot(.6)): mug(r, '#c23a30', 1.1)
            with r.at(T(.22, -.10, .764), Rot(pi / 2, 'Y'), Rot(.8, 'X')): r.tube([(0, 0, 0), (0, 0, .16)], .005, 'paintmetal', '#e0a11e', n=6)
        with r.at(T(1.05, .62, .32), Rot(.1)): chair(r, '#c23a30')
        with r.at(T(-2.0, 1.3, .32)):       # the perch
            r.lathe([(0, 0), (.32, 0), (.33, .03), (.05, .07), (.03, .12), (.028, 2.0), (0, 2.02)], 'brass', n=24)
            for z, L, a in ((2.0, .85, .2), (1.6, .65, 1.0), (1.2, .7, -.5)): r.tube([(-L * cos(a), -L * sin(a) * .5, z), (L * cos(a), L * sin(a) * .5, z)], .022, 'oak', '#e8b878', n=8)
    with r.to('V'), r.at(T(0, 4.6, 0)):
        r.tube([(0, 0, 17), (0, 0, 7.4)], .02, 'brass', n=6); r.lathe_at((0, 0, 6.9), [(1.35, .1), (1.42, .0), (1.5, .1), (1.42, .2), (1.35, .1)], 'brass', n=64); [r.tube([(1.42 * cos(a), 1.42 * sin(a), 7.0), (0, 0, 8.3)], .010, 'brass', n=5) for a in (0, 2.09, 4.19)]
        for k in range(16): a = 6.283 * k / 16; r.lathe_at((1.42 * cos(a), 1.42 * sin(a), 6.72), [(0, -.12), (.08, -.08), (.11, 0), (.08, .08), (0, .12)], 'glaze', '#ffe6c0', n=14, light='ring')
        for k, (x, y, h, c) in enumerate(((4.6, 1.8, 1.5, '#cfe4f4'), (5.5, 1.0, 1.1, '#f4d8c0'), (-5.2, 1.4, 1.8, '#d8f0d8'), (-6.1, .5, 1.2, '#f4c8c0'))):     # bell jars, something bright asleep in each
            r.lathe_at((x, y, 0), [(0, 0), (.42, 0), (.44, .04), (.40, .08), (.12, .12), (.10, .6), (.36, .66), (.38, .72), (0, .72)], 'walnut', n=30); r.lathe_at((x, y, .72 + h * .45), [(0, -.16), (.10, -.11), (.15, 0), (.10, .11), (0, .16)], 'glaze', c, n=20, light='jar'); [r.tube([(x + .32 * cos(a) * sin(t), y + .32 * sin(a) * sin(t), .72 + h * .55 + (h * .5) * cos(t)) for t in [.02 + 1.55 * j / 12 for j in range(13)]] + [(x + .32 * cos(a), y + .32 * sin(a), .72)], .008, 'brass', n=5) for a in [6.283 * j / 8 for j in range(8)]]
    r.light('AREA', 'day', (0, 4.4, 17.5), 2600, kelvin(4600), 3, aim=(0, 4.6, 0)); r.light('AREA', 'day', (0, -7, 7), 700, kelvin(5400), 5, aim=(0, 5, 2)); r.probe((0, 4, 2.6), (-R0, 0, 0), (R0, R0, S + 5)); r.probes[-1].update(pos=(CX, 4, Z0 + 2.6), lo=(CX - R0, 0, Z0), hi=(CX + R0, R0, SPR + 5))
r.glows('ring', 'day', 40, 9); r.glows('jar', 'day', 14, 5); r.glows('storm', 'storm', 40, 14); r.meta['cell'] = 14
r.main(dict(a=dict(pos=(CX + .5, -9, Z0 + 3.0), aim=(CX, 5, Z0 + 1.8), fov=48, size=(960, 540), spp=16), b=dict(pos=(CX, -30, Z0 + 9), aim=(CX, 4, Z0 + 8.5), fov=48, size=(960, 540), spp=16)), 2048, 32)
