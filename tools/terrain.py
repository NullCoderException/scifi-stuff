"""Grow the valley's mountains: uplift against river erosion (implicit stream power, after
Braun & Willett 2013), at three resolutions, then bake what the shader wants to know.

    python tools/terrain.py out_dir

x runs along the ring, z across it, metres, lamp at the origin.
"""
import sys, os, time, heapq
import numpy as np
from numba import njit, prange
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
from PIL import Image

SPAN = 64000.0                     # metres, side to side
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets'
LAKE = -46.0

rs = np.random.RandomState(7); PERM = rs.permutation(256); PERM = np.concatenate([PERM, PERM]).astype(np.int64)
ANG = np.arange(256) / 256 * 2 * np.pi; GX, GY = np.cos(ANG), np.sin(ANG)

@njit(parallel=True, fastmath=True)
def noise(X, Y):
    out = np.empty(X.shape)
    for j in prange(X.shape[0]):
        for i in range(X.shape[1]):
            x, y = X[j, i], Y[j, i]; a, b = int(np.floor(x)), int(np.floor(y)); f, g = x - a, y - b; a &= 255; b &= 255
            u = f * f * f * (f * (f * 6 - 15) + 10); v = g * g * g * (g * (g * 6 - 15) + 10)
            h = lambda p, q: PERM[PERM[(a + p) & 255] + ((b + q) & 255)]
            n00 = GX[h(0, 0)] * f + GY[h(0, 0)] * g; n10 = GX[h(1, 0)] * (f - 1) + GY[h(1, 0)] * g
            n01 = GX[h(0, 1)] * f + GY[h(0, 1)] * (g - 1); n11 = GX[h(1, 1)] * (f - 1) + GY[h(1, 1)] * (g - 1)
            out[j, i] = 1.5 * ((n00 + (n10 - n00) * u) * (1 - v) + (n01 + (n11 - n01) * u) * v)
    return out

def fbm(x, y, octaves, rough=0.5):
    s, a = 0, 0.5
    for i in range(octaves): s = s + a * noise(x, y); x, y, a = x * 2.03 + 17.1, y * 2.03 - 9.7, a * rough
    return s

smooth = lambda a, b, x: (lambda t: t * t * (3 - 2 * t))(np.clip((x - a) / (b - a), 0, 1))

DJ = np.array([-1, -1, -1, 0, 0, 1, 1, 1]); DI = np.array([-1, 0, 1, -1, 1, -1, 0, 1]); DL = np.array([2 ** .5, 1, 2 ** .5, 1, 1, 2 ** .5, 1, 2 ** .5])

@njit
def receivers(h, base, cell):
    """Steepest-descent receiver of every node, with pits drained by a priority flood."""
    H, W = h.shape; n = H * W; rec = np.arange(n); dist = np.full(n, cell); order = np.empty(n, np.int64); done = np.zeros(n, np.uint8)
    # bucketed flood: a binary heap keyed on filled height

    heap = [(0.0, 0)]; heap.pop(); fill = h.copy().ravel(); hr = h.ravel(); br = base.ravel()
    for k in range(n):
        if br[k]: heapq.heappush(heap, (fill[k], k)); done[k] = 1
    m = 0
    while heap:
        z, k = heapq.heappop(heap); order[m] = k; m += 1; j, i = k // W, k % W
        for d in range(8):
            a, b = j + DJ[d], i + DI[d]
            if a < 0 or b < 0 or a >= H or b >= W: continue
            q = a * W + b
            if done[q]: continue
            done[q] = 1; rec[q] = k; dist[q] = DL[d] * cell; fill[q] = max(hr[q], z + 1e-3); heapq.heappush(heap, (fill[q], q))
    # where there is a real downhill neighbour, prefer the steepest
    for q in range(n):
        if br[q]: continue
        j, i = q // W, q % W; best = 0.0
        for d in range(8):
            a, b = j + DJ[d], i + DI[d]
            if a < 0 or b < 0 or a >= H or b >= W: continue
            s = (fill[q] - fill[a * W + b]) / (DL[d] * cell)
            if s > best: best = s; rec[q] = a * W + b; dist[q] = DL[d] * cell
    return rec, dist, order[:m], fill

