"""The lemon tree, at any age."""
import math
import numpy as np
from kit import mat, mesh, tube, lathe, COL

def leaf(k=1.):
    """One leaf along +y: folded at the midrib, tip turned down."""
    t = np.array([0, .10, .28, .50, .72, .90, 1.]); w = np.array([.02, .12, .23, .25, .18, .08, 0.]); V, F = [], []
    for ti, wi in zip(t, w):
        d = -.16 * ti ** 2.2; V += [(-wi, ti, d + wi * .30), (-wi * .5, ti, d + wi * .10), (0, ti, d - .012), (wi * .5, ti, d + wi * .10), (wi, ti, d + wi * .30)]
    for i in range(len(t) - 1):
        for j in range(4): a = i * 5 + j; F.append((a, a + 1, a + 6, a + 5))
    return np.array(V) * k, np.array(F)

def grow(base, height, seed=3, spread=1., leaves=400, leaf_size=.085, lemons=0, blossom=0, trunk=None, clear=.38, bound=None, yellow=0., levels=4):
    r = np.random.RandomState(seed); bark = mat('bark', 0x7c6a4c, .8, bump=.9, scale=70, stretch=(1, 1, .3), color2=0x4d4230); twig = mat('twig', 0x66743a, .6, scale=60)
    trunk = trunk or height * .017; tips = []; base = np.array(base, float)
    def branch(p, d, L, rad, lev):
        n = max(5, int(9 - lev)); pts = [p]; q = p.copy(); dd = d.copy()
        for i in range(n):
            dd = dd + r.normal(0, .10 + .035 * lev, 3) + np.array([0, 0, .07 if lev else .05]); 
            if bound is not None:
                lo, hi = map(np.array, bound); dd += np.clip(lo + .12 - q, 0, 1) * 4 - np.clip(q - hi + .12, 0, 1) * 4
            dd /= np.linalg.norm(dd); q = q + dd * L / n; pts.append(q)
        rr = np.linspace(rad, rad * (.62 if lev < levels - 1 else .35), n + 1); 
        if lev == 0: rr[0] *= 1.35
        tube(pts, rr, bark if lev < 2 else twig, 10 if lev < 2 else 5)
        if lev >= levels - 2:
            for i in range(1, n + 1): tips.append((pts[i], pts[i] - pts[i - 1], lev))
        if lev < levels - 1:
            m = [4, 4, 3, 3][lev] + (r.rand() < .5)
            for i in range(m):
                t = r.uniform(.62, 1) if lev == 0 else r.uniform(.30, 1); j = min(n - 1, int(t * n)); P = pts[j] + (pts[j + 1] - pts[j]) * (t * n - j); a = i / m * 6.283 + r.uniform(-.5, .5); ax = pts[j + 1] - pts[j]; ax /= np.linalg.norm(ax); u = np.cross(ax, [.3, .9, .1]); u /= np.linalg.norm(u); w = np.cross(ax, u)
                nd = ax * r.uniform(.5, .9) + (u * math.cos(a) + w * math.sin(a)) * r.uniform(.6, 1.0) * spread; branch(P, nd / np.linalg.norm(nd), L * r.uniform(.55, .80), rr[j] * r.uniform(.55, .72), lev + 1)
    branch(base, np.array([r.uniform(-.08, .08), r.uniform(-.08, .08), 1.]), height * clear, trunk, 0)
    # leaves
    LV, LF = leaf(); groups = [[], [], []]; nv = [0, 0, 0]; fs = [[], [], []]
    for i in range(leaves):
        p, d, lev = tips[r.randint(len(tips))]; d = d / (np.linalg.norm(d) + 1e-9); a = r.uniform(0, 6.283); u = np.cross(d, [.2, .1, .97]); u /= np.linalg.norm(u) + 1e-9; w = np.cross(d, u); y = d * r.uniform(.1, .7) + (u * math.cos(a) + w * math.sin(a)) + np.array([0, 0, r.uniform(-.25, .35)]); y /= np.linalg.norm(y)
        up = np.array([r.normal(0, .35), r.normal(-.15, .35), 1.]); x = np.cross(y, up); x /= np.linalg.norm(x) + 1e-9; z = np.cross(x, y); s = leaf_size * r.uniform(.55, 1.15); q = p + r.normal(0, .006, 3)
        g = 2 if r.rand() < yellow else int(r.rand() < .35); groups[g].append(q + (LV * s) @ np.array([x, y, z])); fs[g].append(LF + nv[g]); nv[g] += len(LV)
    for g, (c, c2) in enumerate(((0x3f6b26, 0x24481a), (0x6b9136, 0x4a7527), (0xc9b73a, 0x8c9a35))):
        if groups[g]: mesh('leaves', np.concatenate(groups[g]), np.concatenate(fs[g]), mat(f'leaf{g}', c, .34, spec=.5, scale=30, color2=c2, transl=.32), True)
    lem = [(0, -.5), (.05, -.497), (.10, -.46), (.22, -.38), (.32, -.22), (.355, 0), (.33, .20), (.24, .36), (.13, .45), (.07, .50), (.05, .55), (0, .57)]
    peel = mat('peel', 0xf2c81e, .38, bump=.5, scale=260, color2=0xe0ab14)
    outer = [t for t in tips if t[2] >= levels - 1] or tips
    for i in range(lemons): p, d, _ = outer[r.randint(len(outer))]; s = r.uniform(.072, .092); lathe(lem, p - np.array([0, 0, s * .62]), peel, 24, (r.uniform(-.3, .3) + math.pi, r.uniform(-.3, .3), 0), scale=s)
    white = mat('petal', 0xfff8f0, .5, transl=.3)
    for i in range(blossom):
        p, d, _ = outer[r.randint(len(outer))]; V, F = [], []
        for k in range(5): a = k * 1.2566 + r.rand(); c, s = math.cos(a), math.sin(a); b = len(V); V += [p + .014 * np.array([-s * q + c * e, c * q + s * e, .45 * e]) for q, e in ((0, .1), (.32, .8), (0, 1.35), (-.32, .8))]; F.append((b, b + 1, b + 2, b + 3))
        mesh('flower', V, F, white)
    return tips

def pot(c, r, h, clay=0xb0623c, label=None):
    m = mat('clay%x' % clay, clay, .82, bump=.3, scale=60, vary=.15, dirt=.5)
    lathe([(0, 0), (r * .68, 0), (r * .70, .01), (r * .93, h * .80), (r * 1.04, h * .80), (r * 1.06, h * .82), (r * 1.06, h * .98), (r * 1.03, h), (r * .95, h), (r * .93, h * .90), (0, h * .90)], c, m, 56)
    soil = mat('soil', 0x3a2a1c, 1, bump=1, scale=90, color2=0x1c130c)
    lathe([(r * .93, h * .91), (r * .5, h * .935), (0, h * .94)], c, soil, 40)
    lathe([(0, .004), (r * 1.1, .004), (r * 1.22, .03), (r * 1.18, .03), (r * 1.07, .012), (0, .012)], (c[0], c[1], c[2] - .008), m, 48)
    return (c[0], c[1], c[2] + h * .92)
