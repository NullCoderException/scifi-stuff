"""Blender side of the pipeline: build a room out of functions, light it in layers, bake it, pack it for the web.
Blender axes: x right, y forward, z up, metres. The web gets (x, z, -y).  See ../PIPELINE.md."""
import bpy, bmesh, json, math, os, sys, time, random
import numpy as np
from mathutils import Matrix, Vector, Euler
from math import pi, sin, cos, tan, sqrt, atan2, hypot, radians
HERE = os.path.dirname(os.path.abspath(__file__)); WORK = f'{HERE}/work'
MATS = {m['name']: m for m in json.load(open(f'{HERE}/materials.json'))}
EMIT0 = 128          # material ids from here up glow; the rest of the id is the light group
R = random.Random(7)

def hexc(h):
    if not isinstance(h, str): return tuple(h)
    c = [int(h.lstrip('#')[i:i + 2], 16) / 255 for i in (0, 2, 4)]
    return tuple(x / 12.92 if x <= .04045 else ((x + .055) / 1.055) ** 2.4 for x in c)
def kelvin(t):
    t = t / 100; r = 255 if t <= 66 else 329.7 * (t - 60) ** -.1332; g = 99.47 * math.log(t) - 161.12 if t <= 66 else 288.12 * (t - 60) ** -.0755
    b = 255 if t >= 66 else (0 if t <= 19 else 138.52 * math.log(t - 10) - 305.04); return hexc('#' + ''.join('%02x' % int(max(0, min(255, v))) for v in (r, g, b)))
def T(x=0, y=0, z=0): return Matrix.Translation((x, y, z))
def Rot(a, axis='Z'): return Matrix.Rotation(a, 4, axis)
def Sc(x, y=None, z=None): return Matrix.Diagonal((x, x if y is None else y, x if z is None else z, 1))

