// Small things in the air: dust, falling leaves, and thousands of boats.
import * as THREE from 'three';
import { ENC, GLSL, V3 } from './gl.js';
const rnd = (() => { let s = 7; return () => { s = (s * 16807) % 2147483647; return s / 2147483647; }; })(), hide = m => { m.frustumCulled = false; m.userData.noShadow = m.userData.noMirror = true; return m; };
const VH = 'precision highp float; in vec3 position; uniform mat4 viewMatrix, projectionMatrix; uniform float uTime, uPx; uniform vec3 uEye, uLampP, uLampC;';
export class Dust {
  constructor(shared, n = 1400, B = 7) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(Array.from({ length: n * 3 }, () => rnd() * B)), 3)); this.u = { uEnc: ENC, uTime: shared.uTime, uEye: shared.uEye, uLampP: shared.uLampP, uLampC: shared.uLampC, uPx: { value: 900 }, uAmb: { value: V3(.02, .015, .01) } };
    this.mesh = hide(new THREE.Points(g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: this.u, vertexShader: VH + `uniform vec3 uAmb; out vec3 vC; void main(){ vec3 p = position + vec3(sin(uTime * .11 + position.y * 2.), -uTime * .035, cos(uTime * .09 + position.x * 2.)) * vec3(.5, 1., .5); p = mod(p - uEye, ${B.toFixed(1)}) - ${(B / 2).toFixed(2)}; float d = length(p); p += uEye; vec3 l = p - uLampP; vC = (uAmb + uLampC * .010 / (dot(l, l) + .08)) * smoothstep(${(B / 2).toFixed(2)}, 1.2, d) * smoothstep(.25, .7, d); gl_Position = projectionMatrix * viewMatrix * vec4(p, 1.); gl_PointSize = clamp(uPx * .0035 / gl_Position.w, 1., 5.); }`, fragmentShader: GLSL + 'in vec3 vC; layout(location=0) out vec4 o; void main(){ float r = length(gl_PointCoord - .5); o = vec4(enc(vC * smoothstep(.5, .1, r)), 1.); }' }))); this.mesh.renderOrder = 80;
  }
}
export class Leaves {
  constructor(shared, room, n = 420) {
    const q = new THREE.PlaneGeometry(.075, .055), g = new THREE.InstancedBufferGeometry(); g.index = q.index; g.setAttribute('position', q.attributes.position); g.setAttribute('uv', q.attributes.uv); g.setAttribute('seed', new THREE.InstancedBufferAttribute(new Float32Array(Array.from({ length: n * 4 }, rnd)), 4)); g.instanceCount = n;
    this.u = { ...room.u, uEnc: ENC, uTime: shared.uTime, uEye: shared.uEye, uLampP: shared.uLampP, uLampC: shared.uLampC };
    this.mesh = hide(new THREE.Mesh(g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, side: THREE.DoubleSide, uniforms: this.u, vertexShader: VH + /* glsl */`in vec2 uv; in vec4 seed; out vec3 vP, vC, vN; out vec2 vU; 
      void main(){ vec3 B = vec3(16., 6.5, 24.), p = seed.xyz * B; float t = uTime * (.45 + .3 * seed.w) + seed.w * 60.; p.y -= t; p.x += sin(t * 1.7 + seed.x * 9.) * .35; p.z += cos(t * 1.3 + seed.y * 9.) * .3; vec3 c = vec3(uEye.x, 0., uEye.z - 8.); p.xz = mod(p.xz - c.xz + B.xz * .5, B.xz) - B.xz * .5 + c.xz; p.y = mod(p.y, B.y) + .02;
        vec3 a = vec3(t * 3.1 + seed.x * 6., t * 1.2 + seed.y * 6., t * 2.2); mat3 X = mat3(1,0,0, 0,cos(a.x),-sin(a.x), 0,sin(a.x),cos(a.x)), Y = mat3(cos(a.y),0,sin(a.y), 0,1,0, -sin(a.y),0,cos(a.y)); mat3 M = Y * X; vN = M * vec3(0., 0., 1.); vP = p + M * position * (.7 + .6 * seed.w); vU = uv; vC = mix(vec3(.62, .30, .04), vec3(.45, .07, .03), step(.55, seed.z)) * (.6 + .7 * seed.x); gl_Position = projectionMatrix * viewMatrix * vec4(vP, 1.); }`,
      fragmentShader: GLSL + /* glsl */`in vec3 vP, vC, vN; in vec2 vU; layout(location=0) out vec4 o; uniform vec3 uLampP, uLampC; uniform float uK[NLAY], uK2[NLAY]; uniform vec4 uWave[NLAY]; uniform vec2 uWaveF[NLAY]; uniform samplerCube uP0[NLAY];
      float kAt(int i, vec3 p){ return mix(uK[i], uK2[i], smoothstep(0., uWave[i].w, uWaveF[i].x - dot(p, uWave[i].xyz))); }
      void main(){ vec2 q = vU * 2. - 1.; if(abs(q.y) > (1. - q.x * q.x) * .95) discard; vec3 N = normalize(vN); vec3 E = textureLod(uP0[0], N, 6.).rgb * kAt(0, vP) + textureLod(uP0[1], N, 6.).rgb * kAt(1, vP) + textureLod(uP0[2], N, 6.).rgb * kAt(2, vP); vec3 l = uLampP - vP; float d2 = dot(l, l); E += uLampC * (.35 + .65 * abs(dot(N, l) / sqrt(d2))) / (d2 + .05) / PI; E = E / (1. + .25 * E); o = vec4(enc(vC * E * 1.2), 1.); }` })));
  }
}
/** specks of boats; each lights its own lamp when the wave reaches it. pts: [x,y,z,when] in web axes */
export class Fleet {
  constructor(pts, o = {}) {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pts.flatMap(p => p.slice(0, 3))), 3)); g.setAttribute('at', new THREE.BufferAttribute(new Float32Array(pts.map(p => p[3])), 1));
    this.u = { uEnc: ENC, uTime: { value: 0 }, uT: { value: -1 }, uPx: { value: 900 }, uSize: { value: o.size ?? .06 }, uSun: { value: o.sun ?? V3(.5, .46, .4) }, uGlowK: { value: 1 }, uEye: { value: V3() } };
    this.mesh = hide(new THREE.Points(g, new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: this.u, vertexShader: `precision highp float; in vec3 position; in float at; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform float uTime, uT, uPx, uSize, uGlowK; uniform vec3 uSun; out vec3 vC; out float vL; void main(){ float h = fract(sin(dot(position, vec3(12.9, 78.2, 37.7))) * 43758.5); vec3 p = position + vec3(sin(uTime * .3 + h * 40.), cos(uTime * .24 + h * 70.), 0.) * uSize * .8; gl_Position = projectionMatrix * viewMatrix * modelMatrix * vec4(p, 1.); float px = uPx * uSize / gl_Position.w; float on = smoothstep(at, at + .5, uT) * step(.0, uT); on *= .92 + .08 * sin(uTime * 7. + h * 90.); float s = max(px, 1.6); vC = uSun * min(1., px * px / 2.6) * (.5 + h); vL = on * uGlowK * (.7 + .8 * h); gl_PointSize = max(s, on > .01 ? clamp(px * 3.4, 4., 46.) : 0.); vL *= clamp(px * 1.5, .18, 1.); }`,
      fragmentShader: GLSL + 'in vec3 vC; in float vL; layout(location=0) out vec4 o; void main(){ float r = length(gl_PointCoord - .5) * 2.; vec3 c = vL > .01 ? vec3(1., .56, .22) * vL * (exp(-r * r * 40.) * 26. + .5 * exp(-r * r * 6.)) * smoothstep(1., .7, r) : vC * smoothstep(1., .5, r); o = vec4(enc(c), 1.); }' }))); this.mesh.renderOrder = 70;
  }
}
export { rnd };
