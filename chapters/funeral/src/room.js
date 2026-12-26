// One baked room: meshes, light layers, probes, floor reflection, moving parts.
import * as THREE from 'three';
import { ENC, V3, clamp, image, surface, probeCube, blackCube, NLAY, NGLOW } from './gl.js';
let worker, jobs = new Map(), nid = 0;
function unpack(url) { worker ??= Object.assign(new Worker(new URL('./unpack.js', import.meta.url)), { onmessage: ({ data }) => { const j = jobs.get(data.id); jobs.delete(data.id); data.error ? j[1](Error(data.error)) : j[0](data); } }); return new Promise((a, b) => { jobs.set(++nid, [a, b]); worker.postMessage({ url: new URL(url, location.href).href, id: nid }); }); }
let none; const tiny = () => none ??= Object.assign(new THREE.DataTexture(new Uint8Array(4), 1, 1), { needsUpdate: true });
let nocube;
/** once a list is on the GPU, the page's own copy is dropped */
const gpu = a => a.onUpload(function () { this.array = new this.array.constructor(0); });
const web = p => V3(p[0], p[2], -p[1]);

export function sharedUniforms(mats, shadow) {
  const m = mats.list, sizes = Array.from({ length: 32 }, (_, i) => new THREE.Vector2(m[i]?.size || 1, m[i]?.metal || 0));
  return { uEnc: ENC, uAlb: { value: mats.a }, uNrm: { value: mats.n }, uMat: { value: sizes }, uTime: { value: 0 }, uEye: { value: V3() }, uLampP: { value: V3() }, uLampC: { value: V3() }, uShadow: { value: shadow.rt.texture }, uShadowOn: { value: 0 }, uRes: { value: new THREE.Vector2(1, 1) }, uRefl: { value: tiny() }, uReflOn: { value: new THREE.Vector4(0, 0, .1, 6) }, uFlick: { value: 1 } };
}
export class Room {
  /** opt: { small, tick } */
  static async load(name, base, renderer, shared, opt = {}) {
    const url = `${base}${name}/`, s = opt.small ? '.s' : '', { room, out } = await unpack(url); opt.tick?.(); const r = new Room(); r.name = name; r.info = room; r.shared = shared; r.renderer = renderer; r.scene = new THREE.Scene(); r.scene.matrixWorldAutoUpdate = true;
    const L = room.layers; nocube ??= blackCube();
    const mats = [...new Set(Object.keys(room.maps).map(k => k.split('_')[0]))], tex = {}; await Promise.all(mats.flatMap(k => L.map(async l => { tex[k + l] = await image(`${url}${k}_${l}${s}.webp`); opt.tick?.(); })));
    const P = await Promise.all(room.probes.flatMap((p, i) => L.map(async l => [i, l, await image(`${url}p${i}_${l}.webp`)]))); opt.tick?.();
    r.cubes = room.probes.map(() => []); for (const [i, l, t] of P) { r.cubes[i][L.indexOf(l)] = probeCube(renderer, t, room.panos[i][l]); t.dispose(); }
    const pad = a => Array.from({ length: NLAY }, (_, i) => a[i]?.texture || nocube), pr = i => room.probes[Math.min(i, room.probes.length - 1)], corner = (f) => [0, 1].map(i => { const p = pr(i), a = web(p.lo), b = web(p.hi); return f(a, b); });
    const v3 = f => V3(...[0, 1, 2].map(i => L[i] ? f(L[i]) || 1 : 1));
    r.k = Array(NLAY).fill(1); r.k2 = Array(NLAY).fill(0); r.wave = Array.from({ length: NLAY }, () => new THREE.Vector4(0, 0, 1, 1)); r.front = Array.from({ length: NLAY }, () => new THREE.Vector2(-1e6, 0)); r.glow = Array.from({ length: NGLOW }, () => V3());
    for (const g of Object.values(room.glow)) r.glow[g.i].set(g.web, Math.max(0, L.indexOf(g.layer)), 0); r.glowOf = n => r.glow[room.glow[n].i]; r.kinds = o => { for (const n in o) if (room.glow[n]) r.glowOf(n).z = o[n]; };
    r.u = { uK: { value: r.k }, uK2: { value: r.k2 }, uWave: { value: r.wave }, uWaveF: { value: r.front }, uGlow: { value: r.glow }, uP0: { value: pad(r.cubes[0] || []) }, uP1: { value: pad(r.cubes[1] || r.cubes[0] || []) }, uPPos: { value: [0, 1].map(i => web(pr(i).pos)) }, uPLo: { value: corner((a, b) => a.clone().min(b)) }, uPHi: { value: corner((a, b) => a.clone().max(b)) }, uFog: { value: new THREE.Vector4(0, 0, 0, 0) }, uWet: { value: V3(room.meta.wet?.[0] || 0, room.meta.wet?.[1] || 0, 0) }, uSway: { value: new THREE.Vector4() }, uExtra: { value: 0 }, uWater: { value: new THREE.Vector4() }, uAbsorb: { value: V3() }, uCaus: { value: new THREE.Vector4() } };
    r.parts = {}; r.lods = []; r.maps = []; r.small = !!opt.small; const D = L.length > 2 || opt.three ? { LAY2: 1, LAY3: 1 } : L.length > 1 ? { LAY2: 1 } : {};
    for (const [k, m] of Object.entries(room.meshes)) {
      const at = new Map(), A = (n, w, norm) => out[`${k}.${n}`] && gpu(new THREE.BufferAttribute(out[`${k}.${n}`], w, norm)), attrs = { position: A('pos', 3), nor: A('nor', 2, true), uv: A('uv', 2), mat: A('mat', 1), tint: A('tint', 3, true) }; void at;
      let kind = '', own = {};
      if (tex[k + L[0]]) { kind = 'LM'; attrs.uv1 = A('uv1', 2, true); own = { uLm0: { value: tex[k + L[0]] }, uLm1: { value: tex[k + L[1]] || tiny() }, uLm2: { value: tex[k + L[2]] || tiny() }, uLmS: { value: v3(l => room.maps[`${k}_${l}`]) }, uDyn: { value: 0 } }; L.forEach((l, i) => r.maps.push([k + l, `${url}${k}_${l}.s.webp`, own['uLm' + i]])); }
      else if (m.lit.length) { kind = 'VL'; const z = new THREE.BufferAttribute(new Uint8Array(m.verts * 3), 3, true); for (let i = 0; i < 3; i++) attrs['lit' + i] = L[i] ? A('lit_' + L[i], 3, true) : z; own = { uLmS: { value: v3(l => room.vscale[l]) }, uDyn: { value: 0 } }; }
      else own = { uLmS: { value: V3(1, 1, 1) }, uDyn: { value: 1 } };
      const mat = surface(kind, shared, { ...r.u, ...own }, D), index = gpu(new THREE.BufferAttribute(out[k + '.idx'], 1)), part = k.length > 1, root = part ? new THREE.Group() : r.scene, piv = part ? web(room.meta.parts?.[k]?.pivot || [0, 0, 0]) : null;
      for (const [ci, [start, count, lo, hi]] of m.chunks.entries()) { const g = new THREE.BufferGeometry(); for (const [n, a] of Object.entries(attrs)) if (a) g.setAttribute(n, a); g.setIndex(index); g.setDrawRange(start, count); g.boundingBox = new THREE.Box3(V3(...lo), V3(...hi)); g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere()); const o = new THREE.Mesh(g, mat); if (part) o.position.copy(piv).negate(); else o.matrixAutoUpdate = false; if (k === 'E') o.userData.noShadow = true; if (m.lod?.[ci]?.length) r.lods.push({ g, box: g.boundingBox, full: [start, count], l: m.lod[ci] }); root.add(o); }
      if (part) { root.position.copy(piv); r.parts[k] = root; r.scene.add(root); }
    }
    r.textures = tex; return r;
  }
  /** swaps the light maps for the half-size ones: a quarter of the memory */
  async shrink() { if (this.small) return; this.small = true; for (const [key, url, u] of this.maps) { const t = await image(url).catch(() => null); if (!t) continue; if (this.gone) return t.dispose(); u.value = t; this.textures[key].dispose(); this.textures[key] = t; } }
  /** far chunks use lighter triangles: seen from p, an error of `size` metres one metre away is the most that is allowed */
  detail(p, size) { for (const { g, box, full, l } of this.lods) { const e = size * box.distanceToPoint(p); let b = full; for (const [cell, s, n] of l) if (cell <= e) b = [s, n]; g.setDrawRange(b[0], b[1]); } }
  /** set the wave that carries a layer from k to k2: direction (web axes), softness */
  waveDir(i, d, soft = 6) { this.wave[i].set(d.x, d.y, d.z, soft); }
  dispose() { this.gone = true; this.scene.traverse(o => { o.geometry?.dispose(); o.material?.dispose?.(); }); Object.values(this.textures).forEach(t => t.dispose()); this.cubes.flat().forEach(c => c.dispose()); this.scene.clear(); }
}
/** what the floor sees */
export class Mirror {
  constructor() { this.cam = new THREE.PerspectiveCamera(); this.cam.matrixAutoUpdate = false; this.rt = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter }); }
  /** the near plane becomes the floor itself, so what is under it is never drawn. A discard in the shader would do the same, but Apple GPUs then shade every hidden pixel */
  cut(y) { const c = new THREE.Vector4(0, 1, 0, -y).applyMatrix4(new THREE.Matrix4().copy(this.cam.matrixWorld).transpose()), e = this.cam.projectionMatrix.elements, q = new THREE.Vector4((Math.sign(c.x) + e[8]) / e[0], (Math.sign(c.y) + e[9]) / e[5], -1, (1 + e[10]) / e[14]); c.multiplyScalar(2 / c.dot(q)); e[2] = c.x; e[6] = c.y; e[10] = c.z + 1; e[14] = c.w; }
  size(w, h, k = .5) { this.rt.setSize(Math.max(4, w * k | 0), Math.max(4, h * k | 0)); }
  render(renderer, scene, cam, y, shared) {
    const m = new THREE.Matrix4().set(1, 0, 0, 0, 0, -1, 0, 2 * y, 0, 0, 1, 0, 0, 0, 0, 1); this.cam.matrixWorld.multiplyMatrices(m, cam.matrixWorld); this.cam.matrixWorldInverse.copy(this.cam.matrixWorld).invert(); this.cam.projectionMatrix.copy(cam.projectionMatrix); this.cut(y + .004); this.cam.projectionMatrixInverse.copy(this.cam.projectionMatrix).invert(); this.cam.matrixWorldAutoUpdate = false;
    // the mirrored view keeps the eye where it is, so shade it from the mirrored eye
    const eye = shared.uEye.value.y, on = shared.uReflOn.value.x; shared.uEye.value.y = 2 * y - eye; shared.uReflOn.value.x = 0; const a = shared.uRefl.value; shared.uRefl.value = tiny();
    const hid = []; scene.traverse(q => { if (q.userData.noMirror && q.visible) { hid.push(q); q.visible = false; } }); const k = ENC.value; ENC.value = 0; renderer.setRenderTarget(this.rt); renderer.clear(); renderer.render(scene, this.cam); ENC.value = k; hid.forEach(q => q.visible = true); shared.uRefl.value = this.rt.texture; void a; shared.uEye.value.y = eye; shared.uReflOn.value.x = on;
  }
}
export { clamp };
