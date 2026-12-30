"""The gallery: a drum fifty metres high, papered with one job. The pictures themselves are hung by src/gallery.js."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
r = Room('gallery', ['day', 'glow'], 51); CX, R0, Z0, SPR = 56.0, 12.0, 36.0, 84.0 - 12; RED, PALE = '#8f2f34', '#f6e6cc'; ROW, PER = .692, 8; H = 52 * ROW
with r.at(T(CX, 0, Z0)):
    with r.to('A'):
        r.mesh([((R0 + .2) * cos(pi * k / 80), (R0 + .2) * sin(pi * k / 80), 0) for k in range(81)], [tuple(range(81))], 'travertine', '#fff4e4')
        for k in range(9): z0, z1 = k * PER * ROW, min((k + 1) * PER * ROW, SPR - Z0 + .0); r.lathe([(R0, z1), (R0, z0)], 'plaster', RED, n=80, a0=0, a1=pi, solid=False) if z1 > z0 else None
        r.grid(lambda u, v: (R0 * cos(pi * u) * cos(pi / 2 * v * .9), R0 * sin(pi * u) * cos(pi / 2 * v * .9), SPR - Z0 + 12 * sin(pi / 2 * v * .9)), 60, 20, 'ashlar', PALE)
    with r.to('V'):
        for k in range(1, 7):       # galleries
            z = k * PER * ROW - .04; r.lathe([(R0, z), (R0 - 1.0, z), (R0 - 1.04, z + .03), (R0 - 1.04, z + .11), (R0 - 1.0, z + .13), (R0, z + .13)], 'ashlar', PALE, n=90, a0=0, a1=pi, solid=False, angle=.4)
            for zz, rr in ((1.02, .03), (.58, .013), (.22, .013)): r.tube([((R0 - .96) * cos(a), (R0 - .96) * sin(a), z + .13 + zz - .06) for a in [pi * j / 90 for j in range(91)]], rr, 'brass', n=6)
            for j in range(0, 91): a = pi * j / 90; x, y = (R0 - .96) * cos(a), (R0 - .96) * sin(a); r.tube([(x, y, z + .13), (x, y, z + 1.10)], .024 if j % 6 == 0 else .010, 'brass', n=6 if j % 6 == 0 else 4, caps=False)
            for j in range(13): a = pi * (j + .5) / 13; r.sweep([(-.05, -.05), (.05, -.05), (.05, .05), (-.05, .05)], [((R0 - q) * cos(a), (R0 - q) * sin(a), z - h) for q, h in ((.02, .7), (.25, .38), (.6, .14), (.98, .04))], 'brass', side=lambda i, a=a: (-sin(a), cos(a), 0))
            for j in range(12): a = pi * (j + .5) / 12; r.lathe_at(((R0 - 1.0) * cos(a), (R0 - 1.0) * sin(a), z - .20), [(0, -.12), (.07, -.08), (.09, 0), (.06, .08), (0, .1)], 'glaze', '#ffdcae', n=12, light='lamps')
        for k in range(1, 16): a = pi * k / 16; r.sweep([(-.09, -.12), (.09, -.12), (.09, .08), (-.09, .08)], [((R0 - .1) * cos(a) * cos(t), (R0 - .1) * sin(a) * cos(t), SPR - Z0 + 11.9 * sin(t)) for t in [pi / 2 * .88 * j / 20 for j in range(21)]], 'ashlar', '#e8b85a', side=lambda i, a=a: (-sin(a), cos(a), 0))
    # spiral stair, thin as a drawing
        n = 210; P = lambda i, q: (6.6 + q * cos(i * .24), 6.2 + q * sin(i * .24), i * .172)
        r.tube([(6.6, 6.2, 0), (6.6, 6.2, n * .172 + 1)], .09, 'brass', n=12)
        for i in range(n): a = i * .24; r.mesh([P(i, .08), P(i, 1.15), (6.6 + 1.15 * cos(a + .25), 6.2 + 1.15 * sin(a + .25), i * .172), (6.6 + .08 * cos(a + .25), 6.2 + .08 * sin(a + .25), i * .172)], [(0, 1, 2, 3)], 'walnut', '#e8b890'); x, y, z = P(i, 1.13); r.tube([(x, y, z), (x, y, z + .95)], .009, 'brass', n=4, caps=False) 
        r.tube([(P(i, 1.13)[0], P(i, 1.13)[1], P(i, 1.13)[2] + .95) for i in range(n)], .022, 'brass', n=6)
    with r.to('B', 1.5):
        for x, y, a in ((-4.6, 5.0, .3), (3.4, 4.6, -.2)):       # a bench to sit and look at them from
            with r.at(T(x, y, 0), Rot(a)): r.box((0, 0, .42), (2.2, .62, .14), 'cloth', '#3f6a5a', .05, seg=4); [r.box((sx * .95, 0, .18), (.08, .5, .36), 'walnut', bevel=.01) for sx in (-1, 1)]
        with r.at(T(-.75, 10.35, 0), Rot(.12)):       # steps, for reaching
            for k in range(3): r.box((0, -.30 + k * .2, .22 + k * .22), (.46, .22, .035), 'oak', '#e8b878', .006, grain='long')
            for s in (-1, 1): r.tube([(s * .24, -.42, 0), (s * .24, .12, .70)], .022, 'oak', '#e8b878', n=8); r.tube([(s * .24, .32, 0), (s * .24, .12, .70)], .02, 'oak', '#e8b878', n=8)
    r.light('AREA', 'day', (0, 5, H + 9), 120000, kelvin(5600), 7, aim=(0, 5, 0)); r.light('AREA', 'day', (0, -14, 22), 26000, kelvin(5200), 26, aim=(0, 8, 20))
r.probe((CX, 5, Z0 + 2.4), (CX - R0, 0, Z0), (CX + R0, R0, Z0 + 14)); r.probe((CX, 5, Z0 + 26), (CX - R0, 0, Z0), (CX + R0, R0, SPR + 8))
r.glows('lamps', 'glow', 420, 9); r.meta['cell'] = 20
r.main(dict(a=dict(pos=(CX, -4, Z0 + 2.4), aim=(CX, 11, Z0 + 1.6), fov=50, size=(960, 540), spp=16), b=dict(pos=(CX, -74, Z0 + 24), aim=(CX, 4, Z0 + 24), fov=60, size=(960, 540), spp=16)), 2048, 32)
