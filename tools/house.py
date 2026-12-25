"""Build the cabin, then let Cycles work out how the lamp fills it.

    python tools/house.py out_dir [--preview]      (needs `pip install bpy numpy pillow scipy`)

Metres, y up, the flame at the origin, the window looking down -x. Three groups: `near` is the
window and its sill, `in` the room, `out` the logs, roof and snow. Each gets a lightmap with
the lamp's light in rgb (divided by plain distance falloff, so it stays in range) and the
sky's in alpha.
"""
import sys, os, json, math, time
import numpy as np
from numpy.linalg import norm
from pack import pack as pack_file

OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets'
PREVIEW = '--preview' in sys.argv
KEEP = '--keep-light' in sys.argv              # geometry only, over lightmaps already baked
PLAIN, WOOD, TALLY, STONE, EMBER, IRON, BRASS, SNOW, LOG, END, CLOTH, ICE, GLASS = range(13)
X0, X1, Z0, Z1 = -.25, 5.7, -1.6, 3.2          # outline
FLOOR, EAVE, RIDGE, MID, HALF = -1.3, 1.37, 2.87, .8, 2.82
rnd = np.random.RandomState(4)
hexc = lambda h: np.array([((h >> s & 255) / 255) ** 2.2 for s in (16, 8, 0)])
roof_y = lambda z: RIDGE - (RIDGE - EAVE) * np.abs(z - MID) / HALF

# ---------------------------------------------------------------- mesh kit
class Group:
    def __init__(s, name): s.name, s.V, s.N, s.G, s.C, s.K, s.F, s.L, s.n = name, [], [], [], [], [], [], [], 0
    def add(s, V, N, G, F, color, kind, L=None):
        V = np.asarray(V, float); k = len(V); c = hexc(color) if np.isscalar(color) else np.asarray(color)
        s.V.append(V); s.N.append(np.asarray(N, float)); s.G.append(np.asarray(G, float)); s.C.append(np.broadcast_to(c, (k, 3)).copy())
        s.K.append(np.broadcast_to(kind, (k,)).copy()); s.F.append(np.asarray(F, int) + s.n); s.L.append(np.asarray(F if L is None else L, int) + s.n); s.n += k
    def done(s):
        for a in 'VNGCKFL': setattr(s, a, np.concatenate(getattr(s, a)))
        s.N /= np.maximum(norm(s.N, axis=1, keepdims=True), 1e-9)
near, room, shell = Group('near'), Group('in'), Group('out')

def rot(ax, a):
    c, s = math.cos(a), math.sin(a); i, j = [(1, 2), (2, 0), (0, 1)][ax]; m = np.eye(3); m[i, i] = m[j, j] = c; m[i, j] = -s; m[j, i] = s; return m
I3 = np.eye(3)

def box(g, x0, x1, y0, y1, z0, z1, color, kind=WOOD, bevel=.004, axis=None, R=None, tint=.16):
    """A box with its edges eased. Grain runs down the longest side unless told otherwise."""
    lo, hi = np.array([x0, y0, z0], float), np.array([x1, y1, z1], float); c, h = (lo + hi) / 2, (hi - lo) / 2; b = min(bevel, h.min() * .45)
    if axis is None: axis = int(np.argmax(h))
    V, N, G, idx = [], [], [], {}; seed = rnd.rand() * 50
    for f in range(3):
        for sg in (-1, 1):
            u, v = (f + 1) % 3, (f + 2) % 3; a, o = (u, v) if (u == axis or f == axis) else (v, u)
            for su in (-1, 1):
                for sv in (-1, 1):
                    p = np.zeros(3); p[f] = sg * h[f]; p[u] = su * (h[u] - b); p[v] = sv * (h[v] - b); n = np.zeros(3); n[f] = sg
                    idx[(f, sg, su, sv)] = len(V); V.append(p); N.append(n); G.append([p[a] + seed, p[o] + f * .7 + sg * .31 + seed, seed])
    at = lambda f, s: idx[(f, s[f], s[(f + 1) % 3], s[(f + 2) % 3])]
    T, L = [], []
    def quad(a, b_, c_, d, edge=False):         # an eased edge borrows its light from the face beside it
        n = np.cross(V[b_] - V[a], V[c_] - V[a]); m = N[a] + N[b_] + N[c_] + N[d]
        t = [[a, b_, c_], [a, c_, d]] if n @ m > 0 else [[a, c_, b_], [a, d, c_]]; T.extend(t); w = {a: a, b_: b_, c_: b_, d: a} if edge else {q: q for q in (a, b_, c_, d)}; L.extend([[w[q] for q in f] for f in t])
    for f in range(3):
        for sg in (-1, 1): quad(idx[(f, sg, -1, -1)], idx[(f, sg, 1, -1)], idx[(f, sg, 1, 1)], idx[(f, sg, -1, 1)])
        for s1 in (-1, 1):                          # the four edges running along axis f
            for s2 in (-1, 1):
                p, q = (f + 1) % 3, (f + 2) % 3; s = [0, 0, 0]; s[p], s[q] = s1, s2; e = s.copy(); s[f], e[f] = -1, 1
                quad(at(p, s), at(p, e), at(q, e), at(q, s), True)
    for s in np.ndindex(2, 2, 2):
        s = [q * 2 - 1 for q in s]; a, b_, c_ = at(0, s), at(1, s), at(2, s); n = np.cross(V[b_] - V[a], V[c_] - V[a]); T.append([a, b_, c_] if n @ np.array(s) > 0 else [a, c_, b_]); L.append([a, a, a])
    V, N = np.array(V), np.array(N); R = I3 if R is None else R
    col = (hexc(color) if np.isscalar(color) else color) * (1 + tint * (rnd.rand() * 2 - 1))
    g.add(V @ R.T + c, N @ R.T, G, T, col, kind, L)

def sweep(g, P, r, seg, color, kind, caps=True, wob=0, capkind=None, capcolor=None, flat=1):
    """A round section along points P, radius per point. Grain follows the length."""
    P = np.asarray(P, float); n = len(P); r = np.broadcast_to(r, (n,)); d = np.gradient(P, axis=0); d /= norm(d, axis=1, keepdims=True); seed = rnd.rand() * 50
    up = np.array([0, 1, 0.]) if abs(d[0][1]) < .9 else np.array([1, 0, 0.]); V, N, G, T = [], [], [], []; L = 0
    lob = 1 + wob * (rnd.rand(seg + 1) - .5); lob[-1] = lob[0]
    for i in range(n):
        a = np.cross(up, d[i]); a /= norm(a); b = np.cross(d[i], a); up = b; L += norm(P[i] - P[i - 1]) if i else 0
        for k in range(seg + 1):
            t = k / seg * 2 * np.pi; e = a * math.cos(t) + b * math.sin(t) * flat; V.append(P[i] + e * r[i] * lob[k]); N.append(e); G.append([L + seed, t * r[0] + seed, seed])
    for i in range(n - 1):
        for k in range(seg): q = i * (seg + 1) + k; T += [[q, q + 1, q + seg + 2], [q, q + seg + 2, q + seg + 1]]
    g.add(V, N, G, T, color, kind)
    if caps:
        for i, s in ((0, -1), (n - 1, 1)):
            ring = np.array(V[i * (seg + 1):(i + 1) * (seg + 1) - 1]); W = np.vstack([P[i] + d[i] * s * r[i] * .03, ring]); u = ring - P[i]
            a, b = u[0] / norm(u[0]), np.cross(d[i], u[0] / norm(u[0])); H = [[0, 0, seed]] + [[q @ a, q @ b, seed] for q in u]
            F = [[0, 1 + k, 1 + (k + 1) % seg] if s > 0 else [0, 1 + (k + 1) % seg, 1 + k] for k in range(seg)]
            g.add(W, np.broadcast_to(d[i] * s, W.shape), H, F, capcolor if capcolor is not None else color, capkind if capkind is not None else kind)

def bar(g, a, b, r, color, kind=WOOD, seg=10, **k): sweep(g, [a, b], r, seg, color, kind, **k)

