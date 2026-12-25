"""The country the house is in: 56,000 km of it, then the middle 7,000 km again, then the nearest 1,000.

    python tools/ground.py out_dir

Same uplift and rivers as tools/terrain.py. People settle where there's water and flat land, and build
roads to the next town. Writes land-{c,m,b}.webp (slope x, slope z, distance to water) and
life-{c,m,b}.webp (lights, dryness, height), plus height-b.png for the mesh.
"""
import sys, os, time, json
import numpy as np
from scipy.ndimage import gaussian_filter, zoom, distance_transform_edt, map_coordinates
from PIL import Image
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets'; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from terrain import fbm, smooth, receivers, erode, thermal
BIG, MID, NEAR = 5.6e7, 7.0e6, 1.0e6; UNIT = 64000.0                 # erosion is run as if every map were 64 km wide
grid = lambda n, S: np.meshgrid(*[(np.arange(n) + .5) / n * S - S / 2] * 2)

def grow(h, sea, U, n, passes):
    """Erode h (metres in the 64 km pretend world) with the sea as base level."""
    for m, steps, dt, creep in passes:
        k = m / h.shape[0]
        if k != 1: h, sea, U = zoom(h, k, order=1, mode='nearest', grid_mode=True), zoom(sea.astype(float), k, order=1, mode='nearest', grid_mode=True) > .5, zoom(U, k, order=1, mode='nearest', grid_mode=True)
        cell = UNIT / m; base = sea.copy(); base[0] = base[-1] = True; base[:, 0] = base[:, -1] = True
        for _ in range(steps):
            rec, dist, order, fill = receivers(h, base, cell); A = erode(h, U * 4.6e-3, base, rec, dist, order, cell, dt, 4.3e-5, .45)
            h = np.where(base, h, gaussian_filter(h, np.sqrt(2 * creep * dt) / cell)); h = thermal(h, cell, .95, .5)
    return h, sea, A.reshape(h.shape), fill.reshape(h.shape)

def settle(rs, land, slope, A, dry, dsea, n, count, seed_map=None):
    """Towns by suitability, then roads. Returns light density."""
    river = np.clip((np.log10(A) - 5.6) / 2.2, 0, 1); s = land * np.exp(-slope * 5) * (.10 + 1.1 * np.exp(-dsea / 7) + 1.0 * gaussian_filter(river, 2) * 2.2) * (1.15 - dry * .75)
    X, Y = np.meshgrid(np.arange(n), np.arange(n)); s *= np.clip(.35 + 2.4 * fbm(X / n * 7 + 3, Y / n * 7 + 8, 3), .02, 3) ** 2
    if seed_map is not None: s *= .15 + seed_map / seed_map.max() * 4
    p = s.ravel() / s.sum(); at = rs.choice(n * n, count, p=p); y, x = at // n, at % n; size = (1 / (np.arange(count) + 6.)) ** .72; size /= size[0]
    D = np.zeros((n, n)); 
    for sig, w, pw in ((.7, 2.2, .5), (2.2, 7., 1.1), (6.5, 22., 1.8)): q = np.zeros((n, n)); np.add.at(q, (y, x), size ** pw * w); D += gaussian_filter(q, sig)
    road = np.zeros((n, n)); P = np.stack([x, y], 1).astype(float)
    for i in range(1, count):
        d = np.hypot(*(P[:i] - P[i]).T); near = np.argsort(d / (size[:i] ** .22))[:2 + (rs.rand() < .3)]
        for j in near:
            L = d[j]
            if L < 3 or L > n * .11: continue
            m = max(3, int(np.log2(L)) - 1); pts = np.array([P[i], P[j]])
            for lv in range(m): mid = (pts[:-1] + pts[1:]) / 2; e = pts[1:] - pts[:-1]; mid += np.stack([-e[:, 1], e[:, 0]], 1) * rs.randn(len(mid), 1) * .11; q = np.empty((len(pts) * 2 - 1, 2)); q[::2], q[1::2] = pts, mid; pts = q
            t = np.linspace(0, len(pts) - 1, int(L * 2.2)); k = np.minimum(t.astype(int), len(pts) - 2); q = pts[k] + (pts[k + 1] - pts[k]) * (t - k)[:, None]; u = np.round(q).astype(int); ok = ((u >= 0) & (u < n)).all(1); u = u[ok]; w = (size[i] + size[j]) ** .55; over = land[u[:, 1], u[:, 0]]
            if over.mean() > .80: b = rs.rand(len(u)) < .30; np.maximum.at(road, (u[b, 1], u[b, 0]), (w * over * (.4 + 1.6 * rs.rand(len(u)) ** 3))[b])   # villages along the way, not a line
    return (D + gaussian_filter(road, .6) * .85) * (.15 + .85 * land), len(at)

