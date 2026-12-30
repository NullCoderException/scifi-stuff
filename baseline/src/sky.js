// The sky over the hill: stars, dawn, and the far side of the ring standing up over everything. And the cut through the hill itself.
import * as THREE from 'three';
import { ENC, GLSL, V3 } from './gl.js';
const N3 = /* glsl */`float n2(vec2 p){ vec2 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); return mix(mix(hash(i), hash(i + vec2(1, 0)), f.x), mix(hash(i + vec2(0, 1)), hash(i + 1.), f.x), f.y); } float fbm(vec2 p){ float a = .5, s = 0.; for(int i = 0; i < 5; i++){ s += a * n2(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 3.1; a *= .5; } return s; }`;
export class Sky {
  constructor() {
    this.u = { uEnc: ENC, uDawn: { value: 0 }, uTime: { value: 0 } }; const g = new THREE.SphereGeometry(1, 48, 32);
    this.mesh = new THREE.Mesh(g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, depthWrite: false, side: THREE.BackSide, uniforms: this.u, vertexShader: 'precision highp float; in vec3 position; uniform mat4 viewMatrix, projectionMatrix; out vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww; }',
      fragmentShader: GLSL + N3 + /* glsl */`in vec3 vD; layout(location=0) out vec4 o; uniform float uDawn, uTime;
      vec3 stars(vec2 q, float w){ vec3 c = vec3(0.); for(int k = 0; k < 3; k++){ float s = 26. * exp2(float(k) * .9); vec2 g = q * s, i = floor(g); float h = hash(i + float(k) * 37.); if(h > .80){ vec2 p = i + .2 + .6 * vec2(hash(i + 3.1), hash(i + 7.7)); float d = length(g - p), px = max(w * s, .012), r = max(px * 1.1, .045); float b = pow((h - .80) * 5., 5.) * 3.2 + .10; c += mix(vec3(1., .82, .62), vec3(.70, .84, 1.2), hash(i + 1.3)) * b * smoothstep(r, 0., d) * min(1., .003 / (r * r)); } } return c; }
      void main(){ vec3 d = normalize(vD); float h = d.y; vec2 q = vec2(d.x, d.y) / max(-d.z, .15); float w = length(fwidth(q));
        vec3 night = mix(vec3(.030, .050, .13), vec3(.006, .012, .045), smoothstep(-.05, .5, h)), dawn = mix(vec3(1.05, .50, .32), mix(vec3(.46, .36, .52), vec3(.10, .17, .40), smoothstep(.10, .55, h)), smoothstep(-.02, .20, h));
        dawn += vec3(1.2, .55, .22) * exp(-abs(h) * 14.) * smoothstep(1.2, -1.2, q.x) * .8; vec3 c = mix(night, dawn, uDawn);
        c += stars(q, w) * (1. - uDawn * .92) * smoothstep(-.02, .1, h); c += vec3(.10, .12, .22) * pow(fbm(q * 2.2 + vec2(0., q.x * .7)), 3.) * (1. - uDawn);
        // the ring: it rises out of one horizon and comes down behind the other
        float x = q.x + .52, y = q.y + .9; float R = length(vec2(x * .62, y * .30)); float band = abs(R - .60); float ww = .0040 + .019 * smoothstep(1.1, -.1, q.y); float aa = max(fwidth(R), .0008); float m = smoothstep(ww + aa, ww - aa, band) * smoothstep(-.02, .10, h);
        float along = atan(y * .30, x * .62), day = smoothstep(-.1, .25, sin(along * 3. + 1.2)); vec2 lq = vec2(along * 95., (R - .60) * 120.); float land = smoothstep(.46, .54, fbm(lq)), cl = smoothstep(.50, .72, fbm(lq * 2.3 + 9.)); vec3 g = mix(vec3(.075, .15, .27), mix(vec3(.15, .21, .13), vec3(.33, .29, .21), fbm(lq * 1.7 + 4.)), land); g = mix(g, vec3(.72, .76, .82), cl * .7); g *= .55 + .45 * smoothstep(1., .45, band / ww);
        float city = step(.86, n2(lq * 9.)) * land * (1. - day); vec3 ring = g * mix(.05, .62, day) + vec3(1., .72, .38) * city * .45; ring *= mix(1., .82, uDawn); c = mix(c, ring + c * uDawn * .45, m * .96); c += vec3(.25, .42, .75) * exp(-max(band - ww, 0.) * 190.) * .06 * smoothstep(0., .1, h) * (1. - m);
        c = mix(c, c * .75 + dawn * .10, smoothstep(.45, .75, fbm(vec2(q.x * 1.3 + uTime * .004, q.y * 6.))) * .5 * smoothstep(.5, .05, h)); o = vec4(enc(max(c, 0.)), 1.); }` }));
    this.mesh.frustumCulled = false; this.mesh.renderOrder = -10; this.mesh.userData.noShadow = true;
  }
}
/** the face of the cut: earth with the museum's outlines cut through it */
export function earth(L) {
  L.rooms.stairs = L.rooms.stairs.map(([x, y]) => [Math.max(x, -13.94), y]);       // the bedroom ends at -14: the two holes must not touch
  const g = L.ground, s = new THREE.Shape(); s.moveTo(g[0][0], -42); s.lineTo(g.at(-1)[0], -42); for (let i = g.length - 1; i >= 0; i--) s.lineTo(g[i][0], g[i][1] + .07); s.closePath(); const G = new THREE.Group(), all = Object.values(L.rooms); for (const r of all) s.holes.push(new THREE.Path(r.map(p => new THREE.Vector2(p[0], p[1])).reverse()));
  const u = { uEnc: ENC, uSky: { value: V3(.10, .13, .24) }, uTime: { value: 0 }, uGlow: { value: 1 } };
  const mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: u, vertexShader: 'precision highp float; in vec3 position; in vec2 rim; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; out vec3 vP; out vec2 vR; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; vR = rim; gl_Position = projectionMatrix * viewMatrix * w; }',
    fragmentShader: GLSL + N3 + /* glsl */`in vec3 vP; in vec2 vR; layout(location=0) out vec4 o; uniform vec3 uSky; uniform float uGlow;
    float top(float x){ float t = smoothstep(-95., 34., x), u = smoothstep(70., 125., x); return 80. + 17.2 * t - 9. * u; }
    void main(){ vec2 p = vP.xy; float w = length(fwidth(p));
      if(vR.x > .5){ float e = vR.y; vec3 c = mix(vec3(.62, .55, .45), vec3(.80, .74, .63), smoothstep(.0, .5, e)); c *= .92 + .16 * n2(p * 1.7); float j = abs(fract((p.x + p.y) * .42) - .5); c *= 1. - .35 * smoothstep(.02 + w, .0, j) * step(w, .3); o = vec4(enc(c * (uSky * 2.0 + vec3(.13, .10, .07) * uGlow)), 1.); return; }
      float d = top(p.x) - p.y, wob = fbm(p * .045) * 9. + fbm(p * .22) * 1.6; float s = d + wob - 4.5; vec3 c;
      float b = s / 7.; float i = floor(b), f = fract(b); vec3 A = vec3(.115, .072, .046), B = vec3(.20, .125, .072), C = vec3(.145, .125, .115), D = vec3(.24, .17, .11); float k = hash(vec2(i, 3.)); c = k < .25 ? A : k < .5 ? B : k < .75 ? C : D; float k2 = hash(vec2(i + 1., 3.)); vec3 c2 = k2 < .25 ? A : k2 < .5 ? B : k2 < .75 ? C : D; c = mix(c, c2, smoothstep(.96 - w * .3, 1., f));
      c *= .82 + .36 * fbm(vec2(p.x * .5, s * 3.)); c *= 1. - .30 * smoothstep(.10, .0, abs(f - .5) ) * hash(vec2(i, 9.)) ;
      // stones, with their own light and dark sides
      for(int q = 0; q < 3; q++){ float sc = q == 0 ? .28 : q == 1 ? .8 : 2.1; if(w * sc > .16) break; vec2 g = p * sc + float(q) * 17., ii = floor(g); float best = 9.; vec2 bd = vec2(0.); float bh = 0.; for(int a = -1; a <= 1; a++) for(int e = -1; e <= 1; e++){ vec2 n = ii + vec2(a, e); float h = hash(n + 5.); if(h > .24) continue; vec2 cc = n + .3 + .4 * vec2(hash(n + 1.), hash(n + 2.)); vec2 v = g - cc; float an = h * 18.; v = mat2(cos(an), -sin(an), sin(an), cos(an)) * v; v.y *= 1.5 + h; float r = pow(pow(abs(v.x), 2.6) + pow(abs(v.y), 2.6), .3846) / (.13 + .95 * h * h * 4.) * (1. + .13 * sin(atan(v.y, v.x) * 2. + h * 70.) + .05 * sin(atan(v.y, v.x) * 3. + h * 190.)); if(r < best){ best = r; bd = g - cc; bh = h; } }
        float aa = clamp(w * sc * 2.2, .02, 1.); float m = smoothstep(1. + aa, 1. - aa, best) * smoothstep(.16, .08, w * sc); vec3 st = mix(vec3(.24, .22, .21), vec3(.36, .30, .23), hash(vec2(bh * 90., 1.))) * (.72 + .55 * clamp(bd.y * 1.6, -.6, .8)); c = mix(c, st, m); c *= 1. - .35 * smoothstep(1.35, 1., best) * (1. - m) * smoothstep(.16, .08, w * sc); }
      // roots and dark soil under the snow
      float soil = smoothstep(4.2, 1.0, d + fbm(p * .5) * 2.); c = mix(c, vec3(.052, .034, .024), soil); float rt = abs(fbm(vec2(p.x * .55, p.y * .16)) - .5); c = mix(c, vec3(.17, .11, .07), smoothstep(.020, .008, rt) * smoothstep(8.5, 1., d) * .8);
      float snow = smoothstep(.75, .55, d + .3 * fbm(p * 1.3)); c = mix(c, vec3(.80, .84, .92), snow);
      c *= exp(-max(d - 40., 0.) * .010); o = vec4(enc(c * (uSky * 2.2 + vec3(.085, .06, .04) * uGlow)), 1.); }` });
  // the stair is a crooked tunnel: earth behind it, so no sky shows round its edges
  { const q = L.rooms.stairs, up = q.slice(q.length / 2).reverse(), dn = q.slice(0, q.length / 2), sh = new THREE.Shape([...dn.map(p => new THREE.Vector2(p[0] + 2, p[1] - 4)), ...up.reverse().map(p => new THREE.Vector2(p[0] - 3, Math.min(p[1] + 8, 95.2 - Math.max(0, 24 - p[0]) * .12)))]), m = new THREE.Mesh(new THREE.ShapeGeometry(sh), new THREE.MeshBasicMaterial({ color: 0x16141a })); m.position.z = -9; G.add(m); }
  // under the shelter's floor, for when the hill is seen from above and the stair is dark
  { const m = G.lid = new THREE.Mesh(new THREE.PlaneGeometry(17, 14), new THREE.MeshBasicMaterial({ color: 0x0b0a0c, side: THREE.DoubleSide })); m.rotation.x = -Math.PI / 2; m.position.set(24.5, 96.95, -6.9); m.visible = false; G.add(m); }
  // marks the holes. A wall seen edge-on can beat the earth in front of it by a rounding error and show as a bright thread; this stops it
  G.holes = new THREE.Scene(); for (const q of Object.values(L.rooms)) { const m = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(q.map(p => new THREE.Vector2(p[0], p[1])))), new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false, depthTest: false, stencilWrite: true, stencilRef: 1, stencilZPass: THREE.ReplaceStencilOp })); m.position.z = .16; G.holes.add(m); }
  // before a room has arrived, its hole in the hill is only dark
  G.blind = {}; for (const [n, q] of Object.entries(L.rooms)) { const m = G.blind[n] = new THREE.Mesh(new THREE.ShapeGeometry(new THREE.Shape(q.map(p => new THREE.Vector2(p[0], p[1])))), new THREE.MeshBasicMaterial({ color: 0x05060a })); m.position.z = .10; G.add(m); }
  const geo = new THREE.ShapeGeometry(s, 1); geo.setAttribute('rim', new THREE.BufferAttribute(new Float32Array(geo.attributes.position.count * 2), 2)); const face = new THREE.Mesh(geo, mat); face.position.z = .16; G.add(face);
  for (const [name, r] of Object.entries(L.rooms)) {        // a dressed stone edge round every room
    const T = name === 'hall' ? 1.3 : name === 'stairs' ? .32 : .8, n = r.length; let area = 0; for (let i = 0; i < n; i++) { const a = r[i], b = r[(i + 1) % n]; area += a[0] * b[1] - b[0] * a[1]; } const sg = area > 0 ? 1 : -1, out = i => { const a = r[(i - 1 + n) % n], b = r[i], c = r[(i + 1) % n]; let x1 = b[1] - a[1], y1 = a[0] - b[0], x2 = c[1] - b[1], y2 = b[0] - c[0]; const l1 = Math.hypot(x1, y1) || 1, l2 = Math.hypot(x2, y2) || 1; let x = x1 / l1 + x2 / l2, y = y1 / l1 + y2 / l2; const l = Math.hypot(x, y) || 1; x /= l; y /= l; const k = Math.min(1.5, 1 / Math.max(.5, x * x1 / l1 + y * y1 / l1)); return [b[0] + x * T * k * sg, b[1] + y * T * k * sg]; };
    const P = [], R = [], I = []; for (let i = 0; i < n; i++) { const a = r[i], b = out(i); P.push(a[0], a[1], .16, a[0], a[1], .5, b[0], b[1], .5, b[0], b[1], .16); R.push(1, 0, 1, 0, 1, 1, 1, 1); const j = (i + 1) % n; for (let k = 0; k < 3; k++) I.push(i * 4 + k, j * 4 + k, i * 4 + k + 1, j * 4 + k, j * 4 + k + 1, i * 4 + k + 1); }
    const e = new THREE.BufferGeometry(); e.setAttribute('position', new THREE.BufferAttribute(new Float32Array(P), 3)); e.setAttribute('rim', new THREE.BufferAttribute(new Float32Array(R), 2)); e.setIndex(I); G.add(new THREE.Mesh(e, mat));
  }
  return { group: G, u };
}
