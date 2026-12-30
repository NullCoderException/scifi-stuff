"""Tileable materials, made from noise. Writes ../assets/mat/<i>_a.webp (albedo, sRGB) and <i>_n.webp (normal xy, roughness),
full-quality PNGs for Blender in work/mat/, and materials.json. Run: .venv/bin/python textures.py [name ...]"""
import json, os, sys, zlib
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image
N = 1024
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = f'{HERE}/work/mat'; OUT = f'{HERE}/../assets/mat'
os.makedirs(WORK, exist_ok=True); os.makedirs(OUT, exist_ok=True)
fy, fx = np.meshgrid(np.fft.fftfreq(N) * N, np.fft.fftfreq(N) * N, indexing='ij')
Y, X = np.meshgrid((np.arange(N) + .5) / N, (np.arange(N) + .5) / N, indexing='ij')

def rng(s): return np.random.default_rng(zlib.crc32(str(s).encode()))
def noise(seed, beta=2.0, lo=1, hi=512, sx=1.0, sy=1.0):
    """spectral noise, zero mean, unit deviation; sx, sy stretch it"""
    f = np.hypot(fx * sx, fy * sy); amp = np.where((f >= lo) & (f <= hi), np.maximum(f, 1e-6) ** (-beta / 2 - .5 + .5), 0)
    z = np.fft.ifft2(np.fft.fft2(rng(seed).standard_normal((N, N))) * amp).real
    return (z - z.mean()) / (z.std() + 1e-9)
def cells(seed, n):
    p = rng(seed).random((n, 2)); d, i = cKDTree(p, boxsize=1).query(np.stack([X, Y], -1).reshape(-1, 2) % 1, k=2)
    return d[:, 0].reshape(N, N), d[:, 1].reshape(N, N), i[:, 0].reshape(N, N)
def warp(a, dx, dy, order=1): return nd.map_coordinates(a, [(Y * N - .5 + dy * N), (X * N - .5 + dx * N)], order=order, mode='grid-wrap')
def blur(a, s): return nd.gaussian_filter(a, s, mode='wrap')
def ss(a, b, x): t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)
def mix(a, b, t): t = np.asarray(t)[..., None] if np.ndim(t) else t; return np.asarray(a) * (1 - t) + np.asarray(b) * t
def rgb(h): h = h.lstrip('#'); return np.array([int(h[i:i + 2], 16) / 255 for i in (0, 2, 4)])
def grid(nx, ny, gap, shift=0.0, wob=0.0, seed=0, round_=0.0):
    """running-bond cells: distance to the nearest joint in tile units, and an id per cell"""
    x, y = X + (wob * noise(f'{seed}wx', 2.5, 1, 24) if wob else 0), Y + (wob * noise(f'{seed}wy', 2.5, 1, 24) if wob else 0)
    r = np.floor(y * ny); u = x * nx + shift * (r % 2); c = np.floor(u); fu, fv = u - c, y * ny - r
    dx, dy = np.minimum(fu, 1 - fu) / nx, np.minimum(fv, 1 - fv) / ny
    d = np.minimum(dx, dy)
    if round_: d = np.where(np.maximum(dx, dy) < round_, round_ - np.hypot(round_ - dx, round_ - dy), d)
    return d - gap / 2, ((c % nx) + (r % ny) * nx).astype(int), fu, fv
def pick(seed, ids): return rng(seed).random(ids.max() + 1)[ids]

MATS = {}
def mat(size, metal=0.0, bump=1.0):
    def deco(f): MATS[f.__name__] = (f, size, metal, bump); return f
    return deco
# each returns albedo (sRGB 0..1), height in metres, roughness

@mat(2.4)
def limestone():
    d, i, fu, fv = grid(3, 6, .0022, .5, .0008, 'ls', .004)
    m, f = noise('ls1', 2.2, 2, 90), noise('ls2', 1.2, 30, 500); v = pick('lsv', i); bed = noise('ls3', 2.0, 2, 300, .25, 2.2)
    a = mix(rgb('#cfc2a8'), rgb('#b5a588'), ss(-1.6, 1.8, m * .7 + bed * .6)); a = a * (0.90 + .16 * v)[..., None]
    pits = ss(1.7, 2.6, noise('ls4', .9, 40, 400)); a *= (1 - .28 * pits)[..., None]
    j = ss(0, .0018, d); a = mix(rgb('#8f8168'), a, j)
    return a, j * .004 + f * .00022 + m * .0003 - pits * .0012 + (v - .5) * .0012, .78 + .06 * f.clip(-1, 1) - .06 * v