@njit
def erode(h, U, base, rec, dist, order, cell, dt, K, mexp):
    n = h.size; A = np.full(n, cell * cell); hr = h.ravel(); ur = U.ravel(); br = base.ravel()
    for t in range(len(order) - 1, -1, -1):
        k = order[t]
        if rec[k] != k: A[rec[k]] += A[k]
    for t in range(len(order)):
        k = order[t]
        if br[k]: continue
        f = K * dt * A[k] ** mexp / dist[k]
        hr[k] = (hr[k] + ur[k] * dt + f * hr[rec[k]]) / (1 + f)
    return A

@njit(parallel=True)
def thermal(h, cell, talus, rate):
    H, W = h.shape; d = np.zeros_like(h)
    for j in prange(1, H - 1):
        for i in range(1, W - 1):
            s = 0.0
            for q in range(8):
                e = h[j, i] - h[j + DJ[q], i + DI[q]]; lim = talus * DL[q] * cell
                if e > lim: s -= e - lim
                elif -e > lim: s += -e - lim
            d[j, i] = s * rate / 8
    return h + d

def grid(n):
    c = (np.arange(n) + .5) / n * SPAN - SPAN / 2; return np.meshgrid(c, c)      # X[j,i]=x, Z[j,i]=z

def layout(n):
    X, Z = grid(n); r = np.hypot(X, Z)
    mz = 700 * np.sin(X / 4300 + .35) * smooth(300, 5000, np.abs(X)) - 160
    off = np.abs(Z - mz) + 520 * fbm(X / 2300, Z / 2300, 4)
    floor = -62 + 13 * fbm(X / 900, Z / 900, 5) + smooth(420, -350, X) * 42 + 46 * smooth(250, 620, off) + smooth(-150, -9000, X) * 40 + smooth(9000, 26000, X) * 60
    side = smooth(780, 5200, off)
    taper = 1 - smooth(9000, 32000, r + 9000 * fbm(X / 11000 + 3, Z / 11000, 4))
    # a few big massifs with lower country between them
    ridge = 1 - np.abs(fbm(X / 9000 + 9, Z / 9000 + 2, 3)) * 2.6
    U = side * (.10 + 1.25 * np.clip(ridge, 0, 1) ** 2.2) * (.07 + .93 * taper)
    return X, Z, r, off, floor, U

def run():
    t0 = time.time(); h = None
    for n, steps, dt, creep in ((512, 170, 3e4, .22), (1024, 45, 2e4, .10), (2048, 14, 8e3, .035)):
        X, Z, r, off, floor, U = layout(n); cell = SPAN / n; base = off < 640
        base[0, :] = base[-1, :] = True; base[:, 0] = base[:, -1] = True
        rough = fbm(X / 1500, Z / 1500, 7, .55)
        if h is None: h = np.where(base, floor, floor + 30 * U + 60 * np.abs(rough))
        else: h = zoom(h, 2, order=1, mode='nearest', grid_mode=True) + rough * 26 * np.clip(U, 0, 1); h = np.where(base, floor, h)
        for s in range(steps):
            rec, dist, order, fill = receivers(h, base, cell)
            A = erode(h, U * 4.6e-3, base, rec, dist, order, cell, dt, 4.3e-5, .45)
            # soil creep: rounds the spurs and sets how far apart the gullies sit
            h = np.where(base, h, gaussian_filter(h, np.sqrt(2 * creep * dt) / cell))
            h = thermal(h, cell, .95, .5); h = thermal(h, cell, .80, .5)
        print(n, 'max', round(h.max()), 'p99', round(np.percentile(h, 99)), 'at', round(time.time() - t0), 's', flush=True)
    return X, Z, r, off, floor, h, A.reshape(h.shape)

