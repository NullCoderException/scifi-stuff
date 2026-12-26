"""Blender's output -> files the browser loads.   .venv/bin/python pack.py hall
geometry  -> assets/<room>/geo.png    every buffer, delta coded, as the pixels of a PNG (hosts serve images to everyone; they don't all serve .bin)
lightmaps -> assets/<room>/<atlas>_<layer>.webp   log2 encoded, STOPS stops below a per-map maximum
panoramas -> assets/<room>/p<i>_<layer>.webp      same encoding, equirectangular
room.json -> everything else"""
import ctypes, glob, json, os, sys
import numpy as np
from PIL import Image
from scipy import ndimage as nd
HERE = os.path.dirname(os.path.abspath(__file__)); STOPS = 11.0; EMIT0 = 128
def _lib():
    if sys.platform == 'darwin': return sorted(glob.glob('/Applications/Blender.app/Contents/**/libOpenImageDenoise*.dylib', recursive=True), key=len)[0]
    import importlib.util; d = os.path.dirname(importlib.util.find_spec('oidn').origin); [ctypes.CDLL(f, ctypes.RTLD_GLOBAL) for f in glob.glob(d + '/lib.linux.x64/libtbb*')]; return glob.glob(d + '/lib.linux.x64/libOpenImageDenoise*')[0]      # pip install oidn
class Oidn:
    def __init__(s):
        L = s.L = ctypes.CDLL(_lib()); L.oidnSetFilterBool = getattr(L, 'oidnSetFilterBool' if sys.platform == 'darwin' else 'oidnSetFilter1b'); P, C, Z = ctypes.c_void_p, ctypes.c_char_p, ctypes.c_size_t
        for n, r, a in (('oidnNewDevice', P, [ctypes.c_int]), ('oidnCommitDevice', None, [P]), ('oidnNewFilter', P, [P, C]), ('oidnNewBuffer', P, [P, Z]), ('oidnGetBufferData', P, [P]), ('oidnSetFilterImage', None, [P, C, P, ctypes.c_int, Z, Z, Z, Z, Z]), ('oidnSetFilterBool', None, [P, C, ctypes.c_bool]), ('oidnCommitFilter', None, [P]), ('oidnExecuteFilter', None, [P]), ('oidnGetDeviceError', ctypes.c_int, [P, ctypes.POINTER(C)]), ('oidnReleaseFilter', None, [P]), ('oidnReleaseBuffer', None, [P])): f = getattr(L, n); f.restype = r; f.argtypes = a
        s.d = L.oidnNewDevice(0); L.oidnCommitDevice(s.d)
    def __call__(s, a):
        L = s.L; h, w, _ = a.shape; a = np.ascontiguousarray(a, np.float32); b = L.oidnNewBuffer(s.d, a.nbytes); p = L.oidnGetBufferData(b); ctypes.memmove(p, a.ctypes.data, a.nbytes); f = L.oidnNewFilter(s.d, b'RT'); L.oidnSetFilterBool(f, b'hdr', True)
        for n in (b'color', b'output'): L.oidnSetFilterImage(f, n, b, 3, w, h, 0, 0, 0)
        L.oidnCommitFilter(f); L.oidnExecuteFilter(f); e = ctypes.c_char_p(); c = L.oidnGetDeviceError(s.d, ctypes.byref(e)); assert not c, e.value
        o = np.empty_like(a); ctypes.memmove(o.ctypes.data, p, a.nbytes); L.oidnReleaseFilter(f); L.oidnReleaseBuffer(b); return o
def spread(a, mask):
    """carry the nearest covered texel into the gaps, so filtering never reaches black"""
    i = nd.distance_transform_edt(~mask, return_distances=False, return_indices=True); return a[i[0], i[1]]
