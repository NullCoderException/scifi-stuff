"""The Anselm Road: a hull with a valley in it, lit by its own small sun strung along the ribs.

    python tools/ship.py out_dir [--preview]

One unit is a hundred kilometres. Bow toward +x, y up. Writes ship-data.json and ship.json.
The light is baked per vertex: rgb is the sunline, bounced, and alpha is how open the spot is to the sky.
"""
import sys, os, json, math, time
import numpy as np
from numpy.linalg import norm
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets'; PREVIEW = '--preview' in sys.argv
from house import Group, box, sweep, lathe, grid, hexc, rot
from terrain import fbm, smooth
from pack import pack as pack_file
HULL, PARK, TOWER, RIB, SUN, WATER, ENGINE, FACE, DECK = range(9)
g = Group('ship'); rnd = np.random.RandomState(8); L = 15.0
half = lambda x: 6.6 * np.clip(1 - np.abs(np.where(x > 0, x / L, x / (L * .97))) ** np.where(x > 0, 2.0, 3.2), 0, 1) ** np.where(x > 0, .74, .50)
rim = lambda x: .62 + .55 * np.abs(x / L) ** 3 + .30 * smooth(-7, -14, x)
STEPS = 6; nx = 420; t = np.linspace(-1, 1, nx); xs = L * np.sign(t) * (1 - (1 - np.abs(t)) ** 1.35)

def strip(a, b, color, kind, flip): grid(g, np.stack([a, b]), color, kind, flip=flip)
def hull():
    # outside: rim, tumblehome, turn of the bilge, keel
    prof = [(1.0, 0), (1.018, .05), (1.018, .13), (1.0, .17), (.997, .30), (1.012, .33), (1.012, .42), (.985, .46), (.955, .58), (.90, .70), (.80, .81), (.64, .90), (.42, .965), (.18, .995), (.0, 1.0)]
    w, r = half(xs), rim(xs); deep = 1.55 * np.clip(1 - np.abs(xs / L) ** 2.4, 0, 1) ** .6 + .16 + r * .6
    for s in (-1, 1):
        P = np.array([np.stack([xs * (1 - .05 * d ** 2), r - deep * d, s * w * k], -1) for k, d in prof]); 
        for j in range(len(prof) - 1): strip(P[j], P[j + 1], 0x5b6270, HULL, s < 0)
        # rim walk
        strip(np.stack([xs, r, s * w * .985], -1), np.stack([xs, r, s * w], -1), 0x8a8f98, DECK, s < 0)
    # keel, fins, and things that hang from it
    sweep(g, np.stack([np.linspace(-13, 12.5, 40), -1.02 * np.clip(1 - np.abs(np.linspace(-13, 12.5, 40) / L) ** 2.4, 0, 1) ** .7 - .12, np.zeros(40)], -1), .13, 12, 0x3c424e, HULL)
    for i in range(60):
        x = rnd.uniform(-11, 11); z = rnd.uniform(-.55, .55) * float(half(np.array(x))); y = -.98 * (1 - abs(x / L) ** 2.4) ** .7 * (1 - (z / 6.6) ** 2 * 1.3); a, b, c = rnd.uniform(.08, .55), rnd.uniform(.05, .22), rnd.uniform(.06, .3); box(g, x - a, x + a, y - b, y + .25, z - c, z + c, 0x4a505c, HULL, .015)
    for i in range(7):                                # docking spars with their own ships
        x = -7.5 + i * 2.4
        for s in (-1, 1): w0 = float(half(np.array(x))); y = .28; ln = .55 + .35 * (i % 2); sweep(g, [[x, y, s * w0 * .98], [x, y - .02, s * (w0 + ln)]], [.055, .030], 8, 0x6b717d, RIB); lathe(g, [[0, -.42], [.045, -.36], [.075, -.12], [.075, .16], [.05, .34], [0, .40]], 12, 0x9a9fa8, HULL, (x + .02, y - .02, s * (w0 + ln)), rot(2, math.pi / 2))
    for z, y, k in ((0, -.18, 1.0), (-2.4, -.02, .72), (2.4, -.02, .72)):      # engines
        lathe(g, [[.40 * k, 0], [.55 * k, .10], [.60 * k, .5], [.56 * k, 1.3], [.40 * k, 2.2], [.10 * k, 2.9]], 40, 0x4d5462, HULL, (-15.2 + abs(z) * .45, y, z), rot(2, -math.pi / 2)); lathe(g, [[0, .55], [.26 * k, .42], [.40 * k, .02]], 40, 0x9fd0ff, ENGINE, (-15.2 + abs(z) * .45, y, z), rot(2, -math.pi / 2))
        for q in range(12): a = q / 12 * 6.2832; box(g, -.02, .75 * k, -.02, .02, -.02, .02, 0x3c424e, HULL, .004); V = g.V[-1]; V -= [0, 0, 0]; R = rot(0, a); g.V[-1] = (V + [0, .60 * k, 0]) @ R.T + [-15.2 + abs(z) * .45, y, z]; g.N[-1] = g.N[-1] @ R.T

