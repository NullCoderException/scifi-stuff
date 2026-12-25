"""Farrow: the bay, the hills behind it, and where people will build.

    python mail/tools/farrow.py out_dir

Metres, y up, looking along -z from the platform at the origin. Rivers do the carving (tools/terrain.py).
Writes farrow.json: heights on a fan of points that spread out with distance, and a list of plots.
"""
import sys, os, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, '..', '..', 'tools')); OUT = sys.argv[1]; sys.argv = sys.argv[:1]
import numpy as np
from scipy.ndimage import gaussian_filter, zoom, map_coordinates
from PIL import Image
from terrain import fbm as fbm2, smooth, receivers, erode, thermal
from pack import pack

fbm = lambda x, y, *a: fbm2(np.atleast_2d(x), np.atleast_2d(y), *a).reshape(np.shape(x))
SPAN, CX, CV = 30000., 0., 9500.                 # the simulated square; v is forward (-z)
def axes(n): c = (np.arange(n) + .5) / n * SPAN - SPAN / 2; return np.meshgrid(c + CX, c + CV)
def shore(u, v):
    """Metres inland, negative at sea."""
    a = np.hypot(u - 430, v - 1130) - 1165; b = (1500 - u) * .93 + (v - 700) * .36; k = 500.; h = np.clip(.5 + .5 * (b - a) / k, 0, 1); d = b * (1 - h) + a * h - k * h * (1 - h)
    w = smooth(60, 500, np.hypot(u, v)); return d + w * (170 * fbm(u / 900 + 5, v / 900, 5) + 60 * fbm(u / 240, v / 240 + 3, 4)) + (1 - w) * 6
def layout(n):
    u, v = axes(n); s = shore(u, v); low = 3 + .030 * np.maximum(s, 0) + 26 * smooth(150, 900, s) * (fbm(u / 800, v / 800, 5) + .4)
    far = smooth(700, 5200, s); r = 1 - np.abs(fbm(u / 6500 + 3.3, v / 6500 + 8, 3)) * 2.5; U = far * (.16 + 1.15 * np.clip(r, 0, 1) ** 1.9) * (1 - .75 * smooth(9000, 19000, v)) + .30 * smooth(250, 900, s) * np.clip(1 - np.hypot(u - 1750, v - 3050) / 1100, 0, 1) + .20 * smooth(60, 500, s) * np.clip(1 - np.hypot(u + 1250, v - 900) / 1100, 0, 1)
    return u, v, s, low, U
CACHE = '/tmp/farrow.npz'
h = None
for n, steps, dt, creep in () if os.path.exists(CACHE) else ((512, 130, 3e4, .20), (1024, 36, 2e4, .09), (2048, 9, 8e3, .035)):
    u, v, s, low, U = layout(n); cell = SPAN / n; base = s < 0; base[0] = base[-1] = True; base[:, 0] = base[:, -1] = True; rough = fbm(u / 1400, v / 1400, 7, .55)
    if h is None: h = np.where(base, 0, low + 20 * U + 40 * np.abs(rough) * U)
    else: h = np.where(base, 0, zoom(h, 2, order=1, mode='nearest', grid_mode=True) + rough * 22 * np.clip(U, 0, 1))
    for q in range(steps):
        rec, dist, order, fill = receivers(h, base, cell); A = erode(h, U * 4.2e-3 + 2e-5, base, rec, dist, order, cell, dt, 4.3e-5, .45); h = np.where(base, h, gaussian_filter(h, np.sqrt(2 * creep * dt) / cell)); h = thermal(h, cell, .9, .5); h = thermal(h, cell, .8, .5)
    print(n, 'max', round(h.max()), flush=True)
if h is None: q = np.load(CACHE); h, A = q['h'], q['A']; u, v, s, low, U = layout(h.shape[0])
else: np.savez(CACHE, h=h, A=A)
A = A.reshape(h.shape); h = np.maximum(h, 0) + np.where(s > 0, np.minimum(low, 60) * (1 - smooth(200, 1500, s)) , 0); h = np.where(s > 0, h * smooth(0, 140, s) + 1.2 * smooth(0, 30, s), np.maximum(-60, s * .10)); h = gaussian_filter(h, .8)
cell = SPAN / h.shape[0]; ao = np.ones_like(h)
for q, w in ((2, .5), (7, .7), (24, .8)): ao -= w * np.clip((gaussian_filter(h, q) - h) / (q * cell * .55), 0, 1)
flow = np.clip((np.log10(A) - 4.2) / 3.2, 0, 1)
at = lambda F, u, v: map_coordinates(F, [(v - CV + SPAN / 2) / cell - .5, (u - CX + SPAN / 2) / cell - .5], order=1, mode='nearest')
def height(u, v):
    H = at(h, u, v); land = smooth(2, 12, H); hi = smooth(90, 700, H); rg = lambda k, o: 1 - np.abs(fbm(u / k + 3, v / k + 9, o)) * 2.4
    H = H + hi * (150 * (rg(1100, 6) - .55) + 55 * (rg(330, 5) - .55)) + smooth(30, 200, H) * 14 * (rg(150, 4) - .5); return H + land * (5 * fbm(u / 60, v / 60, 5) * smooth(4, 60, H) + 1.0 * fbm(u / 11, v / 11, 4))
