"""Small modelling kit on top of bpy: everything is metres, z up."""
import bpy, math
import numpy as np
from mathutils import Matrix, Vector, Euler

COL = lambda h: tuple((((h >> s) & 255) / 255) ** 2.2 for s in (16, 8, 0)) + (1,)
MATS = {}

def reset():
    bpy.ops.wm.read_factory_settings(use_empty=True); MATS.clear()

def _nodes(name):
    m = bpy.data.materials.new(name); m.use_nodes = True; t = m.node_tree; return m, t, t.nodes['Principled BSDF']

def mat(name, color, rough=.6, metal=0, spec=.5, bump=0, scale=40, vary=.12, sheen=0, transl=0, emit=0, stretch=(1, 1, 1), color2=None, detail=6, dirt=0):
    """Principled, with noise in the colour and the surface so that nothing is flat."""
    if name in MATS: return MATS[name]
    m, t, b = _nodes(name); N, L = t.nodes, t.links
    b.inputs['Roughness'].default_value = rough; b.inputs['Metallic'].default_value = metal; b.inputs['Specular IOR Level'].default_value = spec
    co = N.new('ShaderNodeTexCoord'); mp = N.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = stretch; L.new(co.outputs['Object'], mp.inputs[0])
    n = N.new('ShaderNodeTexNoise'); n.inputs['Scale'].default_value = scale; n.inputs['Detail'].default_value = detail; n.inputs['Roughness'].default_value = .62; L.new(mp.outputs[0], n.inputs['Vector'])
    big = N.new('ShaderNodeTexNoise'); big.inputs['Scale'].default_value = scale * .07 + .8; big.inputs['Detail'].default_value = 4; L.new(co.outputs['Object'], big.inputs['Vector'])
    c = COL(color); d = COL(color2) if color2 is not None else tuple(x * (1 - vary * 2.4) for x in c[:3]) + (1,)
    r = N.new('ShaderNodeValToRGB'); r.color_ramp.elements[0].position = .34; r.color_ramp.elements[1].position = .66; r.color_ramp.elements[0].color = d; r.color_ramp.elements[1].color = c; L.new(n.outputs[0], r.inputs[0])
    out = r.outputs[0]
    mx = N.new('ShaderNodeMix'); mx.data_type = 'RGBA'; mx.blend_type = 'MULTIPLY'; mx.inputs[0].default_value = .5 + dirt * .5; rr = N.new('ShaderNodeValToRGB'); rr.color_ramp.elements[0].position = .3; rr.color_ramp.elements[1].position = .62
    k = .80 - .5 * dirt; rr.color_ramp.elements[0].color = (k, k * .97, k * .92, 1); rr.color_ramp.elements[1].color = (1, 1, 1, 1); L.new(big.outputs[0], rr.inputs[0]); L.new(out, mx.inputs[6]); L.new(rr.outputs[0], mx.inputs[7]); L.new(mx.outputs[2], b.inputs['Base Color'])
    if bump:
        bn = N.new('ShaderNodeBump'); bn.inputs['Strength'].default_value = min(1, bump); bn.inputs['Distance'].default_value = .004; L.new(n.outputs[0], bn.inputs['Height']); L.new(bn.outputs[0], b.inputs['Normal'])
    if rough < .9 and not metal:
        ma = N.new('ShaderNodeMapRange'); ma.inputs[3].default_value = max(.05, rough - .12); ma.inputs[4].default_value = min(1, rough + .14); L.new(big.outputs[0], ma.inputs[0]); L.new(ma.outputs[0], b.inputs['Roughness'])
    if sheen: b.inputs['Sheen Weight'].default_value = sheen
    if emit: b.inputs['Emission Color'].default_value = c; b.inputs['Emission Strength'].default_value = emit
    if transl:
        tr = N.new('ShaderNodeBsdfTranslucent'); L.new(mx.outputs[2], tr.inputs[0]); ms = N.new('ShaderNodeMixShader'); ms.inputs[0].default_value = transl; L.new(b.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], N['Material Output'].inputs[0])
    m['look'] = [*c[:3], rough, metal, emit]; MATS[name] = m; return m

