"""4. The cistern: nine hundred columns, one lamp under the water for each, a causeway with no rail."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
r = Room('cistern', ['lamps', 'night'], 11)
NX, NY, S = 36, 25, 5.0; LEN = NY * S; WAT, BED, SPR = -.45, -6.65, 8.0; HX = NX * S / 2; H = S / 2
STONE = ['#e6dccb', '#d8ccb8', '#cfc3ae', '#efe6d6', '#dccdb4']
cols = [((i - NX / 2 + .5) * S, (j + .5) * S) for i in range(NX) for j in range(NY)]
near = lambda x: abs(x) < 9
# ---- columns: plain, eight-sided, or with a slow twist to the fluting
def column(kind, fine):
    n, k = (32, 14) if fine else (12, 9)
    def shaft(z0, z1, tint, rows):
        def fn(u, v):
            z = z0 + (z1 - z0) * v; t = (z - BED) / (SPR - BED); a = 6.28319 * u; rad = .52 - .06 * t * t
            if fine and kind == 1: rad *= cos(pi / 8) / cos((a + pi / 8) % (pi / 4) - pi / 8) * 1.03
            if fine and kind == 2: rad *= 1 - .045 * abs(sin(6 * a + z * 1.1)) ** 1.5
            return (rad * cos(a), rad * sin(a), z)
        r.grid(fn, n * (2 if fine and kind == 2 else 1), rows, 'limestone', tint, uv=lambda u, v: (u * 3.2, z0 + (z1 - z0) * v), closed_u=True, angle=.5, solid=True)
    shaft(BED + .9, WAT - .5, '#a9bba6', k // 2); shaft(WAT - .5, WAT + .28, '#7f8c74', 2); shaft(WAT + .28, SPR - .9, '#ffffff', k)
    b = .02 if fine else 0
    r.box((0, 0, BED + .3), (1.7, 1.7, .6), 'limestone', '#a9bba6', b); r.lathe([(.80, BED + .6), (.82, BED + .68), (.70, BED + .78), (.60, BED + .82), (.62, BED + .9), (.52, BED + .92)], 'limestone', '#a9bba6', n=n)
    r.lathe([(.47, SPR - .92), (.53, SPR - .90), (.53, SPR - .84), (.47, SPR - .82), (.50, SPR - .7), (.62, SPR - .42), (.70, SPR - .30)], 'limestone', '#fff6e6', n=n); r.box((0, 0, SPR - .16), (1.35, 1.35, .32), 'limestone', '#ffffff', b, taper=1.0)
KIT = {}
for fine in (True, False):
    for kind in range(3):
        with r.to('B' if fine else 'V'), r.record() as c: column(kind, fine)
        KIT[fine, kind] = c.parts; r.parts = r.parts[:-len(c.parts)]
for x, y in cols:
    t = hexc(R.choice(STONE)); k = R.choice((0, 0, 1, 2)); m = T(x, y, 0) @ Rot(R.randrange(4) * pi / 2)
    for p in KIT[near(x), k]: r.parts.append(dict(p, w=m @ p['w'], tint=tuple(a * b for a, b in zip(p['tint'], t))))
# ---- groin vaults in brick between stone ribs
RH = H - .28; hh = lambda y: 2.55 * sqrt(max(0, 1 - (y / H) ** 2))
def bay(fine):
    a, b = (6, 14) if fine else (3, 8)
    for q in range(4):
        with r.at(Rot(q * pi / 2)):
            f = lambda u, v: (H * u, H * u * -cos(pi * v), SPR + hh(H * u * -cos(pi * v)))
            r.grid(f, a, b, 'brick', '#f2dccb', uv=lambda u, v: (H * u, H * math.asin(max(-1, min(1, u * -cos(pi * v))))), flip=True)
def rib(fine):
    n = 16 if fine else 8; pts = [(0, -H * cos(pi * i / n), SPR + (2.55 - .02) * sin(pi * i / n)) for i in range(n + 1)]
    r.sweep([(-.24, -.22), (.24, -.22), (.24, .10), (-.24, .10)], pts, 'limestone', '#efe4d2', side=lambda i: (1, 0, 0))
VK = {}
for fine in (True, False):
    with r.to('A' if fine else 'V'):
        for nm, fn in (('bay', bay), ('rib', rib)):
            with r.record() as c: fn(fine)
            VK[nm, fine] = c.parts; r.parts = r.parts[:-len(c.parts)]
for i in range(NX + 1):
    for j in range(NY + 1):
        x, y = (i - NX / 2) * S, j * S
        r.again(VK['bay', near(x)], T(x, y, 0)) if j else None
        if i < NX and j < NY + 1: r.again(VK['rib', near(x + H)], T(x + H, y, 0))
        if i < NX + 1 and j < NY: r.again(VK['rib', near(x)], T(x, y + H, 0), Rot(pi / 2))
# ---- bed and walls
with r.to('B', .7): r.grid(lambda u, v: (-10 + 20 * u, LEN * v, BED + .03 * sin(u * 31) * sin(v * 47)), 20, 100, 'travertine', '#8fa694')
with r.to('V'):
    for s in (-1, 1): r.grid(lambda u, v, s=s: (s * (10 + (HX - 10) * u), LEN * v, BED), 48, 80, 'travertine', '#8fa694', flip=s < 0)
ar = lambda w, h, n=16: [(-w / 2, -.02), (w / 2, -.02)] + [(w / 2 * cos(pi * i / n), h - w / 2 + w / 2 * sin(pi * i / n)) for i in range(n + 1)]
def wall(y, turn, w, h, tint):
    with r.at(T(0, y, 0), Rot(turn)):
        with r.to('A', .8): r.plate([(-10, BED), (10, BED), (10, 12), (-10, 12)], [ar(w, h)], .8, 'limestone', tint); r.plate(ar(w + .7, h + .35), [ar(w, h)], -.10, 'limestone', '#fff4e2') if 0 else None
        with r.to('A', .15):
            for s in (-1, 1): r.box((s * (10 + (HX - 10) / 2), .4, 2.6), (HX - 10, .8, 19), 'limestone', tint, 0)
        with r.to('A', 1.4):
            pts = [(w / 2 + .18, -.06, 0)] + [((w / 2 + .18) * cos(pi * i / 20), -.06, h - w / 2 + (w / 2 + .18) * sin(pi * i / 20)) for i in range(21)] + [(-w / 2 - .18, -.06, 0)]; r.sweep([(-.17, -.08), (.17, -.08), (.17, .08), (-.17, .08)], pts, 'limestone', '#fff2dc', side=lambda i: (0, 1, 0))
wall(LEN, 0, 2.4, 3.9, '#dccfba'); wall(0, pi, 2.9, 4.2, '#dccfba')
with r.to('V'):
    for s in (-1, 1): r.grid(lambda u, v, s=s: (s * HX, LEN * u, BED + 19 * v), 60, 10, 'limestone', '#cfc3ae', flip=s > 0)
# the stair down from the orchard, behind
with r.to('A'):
    for k in range(12): r.box((0, -.95 - k * .32, .08 + k * .17), (2.9, .34, .2), 'limestone', '#d8ccb8', .012)
    for s in (-1, 1): r.box((s * 1.55, -2.9, 2.6), (.2, 4.4, 6), 'zellige', '#7fb8b4', 0)
    r.box((0, -4.9, 2.5), (3.2, .2, 6), 'soot', bevel=0); r.box((0, -2.9, 5.2), (3.2, 4.4, .2), 'plaster', '#cfe0d8', 0)
    # the way on: a short brass-lined passage
    for s in (-1, 1): r.box((s * 1.3, LEN + 3.3, 1.9), (.2, 5.0, 4.4), 'walnut', bevel=0); [r.box((s * 1.18, LEN + 1.4 + k * 1.1, 1.9), (.05, .10, 4), 'brass', bevel=.01) for k in range(4)]
    r.box((0, LEN + 3.3, -.1), (2.6, 5.0, .2), 'terrazzo', bevel=0); r.box((0, LEN + 3.3, 4.0), (2.8, 5.0, .2), 'walnut', bevel=0)
r.mesh([(-1.2, LEN + 5.7, 0), (1.2, LEN + 5.7, 0), (1.2, LEN + 5.7, 3.9), (-1.2, LEN + 5.7, 3.9)], [(0, 1, 2, 3)], 'glaze', '#ffb45e', light='way')
# ---- the causeway: two metres wide, on low arches
with r.to('B', 2.2):
    y = 0
    while y < LEN - .05:
        d = min(R.uniform(.7, 1.15), LEN - y); q = R.uniform(-.25, .25)
        for a, b in ((-1, q), (q, 1)): r.box(((a + b) / 2, y + d / 2, -.07 + R.uniform(-.004, .004)), (b - a - .012, d - .012, .14), 'limestone', R.choice(['#f2e8d8', '#e2d6c2', '#d6c9b4', '#eadcc6']), .014, seg=2)
        y += d
with r.to('B', 1.0):
    r.box((0, LEN / 2, -.20), (1.90, LEN, .12), 'limestone', '#b8ab96', 0)
    for j in range(NY):
        with r.at(T(-.88, j * S, 0), Rot(pi / 2)):
            n = 14; hole = [(.55, BED - .1), (S - .55, BED - .1)] + [(S / 2 + (S / 2 - .55) * cos(pi * i / n), -2.7 + (S / 2 - .55) * .95 * sin(pi * i / n)) for i in range(n + 1)]
            r.plate([(0, BED - .2), (S, BED - .2), (S, -.24), (0, -.24)], [hole], -1.76 if 0 else 1.76, 'limestone', '#9fae98') if 0 else r.plate([(0, BED - .2), (.55, BED - .2)] + [(S / 2 - (S / 2 - .55) * cos(pi * i / n), -2.7 + (S / 2 - .55) * .95 * sin(pi * i / n)) for i in range(n + 1)] + [(S - .55, BED - .2), (S, BED - .2), (S, -.24), (0, -.24)], [], -1.76 if 0 else .3, 'limestone', '#9fae98')
        with r.at(T(.88, j * S, 0), Rot(pi / 2)):
            r.plate([(0, BED - .2), (.55, BED - .2)] + [(S / 2 - (S / 2 - .55) * cos(pi * i / n), -2.7 + (S / 2 - .55) * .95 * sin(pi * i / n)) for i in range(n + 1)] + [(S - .55, BED - .2), (S, BED - .2), (S, -.24), (0, -.24)], [], .3, 'limestone', '#9fae98')
        r.box((0, j * S, -3.6), (1.5, 1.0, 6.4), 'limestone', '#9fae98', 0)
# ---- the lamps
with r.record() as lampkit:
    r.lathe([(0, -.20), (.12, -.17), (.19, -.07), (.20, .02), (.17, .12), (.09, .19), (0, .21)], 'glaze', '#ffe9b8', n=12, light='globe')
    with r.to('V'): r.lathe([(.16, -.42), (.16, -.36), (.08, -.32), (.07, -.24), (.13, -.18), (.13, -.13)], 'brass', n=10); r.tube([(.0, 0, -.40), (.3, .1, -.42), (.9, .3, -.45)], .02, 'soot', n=5, caps=False)
r.parts = r.parts[:-len(lampkit.parts)]
for x, y in cols:
    sx = -1 if x > 0 else 1; p = (x + sx * 1.25, y + R.uniform(-.25, .25), BED + .45); r.again(lampkit.parts, T(*p), Rot(R.uniform(0, 6)))
    r.light('POINT', 'lamps', (p[0], p[1], p[2] + .05), R.uniform(150, 260), R.choice(['#8feadb', '#9cf0d6', '#86e2e0']), .18)
FISH = (2.5 - 1.25, 77.5)
# ---- the rowing boat, tied up in the fourth bay
def boat():
    L, B = 3.5, .66; NS = 7
    def hull(u, v, out=0):
        t = u * 2 - 1; w = B * (1 - abs(t) ** 2.6) ** .62 * (1 - .10 * (t > .5)); keel = -.20 + .20 * abs(t) ** 4; sheer = .30 + .14 * t * t; a = (v * 2 - 1); s = abs(a); k = s * NS; lap = (k % 1) * .016
        return ((w * sin(s * pi / 2) ** .8 + lap + out) * (1 if a > 0 else -1) * (1 if w > .001 else 0), t * L / 2 * (1 + .05 * s), keel + (sheer - keel) * (1 - cos(s * pi / 2)) ** .85 + (out * .3))
    r.grid(lambda u, v: hull(u, v, .012), 40, NS * 8, 'oak', '#c9a67a', uv=lambda u, v: (v * 1.9, u * L), angle=.3, flip=False)
    r.grid(lambda u, v: hull(u, v), 40, NS * 8, 'oak', '#d8b98c', uv=lambda u, v: (v * 1.9, u * L), angle=.3, flip=True)
    for s in (0, 1): r.tube([Vector(hull(i / 40, s, .012)) + Vector((0, 0, .01)) for i in range(41)], .022, 'oak', '#8a5a36', n=8)
    for i in range(1, 14):
        u = i / 14; r.tube([Vector(hull(u, k / 20, -.012)) + Vector((0, 0, .012)) for k in range(1, 20)], .012, 'oak', '#c49a6a', n=5)
    for y, w in ((-.95, .98), (.05, 1.22), (1.05, .9)): r.box((0, y, .16), (w, .22, .025), 'oak', '#d2ac78', .006, grain='long')
    for x in (-.14, 0, .14): r.box((x, 0, -.145), (.12, 2.3, .016), 'oak', '#b8946a', .003, grain='long')
    r.tube([(0, L / 2 + .02, -.02), (0, L / 2 + .07, .22), (0, L / 2 + .05, .52)], .03, 'oak', '#8a5a36', n=8); r.box((0, -L / 2 + .03, .24), (.42, .03, .36), 'oak', '#a87a4a', .008)
    for s, a in ((-1, .06), (1, -.04)):          # oars, shipped
        with r.at(T(s * .27, -.1, .23), Rot(a), Rot(.02, 'X')): r.tube([(0, -1.25, 0), (0, 1.0, 0)], .021, 'oak', '#e0c490', n=8); r.box((0, 1.28, 0), (.12, .60, .014), 'oak', '#e0c490', .006, grain='long')
    with r.at(T(.18, .05, .175)):                 # spirit stove and kettle
        r.lathe([(.055, 0), (.06, .01), (.05, .035), (.02, .04), (0, .04)], 'brass', n=18); [r.tube([(.075 * cos(a), .075 * sin(a), 0), (.055 * cos(a), .055 * sin(a), .075)], .004, 'soot', n=5) for a in (0, 2.1, 4.2)]
        r.lathe([(0, .075), (.085, .078), (.10, .10), (.095, .16), (.06, .20), (.03, .21), (.012, .215), (.012, .235), (0, .24)], 'paintmetal', '#3d6a8a', n=26); r.tube([(.09, 0, .12), (.13, 0, .15), (.15, 0, .20)], lambda t: .018 - .008 * t, 'paintmetal', '#3d6a8a', n=9); r.tube([(-.07, 0, .19), (-.05, 0, .28), (.05, 0, .28), (.07, 0, .19)], .006, 'soot', n=6)
    with r.at(T(-.22, .06, .178), Rot(.5)):       # a swollen paperback, face down
        for s in (-1, 1): r.grid(lambda u, v, s=s: (s * .10 * u, -.085 + .17 * v, .045 - .042 * u ** .7 + .004 * sin(v * 9)), 6, 5, 'cloth', '#c8583a', flip=s < 0, solid=False); r.grid(lambda u, v, s=s: (s * .095 * u, -.08 + .16 * v, .036 - .036 * u ** .7), 6, 3, 'plaster', '#e8dcc0', flip=s < 0)
    r.box((-.05, -.95, .20), (.5, .3, .06), 'cloth', '#6a7a94', .03, rot=.1)
BY = 17.5 + 2.5
with r.at(T(-1.82, BY, WAT + .06), Rot(.05)), r.to('B', 3): boat()
with r.to('V'): r.tube([(-1.80, BY + 1.80, WAT + .52), (-1.86, BY + 2.0, WAT + .30), (-2.0, BY + 2.18, WAT + .42), (-2.12, BY + 2.28, WAT + .95)], .012, 'cloth', '#c8b48c', n=6); r.lathe([(.545, 0), (.56, .012), (.56, .03), (.545, .042)], 'cloth', '#c8b48c', n=24, solid=False) if 0 else None
with r.at(T(-2.5, BY + 2.5, WAT + .92)), r.to('V'):
    for k in range(3): r.tube([(.535 * cos(a), .535 * sin(a), k * .024) for a in [6.283 * i / 32 for i in range(32)]], .013, 'cloth', '#c8b48c', closed=True, n=6)
# ---- the depth gauge: white enamel, black numerals, dated scratches
GY = 52.5
with r.at(T(2.5 - .545, GY, 0), Rot(-pi / 2)), r.to('B', 3):
    zof = lambda d: BED + d; r.box((0, 0, (zof(3) + zof(10)) / 2), (.20, .03, 7.1), 'glaze', '#f4f2ea', .006); [r.box((0, .02, zof(d)), (.30, .03, .04), 'brass', bevel=.004) for d in (3.4, 6.6, 9.8)]
    for d in range(30, 100):
        w = .13 if d % 10 == 0 else (.08 if d % 5 == 0 else .045); r.box((.095 - w / 2, -.017, zof(d / 10)), (w, .003, .008), 'soot', '#1a1a1a', 0)
        if d % 10 == 0 and d < 99:
            with r.at(T(-.045, -.0165, zof(d / 10) + .02)): r.text(str(d // 10), .13, 'soot', '#1a1a1a', .003)
with r.to('V'):
    def scratch(d, label):
        with r.at(T(2.5, GY, BED + d)):
            r.tube([(.525 * cos(a), .525 * sin(a), .004 * sin(a * 7)) for a in [pi + .30 + .035 * i for i in range(12)]], .004, 'plaster', '#fffaf0', n=4)
        with r.at(T(2.5, GY, BED + d + .02), Rot(pi + .50), T(.527, 0, 0), Rot(pi / 2)): r.text(label, .075, 'plaster', '#fffaf0', .003)
    for d, l in ((9.1, '874'), (8.4, '902'), (7.7, '655'), (7.1, '1070')): scratch(d, l)
# ---- the chalk tally
TY = 92.5
with r.at(T(-2.5, TY, 0)), r.to('V'):
    v, f = [], []
    for row in range(40):
        z = 2.18 - row * .034; smear = max(0, (row - 33) / 6); a = -.62; k = 0
        while a < .62 and k < 54:
            if k % 5 == 4: a0, a1, dz = a - .088, a - .004, .011
            else: a0 = a1 = a; dz = 0
            if R.random() > smear * .8:
                h = .024 + R.uniform(-.003, .003); w = .0045 * (1 + 2 * smear); rad = .533; n = len(v); q = R.uniform(-.004, .004)
                if dz: v += [(rad * cos(a0), rad * sin(a0), z + .002), (rad * cos(a1), rad * sin(a1), z + .018), (rad * cos(a1), rad * sin(a1), z + .022), (rad * cos(a0), rad * sin(a0), z + .006)]
                else: v += [(rad * cos(a0 - w), rad * sin(a0 - w), z), (rad * cos(a0 + w), rad * sin(a0 + w), z), (rad * cos(a0 + w + q), rad * sin(a0 + w + q), z + h), (rad * cos(a0 - w + q), rad * sin(a0 - w + q), z + h)]
                f.append((n, n + 1, n + 2, n + 3))
            a += .022 if k % 5 != 4 else .034; k += 1
    r.mesh(v, f, 'plaster', '#ffffff', flip=False)
# ---- standpipe, wheel, gauge
PX, PY = .62, 119.6
with r.at(T(PX, PY, 0)), r.to('B', 3):
    r.lathe([(.22, 0), (.22, .03), (.10, .035), (.085, .06), (.085, 1.30), (.12, 1.31), (.12, 1.36), (.085, 1.37), (.085, 1.75), (.06, 1.80), (.0, 1.81)], 'paintmetal', '#7a8a86', n=28); [r.lathe([(0, 0), (.018, 0), (.018, .02), (0, .02)], 'brass', n=6) if 0 else r.box((.17 * cos(a), .17 * sin(a), .045), (.035, .035, .03), 'soot', bevel=.004) for a in [k * pi / 3 for k in range(6)]]
    with r.at(T(0, 0, 1.05), Rot(pi / 2, 'X')): r.lathe([(.10, -.02), (.10, .10), (.07, .13), (.035, .15), (.03, .24), (0, .24)], 'paintmetal', '#7a8a86', n=24)
    with r.at(T(0, -.10, 1.58), Rot(pi / 2, 'X')): r.lathe([(0, -.02), (.12, -.02), (.135, 0), (.135, .045), (.125, .055), (.115, .05), (.115, .03), (0, .03)], 'brass', n=36); r.lathe([(0, .032), (.114, .032)], 'plaster', '#fbf8ee', n=36, solid=False)
    with r.at(T(0, -.1335, 1.58)):
        for k in range(21): a = radians(225 - 270 * k / 20); w = .022 if k % 5 == 0 else .012; m = .102 - w / 2; r.box((m * cos(a), 0, m * sin(a)), (.003, .002, w), 'soot', '#1a1a1a', 0) if 0 else r.tube([(.102 * cos(a), 0, .102 * sin(a)), ((.102 - w) * cos(a), 0, (.102 - w) * sin(a))], .0016, 'soot', '#1a1a1a', n=4)
    r.tube([(0, 0, 1.81), (0, 0, 2.5), (.10, 0, 2.6), (.95, 0, 2.6), (1.05, .1, 2.6), (1.05, 5.4, 2.6)], .05, 'paintmetal', '#7a8a86', n=14)
    r.tube([(.085, 0, .5), (.4, 0, .45), (.52, 0, .2), (.55, 0, -1.2), (.55, 0, -6)], .06, 'paintmetal', '#7a8a86', n=14)
with r.at(T(PX, PY - .26, 1.05)), r.part('wheel'):
    r.tube([(.20 * cos(a), 0, .20 * sin(a)) for a in [6.283 * k / 40 for k in range(40)]], .016, 'paintmetal', '#c8321e', closed=True, n=10); [r.tube([(.03 * cos(a), 0, .03 * sin(a)), (.12 * cos(a + .10), -.015, .12 * sin(a + .10)), (.20 * cos(a), 0, .20 * sin(a))], .011, 'paintmetal', '#c8321e', n=8) for a in [k * 6.283 / 5 for k in range(5)]]
    with r.at(Rot(pi / 2, 'X')): r.lathe([(0, -.03), (.045, -.03), (.045, .02), (.02, .025), (.02, .04), (0, .04)], 'brass', n=18)
with r.at(T(PX, PY - .140, 1.58)), r.part('needle'): r.box((0, 0, .035), (.006, .002, .10), 'soot', '#111111', 0); r.box((0, 0, 0), (.02, .004, .02), 'brass', bevel=.001)
r.conduit([(.93, .3, .024), (.93, PY - .02, .024), (.70, PY - .02, .024), (.70, PY - .02, 1.02)])
# ---- the fish: a slow ring round one lamp
with r.at(T(FISH[0], FISH[1], BED + 1.3)), r.part('fish'):
    for i in range(34):
        a = 6.283 * i / 34 + R.uniform(-.1, .1); q = R.uniform(.55, 1.5); z = R.uniform(-.7, .9); L = R.uniform(.07, .13)
        with r.at(T(q * cos(a), q * sin(a), z), Rot(a), Rot(R.uniform(-.1, .1), 'X')):
            r.grid(lambda u, v: (L * .13 * sin(6.283 * u) * sin(pi * min(1, v * 1.05 + .06)) ** .8, L * (v * 2 - 1), L * .32 * cos(6.283 * u) * sin(pi * min(1, v * 1.05 + .06)) ** .8), 6, 7, 'glaze', '#f0e2cc', closed_u=True, solid=True); r.mesh([(0, -L * .9, 0), (0, -L * 1.35, L * .3), (0, -L * 1.2, 0), (0, -L * 1.35, -L * .3)], [(0, 1, 2, 3), (3, 2, 1, 0)], 'glaze', '#e6d2b4')
r.light('AREA', 'night', (0, LEN + 5.4, 1.9), 260, '#ffa850', 2.2, aim=(0, LEN - 6, 1.0), size_y=3.6)
r.glows('globe', 'lamps', 0, 26); r.glows('way', 'night', .8, 1.6)
for y in (18, 62, 108): r.probe((0, y, 2.2), (-22.5, 0, BED), (22.5, LEN, 10.5))
r.meta.update(cell=18, water=dict(z=WAT, bed=BED, absorb=[.30, .075, .10]), fish=[FISH[0], FISH[1], BED + 1.3], path=[[0, .6, 0, .55], [0, 8, 0, .72], [0, 118.6, 0, .72], [-.25, 121, 0, .6], [0, LEN + .4, 0, .7]])
if __name__ == '__main__': r.main(dict(
    a=dict(pos=(0, 1.5, 1.65), aim=(-.4, 60, 2.6), fov=82), b=dict(pos=(.3, 17.6, 1.6), aim=(-2.1, 20.4, -.35), fov=70), c=dict(pos=(-.5, 50.9, 1.6), aim=(2.1, 52.6, .9), fov=65), d=dict(pos=(0, 60, 1.65), aim=(-40, 95, 4), fov=85),
    e=dict(pos=(-.1, 117.6, 1.65), aim=(.8, 121, 1.3), fov=70), f=dict(pos=(-.2, 91.5, 1.65), aim=(-2.2, 92.6, 1.5), fov=50)))
