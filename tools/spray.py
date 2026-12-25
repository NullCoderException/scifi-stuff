"""One branch of spruce with snow on it, twice, photographed from above.

    python tools/spray.py out_dir

r is tone, g is snow, b is where there is anything at all. src/trees.js hangs a few thousand of these.
"""
import sys, os, math
import numpy as np, bpy
from PIL import Image
from scipy.ndimage import distance_transform_edt, gaussian_filter
OUT = sys.argv[1] if len(sys.argv) > 1 else 'assets'; rnd = np.random.RandomState(12)
V, F, C = [], [], []

def needle(p, d, L, w, tone):
    s = np.cross(d, [0, 0, 1.]); s /= np.linalg.norm(s) + 1e-9; u = np.cross(s, d); b = len(V)
    V.extend([p - s * w, p + s * w, p + u * w * 1.2, p + d * L]); F.extend([(b, b + 3, b + 2), (b + 1, b + 2, b + 3), (b, b + 1, b + 3)]); C.extend([(tone * .7, 0, 0)] * 3 + [(tone * 1.15, 0, 0)])
def twig(a, b, r, tone=.32):
    d = b - a; d = d / np.linalg.norm(d); s = np.cross(d, [0, 0, 1.]); s /= np.linalg.norm(s); u = np.cross(s, d); o = len(V)
    for e, k in ((a, 1), (b, .6)):
        for i in range(6): t = i / 6 * 6.283; V.append(e + (s * math.cos(t) + u * math.sin(t)) * r * k); C.append((tone, 0, 0))
    F.extend([(o + i, o + (i + 1) % 6, o + 6 + (i + 1) % 6, o + 6 + i) for i in range(6)])
def lump(p, r):
    o = len(V); n, m = 9, 6; sq = np.array([1 + .35 * rnd.rand(), 1 + .2 * rnd.rand(), .55]); a = rnd.rand() * 3.14; ph = rnd.rand(3) * 6
    for j in range(m + 1):
        for i in range(n):
            t, f = i / n * 6.283, j / m * 3.1416; q = np.array([math.sin(f) * math.cos(t), math.sin(f) * math.sin(t), math.cos(f)]); q = q * (1 + .16 * math.sin(q @ [5, 3, 4] + ph[0])) * sq; V.append(p + r * np.array([q[0] * math.cos(a) - q[1] * math.sin(a), q[0] * math.sin(a) + q[1] * math.cos(a), q[2]])); C.append((.95, 1, 0))
    F.extend([(o + j * n + i, o + (j + 1) * n + i, o + (j + 1) * n + (i + 1) % n, o + j * n + (i + 1) % n) for j in range(m) for i in range(n)])
def along(a, b, L, snow, dens=.0036):
    d = (b - a) / np.linalg.norm(b - a); s = np.array([-d[1], d[0], 0]); n = int(np.linalg.norm(b - a) / dens)
    for i in range(n):
        p = a + (b - a) * (i + rnd.rand()) / n; end = 1 - .35 * (i / n) ** 3
        for k in (-1, 1, 0): v = d * (.8 + .3 * rnd.rand()) + s * k * (.75 + .35 * rnd.rand()) + np.array([0, 0, .15 + (.8 if k == 0 else .25) * rnd.rand()]) + s * (.5 * rnd.randn() if k == 0 else 0); needle(p, v / np.linalg.norm(v), L * end * (.8 + .4 * rnd.rand()), .0011, .45 + .5 * rnd.rand())
    if snow > 0:
        run = 0
        for i in range(int(np.linalg.norm(b - a) / .0065)):
            if run <= 0 and rnd.rand() < snow * .085: run = rnd.randint(2, 11)
            if run > 0: run -= 1; p = a + (b - a) * min(1, i * .0065 / np.linalg.norm(b - a)); lump(p + np.array([rnd.randn() * .003, rnd.randn() * .003, .013]), (.0050 + .0058 * rnd.rand()) * (.8 + .4 * snow))
