"""The top of the hill: snow, spruces, and the house from One Slow Thought, which nobody has moved."""
import sys, os, base64, gzip; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from props import *; from plants import tufts
import layout as Lo
r = Room('hill', ['sky', 'lamp'], 81); q = random.Random(4); HX, HY = Lo.HOUSE; G = Lo.ground; TURN = .62
HZ = G(HX, HY) + 1.42                                   # the flame's height: the house is drawn round its lamp
house = T(HX, HY, HZ) @ Rot(TURN)              # their window looks down -x; turned so it looks at the path
# snow, banked round the house
def snow(x, y):
    h = G(x, y); d = hypot(x - HX - 1.5, y - HY - 2); k = Lo.smooth(9, 4.5, d) if 0 else max(0, min(1, (9 - d) / 4.5)); return h * (1 - k) + (HZ - 1.40) * k
XS = np.unique(np.concatenate([np.linspace(-130, 20, 120), np.linspace(20, 74, 170), np.linspace(74, 130, 40)])); YS = np.concatenate([np.linspace(0, 26, 80), np.linspace(27, 74, 36)])
DX, DY = (house @ Vector((-2.0, -2.15, 0)))[:2]; TR = [(33.2 + (DX - 33.2) * t, 2.5 + (DY - 2.5) * t ** 1.5 - 1.1 * sin(t * pi) * t) for t in [k / 40 for k in range(41)]]      # the path the feet take
def way(x, y): return min(hypot(x - a, y - b) for a, b in TR)
def top(x, y): h = snow(x, y); d = way(x, y) if 30 < x < 54 and y < 16 else 9; return h - .16 * math.exp(-(d / .55) ** 2) + .05 * math.exp(-((d - 1.0) / .4) ** 2)
with r.to('A'):
    hut = lambda x, y: 28.6 < x < 32.6 and y < 4.8
    V = [(float(x), float(y), top(x, y)) for y in YS for x in XS]; n = len(XS); F = [(j * n + i, j * n + i + 1, (j + 1) * n + i + 1, (j + 1) * n + i) for j in range(len(YS) - 1) for i in range(n - 1) if not hut((XS[i] + XS[i + 1]) / 2, (YS[j] + YS[j + 1]) / 2)]; r.mesh(V, F, 'snow', '#ffffff', smooth=True)
r.meta['path'] = [[a, b, top(a, b)] for a, b in TR]; r.meta['flame'] = [HX, HY, HZ]
# the way out of the stairs: a stone hut with a door standing open
with r.to('B', 1.2), r.at(T(30.6, 2.4, Lo.TOP)):
    for y in (2.35,): r.box((0, y, 1.3), (4.4, .3, 3.0), 'rock', '#ffeedd', .05)
    r.box((-2.1, 0, 1.3), (.3, 4.6, 3.0), 'rock', '#ffeedd', .05); r.box((0, .0, 2.95), (5.0, 5.2, .22), 'oak', '#a88868', .02); r.grid(lambda u, v: (-2.6 + 5.2 * u, -2.7 + 5.4 * v, 3.06 + .42 * (sin(pi * u) * sin(pi * v)) ** .4), 24, 24, 'snow', '#ffffff')
    for y0, y1 in ((-2.4, -.62), (.52, 2.4)): r.box((2.1, (y0 + y1) / 2, 1.3), (.3, y1 - y0, 3.0), 'rock', '#ffeedd', .05)
    r.box((2.1, -.05, 2.5), (.3, 1.2, .7), 'rock', '#ffeedd', .05)
    with r.at(T(2.28, .55, .0), Rot(.35)): r.box((.55, 0, 1.06), (1.08, .06, 2.1), 'oak', '#b88858', .01)
