"""Two hundred and thirty stairs, with a bench after a hundred and forty."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
import layout as Lo
r = Room('stairs', ['lamps', 'sky'], 71); D, H = 4.4, 4.3; q = random.Random(8); X0, X1 = Lo.S0[0], Lo.S1[0]; xs = [-14.2, X0] + [X0 + (Lo.BENCH[0] - X0) * k / 12 for k in range(1, 13)] + [Lo.BENCH[1]] + [Lo.BENCH[1] + (X1 - Lo.BENCH[1]) * k / 8 for k in range(1, 9)] + [X1 + 2.2]
fl = lambda x: Lo.stair(max(X0, min(X1, x))) if x > X0 else Lo.S0[1]
hi = lambda x: fl(x) + H + .35 * sin(x * .7) + .2 * sin(x * 1.9)
fine = sorted(set([round(-14.2 + k * .35, 3) for k in range(int((X1 + 2.2 + 14.2) / .35) + 1)] + [Lo.BENCH[0], Lo.BENCH[1]]))
def rough(x, z): return .16 * sin(x * 1.3 + z * .7) + .10 * sin(x * 3.1 - z * 1.7) + .05 * sin(x * 7 + z * 5.3)
with r.to('A'):
    n = len(fine) - 1; r.grid(lambda u, v: ((x := fine[round(u * n)]), D + rough(x, fl(x) + v * H) * min(1, v * 6 + .15) - .9 * v ** 4, fl(x) - .3 + v * (hi(x) - fl(x) + .3)), n, 14, 'rock', '#f8e4cc')
    r.grid(lambda u, v: ((x := fine[round(u * n)]), D * v, hi(x) - .4 * abs(2 * v - 1) ** 3 + rough(x, v * 9) * .6), n, 8, 'rock', '#f0dcc4')
    x = X0 + 0.0; z = Lo.S0[1]
    for k in range(Lo.STEPS):
        if abs(x - Lo.BENCH[0]) < Lo.GOING * .5: x = Lo.BENCH[1]
        z += Lo.RISE; r.box((x + Lo.GOING / 2 + .02, D / 2, z - .35), (Lo.GOING + .04, D, .70), 'ashlar', '#e8dccc', .012, seg=1); x += Lo.GOING
    print('stair ends', x, z, Lo.TOP)
    r.box(((Lo.BENCH[0] + Lo.BENCH[1]) / 2, D / 2, Lo.stair(12) - .3), (3.4, D, .6), 'ashlar', '#e8dccc', .012); r.box((-12.6, D / 2, Lo.S0[1] - .3), (3.2, D, .6), 'ashlar', '#e8dccc', .012); r.box((X1 + 1.2, D / 2, Lo.TOP - .3), (2.4, D, .6), 'ashlar', '#e8dccc', .012)
with r.to('V'):
    for a, b in ((X0, Lo.BENCH[0]), (Lo.BENCH[1], X1)):       # rope along the wall
        m = 10; P_ = []
        for k in range(m):
            x0, x1 = a + (b - a) * k / m, a + (b - a) * (k + 1) / m; P_ += [(x0 + (x1 - x0) * t, D - .25, Lo.stair(x0 + (x1 - x0) * t) + 1.02 - .16 * sin(pi * t)) for t in [j / 8 for j in range(8)]]; r.lathe_at((x0, D - .1, Lo.stair(x0) + 1.02), [(0, 0), (.05, 0), (.03, .04), (.03, .16), (0, .16)], 'brass', n=10, rot=(pi / 2, 'X'))
        r.tube(P_, .024, 'cloth', '#d8c090', n=7)
    M = {0: ([], []), 1: ([], [])}; count = 0       # the tally: chalk fives, all the way up
    x = X0 + .4
    while x < X1 - .3:
        for row in range(17):
            if q.random() < .08: continue
            z = Lo.stair(x) + 1.35 + row * .125; h = .085; v, f = M[q.random() < .35]; y = D - .23 + rough(x, z) * min(1, ((z - fl(x)) / H) * 6 + .15) - .9 * ((z - fl(x)) / H) ** 4 + .10
            for j in range(4): a = x + j * .032 + q.uniform(-.004, .004); s = q.uniform(-.006, .006); n_ = len(v); v += [(a, y, z), (a + .009, y, z), (a + .009 + s, y, z + h), (a + s, y, z + h)]; f.append((n_, n_ + 1, n_ + 2, n_ + 3)); count += 1
            n_ = len(v); v += [(x - .02, y - .004, z + .015), (x - .016, y - .004, z + .007), (x + .125, y - .004, z + h - .012), (x + .121, y - .004, z + h - .004)]; f.append((n_, n_ + 1, n_ + 2, n_ + 3)); count += 1
        x += .185
    for c, k in (('#fffdf4', 0), ('#d8d0c4', 1)): r.mesh(*M[k], 'paper', c)
    print('marks', count)
    for k, x in enumerate([-12.4, -6.5, -.5, 5.6, 13.7, 19.5, 25.4, 30.6]):       # lanterns on brackets
        z = Lo.stair(x) + 3.0; r.tube([(x, D - .2, z + .25), (x, D - .8, z + .34), (x, D - .9, z + .24)], .018, 'brass', n=7); r.lathe_at((x, D - .9, z - .14), [(.10, 0), (.12, .02), (.12, .04), (.10, .06)], 'brass', n=16); r.lathe_at((x, D - .9, z - .10), [(0, 0), (.085, .02), (.10, .13), (.08, .24), (0, .26)], 'glaze', '#ffc27a', n=16, light='lantern'); r.lathe_at((x, D - .9, z + .15), [(.12, 0), (.05, .08), (0, .10)], 'brass', n=16)
        r.light('POINT', 'lamps', (x, D - 1.5, z - .05), 130, kelvin(2700), .12)
with r.to('B', 2.0), r.at(T((Lo.BENCH[0] + Lo.BENCH[1]) / 2 + .1, D - .75, Lo.stair(12))):
    r.box((0, 0, .44), (1.9, .46, .07), 'oak', '#e8b878', .02, grain='long'); [r.box((s * .78, 0, .20), (.09, .40, .41), 'oak', '#d8a868', .015) for s in (-1, 1)]; r.box((-.45, .0, .50), (.62, .44, .07), 'knit', '#c8685a', .03, seg=4); r.box((0, .06, .16), (1.5, .05, .08), 'oak', '#d8a868', .01)
r.light('AREA', 'sky', (X1 + 2, 1.8, Lo.TOP + 3.6), 260, '#a8c4ff', 1.6, aim=(X1 - 3, 2, Lo.TOP - 1)); r.light('AREA', 'sky', (10, -9, 84), 900, '#8aa0d8', 14, aim=(10, 4, 78))
r.probe((13.7, 2.2, Lo.stair(12) + 1.6), (8, -1, Lo.stair(12) - 2), (19, D, Lo.stair(12) + 5)); r.glows('lantern', 'lamps', 18, 9); r.meta['cell'] = 12
r.main(dict(a=dict(pos=(13, -9, Lo.stair(12) + 2.2), aim=(13.4, 3, Lo.stair(12) + 1.4), fov=48, size=(960, 540), spp=16), b=dict(pos=(9, -50, 80), aim=(9, 4, 78), fov=52, size=(960, 540), spp=16)), 2048, 32)
