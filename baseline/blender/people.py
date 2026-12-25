"""The people, carved as distance fields: one puppet with eleven moving parts, dressed twice (Peg, and Sixty at the end), plus the heads for the portraits.
Every part's origin is the joint it turns on. Faces look down -y. src/puppet.js puts them back together."""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from kit import *
from skimage.measure import marching_cubes
A = np.array
def sph(p, c, r): return np.linalg.norm(p - A(c), axis=1) - r
def ell(p, c, r): q = (p - A(c)) / A(r); k = np.linalg.norm(q, axis=1); return (k - 1) * min(r) * (1 + .35 * np.clip(k - 1, 0, 1))
def cap(p, a, b, r0, r1=None):
    a, b = A(a, float), A(b, float); d = b - a; h = np.clip((p - a) @ d / (d @ d), 0, 1); return np.linalg.norm(p - a - h[:, None] * d, axis=1) - (r0 + ((r1 if r1 is not None else r0) - r0) * h)
def smin(a, b, k): h = np.clip(.5 + .5 * (b - a) / k, 0, 1); return b * (1 - h) + a * h - k * h * (1 - h)
def cut(a, b, k=.004): return -smin(-a, b, k)
def many(k, *d):
    o = d[0]
    for x in d[1:]: o = smin(o, x, k)
    return o
def carve(r, f, lo, hi, step, mat, tint, uv=1.0):
    """distance field -> smooth mesh"""
    n = [int((b - a) / step) + 2 for a, b in zip(lo, hi)]; ax = [a + step * np.arange(k) for a, k in zip(lo, n)]; G = np.stack(np.meshgrid(*ax, indexing='ij'), -1).reshape(-1, 3); D = np.concatenate([f(G[i:i + 400000]) for i in range(0, len(G), 400000)]).reshape(n)
    V, F, _, _ = marching_cubes(D, 0, spacing=(step,) * 3); V = V + A(lo); e = step * .5; N = np.stack([f(V + d) - f(V - d) for d in np.eye(3) * e], 1); N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    me = bpy.data.meshes.new('c'); me.from_pydata(V.tolist(), [], F[:, ::-1].tolist()); me.update()
    c = V[F].mean(1); fn = np.cross(V[F[0][1]] - V[F[0][0]], V[F[0][2]] - V[F[0][0]])
    if fn @ N[F[0][0]] > 0: me.flip_normals()
    u = me.uv_layers.new(name='uv0'); th = np.arctan2(V[:, 0], -V[:, 1]); q = np.stack([th * np.hypot(V[:, 0], V[:, 1]).mean(), V[:, 2]], 1) / uv; lv = np.empty(len(me.loops), np.int32); me.loops.foreach_get('vertex_index', lv); u.data.foreach_set('uv', q[lv].astype(np.float32).ravel())
    me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(N.tolist()); return r.obj(me, mat, tint, True, smooth=True)