def bowl():
    """Terraces down each side to the valley floor."""
    w, r = half(xs), rim(xs); floor = -.42 + .25 * np.abs(xs / L) ** 3; global edge; edge = []
    for s in (-1, 1):
        for k in range(STEPS):
            f0, f1 = 1 - k / STEPS, 1 - (k + 1) / STEPS; y0, y1 = floor + (r - floor) * f0, floor + (r - floor) * f1
            wob = lambda q: .012 * np.sin(xs * 1.7 + q * 2 + s) + .010 * np.sin(xs * 4.1 + q)
            a = w * (.985 - .068 * k) if k == 0 else w * (.985 - .068 * k + wob(k)); b = w * (.985 - .068 * (k + 1) + wob(k + 1)); i = a - .012 * (w > .1)
            strip(np.stack([xs, y0, s * a], -1), np.stack([xs, y1, s * i], -1), 0xb9a688, FACE, s > 0)
            n = 4; T = np.array([np.stack([xs, y1 + (.02 * np.sin(xs * 9 + q) if 0 < q < n - 1 else 0), s * (i + (b - i) * q / (n - 1))], -1) for q in range(n)]); grid(g, T, 0x4a6a34, PARK, flip=s > 0); edge.append((s, k, y1, i, b))
    zz = np.linspace(-1, 1, 72); wi = w * (.985 - .068 * STEPS); X = np.repeat(xs[None], 72, 0); Z = zz[:, None] * wi[None]; bank = np.abs(zz)[:, None]
    mean = .55 * np.sin(X * .42 + .6) + .25 * np.sin(X * 1.1); lake = np.exp(-(((X - 2.2) / 3.0) ** 2)) * .85 + np.exp(-(((X + 3.6) / 1.4) ** 2)) * .35 + .10; dz = np.abs(Z - mean * np.minimum(1.3, wi / 2.2)); water = smooth(1.0, .82, dz / np.maximum(lake, .01))
    hills = .26 * np.clip(fbm(X * .55 + 3, Z * .55, 5) + .25, 0, 1) * smooth(.0, .5, dz - lake) + .05 * fbm(X * 2.2, Z * 2.2, 4)
    q = np.hypot((X - 8.9) / 2.3, Z / 1.35); peak = np.clip(1 - q, 0, 1) ** 1.25 * 2.1 * (.72 + .55 * np.clip(1 - np.abs(fbm(X * 1.1 + 7, Z * 1.1 + 2, 6)) * 2.6, 0, 1)); 
    Y = floor[None] + (hills + peak * (1 - water)) * smooth(1, .86, bank) - .05 * water; land = np.stack([X, Y, Z], -1); snow = smooth(.75, 1.15, Y - floor[None] + .2 * fbm(X * 3, Z * 3, 3))[..., None]; c = hexc(0x4a6a34) * (1 - snow) + np.array([.80, .84, .9]) * snow; grid(g, land, c, PARK, flip=False)
    strip_y = floor - .022; strip(np.stack([xs, strip_y, -wi * .97], -1), np.stack([xs, strip_y, wi * .97], -1), 0x16324a, WATER, False)

