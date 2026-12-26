// Everybody else: robed visitors, a shoal that is one person, Mr Lisle, the school visit in sixty birds, and the light they stand in.
import * as THREE from 'three';
import { ENC, GLSL, V3, clamp, lerp } from './gl.js';
export const rng = s => () => { s = (s * 16807) % 2147483647; return s / 2147483647; };
export const life = { uCheer: { value: 0 }, uHush: { value: 0 }, uTime: { value: 0 }, uEye: { value: V3() }, uEnc: ENC };
const HEAD = `precision highp float; uniform mat4 viewMatrix, projectionMatrix; uniform float uTime, uCheer, uHush; uniform vec3 uEye;`;
const LIGHT = GLSL + /* glsl */`uniform samplerCube uP0[NLAY], uP1[NLAY]; uniform float uK[NLAY]; uniform vec3 uEye; uniform float uTime, uCheer, uHush;
vec3 amb(vec3 d, float l){ return textureLod(uP1[0], d, l).rgb * uK[0] + textureLod(uP1[1], d, l).rgb * uK[1] + textureLod(uP1[2], d, l).rgb * uK[2]; }`;
const mat = (room, vs, fs, u = {}, o = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: { ...life, uP0: room.u.uP0, uP1: room.u.uP1, uK: room.u.uK, ...u }, vertexShader: HEAD + vs, fragmentShader: LIGHT + fs, ...o });
const quiet = m => { m.frustumCulled = false; m.userData.noShadow = true; return m; };

