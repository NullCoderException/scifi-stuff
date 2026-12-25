"""The bedroom, and the steps people sit on until she comes back."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
r = Room('bed', ['night', 'lamp'], 61); CX, HW, Z0, SPR, HT, D = -27.0, 13.0, 57.5, 64.5, 9.0, 15.0; q = random.Random(5); BLUE = '#3a5a90'
roof = lambda t, d=0: (-(HW - d) * cos(pi * t), SPR - Z0 + (HT - d) * sin(pi * t))
with r.at(T(CX, 0, Z0)):
    with r.to('A'):
        r.box((0, D / 2, -.1), (2 * HW, D, .2), 'ashlar', '#a8b4c8', 0); r.grid(lambda u, v: (roof(u)[0], D * v, roof(u)[1]), 40, 1, 'plaster', BLUE); r.mesh([(-HW, D, 0), (HW, D, 0)] + [(HW * cos(pi * k / 30), D, SPR - Z0 + HT * sin(pi * k / 30)) for k in range(31)], [tuple(range(33))], 'plaster', BLUE); [r.mesh([(s * HW, 0, 0), (s * HW, D, 0), (s * HW, D, SPR - Z0), (s * HW, 0, SPR - Z0)], [(0, 1, 2, 3)], 'plaster', BLUE) for s in (-1, 1)]
        for k in range(6): r.box((0, D - .5 - .45 * (5 - k) - 0, .22 + k * .44), (2 * HW, 1.0 + 0 * k, .44 + 0 * k), 'ashlar', '#b8c0d0', .02); 
        for s in (-1, 1):
            for k in range(6): r.box((s * (HW - .5 - .45 * (5 - k)), D / 2 - 1.2, .22 + k * .44), (1.0, D - 2.4, .44), 'ashlar', '#b8c0d0', .02)
    for i in range(260):       # painted stars, still slightly lit
        t, y = q.uniform(.03, .97), q.uniform(.3, D - .3); x, z = roof(t, .03); n = Vector((-x, 0, -(z - SPR + Z0) * 1.6)).normalized(); s = q.choice([.05, .06, .08, .13]); u = n.cross(Vector((0, 1, 0))).normalized(); v = n.cross(u); r.mesh([Vector((x, y, z)) + (u * cos(a) + v * sin(a)) * s * (1 if k % 2 else .42) for k, a in enumerate([6.283 * j / 10 for j in range(10)])], [tuple(range(10))], 'glaze', '#ffe9b8', light='stars')
    for i in range(90):
        x, z = q.uniform(-HW, HW), q.uniform(3, 15)
        if z > SPR - Z0 and (x / HW) ** 2 + ((z - SPR + Z0) / HT) ** 2 > .95: continue
        s = q.choice([.05, .07, .12]); r.mesh([(x + cos(a) * s * (1 if k % 2 else .42), D - .02, z + sin(a) * s * (1 if k % 2 else .42)) for k, a in enumerate([6.283 * j / 10 for j in range(10)])], [tuple(range(10))], 'glaze', '#ffe9b8', light='stars')
    # the room itself: 4.8 by 3.2
    KW, KD, KH = 4.8, 3.2, 2.6; PAPER, CREAM = '#9cc0b8', '#f3ead4'
    with r.at(T(0, 4.0, .44)):
        with r.to('A'): r.box((0, KD / 2, -.22), (KW + 1.2, KD + 1.2, .44), 'ashlar', '#b8c0d0', .03)
        with r.to('B', 1.0):
            r.box((0, KD / 2, .03), (KW + .1, KD + .1, .06), 'oak', '#c89060', .01); r.box((0, KD + .05, KH / 2 + .06), (KW + .2, .10, KH), 'plaster', PAPER, .004); r.box((0, KD - .015, .14), (KW, .03, .17), 'paintmetal', CREAM, .006); r.box((0, KD - .02, KH + .02), (KW, .05, .07), 'paintmetal', CREAM, .01)
            for s in (-1, 1): r.box((s * (KW / 2 + .05), KD / 2, KH / 2 + .06), (.10, KD, KH), 'plaster', PAPER, .004); r.box((s * (KW / 2 + .05), -.012, KH / 2 + .06), (.13, .03, KH), 'oak', '#c89858', .006, grain='long'); r.box((s * (KW / 2 - .015), KD / 2, .14), (.03, KD, .17), 'paintmetal', CREAM, .006)
            for i in range(12):       # paper stripes with a sprig
                x = -KW / 2 + (i + .5) * KW / 12; r.box((x, KD - .002, 1.42), (.012, .006, 2.35), 'paper', '#f0e8d0', 0)
                for j in range(9): r.lathe_at((x + .2, KD - .001, .42 + j * .27 + (i % 2) * .13), [(0, 0), (.022, 0), (0, .002)], 'paper', '#e8a090', n=6, rot=(pi / 2, 'X')) if x + .2 < KW / 2 else None
        with r.to('B', 2.2):
            with r.at(T(-1.25, KD - 1.12, .06)):
                bed(r, 1.05, 2.0)
                def quilt(u, v):      # she's under it, on her side
                    x, y = (u - .5) * 1.30, -1.0 + v * 1.52; b = .15 * math.exp(-((x + .02 + .06 * sin(y * 3)) / .20) ** 2) * (.75 + .35 * sin(y * 2.1 + 2.2)) * (1 if y > -.9 else .6); e = max(0, abs(x) - .50); return (min(abs(x), .53) * (1 if x > 0 else -1) + (.01 * sin(y * 16) if e else 0), y, .545 + b + .010 * sin(x * 26) * sin(y * 24) - e * 2.6)
                cols = ['#c8685a', '#f3ead4', '#e0a11e', '#5a86a0', '#8fb09a', '#e8b0a0']; nu, nv = 10, 12
                for i in range(nu):
                    for j in range(nv): r.grid(lambda u, v, i=i, j=j: quilt((i + u) / nu, (j + v) / nv), 5, 5, 'cloth', cols[(i * 5 + j * 7 + (i * j) % 3) % 6])
            with r.at(T(1.35, KD - .95, .06)): bed(r, .92, 1.9); r.grid(lambda u, v: ((u - .5) * .98, -.95 + v * 1.32, .54 + .012 * sin(u * 20) * sin(v * 18) - max(0, abs(u - .5) - .44) * 3.2), 30, 30, 'knit', '#c8d4e8') if 0 else r.grid(lambda u, v: ((u - .5) * 1.0, -.92 + v * 1.34, .545 + .15 * math.exp(-(((u - .5) * 1.0 - .03) / .19) ** 2) * (.75 + .3 * sin(v * 3.2 + .6)) - max(0, abs(u - .5) - .43) * 3.4), 36, 36, 'knit', '#d85a4a')
            with r.at(T(.08, KD - .30, .06)):       # between the beds: a table, a lamp, a glass of water
                r.box((0, 0, .30), (.46, .38, .60), 'walnut', '#ffffff', .012); r.box((0, -.196, .42), (.36, .012, .16), 'walnut', '#ffe0c0', .006); r.lathe_at((0, -.20, .42), [(0, 0), (.014, 0), (.018, .016), (0, .022)], 'brass', n=14, rot=(pi / 2, 'X'))
                r.lathe_at((-.06, .04, .60), [(0, 0), (.075, 0), (.08, .01), (.03, .03), (.02, .07), (.05, .12), (.05, .17), (.015, .22), (.012, .27), (0, .27)], 'glaze', '#4a8a86', n=26); r.lathe_at((-.06, .04, .60), [(.145, .25), (.095, .42)], 'cloth', '#fff0d0', n=32, light='shade')
                r.lathe_at((.13, -.09, .60), [(0, 0), (.028, 0), (.033, .10), (.030, .10), (.027, .012), (0, .012)], 'glaze', '#e8f4f8', n=20); r.lathe_at((.13, -.09, .60), [(0, .075), (.0305, .075)], 'glaze', '#b8d8e8', n=20, solid=False); r.box((.02, -.12, .612), (.13, .19, .022), 'cloth', '#7a3a2e', .003, rot=.3)
            with r.at(T(-2.18, .85, .06), Rot(.9)): chair(r, '#e8c088'); r.box((0, .02, .50), (.34, .30, .05), 'knit', '#e0a11e', .02, seg=3)
            r.lathe([(0, 0), (.0, 0)], 'knit') if 0 else None
            with r.at(T(.05, 1.0, .066)): r.box((0, 0, .006), (1.7, .95, .012), 'knit', '#a85a6a', .004); [r.box((0, s * .36, .008), (1.6, .06, .012), 'knit', '#f3ead4', .002) for s in (-1, 1)]
            with r.at(T(-.95, .55, .066), Rot(.5)): [r.tube([(s * .06, .06, .045), (s * .06, 0, .035), (s * .062, -.08, .03)], .038, 'knit', '#b63a35', n=10) for s in (-1, 1)]
            with r.at(T(1.6, .42, .066), Rot(-.4)): [r.tube([(s * .06, .06, .045), (s * .06, 0, .035), (s * .062, -.08, .03)], .040, 'walnut', '#ffffff', n=10) for s in (-1, 1)]
            with r.at(T(-1.25, KD - .02, 2.02)): frame(r, .52, .38, .03, .035); r.box((0, .0, 0), (.54, .02, .40), 'paper', '#8ab0c8', 0); r.box((0, -.012, -.12), (.52, .008, .14), 'paper', '#f4f6fa', 0); r.box((.09, -.018, -.055), (.07, .006, .05), 'walnut', bevel=0); r.box((.09, -.022, -.055), (.018, .004, .018), 'glaze', '#ffc860', 0)       # a small house in snow
            with r.at(T(1.55, KD - .02, 1.95)): r.tube([(-.5, -.03, 0), (.5, -.03, 0)], .014, 'oak', '#e8c088', n=8); curtain(r, .5, .0001, '#31456e', 3) if 0 else None
            with r.at(T(2.12, KD - .02, .95)): curtain(r, .40, 1.05, '#31456e', 4, 2)
            r.tube([(-2.36, KD - .05, .1), (-2.36, KD - .05, KH)], .03, 'copper', n=10); r.tube([(-2.36, KD - .05, 2.3), (-.2, KD - .05, 2.36), (KW / 2 - .04, KD - .05, 2.3)], .022, 'copper', n=10) if 0 else None
        with r.to('V'): r.tube([(-KW / 2, 1.02, KH + .09), (KW / 2, 1.02, KH + .09)], .025, 'brass', n=8)
        for s, x, y, z in ((1, -1.25, KD - .40, .79), (-1, 1.35, KD - .33, .77)):        # heads on pillows are parts: src/stage.js puts them there
            r.meta['pillow' + ('L' if s > 0 else 'R')] = list(r.stack[-1] @ Vector((x, y, z)))
        r.light('POINT', 'lamp', (.02, KD - .26, 1.02), 34, kelvin(2700), .07); r.light('AREA', 'night', (0, -3, 3.4), 60, '#a8c0ff', 2, aim=(0, 1.4, .6), spread=1.8)
        a = r.stack[-1] @ Vector((0, 1.2, 1.4)); r.probe(tuple(a), tuple(r.stack[-1] @ Vector((-KW / 2, -1, 0))), tuple(r.stack[-1] @ Vector((KW / 2, KD, KH))))
    r.light('AREA', 'night', (0, 5, 14.5), 520, '#8aa8ff', 8, aim=(0, 6, 0)); r.light('AREA', 'night', (0, -10, 9), 420, '#90a8e8', 9, aim=(0, 8, 3))
r.probe((CX, 3, Z0 + 5), (CX - HW, 0, Z0), (CX + HW, D, SPR + 6)); r.glows('stars', 'night', 6, 5); r.glows('shade', 'lamp', 26, 9); r.meta['cell'] = 14
r.main(dict(a=dict(pos=(CX + .1, -7.5, Z0 + 3.3), aim=(CX, 5.6, Z0 + 1.45), fov=32, size=(960, 540), spp=16), b=dict(pos=(CX, -26, Z0 + 7.5), aim=(CX, 5, Z0 + 7), fov=50, size=(960, 540), spp=16)), 2048, 32)