def wood(name, a, b, rough=.45, scale=9, along=0):
    """Long grain down one axis."""
    s = [1, 1, 1]; s = [14, 14, 14]; s[along] = 1
    return mat(name, a, rough, bump=.25, scale=scale * .55, stretch=tuple(s), color2=b, detail=9)

def image_mat(name, path, rough=.75, transl=0, bump=0):
    if name in MATS: return MATS[name]
    m, t, b = _nodes(name); i = t.nodes.new('ShaderNodeTexImage'); i.image = bpy.data.images.load(path); t.links.new(i.outputs[0], b.inputs['Base Color']); b.inputs['Roughness'].default_value = rough
    if transl:
        N, L = t.nodes, t.links; tr = N.new('ShaderNodeBsdfTranslucent'); L.new(i.outputs[0], tr.inputs[0]); ms = N.new('ShaderNodeMixShader'); ms.inputs[0].default_value = transl; L.new(b.outputs[0], ms.inputs[1]); L.new(tr.outputs[0], ms.inputs[2]); L.new(ms.outputs[0], N['Material Output'].inputs[0])
    MATS[name] = m; return m

def glass(name='glass', color=0xffffff, rough=.02):
    if name in MATS: return MATS[name]
    m, t, b = _nodes(name); b.inputs['Base Color'].default_value = COL(color); b.inputs['Roughness'].default_value = rough; b.inputs['Transmission Weight'].default_value = 1; b.inputs['IOR'].default_value = 1.45; MATS[name] = m; return m

def link(name, me, m, smooth=False):
    o = bpy.data.objects.new(name, me); bpy.context.scene.collection.objects.link(o)
    if m: me.materials.append(m)
    if smooth: me.shade_smooth()
    return o

def mesh(name, V, F, m, smooth=False, uv=None):
    me = bpy.data.meshes.new(name); me.from_pydata([tuple(map(float, v)) for v in V], [], [tuple(map(int, f)) for f in F]); me.update()
    if uv is not None:
        l = me.uv_layers.new(); idx = np.empty(len(me.loops), int); me.loops.foreach_get('vertex_index', idx); l.data.foreach_set('uv', np.asarray(uv, float)[idx].ravel())
    return link(name, me, m, smooth)

def bevel(o, w, seg=2):
    if w: b = o.modifiers.new('b', 'BEVEL'); b.width = w; b.segments = seg; b.limit_method = 'ANGLE'; b.harden_normals = False
    return o

def box(c, s, m, bev=.004, rot=(0, 0, 0), name='box'):
    x, y, z = np.array(s) / 2; V = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x, -y, z), (x, -y, z), (x, y, z), (-x, y, z)]
    o = mesh(name, V, [(3, 2, 1, 0), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)], m); o.location = c; o.rotation_euler = rot; return bevel(o, bev)

def lathe(prof, c, m, n=48, rot=(0, 0, 0), smooth=True, scale=1):
    P = np.array(prof, float) * scale; a = np.linspace(0, 2 * np.pi, n, endpoint=False); V = np.stack([np.outer(P[:, 0], np.cos(a)), np.outer(P[:, 0], np.sin(a)), np.repeat(P[:, 1:2], n, 1)], -1).reshape(-1, 3)
    F = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(len(P) - 1) for j in range(n)]
    o = mesh('lathe', V, F, m, smooth); o.location = c; o.rotation_euler = rot
    if smooth: e = o.modifiers.new('e', 'EDGE_SPLIT'); e.split_angle = math.radians(38)
    return o

def cyl(c, r, h, m, rot=(0, 0, 0), n=32, bev=.0015): return lathe([(0, 0), (r - bev, 0), (r, bev), (r, h - bev), (r - bev, h), (0, h)], c, m, n, rot)