def encode(a, path, q, scale=None, size=None):
    m = scale or float(np.percentile(a.max(-1), 99.99)) * 1.05 + 1e-6; e = np.clip(np.log2(np.maximum(a / m, 1e-9)) / STOPS + 1, 0, 1); im = Image.fromarray((e[::-1] * 255 + .5).astype(np.uint8))
    if size: im = im.resize(size, Image.LANCZOS)
    im.save(path, quality=q, method=4)
    if not size: im.resize((im.width // 2, im.height // 2), Image.BOX).save(path.replace('.webp', '.s.webp'), quality=q, method=4)
    return round(m, 5)
def oct_(n):
    n = n / (np.abs(n).sum(1, keepdims=True) + 1e-12); x, y = n[:, 0].copy(), n[:, 1].copy(); k = n[:, 2] < 0; x[k], y[k] = (1 - np.abs(n[k, 1])) * np.where(n[k, 0] >= 0, 1, -1), (1 - np.abs(n[k, 0])) * np.where(n[k, 1] >= 0, 1, -1); return np.round((np.stack([x, y], 1) * .5 + .5) * 255).astype(np.int64)
class Bytes:
    def __init__(s): s.parts, s.n, s.dir = [], 0, {}
    def add(s, name, a, width, delta=True):
        """integers, (n, components); stored a component at a time, low bytes together, then high"""
        a = np.asarray(a, np.int64).reshape(len(a), -1); s.dir[name] = [s.n, len(a), a.shape[1], width, int(delta)]
        for c in range(a.shape[1]):
            v = a[:, c]; v = np.diff(v, prepend=0) if delta else v
            if delta and width > 1: v = (v << 1) ^ (v >> 63)
            for b in range(width): p = ((v >> (8 * b)) & 255).astype(np.uint8); s.parts.append(p); s.n += len(p)
    def save(s, path):
        d = np.concatenate(s.parts); W = 2048 * 3; h = -(-len(d) // W); d = np.pad(d, (0, h * W - len(d))).reshape(h, 2048, 3); Image.fromarray(d).save(path, optimize=True); return os.path.getsize(path)
def above(name, P):
    """the stair's rough roof comes up through the snow at the top: leave those triangles out"""
    if name != 'stairs': return np.zeros(len(P), bool)
    from layout import ground; return P[..., 2].max(1) > np.vectorize(ground)(P[..., 0].mean(1)) - .15
def even(name, Z):
    """the hall's glazing bars are long thin boxes lit only at their corners, which comes out in patches: give them one light"""
    if name != 'hall': return Z
    Z = dict(Z); p = Z['V_co']; r = np.hypot(p[:, 0], p[:, 1] - 46.0); z = p[:, 2]
    near = (p[:, 1] > 46.0) & (r > 33.6) & (z > 4.5) & (z < 19) & (Z['V_mid'] == mat('brass')) & (r < 36.5)
    for L in ('day', 'glow'): c = Z['V_L' + L]; c[near] = np.percentile(c[near], 35, axis=0)
    Z['V_mid'] = Z['V_mid'].copy(); Z['V_mid'][near] = mat('plaster'); Z['V_tint'] = Z['V_tint'].copy(); Z['V_tint'][near] = (.16, .13, .10)       # painted, not brass: metal mirrors the next window along
    print('  glazing bars', near.sum()); return Z
def mat(n): return next(i for i, m in enumerate(json.load(open(f'{HERE}/materials.json'))) if m['name'] == n)
def geometry(Z, room, out, cell):
    B, meshes = Bytes(), {}; keys = sorted({k.split('_')[0] for k in list(Z)}); lo = np.min([Z[k + '_co'].min(0) for k in keys], 0); q = 1 / 2048
    vs = {L: float(np.percentile(Z[f'V_L{L}'].max(1), 99.9)) + 1e-6 for L in room['layers'] if f'V_L{L}' in list(Z)}
    for k in keys:
        co = Z[k + '_co']; pos = np.round((co - lo) / q).astype(np.int64); cols = [pos, oct_(Z[k + '_nr']), np.round(Z[k + '_uv'] * 1024).astype(np.int64), Z[k + '_mid'][:, None].astype(np.int64), np.round(np.clip(Z[k + '_tint'], 0, 1) ** (1 / 2.2) * 255).astype(np.int64)]
        if k + '_uv1' in list(Z): cols.append(np.round(np.clip(Z[k + '_uv1'], 0, 1) * 65535).astype(np.int64))
        for L in room['layers']:
            if f'{k}_L{L}' in list(Z): cols.append(np.round(np.clip(np.log2(np.maximum(Z[f'{k}_L{L}'] / vs[L], 1e-9)) / STOPS + 1, 0, 1) * 255).astype(np.int64))
        A = np.concatenate(cols, 1); tri = Z[k + '_tri'].reshape(-1, 3); P = co[tri]; ok = (np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1) > 1e-9) & ~above(room['name'], P); tri, P = tri[ok], P[ok]
        c = np.floor(P.mean(1) / cell).astype(np.int64); c -= c.min(0); key = (c[:, 0] * 4096 + c[:, 1]) * 4096 + c[:, 2]; o = np.argsort(key, kind='stable'); tri, key = tri[o], key[o]
        h = A[tri.ravel()]; u, first, inv = np.unique(np.ascontiguousarray(h).view([('', h.dtype)] * h.shape[1]).ravel(), return_index=True, return_inverse=True); rank = np.argsort(np.argsort(first)); idx = rank[inv.ravel()]; V = h[np.sort(first)]
        edges = np.flatnonzero(np.diff(key, prepend=-1)); ch = []
        for i, a in enumerate(edges):
            b = edges[i + 1] if i + 1 < len(edges) else len(key); p = V[idx[a * 3:b * 3], :3] * q + lo; m0, m1 = p.min(0), p.max(0); w = lambda v: [round(float(v[0]), 3), round(float(v[2]), 3), round(float(-v[1]), 3)]; lo3, hi3 = w([m0[0], m1[1], m0[2]]), w([m1[0], m0[1], m1[2]]); ch.append([int(a * 3), int((b - a) * 3), lo3, hi3])
        n = 0
        def put(name, w, width, delta=True): nonlocal n; B.add(f'{k}.{name}', V[:, n:n + w], width, delta); n += w
        put('pos', 3, 3); put('nor', 2, 1); put('uv', 2, 3); put('mat', 1, 1); put('tint', 3, 1)
        if k + '_uv1' in list(Z): put('uv1', 2, 3)
        ls = [L for L in room['layers'] if f'{k}_L{L}' in list(Z)]
        for L in ls: put('lit_' + L, 3, 1)
        B.add(f'{k}.idx', idx[:, None], 3); meshes[k] = dict(chunks=ch, lit=ls, verts=len(V), tris=len(tri))
    size = B.save(f'{out}/geo.png'); print('  geometry', {k: (m['verts'], m['tris'], len(m['chunks'])) for k, m in meshes.items()}, f'{size / 1e6:.1f} MB'); return dict(meshes=meshes, buffers=B.dir, origin=[float(x) for x in lo], step=q, vscale=vs)
def main(name):
    src, out = f'{HERE}/work/{name}', f'{HERE}/../assets/{name}'; os.makedirs(out, exist_ok=True); [os.remove(f) for f in glob.glob(out + '/*')]; room = json.load(open(f'{src}/room.json')); Z = np.load(f'{src}/geo.npz'); Z = even(name, Z); dn = Oidn()
    room.update(geometry(Z, room, out, room['meta'].get('cell', 14))); room['maps'], room['panos'], room['stops'] = {}, [], STOPS
    for k in sorted(k for k in {k.split('_')[0] for k in list(Z)} if k not in 'EV' and k[0] != 'P'):
        for L in room['layers']:
            a = np.load(f'{src}/lm_{k}_{L}.npy').astype(np.float32); m = a[..., 3] > .5; c = np.nan_to_num(a[..., :3]).clip(0, 1e4); c = spread(c, m); c = spread(dn(c), m); room['maps'][f'{k}_{L}'] = encode(c, f'{out}/{k}_{L}.webp', 90); print('  map', k, L, room['maps'][f'{k}_{L}'], f"{os.path.getsize(f'{out}/{k}_{L}.webp') / 1e6:.1f} MB", flush=True)
    for i, p in enumerate(room['probes']):
        s = {}
        for L in room['layers']: s[L] = encode(np.load(f'{src}/pano_{i}_{L}.npy').astype(np.float32).clip(0, 1e3), f'{out}/p{i}_{L}.webp', 90, size=(512, 256))
        room['panos'].append(s)
    json.dump(room, open(f'{out}/room.json', 'w'), separators=(',', ':')); print(name, f"{sum(os.path.getsize(f) for f in glob.glob(out + '/*') if '.s.' not in f) / 1e6:.1f} MB")
if __name__ == '__main__': [main(n) for n in sys.argv[1:]]