# the house, straight out of chapter one's file
M = json.load(open(f'{HERE}/../../assets/house.json')); B_ = gzip.decompress(base64.b64decode(json.load(open(f'{HERE}/../../assets/house-data.json'))['gzip']))
def their(name, atlas, dens, skip=()):
    e = M[name]; n, t = e['verts'], e['tris']; lo, hi = np.array(e['lo']), np.array(e['hi']); pos = np.frombuffer(B_, '<u2', n * 4, e['pos']).reshape(-1, 4); P = lo + pos[:, :3] / 65535 * (hi - lo); kind = pos[:, 3]; N = np.frombuffer(B_, 'i1', n * 4, e['nor']).reshape(-1, 4)[:, :3] / 127; C = (np.frombuffer(B_, 'u1', n * 4, e['col']).reshape(-1, 4)[:, :3] / 255) ** 2; I = np.frombuffer(B_, '<u4', t * 3, e['idx']).reshape(-1, 3)
    P = np.stack([P[:, 0], -P[:, 2], P[:, 1]], 1); N = np.stack([N[:, 0], -N[:, 2], N[:, 1]], 1)      # y up to z up
    mats = ['snow', 'oak', 'oak', 'rock', 'glaze', 'paintmetal', 'brass', 'snow', 'bark', 'oak', 'cloth', 'glaze', 'glaze']; k = kind[I[:, 0]]; qc = np.round(C[I].mean(1) ** .5 * 7).astype(int); key = k * 1000 + qc[:, 0] * 100 + qc[:, 1] * 10 + qc[:, 2]
    with r.to(atlas, dens), r.at(house):
        for u in np.unique(key):
            f = I[key == u]; kd = int(u // 1000)
            if kd in skip: continue
            vs, inv = np.unique(f, return_inverse=True); c = C[f].reshape(-1, 3).mean(0); avg = np.array(MATS[mats[kd]]['avg']); c = np.clip(c / avg * (1 if kd not in (0, 7) else 1), 0, 1) if kd not in (7,) else np.ones(3)
            me = bpy.data.meshes.new('h'); me.from_pydata(P[vs].tolist(), [], inv.reshape(-1, 3).tolist()); me.update(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.normals_split_custom_set_from_vertices(N[vs].tolist()); me.uv_layers.new(name='uv0'); r.obj(me, mats[kd], tuple(float(x) for x in c), False, smooth=True)
their('out', 'V', 1); their('near', 'V', 1, skip=(12, 11))
with r.at(house):
    r.mesh([(.30, -.64, -.42), (.30, .64, -.42), (.30, .64, .92), (.30, -.64, .92)], [(0, 3, 2, 1)], 'glaze', '#ffb45e', light='window')
    r.light('AREA', 'lamp', (-.45, 0, .22), 300, kelvin(2350), .95, aim=(-6, 0, -1.5), size_y=.95); r.light('POINT', 'lamp', (-.75, 0, .1), 14, kelvin(2350), .2)
    r.meta['window'] = [list(r.stack[-1] @ Vector(p)) for p in ((-.12, 0, .2), (-1, 0, .2))]
# spruces under snow
def spruce(h, seed, k_=1.0):
    s = random.Random(seed); v, f, sv, sf = [], [], [], []; r.lathe([(0, 0), (.11 * h / 8, 0), (.03, h * .9), (0, h * .95)], 'bark', n=7, solid=False); z = h * .10
    while z < h * .98:
        R_ = (h - z) * .24 + .10; m = max(5, int((13 * (1 - z / h) + 5) / k_)); o = s.uniform(0, 6)
        for k in range(m):
            a = o + 6.283 * k / m + s.uniform(-.15, .15); L = R_ * s.uniform(.75, 1.15); w = L * .34 * k_; dr = L * s.uniform(.30, .50); c, d = cos(a), sin(a)
            for (vv, ff, up, sh) in ((v, f, 0, 1), (sv, sf, .05 + .03 * L, .84)):
                b = len(vv); pts = [(0, 0, 0), (.45, w * .8, -.18), (.45, 0, .06), (.45, -w * .8, -.18), (1, 0, -.6), (.82, w * .45, -.52), (.82, -w * .45, -.52)]
                for t, sd, dz in pts: x, y = c * L * t * sh - d * sd * sh, d * L * t * sh + c * sd * sh; vv.append((x, y, z + dz * dr * (1.2 if t > .5 else 1) + up * (1 - .4 * t)))
                ff += [(b, b + 1, b + 2), (b, b + 2, b + 3), (b + 2, b + 1, b + 5), (b + 2, b + 5, b + 4), (b + 2, b + 4, b + 6), (b + 2, b + 6, b + 3)]
        z += (.21 + .035 * h * (1 - z / h)) * k_ ** 1.3
    r.mesh(v, f, 'leaf', '#2f4a38', uv=[(.05, .02)] * (len(f) * 3), smooth=True); r.mesh(sv, sf, 'snow', '#ffffff', smooth=True)
with r.to('V'):
    kinds = []
    for i, h in enumerate((7.5, 9.5, 11.5, 6.0, 8.4)):
        with r.record() as c: spruce(h, i)
        kinds.append(list(c.parts)); del r.parts[-len(c.parts):]
    far = []
    for i, h in enumerate((7.5, 9.5, 11.5, 8.4)):
        with r.record() as c: spruce(h, i, 1.55)
        far.append(list(c.parts)); del r.parts[-len(c.parts):]
    n = 0
    while n < 270:
        x, y = q.uniform(-128, 128), 2.5 + 70 * q.random() ** 1.1
        if (20 < x < 72 and y < 24) or (hypot(x - HX, y - HY) < 13) or (x < 40 and y < 6 and q.random() < .6): continue
        n += 1; m = T(x, y, top(x, y) - .15) @ Rot(q.uniform(0, 6.28)) @ Sc(q.uniform(.55, 1.15)); r.parts += [dict(e, w=m @ e['w']) for e in q.choice(kinds if y < 18 else far)]
    for x, y, h in ((44.2, 18.5, .9), (59.8, 17.5, 1.0), (62.5, 8.8, .72), (24.0, 8.5, .8), (40.0, 13.5, .55)): m = T(x, y, top(x, y) - .15) @ Sc(h); r.parts += [dict(e, w=m @ e['w']) for e in kinds[int(x) % 5]]
    r.tube([(0, 0, 0), (0, 0, 0.001)], .001, 'oak') if 0 else None
    for k in range(13):       # a fence that has mostly gone under
        x = 36 + k * 2.1; y = 15.5 + 1.5 * sin(k * .5); z = top(x, y); r.box((x, y, z + .35), (.10, .10, 1.1), 'oak', '#a89078', .01); r.box((x, y, z + .93), (.15, .15, .09), 'snow', '#ffffff', .03)
        if k < 12: x2 = x + 2.1; y2 = 15.5 + 1.5 * sin((k + 1) * .5); r.tube([(x, y, z + .62), (x2, y2, top(x2, y2) + .62)], .035, 'oak', '#a89078', n=5)
r.skylayer = 'sky'; r.sky((.20, .30, .62), .42); r.light('AREA', 'sky', (-160, 60, 150), 120000, '#ffb090', 60, aim=(20, 5, 95))
r.probe((40, 4, 101), (-60, -60, 95), (130, 60, 160)); r.glows('window', 'lamp', 9, 16); r.meta['cell'] = 26
r.main(dict(a=dict(pos=(42, -24, 102), aim=(42.5, 8, 99.6), fov=48, size=(960, 540), spp=16), c=dict(pos=(45, 2, 99.6), aim=(HX, HY, HZ), fov=40, size=(960, 540), spp=16)), 2048, 32)