def tube(P, r, m, n=10, closed=False):
    P = np.array(P, float); k = len(P); r = np.broadcast_to(r, k); T = np.roll(P, -1, 0) - np.roll(P, 1, 0) if closed else np.gradient(P, axis=0); T /= np.linalg.norm(T, axis=1)[:, None] + 1e-12
    u = np.cross(T[0], [0, 0, 1.]); u = np.cross(T[0], [1., 0, 0]) if np.linalg.norm(u) < 1e-3 else u; V = []; a = np.linspace(0, 2 * np.pi, n, endpoint=False)
    for i in range(k): u = u - T[i] * u.dot(T[i]); u /= np.linalg.norm(u); w = np.cross(T[i], u); V += [P[i] + r[i] * (math.cos(q) * u + math.sin(q) * w) for q in a]
    F = [(i * n + j, i * n + (j + 1) % n, ((i + 1) % k) * n + (j + 1) % n, ((i + 1) % k) * n + j) for i in range(k if closed else k - 1) for j in range(n)]
    if not closed: F += [tuple(range(n))[::-1], tuple((k - 1) * n + j for j in range(n))]
    return mesh('tube', V, F, m, True)

def surf(f, nu, nv, m, smooth=True, solid=0, uv=False):
    """f(u, v) on arrays in 0..1 gives x, y, z."""
    u, v = np.meshgrid(np.linspace(0, 1, nu), np.linspace(0, 1, nv)); V = np.stack([np.broadcast_to(q, u.shape) for q in f(u, v)], -1).reshape(-1, 3)
    F = [(j * nu + i, j * nu + i + 1, (j + 1) * nu + i + 1, (j + 1) * nu + i) for j in range(nv - 1) for i in range(nu - 1)]
    o = mesh('surf', V, F, m, smooth, np.stack([u, v], -1).reshape(-1, 2) if uv else None)
    if solid: s = o.modifiers.new('s', 'SOLIDIFY'); s.thickness = solid; s.offset = 0
    return o

def sheet(c, w, h, m, rot=(0, 0, 0), curl=.004, seed=0, solid=0):
    """A piece of paper lying about, not quite flat. uv covers it once."""
    r = np.random.RandomState(seed); a, b, p = r.uniform(-1, 1, 3)
    o = surf(lambda u, v: ((u - .5) * w, (v - .5) * h, curl * (a * (u - .5) ** 2 * 8 + b * (v - .5) ** 2 * 8 + .5 * np.sin(u * 4 + p * 3) * v + 1.2)), 14, 14, m, True, solid, True); o.location = c; o.rotation_euler = rot; return o

_r = np.random.RandomState(1); _G = _r.rand(256, 256)
def vnoise(x, y):
    xi, yi = np.floor(x).astype(int), np.floor(y).astype(int); fx, fy = x - xi, y - yi; fx, fy = fx * fx * (3 - 2 * fx), fy * fy * (3 - 2 * fy); g = lambda a, b: _G[a % 256, b % 256]
    return (g(xi, yi) * (1 - fx) + g(xi + 1, yi) * fx) * (1 - fy) + (g(xi, yi + 1) * (1 - fx) + g(xi + 1, yi + 1) * fx) * fy
def fbm(x, y, o=5): return sum((vnoise(x * 2 ** i + 17 * i, y * 2 ** i + 5 * i) - .5) * .5 ** i for i in range(o))