@mat(3.0)
def travertine():
    d, i, fu, fv = grid(2, 2, .0014, 0, 0, 'tv', .002); v = pick('tvv', i); flip = pick('tvf', i) > .5
    b1, b2 = noise('tv1', 1.9, 1, 260, .18, 2.6), noise('tv2', 1.9, 1, 260, 2.6, .18); b = np.where(flip, b1, b2); c = noise('tv3', 2.4, 1, 30)
    a = mix(rgb('#dbd2c0'), rgb('#b8a88c'), ss(-1.8, 2.6, b + .4 * c)); a *= (.93 + .1 * v)[..., None]
    h = ss(1.55, 2.3, np.where(flip, noise('tv4', 1.2, 12, 420, .35, 1.6), noise('tv5', 1.2, 12, 420, 1.6, .35))); a = mix(a, a * .72, h)
    j = ss(0, .0009, d); a = mix(rgb('#6d5d48'), a, j)
    wear = blur(np.abs(noise('tv6', 2.2, 1, 40)), 6)
    return a, j * .0014 - h * .0006 + .00006 * noise('tv7', 1.0, 60, 500), .20 + .16 * ss(.3, 1.6, wear) + .35 * h + .4 * (1 - j)

@mat(2.0)
def plaster():
    m, f, t = noise('pl1', 2.6, 1, 40), noise('pl2', 1.3, 20, 500), noise('pl3', 1.7, 6, 200, .5, 1.4)
    crack = nd.gaussian_filter(np.abs(noise('pl4', 2.4, 2, 120)), 1); c = (1 - ss(.0, .035, crack)) * ss(.6, 1.6, noise('pl5', 2.5, 1, 8))
    a = mix(rgb('#d8d0c2'), rgb('#c3b8a5'), ss(-1.8, 1.8, m + .4 * t)); a *= (1 - .30 * c)[..., None]
    return a, .0007 * t + .0002 * f + .0009 * m - .0012 * c, .84 + .05 * t.clip(-1, 1)

def wood(seed, dark, light, nx, rough, gap=.0022, wear=.4):
    r = np.floor(X * nx).astype(int); fu = X * nx - r; k = rng(seed).random(nx); off = k[r]
    ends = ((Y + off) % 1.0); e = np.minimum(ends, 1 - ends); d = np.minimum(np.minimum(fu, 1 - fu) / nx, e) - gap / 2
    w = .010 * noise(seed + 'w', 3.2, 1, 6, 1.0, 2.0) + .35 * k[r]; g = np.zeros((N, N))
    base = noise(seed + 'g', 1.6, 2, 500, .35, 16); fine = noise(seed + 'f', .8, 20, 512, .4, 26); g = warp(base, w + off * .37, off, 1); fine = warp(fine, w, off)
    ring = .5 + .5 * np.sin((X * nx * 5 + 1.6 * warp(noise(seed + 'r', 3.2, 1, 7, 1.0, 3.0), off * .5, off) + 20 * k[r]) * 6.283 * .9)
    t = ss(-1.9, 2.1, g * .8 + fine * .45 + (ring - .5) * .9); a = mix(rgb(light), rgb(dark), t); a *= (.82 + .3 * rng(seed + 'v').random(nx)[r])[..., None]
    pores = ss(1.3, 2.4, fine); a *= (1 - .25 * pores)[..., None]; j = ss(0, .0012, d); a = mix(a * .22, a, j)
    s = noise(seed + 's', 2.2, 1, 60)
    return a, j * .003 + .00018 * g - .0002 * pores, rough + .10 * wear * s.clip(-1.5, 1.5) + .1 * pores + .3 * (1 - j)
@mat(1.8)
def oak(): return wood('oak', '#6e4a2a', '#b38b5b', 12, .50)
@mat(1.8)
def walnut(): return wood('wal', '#2a1810', '#6b4329', 9, .34, .0012, .3)