class Room:
    def __init__(self, name, layers, seed=7):
        """layers: names of the additive light layers, brightest first; at most three"""
        bpy.ops.wm.read_factory_settings(use_empty=True); R.seed(seed); np.random.seed(seed)
        self.name, self.layers, self.parts, self.lights, self.glow, self.meta, self.probes = name, layers, [], [], {}, {}, []
        self.stack = [Matrix()]; self.dir = f'{WORK}/{name}'; os.makedirs(self.dir, exist_ok=True); s = self.scene = bpy.context.scene
        self.only = None; s.render.engine = 'CYCLES'; s.render.use_persistent_data = True
        if sys.platform == 'darwin':
            s.cycles.device = 'GPU'; p = bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type = 'METAL'; p.get_devices(); [setattr(d, 'use', d.type == 'METAL') for d in p.devices]
        else: s.cycles.device = 'CPU'
        s.world = bpy.data.worlds.new('w'); s.world.use_nodes = True; self.sky((0, 0, 0), 0); self.mats = {}; self.atlas = 'A'; self.density = 1.0
    # ---- transforms
    def at(self, *m):
        room = self
        class C:
            def __enter__(s): t = room.stack[-1]; [t := t @ k for k in m]; room.stack.append(t)
            def __exit__(s, *a): room.stack.pop()
        return C()
    def to(self, atlas, density=1.0):
        room = self
        class C:
            def __enter__(s): s.o = (room.atlas, room.density); room.atlas, room.density = atlas, density
            def __exit__(s, *a): room.atlas, room.density = s.o
        return C()
    def part(self, name, pivot=(0, 0, 0)):
        """things that move on the web: kept as their own mesh, left out of the bake, lit by the probes"""
        p = self.stack[-1] @ Vector(pivot); self.meta.setdefault('parts', {})['P' + name] = dict(pivot=list(p)); return self.to('P' + name)
    def conduit(self, path, r=.022, clip=1.6):
        """this spring's copper, bright, clipped along old walls: it always leads to the switch. path: [(x, y, z)]; corners are rounded"""
        P = [Vector(p) for p in path]; out = [P[0]]
        for i in range(1, len(P) - 1):
            a, b = (P[i - 1] - P[i]), (P[i + 1] - P[i]); q = min(.12, a.length * .45, b.length * .45); a.normalize(); b.normalize(); out += [P[i] + a * q * (1 - t) ** 2 + b * q * t ** 2 for t in (0, .25, .5, .75, 1)]
        out.append(P[-1])
        with self.to('V'):
            fine = [out[0]]
            for a, b in zip(out, out[1:]): n = max(1, int((b - a).length / 1.5)); fine += [a.lerp(b, (j + 1) / n) for j in range(n)]
            self.tube(fine, r, 'copper', n=10)
            for a, b in zip(P, P[1:]):
                L = (b - a).length; d = (b - a).normalized()
                for j in range(int(L / clip)): c = a + d * (clip * (j + .5)); self.tube([c - d * .02, c + d * .02], r * 1.45, 'copper', '#ffe9dd', n=10)
    # ---- raw mesh
    def mesh(self, v, f, mat, tint=(1, 1, 1), uv=None, smooth=False, bevel=0, seg=2, grain=None, flip=False, angle=None, light=None, solid=False):
        """uv: per-corner metres, else projected. grain='long' runs the texture's v along the longest side. light=(group) makes it glow with colour tint."""
        me = bpy.data.meshes.new('m'); me.from_pydata([tuple(p) for p in v], [], [tuple(reversed(q)) if flip else tuple(q) for q in f]); me.update()
        L = me.uv_layers.new(name='uv0')
        if uv is not None:
            a = np.array([uv[i] for i in range(len(uv))], np.float32) if not callable(uv) else None
            if a is not None: L.data.foreach_set('uv', a.reshape(-1))
        if solid: b = bmesh.new(); b.from_mesh(me); bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free()
        return self.obj(me, mat, tint, uv is not None, smooth, bevel, seg, grain, angle, light)
    def obj(self, me, mat, tint, has_uv, smooth=False, bevel=0, seg=2, grain=None, angle=None, light=None):
        me.polygons.foreach_set('use_smooth', [bool(smooth)] * len(me.polygons)); w = self.stack[-1].copy(); o = bpy.data.objects.new('o', me)
        if angle is not None and smooth: me.set_sharp_from_angle(angle=angle)
        if bevel:
            m = o.modifiers.new('b', 'BEVEL'); m.width = bevel; m.segments = seg; m.limit_method = 'ANGLE'; m.angle_limit = .6; m.harden_normals = True; m.use_clamp_overlap = True
            me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)) if not smooth else None
        self.scene.collection.objects.link(o); mid = MATS[mat]['id'] if light is None else EMIT0 + self.group(light)
        p = dict(o=o, w=w, mat=mid, tint=hexc(tint), uv=has_uv, grain=grain, atlas=self.atlas if light is None else 'E', d=self.density, hard=not smooth and not bevel); self.parts.append(p); return p
    def group(self, name):
        if name not in self.glow: self.glow[name] = dict(i=len(self.glow))
        return self.glow[name]['i']
    def again(self, parts, *m):
        """place copies of parts: again(parts, matrix) relative to where they were made"""
        t = Matrix(); [t := t @ k for k in m]; out = []
        for p in parts: q = dict(p); q['w'] = self.stack[-1] @ t @ p['w']; out.append(q)
        self.parts += out; return out
    def record(self):
        room = self
        class C:
            def __enter__(s): s.n = len(room.parts); s.parts = []; return s
            def __exit__(s, *a): s.parts = room.parts[s.n:]
        return C()
    # ---- solids
    def box(self, c, s, mat, tint=(1, 1, 1), bevel=.012, rot=0, grain=None, seg=2, taper=1, light=None):
        x, y, z = [k / 2 for k in s]; t = taper; v = [(-x, -y, -z), (x, -y, -z), (x, y, -z), (-x, y, -z), (-x * t, -y * t, z), (x * t, -y * t, z), (x * t, y * t, z), (-x * t, y * t, z)]
        f = [(0, 3, 2, 1), (4, 5, 6, 7), (0, 1, 5, 4), (1, 2, 6, 5), (2, 3, 7, 6), (3, 0, 4, 7)]
        with self.at(T(*c), Rot(rot)): return self.mesh(v, f, mat, tint, bevel=min(bevel, min(s) * .3), grain=grain, seg=seg, light=light)
    def grid(self, fn, nu, nv, mat, tint=(1, 1, 1), uv=None, smooth=True, closed_u=False, closed_v=False, flip=False, bevel=0, angle=None, light=None, solid=False):
        """surface fn(u, v) -> (x, y, z), u and v in 0..1; uv(u, v) -> metres or None"""
        U = nu if closed_u else nu + 1; V = nv if closed_v else nv + 1; v = [fn(i / nu, j / nv) for j in range(V) for i in range(U)]; f, t = [], []
        for j in range(nv):
            for i in range(nu):
                q = [(i, j), (i + 1, j), (i + 1, j + 1), (i, j + 1)]
                if flip: q.reverse()
                f.append([(b % V) * U + (a % U) for a, b in q])
                if uv: t += [uv(a / nu, b / nv) for a, b in q]
        return self.mesh(v, f, mat, tint, uv=t or None, smooth=smooth, angle=angle, light=light, solid=solid)
    def lathe(self, prof, mat, tint=(1, 1, 1), n=24, a0=0, a1=2 * pi, smooth=True, angle=.7, light=None, solid=True):
        """prof: [(r, z)] bottom to top"""
        full = abs(a1 - a0 - 2 * pi) < 1e-6; disc = not solid and max(p[1] for p in prof) - min(p[1] for p in prof) < 1e-9; L = np.concatenate([[0], np.cumsum([hypot(prof[i + 1][0] - prof[i][0], prof[i + 1][1] - prof[i][1]) for i in range(len(prof) - 1)])]); rm = max(p[0] for p in prof); k = len(prof) - 1
        def fn(u, v): r, z = prof[round(v * k)]; a = a0 + (a1 - a0) * u; return (r * cos(a), r * sin(a), z)
        return self.grid(fn, n, k, mat, tint, uv=lambda u, v: (u * (a1 - a0) * rm, L[round(v * k)]), smooth=smooth, closed_u=full, angle=angle, light=light, solid=full and solid, flip=disc and prof[-1][0] > prof[0][0])   # a lone disc faces up
    def tube(self, path, r, mat, tint=(1, 1, 1), n=8, closed=False, light=None, caps=True):
        """round bar along points; r a number or a function of 0..1"""
        P = [Vector(p) for p in path]; m = len(P); fr = []; up = None
        for i in range(m):
            t = (P[(i + 1) % m] - P[i - 1]) if closed else (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]); t.normalize()
            up = up if up is not None else (Vector((0, 0, 1)) if abs(t.z) < .9 else Vector((1, 0, 0))); s = t.cross(up); s.normalize(); up = s.cross(t); up.normalize(); fr.append((s.copy(), up.copy()))
        L = np.concatenate([[0], np.cumsum([(P[i + 1] - P[i]).length for i in range(m - 1)] + ([(P[0] - P[-1]).length] if closed else []))]); K = m if closed else m - 1; rf = r if callable(r) else (lambda q: r); r0 = rf(0)
        def fn(u, v): i = round(v * K) % m; s, w = fr[i]; a = 2 * pi * u; return P[i] + (s * cos(a) + w * sin(a)) * rf(v)
        g = self.grid(fn, n, K, mat, tint, uv=lambda u, v: (u * 2 * pi * r0, L[round(v * K)]), closed_u=True, closed_v=closed, flip=True, light=light, solid=True)
        if caps and not closed:
            for i, fl in ((0, True), (m - 1, False)):
                s, w = fr[i]; ring = [P[i] + (s * cos(2 * pi * a / n) + w * sin(2 * pi * a / n)) * rf(i / K) for a in range(n)]; self.mesh(ring, [tuple(range(n))], mat, tint, flip=not fl, light=light)
        return g
    def sweep(self, prof, path, mat, tint=(1, 1, 1), closed=False, smooth=False, side=None, angle=.6, closed_prof=True):
        """prof: [(across, up)] carried along path; side(i) -> the 'across' direction, else worked out on the flat"""
        P = [Vector(p) for p in path]; m = len(P); q = len(prof); S = []
        for i in range(m):
            t = (P[(i + 1) % m] - P[i - 1]) if closed else (P[min(i + 1, m - 1)] - P[max(i - 1, 0)]); t.normalize(); a = Vector(side(i)) if side else t.cross(Vector((0, 0, 1))); a.normalize(); S.append((a, a.cross(t)))
        L = np.concatenate([[0], np.cumsum([(P[(i + 1) % m] - P[i]).length for i in range(m if closed else m - 1)])]); Q = np.concatenate([[0], np.cumsum([hypot(prof[(i + 1) % q][0] - prof[i][0], prof[(i + 1) % q][1] - prof[i][1]) for i in range(q)])]); K = m if closed else m - 1; J = q if closed_prof else q - 1
        def fn(u, v): i, j = round(v * K) % m, round(u * J) % q; a, w = S[i]; return P[i] + a * prof[j][0] + w * prof[j][1]
        self.grid(fn, J, K, mat, tint, uv=lambda u, v: (Q[round(u * J)], L[round(v * K)]), smooth=smooth, closed_u=closed_prof, closed_v=closed, flip=True, angle=angle, solid=closed_prof)
        if not closed and closed_prof:
            for i, fl in ((0, True), (m - 1, False)): a, w = S[i]; self.mesh([P[i] + a * x + w * y for x, y in prof], [tuple(range(q))], mat, tint, flip=not fl)
    def plate(self, outer, holes, depth, mat, tint=(1, 1, 1), bevel=0, res=1, light=None, grain=None):
        """flat shape with holes in the local xz plane, pushed out along +y from y=0 to y=depth. Loops are lists of (x, z)."""
        c = bpy.data.curves.new('c', 'CURVE'); c.dimensions = '2D'; c.fill_mode = 'BOTH'; c.extrude = depth / 2 - bevel; c.bevel_depth = bevel; c.bevel_resolution = 1; c.offset = -bevel
        for loop in [outer] + list(holes): s = c.splines.new('POLY'); s.points.add(len(loop) - 1); [setattr(s.points[i], 'co', (p[0], p[1], 0, 1)) for i, p in enumerate(loop)]; s.use_cyclic_u = True
        return self._curve(c, depth, mat, tint, light, grain)
    def _curve(self, c, depth, mat, tint, light, grain=None):
        o = bpy.data.objects.new('t', c); self.scene.collection.objects.link(o); dg = bpy.context.evaluated_depsgraph_get(); me = bpy.data.meshes.new_from_object(o.evaluated_get(dg)); bpy.data.objects.remove(o)
        b = bmesh.new(); b.from_mesh(me); bmesh.ops.remove_doubles(b, verts=b.verts, dist=1e-5); bmesh.ops.transform(b, matrix=T(0, depth / 2, 0) @ Rot(pi / 2, 'X'), verts=b.verts); bmesh.ops.dissolve_limit(b, angle_limit=.01, verts=b.verts, edges=b.edges)
        bmesh.ops.recalc_face_normals(b, faces=b.faces); b.to_mesh(me); b.free(); me.materials.clear()
        if not me.uv_layers: me.uv_layers.new(name='uv0')
        me.uv_layers[0].name = 'uv0'; return self.obj(me, mat, tint, False, light=light, grain=grain)
    def text(self, s, size, mat, tint=(1, 1, 1), depth=.01, align='CENTER', light=None, font=None, space=1.0):
        """letters standing in the local xz plane, facing -y, baseline at z=0"""
        c = bpy.data.curves.new('t', 'FONT'); c.body = s; c.size = size; c.extrude = depth / 2; c.align_x = align; c.space_character = space; c.resolution_u = 3
        if font: c.font = bpy.data.fonts.load(font, check_existing=True)
        return self._curve(c, depth, mat, tint, light)
    # ---- light
    def sky(self, col, k): bg = self.scene.world.node_tree.nodes.get('Background') or self.scene.world.node_tree.nodes.new('ShaderNodeBackground'); bg.inputs[0].default_value = (*col, 1); bg.inputs[1].default_value = k; self.skyv = k
    def light(self, kind, layer, pos, power, col=(1, 1, 1), size=.1, aim=None, size_y=None, spread=None, angle=None, cone=None, blend=.4):
        """kind POINT SPOT AREA SUN; aim is a point to look at"""
        l = bpy.data.lights.new('l', kind); l.energy = power; l.color = hexc(col)
        if kind == 'AREA':
            l.size = size
            if size_y: l.shape = 'RECTANGLE'; l.size_y = size_y
            if spread: l.spread = spread
        elif kind == 'SUN': l.angle = angle or .01
        else: l.shadow_soft_size = size
        if kind == 'SPOT': l.spot_size = cone or 1; l.spot_blend = blend
        o = bpy.data.objects.new('L', l); m = self.stack[-1] @ T(*pos)
        if aim is not None: p = self.stack[-1] @ Vector(pos); d = self.stack[-1] @ Vector(aim) - p; m = Matrix.Translation(p) @ d.to_track_quat('-Z', 'Y').to_matrix().to_4x4()
        o.matrix_world = m; self.scene.collection.objects.link(o); o['layer'] = layer; self.lights.append(o); return o
    def glows(self, group, layer, power, web=None):
        """how bright a group of glowing faces is as a light, which layer it belongs to, and how bright it looks on the web"""
        self.group(group); self.glow[group].update(layer=layer, power=power, web=web if web is not None else power)
    def probe(self, pos, lo, hi): self.probes.append(dict(pos=pos, lo=lo, hi=hi))
    # ---- shading in Blender
    def _mat(self, mid):
        if mid in self.mats: return self.mats[mid]
        m = bpy.data.materials.new(f'm{mid}'); m.use_nodes = True; n, l = m.node_tree.nodes, m.node_tree.links; n.clear(); out = n.new('ShaderNodeOutputMaterial'); at = n.new('ShaderNodeAttribute'); at.attribute_name = 'tint'
        if mid >= EMIT0:
            e = n.new('ShaderNodeEmission'); e.name = 'E'; l.new(at.outputs['Color'], e.inputs[0]); l.new(e.outputs[0], out.inputs[0])
        else:
            info = next(k for k in MATS.values() if k['id'] == mid); b = n.new('ShaderNodeBsdfPrincipled'); b.name = 'P'; uv = n.new('ShaderNodeUVMap'); uv.uv_map = 'uv0'; mp = n.new('ShaderNodeMapping'); mp.inputs['Scale'].default_value = (1 / info['size'],) * 3; l.new(uv.outputs[0], mp.inputs[0])
            mul = n.new('ShaderNodeMix'); mul.data_type = 'RGBA'; mul.blend_type = 'MULTIPLY'; mul.inputs[0].default_value = 1; l.new(at.outputs['Color'], mul.inputs[7]); l.new(mul.outputs[2], b.inputs['Base Color']); l.new(b.outputs[0], out.inputs[0])
            if self.look:
                def tex(suf, cs): t = n.new('ShaderNodeTexImage'); t.image = bpy.data.images.load(f"{WORK}/mat/{info['name']}_{suf}.png", check_existing=True); t.image.colorspace_settings.name = cs; l.new(mp.outputs[0], t.inputs[0]); return t
                l.new(tex('a', 'sRGB').outputs[0], mul.inputs[6]); l.new(tex('r', 'Non-Color').outputs[0], b.inputs['Roughness']); nm = n.new('ShaderNodeNormalMap'); nm.uv_map = 'uv0'; l.new(tex('nb', 'Non-Color').outputs[0], nm.inputs[1]); l.new(nm.outputs[0], b.inputs['Normal'])
            else: mul.inputs[6].default_value = (*info['avg'], 1); b.inputs['Roughness'].default_value = info['rough']
            b.inputs['Metallic'].default_value = info['metal'] if self.look else info['metal'] * .5
        self.mats[mid] = m; return m
    def show(self, on):
        """turn on some light layers, leave the rest dark"""
        for o in self.lights: o.hide_render = o['layer'] not in on
        for g, k in self.glow.items():
            m = self.mats.get(EMIT0 + k['i'])
            if m: m.node_tree.nodes['E'].inputs[1].default_value = (k['web'] if self.look else k['power']) if k['layer'] in on else 0
        bg = self.scene.world.node_tree.nodes['Background']; bg.inputs[1].default_value = self.skyv if getattr(self, 'skylayer', self.layers[-1]) in on else 0
    # ---- join everything into one mesh per atlas
    def build(self, look=False):
        self.look = look; self.mats = {}; t0 = time.time(); dg = bpy.context.evaluated_depsgraph_get(); cache = {}; G = {}
        for p in self.parts:
            o = p['o']
            if o not in cache:
                me = o.evaluated_get(dg).to_mesh(); nl, nv, nf = len(me.loops), len(me.vertices), len(me.polygons)
                co = np.empty(nv * 3, np.float32); me.vertices.foreach_get('co', co); lv = np.empty(nl, np.int32); me.loops.foreach_get('vertex_index', lv); ls = np.empty(nf, np.int32); me.polygons.foreach_get('loop_start', ls); lt = np.empty(nf, np.int32); me.polygons.foreach_get('loop_total', lt)
                nr = np.empty(nl * 3, np.float32); me.corner_normals.foreach_get('vector', nr); fn = np.empty(nf * 3, np.float32); me.polygons.foreach_get('normal', fn); uv = np.zeros(nl * 2, np.float32); me.uv_layers['uv0'].data.foreach_get('uv', uv) if 'uv0' in me.uv_layers else None
                cache[o] = (co.reshape(-1, 3), lv, ls, lt, nr.reshape(-1, 3), fn.reshape(-1, 3), uv.reshape(-1, 2)); o.to_mesh_clear()
            co, lv, ls, lt, nr, fn, uv = cache[o]
            if not len(ls): continue
            W = np.array(p['w'], np.float64); A = W[:3, :3]; I = np.linalg.inv(A).T; flip = np.linalg.det(A) < 0; c = co @ A.T + W[:3, 3]; n = nr @ I.T; n /= np.linalg.norm(n, axis=1, keepdims=True) + 1e-12
            if not p['uv']:
                if p['grain'] == 'long': s = np.ptp(co, 0) if len(co) else [1, 1, 1]; v = int(np.argmax(s)); q = co * np.linalg.norm(A, axis=0); N_ = np.abs(fn); N_[:, v] = -1; ax = np.argmax(N_, 1)
                else: q = c; w = fn @ I.T; w /= np.linalg.norm(w, axis=1, keepdims=True) + 1e-12; N_ = np.abs(w); ax = np.argmax(N_ + np.array([0, 0, .02]), 1); v = None
                la = np.repeat(ax, lt); P_ = q[lv]
                if v is not None: u = 3 - la - v; h = (abs(hash(o.name)) % 97) * .137 + W[0, 3] * .73 + W[2, 3] * .39 + W[1, 3] * .57; uv = np.stack([P_[np.arange(len(lv)), u] + h, P_[:, v] + h * 1.7], 1)
                else: uv = np.where((la == 0)[:, None], P_[:, [1, 2]], np.where((la == 1)[:, None], P_[:, [0, 2]], P_[:, [0, 1]]))
            if flip:
                order = np.concatenate([np.arange(a, a + b)[::-1] for a, b in zip(ls, lt)]); lv, n, uv = lv[order], n[order], uv[order]
            G.setdefault(p['atlas'], []).append((c, lv, lt, n, uv, p['mat'], p['tint'], p['d']))
        self.obs = {}
        for o in cache: bpy.data.objects.remove(o)
        for k, L in G.items():
            nv = np.cumsum([0] + [len(a[0]) for a in L]); V = np.concatenate([a[0] for a in L]); lv = np.concatenate([a[1] + nv[i] for i, a in enumerate(L)]); lt = np.concatenate([a[2] for a in L]); ls = np.concatenate([[0], np.cumsum(lt)[:-1]])
            me = bpy.data.meshes.new(k); me.vertices.add(len(V)); me.vertices.foreach_set('co', V.astype(np.float32).ravel()); me.loops.add(len(lv)); me.loops.foreach_set('vertex_index', lv.astype(np.int32)); me.polygons.add(len(lt)); me.polygons.foreach_set('loop_start', ls.astype(np.int32))
            mi = np.concatenate([np.full(len(a[2]), a[5]) for a in L]); ids = np.unique(mi); [me.materials.append(self._mat(int(i))) for i in ids]; me.polygons.foreach_set('material_index', np.searchsorted(ids, mi).astype(np.int32)); me.polygons.foreach_set('use_smooth', np.ones(len(lt), bool)); me.update()
            u = me.uv_layers.new(name='uv0'); u.data.foreach_set('uv', np.concatenate([a[4] for a in L]).astype(np.float32).ravel()); ti = me.color_attributes.new('tint', 'FLOAT_COLOR', 'CORNER'); tc = np.concatenate([np.tile(np.array([*a[6], 1], np.float32), (len(a[1]), 1)) for a in L]); ti.data.foreach_set('color', tc.ravel())
            me.attributes.new('mid', 'INT', 'FACE').data.foreach_set('value', mi.astype(np.int32)); me.attributes.new('dens', 'FLOAT', 'FACE').data.foreach_set('value', np.concatenate([np.full(len(a[2]), a[7]) for a in L]).astype(np.float32))
            me.normals_split_custom_set(np.concatenate([a[3] for a in L]).astype(np.float32)); o = bpy.data.objects.new(k, me); self.scene.collection.objects.link(o); self.obs[k] = o; o.visible_shadow = k != 'E'
        tris = {k: sum(len(p.vertices) - 2 for p in o.data.polygons) for k, o in self.obs.items()}; print(f'[{self.name}] built {tris} in {time.time() - t0:.1f}s', flush=True)
    # ---- pictures
    def camera(self, pos, aim, fov=65):
        c = bpy.data.cameras.new('c'); c.sensor_width = 36; c.angle = radians(fov); c.clip_start = .03; c.clip_end = 5000; o = bpy.data.objects.new('c', c); self.scene.collection.objects.link(o); p = Vector(pos); o.matrix_world = Matrix.Translation(p) @ (Vector(aim) - p).to_track_quat('-Z', 'Y').to_matrix().to_4x4(); self.scene.camera = o; return o
    def shoot(self, tag, pos, aim, fov=75, on=None, size=(1280, 720), spp=64, exposure=0):
        s = self.scene; self.camera(pos, aim, fov); self.show(on or self.layers); s.render.resolution_x, s.render.resolution_y = size; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.cycles.max_bounces = 8; s.cycles.sample_clamp_indirect = 8
        s.view_settings.view_transform = 'AgX'; s.view_settings.exposure = exposure; s.render.image_settings.file_format = 'PNG'; s.render.filepath = f'{self.dir}/{tag}.png'; t = time.time(); bpy.ops.render.render(write_still=True); print(f'[{self.name}] {tag} {time.time() - t:.1f}s', flush=True)
    # ---- lightmap uvs
    def unwrap(self, res):
        for k, o in self.obs.items():
            if k in 'EV' or k[0] == 'P': continue
            t = time.time(); me = o.data; bpy.context.view_layer.objects.active = o; [x.select_set(x is o) for x in self.scene.objects]; me.uv_layers.new(name='uv1'); me.uv_layers['uv1'].active = True
            bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=radians(60), island_margin=0, scale_to_bounds=False, correct_aspect=False); bpy.ops.object.mode_set(mode='OBJECT')
            n = len(me.loops); uv = np.empty(n * 2, np.float32); me.uv_layers['uv1'].data.foreach_get('uv', uv); uv = uv.reshape(-1, 2); isl = self._islands(me, uv)
            nf = len(me.polygons); lt = np.empty(nf, np.int32); me.polygons.foreach_get('loop_total', lt); fl = np.repeat(np.arange(nf), lt); ar = np.empty(nf, np.float32); me.polygons.foreach_get('area', ar); de = np.empty(nf, np.float32); me.attributes['dens'].data.foreach_get('value', de)
            x, y = uv[:, 0], uv[:, 1]; first = np.concatenate([[0], np.cumsum(lt)[:-1]]); nx = np.arange(n) + 1; nx[first + lt - 1] = first; ua = np.abs(np.bincount(fl, x * y[nx] - x[nx] * y, nf)) / 2; m = isl.max() + 1
            A3, A2, D = np.bincount(isl, ar, m), np.bincount(isl, ua, m), np.bincount(isl, de * ar, m) / (np.bincount(isl, ar, m) + 1e-12); sc = np.sqrt(A3 / np.maximum(A2, 1e-14)) * np.maximum(D, .05); sc = np.minimum(sc, 1e4); li = isl[fl]
            cx = np.bincount(li, x, m) / np.bincount(li, minlength=m); cy = np.bincount(li, y, m) / np.bincount(li, minlength=m); uv = np.stack([cx[li] + (x - cx[li]) * sc[li], cy[li] + (y - cy[li]) * sc[li]], 1) * .01
            me.uv_layers['uv1'].data.foreach_set('uv', uv.astype(np.float32).ravel()); bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.select_all(action='SELECT')
            bpy.ops.uv.pack_islands(rotate=True, rotate_method='AXIS_ALIGNED', scale=True, margin_method='FRACTION', margin=5 / res, shape_method='CONCAVE' if m < 4000 else 'AABB'); bpy.ops.object.mode_set(mode='OBJECT')
            me.uv_layers['uv1'].data.foreach_get('uv', (b := np.empty(n * 2, np.float32))); b = b.reshape(-1, 2); f2 = np.abs(np.bincount(fl, b[:, 0] * b[nx, 1] - b[nx, 0] * b[:, 1], nf)).sum() / 2
            print(f'[{self.name}] {k}: {m} islands, {f2 * 100:.0f}% filled, {sqrt(f2 * res * res / ar.sum()):.1f} texels/m, {time.time() - t:.0f}s', flush=True)
    def _islands(self, me, uv):
        n = len(me.loops); nf = len(me.polygons); lt = np.empty(nf, np.int32); me.polygons.foreach_get('loop_total', lt); fl = np.repeat(np.arange(nf), lt); lv = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', lv)
        key = np.stack([lv, np.round(uv[:, 0] * 1e5).astype(np.int64), np.round(uv[:, 1] * 1e5).astype(np.int64)], 1); _, idx = np.unique(key, axis=0, return_inverse=True); idx = idx.ravel(); lab = np.arange(nf)
        while True:
            vm = np.full(idx.max() + 1, nf); np.minimum.at(vm, idx, lab[fl]); new = lab.copy(); np.minimum.at(new, fl, vm[idx]); new = new[new]
            if (new == lab).all(): break
            lab = new
        return np.unique(lab, return_inverse=True)[1]
    # ---- bake
    def bake(self, res, spp=256, layers=None):
        s = self.scene; self.unwrap(res); s.cycles.samples = spp; s.cycles.use_denoising = False; s.cycles.max_bounces = 10; s.cycles.diffuse_bounces = 8; s.cycles.sample_clamp_indirect = 6; s.cycles.use_adaptive_sampling = False; s.cycles.caustics_reflective = s.cycles.caustics_refractive = False
        for q, o in self.obs.items(): o.hide_render = q[0] == 'P'
        self.res = res; b = s.render.bake; b.use_pass_direct = b.use_pass_indirect = True; b.use_pass_color = False; b.margin = 0; b.use_clear = True
        for L in layers or self.layers:
            self.show([L])
            for k, o in self.obs.items():
                if k == 'E' or k[0] == 'P': continue
                t = time.time(); [x.select_set(x is o) for x in s.objects]; bpy.context.view_layer.objects.active = o
                if k == 'V':
                    c = o.data.color_attributes.get('L' + L) or o.data.color_attributes.new('L' + L, 'FLOAT_COLOR', 'CORNER'); o.data.color_attributes.active_color = c; b.target = 'VERTEX_COLORS'; bpy.ops.object.bake(type='DIFFUSE', target='VERTEX_COLORS')
                else:
                    im = bpy.data.images.new(f'{k}_{L}', res, res, alpha=True, float_buffer=True); im.generated_color = (0, 0, 0, 0); b.target = 'IMAGE_TEXTURES'
                    for m in o.data.materials: nt = m.node_tree; t_ = nt.nodes.get('BAKE') or nt.nodes.new('ShaderNodeTexImage'); t_.name = 'BAKE'; t_.image = im; nt.nodes.active = t_
                    o.data.uv_layers.active = o.data.uv_layers['uv1']; bpy.ops.object.bake(type='DIFFUSE', target='IMAGE_TEXTURES', margin=0, uv_layer='uv1')
                    a = np.empty(res * res * 4, np.float32); im.pixels.foreach_get(a); np.save(f'{self.dir}/lm_{k}_{L}.npy', a.reshape(res, res, 4).astype(np.float16)); bpy.data.images.remove(im)
                print(f'[{self.name}] baked {k}/{L} {time.time() - t:.0f}s', flush=True)
    def panoramas(self, size=768, spp=192):
        s = self.scene; c = bpy.data.cameras.new('pano'); c.type = 'PANO'; c.panorama_type = 'EQUIRECTANGULAR'; c.clip_start = .02; c.clip_end = 5000; o = bpy.data.objects.new('pano', c); s.collection.objects.link(o); s.camera = o
        s.render.resolution_x, s.render.resolution_y = size * 2, size; s.cycles.samples = spp; s.cycles.use_denoising = True; s.cycles.denoiser = 'OPENIMAGEDENOISE'; s.render.image_settings.file_format = 'OPEN_EXR'; s.render.image_settings.color_depth = '16'
        for i, p in enumerate(self.probes):
            o.location = p['pos']; o.rotation_euler = (pi / 2, 0, 0)
            for L in self.layers:
                self.show([L]); f = f'{self.dir}/pano_{i}_{L}.exr'; s.render.filepath = f; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(f); a = np.empty(size * size * 8, np.float32); im.pixels.foreach_get(a); np.save(f[:-4] + '.npy', a.reshape(size, size * 2, 4)[..., :3].astype(np.float16)); bpy.data.images.remove(im)
    # ---- hand over to pack.py
    def dump(self):
        d = {}
        for k, o in self.obs.items():
            me = o.data; me.calc_loop_triangles(); nt = len(me.loop_triangles); n = len(me.loops); tl = np.empty(nt * 3, np.int32); me.loop_triangles.foreach_get('loops', tl); tp = np.empty(nt, np.int32); me.loop_triangles.foreach_get('polygon_index', tp)
            lv = np.empty(n, np.int32); me.loops.foreach_get('vertex_index', lv); co = np.empty(len(me.vertices) * 3, np.float32); me.vertices.foreach_get('co', co); nr = np.empty(n * 3, np.float32); me.corner_normals.foreach_get('vector', nr); mid = np.empty(len(me.polygons), np.int32); me.attributes['mid'].data.foreach_get('value', mid)
            uv = np.empty(n * 2, np.float32); me.uv_layers['uv0'].data.foreach_get('uv', uv); ti = np.empty(n * 4, np.float32); me.color_attributes['tint'].data.foreach_get('color', ti); lt = np.empty(len(me.polygons), np.int32); me.polygons.foreach_get('loop_total', lt)
            d[k + '_tri'] = tl; d[k + '_co'] = co.reshape(-1, 3)[lv]; d[k + '_nr'] = nr.reshape(-1, 3); d[k + '_uv'] = uv.reshape(-1, 2); d[k + '_tint'] = ti.reshape(-1, 4)[:, :3]; d[k + '_mid'] = np.repeat(mid, lt)
            if 'uv1' in me.uv_layers: u = np.empty(n * 2, np.float32); me.uv_layers['uv1'].data.foreach_get('uv', u); d[k + '_uv1'] = u.reshape(-1, 2)
            for L in self.layers:
                a = me.color_attributes.get('L' + L)
                if a: c = np.empty(n * 4, np.float32); a.data.foreach_get('color', c); d[f'{k}_L{L}'] = c.reshape(-1, 4)[:, :3]
        np.savez(f'{self.dir}/geo.npz', **d); json.dump(dict(name=self.name, layers=self.layers, glow=self.glow, probes=self.probes, meta=self.meta), open(f'{self.dir}/room.json', 'w'), indent=1)
    def main(self, shots, res=4096, spp=256):
        """blender -b -P room.py -- look [shot ...] | bake [res spp]"""
        a = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else ['look']
        if a[0] == 'look':
            self.build(os.path.exists(f'{WORK}/mat/oak_a.png'))
            for k, v in shots.items():
                if len(a) < 2 or k in a[1:]: self.shoot(k, **v)
        else:
            self.build(False); self.bake(int(a[1]) if len(a) > 1 else res, int(a[2]) if len(a) > 2 else spp); self.build_look_panos(); self.dump(); print(f'[{self.name}] done', flush=True)
    def build_look_panos(self):
        for m in self.mats.values():
            b = m.node_tree.nodes.get('P')
        for q, o in self.obs.items(): o.hide_render = q[0] == 'P'
        self.panoramas()