def save(tag, h, sea, A, dry, D, relief, top, big):
    n = h.shape[0]; gz, gx = np.gradient(np.where(sea, 0, gaussian_filter(h, .6)), UNIT / n); wet = sea | (A > 10 ** big); d = np.where(wet, -distance_transform_edt(wet) + .5, distance_transform_edt(~wet) - .5); d = np.where(sea, d, np.maximum(d, -.45)); d = gaussian_filter(d, .9)
    enc = lambda g: .5 + .5 * np.sign(g) * np.sqrt(np.clip(np.abs(g) / 1.5, 0, 1)); w = lambda name, *c: (Image.fromarray(np.stack([(np.clip(q, 0, 1) * 255 + .5).astype(np.uint8) for q in c], -1)).save(f'{OUT}/{name}.webp', quality=91, method=4), print(name, os.path.getsize(f'{OUT}/{name}.webp') // 1024, 'KB'))
    w(f'land-{tag}', enc(gx * relief), enc(gz * relief), .5 + .5 * np.sign(d) * np.sqrt(np.clip(np.abs(d) / 48, 0, 1))); w(f'life-{tag}', np.clip(D / np.percentile(D[~sea], 99.7), 0, 1) ** .5, dry, np.clip(gaussian_filter(np.maximum(h, 0), n / 190) / top * 1.5, 0, 1))
    c = np.where(sea[..., None], [8, 14, 30], np.clip((.55 - gx * relief * .9 + gz * relief * .3), 0, 1.2)[..., None] * (np.array([70, 90, 70]) * (1 - dry[..., None]) + np.array([130, 110, 80]) * dry[..., None])) + (np.clip(D / np.percentile(D[~sea], 99.7), 0, 1) ** .8)[..., None] * np.array([255, 190, 110]); Image.fromarray(np.clip(c, 0, 255).astype(np.uint8)).resize((1024, 1024)).save(f'/tmp/land-{tag}.jpg')

def level(tag, span, n0, n, passes, f, U, count, rs, crowd=None, wet=8.05):
    """One map: f is signed "how far inland", U how fast it rises, both on an n0 grid."""
    t0 = time.time(); X, Z = grid(n0, span); sea = f < 0; h = np.where(sea, -60 * np.clip(-f * 4, 0, 1), 20 * np.clip(f, 0, 1) + 30 * np.abs(fbm(X / span * 53, Z / span * 53, 5)) * U)
    h, sea, A, _ = grow(h, sea, U, n0, passes); m = h.shape[0]
    if n > m: h, A, sea = zoom(h, n / m, order=1, mode='nearest', grid_mode=True), zoom(A, n / m, order=0, mode='nearest', grid_mode=True), zoom(sea.astype(float), n / m, order=1, mode='nearest', grid_mode=True) > .5
    X, Z = grid(n, span); k = n / 2048; ds = distance_transform_edt(~sea) - distance_transform_edt(sea); sea = gaussian_filter(ds, 2 * k) + 7 * k * fbm(X / span * 64, Z / span * 64, 6, .6) < 0
    if n > m: h = h + 40 * fbm(X / span * 230, Z / span * 230, 4) * np.clip(gaussian_filter(np.hypot(*np.gradient(h, UNIT / n)), 3) * 2, 0, 1)
    h = np.where(sea, np.minimum(h, 0), np.maximum(h, .5)); sd = distance_transform_edt(~sea) - distance_transform_edt(sea); land = ~sea; dsea = np.maximum(sd, 0) / k
    dry = np.clip(.42 + 1.1 * fbm(X / 6e6 + 1, Z / 6e6 + 7, 4) + .25 * fbm(X / span * 9, Z / span * 9, 4) + .25 * np.clip(dsea / 160, 0, 1) - .15 * np.exp(-dsea / 12), 0, 1)
    gz, gx = np.gradient(h, UNIT / n); D, c = settle(rs, land, np.hypot(gx, gz), A, dry, dsea, n, count, crowd); print(tag, 'peak', round(h.max()), 'sea', sea.mean().round(2), 'towns', c, round(time.time() - t0), 's', flush=True)
    save(tag, h, sea, A, dry, D, .85, 1100, wet); return h, sd * span / n, D

def child(parent, U, pspan, span, n0, seed, lakes):
    """Zoom into the middle of a map: its coast and its ranges, with more to say about both."""
    h, sd, D = parent; X, Z = grid(n0, span); at = lambda a, n: map_coordinates(a, [(Z + pspan / 2) / pspan * n - .5, (X + pspan / 2) / pspan * n - .5], order=1, mode='nearest'); r = np.hypot(X, Z)
    f = np.clip(at(gaussian_filter(sd, 1.5), sd.shape[0]) / (span * .055), -1, lakes) + .60 * fbm(X / span * 4.2 + seed, Z / span * 4.2 + seed * 3, 6) + .30 * np.exp(-(r / (span * .10)) ** 2)
    up = at(zoom(U, 1), U.shape[0]) * .75 + .20; ridge = np.clip(1 - np.abs(fbm(X / span * 5 + seed * 2, Z / span * 5 + 6, 3)) * 2.4, 0, 1) ** 1.5; u = np.clip(f * 5, 0, 1) * up * (.12 + .95 * ridge)
    return f, np.maximum(u, np.clip(f * 5, 0, 1) * .8 * np.exp(-(r / (span * .05)) ** 2)), np.maximum(zoom(at(D, D.shape[0]), 2048 / n0, order=1), 0) + 1e-3

if __name__ == '__main__':
    rs = np.random.RandomState(21); X, Z = grid(640, BIG); r = np.hypot(X, Z); wx, wz = 1.4e6 * fbm(X / 4e6, Z / 4e6, 4), 1.4e6 * fbm(X / 4e6 + 9, Z / 4e6 + 5, 4)
    f = 1.5 * fbm((X + wx) / 8.5e6 + 4.2, (Z + wz) / 8.5e6 + 1.7, 7, .55) + .42 * np.exp(-(r / 2.6e6) ** 2) + .06
    belt = np.clip(1 - np.abs(fbm((X + wx) / 5.5e6 + 11, (Z + wz) / 5.5e6 + 3, 3)) * 3.4, 0, 1) ** 2; belt = np.maximum(belt, .95 * np.exp(-(r / 9e5) ** 2)); U = np.clip(f * 5, 0, 1) * (.05 + .95 * belt)
    c = level('c', BIG, 640, 4096, ((640, 45, 4e4, .16), (1280, 10, 2e4, .06), (2560, 3, 8e3, .02)), f, U, 11000, rs, None, 7.9)
    P = ((512, 60, 4e4, .22), (1024, 14, 2e4, .10), (2048, 4, 8e3, .035))
    fm, Um, Dm = child(c, U, BIG, MID, 512, 5., .16); m = level('m', MID, 512, 2048, P, fm, Um, 3600, rs, Dm, 7.95)
    fb, Ub, Db = child(m, Um, MID, NEAR, 512, 9., .13); B, _, _ = level('b', NEAR, 512, 2048, P, fb, Ub, 2600, rs, Db, 7.95)
    b = np.clip(B, -20, 3000).reshape(1024, 2, 1024, 2).mean((1, 3)); lo, hi = -20., float(b.max()) + 1; v = ((b - lo) / (hi - lo) * 65535).astype(np.uint16); Image.fromarray(np.concatenate([(v >> 8).astype(np.uint8), (v & 255).astype(np.uint8)], 1)).save(f'{OUT}/height-b.png', optimize=True); open(f'{OUT}/ground.json', 'w').write(json.dumps({'spans': [NEAR, MID, BIG], 'lo': lo, 'hi': hi}))