function merge(list) { const P = [], N = [], K = []; for (const [g0, m, k] of list) { const g = g0.index ? g0.toNonIndexed() : g0; if (m) g.applyMatrix4(m); P.push(...g.attributes.position.array); N.push(...g.attributes.normal.array); for (let i = 0; i < g.attributes.position.count; i++) K.push(k); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N), 3)); g.setAttribute('part', new THREE.BufferAttribute(new Float32Array(K), 1)); return g; }
const M = (x, y, z, rx = 0, ry = 0, rz = 0, s = 1) => new THREE.Matrix4().compose(V3(x, y, z), new THREE.Quaternion().setFromEuler(new THREE.Euler(rx, ry, rz)), V3(s, s, s)), lathe = (p, n) => new THREE.LatheGeometry(p.map(q => new THREE.Vector2(...q)), n);
/** six kinds of visitor, all one metre tall. part 0 cloth, 1 skin, 2 something that shines */
function kinds() {
  const robe = lathe([[.21, 0], [.20, .04], [.165, .25], [.125, .48], [.105, .60], [.09, .68], [.05, .735], [0, .75]], 26), slim = lathe([[.16, 0], [.15, .05], [.105, .35], [.085, .60], [.10, .70], [.06, .76], [0, .775]], 22), bell = lathe([[.30, 0], [.285, .05], [.20, .22], [.13, .42], [.09, .56], [.045, .62], [0, .63]], 28);
  const ball = (r, n = 14) => new THREE.SphereGeometry(r, n, Math.round(n * .7)), collar = r => new THREE.TorusGeometry(r, .018, 6, 22), sideways = M(0, .70, 0, Math.PI / 2), horn = (s, a) => { const c = new THREE.CatmullRomCurve3([V3(s * .03, .9, 0), V3(s * .09, 1.0, .01), V3(s * (.12 + a), 1.10, -.02), V3(s * (.10 + a * 1.5), 1.2, .01)]); return new THREE.TubeGeometry(c, 8, .009, 5); };
  return [
    merge([[robe.clone(), 0, 0], [ball(.082), M(0, .86, 0), 1], [collar(.075), sideways, 2]]),
    merge([[slim.clone(), 0, 0], [new THREE.TorusGeometry(.105, .020, 8, 28), M(0, .92, 0), 2], [ball(.035, 10), M(0, .92, 0), 2]]),
    merge([[robe.clone(), 0, 0], [ball(.072), M(0, .85, 0), 1], ...[-1, 1].flatMap(s => [.02, .07].map(a => [horn(s, a), M(0, -.02, 0), 2]))]),
    merge([[bell.clone(), 0, 0], ...[0, 1, 2, 3, 4].map(k => [ball(.052 - .006 * k, 10), M(.09 * Math.cos(k * 2.4) * (k ? 1 : 0), .72 + k * .055, .09 * Math.sin(k * 2.4) * (k ? 1 : 0)), 1])]),
    merge([[slim.clone(), 0, 0], [new THREE.ConeGeometry(.10, .34, 18), M(0, .95, -.02, -.12), 0], [ball(.060), M(0, .83, .025), 1]]),
    merge([[bell.clone(), 0, 0], [ball(.15, 18), M(0, .78, 0), 2]]),
  ];
}
let KINDS;
const DYE = ['#1f5f6a', '#6a2a4a', '#c8543a', '#e8dcc4', '#3a7a5a', '#8a5a9a', '#2f4a8a', '#d88a7a', '#5a8a9a', '#a83a4a', '#efe6d8', '#7aa890'], SHINE = ['#ffd9a0', '#a8e8ff', '#ffc0b0', '#c8ffd8', '#f0d0ff'], lin = h => new THREE.Color(h).toArray();       // three hands back linear
/** people standing about. list: [x, y, z (web), size, yaw, seated] */
export class Crowd {
  constructor(room, list, seed = 3) {
    KINDS ??= kinds(); const R = rng(seed), by = KINDS.map(() => []); list.forEach(p => by[Math.floor(R() * 6)].push(p)); this.group = new THREE.Group();
    const m = mat(room, /* glsl */`in vec3 position, normal, dye, shine; in float part; in vec4 at, how; out vec3 vN, vP, vC; out float vG, vH;
      void main(){ vec3 p = position; float t = uTime * (.7 + .5 * how.w) + how.w * 40., pl = atan(p.x, p.z); if(part < .5){ float k = 1. + .055 * sin(pl * 11. + how.w * 9.) * smoothstep(.62, .0, p.y); p.xz *= k; p.xz += vec2(sin(t * .9), cos(t * .7)) * .010 * (1. - p.y); } else p.y += .010 * sin(t * 1.1);
        p.y *= mix(1., .66, how.z); float calm = 1. - uHush; p.x += .035 * sin(t) * p.y * calm; p.z += .025 * sin(t * .8 + 2.) * p.y; float hop = uCheer * max(0., sin(uTime * (7. + 4. * how.w) + how.w * 60.)) * .16; p.y += hop * (1. - .6 * how.z);
        float c = cos(how.x), s = sin(how.x); mat3 r = mat3(c, 0., -s, 0., 1., 0., s, 0., c); vP = at.xyz + r * p * at.w * vec3(how.y, 1., how.y); vN = r * normal; vC = part > 1.5 ? shine : part > .5 ? mix(vec3(.62, .55, .48), dye, .35) : dye; vG = part > 1.5 ? 1. : 0.; vH = position.y; gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }`,
    /* glsl */`in vec3 vN, vP, vC; in float vG, vH; layout(location=0) out vec4 o; void main(){ vec3 N = normalize(vN), V = normalize(uEye - vP); if(dot(N, V) < 0.) N = -N; vec3 E = amb(N, 6.) * (.35 + .65 * smoothstep(-.05, .35, vH)); float f = pow(1. - max(dot(N, V), 0.), 3.); vec3 c = vC * E + amb(reflect(-V, N), 3.5) * (.03 + .35 * f) * .8 + vC * amb(-V, 5.) * f * .7; c += vG * min(uK[0] + uK[1], 1.) * vC * (.55 + .25 * sin(uTime + vP.x)) * (1. + 1.6 * uCheer) * (1. - .55 * uHush); o = vec4(enc(c), 1.); }`);
    by.forEach((L, k) => { if (!L.length) return; const g = new THREE.InstancedBufferGeometry(); for (const n of ['position', 'normal', 'part']) g.setAttribute(n, KINDS[k].attributes[n]); const at = [], how = [], dye = [], sh = []; for (const p of L) { at.push(p[0], p[1], p[2], p[3]); how.push(p[4], .85 + R() * .4, p[5] || 0, R()); dye.push(...lin(DYE[Math.floor(R() * DYE.length)])); sh.push(...lin(SHINE[Math.floor(R() * 5)])); } const I = (n, a, w) => g.setAttribute(n, new THREE.InstancedBufferAttribute(new Float32Array(a), w)); I('at', at, 4); I('how', how, 4); I('dye', dye, 3); I('shine', sh, 3); g.instanceCount = L.length; this.group.add(quiet(new THREE.Mesh(g, m))); }); room.scene.add(this.group);
  }
}
/** one visitor, two thousand gold leaves, the shape of a whale */
export class Shoal {
  constructor(room, n = 2600) {
    const g = new THREE.InstancedBufferGeometry(), R = rng(9); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-.5, 0, 0, 0, .5, .12, .5, 0, 0, 0, -.5, .12]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); const s = []; for (let i = 0; i < n; i++) s.push(Math.pow(R(), .85), R() * 6.2832, .55 + .45 * Math.pow(R(), .4), R()); g.setAttribute('seed', new THREE.InstancedBufferAttribute(new Float32Array(s), 4)); g.instanceCount = n;
    this.mesh = quiet(new THREE.Mesh(g, mat(room, /* glsl */`in vec3 position; in vec4 seed; out vec3 vN, vP; out float vS;
      vec3 way(float t){ return vec3(20. * sin(t), 32.5 + 3.2 * sin(t * 1.7 + 1.), -27. - 15. * cos(t)); }
      void main(){ float s = seed.x, sp = .11, L = 21., t = uTime * sp - s * L / 18.; vec3 c = way(t), f = normalize(way(t + .02) - way(t - .02)), r = normalize(cross(f, vec3(0., 1., 0.))), u = cross(r, f); float beat = sin(uTime * 1.1 - s * 5.) * s * s * 2.6; c += u * beat;
        float R = 2.9 * pow(max(sin(3.14159 * pow(s, .55)), 0.), .8) * (1. - .55 * s) + .10; float a = seed.y; vec2 e = vec2(cos(a), sin(a) * .82) * R * seed.z; if(s > .90){ float k = (s - .90) * 10.; e = vec2(cos(a) * (3.6 * sin(k * 2.6)), .12 * sin(a)); }
        if(seed.w > .93 && s < .5){ float k = fract(seed.w * 97.); float sd = seed.y > 3.14159 ? 1. : -1.; e = vec2(sd * (2.3 + k * 4.4), -1.2 - k * (1.2 + 1.3 * sin(uTime * 1.1))); c = way(uTime * sp - (.30 + k * .10 + .05 * fract(seed.w * 31.)) * L / 18.); }
        vec3 n = normalize(r * e.x + u * e.y + .001), q = c + r * e.x + u * e.y; float z = .34 + .22 * fract(seed.w * 53.); vec3 b = normalize(cross(n, f)); float fl = .35 * sin(uTime * 3. + seed.w * 60.); vN = normalize(n + b * fl); vP = q + (f * position.x * 1.7 + b * position.y + n * (position.z + position.y * fl)) * z; vS = seed.w; gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }`,
    /* glsl */`in vec3 vN, vP; in float vS; layout(location=0) out vec4 o; void main(){ vec3 N = normalize(vN), V = normalize(uEye - vP); if(dot(N, V) < 0.) N = -N; vec3 g = mix(vec3(1., .74, .34), vec3(.95, .90, .78), step(.7, fract(vS * 7.))); vec3 c = g * (amb(reflect(-V, N), 2.) * .9 + amb(N, 6.) * .35); o = vec4(enc(c), 1.); }`))); room.scene.add(this.mesh);
  }
}
/** slabs of pale stone in the shape of a person sitting down */
export class Giant {
  constructor(room, data, pos, scale, yaw, tint = '#d8e4dc') {
    const P = [], N = [], H = []; const S = data.slabs, dz = data.dz;
    for (const [z, loops] of S) for (const l of loops) { const pts = l.map(p => new THREE.Vector2(p[0], p[1])); if (THREE.ShapeUtils.area(pts) < 0) continue; const g = new THREE.ExtrudeGeometry(new THREE.Shape(pts), { depth: dz * .66, bevelEnabled: true, bevelThickness: dz * .10, bevelSize: dz * .10, bevelSegments: 1, curveSegments: 1 }); const q = g.index ? g.toNonIndexed() : g, a = q.attributes.position.array, n = q.attributes.normal.array; for (let i = 0; i < a.length; i += 3) { P.push(a[i], a[i + 2] + z, -a[i + 1]); N.push(n[i], n[i + 2], -n[i + 1]); H.push(z); } }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N), 3)); g.setAttribute('h', new THREE.BufferAttribute(new Float32Array(H), 1));
    this.u = { uAt: { value: new THREE.Vector4(pos.x, pos.y, pos.z, scale) }, uYaw: { value: yaw }, uLean: { value: 0 }, uTint: { value: new THREE.Color(tint) } };
    this.mesh = quiet(new THREE.Mesh(g, mat(room, /* glsl */`in vec3 position, normal; in float h; uniform vec4 uAt; uniform float uYaw, uLean; out vec3 vN, vP; out float vH; void main(){ vec3 p = position; float t = uTime * .55; float br = sin(t - h * 1.5); p.xz *= 1. + .014 * br * smoothstep(.2, .7, h); p.x += .010 * sin(uTime * .21 + h * 1.3) * h; p.z -= uLean * .22 * h * h; p.y -= uLean * .035 * h * h; p.y += .006 * br * h + uCheer * .012 * sin(uTime * 9. + h * 30.);
      float c = cos(uYaw), s = sin(uYaw); mat3 r = mat3(c, 0., -s, 0., 1., 0., s, 0., c); vP = uAt.xyz + r * p * uAt.w; vN = r * normal; vH = h; gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }`,
    /* glsl */`in vec3 vN, vP; in float vH; uniform vec3 uTint; layout(location=0) out vec4 o; void main(){ vec3 N = normalize(vN), V = normalize(uEye - vP); float side = 1. - abs(N.y); vec3 E = amb(N, 6.) * mix(.55, 1., side) * (.45 + .55 * smoothstep(0., .5, vH)); float f = pow(1. - max(dot(N, V), 0.), 4.); vec3 c = uTint * E + amb(reflect(-V, N), 4.) * (.03 + .25 * f); c += vec3(1., .72, .40) * (.05 + .5 * uCheer) * (1. - side) * .5 * step(N.y, 0.); o = vec4(enc(c), 1.); }`, this.u))); room.scene.add(this.mesh);
  }
}
/** the school visit. Birds are steered one at a time; `aim(i)` says where each would like to be */
export class Flock {
  constructor(n = 60) {
    this.n = n; const R = rng(21); this.p = Array.from({ length: n }, () => V3(R() * 4 - 2, 6 + R() * 3, R() * 4)); this.v = this.p.map(() => V3()); this.s = this.p.map(() => R()); this.flap = new Float32Array(n).fill(1); this.yaw = new Float32Array(n);
    const V = [], N = [], K = [], tri = (a, b, c, k) => { const n_ = b.clone().sub(a).cross(c.clone().sub(a)).normalize(); for (const q of [a, b, c]) { V.push(q.x, q.y, q.z); N.push(n_.x, n_.y, n_.z); K.push(k); } };
    const ring = [[0, .02, .52, 0], [0, .05, .36, .085], [0, .02, .12, .125], [0, 0, -.18, .085], [0, .01, -.42, .03]]; for (let i = 0; i < 4; i++) for (let j = 0; j < 7; j++) { const at = (k, q) => { const [x, y, z, r] = ring[k], a = 6.2832 * q / 7; return V3(x + r * Math.cos(a), y + r * Math.sin(a), z); }; tri(at(i, j), at(i + 1, j), at(i + 1, j + 1), 0); tri(at(i, j), at(i + 1, j + 1), at(i, j + 1), 0); }
    tri(V3(-.09, .01, -.68), V3(.09, .01, -.68), V3(0, .02, -.36), 0); tri(V3(0, .02, .60), V3(-.022, .03, .50), V3(.022, .03, .50), 3);
    for (const s of [-1, 1]) { const a = V3(s * .05, .06, .20), b = V3(s * .05, .06, -.14), c = V3(s * .38, .08, .20), d = V3(s * .36, .06, -.14), e = V3(s * .82, .05, -.10); tri(a, b, c, s); tri(b, d, c, s); tri(c, d, e, s * 2); }
    this.g = new THREE.InstancedBufferGeometry(); this.g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(V), 3)); this.g.setAttribute('normal', new THREE.BufferAttribute(new Float32Array(N), 3)); this.g.setAttribute('part', new THREE.BufferAttribute(new Float32Array(K), 1)); this.at = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.how = new THREE.InstancedBufferAttribute(new Float32Array(n * 4), 4); this.at.setUsage(THREE.DynamicDrawUsage); this.how.setUsage(THREE.DynamicDrawUsage); this.g.setAttribute('at', this.at); this.g.setAttribute('how', this.how); this.g.instanceCount = n; this.mats = new Map(); this.mesh = quiet(new THREE.Mesh(this.g)); this.size = .24; this.left = n; this.aim = i => this.p[i];
  }
  enter(room, aim, o = {}) {
    let m = this.mats.get(room); if (!m) this.mats.set(room, m = mat(room, /* glsl */`in vec3 position, normal; in float part; in vec4 at, how; out vec3 vN, vP; out float vK; void main(){ vec3 p = position, n = normal; float a = abs(part), sd = sign(part); float f = how.z; 
      if(a > .5 && a < 2.5){ float w = sin(how.w) * .95 * f; float fold = 1. - f; vec2 q = vec2(abs(p.x) - .05, 0.); float ang = w + .12; if(a > 1.5) ang += w * .5; p.x = sd * (.05 + q.x * cos(ang) * mix(1., .20, fold)); p.y += q.x * sin(ang) - fold * .03; p.z -= fold * q.x * .62; n = vec3(-sd * sin(ang), cos(ang), 0.); }
      float c = cos(how.x), s = sin(how.x), cp = cos(how.y), sp = sin(how.y); p = vec3(p.x, p.y * cp + p.z * sp, p.z * cp - p.y * sp); n = vec3(n.x, n.y * cp + n.z * sp, n.z * cp - n.y * sp); mat3 r = mat3(c, 0., -s, 0., 1., 0., s, 0., c); vP = at.xyz + r * p * at.w; vN = r * n; vK = part; gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }`,
    /* glsl */`in vec3 vN, vP; in float vK; layout(location=0) out vec4 o; void main(){ vec3 N = normalize(vN), V = normalize(uEye - vP); if(dot(N, V) < 0.) N = -N; vec3 a = abs(vK) > 2.5 ? vec3(.85, .42, .12) : vec3(.93, .92, .90); vec3 c = a * (amb(N, 6.) * .85 + amb(-V, 6.) * .25) + vec3(.02); o = vec4(enc(c), 1.); }`)); this.mesh.material = m; room.scene.add(this.mesh); this.aim = aim; this.size = o.size ?? .24; this.left = o.n ?? this.n; if (o.from) this.p.forEach((p, i) => { p.copy(o.from).add(V3((this.s[i] - .5) * 5, (this.s[(i * 7) % this.n] - .5) * 3, (this.s[(i * 13) % this.n] - .5) * 4)); this.v[i].set(0, 0, 0); }); if (o.now) { for (let k = 0; k < 90; k++) this.update(.05, k * .05); }
  }
  update(dt, t) {
    if (!this.mesh.parent) return; const A = this.at.array, H = this.how.array, d = V3(), q = V3(); this.g.instanceCount = this.left;
    for (let i = 0; i < this.left; i++) {
      const p = this.p[i], v = this.v[i], s = this.s[i], g = this.aim(i, t, q) || q; d.copy(g).sub(p); const L = d.length(), near = L < .09 && !g.air; if (near && v.length() < .8) { p.lerp(g, 1 - Math.exp(-dt * 9)); v.multiplyScalar(Math.exp(-dt * 9)); this.flap[i] += (0 - this.flap[i]) * Math.min(1, dt * 6); if (g.face !== undefined) { const e = ((g.face + .5 * Math.sin(t * .7 + s * 40) * Math.round(Math.sin(t * .31 + s * 90)) - this.yaw[i] + 9.42478) % 6.28319) - 3.14159; this.yaw[i] += e * Math.min(1, dt * 7); } H[i * 4 + 1] *= Math.exp(-dt * 8); }
      else { d.multiplyScalar(Math.min(1, 5.5 / Math.max(L, .01) * (.7 + .5 * s))); if (L < 1.2) d.multiplyScalar(.45 + .55 * L); d.x += .55 * Math.sin(t * 1.9 + s * 50) * Math.min(1, L); d.y += .45 * Math.sin(t * 2.3 + s * 80) * Math.min(1, L); d.z += .5 * Math.cos(t * 1.7 + s * 30) * Math.min(1, L); v.lerp(d.multiplyScalar(1.5), 1 - Math.exp(-dt * 3.2)); p.addScaledVector(v, dt); this.flap[i] += (1 - this.flap[i]) * Math.min(1, dt * 9); const y = Math.atan2(v.x, v.z), e = ((y - this.yaw[i] + 9.42478) % 6.28319) - 3.14159; this.yaw[i] += e * Math.min(1, dt * 8); H[i * 4 + 1] = lerp(H[i * 4 + 1], clamp(v.y * .22, -.7, .9), Math.min(1, dt * 6)); }
      A.set([p.x, p.y, p.z, this.size * (.85 + .3 * s)], i * 4); H[i * 4] = this.yaw[i]; H[i * 4 + 2] = this.flap[i]; H[i * 4 + 3] = t * (17 + 6 * s) + s * 40;
    }
    this.at.needsUpdate = this.how.needsUpdate = true;
  }
  leave() { this.mesh.removeFromParent(); }
}
/** a shaft of light you can see */
export class Beam {
  constructor(room, top, bottom, r0, r1, col) {
    const g = new THREE.CylinderGeometry(1, 1, 1, 64, 1, true); this.u = { uA: { value: top }, uB: { value: bottom }, uR: { value: new THREE.Vector2(r0, r1) }, uCol: { value: col } };
    this.mesh = quiet(new THREE.Mesh(g, mat(room, `in vec3 position; uniform vec3 uA, uB; uniform vec2 uR; out vec3 vP, vN; out float vH; void main(){ float h = .5 - position.y; vH = h; vec2 q = position.xz; vP = mix(uA, uB, h) + vec3(q.x, 0., q.y) * mix(uR.x, uR.y, h); vN = vec3(q.x, 0., q.y); gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }`,
    `in vec3 vP, vN; in float vH; uniform vec3 uCol; layout(location=0) out vec4 o; float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.), f.x), f.y); } void main(){ vec3 V = normalize(uEye - vP); vec3 v2 = normalize(vec3(V.x, 0., V.z)); float f = abs(dot(normalize(vN), v2)); float a = pow(f, 2.2) * smoothstep(0., .06, vH) * smoothstep(1., .72, vH) * (.75 + .5 * n2(vec2(atan(vN.x, vN.z) * 6., uTime * .15))); o = vec4(uCol * a * uK[0], 1.); }`, this.u, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }))); this.mesh.renderOrder = 60; room.scene.add(this.mesh);
  }
}
/** dust or snow in a box round the point being looked at */
export class Motes {
  constructor(room, n, box, o) {
    const g = new THREE.InstancedBufferGeometry(), R = rng(5); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 1, -1, 0, 1, 1, 0, -1, 1, 0]), 3)); g.setIndex([0, 1, 2, 0, 2, 3]); g.setAttribute('seed', new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: n * 4 }, R)), 4)); g.instanceCount = n; this.u = { uC: { value: V3() }, uBox: { value: V3(...box) }, uFall: { value: o.fall }, uSize: { value: o.size }, uCol: { value: o.col }, uAlpha: { value: 1 } };
    this.mesh = quiet(new THREE.Mesh(g, mat(room, `in vec3 position; in vec4 seed; uniform vec3 uC, uBox; uniform float uFall, uSize; out vec2 vQ; out float vA; void main(){ vec3 p = seed.xyz * uBox; float t = uTime; p.y -= t * uFall * (.6 + .8 * seed.w); p.x += sin(t * .5 + seed.w * 40.) * .4 + t * uFall * .25; p.z += cos(t * .4 + seed.x * 40.) * .3; p = mod(p - uC, uBox) - .5 * uBox + uC; vec3 e = abs(p - uC) / (uBox * .5); vA = smoothstep(1., .8, max(e.x, max(e.y, e.z))) * (.4 + .6 * seed.w); vQ = position.xy; vec4 v = viewMatrix * vec4(p, 1.); float s = max(uSize * (.6 + .8 * seed.y), -v.z * .0007); vA *= min(1., pow(uSize / s, 1.3) + .15); v.xy += position.xy * s; gl_Position = projectionMatrix * v; }`,
    `in vec2 vQ; in float vA; uniform vec3 uCol; uniform float uAlpha; layout(location=0) out vec4 o; void main(){ float a = smoothstep(1., .2, length(vQ)) * vA * uAlpha; o = vec4(uCol * a * (.3 + lum(amb(vec3(0., 1., 0.), 6.))), a); }`, this.u, { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending }))); this.mesh.renderOrder = 70; room.scene.add(this.mesh);
  }
}