def lathe(g, prof, seg, color, kind, at=(0, 0, 0), R=None, smooth=4, crease=()):
    """Turn a profile (radius, height), rounded through its points except at creases."""
    p = np.array(prof, float); runs, s = [], 0
    for c in list(crease) + [len(p) - 1]: runs.append(p[s:c + 1]); s = c
    for q in runs:
        if len(q) > 2 and smooth > 1:
            t = np.linspace(0, len(q) - 1, (len(q) - 1) * smooth + 1); i = np.clip(t.astype(int), 0, len(q) - 2); f = (t - i)[:, None]
            Q = np.vstack([2 * q[0] - q[1], q, 2 * q[-1] - q[-2]]); a, b, c, d = Q[i], Q[i + 1], Q[i + 2], Q[i + 3]
            q = b + .5 * f * (c - a + f * (2 * a - 5 * b + 4 * c - d + f * (3 * (b - c) + d - a)))
        q[:, 0] = np.maximum(q[:, 0], 0); d = np.gradient(q, axis=0); m = len(q); V, N, G, T = [], [], [], []
        for i in range(m):
            for k in range(seg + 1):
                t = k / seg * 2 * np.pi; c, s_ = math.cos(t), math.sin(t); V.append([q[i, 0] * c, q[i, 1], q[i, 0] * s_]); N.append([d[i, 1] * c, -d[i, 0], d[i, 1] * s_]); G.append([t * .1, q[i, 1], 0])
        for i in range(m - 1):
            for k in range(seg): a = i * (seg + 1) + k; T += [[a, a + seg + 1, a + seg + 2], [a, a + seg + 2, a + 1]]
        M = I3 if R is None else R; g.add(np.array(V) @ M.T + np.array(at), np.array(N) @ M.T, G, T, color, kind)