def shade(h, k): c = [int(h.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]; return '#' + ''.join('%02x' % int(max(0, min(255, x * k))) for x in c)

def head(r, skin='#e3b393', hair='#f1efe9', style='bun', glasses=None, beard=None, nose=1.0, jaw=1.0, ear=1.0, brow=1.0, hat=None, smile=.5, step=.005, lid=.0035, eye='#17120f', long=1.0, cheek=1.0):
    """neck joint at the origin; about 27 cm tall, a size up from life like any good puppet"""
    L = long; ey = .150 * L
    def skull(p): return ell(p, (0, .008, .158 * L), (.090, .100, .108 * L))
    def f(p):
        d = many(.030, skull(p), ell(p, (0, -.030, .072 * L), (.060 * jaw, .058, .050)), ell(p, (.042, -.052, .108 * L), (.036 * cheek,) * 3), ell(p, (-.042, -.052, .108 * L), (.036 * cheek,) * 3)); d = smin(d, cap(p, (0, .012, -.06), (0, .012, .09), .043, .046), .03)
        for s in (-1, 1): d = cut(d, sph(p, (s * .036, -.112, ey + .002), .024), .018)
        d = smin(d, cap(p, (0, -.088, ey + .006), (0, -.112 - .010 * nose, .118 * L), .009, .015 * nose), .014); d = smin(d, sph(p, (0, -.114 - .012 * nose, .116 * L), .0165 * nose), .008)
        for s in (-1, 1): d = smin(d, sph(p, (s * .013 * nose, -.104 - .006 * nose, .112 * L), .009 * nose), .006); d = smin(d, cut(ell(p, (s * .092, .010, .140 * L), (.014, .022 * ear, .031 * ear)), ell(p, (s * .106, .000, .142 * L), (.012, .013 * ear, .020 * ear)), .006), .010)
        return d
    def front(x, z):                     # where the face is, looking straight at it
        y = np.linspace(-.17, 0, 400); d = f(np.stack([np.full(400, x), y, np.full(400, z)], 1)); return y[np.argmax(d < 0)]
    lips = [(x, front(x, z) - .0004, z) for x, z in [(.026 * k / 5, .079 * L + .009 * smile * (k / 5) ** 2 + .001 * k / 5) for k in range(-5, 6)]]; r.tube(lips, lambda t: .0024 * (1 - .75 * abs(2 * t - 1) ** 2), 'cloth', shade(skin, .36), n=6)
    carve(r, f, (-.125, -.155, -.065), (.125, .125, .275 * L), step, 'skin', shade(skin, 1.12))
    for s in (-1, 1):
        with r.at(T(s * .036, -.088, ey)): r.lathe([(0, -.0125), (.0088, -.0088), (.0125, 0), (.0088, .0088), (0, .0125)], 'glaze', eye, n=14)
        # upper lid
        carve(r, lambda p, s=s: np.maximum(sph(p, (s * .036, -.086, ey), .0165), -(p[:, 2] - ey - lid + .25 * (p[:, 1] + .09))), (s * .036 - .02, -.108, ey - (.002 if lid > 0 else .02)), (s * .036 + .02, -.066, ey + .02), .0028, 'skin', shade(skin, 1.02))
        if lid < 0: r.tube([(s * .036 + .0125 * t, -.1035 + .010 * t * t, ey - .0035 - .004 * (1 - t * t)) for t in [k / 6 - 1 for k in range(13)]], .0011, 'soot', n=5)       # asleep
        if brow: carve(r, lambda p, s=s: cap(p, (s * .020, -.103, ey + .030), (s * .054, -.088, ey + .028), .0058 * brow, .0035 * brow) + .0012 * np.sin(p[:, 0] * 900 + p[:, 2] * 400), (s * .037 - .03, -.118, ey + .012), (s * .037 + .03, -.074, ey + .045), .0026, 'cloth', hair if style != 'bald' or beard else shade(skin, .55))
    comb = lambda p, k=170, a=.0026: a * np.sin(np.arctan2(p[:, 0], p[:, 2] - .10) * k * .09 + p[:, 1] * 26)
    face = lambda p, z=.186, y=-.055: np.maximum(p[:, 2] - z * L, 0) * 0 + smin(ell(p, (0, -.150, .118 * L), (.082, .115, .094 * L)), cap(p, (0, -.10, .0), (0, -.10, .10), .09), .02)
    def shell(t, low, extra=None):
        def g(p):
            d = ell(p, (0, .012, .160 * L), (.094 + t, .104 + t, .112 * L + t)) + comb(p); d = cut(d, face(p), .012); d = cut(d, p[:, 2] - 0 < low, .001) if 0 else np.maximum(d, low - p[:, 2] - .25 * np.maximum(p[:, 1], 0) * 0); return d if extra is None else extra(p, d)
        return g
    hb = ((-.17, -.15, -.02), (.17, .19, .36))
    if style == 'bun': carve(r, shell(.006, .075, lambda p, d: np.minimum(smin(d, cut(sph(p, (0, .058, .278), .047) + .0028 * np.sin(np.arctan2(p[:, 0], p[:, 1] - .058) * 5 + p[:, 2] * 160), sph(p, (0, .05, .40), .02)), .012), cap(p, (.08, -.052, .19), (.098, -.02, .10), .008, .003))), *hb, .0052, 'cloth', hair)
    elif style == 'crop': carve(r, shell(.007, .09), *hb, .0055, 'cloth', hair)
    elif style == 'mop': carve(r, shell(.018, .085, lambda p, d: d + .007 * np.sin(p[:, 0] * 95 + 2 * np.sin(p[:, 2] * 60)) * np.sin(p[:, 1] * 80 + p[:, 2] * 70)), *hb, .0055, 'cloth', hair)
    elif style == 'curls': carve(r, shell(.026, .06, lambda p, d: d + .009 * np.sin(p[:, 0] * 130) * np.sin(p[:, 1] * 130) * np.sin(p[:, 2] * 130)), *hb, .0055, 'cloth', hair)
    elif style == 'bob': carve(r, shell(.012, .035, lambda p, d: smin(d, np.maximum(cut(ell(p, (0, .02, .10), (.112, .098, .085)), face(p) - .004, .01), .030 - p[:, 2]), .02) + comb(p, 200, .002)), *hb, .0055, 'cloth', hair)
    elif style == 'long': carve(r, shell(.012, -.10, lambda p, d: smin(d, cut(cap(p, (0, .045, -.05), (0, .035, .16), .088, .10), face(p) - .006, .01), .03) + comb(p, 220, .002)), (-.17, -.15, -.13), hb[1], .0048, 'cloth', hair)
    elif style == 'ring': carve(r, lambda p: np.maximum(shell(.007, .095)(p), p[:, 2] - .185 * L + .15 * p[:, 1]), *hb, .0055, 'cloth', hair)
    elif style == 'topknot': carve(r, shell(.005, .09, lambda p, d: smin(d, ell(p, (0, .01, .305), (.030, .030, .042)) + .002 * np.sin(p[:, 2] * 300), .008)), *hb, .0055, 'cloth', hair)
    if beard == 'full': carve(r, lambda p: np.maximum(cut(ell(p, (0, -.040, .055), (.082, .078, .075)) + .0035 * np.sin(p[:, 0] * 160) * np.sin(p[:, 2] * 130), ell(p, (0, -.115, .088 * L), (.026, .03, .010)), .006), p[:, 2] - .118 - .9 * np.maximum(np.abs(p[:, 0]) - .045, 0)), (-.11, -.15, -.04), (.11, .06, .16), .0045, 'cloth', hair)
    if beard in ('tache', 'full'): carve(r, lambda p: np.minimum(cap(p, (.002, -.112, .100 * L), (.036, -.092, .088 * L), .0085, .004), cap(p, (-.002, -.112, .100 * L), (-.036, -.092, .088 * L), .0085, .004)) + .0012 * np.sin(p[:, 0] * 500), (-.05, -.135, .07), (.05, -.07, .13), .003, 'cloth', hair)
    if glasses:
        for s in (-1, 1): r.tube([(s * .037 + .0275 * cos(a), -.1125 + .10 * abs(.0275 * cos(a) + .0) , ey - .002 + .0255 * sin(a)) for a in [2 * pi * k / 22 for k in range(22)]], .0022, 'paintmetal' if glasses != 'brass' else 'brass', '#ffffff' if glasses == 'brass' else glasses, n=6, closed=True); r.tube([(s * .064, -.110, ey), (s * .092, -.06, ey + .004), (s * .098, .012, ey + .004)], .0018, 'brass' if glasses == 'brass' else 'paintmetal', '#ffffff' if glasses == 'brass' else glasses, n=5)
        r.tube([(-.0095, -.1125, ey + .002), (0, -.119, ey + .006), (.0095, -.1125, ey + .002)], .0019, 'brass' if glasses == 'brass' else 'paintmetal', '#ffffff' if glasses == 'brass' else glasses, n=5)
    if hat == 'flat': carve(r, lambda p: smin(np.maximum(ell(p, (0, .012, .215 * L), (.112, .125, .055)), .196 * L - p[:, 2] - .10 * p[:, 1]), ell(p, (0, -.095, .205 * L), (.066, .055, .009)), .012), (-.13, -.17, .15), (.13, .16, .30), .0045, 'cloth', '#6b6a55')
    if hat == 'wool': carve(r, lambda p: np.minimum(np.maximum(ell(p, (0, .012, .178 * L), (.104, .114, .118)), .178 * L - p[:, 2]), np.maximum(np.abs(ell(p, (0, .012, .178 * L), (.110, .120, .118)) + .002) - .007, np.abs(p[:, 2] - .188 * L) - .016)), (-.13, -.13, .15), (.13, .15, .32), .0042, 'knit', '#a8443a', .5)

SH = (.142, 0, .372)          # shoulder, from the waist
HIP = (.072, 0, 0)
def body(r, n, top, legs, shoe, skin, coat=False, shirt='#efe9dc', trim='#6a3a22'):
    """every part of the puppet but the head, named n + part"""
    g = coat and .018 or .008
    def torso(p):
        w = p[:, 2]; d = many(.05, ell(p, (0, 0, .06), (.135 + g, .108 + g, .12)), ell(p, (0, .005, .28), (.142 + g, .100 + g, .16)), cap(p, (-.105, .01, .362), (0, .01, .400), .052 + g), cap(p, (0, .01, .400), (.105, .01, .362), .052 + g)); d = smin(d, ell(p, (0, -.055, .24), (.10, .055, .10)), .04)
        hem = np.maximum(ell(p, (0, 0, -.02), (.160 + g, .134 + g, .26 if not coat else .52)), np.maximum(w - .10, (-.115 if not coat else -.30) - w)); d = smin(d, hem, .03); d = np.maximum(d, (-.115 if not coat else -.30) - w)
        folds = .0035 * np.sin(p[:, 0] * 38 + 6 * np.sin(w * 13)) * np.clip((.25 - w) / .3, 0, 1); d = d + folds
        slit = np.maximum(np.abs(p[:, 0] - .004) - .0022, p[:, 1]); neck = cap(p, (0, -.13, .34), (0, -.05, .47), .030, .050); return cut(cut(d, slit, .004), neck, .006)
    with r.part(n + 'torso'):
        carve(r, torso, (-.24, -.20, -.32), (.24, .20, .47), .0088, 'knit' if not coat else 'cloth', top, .8); carve(r, lambda p: many(.02, ell(p, (0, .004, .30), (.118, .088, .14)), cap(p, (0, .01, .38), (0, .012, .455), .055, .047)), (-.14, -.12, .15), (.14, .12, .49), .006, 'cloth', shirt)
        for z in ((.24, .16, .08, .0, -.075) if not coat else (.22, .10, -.02)):
            bx = .018 if not coat else .03; Y = np.linspace(-.24, 0, 240); y = Y[np.argmax(torso(np.stack([Y * 0 + bx, Y, Y * 0 + z], 1)) < 0)]        # on the cloth
            with r.at(T(bx, y - .003, z), Rot(pi / 2, 'X')): r.lathe([(0, -.004), (.010, -.004), (.011, 0), (.010, .004), (.004, .003), (0, .003)], 'walnut' if not coat else 'brass', '#ffffff', n=12)
        if coat: carve(r, lambda p: np.maximum(np.abs(sph(p * A([1, 1.15, 1.0]), (0, .012, .425), .086)) - .013, np.maximum(p[:, 2] - .47, .385 - p[:, 2])), (-.12, -.12, .36), (.12, .12, .49), .005, 'knit', '#b8473c', .5)
        else:
            for s in (-1, 1): carve(r, lambda p, s=s: np.maximum(np.abs(ell(p, (s * .078, -.118, .005), (.040, .030, .046))) - .005, p[:, 2] - .035), (s * .078 - .05, -.16, -.05), (s * .078 + .05, -.08, .045), .005, 'knit', shade(top, .86), .8)
    q = .008 if coat else 0
    for s, k in ((-1, 'R'), (1, 'L')):        # the puppet's own right and left
        with r.part(f'{n}ua{k}'): carve(r, lambda p: cap(p, (0, 0, 0), (0, 0, -.235), .049 + q, .041 + q) + .003 * np.sin(p[:, 2] * 60 + p[:, 0] * 30), (-.08, -.08, -.31), (.08, .08, .08), .0072, 'knit' if not coat else 'cloth', top, .8)
        with r.part(f'{n}fa{k}'):
            carve(r, lambda p: np.maximum(cap(p, (0, 0, 0), (0, 0, -.19), .042 + q, .035 + q) + .0025 * np.sin(p[:, 2] * 90), -.196 - p[:, 2]), (-.07, -.07, -.22), (.07, .07, .07), .0068, 'knit' if not coat else 'cloth', top, .8); carve(r, lambda p: np.maximum(cap(p, (0, 0, -.165), (0, 0, -.20), .039 + q), np.abs(p[:, 2] + .185) - .018), (-.06, -.06, -.22), (.06, .06, -.15), .005, 'knit' if not coat else 'cloth', shade(top, .84), .8)
            def hand(p):
                d = many(.012, cap(p, (0, 0, -.17), (0, 0, -.22), .023), ell(p, (0, -.004, -.238), (.031, .017, .030)), cap(p, (-s * .022, -.006, -.225), (-s * .040, -.020, -.256), .0105, .0085))
                for j in range(4): x = (j - 1.5) * .0145; d = smin(d, cap(p, (x, -.006, -.258), (x * 1.05, -.020, -.292 + .005 * abs(j - 1.2)), .0088, .0075), .006)
                return d
            carve(r, hand, (-.06, -.05, -.32), (.06, .04, -.15), .0036, 'skin', shade(skin, 1.12))
        with r.part(f'{n}th{k}'): carve(r, lambda p: cap(p, (0, 0, .0), (0, 0, -.33), .078, .055) + .002 * np.sin(p[:, 0] * 200), (-.10, -.10, -.40), (.10, .10, .09), .0085, 'cloth', legs, .6)
        with r.part(f'{n}sh{k}'):
            carve(r, lambda p: np.maximum(cap(p, (0, 0, 0), (0, .004, -.31), .055, .052) + .002 * np.sin(p[:, 0] * 200) + .004 * np.sin(p[:, 2] * 70) * np.clip((-p[:, 2] - .18) * 8, 0, 1), -.325 - p[:, 2]), (-.08, -.08, -.34), (.08, .08, .07), .0078, 'cloth', legs, .6)
            carve(r, lambda p: np.maximum(many(.02, ell(p, (0, .0, -.355), (.043, .058, .045)), ell(p, (0, -.075, -.372), (.050, .074, .036))), -.392 - p[:, 2]), (-.07, -.17, -.40), (.07, .08, -.29), .005, 'knit' if not coat else 'walnut', shoe); r.box((0, -.045, -.392), (.085, .185, .016), 'soot', bevel=.006)
def peg_head(r, step=.0048, lid=.0035): head(r, skin='#dda684', hair='#f3f1ec', style='bun', glasses='#8a2f3a', nose=1.12, cheek=1.08, smile=.4, step=step, lid=lid)
def sixty_head(r, step=.0048, smile=.3, lid=.0065): head(r, skin='#c98f68', hair='#3a2a20', style='mop', nose=.95, cheek=1.0, jaw=.96, smile=smile, step=step, ear=1.15, lid=lid)
def make(r):
    with r.part('peghead'): peg_head(r)
    body(r, 'peg', '#e0a11e', '#7c5a44', '#b63a35', '#dda684')
    with r.part('sixhead'): sixty_head(r)
    body(r, 'six', '#31456e', '#5d5a52', '#7a4a30', '#c98f68', coat=True)
    with r.part('pegnap'): peg_head(r, .006, -.03)
    with r.part('sixnap'): sixty_head(r, .006, .3, -.03)
    with r.part('can'):       # the oil can: a drum, a long spout, a bail handle. Origin at the handle's grip.
        with r.at(T(0, 0, -.255)):
            r.lathe([(0, 0), (.074, 0), (.080, .006), (.080, .125), (.074, .140), (.034, .172), (.026, .176), (.026, .192), (0, .194)], 'copper', n=30); r.tube([(0, -.070, .045), (0, -.125, .10), (0, -.165, .19), (0, -.195, .215)], lambda t: .012 - .006 * t, 'copper', n=10); r.tube([(.078 * cos(t), 0, .13 + .125 * sin(t)) for t in [pi * k / 16 for k in range(17)]], .0035, 'brass', n=6); r.tube([(-.03, 0, .255), (.03, 0, .255)], .0085, 'walnut', n=10)
if __name__ == '__main__':
    r = Room('people', ['key'], 3); make(r)
    if 'test' in sys.argv:       # both of them, stood up and lit, to look at
        W = {'head': (0, 0, .43), 'torso': (0, 0, 0)}
        for s, k in ((-1, 'R'), (1, 'L')): W['ua' + k] = (s * SH[0], 0, SH[2]); W['fa' + k] = (s * SH[0], 0, SH[2] - .235); W['th' + k] = (s * HIP[0], 0, 0); W['sh' + k] = (s * HIP[0], 0, -.33)
        for p in r.parts:
            k = p['atlas'][1:]
            for i, n in enumerate(('peg', 'six')):
                if k.startswith(n): w = W[k[3:]]; bend = Rot(.16 if k[3:] in ('uaL', 'faL') else -.16 if k[3:] in ('uaR', 'faR') else 0, 'Y') ; p['w'] = Matrix.Translation((i * .8 - .4 + w[0], w[1], w[2] + .72)) @ p['w']
            p['atlas'] = 'A'
        r.box((0, 0, -.05), (6, 6, .1), 'plaster', '#d8c4a8'); r.box((0, 2, 1.5), (6, .1, 3), 'plaster', '#7fa39a'); r.light('AREA', 'key', (-2, -2.5, 3), 160, kelvin(5000), 1.2, aim=(0, 0, .9)); r.light('AREA', 'key', (2.5, -1.5, 1.5), 40, kelvin(3500), 1.2, aim=(0, 0, .9))
        r.build(True); r.shoot('both', (0, -4.2, 1.15), (0, 0, .82), 27, size=(1100, 1000), spp=20); r.shoot('face', (-.75, -1.5, 1.45), (-.4, 0, 1.30), 20, size=(500, 500), spp=20); r.shoot('face2', (.6, -1.5, 1.4), (.4, 0, 1.30), 20, size=(500, 500), spp=20)
    else: r.build(False); r.dump()
