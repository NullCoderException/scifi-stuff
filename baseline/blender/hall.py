"""The great hall, and on its stage the kitchen, which is the only thing in it that is the right size."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *
import layout as Lo
r = Room('hall', ['day', 'glow'], 11); W, SPR, RISE_ = 34.0, 22.0, 26.0; YA = 46.0         # the nave runs back to YA, then the apse
STONE, PALE, DARK, BLUE = '#efe2cc', '#fbf3e4', '#cdbba0', '#86b9c4'; KZ, KY = 4.2, 47.0             # kitchen floor height, kitchen front
arc = lambda k, d=0: ((W - d) * -cos(pi * k), SPR + (RISE_ - d) * sin(pi * k)); r.meta['cell'] = 30
BAY = YA / 5
# ---- floor
with r.to('A', .8):
    r.grid(lambda u, v: (-W - 5 + (2 * W + 10) * u, v * (YA + W + 2), 0), 40, 40, 'terrazzo', '#fff4e2')
with r.to('V'):
    for q in range(5):
        R0 = 13 + q * 7.5; r.lathe_at((0, KY + 1.6, .006), [(R0, 0), (R0 + .5, 0)], 'terrazzo', '#8a5a44', n=160) if 0 else None
        with r.at(T(0, KY + 1.6, .012)): r.lathe([(R0, 0), (R0 + .45, 0)], 'terrazzo', '#7a4c3a', n=140, solid=False); r.lathe([(R0 + .6, 0), (R0 + .68, 0)], 'brass', n=140, solid=False)
# ---- nave: ribs, vault, side walls with boxes to watch from
def half(w, h, n=14): return [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * cos(pi * i / n), h - w / 2 + w / 2 * sin(pi * i / n)) for i in range(n + 1)]
with r.to('A'):
    prof = [(-.9, -.9), (-.9, -.35), (-.62, -.35), (-.62, 0), (-.28, 0), (-.28, .28), (.28, .28), (.28, 0), (.62, 0), (.62, -.35), (.9, -.35), (.9, -.9)]
    for b in range(6):
      with r.to('V'):
        P = [(-W, b * BAY, 0)] + [(arc(k / 48)[0], b * BAY, arc(k / 48)[1]) for k in range(49)] + [(W, b * BAY, 0)]; r.sweep([(x, y + .5) for x, y in prof], P, 'ashlar', STONE, side=lambda i: (0, 1, 0))
      for s in (-1, 1):      # capitals and bases
            for z, h, k in ((0, 1.6, 2.5), (SPR - .8, 1.1, 2.6), (SPR + .3, .4, 2.9)): r.box((s * (W - .35), b * BAY, z + h / 2), (1.9, k, h), 'ashlar', PALE, .10)
    def vault(y0, y1): r.grid(lambda u, v: (arc(u)[0], y0 + (y1 - y0) * v, arc(u)[1]), 64, 14, 'ashlar', BLUE, flip=True)
    with r.to('V'): vault(-.6, YA)
    for b in range(5):
      with r.to('V'):
        y0, y1 = b * BAY + .9, (b + 1) * BAY - .9
        for k in range(1, 16):       # coffers: raised bands
            x, z = arc(k / 16, .25); tx = Vector((arc(k / 16 + .01)[0] - x, 0, arc(k / 16 + .01)[1] - z)); a = atan2(arc(k / 16 + .01)[1] - arc(k / 16 - .01)[1], arc(k / 16 + .01)[0] - arc(k / 16 - .01)[0])
            with r.at(T(x, (y0 + y1) / 2, z), Rot(-a, 'Y')): r.box((0, 0, 0), (.7, y1 - y0, .5), 'ashlar', '#e8cf9c', .06, seg=1)
        for f in (.34, .67): y = y0 + (y1 - y0) * f; r.sweep([(-.3, -.25), (.3, -.25), (.3, .25), (-.3, .25)], [(arc(k / 40, .25)[0], y, arc(k / 40, .25)[1]) for k in range(1, 40)], 'ashlar', '#e8cf9c', side=lambda i: (0, 1, 0))
    for s in (-1, 1):
        for b in range(5):
            y = (b + .5) * BAY; w = BAY - 1.7
            with r.at(T(s * W, y, 0), Rot(-s * pi / 2)):       # local -y faces the nave
                ho = [half(w * .66, 7.4)] + [[(x, z + 9.4) for x, z in half(w * .66, 5.4)]] + [[(x + q * w * .24, z + 16.4) for x, z in half(w * .19, 3.8)] for q in (-1, 0, 1)]
                r.plate([(-BAY / 2, 0), (BAY / 2, 0), (BAY / 2, SPR + .2), (-BAY / 2, SPR + .2)], ho, 1.1, 'ashlar', STONE)
                for z in (8.5, 15.3): r.box((0, -.12, z), (BAY - 1.6, .7, .5), 'ashlar', PALE, .08)
                for z in (9.4, 16.4):
                    r.box((0, 2.6, z - .25), (BAY, 3.4, .5), 'ashlar', STONE, 0); r.box((0, 1.0 if z < 10 else .9, z + 1.0), (w * .62, .10, .09), 'brass', bevel=.02)
                r.box((0, 4.35, 11), (BAY, .3, 22.6), 'plaster', '#b8584a', 0); r.box((0, 2.6, 22), (BAY, 3.6, .4), 'plaster', '#b8584a', 0)
                r.box((0, .35, 0), (w * .66, .9, .02), 'ashlar', STONE, 0)
with r.to('V'):
    for s in (-1, 1):
        for b in range(5):
            with r.at(T(s * W, (b + .5) * BAY, 0), Rot(-s * pi / 2)):
                for z, n in ((9.4, 26), (16.4, 26)):
                    for i in range(n): x = (i / (n - 1) - .5) * (BAY - 1.7) * .62; r.tube([(x, .95, z), (x, .95, z + .98)], .03, 'brass', n=5, caps=False)
                for z in (5.5, 13.2, 19.5): r.lathe_at((0, 4.0, z), [(0, -.3), (.2, -.2), (.28, 0), (.2, .2), (0, .3)], 'glaze', '#ffd29a', n=14, light='sconce'); r.lathe_at((0, 4.05, z - .5), [(0, 0), (.1, .05), (.34, .2), (.36, .24), (0, .24)], 'brass', n=16)
# ---- apse
AP = 9; ang = lambda i: pi * i / AP
with r.to('A'):
    r.lathe_at((0, YA, SPR), [(W - .0, 0), (W, .01)], 'plaster', n=4) if 0 else None
    with r.at(T(0, YA, 0)):
        for i in range(AP):
            a = ang(i + .5); ch = 2 * W * sin(pi / AP / 2); d = W * cos(pi / AP / 2)
            with r.at(Rot(a - pi / 2), T(0, d, 0)):        # local -y looks at the stage
                win = [(x, z + 4.6) for x, z in half(ch * .50, 14.2, 18)]; r.plate([(-ch / 2 - .3, 0), (ch / 2 + .3, 0), (ch / 2 + .3, SPR + .2), (-ch / 2 - .3, SPR + .2)], [win], 1.4, 'ashlar', STONE)
                r.box((0, -.05, 4.3), (ch * .62, .9, .6), 'ashlar', PALE, .08); r.box((0, -.15, 2.0), (ch * .5, .4, 2.6), 'ashlar', DARK, .06)
        r.lathe([(W - .9, SPR - .7), (W - 1.2, SPR - .2), (W - 1.3, SPR + .2), (W - .7, SPR + .4), (W + .3, SPR + .4)], 'ashlar', PALE, n=54, a0=0, a1=pi, solid=False, angle=.4)
        dome = lambda u, v, d=0: ((W - d) * cos(pi * u) * cos(pi / 2 * v), (W - d) * sin(pi * u) * cos(pi / 2 * v), SPR + (RISE_ - d) * sin(pi / 2 * v)); 
        with r.to('V'):
          r.grid(lambda u, v: dome(u, v), 80, 30, 'ashlar', BLUE, flip=True)
          for v in (.13, .27, .41, .55, .69, .81): r.sweep([(-.32, -.3), (.32, -.3), (.32, .25), (-.32, .25)], [dome(k / 54, v, .25) for k in range(55)], 'ashlar', '#e8cf9c', side=lambda i, v=v: (0, 0, 1))
    for i in range(AP + 1):
        a = ang(i); c, s = cos(a), sin(a); pts = [(c * (W - .5) * cos(pi / 2 * t), YA + s * (W - .5) * cos(pi / 2 * t), SPR + (RISE_ - .5) * sin(pi / 2 * t)) for t in [k / 26 * .94 for k in range(27)]]
        if 0 < i < AP:
            with r.to('V'): r.sweep([(-.55, -.6), (.55, -.6), (.55, .4), (-.55, .4)], pts, 'ashlar', STONE, side=lambda i, c=c, s=s: (-s, c, 0))
            with r.at(T(c * (W - .5), YA + s * (W - .5), 0), Rot(a - pi / 2)): r.box((0, 0, SPR / 2), (1.5, 1.5, SPR), 'ashlar', STONE, .15); r.box((0, -.1, .9), (2.1, 2.1, 1.8), 'ashlar', PALE, .12); r.box((0, -.1, SPR - .9), (2.2, 2.2, .9), 'ashlar', PALE, .12)
    r.lathe_at((0, YA, SPR + RISE_ - 1.1), [(3.4, 0), (4.6, 0), (4.6, .8), (3.4, .8)], 'brass', n=48)
for i in range(AP):          # daylight behind the tall windows
    a = ang(i + .5); ch = 2 * W * sin(pi / AP / 2); d = W * cos(pi / AP / 2)
    with r.at(T(0, YA, 0), Rot(a - pi / 2), T(0, d + 1.0, 4.6)):
        w = ch * .5; r.mesh([(-w / 2, 0, 0), (w / 2, 0, 0), (w / 2, 0, 14.4), (-w / 2, 0, 14.4)], [(0, 1, 2, 3)], 'glaze', '#cfe4f4', light='window')
        with r.to('V'):
            for k in range(1, 5): r.box((-w / 2 + w * k / 5, -.12, 7.1), (.13, .16, 14.2), 'brass', bevel=0)
            for k in range(1, 8): r.box((0, -.12, k * 1.8), (w, .13, .10), 'brass', bevel=0)
# ---- the stage: a stack of round steps
with r.to('A', 1.6), r.at(T(0, KY + 1.7, 0)):
    n = 14; pr = [(0, 0)]; R0, R1 = 11.5, 5.4
    for k in range(n): q = R0 + (R1 - R0) * k / (n - 1); z = KZ * k / n; pr += [(q, z), (q, z + KZ / n - .03), (q - .03, z + KZ / n)]
    r.lathe(pr + [(0, KZ)], 'ashlar', PALE, n=120, angle=.4)
with r.to('V'), r.at(T(0, KY + 1.7, KZ)):        # a rope, for show
    for k in range(22):
        a = -pi * (.06 + .88 * k / 21); q = 5.05; x, y = q * cos(a), q * sin(a)
        if abs(x) < 1.1: continue
        r.lathe_at((x, y, 0), [(0, 0), (.13, 0), (.13, .02), (.03, .05), (.022, .10), (.022, .86), (.045, .90), (.035, .95), (0, .97)], 'brass', n=14); b = -pi * (.06 + .88 * (k + 1) / 21); x2, y2 = q * cos(b), q * sin(b)
        if k < 21 and abs(x2) >= 1.1: r.tube([(x + (x2 - x) * t, y + (y2 - y) * t, .86 - .22 * sin(pi * t)) for t in [j / 10 for j in range(11)]], .022, 'cloth', '#a8323a', n=8)
# ================================================================= the kitchen, 5.2 m by 3.4 m
KW, KD, KH = 5.2, 3.3, 2.75; GREEN, CREAM, YEL, RED = '#8fb09a', '#f3ead4', '#f2cf7a', '#c23a30'
with r.at(T(0, KY, KZ)):
    with r.to('B', 1.0):
        r.box((0, KD / 2, .03), (KW + .1, KD + .1, .06), 'oak', '#a87848', .01); r.mesh([(-KW / 2, 0, .064), (KW / 2, 0, .064), (KW / 2, KD, .064), (-KW / 2, KD, .064)], [(0, 1, 2, 3)], 'lino')
        wz = (1.15, 2.15); wx = (-.75, .75)       # window in the back wall
        r.at(T(0, KD, .06)); 
        with r.at(T(0, KD, .06)):
            r.plate([(-KW / 2 - .1, 0), (KW / 2 + .1, 0), (KW / 2 + .1, KH), (-KW / 2 - .1, KH)], [[(wx[0], wz[0]), (wx[0], wz[1]), (wx[1], wz[1]), (wx[1], wz[0])]], .10, 'plaster', YEL)
            for a, b, z1 in ((-KW / 2, wx[0], 1.42), (wx[1], KW / 2, 1.42), (wx[0], wx[1], wz[0])): r.box(((a + b) / 2, -.006, z1 / 2), (b - a, .012, z1), 'zellige', '#fbf8ee', 0)
            for a, b in ((-KW / 2, wx[0] - .04), (wx[1] + .04, KW / 2)): r.box(((a + b) / 2, -.012, 1.435), (b - a, .024, .035), 'zellige', GREEN, .004)
        for s in (-1, 1):
            r.box((s * (KW / 2 + .05), KD / 2, KH / 2 + .06), (.10, KD, KH), 'plaster', YEL, .004); r.box((s * (KW / 2 - .006), KD / 2, .71 + .06), (.012, KD, 1.42), 'zellige', '#fbf8ee', 0); r.box((s * (KW / 2 - .012), KD / 2, 1.495), (.024, KD, .035), 'zellige', GREEN, .004); r.box((s * (KW / 2 + .05), -.012, KH / 2 + .06), (.13, .03, KH), 'oak', '#c89858', .006, grain='long')
        # picture rail and shallow cornice
        r.box((0, KD - .02, KH + .02), (KW, .05, .07), 'paintmetal', CREAM, .01); [r.box((s * (KW / 2 - .02), KD / 2, KH + .02), (.05, KD, .07), 'paintmetal', CREAM, .01) for s in (-1, 1)]
    with r.to('B', 2.2):
        with r.at(T(-KW / 2 + .02, KD - .62, .06)):        # left run, stove, sink run
            counter(r, 1.05, GREEN, n=2)
        with r.at(T(-KW / 2 + 1.70, KD - .62, .06)): counter(r, 2.35, GREEN, n=4)
        # stove
        with r.at(T(-KW / 2 + 1.38, KD - .33, .06)):
            r.box((0, 0, .46), (.60, .62, .90), 'glaze', '#faf6ea', .03, seg=4); r.box((0, -.318, .42), (.46, .02, .44), 'glaze', '#faf6ea', .02, seg=3); r.box((0, -.332, .44), (.30, .01, .22), 'soot', '#3a3430', .02); r.tube([(-.18, -.345, .68), (-.18, -.36, .69), (.18, -.36, .69), (.18, -.345, .68)], .009, 'chrome', n=8); r.box((0, .28, 1.03), (.60, .05, .20), 'glaze', '#faf6ea', .02, seg=3)
            for k in range(5): r.lathe_at((-.22 + k * .11, -.318, .80), [(0, 0), (.020, 0), (.018, .022), (0, .024)], 'soot', '#5a4a40', n=16, rot=(pi / 2, 'X'))
            for a in (-1, 1):
                for b in (-1, 1): r.lathe_at((a * .145, b * .14, .912), [(.085, 0), (.095, .006), (.085, .012), (.02, .008), (0, .008)], 'soot', '#4a4440', n=24)
            with r.at(T(-.13, .13, .925), Rot(.5)): kettle(r, RED)
            with r.at(T(.15, .14, .925)): r.lathe([(0, 0), (.085, 0), (.09, .008), (.09, .09), (.094, .094), (.086, .092), (.084, .012), (0, .012)], 'chrome', n=30); r.tube([(.09, 0, .07), (.17, 0, .085), (.27, 0, .09)], .010, 'walnut', n=8)
        # sink and taps under the window
        with r.at(T(0, KD - .33, .06)): r.box((0, -.02, .905), (.62, .44, .05), 'glaze', '#ffffff', .02, seg=3); r.box((0, -.02, .934), (.50, .33, .006), 'soot', '#8a8a88', .003); [r.tube([(s * .09, .2, .92), (s * .09, .2, 1.05)], .011, 'chrome', n=10) for s in (-1, 1)]; r.tube([(0, .2, .92), (0, .2, 1.14), (0, .16, 1.20), (0, .08, 1.20), (0, .04, 1.15)], .012, 'chrome', n=12); [r.tube([(s * .09 - .03, .2, 1.05), (s * .09 + .03, .2, 1.05)], .007, 'chrome', n=8) for s in (-1, 1)]
        # wall cupboards, right of the window; open shelf on the left
        with r.at(T(1.05, KD - .33, 1.62)):
            r.box((.66, .165, .36), (1.32, .33, .74), 'paintmetal', GREEN, .006)
            for k in range(3):
                with r.at(T(k * .44, -.002, .0)): panel_door(r, .44, .72, GREEN, knob=1 if k % 2 == 0 else -1)
        for z in (1.66, 2.04): r.box((-1.68, KD - .11, z), (1.55, .22, .028), 'oak', '#c89858', .005, grain='long'); [r.box((-1.68 + s * .6, KD - .07, z - .06), (.02, .12, .10), 'paintmetal', CREAM, .004) for s in (-1, 1)]
        for k, c in enumerate(['#c23a30', '#f3ead4', '#5a86a0', '#e0a11e', '#8fb09a', '#f3ead4']):
            with r.at(T(-2.32 + k * .13, KD - .12, 1.674), Rot(R.uniform(-.8, .8))): mug(r, c)
        for k in range(5):
            with r.at(T(-1.42 + k * .075, KD - .05, 1.80), Rot(-.18 + pi / 2, 'X')): plate_(r, .12, ['#f4efe4', '#dfe8ea', '#f4efe4'][k % 3])
        for k, (c, h) in enumerate([('#c23a30', .20), ('#5a86a0', .17), ('#e8d9a8', .14), ('#8fb09a', .11)]): r.lathe_at((-2.28 + k * .20, KD - .12, 2.054), [(0, 0), (.062, 0), (.064, .004), (.064, h), (.067, h + .002), (.067, h + .02), (.02, h + .03), (.012, h + .045), (0, h + .047)], 'paintmetal', c, n=26)
        with r.at(T(-1.45, KD - .17, 2.054)): books(r, .5, 4, .21)
        # fridge, right
        with r.at(T(KW / 2 - .38, KD - 1.02, .06), Rot(-pi / 2)): r.box((0, 0, .82), (.62, .62, 1.56), 'glaze', '#cfe0dc', .09, seg=6); r.box((0, -.318, .62), (.56, .03, 1.08), 'glaze', '#cfe0dc', .05, seg=4); r.box((0, -.318, 1.36), (.56, .03, .34), 'glaze', '#cfe0dc', .05, seg=4); [r.tube([(-.22, -.34, z), (-.22, -.375, z + .02), (-.22, -.375, z + h), (-.22, -.34, z + h + .02)], .010, 'chrome', n=8) for z, h in ((.82, .24), (1.27, .12))]
        with r.at(T(KW / 2 - .42, KD - 1.02, 1.66)): r.lathe([(0, 0), (.09, 0), (.12, .05), (.115, .13), (.105, .13), (.10, .06), (0, .05)], 'glaze', '#e8d9a8', n=26); [r.lathe_at((.05 * cos(k * 1.3), .05 * sin(k * 1.3), .13 + .02 * (k % 2)), [(0, -.034), (.026, -.024), (.036, 0), (.024, .028), (.004, .034), (0, .030)], 'glaze', ['#e8c23a', '#e8c23a', '#d8a02a', '#e8c23a', '#cfc04a'][k], n=14) for k in range(5)]
        # radio, bread bin, jars, washing-up
        with r.at(T(-2.32, KD - .36, .985)): r.box((.16, 0, .10), (.32, .15, .20), 'walnut', '#c89060', .03, seg=4); r.box((.11, -.076, .10), (.17, .004, .13), 'cloth', '#d8b878', .002); r.lathe_at((.265, -.076, .125), [(0, 0), (.032, 0), (.030, .012), (0, .014)], 'brass', n=20, rot=(pi / 2, 'X')); r.lathe_at((.265, -.076, .055), [(0, 0), (.014, 0), (.012, .012), (0, .014)], 'brass', n=14, rot=(pi / 2, 'X'))
        with r.at(T(-1.74, KD - .30, .985)): r.box((.13, .02, .11), (.40, .26, .21), 'paintmetal', '#e8dcc0', .05, seg=5); r.text('BREAD', .055, 'soot', '#7a3028', .003) if 0 else None
        with r.at(T(.58, KD - .28, .985)): [r.lathe_at((k * .16, 0, 0), [(0, 0), (.055, 0), (.058, .004), (.058, .13), (.048, .145), (.050, .150), (.050, .172), (0, .176)], 'glaze', c, n=22) for k, c in enumerate(('#e8dcc0', '#d8a888', '#e8dcc0'))]
        with r.at(T(1.28, KD - .30, .985)):       # drying rack
            for k in range(6):
                with r.at(T(k * .05, 0, .13), Rot(pi / 2 - .15, 'Y')): plate_(r, .115)
            for s in (-1, 1): r.tube([(-.08, s * .1, .02), (.36, s * .1, .02)], .005, 'chrome', n=6); r.tube([(-.08, s * .1, .09), (.36, s * .1, .09)], .005, 'chrome', n=6)
        # table and toaster, front and centre; two chairs
        with r.at(T(.05, 1.06, .064)):
            table(r, 1.40, .74, .75, 'oak', '#e8c088')
            with r.at(T(-.02, -.06, .75)): toaster(r)
            with r.at(T(.42, -.06, .75)): plate_(r, .12); r.box((.17, .0, .006), (.018, .20, .004), 'chrome', bevel=.001, rot=.06)
            with r.at(T(-.44, -.12, .75)): r.lathe([(0, 0), (.040, 0), (.043, .004), (.043, .075), (.038, .085), (0, .085)], 'glaze', '#b8481e', n=22); r.lathe_at((0, 0, .085), [(.042, 0), (.044, .002), (.044, .016), (0, .018)], 'cloth', '#d8c08a', n=22)
            with r.at(T(-.30, .06, .75)): r.box((0, 0, .02), (.13, .08, .035), 'glaze', '#f6d878', .006); r.box((0, 0, .003), (.18, .11, .006), 'glaze', '#ffffff', .003)
            with r.at(T(.50, .20, .75), Rot(2.4)): mug(r, '#5a86a0', 1.1)
            with r.at(T(-1.02, .0, 0), Rot(1.25)): chair(r, RED)
        with r.at(T(1.55, .62, .064), Rot(-2.2)): chair(r, RED)
        # door on the left wall, coat on a hook, broom, calendar, clock
        with r.at(T(-KW / 2 + .012, 1.25, .06), Rot(pi / 2)):
            r.box((0, -.0, 1.02), (.92, .05, 2.06), 'paintmetal', CREAM, .01); r.box((0, -.02, 1.0), (.80, .05, 1.98), 'paintmetal', GREEN, .008); [r.box((0, -.05, z), (.58, .02, h), 'paintmetal', GREEN, .01) for z, h in ((.48, .66), (1.40, .86))]; r.lathe_at((.33, -.05, 1.0), [(0, 0), (.02, 0), (.008, .01), (.008, .03), (.026, .045), (.022, .065), (0, .07)], 'brass', n=18, rot=(pi / 2, 'X'))
        with r.at(T(-KW / 2 + .04, 2.02, .06), Rot(pi / 2)): curtain(r, .42, 1.0, '#31456e', 4, 1); 
        r.lathe_at((-.0, KD - .0, 2.52), [(0, 0), (.145, 0), (.15, .01), (.15, .035), (.135, .042), (.13, .035), (0, .033)], 'paintmetal', RED, n=36, rot=(pi / 2, 'X')); r.lathe_at((0, KD - .034, 2.52), [(0, 0), (.128, 0), (0, .002)], 'glaze', '#fffaf0', n=36, rot=(pi / 2, 'X'))
        r.box((0, KD - .04, 2.555), (.008, .004, .085), 'soot', bevel=0); r.box((-.028, KD - .041, 2.503), (.07, .004, .010), 'soot', bevel=0)
        with r.at(T(KW / 2 - .02, 1.28, 1.95), Rot(-pi / 2)): r.box((0, 0, 0), (.34, .008, .46), 'paper', '#ffffff', 0); r.box((0, -.006, .11), (.30, .004, .20), 'glaze', '#5a86a0', 0); [r.box((-.12 + (k % 7) * .04, -.006, -.03 - (k // 7) * .04), (.022, .003, .022), 'soot' if k < 11 else 'paper', '#8a3a30' if k < 11 else '#d8d0c0', 0) for k in range(30)]
        r.tube([(2.45, .32, .08), (2.52, .36, 1.45)], .012, 'oak', '#d8b27a', n=8); r.box((2.445, .31, .12), (.07, .30, .12), 'litter', '#ffd890', .02, taper=.6)
        # rag rug
        with r.at(T(.05, .45, .066)): r.lathe([(0, .008), (.62, .008), (.64, .0)], 'knit', '#c8685a', n=48, solid=False); r.lathe([(.36, .010), (.46, .010)], 'knit', '#f3ead4', n=48, solid=False); r.lathe([(.12, .010), (.22, .010)], 'knit', '#8fb09a', n=48, solid=False)
    with r.to('B', 1.5):        # window: frame, a painted view and the lamp that lights it
        with r.at(T(0, KD + .05, .06)):
            w, h = wx[1] - wx[0], wz[1] - wz[0]
            with r.at(T(0, -.07, wz[0] + h / 2)): frame(r, w - .02, h - .02, .05, .06, 'paintmetal', CREAM); r.box((0, .03, 0), (.04, .04, h), 'paintmetal', CREAM, .004); r.box((0, .03, .12), (w, .03, .03), 'paintmetal', CREAM, .004)
            r.box((0, -.10, wz[0] - .03), (w + .16, .20, .035), 'paintmetal', CREAM, .008); [r.lathe_at((x, -.11, wz[0] - .012), [(0, 0), (.045, 0), (.062, .10), (.066, .105), (.058, .105), (0, .09)], 'brick', '#ffb890', n=20) for x in (-.5, .48)]
        for s in (-1, 1):
            with r.at(T(s * .72, KD - .06, 1.02)): curtain(r, .42, 1.30, RED if 0 else '#f6e8c8', 5, s)
        r.tube([(-1.02, KD - .07, 2.33), (1.02, KD - .07, 2.33)], .010, 'brass', n=8); r.grid(lambda u, v: ((u - .5) * 1.95, KD - .085 + .018 * sin(u * 70), 2.13 + .20 * v), 90, 2, 'cloth', '#c8685a')
    r.mesh([(-.8, KD + .13, 1.12), (.8, KD + .13, 1.12), (.8, KD + .13, 2.3), (-.8, KD + .13, 2.3)], [(0, 1, 2, 3)], 'glaze', '#cfe6f6', light='view')
    with r.to('V'):
        for x, sd in ((-.5, 1), (.48, 2)):       # geraniums
            q = random.Random(sd)
            for k in range(16):
                a, l = q.uniform(0, 6.28), q.uniform(.05, .11); p = Vector((x + cos(a) * l * .6, KD - .06 + sin(a) * l * .4, 1.20 + l * .9)); n_ = 9; d = q.uniform(.022, .034); r.mesh([p + Vector((d * cos(t), d * sin(t) * .8, .008 * cos(3 * t))) for t in [6.283 * j / n_ for j in range(n_)]], [tuple(range(n_))], 'leaf', q.choice(['#4a7a3a', '#5a8a44', '#3a6a34']))
            for k in range(3): r.lathe_at((x + q.uniform(-.04, .04), KD - .06, 1.31 + q.uniform(0, .04)), [(0, -.02), (.02, -.012), (.026, 0), (.018, .014), (0, .02)], 'cloth', '#d8362e', n=8)
        for k in range(7): x = -KW / 2 - .3 + k * (KW + .6) / 6; r.tube([(x, KD + .2, .02), (x, KD + .2, KH), ], .03, 'oak', '#c89858', n=4); r.tube([(x, KD + 1.3, .02), (x, KD + .2, KH * .8)], .03, 'oak', '#c89858', n=4)       # it's a stage set, from behind
    with r.at(T(.05, 1.02, 2.02)): 
        with r.to('B', 2): pendant(r, RED, .82)
    with r.to('V'): r.tube([(-KW / 2, 1.02, KH + .09), (KW / 2, 1.02, KH + .09)], .025, 'brass', n=8)
    with r.at(T(.03, 1.0, .064 + .75 + .172)), r.part('toast', (0, 0, 0)):
        for s in (-1, 1):
            with r.at(T(0, s * .028, -.075)): slice_(r)
    r.probe((0, 1.2, 1.5), (-KW / 2, -.6, 0), (KW / 2, KD, KH + .2)); r.probes[-1].update(pos=(0, KY + .8, KZ + 1.75), lo=(-KW / 2, KY - 1.2, KZ), hi=(KW / 2, KY + KD, KZ + KH + .3))
    # light
    r.light('POINT', 'glow', (.05, 1.02, 1.98), 26, kelvin(3000), .05); r.light('AREA', 'glow', (0, -2.2, 3.6), 130, kelvin(4300), 1.6, aim=(0, 1.4, .9), spread=2.0); r.light('AREA', 'glow', (0, KD + .02, 1.72), 22, kelvin(6200), 1.3, aim=(0, 0, 1.0), size_y=.9)
r.probe((0, 22, 14), (-W, 0, 0), (W, YA + W * .8, SPR + RISE_ * .8))
for s in (-1, 1): r.light('AREA', 'day', (s * 14, 20, 45), 9000, kelvin(5600), 12, aim=(s * 6, 26, 0))
r.light('SPOT', 'day', (0, YA + 1.2, 47), 420000, kelvin(5000), .5, aim=(0, KY + 1.0, 0), cone=.36, blend=.35)
r.light('AREA', 'day', (0, -26, 34), 15000, kelvin(6500), 26, aim=(0, 40, 10))
r.glows('window', 'day', 6, 2.2); r.glows('view', 'glow', 2.2, 2.6); r.glows('sconce', 'glow', 26, 9); r.glows('bulb', 'glow', 30, 22)
r.main(dict(kit=dict(pos=(.5, KY - 9.5, KZ + 1.85), aim=(.0, KY + 1.4, KZ + 1.32), fov=30, size=(960, 540), spp=16), wide=dict(pos=(0, -58, 24), aim=(0, 40, 20), fov=52, size=(960, 540), spp=16)), 2048, 32)
