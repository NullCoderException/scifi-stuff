"""3. The orchard."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
r = Room('orchard', ['lamps', 'sky', 'night'], 5)
LEN, HW, SP, HT, BAY = 114.0, 12.5, 2.6, 10.6, 3.0; NB = int(LEN / BAY)
IRON = '#dfe6dc'
def roof(t): a = pi * t; return (HW * cos(pi - a), SP + HT * sin(a) ** .92)         # t 0..1 left to right
# ground: turf under leaves, a flagged path with brick edging
with r.to('B'):
    N_ = 38; bump = lambda x, y: .10 * sin(x * .9 + 1) * sin(y * .23) * min(1, max(0, (abs(x) - 1.6) / 1.5)) + .10 * max(0, 1 - abs((abs(x) - 4.4) / 1.0)) + .10 * max(0, 1 - abs((abs(x) - 9.2) / 1.0))
    for s in (-1, 1): r.grid(lambda u, v, s=s: (s * (1.72 + (HW - 1.72) * u), v * LEN, bump(s * (1.72 + (HW - 1.72) * u), v * LEN)), 26, 190, 'litter', '#ffffff', flip=s < 0)
    y = 0
    while y < LEN:
        d = R.uniform(.55, .95); xs = [-1.5] + sorted(R.sample([-.9, -.5, -.1, .35, .8], 2)) + [1.5]
        for a, b in zip(xs, xs[1:]): r.box(((a + b) / 2, y + d / 2, -.04 + R.uniform(-.006, .006)), (b - a - .025, d - .025, .10), 'limestone', R.choice(['#ddd2c0', '#cfc4b2', '#e4dac8', '#c4bba8']), .012, seg=1)
        y += d
    for s in (-1, 1):
        for k in range(int(LEN / .23)): r.box((s * 1.62, .115 + k * .23, .02 + R.uniform(-.008, .008)), (.11, .215, .14), 'brick', '#e8c8b4', .01, seg=1, rot=R.uniform(-.03, .03))
    r.box((0, LEN / 2, -.12), (3.6, LEN, .04), 'soot', '#6a5a48', 0)
# iron and glass
with r.to('A'):
    for i in range(NB + 1):
        y = i * BAY; pts = [(-HW, y, 0), (-HW, y, 1.3)] + [(roof(k / 40)[0], y, roof(k / 40)[1]) for k in range(41)] + [(HW, y, 1.3), (HW, y, 0)]; big = i % 3 == 0
        r.sweep([(-.05 - .03 * big, -.12 - .1 * big), (.05 + .03 * big, -.12 - .1 * big), (.05 + .03 * big, .12), (-.05 - .03 * big, .12)], pts, 'paintmetal', IRON, side=lambda i: (0, 1, 0))
        if big:            # a tie and a king rod, with a little scrollwork
            zt = roof(.18)[1]; xt = roof(.18)[0]; r.tube([(xt, y, zt), (-xt, y, zt)], .032, 'paintmetal', IRON, n=8); r.tube([(0, y, zt), (0, y, roof(.5)[1])], .025, 'paintmetal', IRON, n=8)
            for s in (-1, 1):
                r.tube([(0, y, zt + .1), (s * 4.2, y, roof(.5 + s * .115)[1])], .02, 'paintmetal', IRON, n=6); c = s * 1.0
                r.tube([(c + (.55 - .45 * t) * cos(9 * t) * s, y, zt + .62 + (.55 - .45 * t) * sin(9 * t)) for t in [k / 26 for k in range(27)]], .016, 'paintmetal', IRON, n=6)
    for k in range(1, 20): x, z = roof(k / 20); r.box((x, LEN / 2, z + .10), (.055, LEN, .055), 'paintmetal', IRON, 0)
    for s in (-1, 1):
        r.box((s * HW, LEN / 2, .2), (.42, LEN, 1.4), 'brick', '#e8cbb8', .02); r.box((s * HW, LEN / 2, .93), (.5, LEN, .08), 'limestone', '#ddd0bc', .015); r.box((s * HW, LEN / 2, SP), (.14, LEN, .14), 'paintmetal', IRON, .01); r.box((s * HW, LEN / 2, 1.8), (.06, LEN, .05), 'paintmetal', IRON, 0)
        for i in range(NB * 3): r.box((s * HW, (i + .5) * BAY / 3, 1.78), (.035, .035, 1.7), 'paintmetal', IRON, 0) if 0 else None
with r.to('V'):
    for i in range(NB):      # glazing bars
        for q in (1, 2): r.tube([(roof(k / 20)[0], (i + q / 3) * BAY, roof(k / 20)[1] + .10) for k in range(21)], .014, 'paintmetal', IRON, n=4, caps=False)
def endwall(y, holes, t):
    n = 40; return r.plate([(-HW - .1, 0), (HW + .1, 0)] + [((HW + .1) * cos(pi * k / n), SP + (HT + .1) * abs(sin(pi * k / n)) ** .92) for k in range(n + 1)], holes, .5, 'limestone', t)
ar = lambda w, h: [(-w / 2, 0), (w / 2, 0)] + [(w / 2 * cos(pi * i / 16), h - w / 2 + w / 2 * sin(pi * i / 16)) for i in range(17)]
with r.to('A'):
    with r.at(T(0, LEN, 0)): endwall(LEN, [ar(2.9, 4.2)], '#efe2cf')
    with r.at(T(0, 0, 0), Rot(pi)): endwall(0, [ar(4.6, 6.4)], '#e8cbb8')
    with r.at(T(0, LEN - .05, 0)): r.plate(ar(3.5, 4.5), [ar(2.9, 4.2)], .1, 'limestone', '#e6d8c2', .02)
    for s in (-1, 1): r.box((s * 7.2, LEN - .06, .10), (10.7, .3, .7), 'limestone', '#e6d8c2', .02); r.box((s * 7.5, .06, .10), (10.2, .3, .7), 'limestone', '#e6d8c2', .02)
    r.box((0, -.7, 3.4), (5, .1, 7), 'walnut', bevel=0)
    # steps going down to the water
    for k in range(9): r.box((0, LEN + .75 + k * .34, -.10 - k * .18), (2.9, .36, .2), 'limestone', '#cfc4b4', .012)
    for s in (-1, 1): r.box((s * 1.55, LEN + 2.4, 1.2), (.2, 4.2, 6.5), 'zellige', '#7fb8b4', 0)
    r.box((0, LEN + 2.4, 4.4), (3.2, 4.2, .2), 'plaster', '#cfe0d8', 0)
r.mesh([(-1.45, LEN + 4.4, -2), (1.45, LEN + 4.4, -2), (1.45, LEN + 4.4, 4.3), (-1.45, LEN + 4.4, 4.3)], [(0, 1, 2, 3)], 'glaze', '#6fe0d8', light='way')
# ---- trees
LEAF = {'gold': ['#e0a52e', '#e8b84a', '#d18f28', '#c9a83c', '#b9b14a'], 'fire': ['#c9501f', '#d8702a', '#a83a1c', '#e09030', '#b8602a'], 'late': ['#8d9a3a', '#a8a63e', '#c9a83c', '#d8952c', '#76843a'], 'rust': ['#8a4322', '#a8582a', '#c07a34', '#7a3a20', '#d09a44']}
def tree(seed, h=3.6, spread=2.3, pal='gold', nl=1500, fruit=None, old=False, fine=True):
    q = random.Random(seed); tips = []; nx = lambda a, b: q.uniform(a, b)
    def limb(p, d, L, rad, depth):
        n = 5 if depth < 2 else 4; pts = [p.copy()]; dd = d.copy()
        for i in range(n):
            dd = (dd + Vector((nx(-1, 1), nx(-1, 1), nx(-.6, 1))) * (.20 if depth else .10) + Vector((0, 0, .06 if depth < 2 else -.05))).normalized(); pts.append(pts[-1] + dd * L / n)
        r1 = rad * (.62 if depth < 3 else .3); smp = lambda t: pts[min(n - 1, int(t * n))].lerp(pts[min(n, int(t * n) + 1)], t * n - int(t * n))
        r.tube(pts, lambda t: rad + (r1 - rad) * t + (.35 * rad * (1 - t * 3) ** 2 if depth == 0 and t < .33 else 0), 'bark', '#ffffff' if depth < 2 else '#d8c4ae', n=[11, 8, 5, 4][min(depth, 3)], caps=False)
        if depth >= 2: tips.extend([(smp(t), dd.copy()) for t in ([.35, .6, .85, 1.0] if depth == 3 else [.7, 1.0])])
        if depth < 3:
            k = [q.choice([4, 5]) + old, 4, 4][depth]
            for i in range(k):
                t = (.72 + .28 * i / k) if depth == 0 else .30 + .70 * (i + nx(0, .8)) / k; b = pts[-1] if t >= 1 else smp(min(t, .999)); a = 6.283 * i / k + nx(-.5, .5) + depth; side = Vector((cos(a), sin(a), 0)); nd = (dd * nx(.25, .6) + side * nx(.75, 1.05) + Vector((0, 0, nx(.05, .55)))).normalized(); limb(b, nd, L * nx(.62, .82) * (spread / 2.3 if depth == 0 else 1), rad * nx(.42, .56), depth + 1)
    limb(Vector((0, 0, -.05)), Vector((nx(-.12, .12), nx(-.12, .12), 1)).normalized(), h * .42, .13 * h / 3.6 * (1.7 if old else 1), 0)
    c = sum((p for p, _ in tips), Vector()) / len(tips); v, f, uv, cols = [], [], [], []; byc = {}
    for i in range(nl):
        p, d = q.choice(tips); p = p + Vector((q.gauss(0, .19), q.gauss(0, .19), q.gauss(-.02, .15))); a = nx(0, 6.283); L = nx(.11, .18) * (1 if fine else 1.35); w = L * nx(.25, .33); ax = Vector((cos(a), sin(a), nx(-1.3, .1))).normalized(); sd = ax.cross(Vector((nx(-.6, .6), nx(-.6, .6), 1))).normalized(); up = sd.cross(ax); byc.setdefault(q.choice(LEAF[pal]), []).append((p, p + ax * L * .28 + sd * w * .82 + up * w * .4, p + ax * L * .62 + sd * w * .80 + up * w * .35, p + ax * L - up * w * .3, p + ax * L * .62 - sd * w * .80 + up * w * .35, p + ax * L * .28 - sd * w * .82 + up * w * .4) if fine else (p, p + ax * L * .5 + sd * w + up * w * .5, p + ax * L, p + ax * L * .5 - sd * w + up * w * .5))
    for col, L_ in byc.items():
        me = bpy.data.meshes.new('lv'); V_ = [tuple(x) for l in L_ for x in l]; K_ = 6 if fine else 4; me.from_pydata(V_, [], [tuple(i * K_ + j for j in range(K_)) for i in range(len(L_))]); me.update(); ul = me.uv_layers.new(name='uv0'); ul.data.foreach_set('uv', np.array([(.05 + a, .02 + b) for i in range(len(L_)) for a, b in (((0, 0), (.025, .028), (.025, .062), (0, .1), (-.025, .062), (-.025, .028)) if fine else ((0, 0), (.03, .05), (0, .1), (-.03, .05)))], np.float32).ravel())
        me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); nn = []
        for l in L_:
            for x in l: o = (x - c); o.normalize(); o = (o + Vector((0, 0, .55))).normalized(); nn.append(tuple(o))
        me.normals_split_custom_set(nn); r.obj(me, 'leaf', col, True, smooth=True)
    if fruit:
        for i in range(fruit[1]):
            p, d = q.choice(tips); p = p + Vector((nx(-.08, .08), nx(-.08, .08), -.07))
            with r.at(Matrix.Translation(p), Rot(nx(0, 6.28)), Rot(nx(-.2, .2), 'X')):
                if fruit[0] == 'pear': r.lathe([(0, -.055), (.026, -.05), (.036, -.03), (.034, -.008), (.02, .02), (.013, .038), (0, .045)], 'glaze', q.choice(['#c9b04a', '#d8b850', '#b8a048', '#c98a3a']), n=9)
                else: r.lathe([(0, -.030), (.022, -.032), (.038, -.012), (.038, .008), (.024, .026), (0, .020)], 'glaze', q.choice(['#a8281c', '#b83a22', '#c8582a', '#9a2420']), n=9)
                r.tube([(0, 0, .03), (.004, 0, .075)], .0025, 'bark', n=3, caps=False)
VARS = {}
with r.to('V'):
    for kind, pals in (('pear', ('gold', 'gold', 'late', 'rust')), ('apple', ('fire', 'late', 'fire', 'gold'))):
        for fine in (True, False):
            VARS[kind, fine] = []
            for i, pl in enumerate(pals if fine else pals[:3]):
                with r.record() as c: tree(100 + i + 40 * (kind == 'apple') + 200 * (not fine), R.uniform(6.0, 6.8) if kind == 'pear' else R.uniform(5.4, 6.0), 2.7 if kind == 'pear' else 3.1, pl, (5600, 4600, 6000, 3800)[i] if fine else 2600, (kind, 34 if fine else 12), fine=fine)
                VARS[kind, fine].append(c.parts); r.parts = r.parts[:-len(c.parts)]
OLD = (-4.4, 61.0)
for s, kind in ((-1, 'pear'), (1, 'apple')):
    for x in (3.9, 8.9):
        for i in range(19):
            y = 6 + i * 5.5 + R.uniform(-.25, .25)
            if s < 0 and x < 5 and abs(y - OLD[1]) < 4.5: continue
            if (y > LEN - 13 and s < 0) or (y > 97 and s > 0): continue
            sc = R.uniform(.88, 1.12); m = T(s * x + R.uniform(-.2, .2), y, .08) @ Rot(R.uniform(0, 6.28)) @ Sc(sc); r.parts += [dict(p, w=m @ p['w']) for p in R.choice(VARS[kind, x < 5])]
with r.at(T(OLD[0], OLD[1], .1)), r.to('V'): tree(777, 8.4, 3.0, 'gold', 9000, ('pear', 40), old=True)
# the pear by the door: a low branch you can reach
with r.at(T(-3.4, 104.6, .05)), r.to('V'):
    tree(909, 4.6, 2.0, 'gold', 3000, ('pear', 30)); r.tube([(.1, 0, 1.25), (.7, -.1, 1.5), (1.3, -.15, 1.52), (1.75, -.2, 1.42)], lambda t: .03 - .018 * t, 'bark', n=6)
    for k in range(46): p = Vector((R.uniform(.7, 1.9), R.uniform(-.38, .05), R.uniform(1.32, 1.62))); a = R.uniform(0, 6.28); d = Vector((cos(a), sin(a), -.7)).normalized() * .1; sd = d.cross(Vector((0, 0, 1))).normalized() * .03; r.mesh([p, p + d * .5 + sd, p + d, p + d * .5 - sd], [(0, 1, 2, 3)], 'leaf', R.choice(LEAF['gold']), uv=[(.05, .02), (.08, .07), (.05, .12), (.02, .07)])
def pear():
    r.lathe([(0, -.058), (.018, -.056), (.032, -.044), (.038, -.026), (.036, -.006), (.027, .014), (.018, .032), (.012, .044), (0, .048)], 'glaze', '#d8b44a', n=28); r.tube([(0, 0, .044), (.004, 0, .068), (.012, 0, .088)], .0026, 'bark', n=6)
with r.at(T(-1.72, 104.4, 1.36)), r.part('pear', (0, 0, 0)): pear()
with r.at(T(-1.98, 104.5, 1.38), Rot(1)), r.to('V'): pear()
# fallen leaves on the path, deeper round the bench
with r.to('V'):
    G = {}
    for i in range(9000):
        if i < 6000: x, y, z = R.gauss(0, 1) * 1.1, R.uniform(.5, LEN - .5), .012
        elif i < 8000: x, y, z = R.choice((-1, 1)) * R.uniform(1.3, 1.75), R.uniform(.5, LEN - .5), .055 + R.uniform(0, .05)
        else: x, y = OLD[0] + R.gauss(1.3, .8), OLD[1] + R.gauss(0, 1.1); z = .13 + R.uniform(0, .05)
        if abs(x) > 1.8 and i < 8000: continue
        a = R.uniform(0, 6.28); L = R.uniform(.07, .125); w = L * .3; ca, sa = cos(a), sin(a); t = R.uniform(-.02, .03); G.setdefault(R.choice(LEAF['gold'] + LEAF['rust'] + LEAF['fire']), []).append([(x, y, z + .004), (x + ca * L * .5 - sa * w, y + sa * L * .5 + ca * w, z + .012 + t * .3), (x + ca * L, y + sa * L, z + .006 + max(0, t)), (x + ca * L * .5 + sa * w, y + sa * L * .5 - ca * w, z + .010)])
    for c, L_ in G.items(): r.mesh([p for l in L_ for p in l], [(k * 4 + 3, k * 4 + 2, k * 4 + 1, k * 4) if 0 else (k * 4, k * 4 + 3, k * 4 + 2, k * 4 + 1) for k in range(len(L_))], 'leaf', c, uv=[q for _ in L_ for q in ((.05, .02), (.02, .07), (.05, .12), (.08, .07))], smooth=False)
    for i in range(2600):      # tufts of grass at the path's edge and round the trunks
        s = R.choice((-1, 1)); x = s * (1.75 + abs(R.gauss(0, 1)) * 1.6); y = R.uniform(0, LEN); z = .02; q = R.uniform(.06, .20); a = R.uniform(0, 6.28); v, f = [], []
        for k in range(5): b = a + k * 1.25; dx, dy = cos(b), sin(b); n = len(v); v += [(x - dy * .006, y + dx * .006, z), (x + dy * .006, y - dx * .006, z), (x + dx * q * .5, y + dy * q * .5, z + q)]; f.append((n, n + 1, n + 2))
        r.mesh(v, f, 'leaf', R.choice(['#6a7a34', '#59692c', '#8a8a3e', '#7a8436']), uv=[(.05, .02)] * len(v))
# ladder, three legs, set into a pear tree
with r.at(T(-3.1, 28.6, .05), Rot(-.75)), r.to('B', 3):
    H = 3.1; lean = .75
    for s in (-1, 1): r.tube([(s * .42, 0, 0), (s * .14, lean, H)], .028, 'oak', '#d9c2a0', n=8)
    r.tube([(0, lean + 1.25, 0), (0, lean, H)], .026, 'oak', '#d9c2a0', n=8); r.box((0, lean, H), (.36, .10, .06), 'oak', '#d9c2a0', .01)
    for k in range(9): t = (k + 1) / 10; w = .42 - .28 * t; r.box((0, lean * t, H * t), (2 * w + .06, .07, .03), 'oak', '#cdb48e', .006, grain='long')
    with r.at(T(.30, lean * .86, H * .93)):       # the picking bag
        r.grid(lambda u, v: ((.13 + .05 * sin(pi * v) + .012 * sin(6.28 * u * 5 + 2)) * cos(6.283 * u), (.09 + .04 * sin(pi * v)) * sin(6.283 * u) - .02, -.50 + .42 * v - .04 * cos(6.28 * u) * (1 - v)), 28, 10, 'cloth', '#b8a888', closed_u=True); r.mesh([(.12 * cos(k * .63), .09 * sin(k * .63) - .02, -.30) for k in range(10)], [tuple(range(10))], 'cloth', '#5a4a38')
        r.tube([(-.13, 0, -.08), (-.16, .03, .10), (-.30, .05, .16), (-.17, 0, .12), (.12, -.02, -.08)], .012, 'cloth', '#8a7454', n=6); [r.lathe([(0, -.03), (.026, -.022), (.03, 0), (.014, .03), (0, .034)], 'bark', '#8a6a4a', n=9) if 0 else r.box((R.uniform(-.07, .07), R.uniform(-.06, .03), -.27), (.05, .05, .055), 'bark', '#9a7a58', .02) for _ in range(9)]
# the bench under the oldest tree
with r.at(T(-2.35, 61.4, .06), Rot(pi / 2 - .06)), r.to('B', 3):      # faces the path; local -y is the front
    G_ = '#4f7a4a'
    for k in range(5): r.box((0, -.20 + k * .1, .44), (1.6, .075, .022), 'paintmetal', G_, .006)
    for k in range(4): r.box((0, .27 + k * .025, .55 + k * .11), (1.6, .022, .075), 'paintmetal', G_, .006)
    for s in (-1, 1):
        r.tube([(s * .74, -.24, 0), (s * .74, -.22, .22), (s * .74, -.24, .43), (s * .74, .24, .43), (s * .74, .36, .95)], .018, 'paintmetal', G_, n=8); r.tube([(s * .74, .24, .43), (s * .74, .34, .2), (s * .74, .38, 0)], .018, 'paintmetal', G_, n=8); r.tube([(s * .74, -.22, .43), (s * .74, -.30, .56), (s * .74, -.24, .68), (s * .74, .05, .68), (s * .74, .28, .64)], .016, 'paintmetal', G_, n=8)
    r.box((0, .328, .885), (.15, .006, .055), 'brass', bevel=.002)
    with r.at(T(-.045, .324, .876)): r.text('For', .026, 'soot', depth=.002, align='CENTER')
    with r.at(T(.028, .324, .876)): r.text('Annick', .022, 'soot', depth=.002, align='CENTER') if 0 else None
with r.to('V'), r.at(T(-2.35, 61.4, .06), Rot(pi / 2 - .06)):
    for i in range(130): x, y, a, L = R.gauss(.1, .34), R.uniform(-.2, .2), R.uniform(0, 6.28), R.uniform(.07, .12); x = max(-.7, min(.7, x)); z = .458 + abs(R.gauss(0, .018)); r.mesh([(x, y, z), (x + cos(a) * L * .5 + sin(a) * L * .3, y + sin(a) * L * .5 - cos(a) * L * .3, z + .008), (x + cos(a) * L, y + sin(a) * L, z + .003), (x + cos(a) * L * .5 - sin(a) * L * .3, y + sin(a) * L * .5 + cos(a) * L * .3, z + .008)], [(0, 1, 2, 3)], 'leaf', R.choice(LEAF['gold'] + LEAF['late']), uv=[(.05, .02), (.08, .07), (.05, .12), (.02, .07)])
# the potting shed, whitewashed, and the grading table in front of it
SX, SY = 4.6, 101.5
with r.at(T(SX, SY, .02), Rot(pi / 2)):              # local -y faces the path (world -x) ... turned so its front wall runs along the path
    pass
with r.to('A'):
    r.box((5.6, 105.5, 1.4), (4.0, 9.5, 2.8), 'plaster', '#fbf7ee', .03); r.box((5.6, 105.5, 2.86), (4.5, 10.0, .12), 'soot', '#a8b0a8', .02)
with r.at(T(3.55, 105.2, 0), Rot(-pi / 2)), r.to('B', 2.5):   # local -y looks at the path, x runs towards the start
    r.box((2.9, -.03, 1.05), (1.0, .06, 2.1), 'paintmetal', '#4f7a6a', .012); r.box((2.9, -.05, 2.2), (1.3, .12, .14), 'oak', '#d9c2a0', .01)
    with r.at(T(-1.2, -.62, 0)):
        r.box((0, 0, .84), (2.6, .78, .05), 'oak', '#d9c2a0', .008); r.box((0, 0, .872), (2.62, .80, .012), 'paintmetal', '#c8ccc8', .003); [r.box((x, y, .41), (.08, .08, .82), 'oak', '#d9c2a0', .008) for x in (-1.2, 1.2) for y in (-.3, .3)]; r.box((0, 0, .22), (2.4, .6, .03), 'oak', '#c9ae88', .006)
        for k in range(6): q = .030 + k * .008; r.tube([(-.95 + k * .15 + q * cos(a), .16 + q * sin(a), .888) for a in [6.283 * j / 20 for j in range(20)]], .007, 'oak', '#d9b27e', closed=True, n=6)
        r.box((.25, -.1, .888), (.13, .09, .018), 'soot', '#222222', .003); r.box((.45, -.08, .885), (.07, .04, .02), 'oak', bevel=.004); r.lathe([(.0, 0)], 'oak') if 0 else r.tube([(.45, -.08, .89), (.45, -.08, .96)], lambda t: .010 + .008 * t, 'walnut', n=10)
        for i, (px, tx) in enumerate(((.98, 'FIRSTS'), (-.35, 'SECONDS'))):
            pass
    for x0, tx, n in ((.75, 'FIRSTS', 3), (-3.35, 'SECONDS', 4)):
        for k in range(n):
            with r.at(T(x0 + R.uniform(-.02, .02), -.42, .01 + k * .31), Rot(R.uniform(-.04, .04))):
                for z in (.04, .14, .24):
                    for s in (-1, 1): r.box((0, s * .20, z), (.62, .012, .082), 'oak', '#e0cba8', .002, grain='long'); r.box((s * .305, 0, z), (.012, .40, .082), 'oak', '#e0cba8', .002)
                r.box((0, 0, .01), (.60, .39, .012), 'oak', '#d8c09a', 0); [r.box((a * .285, b * .185, .15), (.03, .02, .29), 'oak', '#d8c09a', 0) for a in (-1, 1) for b in (-1, 1)]
                with r.at(T(0, -.2085, .115)): r.text(tx, .068, 'soot', '#444444', .0016)
        with r.at(T(x0, -.42, .01 + n * .31 - .12)), r.to('V'):
            for a in range(7):
                for b in range(4):
                    with r.at(T(-.25 + a * .083, -.14 + b * .092, .02 + R.uniform(0, .03)), Rot(R.uniform(0, 6)), Rot(R.uniform(.9, 1.6), 'X')): r.lathe([(0, -.055), (.026, -.05), (.036, -.03), (.034, -.008), (.02, .02), (.013, .038), (0, .045)], 'glaze', R.choice(['#c9b04a', '#d8b850', '#b8a048']), n=10)
    with r.at(T(-1.2, -.02, 1.46)):              # the knife switch
        r.box((0, 0, 0), (.24, .03, .36), 'soot', '#8a8f92', .006); [r.box((x, -.025, z), (.028, .03, .05), 'copper', bevel=.004) for x in (-.05, .05) for z in (-.09, .10)]
    r.light('POINT', 'lamps', (-1.2, -.7, 2.4), 12, kelvin(2700), .05)
    with r.at(T(-1.2, -.36, 2.55)): r.tube([(0, .34, 0), (0, .1, .06), (0, 0, 0)], .012, 'soot', n=6); r.lathe([(.16, -.08), (.05, .02), (.03, .05), (0, .05)], 'paintmetal', '#4f7a6a', n=20); 
    with r.at(T(-1.2, -.36, 2.44)): r.lathe([(0, -.05), (.03, -.03), (.03, .01), (.015, .04)], 'glaze', '#ffdca0', n=12, light='bulb')
    r.conduit([(-1.2, -.03, 1.66), (-1.2, -.03, 2.62), (4.6, -.03, 2.62)] if 1 else [])
with r.at(T(3.55, 105.2, 0), Rot(-pi / 2), T(-1.2, -.055, 1.36)), r.part('knife'):
    for x in (-.05, .05): r.box((x, 0, .10), (.012, .02, .22), 'copper', bevel=.002)
    r.box((0, 0, .205), (.14, .022, .02), 'soot', bevel=.003); r.lathe([(0, .21), (.014, .215), (.018, .25), (.015, .30), (0, .315)], 'walnut', '#d8a070', n=16)
r.conduit([(3.42, 100.6, 2.62), (3.42, 100.6, .10), (1.78, 100.6, .10), (1.78, .8, .10)])
# one green pane among the clear ones
GX, GY = roof(.62); 
def gp(u, v): t = .60 + .05 * u; x, z = roof(t); return (x, 48 + v, z + .11)
r.grid(gp, 4, 1, 'glaze', '#2f9a4a', light='green')
# lights: a bank of lamps along the right-hand slope, standing in for an afternoon
with r.to('E'): pass
for i in range(NB):
    for t0 in (.70, .78, .86):
        r.grid(lambda u, v: (lambda p: (p[0] * 1.035, (i + .18 + .64 * v) * BAY, SP + (p[1] - SP) * 1.04 + .25))(roof(t0 + .045 * u)), 3, 1, 'glaze', '#ffd7a0', light='roof')
sd = Vector((-.80, .16, -.50)).normalized(); r.light('SUN', 'lamps', (40, 50, 40), 17, kelvin(4100), aim=tuple(Vector((40, 50, 40)) + sd), angle=.035)
r.light('AREA', 'lamps', (HW + 1, LEN / 2, 9), 1900, kelvin(4200), 7, aim=(0, LEN / 2, 1), size_y=LEN)
r.light('AREA', 'sky', (-HW - 6, LEN / 2, 9), 2100, '#8fb8ff', 14, aim=(0, LEN / 2, 1), size_y=LEN + 10)
g = Vector(gp(.5, .5)); r.light('SPOT', 'lamps', tuple(g + Vector((0, 0, -.3))), 1500, '#30ff60', .02, aim=(.25, 51, 0), cone=.10, blend=.2)
r.light('AREA', 'night', (0, LEN + 4.2, 1.2), 240, '#58e0d8', 2.8, aim=(0, LEN - 6, 1), size_y=4.4)
r.glows('roof', 'lamps', 0, 9); r.glows('way', 'night', .8, 1.0); r.glows('green', 'lamps', 0, 1.6); r.glows('bulb', 'lamps', 0, 14)
r.probe((0, 32, 2.2), (-12.5, 0, 0), (12.5, 114, 12)); r.probe((0, 88, 2.2), (-12.5, 0, 0), (12.5, 114, 12))
hit = g + sd * (g.z / -sd.z); print('green patch at', hit)
r.meta.update(cell=9, sun=list(sd), path=[[0, 2.5, 0, 1.3], [0, 60, 0, 1.35], [0, 98, 0, 1.35], [.7, 104, 0, 1.0], [0, 110, 0, 1.2], [0, 113.6, 0, .9]])
if __name__ == '__main__': r.main(dict(
    a=dict(pos=(0, 3, 1.65), aim=(-.6, 50, 4.2), fov=82), b=dict(pos=(.5, 24.5, 1.65), aim=(-3.6, 30, 1.9), fov=75), c=dict(pos=(.9, 58.6, 1.6), aim=(-3.6, 61.5, 1.6), fov=75), d=dict(pos=(.2, 102.6, 1.65), aim=(3.8, 106.4, 1.2), fov=75),
    e=dict(pos=(0, 80, 1.65), aim=(1, 114, 3), fov=80), f=dict(pos=(-.2, 103.2, 1.65), aim=(-1.9, 104.6, 1.35), fov=55), n=dict(pos=(0, 88, 1.65), aim=(0, 114, 4), fov=80, on=['night', 'sky'], exposure=2)))