def houses():
    # small towns along every terrace
    N = 6500; E, Q = rnd.randint(len(edge), size=N), rnd.uniform(-13.2, 13.2, N); kk = np.array([e[1] for e in edge])[E]; ss = np.array([e[0] for e in edge])[E]; D = fbm((Q * .8 + kk * 5)[None], (ss * 3. + kk)[None], 3)[0]
    for m in range(N):
        s, k, y, a, b = edge[E[m]]; x, d = Q[m], D[m]
        if rnd.rand() > .25 + d * 1.8: continue
        i = int(np.interp(x, xs, np.arange(nx))); u = rnd.uniform(.08, .8); z = s * (a[i] + (b[i] - a[i]) * u); e = rnd.uniform(.010, .030); h = rnd.uniform(.012, .05) * (1 + 2.5 * (rnd.rand() < .06)); cube(x, y[i], z, e * rnd.uniform(.7, 1.6), h, e, [0xd8c8aa, 0xb8a890, 0xc8b8a8, 0x9a8a7a][rnd.randint(4)])
    # the city at the stern
    for _ in range(1500):
        x = -9.3 + rnd.randn() * 1.7; z = rnd.randn() * 1.9
        if abs(z) > .52 * half(np.array(x)) or x < -13.4: continue
        c = math.exp(-((x + 9.7) / 1.5) ** 2 - (z / 1.0) ** 2); h = .06 + rnd.rand() ** 2.2 * 2.7 * c + .22 * c; e = rnd.uniform(.035, .085); y = -.45; col = [0xc8ccd4, 0xb0a898, 0xd8d0c0, 0x98a0ac][rnd.randint(4)]; q = rnd.rand()
        if h < .5 or q < .4: cube(x, y, z, e, h, e * rnd.uniform(.7, 1.4), col)
        elif q < .75: cube(x, y, z, e, h * .55, e, col); cube(x, y + h * .55, z, e * .72, h * .28, e * .72, col); cube(x, y + h * .83, z, e * .42, h * .25, e * .42, col); 
        else: n = 9; v = np.linspace(0, 1, n); sweep(g, np.stack([np.full(n, x), y + h * 1.15 * v, np.full(n, z)], -1), e * (1.05 - .95 * v ** 1.7) * (1 + .10 * np.sin(v * 9)), 10, col, TOWER)
    for x, z, h in ((-9.9, .1, 3.3), (-9.2, -.55, 2.6), (-10.5, -.4, 2.35), (-9.5, .75, 2.2)): n = 24; v = np.linspace(0, 1, n); sweep(g, np.stack([x + .10 * v ** 2, -.45 + h * v, np.full(n, z)], -1), .15 * (1 - v) ** .6 * (1 + .5 * np.exp(-((v - .62) / .05) ** 2)) + .006, 16, 0xd8dce4, TOWER)
def cube(x, y, z, a, h, c, color):
    V, N, T = [], [], []
    for f, sg in ((0, -1), (0, 1), (2, -1), (2, 1), (1, 1)):
        n = np.zeros(3); n[f] = sg; u, v = [(1, 2), (0, 2), (0, 1)][f]; o = len(V)
        for p, q in ((-1, -1), (1, -1), (1, 1), (-1, 1)): P = np.zeros(3); P[f] = sg; P[u] = p; P[v] = q; V.append([x + P[0] * a, y + (P[1] * .5 + .5) * h - .01, z + P[2] * c]); N.append(n)
        w = np.cross(np.array(V[o + 1]) - V[o], np.array(V[o + 2]) - V[o]) @ n; T += [[o, o + 1, o + 2], [o, o + 2, o + 3]] if w > 0 else [[o, o + 2, o + 1], [o, o + 3, o + 2]]
    g.add(V, N, np.zeros((len(V), 3)), T, hexc(color) * rnd.uniform(.7, 1.15), TOWER)

def ribs():
    X = np.linspace(-12.6, 12.6, 15); top = lambda x: rim(x) + .40 * half(x) + .18
    for x in X:
        w0, y0, y1 = float(half(np.array(x))), float(rim(np.array(x))), float(top(np.array(x))); a = np.linspace(0, math.pi, 40); P = np.stack([np.full(40, x) + .35 * np.sin(a), y0 - .05 + (y1 - y0) * np.sin(a) ** .85, w0 * .995 * np.cos(a)], -1); sweep(g, P, .045 + .05 * np.abs(np.cos(a)) ** 3, 10, 0xaab2be, RIB); lathe(g, [[0, -.13], [.11, -.07], [.13, 0], [.11, .07], [0, .13]], 16, 0xb8bec8, RIB, (x + .35, y1 - .02, 0))
    n = 80; x = np.linspace(-12.3, 13.0, n); sweep(g, np.stack([x, top(x - .35) - .10, np.zeros(n)], -1), .040, 10, 0xffe2b0, SUN)
    for s in (-1, 1):
        for f in (.55, 1.0): a = f * 1.05; sweep(g, np.stack([X.repeat(4)[:57] * 0 + np.linspace(X[0], X[-1], 57) + .35 * math.sin(a), rim(np.linspace(X[0], X[-1], 57)) - .05 + (top(np.linspace(X[0], X[-1], 57)) - rim(np.linspace(X[0], X[-1], 57))) * math.sin(a) ** .85, s * half(np.linspace(X[0], X[-1], 57)) * math.cos(a)], -1), .014, 6, 0x9aa2ae, RIB)