@mat(1.2, 1.0)
def brass():
    m, s = noise('br1', 2.3, 1, 60), noise('br2', 1.0, 8, 512, .15, 5); t = .75 * ss(-.8, 2.6, m + .25 * noise('br3', 1.6, 6, 200))
    a = mix(rgb('#dcb469'), rgb('#8a6538'), t); return a, .00002 * s - .00005 * t, .24 + .07 * s.clip(-1, 1) + .30 * t
@mat(1.2)
def paintmetal():
    m, f = noise('pm1', 2.2, 1, 60), noise('pm2', 1.1, 20, 500); c = ss(2.55, 2.8, noise('pm3', 1.9, 3, 200) + .3 * f)
    a = mix(rgb('#c9c9c6') * (1 + .03 * m)[..., None], rgb('#5a3d2c') * (1 + .15 * f)[..., None], c)
    return a, .00012 * f - .0006 * c, .42 + .06 * m.clip(-1, 1) + .4 * c

@mat(1.0)
def zellige():
    d, i, fu, fv = grid(10, 10, .003, 0, .0007, 'zl', .002); v, v2 = pick('zlv', i), pick('zlw', i); tx, ty = pick('zlx', i) - .5, pick('zly', i) - .5
    m = noise('zl1', 2.0, 4, 200); a = np.ones((N, N, 3)) * rgb('#dfe3de'); a = a * (.66 + .44 * v ** .7)[..., None]; a *= (1 - .10 * ss(0, 2, m))[..., None]
    chip = ss(1.9, 2.3, noise('zl2', 1.7, 6, 250)) * ss(.012, .002, d); a = mix(a, rgb('#c5a98a'), chip * .8); j = ss(0, .0016, d); a = mix(rgb('#b5aea1'), a, j)
    return a, j * .0016 + ((fu - .5) * tx + (fv - .5) * ty) * .0028 + .00022 * m - chip * .0008, .10 + .10 * v2 + .6 * (1 - j) + .4 * chip

@mat(1.5)
def terrazzo():
    a = np.ones((N, N, 3)) * rgb('#c9c0b2'); r = rng('tz'); pal = [rgb(c) for c in ('#7c6a58', '#e9e2d4', '#4f4a46', '#a5583c', '#8fa096', '#d9b98a')]
    for k, n in enumerate((900, 2600)):
        d1, d2, i = cells(f'tz{k}', n); e = ss(.0012, .0026, (d2 - d1) + .0008 * noise(f'tzn{k}', 1.5, 20, 300)); on = pick(f'tzo{k}', i) > (.45 if k == 0 else .55)
        col = np.array(pal)[(pick(f'tzc{k}', i) * len(pal)).astype(int)]; a = mix(a, col * (.9 + .2 * pick(f'tzs{k}', i))[..., None], e * on)
    return a, .00004 * noise('tz2', 1.0, 40, 500), .22 + .08 * noise('tz3', 2.2, 1, 40).clip(-1, 1)

@mat(1.6)
def brick():
    d, i, fu, fv = grid(7, 20, .009, .5, .0012, 'bk', .004); v, v2 = pick('bkv', i), pick('bkw', i); f, m = noise('bk1', 1.3, 10, 500), noise('bk2', 2.2, 1, 40)
    a = mix(rgb('#8c4a34'), rgb('#c08763'), ss(-.2, 1.2, v + .16 * f)); a = mix(a, rgb('#4b3530'), (v2 > .88) * .6); j = ss(0, .003, d + .0006 * f); a = mix(rgb('#a99c89') * (1 + .06 * f)[..., None], a, j)
    a *= (1 - .10 * ss(0, 2, m))[..., None]; return a, j * .005 + .0005 * f + (v - .5) * .002, .82 + .05 * f.clip(-1, 1)

@mat(1.6)
def setts():
    d, i, fu, fv = grid(10, 14, .010, .5, .0035, 'st', .014); v = pick('stv', i); f, m = noise('st1', 1.4, 8, 500), noise('st2', 2.3, 1, 30)
    dome = ss(-.002, .030, d) ; a = mix(rgb('#6b655e'), rgb('#a29a8d'), np.clip(v + .10 * f, 0, 1)); j = ss(0, .006, d); a = mix(rgb('#3d372f'), a, j); a *= (1 - .10 * m.clip(-1, 1))[..., None]
    return a, dome * .011 + .0005 * f + (v - .5) * .003, .62 - .22 * dome + .10 * m.clip(-1, 1)

