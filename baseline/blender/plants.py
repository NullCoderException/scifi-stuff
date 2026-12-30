"""Trees and flowers. tree() is the orchard's, from The Funeral of a Ship."""
from kit import *
LEAF = {'green': ['#74ae50', '#87c45b', '#649948', '#9dd165', '#aed96b'], 'lemon': ['#5fa150', '#71b660', '#518b4a', '#83c465', '#96d16d'], 'pear': ['#9dcb5b', '#b5e26b', '#83b250', '#d1ec76', '#ecf480']}
def tree(r, seed, h=3.6, spread=2.3, pal='green', nl=1500, fruit=None, leaf=1.0, trunk='bark'):
    q = random.Random(seed); tips = []; nx = lambda a, b: q.uniform(a, b)
    def limb(p, d, L, rad, depth):
        n = 5 if depth < 2 else 4; pts = [p.copy()]; dd = d.copy()
        for i in range(n): dd = (dd + Vector((nx(-1, 1), nx(-1, 1), nx(-.6, 1))) * (.20 if depth else .10) + Vector((0, 0, .06 if depth < 2 else -.05))).normalized(); pts.append(pts[-1] + dd * L / n)
        r1 = rad * (.62 if depth < 3 else .3); smp = lambda t: pts[min(n - 1, int(t * n))].lerp(pts[min(n, int(t * n) + 1)], t * n - int(t * n)); r.tube(pts, lambda t: rad + (r1 - rad) * t + (.35 * rad * (1 - t * 3) ** 2 if depth == 0 and t < .33 else 0), trunk, '#ffffff' if depth < 2 else '#d8c4ae', n=[10, 7, 5, 4][min(depth, 3)], caps=False)
        if depth >= 2: tips.extend([(smp(t), dd.copy()) for t in ([.35, .6, .85, 1.0] if depth == 3 else [.7, 1.0])])
        if depth < 3:
            k = [q.choice([4, 5]), 4, 3][depth]
            for i in range(k):
                t = (.72 + .28 * i / k) if depth == 0 else .30 + .70 * (i + nx(0, .8)) / k; b = pts[-1] if t >= 1 else smp(min(t, .999)); a = 6.283 * i / k + nx(-.5, .5) + depth; side = Vector((cos(a), sin(a), 0)); limb(b, (dd * nx(.25, .6) + side * nx(.75, 1.05) + Vector((0, 0, nx(.05, .55)))).normalized(), L * nx(.62, .82) * (spread / 2.3 if depth == 0 else 1), rad * nx(.42, .56), depth + 1)
    limb(Vector((0, 0, -.05)), Vector((nx(-.1, .1), nx(-.1, .1), 1)).normalized(), h * .42, .13 * h / 3.6 * (.6 if h < 2 else 1), 0); k_ = h / 3.6; c = sum((p for p, _ in tips), Vector()) / len(tips); byc = {}
    for i in range(nl):
        p, d = q.choice(tips); p = p + Vector((q.gauss(0, .19), q.gauss(0, .19), q.gauss(-.02, .15))) * max(k_, .35); a = nx(0, 6.283); L = nx(.11, .18) * leaf; w = L * nx(.28, .36); ax = Vector((cos(a), sin(a), nx(-1.3, .1))).normalized(); sd = ax.cross(Vector((nx(-.6, .6), nx(-.6, .6), 1))).normalized(); up = sd.cross(ax); byc.setdefault(q.choice(LEAF[pal]), []).append((p, p + ax * L * .5 + sd * w + up * w * .5, p + ax * L, p + ax * L * .5 - sd * w + up * w * .5))
    leaves(r, byc, c)
    if fruit:
        for i in range(fruit[1]):
            p, d = q.choice(tips); p = p + Vector((nx(-.08, .08), nx(-.08, .08), -.07)) * max(k_, .4)
            with r.at(Matrix.Translation(p), Rot(nx(0, 6.28)), Rot(nx(-.2, .2), 'X'), Sc(fruit[2] if len(fruit) > 2 else 1)):
                if fruit[0] == 'pear': r.lathe([(0, -.055), (.026, -.05), (.036, -.03), (.034, -.008), (.02, .02), (.013, .038), (0, .045)], 'glaze', q.choice(['#d8c050', '#d8b850', '#c8b848']), n=9)
                else: r.lathe([(0, -.046), (.012, -.040), (.030, -.020), (.034, 0), (.028, .022), (.010, .038), (0, .042)], 'glaze', q.choice(['#ffd62e', '#ffdc48', '#f8c820']), n=10)
def leaves(r, byc, c):
    for col, L_ in byc.items():
        me = bpy.data.meshes.new('lv'); me.from_pydata([tuple(x) for l in L_ for x in l], [], [tuple(i * 4 + j for j in range(4)) for i in range(len(L_))]); me.update(); ul = me.uv_layers.new(name='uv0'); ul.data.foreach_set('uv', np.array([(.05 + a, .02 + b) for _ in L_ for a, b in ((0, 0), (.03, .05), (0, .1), (-.03, .05))], np.float32).ravel()); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); nn = []
        for l in L_:
            for x in l: o = (x - c); o.normalize(); nn.append(tuple((o + Vector((0, 0, .55))).normalized()))
        me.normals_split_custom_set(nn); r.obj(me, 'leaf', col, True, smooth=True)
def tufts(r, spots, q, cols=('#5d7a34', '#4c6c2c', '#7a8a3e', '#6a8438'), h=(.06, .2)):
    """grass and stems as crossed blades, one mesh a colour"""
    B = {}
    for x, y, z in spots:
        v, f = B.setdefault(q.choice(cols), ([], [])); k = q.uniform(*h); a = q.uniform(0, 6.28)
        for j in range(5): b = a + j * 1.25; dx, dy = cos(b), sin(b); n = len(v); v += [(x - dy * .008, y + dx * .008, z), (x + dy * .008, y - dx * .008, z), (x + dx * k * .5, y + dy * k * .5, z + k)]; f.append((n, n + 1, n + 2))
    for c, (v, f) in B.items(): r.mesh(v, f, 'leaf', c, uv=[(.05, .02)] * len(v))
def blooms(r, spots, q, cols, size=.03):
    B = {}
    for x, y, z in spots:
        v, f = B.setdefault(q.choice(cols), ([], [])); s = size * q.uniform(.7, 1.2); n = len(v); tx, ty = q.uniform(-.4, .4), q.uniform(-.4, .1); v += [(x + s * cos(a) * (1 if k % 2 else .55), y + s * sin(a) * (1 if k % 2 else .55), z + s * (tx * cos(a) + ty * sin(a))) for k, a in enumerate([6.283 * j / 10 for j in range(10)])]; f.append(tuple(range(n, n + 10)))
    for c, (v, f) in B.items(): r.mesh(v, f, 'leaf', c, uv=[(.05, .02)] * len(v))