def bake():
    import bpy
    bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; sc.render.engine = 'CYCLES'; cy = sc.cycles; cy.max_bounces = 5; cy.diffuse_bounces = 4; sc.render.bake.margin = 4
    me = bpy.data.meshes.new('s'); me.from_pydata(np.stack([g.V[:, 0], -g.V[:, 2], g.V[:, 1]], 1).tolist(), [], g.F.tolist()); me.polygons.foreach_set('use_smooth', np.ones(len(g.F), bool)); me.update(); me.normals_split_custom_set_from_vertices(np.stack([g.N[:, 0], -g.N[:, 2], g.N[:, 1]], 1).tolist())
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[g.C * np.where(g.K == SUN, 0, 1)[:, None], np.ones(len(g.C))].ravel().astype(np.float32)); em = me.attributes.new('Em', 'FLOAT', 'POINT'); em.data.foreach_set('value', (g.K == SUN).astype(np.float32))
    ob = bpy.data.objects.new('s', me); sc.collection.objects.link(ob); ob.select_set(True); bpy.context.view_layer.objects.active = ob
    bk = me.color_attributes.new('Bake', 'FLOAT_COLOR', 'POINT'); me.color_attributes.active_color = bk; sc.render.bake.target = 'VERTEX_COLORS'; mt = bpy.data.materials.new('m'); mt.use_nodes = True; nt = mt.node_tree; nt.nodes.clear(); new, lk = nt.nodes.new, nt.links.new
    o, d, a, e, ae, mul, add = [new('ShaderNode' + q) for q in ('OutputMaterial', 'BsdfDiffuse', 'VertexColor', 'Emission', 'Attribute', 'Math', 'AddShader')]; a.layer_name = 'Col'; ae.attribute_name = 'Em'; mul.operation = 'MULTIPLY'; mul.inputs[1].default_value = 60; e.inputs[0].default_value = (1, .86, .62, 1); lk(a.outputs[0], d.inputs[0]); lk(ae.outputs['Fac'], mul.inputs[0]); lk(mul.outputs[0], e.inputs[1]); lk(d.outputs[0], add.inputs[0]); lk(e.outputs[0], add.inputs[1]); lk(add.outputs[0], o.inputs[0]); me.materials.append(mt)
    w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = w.node_tree.nodes['Background']; bg.inputs[0].default_value = (1, 1, 1, 1); out = {}
    for pas in ('light', 'sky'):
        t0 = time.time(); mul.inputs[1].default_value = 60 if pas == 'light' else 0; bg.inputs[1].default_value = 0 if pas == 'light' else 1; cy.samples = 24 if PREVIEW else 72; bpy.ops.object.bake(type='DIFFUSE', pass_filter={'DIRECT', 'INDIRECT'}, target='VERTEX_COLORS')
        b = np.empty(len(g.V) * 4, np.float32); me.color_attributes['Bake'].data.foreach_get('color', b); out[pas] = b.reshape(-1, 4)[:, :3].copy(); print(pas, round(time.time() - t0), 's', np.percentile(out[pas], [5, 50, 90, 99, 99.9]).round(3), flush=True)
    g.lit = np.c_[np.sqrt(np.clip(out['light'] / 2.5, 0, 1)), np.sqrt(np.clip(out['sky'].mean(1) / 1.2, 0, 1))]
def pack():
    v = slice(None); n = len(g.V); lo, hi = g.V.min(0), g.V.max(0); pos = np.zeros((n, 4), np.uint16); pos[:, :3] = np.round((g.V[v] - lo) / (hi - lo) * 65535); pos[:, 3] = g.K[v]
    nor = np.zeros((n, 4), np.int8); nor[:, :3] = np.round(g.N[v] * 127); col = np.zeros((n, 4), np.uint8); col[:, :3] = np.round(np.clip(g.C[v], 0, 1) ** .5 * 255); e = {'lo': lo.tolist(), 'hi': hi.tolist(), 'verts': n, 'tris': len(g.F)}; blob, off = [], 0
    for name, a in (('pos', pos), ('nor', nor), ('col', col), ('lit', np.round(g.lit * 255).astype(np.uint8)), ('idx', g.F.astype(np.uint32))): b = a.tobytes(); e[name] = off; off += len(b); blob.append(b)
    pack_file(f'{OUT}/ship-data.json', b''.join(blob)); open(f'{OUT}/ship.json', 'w').write(json.dumps(e)); print(n, 'verts', len(g.F), 'tris', os.path.getsize(f'{OUT}/ship-data.json') // 1024, 'KB')
if __name__ == '__main__':
    t0 = time.time()
    for f in (hull, bowl, houses, ribs, g.done, bake, pack): f(); print(f.__name__, round(time.time() - t0), 's', flush=True)