@mat(1.0)
def cloth():
    u, w = np.sin(X * 6.28318 * 170), np.sin(Y * 6.28318 * 170); weave = np.maximum(u * np.sign(np.sin(Y * 6.28318 * 85)), w * np.sign(np.sin(X * 6.28318 * 85)))
    f, m = noise('cl1', 1.0, 30, 500), noise('cl2', 2.2, 1, 40); a = np.ones((N, N, 3)) * rgb('#d6d2ca') * (1 - .10 * (1 - weave) * .5 + .05 * f + .04 * m)[..., None]
    return a, .0002 * weave + .0002 * f, .92 + 0 * f

@mat(1.2)
def bark():
    r = noise('ba1', 1.7, 6, 300, .45, 3.0); w = warp(r, .02 * noise('ba2', 2.4, 1, 20), 0); c = ss(-.5, .9, np.abs(w) * 1.3 - .3); f = noise('ba3', 1.2, 20, 500); l = ss(1.0, 1.8, noise('ba4', 2.0, 3, 90))
    a = mix(rgb('#2f261e'), rgb('#7d6b58'), c) * (1 + .10 * f)[..., None]; a = mix(a, rgb('#8d9477'), l * .45 * c); return a, c * .010 + .001 * f, .9 + 0 * f

@mat(2.0)
def litter():
    """turf under fallen leaves"""
    f, m = noise('lt1', 1.0, 30, 500), noise('lt2', 2.2, 1, 40); a = mix(rgb('#3a4020'), rgb('#69683a'), ss(-1.5, 1.5, f + .5 * m)); h = .003 * f + .006 * m; R = rng('lt'); im = a.copy(); hh = h.copy()
    pal = [rgb(c) for c in ('#b5642a', '#c98a35', '#8d3f22', '#d8a94c', '#6f4a28', '#a8872f')]; yy, xx = np.mgrid[-40:41, -40:41]
    for k in range(1500):
        cx, cy, t, L = R.integers(N), R.integers(N), R.random() * 6.283, 13 + 12 * R.random(); u = (xx * np.cos(t) + yy * np.sin(t)) / L; v = (-xx * np.sin(t) + yy * np.cos(t)) / L
        wd = .52 * (1 - u * u).clip(0) ** .8 * (1 - .25 * u); s = ss(0, .10, wd - np.abs(v)) * (np.abs(u) < 1); c = pal[R.integers(6)] * (.7 + .5 * R.random()) * (1 + .10 * u)[..., None]; c = mix(c, c * .7, ss(.07, .0, np.abs(v)))
        iy, ix = (yy + cy) % N, (xx + cx) % N; im[iy, ix] = mix(im[iy, ix] * (1 - .25 * ss(0, .3, s))[..., None], c, s); hh[iy, ix] = hh[iy, ix] * (1 - s) + s * (.010 + .004 * R.random() + .006 * v * np.sign(R.random() - .5) + .004 * u * u)
    return im, hh, .82 + 0 * f

@mat(2.4)
def concrete():
    nb = 12; r = np.floor(X * nb).astype(int); fu = X * nb - r; k = rng('cc').random(nb); g = noise('cc1', 1.5, 2, 400, .5, 8); g = warp(g, 0, k[r]); m, f = noise('cc2', 2.4, 1, 40), noise('cc3', 1.1, 20, 500)
    e = np.minimum(fu, 1 - fu) / nb; p = ss(2.0, 2.6, noise('cc4', 1.3, 20, 220)); a = mix(rgb('#a7a39b'), rgb('#83807a'), ss(-1.8, 1.8, m + .35 * g)) * (.95 + .10 * k[r])[..., None]
    a *= (1 - .4 * p)[..., None]; j = ss(0, .0014, e); a *= (.80 + .20 * j)[..., None]
    return a, .0011 * g + .0002 * f + (k[r] - .5) * .003 - .003 * p - .0012 * (1 - j), .74 + .05 * m.clip(-1, 1)