def bake_mesh(names, bounds_only=False, rays=48, reach=2.5, ground=None):
    """Everything in the scene as one list of triangles for each group, with how open each corner is to the sky.

    names maps a group to its objects. Returns {group: (pos, normal, colour, look, open)} per corner."""
    from mathutils.bvhtree import BVHTree
    dg = bpy.context.evaluated_depsgraph_get(); G = {}; allV, allF, off = [], [], 0
    for g, objs in names.items():
        P, N, C, K = [], [], [], []
        for o in objs:
            e = o.evaluated_get(dg); me = e.to_mesh(); me.calc_loop_triangles(); n = len(me.loop_triangles); 
            if not n: continue
            vi = np.empty(n * 3, 'i'); me.loop_triangles.foreach_get('vertices', vi); li = np.empty(n * 3, 'i'); me.loop_triangles.foreach_get('loops', li); mi = np.empty(n, 'i'); me.loop_triangles.foreach_get('material_index', mi)
            co = np.empty(len(me.vertices) * 3, 'f'); me.vertices.foreach_get('co', co); nn = np.empty(len(me.loops) * 3, 'f'); me.corner_normals.foreach_get('vector', nn)
            M = np.array(e.matrix_world); co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]; R = np.linalg.inv(M[:3, :3]); nn = nn.reshape(-1, 3) @ R; nn /= np.linalg.norm(nn, axis=1)[:, None] + 1e-9
            looks = np.array([list(m['look']) if m and 'look' in m else [.5, .5, .5, .6, 0, 0] for m in me.materials] or [[.5, .5, .5, .6, 0, 0]]); L = np.repeat(looks[np.clip(mi, 0, len(looks) - 1)], 3, 0)
            P.append(co[vi]); N.append(nn[li]); C.append(L[:, :3]); K.append(L[:, 3:]); allV.append(co); T = vi.reshape(-1, 3) + off; allF.append(T); off += len(co); e.to_mesh_clear()
        G[g] = [np.concatenate(q) for q in (P, N, C, K)]
    bv = BVHTree.FromPolygons(np.concatenate(allV).tolist(), np.concatenate(allF).tolist(), all_triangles=True); r = np.random.RandomState(0); D = r.normal(size=(rays, 3)); D /= np.linalg.norm(D, axis=1)[:, None]
    for g, q in G.items():
        key = np.concatenate([np.round(q[0], 3), np.round(q[1], 1)], 1); U, inv = np.unique(key, axis=0, return_inverse=True); inv = inv.ravel(); ao = np.empty(len(U), 'f')
        for i, k in enumerate(U):
            p, n = k[:3], k[3:]; d = D + n * 1.02; d /= np.linalg.norm(d, axis=1)[:, None] + 1e-9; up = 0; o = p + n * .004
            for v in d:
                if v[2] < -.35: up += .35; continue
                up += bv.ray_cast(o, v, reach)[0] is None
            ao[i] = up / rays
        q.append(ao[inv])
    return G

def write_mesh(G, path):
    """Welded, quantised, and packed as JSON."""
    import json, sys, os; sys.path.insert(0, os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', '..', 'tools')); from pack import pack
    blob, meta = b'', {}
    def add(a):
        nonlocal blob; a = np.ascontiguousarray(a); at = len(blob); blob += a.tobytes(); blob += b'\0' * (-len(blob) % 4); return at
    for g, (P, N, C, K, O) in G.items():
        P = np.stack([P[:, 0], P[:, 2], -P[:, 1]], 1); N = np.stack([N[:, 0], N[:, 2], -N[:, 1]], 1); lo, hi = P.min(0), P.max(0) + 1e-6
        p = (np.clip((P - lo) / (hi - lo), 0, 1) * 65535).astype('<u2'); n = np.clip(N * 127, -127, 127).astype('i1'); c = (np.clip(C, 0, 1) ** .5 * 255).astype('u1'); k = (np.clip(K / [1, 1, 8], 0, 1) * 255).astype('u1'); o = (np.clip(O, 0, 1) * 255).astype('u1')[:, None]
        rec = np.zeros(len(p), dtype=[('p', '<u2', 4), ('n', 'i1', 4), ('c', 'u1', 4), ('k', 'u1', 4)]); rec['p'][:, :3] = p; rec['n'][:, :3] = n; rec['c'][:, :3] = c; rec['c'][:, 3:] = o; rec['k'][:, :3] = k
        u, inv = np.unique(rec, return_inverse=True); meta[g] = {'verts': len(u), 'tris': len(p) // 3, 'lo': lo.tolist(), 'hi': hi.tolist(), 'pos': add(u['p']), 'nor': add(u['n']), 'col': add(u['c']), 'look': add(u['k']), 'idx': add(inv.ravel().astype('<u4'))}
    pack(path + '-data.json', blob); json.dump(meta, open(path + '.json', 'w')); print(path, {g: (m['verts'], m['tris']) for g, m in meta.items()}, os.path.getsize(path + '-data.json') // 1024, 'KB')