@njit(parallel=True)
def light(h, cell, dx, dz, tan):
    """Heightfield shadow toward (dx,dz) at slope tan. 1 lit, 0 shadowed, soft by clearance."""
    H, W = h.shape; out = np.ones_like(h)
    for j in prange(H):
        for i in range(W):
            t, v = 1.5, 1.0
            while t < 700:
                x, y = i + dx * t, j + dz * t
                if x < 0 or y < 0 or x >= W - 1 or y >= H - 1: break
                a, b = int(x), int(y); f, g = x - a, y - b
                q = (h[b, a] * (1 - f) + h[b, a + 1] * f) * (1 - g) + (h[b + 1, a] * (1 - f) + h[b + 1, a + 1] * f) * g
                c = (h[j, i] + t * cell * tan - q) / (t * cell * .06 + 4)
                if c < v: v = c
                if v <= 0: v = 0.0; break
                t *= 1.035; t += .35
            out[j, i] = v
    return out

def save(name, *ch):
    a = np.stack([np.clip(c * 255 + .5, 0, 255).astype(np.uint8) for c in ch], -1)
    Image.fromarray(a).save(os.path.join(OUT, name), quality=88, method=4); print(name, os.path.getsize(os.path.join(OUT, name)) // 1024, 'KB')

if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True); X, Z, r, off, floor, h, A = run(); n = h.shape[0]; cell = SPAN / n
    # the shoulder between river flat and hillside, and the knoll the house stands on
    h = h + smooth(300, 1500, off) * 40 * np.clip(fbm(X / 1100 + 9, Z / 1100, 4) + .3, 0, 1) * (1 - smooth(1500, 3500, off))
    k = 1 - smooth(26, 430, r + 60 * fbm(X / 130, Z / 130, 2) * smooth(20, 90, r))
    h = gaussian_filter(h, 1.1)
    h = h * (1 - k) + (-.012 * np.maximum(0, r - 8)) * k
    ground = np.maximum(h, LAKE)
    gz, gx = np.gradient(ground, cell); slope = np.hypot(gx, gz)
    lit = np.zeros_like(h)
    for el, w in ((14, .22), (24, .26), (36, .24), (50, .16), (64, .12)): lit += w * light(ground, cell, .930, -.368, np.tan(np.radians(el)))
    ao = np.ones_like(h)
    for s, w in ((3, .5), (10, .7), (34, .8)): ao -= w * np.clip((gaussian_filter(ground, s) - ground) / (s * cell * .55), 0, 1)
    curve = gaussian_filter(ground, 2.2) - ground
    snow = 1 - smooth(.74, 1.08, slope + .20 * fbm(X / 210, Z / 210, 4) - np.clip(curve / 16, -.32, .38))
    flow = np.clip((np.log10(A) - 4.2) / 3.2, 0, 1)
    lo, hi = -80.0, float(h.max()) + 1; q = (np.clip((h - lo) / (hi - lo), 0, 1) * 65535).astype(np.uint16)
    np.save('/tmp/h.npy', h)
    small = q.reshape(1024, 2, 1024, 2).mean((1, 3)).astype(np.uint16)
    # 16-bit height as two 8-bit planes side by side: PNG stays lossless through canvas
    Image.fromarray(np.concatenate([(small >> 8).astype(np.uint8), (small & 255).astype(np.uint8)], 1)).save(os.path.join(OUT, 'height.png'), optimize=True)
    print('height.png', os.path.getsize(os.path.join(OUT, 'height.png')) // 1024, 'KB', 'range', lo, hi)
    enc = lambda g: .5 + .5 * np.sign(g) * np.sqrt(np.clip(np.abs(g) / 3, 0, 1))
    save('relief.webp', enc(gx), enc(gz), np.clip(ao, 0, 1)); save('cover.webp', np.clip(lit, 0, 1), np.clip(snow, 0, 1), flow)
    open(os.path.join(OUT, 'terrain.json'), 'w').write('{"span":%g,"lo":%g,"hi":%g}' % (SPAN, lo, hi))
    # a hillshade to look at
    sh = np.clip((.6 - gx * .7 + gz * .2) / np.sqrt(1 + slope ** 2), 0, 1) * (.3 + .7 * lit) * ao
    Image.fromarray((np.clip(sh * (.35 + .65 * snow), 0, 1) ** .6 * 255).astype(np.uint8)).resize((1024, 1024)).save('/tmp/hill.jpg')
