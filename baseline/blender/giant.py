"""Mr Lisle, who is thirty metres tall, as a stack of thin slabs. Also the sitters on the bedroom steps. Writes src/giant.json: for each slab a height and its outlines."""
import sys, os, json; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
from skimage.measure import find_contours, approximate_polygon
from people import sph, ell, cap, many, smin
def lisle(p):      # sitting cross-legged, looking +y, two metres high; +y is away from us
    x = np.abs(p[:, 0]); q = np.stack([x, p[:, 1], p[:, 2]], 1); s = np.where(p[:, 0] < 0, -1, 1)
    d = many(.10, ell(p, (0, -.02, .34), (.33, .25, .30)), ell(p, (0, .05, .78), (.31, .20, .36)), cap(q, (0, .06, 1.10), (.30, .07, 1.04), .13, .12)); d = smin(d, cap(p, (0, .10, 1.10), (0, .19, 1.34), .10, .09), .08); d = smin(d, ell(p, (0, .27, 1.52), (.165, .20, .215)), .05); d = smin(d, cap(p, (0, .44, 1.50), (0, .485, 1.45), .028, .035), .03)
    d = smin(d, cap(q, (.18, .06, .20), (.62, .40, .19), .165, .125), .08); d = smin(d, cap(q, (.62, .40, .16), (.12, .66, .10), .115, .085), .05)
    d = smin(d, cap(q, (.36, .07, 1.03), (.47, .12, .66), .095, .08), .05); d = smin(d, cap(q, (.47, .12, .66), (.46, .42, .40), .078, .06), .04); return smin(d, ell(q, (.46, .47, .35), (.07, .10, .05)), .03)
def slabs(f, lo, hi, dz, res=.012):
    xs, ys = np.arange(lo[0], hi[0], res), np.arange(lo[1], hi[1], res); G = np.stack(np.meshgrid(xs, ys, indexing='ij'), -1).reshape(-1, 2); out = []
    for z in np.arange(lo[2] + dz / 2, hi[2], dz):
        D = f(np.concatenate([G, np.full((len(G), 1), z)], 1)).reshape(len(xs), len(ys)); L = [approximate_polygon(c, .28) * res + [lo[0], lo[1]] for c in find_contours(D, 0) if len(c) > 12]
        if L: out.append([round(float(z), 4), [[[round(float(a), 4), round(float(b), 4)] for a, b in c[:-1]] for c in L]])
    return out
S = slabs(lisle, (-.85, -.4, 0), (.85, .85, 1.78), .026); json.dump(dict(dz=.026, slabs=S), open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '../src/giant.json'), 'w')); print(len(S), 'slabs', sum(len(c) for _, L in S for c in L), 'points')