@mat(1.0)
def glaze():
    """smooth paint, enamel, china, lampshade: takes a tint"""
    m = noise('gz1', 2.2, 1, 80); return np.ones((N, N, 3)) * rgb('#e4e1da') * (1 + .012 * m)[..., None], .00001 * m, .16 + .04 * m.clip(-1, 1)

@mat(1.0)
def soot():
    m, f = noise('so1', 2.0, 2, 120), noise('so2', 1.1, 20, 500); return mix(rgb('#2b2926'), rgb('#474039'), ss(-1, 2, m)) * (1 + .06 * f)[..., None], .0003 * f + .0004 * m, .58 + .10 * m.clip(-1, 1)

@mat(1.2, 1.0)
def copper():
    m, s = noise('cu1', 2.3, 1, 60), noise('cu2', 1.0, 8, 512, 5, .15); t = .35 * ss(0, 2.4, m); a = mix(rgb('#f2a27c'), rgb('#b5653f'), t); return a, .00002 * s, .20 + .05 * s.clip(-1, 1) + .12 * t

@mat(.25)
def leaf():
    m, f = noise('lf1', 2.0, 2, 120), noise('lf2', 1.3, 20, 500); sp = ss(1.5, 2.0, noise('lf3', 1.7, 8, 200)); a = np.ones((N, N, 3)) * rgb('#e6dfd2') * (1 + .07 * m + .03 * f)[..., None]; a = mix(a, a * rgb('#7a5a44'), sp * .8); return a, .0002 * m + .0001 * f, .48 + .06 * f.clip(-1, 1)

@mat(.4)
def paper():
    m, f = noise('pp1', 2.0, 2, 60), noise('pp2', 1.2, 30, 500); return np.ones((N, N, 3)) * rgb('#ece4d2') * (1 + .025 * m + .012 * f)[..., None], .000012 * f + .00002 * m, .82 + .04 * f.clip(-1, 1)

@mat(.30)
def knit():
    c, r = 16, 22; u, v = X * c, Y * r; fu = u - np.floor(u) - .5; s = np.sign(fu); w = v + np.abs(fu) * 1.5; fv = w - np.floor(w) - .5
    h = np.clip(1 - (np.abs(np.abs(fu) - .25) / .25) ** 2.2, 0, 1) ** .6 * np.clip(1 - (np.abs(fv) / .5) ** 3, 0, 1) ** .5; f = noise('kn1', 1.0, 30, 500); m = noise('kn2', 2.0, 2, 30)
    return np.ones((N, N, 3)) * rgb('#dcd8d0') * (.45 + .55 * h + .05 * f + .04 * m)[..., None], .0035 * h + .0003 * f, .93 + 0 * f

@mat(3.0)
def snow():
    m, f = noise('sn1', 2.4, 1, 60), noise('sn2', 1.0, 40, 500); return np.ones((N, N, 3)) * rgb('#f4f6fa') * (1 + .012 * m + .015 * f)[..., None], .010 * m + .0012 * f, .62 + .14 * f.clip(-1, 1)

@mat(3.0)
def rock():
    d1, d2, i = cells('rk1', 90); m, f = noise('rk2', 1.9, 2, 200), noise('rk3', 1.2, 20, 500); c = ss(.0, .02, d2 - d1); t = pick('rk4', i)
    a = mix(rgb('#5b5048'), rgb('#8d7d6c'), np.clip(.5 + .25 * m + .5 * (t - .5), 0, 1)) * (.62 + .38 * c + .06 * f)[..., None]; return a, .02 * c * (.6 + .4 * t) + .012 * m + .0015 * f, .88 + 0 * f

@mat(.5)
def skin():
    m, f = noise('sk1', 2.2, 1, 40), noise('sk2', 1.1, 60, 500); return np.ones((N, N, 3)) * rgb('#e8e0d6') * (1 + .025 * m + .010 * f)[..., None], .00025 * m + .00004 * f, .56 + .05 * f.clip(-1, 1)