def spray(oy, snow):
    pt = lambda t: np.array([.02 + .93 * t, oy + .018 * math.sin(t * 3 + oy * 9), .02 * math.sin(t * 2)]); N = 26
    for i in range(N): twig(pt(i / N), pt((i + 1) / N), .0065 * (1 - .75 * i / N)); along(pt(i / N), pt((i + 1) / N), .026, snow)
    for i in range(1, N):
        for s in (-1, 1):
            t = (i + .5 * (s > 0)) / N; L = .235 * min(1, (t + .06) * 3.2) * (1 - t) ** .62 * (.82 + .3 * rnd.rand()) + .02; ang = s * (.98 - .30 * t + .12 * rnd.randn()); a = pt(t); d = np.array([math.cos(ang), math.sin(ang), .04 * rnd.randn()]); mid = a + d * L * .55; ang2 = ang * .82; b = mid + np.array([math.cos(ang2), math.sin(ang2), -.05]) * L * .45
            twig(a, mid, .0028); twig(mid, b, .002); along(a, mid, .023, snow * .8); along(mid, b, .021, snow * .7)
            if L > .09:
                for k in (.35, .62):
                    for q in (-1, 1): c = a + (b - a) * k; e = ang2 + q * .7; l = L * .30 * (1 - k * .4); f = c + np.array([math.cos(e), math.sin(e), 0]) * l; twig(c, f, .0015); along(c, f, .018, snow * .5, .0045)

spray(.25, .55); spray(-.25, 1.1)
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene; me = bpy.data.meshes.new('s'); me.from_pydata(np.array(V).tolist(), [], F); ob = bpy.data.objects.new('s', me); sc.collection.objects.link(ob); print(len(V), len(F), flush=True)
ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT'); ca.data.foreach_set('color', np.c_[np.array(C), np.ones(len(C))].ravel().astype(np.float32))
m = bpy.data.materials.new('m'); m.use_nodes = True; nt = m.node_tree; nt.nodes.clear(); L = nt.links.new; new = nt.nodes.new
a = new('ShaderNodeVertexColor'); a.layer_name = 'Col'; ao = new('ShaderNodeAmbientOcclusion'); ao.inputs['Distance'].default_value = .05; ao.samples = 8; sep = new('ShaderNodeSeparateColor'); mul = new('ShaderNodeMath'); mul.operation = 'MULTIPLY'; com = new('ShaderNodeCombineColor'); em = new('ShaderNodeEmission'); o = new('ShaderNodeOutputMaterial')
L(a.outputs[0], sep.inputs[0]); L(sep.outputs[0], mul.inputs[0]); L(ao.outputs['AO'], mul.inputs[1]); L(mul.outputs[0], com.inputs[0]); L(sep.outputs[1], com.inputs[1]); L(com.outputs[0], em.inputs[0]); L(em.outputs[0], o.inputs[0]); me.materials.append(m)
c = bpy.data.cameras.new('c'); c.type = 'ORTHO'; c.ortho_scale = 1; co = bpy.data.objects.new('c', c); co.location = (.5, 0, 2); sc.collection.objects.link(co); sc.camera = co
sc.render.engine = 'CYCLES'; sc.cycles.samples = 24; sc.cycles.use_denoising = False; sc.render.resolution_x = sc.render.resolution_y = 1024; sc.render.film_transparent = True; sc.view_settings.view_transform = 'Raw'; sc.display_settings.display_device = 'sRGB'; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = '/tmp/spray.png'; bpy.ops.render.render(write_still=True)
im = np.asarray(Image.open('/tmp/spray.png')).astype(np.float32); al = im[..., 3]; ix = distance_transform_edt(al < 128, return_distances=False, return_indices=True); rgb = im[ix[0], ix[1], :3]; far = al < 40; rgb = np.where(far[..., None], np.stack([gaussian_filter(rgb[..., c], 9) for c in range(3)], -1), rgb); rgb[..., 2] = al
print('tone', np.percentile(rgb[al > 128][:, 0], [5, 50, 95]), 'snow', (rgb[al > 128][:, 1] > 128).mean(), 'cover', (al > 128).mean()); Image.fromarray(rgb.astype(np.uint8)).save(os.path.join(OUT, 'spray.webp'), quality=90, method=5); print(os.path.getsize(os.path.join(OUT, 'spray.webp')) // 1024, 'KB')
