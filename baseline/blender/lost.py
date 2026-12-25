"""Lost property. Everything she has ever put down and forgotten, a cell each."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
import people as P
r = Room('lost', ['cells', 'top'], 31); X0, X1, D, H = 43.0, 61.0, 9.0, 28.0; CX = (X0 + X1) / 2; q = random.Random(12); TEAL, DEEP = '#2f7f7c', '#1f5f62'
def glove(tint): 
    r.box((0, 0, .10), (.085, .035, .12), 'knit', tint, .015, seg=3); r.box((0, 0, .03), (.095, .045, .06), 'knit', P.shade(tint, .8), .014, seg=2); [r.tube([((k - 1.5) * .022, 0, .15), ((k - 1.5) * .027, 0, .225 - .012 * abs(k - 1.4))], .0115, 'knit', tint, n=7) for k in range(4)]; r.tube([(.04, 0, .10), (.075, 0, .145)], .0125, 'knit', tint, n=7)
def pencil(k, tint, L=.17): r.tube([(0, 0, 0), (0, 0, L)], .0042 * k, 'paintmetal', tint, n=6); r.lathe([(.0042 * k, L), (.0012 * k, L + .014), (0, L + .017)], 'oak', '#f0c890', n=6)
def pencils():
    r.lathe([(0, 0), (.045, 0), (.048, .10), (.044, .10), (.040, .01), (0, .01)], 'glaze', q.choice(['#f3ead4', '#c23a30', '#5a86a0']), n=16)
    for k in range(9):
        with r.at(T(q.uniform(-.025, .025), q.uniform(-.02, .02), .012), Rot(q.uniform(-.16, .16), 'Y'), Rot(q.uniform(-.16, .16), 'X')): pencil(1.3, q.choice(['#e0a11e', '#c23a30', '#2f6a58', '#31456e']), q.uniform(.12, .2))
def specs():
    for s in (-1, 1): r.tube([(s * .036 + .028 * cos(a), -.05, .045 + .026 * sin(a)) for a in [6.283 * k / 18 for k in range(18)]], .003, 'paintmetal', '#8a2f3a', closed=True, n=5); r.tube([(s * .064, -.05, .05), (s * .062, .07, .05), (s * .06, .09, .02)], .0028, 'paintmetal', '#8a2f3a', n=5)
    r.tube([(-.008, -.05, .05), (.008, -.05, .05)], .003, 'paintmetal', '#8a2f3a', n=5)
def key(): r.tube([(.035 * cos(a), 0, .15 + .03 * sin(a)) for a in [6.283 * k / 14 for k in range(14)]], .006, 'brass', closed=True, n=6); r.tube([(0, 0, .12), (0, 0, .0)], .006, 'brass', n=6); r.box((.014, 0, .015), (.028, .006, .03), 'brass', bevel=.001)
def brolly(): r.lathe([(0, .02), (.02, .06), (.035, .30), (.026, .45), (0, .47)], 'cloth', q.choice(['#22303c', '#6a2230', '#2f5a4a']), n=12); r.tube([(0, 0, 0), (0, 0, .55), (.02, 0, .59), (.05, 0, .59), (.065, 0, .56)], .009, 'walnut', '#d8a070', n=8)
def sock(tint): r.tube([(0, 0, .24), (0, 0, .08), (.01, -.0, .035), (.05, 0, .02), (.10, 0, .02)], .028, 'knit', tint, n=9); r.tube([(0, 0, .21), (0, 0, .25)], .031, 'knit', P.shade(tint, .7), n=9)
def hat(tint): r.lathe([(0, .0), (.16, 0), (.165, .008), (.09, .014), (.088, .09), (.07, .115), (0, .11)], 'cloth', tint, n=24); r.lathe([(.090, .016), (.092, .04), (.089, .04)], 'cloth', '#3a2a2a', n=24, solid=False)
def ball(): r.lathe([(0, -.09), (.05, -.075), (.085, -.03), (.09, 0), (.085, .03), (.05, .075), (0, .09)], 'knit', q.choice(['#c8685a', '#8fb09a', '#e8d9a8', '#5a86a0']), n=16)
def shoe(): r.tube([(0, .06, .05), (0, 0, .035), (0, -.09, .028)], .036, 'cloth', '#b63a35', n=10); r.box((0, -.02, .006), (.07, .22, .012), 'soot', bevel=.004)
def letter(): r.box((0, 0, .06), (.17, .004, .11), 'paper', '#ffffff', 0); r.box((.06, -.004, .09), (.022, .003, .026), 'paper', '#c8584a', 0)
def small_bone(): r.lathe([(0, 0), (.012, .004), (.014, .02), (.009, .03), (0, .032)], 'glaze', '#fff8e4', n=10)
def watch(): r.lathe_at((0, 0, .06), [(0, 0), (.04, 0), (.045, .008), (.04, .014), (0, .015)], 'brass', n=24, rot=(pi / 2, 'X')); r.lathe_at((0, -.0155, .06), [(0, 0), (.035, 0), (0, .001)], 'glaze', '#fff8ea', n=20, rot=(pi / 2, 'X')); r.tube([(.01 * sin(k * .9), 0, .105 + k * .012) for k in range(9)], .003, 'brass', n=5)
make = [lambda: glove('#c23a30'), lambda: glove('#8fb09a'), lambda: glove('#5a86a0'), lambda: glove('#e8d9a8'), pencils, pencils, pencils, specs, key, brolly, lambda: sock('#c8685a'), lambda: sock('#5a7a94'), lambda: hat('#6b6a55'), lambda: hat('#8a3a30'), ball, shoe, letter, watch, lambda: mug(r, '#f3ead4', 1.3), lambda: mug(r, '#c23a30', 1.3), lambda: books(r, .16, 3, .2)]; protos = []
with r.to('V'):
    for f in make:
        with r.record() as c: f()
        protos.append(list(c.parts)); del r.parts[-len(c.parts):]
CW, CH = 1.0, .92
def rack(w, z0, z1, cols, dens=1.0):
    """pigeonholes on the local back wall: front at y=0, going back .42"""
    n = int((z1 - z0) / CH); cw = w / cols
    r.box((0, .44, (z0 + z1) / 2), (w, .04, z1 - z0), 'paintmetal', '#7fc0b0', 0)
    for i in range(cols + 1): r.box((-w / 2 + i * cw, .21, (z0 + z1) / 2), (.05, .44, z1 - z0), 'paintmetal', TEAL, 0)
    for j in range(n + 1): r.box((0, .21, z0 + j * CH), (w, .46, .05), 'paintmetal', TEAL, 0); 
    for j in range(n):
        with r.to('V'): r.box((0, -.024, z0 + j * CH), (w, .012, .05), 'brass', bevel=0)
        for i in range(cols):
            x, z = -w / 2 + (i + .5) * cw, z0 + j * CH + .025
            r.mesh([(x - cw * .36, .045, z + CH - .058), (x + cw * .36, .045, z + CH - .058), (x + cw * .36, .085, z + CH - .058), (x - cw * .36, .085, z + CH - .058)], [(0, 3, 2, 1)], 'glaze', '#ffd9a4', light='cell')
            if q.random() > .95: continue
            p = q.choice(protos); k = q.uniform(2.1, 2.7); m = T(x + q.uniform(-.06, .06), .19, z) @ Rot(q.uniform(-.6, .6)) @ Sc(k); w_ = r.stack[-1].copy(); r.parts += [dict(e, w=w_ @ m @ e['w']) for e in p]
LV = [(0, 9.0), (9.6, 18.4), (19.0, 25.4)]
with r.to('A'):
    r.box((CX, D / 2, -.1), (X1 - X0, D, .2), 'oak', '#c89060', 0, grain='long'); r.grid(lambda u, v: (CX - 9 * cos(pi * u), D * v, 25 + 3 * sin(pi * u)), 20, 1, 'plaster', '#f0d8a8'); r.mesh([(X0, D, 25), (X1, D, 25)] + [(CX + 9 * cos(pi * k / 20), D, 25 + 3 * sin(pi * k / 20)) for k in range(21)], [tuple(range(23))], 'plaster', '#f0d8a8')
    for z0, z1 in LV:
        with r.at(T(CX, D - .5, 0)): rack(X1 - X0 - 1.0, z0 + .10, z1 - .2, 17)
        for s in (-1, 1):
            with r.at(T(CX + s * 8.5, D / 2 - .3, 0), Rot(-s * pi / 2)): rack(D - .7, z0 + .10, z1 - .2, 8)
    for z in (9.3, 18.7):          # balconies
        r.box((CX, D - 1.05, z), (X1 - X0 - 1, 1.1, .14), 'oak', '#c89060', .02); [r.box((CX + s * 7.95, D / 2 - .3, z), (1.1, D - .6, .14), 'oak', '#c89060', .02) for s in (-1, 1)]
    for s in (-1, 1): r.box((CX + s * 8.75, .1, 12.5), (.5, .3, 25), 'paintmetal', DEEP, .03)
with r.to('V'):
    for z in (9.37, 18.77):
        L_ = [(CX - 7.4, .05), (CX - 7.4, D - 1.6), (CX + 7.4, D - 1.6), (CX + 7.4, .05)]
        for zz, rr in ((1.0, .03), (.55, .016), (.12, .016)): r.tube([(x, y, z + zz) for x, y in L_], rr, 'brass', n=7)
        for (a, b), (c, d) in zip(L_, L_[1:]):
            n = int(hypot(c - a, d - b) / .35)
            for k in range(n + 1): t = k / n; r.tube([(a + (c - a) * t, b + (d - b) * t, z), (a + (c - a) * t, b + (d - b) * t, z + 1.0)], .012, 'brass', n=5, caps=False)
    for x in (-1, 1):       # a ladder on rails
        r.tube([(CX + 4.4 + x * .24, D - 2.0, 0), (CX + 4.4 + x * .24, D - .62, 8.6)], .035, 'oak', '#e8b878', n=8)
    for k in range(26): t = (k + 1) / 27; r.tube([(CX + 4.16, D - 2.0 + 1.38 * t, 8.6 * t), (CX + 4.64, D - 2.0 + 1.38 * t, 8.6 * t)], .02, 'oak', '#e8b878', n=6)
    for k in range(3):      # hanging lamps
        with r.at(T(CX - 5 + 5 * k, 3.6, 7.2 + (k % 2) * 1.2)): pendant(r, '#e0a11e' if 0 else '#c23a30', 17.5 - (k % 2) * 1.2, 'lamp', .42)
def plinth(x, y, h=1.0, glass=True):
    with r.at(T(x, y, 0)): r.box((0, 0, h / 2), (.62, .62, h), 'paintmetal', DEEP, .02); r.box((0, 0, h), (.72, .72, .06), 'brass', bevel=.015); r.box((0, 0, h + .045), (.56, .56, .04), 'cloth', '#8a2f3a', .015); r.box((0, -.32, h - .22), (.34, .012, .16), 'brass', bevel=.004)
    with r.to('V'):
        if glass: [r.tube([(x + sx * .25, y + sy * .25, h + .06), (x + sx * .25, y + sy * .25, h + .62)], .008, 'brass', n=6) for sx in (-1, 1) for sy in (-1, 1)]; [r.tube([(x - .25, y - .25, z), (x + .25, y - .25, z), (x + .25, y + .25, z), (x - .25, y + .25, z)], .008, 'brass', closed=True, n=6) for z in (h + .07, h + .62)]
with r.to('B', 2.0):
    for x, y, f in ((CX - .4, 2.6, lambda: glove('#e0a11e')), (CX - 3.6, 3.4, small_bone), (CX + 2.8, 3.2, None)):
        plinth(x, y)
        if f:
            with r.at(T(x, y, 1.07), Sc(1.75)): f()
    with r.at(T(CX + 6.0, 2.6, 0)): table(r, 1.8, .8, .78, 'oak', '#c89060', 'walnut', '#ffffff')
    with r.at(T(CX + 5.5, 2.6, .78)): books(r, .6, 9, .26)
    with r.at(T(CX + 6.5, 2.6, .78)): pencils()
    r.lathe_at((CX - 6.4, 2.6, 0), [(0, 0), (.24, 0), (.26, .03), (.28, .62), (.30, .64), (.26, .64), (.24, .05), (0, .05)], 'brass', n=30)
    for k in range(7):
        with r.at(T(CX - 6.4 + .12 * cos(k), 2.6 + .12 * sin(k), .06), Rot(.16, ('X', 'Y')[k % 2]), Sc(1.7)): brolly()
for x, y in ((CX - .4, 2.6), (CX - 3.6, 3.4), (CX + 2.8, 3.2)): r.light('SPOT', 'top', (x, y - 1.6, 6.5), 1500, kelvin(3600), .12, aim=(x, y, 1.1), cone=.34, blend=.5)
r.light('AREA', 'top', (CX, -7, 9), 2600, kelvin(5000), 6, aim=(CX, 6, 5)); r.glows('cell', 'cells', 34, 6); r.glows('lamp', 'cells', 260, 14); r.meta['cell'] = 12
r.probe((CX, 3.5, 2.6), (X0 + .5, 0, 0), (X1 - .5, D - .5, 9.2)); r.probe((CX, 3.5, 14), (X0 + .5, 0, 0), (X1 - .5, D - .5, 25))
r.main(dict(a=dict(pos=(CX, -11, 3.0), aim=(CX, 4, 2.3), fov=48, size=(960, 540), spp=16), b=dict(pos=(CX, -44, 14), aim=(CX, 4, 14), fov=40, size=(960, 540), spp=16)), 2048, 32)