@mat(1.2, 1.0)
def chrome():
    m, s = noise('ch1', 2.3, 1, 40), noise('ch2', 1.0, 8, 512, 5, .15); return np.ones((N, N, 3)) * rgb('#e2e4e6') * (1 + .02 * m)[..., None], .000006 * m, .13 + .03 * s.clip(-1, 1)

@mat(1.2)
def lino():
    c = (np.floor(X * 4) + np.floor(Y * 4)) % 2; e = np.minimum(np.abs(X * 4 - np.round(X * 4)), np.abs(Y * 4 - np.round(Y * 4))); m, f = noise('li1', 2.0, 2, 80), noise('li2', 1.4, 20, 400)
    a = mix(rgb('#ece3cf'), rgb('#7fa08c'), c) * (1 + .035 * m + .03 * f)[..., None]; a = mix(a, a * .55, np.exp(-(e / .012) ** 2)); return a, -.0006 * np.exp(-(e / .012) ** 2) + .0001 * m, .34 + .06 * m.clip(-1, 1)

@mat(6.0)
def ashlar():
    d, i, fu, fv = grid(4, 8, .0012, .5, seed='as'); j = np.exp(-np.clip(d, 0, 1) / .0010); t = pick('as1', i); m, f = noise('as2', 2.2, 1, 60), noise('as3', 1.3, 20, 500)
    a = np.ones((N, N, 3)) * rgb('#f2ece2') * (1 + .035 * (t - .5) + .022 * m + .012 * f)[..., None]; return a * (1 - .30 * j)[..., None], -.004 * j + .0006 * m + .0004 * f, .62 + .05 * f.clip(-1, 1)

def save(i, name):
    f, size, metal, bump = MATS[name]; a, h, r = f(); px = size / N
    gx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) / (2 * px) * bump; gy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) / (2 * px) * bump
    n = np.stack([-gx, gy, np.ones_like(gx)], -1); n /= np.linalg.norm(n, axis=-1, keepdims=True)   # image row 0 is the top, v points up
    dither = rng('d' + name).random((N, N, 1)) - .5
    A = (np.clip(a, 0, 1) * 255 + .5 + dither * .8).clip(0, 255).astype(np.uint8)
    NR = (np.stack([n[..., 0] * .5 + .5, n[..., 1] * .5 + .5, np.clip(r, .04, 1)], -1) * 255 + .5).clip(0, 255).astype(np.uint8)
    Image.fromarray(A).save(f'{WORK}/{name}_a.png'); Image.fromarray(NR).save(f'{WORK}/{name}_n.png')
    N3 = (n * .5 + .5) * 255; Image.fromarray(N3.clip(0, 255).astype(np.uint8)).save(f'{WORK}/{name}_nb.png'); Image.fromarray(NR[..., 2]).save(f'{WORK}/{name}_r.png')
    Image.fromarray(A).save(f'{OUT}/{i}_a.webp', quality=86, method=6); Image.fromarray(NR).save(f'{OUT}/{i}_n.webp', quality=90, method=6)
    lin = np.where(a <= .04045, a / 12.92, ((np.clip(a, 0, 1) + .055) / 1.055) ** 2.4)
    return dict(id=i, name=name, size=size, metal=metal, avg=[round(float(x), 4) for x in lin.mean((0, 1))], rough=round(float(np.mean(r)), 3))

if __name__ == '__main__':
    only = sys.argv[1:]; J = f'{HERE}/materials.json'; old = {m['name']: m for m in json.load(open(J))} if os.path.exists(J) else {}
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(4) as ex:
        fs = [ex.submit(save, i, n) if (not only or n in only or n not in old) else None for i, n in enumerate(MATS)]
        res = [f.result() if f else old[n] for f, n in zip(fs, MATS)]
    json.dump(res, open(J, 'w'), indent=1); json.dump([dict(size=m['size'], metal=m['metal']) for m in res], open(f'{OUT}/materials.json', 'w'))
    W = 6; H = -(-len(MATS) // W); sheet = Image.new('RGB', (W * 400, H * 400))
    for i, n in enumerate(MATS): sheet.paste(Image.open(f'{WORK}/{n}_a.png').resize((396, 396)), ((i % W) * 400, (i // W) * 400))
    sheet.save(f'{WORK}/sheet.png'); print(len(MATS), 'materials')