def grid(g, P, color, kind, G=None, flip=False):
    """A sheet through P[j,i]."""
    H, W, _ = P.shape; du = np.gradient(P, axis=1); dv = np.gradient(P, axis=0); N = np.cross(dv, du) * (-1 if flip else 1); a = np.arange(H * W).reshape(H, W); q = [a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]]
    T = np.concatenate([np.stack([q[0], q[2], q[1]], -1).reshape(-1, 3), np.stack([q[0], q[3], q[2]], -1).reshape(-1, 3)])
    if flip: T = T[:, ::-1]
    if G is None: G = np.stack([np.cumsum(np.r_[0, norm(np.diff(P[H // 2], axis=0), axis=1)])[None].repeat(H, 0), np.cumsum(np.r_[0, norm(np.diff(P[:, W // 2], axis=0), axis=1)])[:, None].repeat(W, 1), np.zeros((H, W))], -1)
    c = color.reshape(-1, 3) if isinstance(color, np.ndarray) and color.ndim == 3 else color
    g.add(P.reshape(-1, 3), N.reshape(-1, 3), G.reshape(-1, 3), T, c, kind)

# one fieldstone: a ball pushed most of the way to a box, then knocked about
_s = 5; _g = np.linspace(-1, 1, _s)
def stone(g, c, half, color, R=None):
    V, T = [], []; ph = rnd.rand(9) * 9
    for f in range(3):
        for sg in (-1, 1):
            o = len(V)
            for a in _g:
                for b in _g: p = np.zeros(3); p[f] = sg; p[(f + 1) % 3] = a; p[(f + 2) % 3] = b; V.append(p)
            for i in range(_s - 1):
                for j in range(_s - 1): q = o + i * _s + j; t = [[q, q + _s, q + _s + 1], [q, q + _s + 1, q + 1]]; T += t if sg > 0 else [x[::-1] for x in t]
    V = np.array(V); B = V / norm(V, axis=1, keepdims=True); V = V * .70 + B * .42; V *= (1 + .07 * np.sin(B @ np.array([3.1, 1.7, 2.3]) * 2 + ph[0]) + .06 * np.sin(B @ np.array([-2.2, 3.3, 1.1]) * 2.3 + ph[1]))[:, None]
    W = V * np.array(half); N = B / np.array(half)
    fn = np.zeros_like(W); t = np.array(T); n = np.cross(W[t[:, 1]] - W[t[:, 0]], W[t[:, 2]] - W[t[:, 0]]); [np.add.at(fn, t[:, k], n) for k in range(3)]
    N = N / norm(N, axis=1, keepdims=True) + 1.2 * fn / np.maximum(norm(fn, axis=1, keepdims=True), 1e-9); R = I3 if R is None else R
    g.add(W @ R.T + np.array(c), N @ R.T, W + ph[:3], T, hexc(color) * (.75 + .5 * rnd.rand()), STONE)

def wall_of_stone(g, o, du, L, H, depth, row=.17):
    """Courses of fieldstone from corner o, running L along du and H up."""
    o, du = np.array(o, float), np.array(du, float); out = np.cross(du, [0, 1, 0]); y = 0; tone = [0x6b6a70, 0x5d5a5c, 0x77716c, 0x55585f, 0x6f665e]
    M = np.stack([du, [0, 1, 0], out], 1)
    while y < H - .03:
        h = min(row * (.8 + .5 * rnd.rand()), H - y); x = -.02
        while x < L:
            w = min(h * (1.0 + 1.1 * rnd.rand()), L + .03 - x); w = w if L - x - w > .05 else L + .03 - x
            stone(g, o + du * (x + w / 2) + np.array([0, y + h / 2, 0]) - out * depth * .5, (w / 2 * .98, h / 2 * .98, depth * (.5 + .12 * rnd.rand())), tone[rnd.randint(5)], M @ rot(2, (rnd.rand() - .5) * .08)); x += w
        y += h

fb = [(rnd.rand(2) * 6.28, rnd.randn(2)) for _ in range(9)]
def soft(x, y, f): return sum(np.sin((x * d[0] + y * d[1]) * f * (1 + i * .55) + p[0]) / (1 + i * .5) for i, (p, d) in enumerate(fb)) / 4

# ---------------------------------------------------------------- outside
def logs():
    r, step = .125, .222; ys = np.arange(-1.02, 1.62, step); bark = [0x8a6a4c, 0x7c5d42, 0x937355, 0x82634a]
    def log(a, b, y, ax, off, k):
        n = max(2, int((b - a) / .45) + 1); t = np.linspace(a, b, n); P = np.zeros((n, 3)); P[:, ax] = t; P[:, 1] = y + .008 * np.sin(t * 2.1 + k); P[:, 2 - ax] = off + .010 * np.sin(t * 1.7 + k * 2.3)
        sweep(shell, P, r * (1 + .05 * np.sin(t * .9 + k)), 14, bark[k % 4], LOG, wob=.05, capkind=END, capcolor=0xb08a5c)
    for k, y in enumerate(ys):
        hz = min(2.4 + .27, max(0, (RIDGE - y - .13) / (RIDGE - EAVE) * HALF)); lo, hi = MID - hz, MID + hz
        for x in (X0 + .01, X1 + .02):
            cuts = [(lo, hi)]
            if x < 0:                               # leave room for the window and the door
                if -.42 < y < .80: cuts = [(lo, -.60), (.60, 1.60), (2.70, hi)]
                elif y <= -.42 or y < .9: cuts = [(lo, 1.60), (2.70, hi)]
            for a, b in cuts:
                if b - a > .05: log(a, b, y, 2, x, k + (x > 0) * 3)
        if y + step / 2 < 1.6:
            for z in (Z0 - .02, Z1 + .02): log(X0 - .27, X1 + .27, y + step / 2, 0, z, k + (z > 0) * 5)
    for y in np.arange(ys[-1] + step, RIDGE - .16, step):
        h = (RIDGE - y - .13) / (RIDGE - EAVE) * HALF
        for x in (X0 + .01, X1 + .02): log(MID - h, MID + h, y, 2, x, int(y * 9))
    for z in (Z0 + .0, Z1 - .0): box(shell, X0 + .05, X1 - .05, -1.1, 1.45, z - .03, z + .03, 0x8d8474, PLAIN, 0)      # chinking
    for x in (X0 + .04, X1 + .0):
        for a, b, c, d in (((Z0, -.6, -1.1, 1.4), (.6, 1.6, -1.1, 1.4), (2.7, Z1, -1.1, 1.4), (-.6, .6, -1.1, -.36), (-.6, .6, .74, 1.4), (1.6, 2.7, .8, 1.4)) if x < 0 else ((Z0, Z1, -1.1, 1.4),)): box(shell, x - .03, x + .03, c, d, a, b, 0x8d8474, PLAIN, 0)
        n = 24; z = np.linspace(MID - 2.4, MID + 2.4, n); 
        for i in range(n - 1): box(shell, x - .03, x + .03, 1.4, max(1.42, min(roof_y(z[i]), roof_y(z[i + 1])) - .02), z[i], z[i + 1], 0x8d8474, PLAIN, 0)

def foundation():
    for o, d, L in (((X0 - .06, -1.45, Z1 + .06), (0, 0, -1), Z1 - Z0 + .12), ((X1 + .06, -1.45, Z0 - .06), (0, 0, 1), Z1 - Z0 + .12), ((X0 - .06, -1.45, Z0 - .06), (1, 0, 0), X1 - X0 + .12), ((X1 + .06, -1.45, Z1 + .06), (-1, 0, 0), X1 - X0 + .12)): wall_of_stone(shell, o, d, L, .33, .2)
    x0, x1, z0, z1, y = 3.40, 4.0, 1.5, 2.1, 1.9
    for o, d, L in (((x0, y, z1), (0, 0, -1), z1 - z0), ((x1, y, z0), (0, 0, 1), z1 - z0), ((x0, y, z0), (1, 0, 0), x1 - x0), ((x1, y, z1), (-1, 0, 0), x1 - x0)): wall_of_stone(shell, o, d, L, 1.55, .16, .15)
    box(shell, x0 - .07, x1 + .07, 3.44, 3.53, z0 - .07, z1 + .07, 0x55555c, STONE, .02); box(shell, 3.56, 3.84, 3.5, 3.78, 1.66, 1.94, 0x3a2a24, STONE, .02)
    blanket(shell, x0 - .09, x1 + .09, z0 - .09, z1 + .09, 3.52, .13, 14)

def blanket(g, x0, x1, z0, z1, y, t, n):
    """Snow lying on something flat: full in the middle, rolled over at the edges."""
    u = np.linspace(-1, 1, n) ; u = np.sign(u) * (1 - (1 - np.abs(u)) ** 1.6); U, W = np.meshgrid(u, u); e = np.clip(1 - np.maximum(np.abs(U), np.abs(W)) ** 5, 0, 1) ** .5
    X = (x0 + x1) / 2 + U * (x1 - x0) / 2; Z = (z0 + z1) / 2 + W * (z1 - z0) / 2; Y = y + t * e * (.85 + .18 * soft(X * 3, Z * 3, 1.3))
    grid(g, np.stack([X, Y, Z], -1), 0xffffff, SNOW)

def roof():
    dk = 0x3a2819; ex = .45
    for s in (-1, 1):
        ang = math.atan2(RIDGE - EAVE, HALF); R = rot(0, s * ang)
        for i in range(9):                          # rafter tails
            x = X0 - .30 + i * (X1 - X0 + .6) / 8; c = np.array([x, roof_y(MID + s * 1.45) - .11, MID + s * 1.45]); q = Group('t'); box(q, -.04, .04, -.06, .06, -1.50, 1.42 if s < 0 else 1.50, 0x5a3f29, axis=2); q.done(); shell.add(q.V @ R.T + c, q.N @ R.T, q.G, q.F, q.C, WOOD)
        for j in range(15):                         # shakes, mostly for their edges
            w = (j + .5) / 15 * HALF * 1.02; x = X0 - ex
            while x < X1 + ex - .02:
                d = min(.12 + .13 * rnd.rand(), X1 + ex - x); c = np.array([x + d / 2, roof_y(MID + s * w) + .012 + .008 * rnd.rand(), MID + s * w])
                if (j > 12 or x < X0 - ex + .3 or x > X1 + ex - .4): q = Group('t'); box(q, -d / 2 + .004, d / 2 - .004, -.012, .012, -.16, .16 + .02 * rnd.rand(), 0x4b3a2c, axis=2, bevel=.003, tint=.4); q.done(); r2 = R @ rot(0, s * -.05); shell.add(q.V @ r2.T + c, q.N @ r2.T, q.G, q.F, q.C, WOOD)
                x += d
        q = Group('t'); box(q, X0 - ex + .02, X1 + ex - .02, -.02, .0, -1.60, 1.60, dk, axis=0); q.done(); c = np.array([0, roof_y(MID + s * 1.42), MID + s * 1.42]); V = q.V * [1, 1, .995]; mx = (X0 + X1) / 2; shell.add((V - [mx, 0, 0]) @ R.T + c + [mx, 0, 0], q.N @ R.T, q.G, q.F, q.C, WOOD)
    # a winter of snow, one sheet over the ridge, curling at the eaves
    nu, nv = 120, 90; u = np.linspace(-1, 1, nu); u = np.sign(u) * (1 - (1 - np.abs(u)) ** 1.5); v = np.linspace(-1, 1, nv); v = np.sign(v) * (1 - (1 - np.abs(v)) ** 1.35)
    U, W = np.meshgrid(u, v); hx = (X1 - X0) / 2 + ex + .04; X = (X0 + X1) / 2 + U * hx; curl = np.clip((np.abs(W) - .90) / .10, 0, 1)
    ed = np.clip((1 - np.abs(U)) * hx / .30, 0, 1); ed = np.sqrt(1 - (1 - ed) ** 2); ev = np.clip((1 - np.abs(W)) * HALF / .30, 0, 1); ev = np.sqrt(1 - (1 - ev) ** 2)
    Z = MID + W * (HALF + .10 + .05 * soft(X, W * 0, 1.9)); d = np.abs(Z - MID); y = RIDGE + .06 - (RIDGE - EAVE) / HALF * (np.sqrt(d * d + .10) - .10)
    T = .33 * (1 + .22 * soft(X, Z, .9)) * np.minimum(ed, ev); hole = np.exp(-((np.maximum(np.abs(X - 3.7) - .30, 0) ** 2 + np.maximum(np.abs(Z - 1.8) - .30, 0) ** 2) / .02)); T *= 1 - .75 * hole
    top = np.stack([X, y + T, Z], -1); grid(shell, top, 0xffffff, SNOW)
    grid(shell, np.stack([X * .999 + .0025, y - .03 - .05 * curl, MID + (Z - MID) * (1 - .035 * curl)], -1), 0xffffff, SNOW, flip=True)
    for s in (-1, 1):
        x = X0 - .3
        while x < X1 + .4:
            L = .05 + .34 * rnd.rand() ** 2.5; z = MID + s * (HALF + .055); yy = roof_y(z) - .01; r = .008 + L * .035
            sweep(shell, [[x, yy + .03, z], [x, yy - L * .3, z], [x + .004, yy - L * .7, z], [x + .004, yy - L, z]], [r * 1.5, r, r * .55, .001], 7, 0xbfd6ee, ICE, caps=False); x += .05 + .30 * rnd.rand() ** 1.5

def door():
    a, b = 1.70, 2.60; n = 5
    for i in range(n): box(shell, -.30, -.25, -1.10, .72, a + (b - a) * i / n + .002, a + (b - a) * (i + 1) / n - .002, 0x3b626b, bevel=.006, axis=1, tint=.12)
    for y in (-.86, .46): box(shell, -.325, -.30, y - .055, y + .055, a + .04, b - .04, 0x34575f, bevel=.008); bar(shell, [-.33, y, a + .07], [-.33, y, b - .12], .012, 0x22242a, IRON, flat=.4); bar(shell, [-.31, y - .05, b - .04], [-.31, y + .05, b - .04], .014, 0x22242a, IRON)
    t = 0x7d5f41
    box(shell, -.37, -.18, .72, .90, a - .12, b + .12, t, bevel=.01); box(shell, -.36, -.18, -1.12, .72, a - .10, a, t, bevel=.01); box(shell, -.36, -.18, -1.12, .72, b, b + .10, t, bevel=.01)
    lathe(shell, [[0, 0], [.018, 0], [.012, .012], [.012, .03], [.026, .042], [.024, .06], [0, .066]], 18, 0xb8893c, BRASS, (-.30, -.20, a + .10), rot(2, math.pi / 2))
    for i, (x, y) in enumerate(((-.62, -1.17), (-1.0, -1.30))): box(shell, x - .22, x + .28, y - .09, y, a - .18, b + .18, 0x77777f, STONE, .025); blanket(shell, x - .22, x + .24, a - .16, b + .16, y - .005, .05, 12)
    # somebody hung a wreath
    P = np.array([[-.345, .16 + .15 * math.sin(t), 2.15 + .15 * math.cos(t)] for t in np.linspace(0, 2 * math.pi, 40)])
    sweep(shell, P, .022, 7, 0x24402c, CLOTH, caps=False)
    for i in range(420):
        t = rnd.rand() * 6.283; c = np.array([-.345, .16 + .15 * math.sin(t), 2.15 + .15 * math.cos(t)]); d = rnd.randn(3) + np.array([-.7, .9 * math.cos(t), -.9 * math.sin(t)]); d /= norm(d); w = np.cross(d, rnd.randn(3)); w /= norm(w); e = c + d * (.045 + .03 * rnd.rand())
        nn = np.cross(w, d); nn *= -np.sign(nn[0] + 1e-9); shell.add([c - w * .004, c + w * .004, e], [nn] * 3, [[0, 0, 0]] * 3, [[0, 1, 2]], hexc(0x2f5a38) * (.6 + .9 * rnd.rand()), PLAIN)
    for i in range(11): t = i / 11 * 6.283 + .3; lathe(shell, [[0, -.009], [.008, -.005], [.009, .002], [0, .009]], 8, 0xa81e1c, GLASS, (-.375, .16 + .15 * math.sin(t), 2.15 + .15 * math.cos(t)), smooth=2)

def yard():
    # split logs under the window
    y = -1.27
    for row in range(5):
        z = -1.42 + .03 * rnd.rand(); 
        while z < .02 - row * .03:
            r = .052 + .022 * rnd.rand(); x = -.78 + .06 * rnd.rand(); half = rnd.rand() < .6; ang = rnd.rand() * 6.28; seg = 14; t = np.linspace(0, math.pi * (1 if half else 2), seg, endpoint=half); c = np.array([0, y + r, z + r])
            prof = np.stack([np.cos(t) * r, np.sin(t) * r], 1) * (1 + .06 * rnd.rand(seg)[:, None]); Rm = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]]); m = prof.mean(0); prof = (prof - m) @ Rm.T; k = len(prof); s0 = rnd.rand() * 30
            n2 = prof / norm(prof, axis=1, keepdims=True); V = np.array([[x, *q] for q in prof] + [[x + .42, *q] for q in prof]) + c; shell.add(V, np.array([[0, *q] for q in n2] * 2), [[0 + s0, i * .012 + s0, s0] for i in range(k)] + [[.42 + s0, i * .012 + s0, s0] for i in range(k)], [q for i in range(k) for j in [(i + 1) % k] for q in ([i, i + k, j + k], [i, j + k, j])], [0x7a5a3c, 0x6a4a30, 0x8b6b48][rnd.randint(3)], LOG)
            shell.add(np.array([[x, 0, 0]] + [[x, *q] for q in prof]) + c, [[-1, 0, 0]] * (k + 1), [[m[0], m[1], s0]] + [[*(q + m), s0] for q in prof], [[0, 1 + (i + 1) % k, 1 + i] for i in range(k)], hexc(0xc49a66) * (.75 + .4 * rnd.rand()), END); z += 2 * r * .93
        y += .118
    blanket(shell, -.80, -.33, -1.46, .04, -.665, .09, 20)
    # ladder, broom, sled
    for x in (.9, 1.35): bar(shell, [x, -1.4, 3.92], [x, 1.62, 3.42], .026, 0x7a5a3a, seg=9)
    for i in range(1, 10): k = i / 10; bar(shell, [.9, -1.4 + 3.02 * k, 3.92 - .5 * k], [1.35, -1.4 + 3.02 * k, 3.92 - .5 * k], .016, 0x8a6a44, seg=8)
    bar(shell, [-.62, -1.32, 1.36], [-.40, .02, 1.42], .013, 0x9a7a50, seg=8); q = np.array([[-.62, -1.32, 1.36]]); 
    for i in range(60): d = rnd.randn(3) * [.10, 0, .10] + [-.03, -.2, 0]; s = np.array([-.605, -1.12, 1.364]) + rnd.randn(3) * .008; bar(shell, s, s + d * [.6, .9, .6], .0025, 0xa88748, seg=4, caps=False)
    # drift against the walls
    n = 260; t = np.linspace(0, 1, n); per = np.array([[X0, Z0], [X1, Z0], [X1, Z1], [X0, Z1], [X0, Z0]], float); L = np.r_[0, np.cumsum(norm(np.diff(per, axis=0), axis=1))]; s = t * L[-1]; bx, bz = np.interp(s, L, per[:, 0]), np.interp(s, L, per[:, 1])
    cx, cz = (X0 + X1) / 2, (Z0 + Z1) / 2; ox, oz = np.sign(bx - cx) * (np.abs(bx - cx) > (X1 - X0) / 2 - .35), np.sign(bz - cz) * (np.abs(bz - cz) > (Z1 - Z0) / 2 - .35); rows = []
    for w in np.linspace(0, 1, 9): D = 1.05 + .35 * soft(bx, bz, 1.0); px, pz = bx + ox * D * w, bz + oz * D * w; clear = 1 - np.exp(-(((pz - 2.15) / .75) ** 4)) * (bx < 0); rows.append(np.stack([px, -1.385 + (.24 + .10 * soft(bx, bz, 1.4)) * (1 - w) ** 2 * clear, pz], -1))
    grid(shell, np.array(rows), 0xffffff, SNOW, flip=True)

# ---------------------------------------------------------------- the window
def window():
    f = 0x9a7a55; g = near
    box(g, -.385, -.13, -.375, -.30, -.60, .60, f, bevel=.008); box(g, -.375, -.13, .66, .75, -.59, .59, f, bevel=.008)
    for s in (-1, 1): box(g, -.37, -.13, -.30, .66, min(s * .47, s * .585), max(s * .47, s * .585), f, bevel=.008, axis=1); box(g, -.272, -.222, -.30, .66, min(s * .447, s * .47), max(s * .447, s * .47), 0xa8845c, bevel=.005, axis=1)
    box(g, -.272, -.222, -.30, -.272, -.45, .45, 0xa8845c, bevel=.005); box(g, -.272, -.222, .634, .66, -.45, .45, 0xa8845c, bevel=.005)
    for z in (-.185, .185): box(g, -.266, -.228, -.275, .637, z - .0105, z + .0105, 0xa8845c, bevel=.0045, axis=1)
    box(g, -.265, -.229, .347, .371, -.45, .45, 0xa8845c, bevel=.0045)
    # casing outside, over the ends of the logs
    c = 0xb3a488; box(g, -.405, -.345, .70, .90, -.70, .70, c, bevel=.008); box(g, -.425, -.33, .90, .925, -.73, .73, c, bevel=.006); box(g, -.395, -.345, -.47, -.375, -.62, .62, c, bevel=.008)
    for s in (-1, 1): box(g, -.40, -.345, -.47, .70, min(s * .575, s * .68), max(s * .575, s * .68), c, bevel=.008, axis=1)
    # sill: three boards, worn round at the front
    z = -.66
    for w, c in ((.30, 0x9a6a42), (.52, 0x8d5f3a), (.50, 0x9e6e46)): box(g, -.222, .262, -.335, -.295, z, z + w - .002, c, bevel=.006, axis=2); z += w
    for s in (-.5, .5): box(g, -.13, .20, -.47, -.335, s - .02, s + .02, 0x7d5535, bevel=.008, axis=1)
    n, m = 40, 12; U, W = np.meshgrid(np.linspace(-1, 1, n), np.linspace(0, 1, m)); e = np.sqrt(np.clip(1 - np.abs(U) ** 6, 0, 1)); Y = -.302 + e * (.055 * np.sqrt(np.clip(1 - (W * 1.02 - .02) ** 4, 0, 1))) * (1 + .3 * soft(U * 3, W, 1.7)); grid(g, np.stack([-.275 - W * .125, Y, U * .60], -1), 0xffffff, SNOW)
    for z0 in np.r_[rnd.uniform(-.55, .55, 9)]: L = .03 + .09 * rnd.rand(); sweep(g, [[-.402, -.36, z0], [-.403, -.36 - L * .5, z0], [-.403, -.36 - L, z0]], [.006, .0035, .0005], 6, 0xbfd6ee, ICE, caps=False)
    # what people have left: marble, carved tree, block, ring, a paper star, a small horse, a thimble
    lathe(g, [[0, -.018], [.0128, -.0128], [.018, 0], [.0128, .0128], [0, .018]], 28, 0x6f97b8, GLASS, (.02, -.277, .17))
    for i in range(3): lathe(g, [[.0245 - i * .006, 0], [.014 - i * .0035, .012], [0, .024]], 9, 0x4a7a5a, PLAIN, (-.05, -.283 + i * .0135, .25), smooth=1)
    bar(g, [-.05, -.295, .25], [-.05, -.28, .25], .004, 0x6b4a2c, seg=8)
    box(g, .0, .042, -.295, -.253, .315, .357, 0xa03a2a, PLAIN, .004, R=rot(1, .4)); 
    P = [[-.06 + .021 * math.cos(t), -.2905, .35 + .021 * math.sin(t)] for t in np.linspace(0, 6.2832, 40)]; sweep(g, P, .0042, 12, 0xd0a040, BRASS, caps=False)
    k = [(r * math.cos(a), r * math.sin(a)) for i in range(10) for a, r in [(i * math.pi / 5 + math.pi / 2, .036 if i % 2 == 0 else .015)]]; M = rot(1, .5) @ rot(2, -1.25)
    for s in (-1, 1): V = np.array([[s * .009, 0, 0]] + [[0, y, z] for z, y in k]); T = [[0, 1 + i, 1 + (i + 1) % 10][::s] for i in range(10)]; W = V[np.array(T).ravel()] @ M.T + [.10, -.262, .02 + .42]; fn = np.repeat(np.cross(W[1::3] - W[0::3], W[2::3] - W[0::3]), 3, 0); g.add(W, fn, W, np.arange(30).reshape(-1, 3), 0xe8dcc0, PLAIN)
    h = np.array([.055, -.295, -.44]); w = 0xb58a58
    H = lambda P, r, **q: sweep(g, np.array(P) * .9 + h, r, 10, w, WOOD, **q)
    H([[0, .052, -.040], [0, .055, -.022], [0, .053, .005], [0, .057, .026], [0, .055, .036]], [.008, .0155, .0135, .0155, .007]); H([[0, .058, .024], [0, .080, .038], [0, .094, .044]], [.012, .009, .0065]); H([[0, .096, .038], [0, .090, .056], [0, .084, .068]], [.0068, .0072, .0045])
    for x in (-.007, .007):
        for z, b in ((-.026, -.003), (.024, .004)): H([[x, .05, z], [x, .025, z + b], [x, .0, z]], [.0055, .0036, .0042])
        H([[x * .5, .098, .036], [x * .6, .109, .035]], [.003, .0006])
    H([[0, .058, -.038], [0, .046, -.052], [0, .026, -.056]], [.004, .005, .001])
    lathe(g, [[.0105, 0], [.0098, .012], [.0085, .021], [.006, .025], [0, .026]], 20, 0xc9ccd4, BRASS, (.12, -.295, -.33)); lathe(g, [[.0095, .0005], [.0118, .0], [.0118, .0018], [.0105, .0025]], 20, 0xc9ccd4, BRASS, (.12, -.295, -.33), smooth=1)
    # the lamp's metal
    B = 0xd09a48; s = 64
    lathe(g, [[0, -.295], [.060, -.295], [.0655, -.293], [.066, -.288], [.060, -.284], [.055, -.2825], [.050, -.277], [.034, -.270], [.022, -.264], [.0175, -.2585], [.021, -.2545], [.019, -.250]], s, B, BRASS, crease=(1, 4, 6))
    lathe(g, [[.0235, -.137], [.0305, -.135], [.0315, -.130], [.0315, -.1135], [.029, -.111], [.021, -.108], [.0195, -.101], [.0215, -.094], [.030, -.085], [.0405, -.0775], [.042, -.074], [.041, -.0705], [.0385, -.070], [.030, -.0665], [.017, -.058], [.0115, -.048], [.0085, -.0355], [.0, -.0345]], s, B, BRASS, crease=(2, 3, 5, 9, 12))
    for i in range(48): t = i / 48 * 6.2832; c, q = math.cos(t), math.sin(t); bar(g, [.0325 * c, -.1305, .0325 * q], [.0325 * c, -.1130, .0325 * q], .0012, B, BRASS, seg=5)      # knurling
    for i in range(24): t = (i + .5) / 24 * 6.2832; c, q = math.cos(t), math.sin(t); sweep(g, [[.041 * c, -.0745, .041 * q], [.0425 * c, -.066, .0425 * q], [.040 * c, -.0585, .040 * q]], [.0021, .0024, .0010], 6, B, BRASS)      # the gallery that grips the chimney
    bar(g, [.018, -.0975, 0], [.018, -.0975, -.062], .0022, B, BRASS, seg=10)
    for q in range(20): t = q / 20 * 6.2832; bar(g, [.018 + .0128 * math.cos(t), -.0975 + .0128 * math.sin(t), -.0655], [.018 + .0128 * math.cos(t), -.0975 + .0128 * math.sin(t), -.0595], .0013, B, BRASS, seg=5)
    lathe(g, [[0, 0], [.0115, .0002], [.0128, .0012], [.0128, .0048], [.0115, .0058], [0, .006]], 28, B, BRASS, (.018, -.0975, -.0655), rot(0, math.pi / 2), crease=(1, 2, 3, 4))
    lathe(g, [[.0, 0], [.0085, 0], [.0095, .0015], [.0095, .006], [.006, .008], [0, .0085]], 24, B, BRASS, (-.012, -.137, .044), rot(0, .5), crease=(2, 3))

# ---------------------------------------------------------------- indoors
def interior():
    g = room; w = 0x8a5b34; x0, x1, z0, z1 = -.13, X1 - .12, Z0 + .12, Z1 - .12; pitch = .17; tone = [0x86603f, 0x7a5638, 0x8e6642, 0x805a3a]
    def boards(ax, off, a, b, y0, y1, top=None, kind=TALLY, sgn=1):
        y, k = y0, 0
        while y < y1 - .01:
            h = min(pitch, y1 - y); lo, hi = a, b
            if top is not None: d = (RIDGE - .16 - y - h) / (RIDGE - EAVE) * HALF; lo, hi = max(a, MID - d), min(b, MID + d)
            if hi - lo > .1:
                j = lo + (hi - lo) * (.25 + .5 * rnd.rand())
                for p, q in ((lo, j - .001), (j + .001, hi)):
                    t = .002 + .005 * rnd.rand(); o = sorted([off, off + sgn * (.022 + t)])
                    if ax == 2: box(g, *o, y + .0015, y + h - .0015, p, q, tone[rnd.randint(4)], kind, .004, 2)
                    else: box(g, p, q, y + .0015, y + h - .0015, *o, tone[rnd.randint(4)], kind, .004, 0)
            y += pitch; k += 1
    boards(2, x1, z0, z1, FLOOR, RIDGE - .2, True, sgn=-1); boards(0, z0, x0, x1, FLOOR, 1.42); boards(0, z1, x0, x1, FLOOR, 1.42, sgn=-1)
    for a, b, c, d in ((z0, -.585, FLOOR, 1.40), (.585, z1, FLOOR, 1.40), (-.585, .585, FLOOR, -.375), (-.585, .585, .75, 1.40)): box(g, -.17, -.131, c, d, a, b, 0x4a2f1d, WOOD)
    boards(2, x0, z0, z1, 1.40, RIDGE - .2, True, WOOD, -1)
    z = z0
    while z < z1 - .01:
        h = min(.19, z1 - z); x = x0; j = x0 + 1 + 3.5 * rnd.rand(); 
        for p, q in ((x0, j), (j + .002, x1)): box(g, p, q, FLOOR - .04, FLOOR + .002 * rnd.rand(), z + .001, z + h - .001, [0x4a3020, 0x432b1b, 0x503522][rnd.randint(3)], WOOD, .003, 0)
        z += h
    for s in (-1, 1):                                # under the roof
        R = rot(0, s * math.atan2(RIDGE - EAVE, HALF))
        for j in range(17): q = Group('t'); v = (j + .5) / 17 * 2.55; box(q, x0 - .05, x1 + .05, -.012, .012, -.088, .088, 0x432c1c, WOOD, .004, 0); q.done(); m = (x0 + x1) / 2; g.add((q.V - [m, 0, 0]) @ R.T + [m, roof_y(MID + s * v) - .05, MID + s * v], q.N @ R.T, q.G, q.F, q.C, WOOD)
    for i in range(5): box(g, .52 + i * 1.1, .66 + i * 1.1, 1.26, 1.42, z0 - .02, z1 + .02, 0x4a3221, WOOD, .012, 2)
    box(g, 2.5, 2.60, FLOOR, 1.27, -.60, -.50, 0x6a4326, TALLY, .010, 1); 
    for s in (-1, 1): q = Group('t'); box(q, -.035, .035, -.26, .26, -.035, .035, 0x5a3a24, WOOD, .008, 1); q.done(); R = rot(0, s * .78); g.add(q.V @ R.T + [2.55, 1.08, -.55 + s * .20], q.N @ R.T, q.G, q.F, q.C, WOOD)
    def chair(cx, cz, a, c):
        q = Group('t'); s = .21
        for i in range(4): box(q, -s, s, -.86, -.835, -s + i * .106, -s + .102 + i * .106, c, WOOD, .006, 0)
        for x, z in ((-s, -s), (-s, s)): lathe(q, [[.013, 0], [.018, .05], [.021, .2], [.015, .24], [.022, .27], [.019, .44]], 12, c, WOOD, (x + .02, -1.3, z * .92))
        for z in (-s, s): sweep(q, [[s - .02, -1.3, z * .92], [s - .02, -.85, z * .92], [s + .02, -.5, z * .94], [s + .075, -.10, z * .95]], [.016, .021, .019, .013], 10, c, WOOD)
        for y, d in ((-.64, .008), (-.45, .026), (-.24, .055)):
            n = 12; t = np.linspace(-1, 1, n); P = np.stack([s + d + .035 * (1 - t * t), y + 0 * t, t * s * .93], -1); up = .040; A = np.array([P + [0, -up, 0], P + [-.009, 0, 0], P + [.004, up + .010 * 1, 0]]); grid(q, A, c, WOOD, flip=True); grid(q, A + [.016, 0, 0], c, WOOD); grid(q, np.array([A[2], A[2] + [.016, 0, 0]]), c, WOOD, flip=True)
        for z in (-s, s): bar(q, [-s + .02, -1.13, z * .92], [s - .02, -1.10, z * .92], .009, c)
        bar(q, [0, -1.115, -s * .92], [0, -1.115, s * .92], .009, c); q.done(); R = rot(1, a); O = np.array([0, 0, 0]); g.add(q.V @ R.T + [cx, 0, cz], q.N @ R.T, q.G, q.F, q.C, q.K)
    chair(1.72, .98, .35, 0x9a673c); chair(3.62, .82, -1.75, 0x7d5230)
    # table, laid for one
    for i in range(5): box(g, 3.18, 4.12, -.60, -.565, -.92 + i * .29, -.633 + i * .29, 0x8a5b34, WOOD, .006, 0)
    box(g, 3.26, 4.04, -.70, -.60, -.84, .46, 0x6d4628, WOOD, .008, 2)
    for x in (3.28, 4.02):
        for z in (-.82, .44): lathe(g, [[.022, 0], [.026, .04], [.038, .14], [.026, .30], [.040, .36], [.028, .39], [.040, .44], [.040, .62]], 16, 0x7d5230, WOOD, (x, FLOOR, z))
    box(g, 3.44, 3.76, -.565, -.545, -.48, -.04, 0x5c2a22, CLOTH, .006, R=rot(1, .12)); 
    for s in (-1, 1): n = 14; u = np.linspace(0, 1, n); P = np.array([[[3.6 - .145 + .29 * v, -.543 + .030 * (1 - (1 - a) ** 3) * (1 - a * .55) + .002, -.26 + s * a * .205] for a in u] for v in (0, .25, .5, .75, 1)]); R = rot(1, .12); P = (P - [3.6, 0, -.26]) @ R.T + [3.6, 0, -.26]; grid(g, P, 0xd9cba8, PLAIN, flip=s > 0)
    lathe(g, [[0, 0], [.030, 0], [.036, .006], [.040, .04], [.039, .085], [.036, .085], [.036, .04], [.03, .01], [0, .009]], 24, 0x7f93a0, GLASS, (3.36, -.565, .16), crease=(1, 4, 5)); sweep(g, [[3.32, -.50, .16], [3.295, -.495, .16], [3.288, -.52, .16], [3.30, -.545, .16], [3.322, -.55, .16]], .0055, 8, 0x7f93a0, GLASS)
    lathe(g, [[.0, 0], [.055, 0], [.075, .012], [.10, .045], [.112, .065], [.107, .066], [.092, .042], [.06, .016], [0, .013]], 32, 0x9c6b3e, WOOD, (3.82, -.565, .20), crease=(1, 4, 5))
    for i in range(7): t = i * .9; r = .05 * (i > 0); lathe(g, [[0, -.030], [.024, -.018], [.031, .003], [.022, .024], [.006, .023], [0, .018]], 14, [0xb0402a, 0xc06a2c, 0xa8352a][i % 3], PLAIN, (3.82 + r * math.cos(t), -.51 + .012 * (i == 0) * 2, .20 + r * math.sin(t)), rot(0, i) @ rot(2, i * 2))
    lathe(g, [[0, 0], [.05, 0], [.054, .008], [.03, .012], [.013, .02], [.013, .05], [.016, .054], [0, .054]], 20, 0xb8893c, BRASS, (3.95, -.565, -.62)); lathe(g, [[.0105, .05], [.011, .11], [.0085, .117], [0, .114]], 14, 0xe8dfc8, PLAIN, (3.95, -.565, -.62)); bar(g, [3.95, -.452, -.62], [3.951, -.440, -.62], .001, 0x1a1512, PLAIN)
    # stove, still warm
    I = 0x24262b; sx, sz = 3.70, 1.80
    box(g, sx - .30, sx + .30, -1.08, -.50, sz - .26, sz + .26, I, IRON, .035); box(g, sx - .35, sx + .35, -.50, -.465, sz - .31, sz + .31, I, IRON, .012); box(g, sx - .33, sx + .33, -1.11, -1.07, sz - .29, sz + .29, I, IRON, .012)
    for x in (-.26, .26):
        for z in (-.22, .22): sweep(g, [[sx + x, -1.09, sz + z], [sx + x * 1.08, -1.2, sz + z * 1.08], [sx + x * 1.2, -1.3, sz + z * 1.2]], [.035, .022, .028], 10, I, IRON)
    box(g, sx - .325, sx - .30, -.98, -.60, sz - .18, sz + .18, 0x2b2d33, IRON, .010)
    for i in range(6): box(g, sx - .333, sx - .318, -.92, -.76, sz - .125 + i * .046, sz - .105 + i * .046, 0xff5a14, EMBER, .002)
    bar(g, [sx - .345, -.66, sz - .13], [sx - .345, -.66, sz - .05], .009, 0xb8893c, BRASS); lathe(g, [[.075, -.47], [.080, -.455], [.070, -.44], [.070, 1.2], [.070, 2.2]], 20, I, IRON, (sx + .08, 0, sz), smooth=1); lathe(g, [[.070, .3], [.078, .31], [.078, .34], [.070, .35]], 20, I, IRON, (sx + .08, 0, sz), smooth=1)
    box(g, sx - .55, sx + .55, FLOOR, FLOOR + .035, sz - .5, sz + .5, 0x5d5a5c, STONE, .012)
    k = (sx - .14, -.465, sz - .10); lathe(g, [[0, 0], [.075, 0], [.092, .02], [.095, .055], [.075, .10], [.04, .118], [.036, .124], [.012, .128], [.008, .138], [.012, .148], [0, .152]], 28, 0x3f5f73, GLASS, k, crease=(1,)); sweep(g, np.array([[-.08, .05, 0], [-.12, .075, 0], [-.145, .115, 0]]) + k, [.017, .012, .009], 10, 0x3f5f73, GLASS); sweep(g, np.array([[-.06, .105, 0], [-.055, .17, 0], [0, .20, 0], [.055, .17, 0], [.06, .105, 0]]) + k, .004, 8, I, IRON)
    # bunk
    bx0, bx1, bz0, bz1 = 4.62, 5.53, -1.42, .52
    for x in (bx0, bx1 - .06):
        for z in (bz0, bz1): box(g, x, x + .06, FLOOR, -.55 if z < 0 else -.62, z - .03, z + .03, w, WOOD, .008, 1)
    box(g, bx0, bx0 + .035, -1.04, -.90, bz0, bz1, w, WOOD, .008, 2); box(g, bx0, bx1, -1.04, -.60, bz0 - .02, bz0 + .015, w, WOOD, .008, 0); box(g, bx0 + .03, bx1, -.98, -.84, bz0 + .03, bz1 - .02, 0xb9ad93, CLOTH, .045, 2)
    # shelves of oil for whoever is next
    for y in (0., .5, 1.):
        zz = (-1.3, 2.7); box(g, 5.26, 5.55, y, y + .028, *zz, w, WOOD, .005, 2)
        for z in (-1.2, .1, 1.35, 2.6): box(g, 5.30, 5.555, y - .02, y, z - .02, z + .02, w, WOOD, .004, 0); q = Group('t'); box(q, -.016, .016, -.16, .16, -.016, .016, w, WOOD, .004, 1); q.done(); R = rot(2, .85); g.add(q.V @ R.T + [5.44, y - .115, z], q.N @ R.T, q.G, q.F, q.C, WOOD)
        z = -1.2
        while z < 2.55:
            t = rnd.rand(); b = y + .028
            if t < .34:                              # bottle, oil in it
                r = .034 + .014 * rnd.rand(); h = .19 + .09 * rnd.rand(); c = [0xc06a16, 0xb85a10, 0xd08a26, 0x3f6a50][rnd.randint(4)]; lathe(g, [[0, 0], [r, 0], [r * 1.03, .006], [r, .02], [r, h * .55], [r * .85, h * .66], [r * .36, h * .78], [r * .33, h * .95], [r * .42, h * .96], [r * .42, h], [0, h]], 22, c, GLASS, (5.40, b, z + r), crease=(1, 9)); lathe(g, [[r * .28, h], [r * .25, h + .018], [0, h + .018]], 10, 0xa88860, PLAIN, (5.40, b, z + r), smooth=1); z += r * 2 + .02
            elif t < .62:                            # can
                r = .05 + .025 * rnd.rand(); h = .13 + .12 * rnd.rand(); c = [0xb07a35, 0x9a8a78, 0x7a3a28, 0x3f6a70, 0xc4a468][rnd.randint(5)]; lathe(g, [[0, 0], [r, 0], [r * 1.03, .004], [r, .010], [r, h - .01], [r * 1.03, h - .005], [r, h], [r * .3, h + .02], [r * .28, h + .045], [0, h + .046]], 26, c, BRASS, (5.40, b, z + r), smooth=2, crease=(1, 3, 4, 6, 8)); z += r * 2.06 + .02
            elif t < .90:                            # books
                for _ in range(rnd.randint(3, 8)):
                    d, h = .02 + .025 * rnd.rand(), .16 + .08 * rnd.rand(); 
                    if z + d > 2.6: break
                    c = [0x6a2a22, 0x2f4a52, 0x4c5a36, 0x8a6a38, 0x3a3044, 0x74503a][rnd.randint(6)]; box(g, 5.33, 5.49, b, b + h, z, z + d - .002, c, CLOTH, .004, 1); z += d
                z += .015
            else: z += .10
    # a coat on its hook, boots, a rug, a box, paper stars on a string
    for i, x in enumerate((1.9, 2.25, 2.6)): box(g, x - .02, x + .02, .30, .38, z1 - .05, z1 - .024, w, WOOD, .004, 1); bar(g, [x, .33, z1 - .05], [x, .355, z1 - .12], .009, w)
    for j in range(15): r = .10 + j * .052; P = [[2.35 + r * 1.15 * math.cos(t), FLOOR + .014, .30 + r * .85 * math.sin(t)] for t in np.linspace(0, 6.2832, 56)]; sweep(g, P, .027, 6, [0x7a3428, 0xa8895a, 0x36505a, 0x8a5a34][j % 4 if j % 5 else 1], CLOTH, caps=False, flat=.55)
    box(g, 4.85, 5.50, FLOOR, -.95, 1.0, 1.85, 0x6d4628, WOOD, .01, 2); box(g, 4.83, 5.52, -.95, -.87, .98, 1.87, 0x7a5030, WOOD, .02, 2)
    for z in (1.15, 1.70): box(g, 4.825, 4.852, FLOOR, -.90, z - .02, z + .02, I, IRON, .004, 1)
    n = 40; t = np.linspace(0, 1, n); zz = -1.2 + 4.0 * t; sag = lambda q: 1.20 - .16 * (1 - (2 * ((q * 3) % 1) - 1) ** 2); P = np.stack([np.full(n, 1.69), sag(t), zz], -1); sweep(g, P, .0018, 5, 0xc8b890, PLAIN, caps=False)
    for i in range(13):
        q = (i + .5) / 13; r = .045 + .02 * rnd.rand(); d = .05 + .10 * rnd.rand(); c = np.array([1.69, sag(q) - d - r, -1.2 + 4 * q]); bar(g, [c[0], sag(q), c[2]], c + [0, r, 0], .0008, 0xc8b890, PLAIN, seg=4, caps=False); M = rot(1, rnd.randn() * .5); k = [(a, r if j % 2 == 0 else r * .42) for j in range(10) for a in [j * math.pi / 5]]
        for s in (-1, 1): V = np.array([[s * r * .22, 0, 0]] + [[0, R_ * math.cos(a), R_ * math.sin(a)] for a, R_ in k]) @ M.T + c; T = np.array([[0, 1 + j, 1 + (j + 1) % 10][::-s] for j in range(10)]); W = V[T.ravel()]; m = np.cross(W[1::3] - W[0::3], W[2::3] - W[0::3]); m *= np.sign((m * (M @ [s, 0, 0])).sum(1, keepdims=True)); g.add(W, np.repeat(m, 3, 0), W, np.arange(30).reshape(-1, 3), [0xe8dcc0, 0xd8b070, 0xc8685a][i % 3], PLAIN)

def cloths():
    """Things with weight to them: a blanket over the chair, a quilt on the bunk, a coat on its hook."""
    import bpy
    def run(P, pins, color, frames, thick=.006, solid=None):
        bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; b = lambda V: np.stack([V[:, 0], -V[:, 2], V[:, 1]], 1)
        H, W, _ = P.shape; a = np.arange(H * W).reshape(H, W); F = np.stack([a[:-1, :-1], a[:-1, 1:], a[1:, 1:], a[1:, :-1]], -1).reshape(-1, 4)
        me = bpy.data.meshes.new('c'); me.from_pydata(b(P.reshape(-1, 3)).tolist(), [], F.tolist()); ob = bpy.data.objects.new('c', me); sc.collection.objects.link(ob)
        G = room; V, T = np.concatenate(G.V), np.concatenate(G.F); lo, hi = P.reshape(-1, 3).min(0) - [.35, 1.0, .35], P.reshape(-1, 3).max(0) + .3; ok = ((V > lo) & (V < hi)).all(1); T = T[ok[T].any(1)]
        cm = bpy.data.meshes.new('k'); cm.from_pydata(b(V).tolist(), [], T.tolist()); co = bpy.data.objects.new('k', cm); sc.collection.objects.link(co); co.modifiers.new('x', 'COLLISION'); co.collision.thickness_outer = .008; co.collision.cloth_friction = 40
        m = ob.modifiers.new('cl', 'CLOTH'); s = m.settings; s.quality = 8; s.mass = .35; s.tension_stiffness = s.compression_stiffness = 18; s.shear_stiffness = 8; s.bending_stiffness = .35; s.air_damping = 2; m.collision_settings.distance_min = .008; m.collision_settings.collision_quality = 4; m.collision_settings.use_self_collision = True; m.collision_settings.self_distance_min = .006
        if pins: vg = ob.vertex_groups.new(name='p'); vg.add([int(a[j, i]) for j, i in pins], 1, 'REPLACE'); s.vertex_group_mass = 'p'
        m.point_cache.frame_end = frames
        for f in range(1, frames + 1): sc.frame_set(f)
        e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); Q = np.array([v.co for v in e.vertices]); Q = np.stack([Q[:, 0], Q[:, 2], -Q[:, 1]], 1).reshape(H, W, 3); print('cloth', Q.min((0, 1)).round(2), Q.max((0, 1)).round(2), flush=True)
        n = np.cross(np.gradient(Q, axis=0), np.gradient(Q, axis=1)); n /= norm(n, axis=2, keepdims=True); c = color(H, W); 
        for s_ in (1, -1): grid(G, Q + n * thick * .5 * s_, c, CLOTH, flip=s_ < 0)
    def stripes(H, W): j = np.arange(H) / H; c = np.array([hexc(0x8a3a2c) if (int(q * 26) % 13) not in (2, 3, 5) else hexc(0xd8c49a) for q in j]); return np.repeat(c[:, None], W, 1)
    def quilt(H, W):
        pal = [hexc(c) for c in (0x7a3428, 0xc8b48a, 0x35505c, 0x8a6a3a, 0x56663f, 0xb0785a)]; return np.array([[pal[(i * 9 // W * 5 + j * 11 // H * 3 + (i * 9 // W) * (j * 11 // H)) % 6] for i in range(W)] for j in range(H)])
    # over the chair back, which leans along +x turned by .35
    c, s = math.cos(.35), math.sin(.35); H, W = 56, 26; P = np.zeros((H, W, 3))
    for j in range(H):
        for i in range(W): u, v = .25 + (j / (H - 1) - .5) * .95, (i / (W - 1) - .5) * .36; P[j, i] = [1.72 + c * u + s * v, .03 + .004 * math.sin(i), .98 - s * u + c * v]
    run(P, [], stripes, 60)
    U, Z = np.meshgrid(np.linspace(4.50, 5.52, 46), np.linspace(-1.00, .60, 66)); run(np.stack([U, np.full_like(U, -.80) + .02 * soft(U * 4, Z * 4, 1), Z], -1), [], quilt, 45, .012)
    H, W = 44, 34; P = np.zeros((H, W, 3)); 
    for j in range(H):
        for i in range(W): t = (i / (W - 1) - .5); w = .20 + .36 * min(1, j / 8); P[j, i] = [2.25 + t * w, .34 - j / (H - 1) * .98, Z1 - .12 - .11 + .05 * math.cos(t * 6) * 1 - .02]
    run(P, [(0, i) for i in range(W // 2 - 5, W // 2 + 5)] + [(1, 8), (1, 25)], lambda H, W: hexc(0x3a4a5a), 40, .014)

# ---------------------------------------------------------------- bake
def bake():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.device = 'CPU'; cy.max_bounces = 6; cy.diffuse_bounces = 5; cy.use_denoising = False; cy.caustics_reflective = False
    sc.render.bake.margin = 6; obs = []
    dim = {'near': .6, 'in': .42, 'out': .5}
    for g in (near, room, shell):
        me = bpy.data.meshes.new(g.name); me.from_pydata(np.stack([g.V[:, 0], -g.V[:, 2], g.V[:, 1]], 1).tolist(), [], g.F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(g.F), bool)); me.update()
        me.normals_split_custom_set_from_vertices(np.stack([g.N[:, 0], -g.N[:, 2], g.N[:, 1]], 1).tolist())
        ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); f = np.where(np.isin(g.K, (SNOW, ICE)), 1, np.where(np.isin(g.K, (WOOD, TALLY, LOG)), .62, .85))[:, None]; ca.data.foreach_set('color', np.c_[np.where((g.K == SNOW)[:, None], .82, g.C) * f, np.ones(len(g.C))].ravel().astype(np.float32))
        ob = bpy.data.objects.new(g.name, me); sc.collection.objects.link(ob); obs.append(ob)
        t0 = time.time(); bpy.ops.object.select_all(action='DESELECT'); ob.select_set(True); bpy.context.view_layer.objects.active = ob; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT')
        bpy.ops.uv.smart_project(angle_limit=math.radians(80), margin_method='FRACTION', island_margin=.0012, area_weight=0, correct_aspect=False, scale_to_bounds=False); bpy.ops.object.mode_set(mode='OBJECT'); uv = np.empty(len(me.loops) * 2, np.float32); me.uv_layers[0].data.foreach_get('uv', uv); g.uv = uv.reshape(-1, 2); print('unwrap', g.name, len(g.F), 'tris', round(time.time() - t0), 's', g.uv.max(0), flush=True)
        g.size = 512 if PREVIEW else {'near': 1536, 'in': 1536, 'out': 1536}[g.name]; im = bpy.data.images.new(g.name, g.size, g.size, alpha=False, float_buffer=True); im.colorspace_settings.name = 'Non-Color'
        mt = bpy.data.materials.new(g.name); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); o = nt.nodes.new('ShaderNodeOutputMaterial'); d = nt.nodes.new('ShaderNodeBsdfDiffuse'); a = nt.nodes.new('ShaderNodeVertexColor'); a.layer_name = 'Col'; nt.links.new(a.outputs[0], d.inputs[0]); nt.links.new(d.outputs[0], o.inputs[0]); t = nt.nodes.new('ShaderNodeTexImage'); t.image = im; nt.nodes.active = t; me.materials.append(mt); g.im, g.ob = im, ob
    # snowfield, for bounce
    me = bpy.data.meshes.new('snow'); me.from_pydata([[-40, -40, -1.36], [40, -40, -1.36], [40, 40, -1.36], [-40, 40, -1.36]], [], [[0, 1, 2, 3]]); ob = bpy.data.objects.new('snow', me); sc.collection.objects.link(ob); mt = bpy.data.materials.new('s'); mt.use_nodes = True; mt.node_tree.nodes['Principled BSDF'].inputs[0].default_value = (.8, .84, .9, 1); me.materials.append(mt)
    L = bpy.data.lights.new('flame', 'POINT'); L.energy = 40; L.shadow_soft_size = .012; lo = bpy.data.objects.new('flame', L); lo.location = (0, 0, .006); sc.collection.objects.link(lo)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; res = {}
    for g in (near, room, shell):                    # the uv each vertex has on its own face
        own = g.F == g.L; home = np.zeros((len(g.V), 2), np.float32); f = own.all(1); home[g.F[f].ravel()] = g.uv.reshape(-1, 3, 2)[f].reshape(-1, 2); g.uv = np.where(f[:, None, None], g.uv.reshape(-1, 3, 2), home[g.L]).reshape(-1, 2)
    if KEEP: return None
    for pas, spp in (('lamp', 56 if not PREVIEW else 32), ('sky', 64 if not PREVIEW else 32)):
        lo.hide_render = pas == 'sky'; bg.inputs[0].default_value = (1, 1, 1, 1); bg.inputs[1].default_value = 1. if pas == 'sky' else 0.; cy.samples = spp
        for g in (near, room, shell):
            if pas == 'lamp' and g is shell: continue
            t0 = time.time(); cy.samples = spp * (2 if g is not shell else 1); bpy.ops.object.select_all(action='DESELECT'); g.ob.select_set(True); bpy.context.view_layer.objects.active = g.ob; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, use_clear=True)
            a = np.empty(g.size * g.size * 4, np.float32); g.im.pixels.foreach_get(a); res[pas, g.name] = a.reshape(g.size, g.size, 4)[..., :3].copy(); print('bake', pas, g.name, round(time.time() - t0), 's', 'mean', res[pas, g.name].mean(), flush=True)
    return res

def position_map(g):
    """World position of every texel, to divide the falloff back out."""
    from PIL import Image, ImageDraw
    n = g.size; P = np.zeros((n, n, 3), np.float32); m = np.zeros((n, n), bool); uv = g.uv.reshape(-1, 3, 2) * n - .5; V = g.V[g.F]
    lo = np.floor(uv.min(1) - 1).astype(int).clip(0, n - 1); hi = np.ceil(uv.max(1) + 1).astype(int).clip(0, n - 1)
    for t in range(len(uv)):
        a, b, c = uv[t]; d = (b[0] - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (b[1] - a[1])
        if abs(d) < 1e-9: continue
        x, y = np.meshgrid(np.arange(lo[t, 0], hi[t, 0] + 1), np.arange(lo[t, 1], hi[t, 1] + 1)); u = ((x - a[0]) * (c[1] - a[1]) - (c[0] - a[0]) * (y - a[1])) / d; v = ((b[0] - a[0]) * (y - a[1]) - (x - a[0]) * (b[1] - a[1])) / d
        e = 1.5 / max(1., math.sqrt(abs(d))); k = (u > -e) & (v > -e) & (u + v < 1 + e)
        if k.any(): uu, vv = u.clip(0, 1)[k][:, None], v.clip(0, 1)[k][:, None]; P[y[k], x[k]] = V[t, 0] * (1 - uu - vv) + V[t, 1] * uu + V[t, 2] * vv; m[y[k], x[k]] = True
    return P, m

def light(g, res, cal):
    from PIL import Image
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    sky = res['sky', g.name].mean(-1); P, m = position_map(g); lampmap = np.zeros((g.size, g.size, 3), np.float32)
    if ('lamp', g.name) in res: lampmap = res['lamp', g.name] * (P ** 2).sum(-1)[..., None] / cal
    # quieten: blur within islands, hardest where the light is all bounce
    def quiet(a, s):
        w = m.astype(np.float32); return gaussian_filter(a * w, s) / np.maximum(gaussian_filter(w, s), 1e-4)
    L = np.stack([quiet(lampmap[..., c], 1.3) for c in range(3)], -1); L0 = np.stack([quiet(lampmap[..., c], .5) for c in range(3)], -1); k = np.clip(np.abs(L0 - L).max(-1) / (L.max(-1) * .25 + .02), 0, 1)[..., None]; lampmap = L * (1 - k) + L0 * k; sky = quiet(sky, .9)
    ix = distance_transform_edt(~m, return_distances=False, return_indices=True); lampmap, sky = lampmap[ix[0], ix[1]], sky[ix[0], ix[1]]
    print(g.name, 'lamp p50/99', np.percentile(lampmap[m], [50, 90, 99, 99.9]).round(3), 'sky', np.percentile(sky[m], [5, 50, 95]).round(3), 'fill', m.mean().round(2))
    enc = lambda a, top: (np.sqrt(np.clip(a / top, 0, 1)) * 255 + .5).astype(np.uint8)
    if ('lamp', g.name) in res: Image.fromarray(enc(lampmap, 4)).save(f'{OUT}/house-{g.name}-lamp.webp', quality=92, method=5)
    Image.fromarray(enc(sky, 1.5)).save(f'{OUT}/house-{g.name}-sky.webp', quality=88, method=5)

def export(res):
    meta, blob, off = {}, [], 0
    cal = 40 / (4 * math.pi ** 2)                    # Blender watts to "1 facing the flame at a metre"
    for g in (near, room, shell):
        if res: light(g, res, cal)
        # split vertices where the unwrap did, then pack
        f = g.F.ravel(); q = np.round(g.uv * 65535).astype(np.int64); key = f.astype(np.int64) << 32 | q[:, 0] << 16 | q[:, 1]; _, first, inv = np.unique(key, return_index=True, return_inverse=True); v = f[first]; n = len(v)
        lo, hi = g.V.min(0), g.V.max(0); pos = np.zeros((n, 4), np.uint16); pos[:, :3] = np.round((g.V[v] - lo) / (hi - lo) * 65535); pos[:, 3] = g.K[v]
        nor = np.zeros((n, 4), np.int8); nor[:, :3] = np.round(g.N[v] * 127); col = np.zeros((n, 4), np.uint8); col[:, :3] = np.round(np.clip(g.C[v], 0, 1) ** .5 * 255); gr = np.zeros((n, 4), np.uint16); gr[:, :3] = np.round((np.clip(g.G[g.L.ravel()[first]], -15.9, 65.9) + 16) * 800)
        e = {'lo': lo.tolist(), 'hi': hi.tolist(), 'verts': n, 'tris': len(g.F)}
        for name, a in (('pos', pos), ('nor', nor), ('col', col), ('uv', q[first].astype(np.uint16)), ('grain', gr), ('idx', inv.astype(np.uint32))):
            b = a.tobytes(); e[name] = off; off += len(b); blob.append(b)
        meta[g.name] = e
    pack_file(f'{OUT}/house-data.json', b''.join(blob)); open(f'{OUT}/house.json', 'w').write(json.dumps(meta)); print(json.dumps({k: (v['verts'], v['tris']) for k, v in meta.items()}), off // 1024, 'KB')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); t0 = time.time(); logs(); foundation(); roof(); door(); yard(); window(); interior(); print('built', round(time.time() - t0), 's', [sum(map(len, g.F)) for g in (near, room, shell)], flush=True)
    cloths(); [g.done() for g in (near, room, shell)]; export(bake()); print('all', round(time.time() - t0), 's')