NA, NR = 880, 600; a = np.radians(np.linspace(-100, 100, NA)); r = 9 * (23500 / 9) ** np.linspace(0, 1, NR); R, T = np.meshgrid(r, a); u, v = R * np.sin(T), R * np.cos(T); H = height(u, v)
near = smooth(130, 60, np.hypot(u, v)); H = H * (1 - near) + near * np.minimum(H, -4)                    # the platform stands in the water
lo, hi = float(H.min()), float(H.max()); q = (np.clip((H - lo) / (hi - lo), 0, 1) * 65535).astype('<u2'); b8 = lambda F: (np.clip(at(F, u, v), 0, 1) * 255).astype('u1')
# plots: thickest round the head of the bay, thinner up the valleys
rs = np.random.RandomState(4); P = []
gv, gu = np.gradient(h, cell); slope = np.hypot(gu, gv)
while len(P) < 15000:
    m = 60000; d = rs.exponential(900, m) ; t = rs.uniform(0, 6.283, m); pu, pv = -260 + d * np.cos(t), 1500 + d * np.sin(t); sd = shore(pu, pv); Hh = at(h, pu, pv); sl = at(slope, pu, pv); ok = (sd > 14) & (Hh > 1.5) & (sl < .42) & (np.hypot(pu, pv) > 190) & (np.abs(np.arctan2(pu, pv)) < 1.7) & (Hh < 420) & (rs.rand(m) < np.exp(-Hh / 150) * (.35 + np.exp(-np.maximum(sd, 0) / 500)))
    P += [(pu[i], pv[i], rank) for i, rank in zip(np.where(ok)[0], (d + sd * .5)[ok])]
P = np.array(P); cellid = np.round(P[:, :2] / 15).astype(int); _, keep = np.unique(cellid, axis=0, return_index=True); rs.shuffle(keep); P = P[keep][:15000]; c = np.round(P[:, :2] / 15) * 15 + rs.uniform(-2.5, 2.5, (len(P), 2)); order = np.argsort(P[:, 2]); P = np.stack([c[:, 0], -c[:, 1], height(c[:, 0], c[:, 1])], 1)[order]
F = []
while len(F) < 26000:
    m = 60000; d = 200 * (6500 / 200) ** rs.rand(m); t = rs.uniform(-1.6, 1.6, m); pu, pv = d * np.sin(t), d * np.cos(t); Hh = at(h, pu, pv); ok = (Hh > 4) & (at(slope, pu, pv) < .8) & (Hh < 900) & (fbm(pu / 420, pv / 420, 4) + .5 * at(flow, pu, pv) > -.02 + .2 * rs.rand(m)); F += list(zip(pu[ok], pv[ok]))
F = np.array(F[:26000]); F = np.stack([F[:, 0], -F[:, 1], height(F[:, 0], F[:, 1])], 1)
blob = q.tobytes() + b8(ao).tobytes() + b8(flow).tobytes() + b'\0' * (-(q.nbytes + 2 * q.size) % 4) + P.astype('<f4').tobytes() + F.astype('<f4').tobytes()
pack(os.path.join(OUT, 'farrow-data.json'), blob); json.dump({'na': NA, 'nr': NR, 'a': float(a[-1]), 'r0': 9, 'r1': 23500, 'lo': lo, 'hi': hi, 'plots': len(P), 'trees': len(F)}, open(os.path.join(OUT, 'farrow.json'), 'w')); print('KB', os.path.getsize(os.path.join(OUT, 'farrow-data.json')) // 1024, lo, hi, len(P))
sh = np.clip((.6 - gu * .7 + gv * .4) / np.sqrt(1 + slope ** 2), 0, 1) * ao; I = np.stack([sh, sh, sh], -1); I[h < 0] = (.2, .3, .5); pj = ((P[:, 0] - CX + SPAN / 2) / cell).astype(int), ((-P[:, 1] - CV + SPAN / 2) / cell).astype(int); I[pj[1], pj[0]] = (1, .3, .1); I[int((0 - CV + SPAN / 2) / cell) + 0, int(SPAN / 2 / cell)] = (1, 1, 0); Image.fromarray((np.clip(I[::-1], 0, 1) ** .6 * 255).astype('u1')).resize((1100, 1100)).save('/tmp/farrow.jpg')
