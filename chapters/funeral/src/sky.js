// Everything past the glass: stars, the planet, its air, the sun.
import * as THREE from 'three';
import { ENC, GLSL, V3 } from './gl.js';
export class Sky {
  constructor() {
    this.u = { uEnc: ENC, uPl: { value: new THREE.Vector4(0, -1, 0, .5) }, uSunD: { value: V3(1, 0, 0) }, uSpin: { value: 0 }, uStars: { value: 1 }, uBright: { value: 1 }, uTown: { value: 1 } };
    this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, depthWrite: false, side: THREE.BackSide, uniforms: this.u, vertexShader: 'precision highp float; in vec3 position; uniform mat4 viewMatrix, projectionMatrix; out vec3 vD; void main(){ vD = position; vec4 p = projectionMatrix * vec4(mat3(viewMatrix) * position, 1.); gl_Position = p.xyww; }',
      fragmentShader: GLSL + /* glsl */`in vec3 vD; layout(location=0) out vec4 o; uniform vec4 uPl; uniform vec3 uSunD; uniform float uSpin, uStars, uBright, uTown;
      float n3(vec3 p){ vec3 i = floor(p), f = fract(p); f = f * f * (3. - 2. * f); vec2 e = vec2(37., 17.) * i.z + i.xy; return mix(mix(mix(hash(e), hash(e + vec2(1, 0)), f.x), mix(hash(e + vec2(0, 1)), hash(e + 1.), f.x), f.y), mix(mix(hash(e + vec2(37, 17)), hash(e + vec2(38, 17)), f.x), mix(hash(e + vec2(37, 18)), hash(e + vec2(38, 18)), f.x), f.y), f.z); }
      float fbm(vec3 p, int n){ float a = .5, s = 0.; for(int i = 0; i < n; i++){ s += a * n3(p); p = p * 2.03 + 7.1; a *= .5; } return s; }
      vec3 stars(vec3 d){ vec3 c = vec3(0.); vec3 a = abs(d); vec2 q; float f; if(a.x > a.y && a.x > a.z){ q = d.yz / a.x; f = d.x > 0. ? 1. : 2.; } else if(a.y > a.z){ q = d.xz / a.y; f = d.y > 0. ? 3. : 4.; } else { q = d.xy / a.z; f = d.z > 0. ? 5. : 6.; }
        for(int l = 0; l < 2; l++){ float s = l == 0 ? 70. : 190.; vec2 g = q * s + f * 97., i = floor(g), r = fract(g) - .5; float h = hash(i), h2 = hash(i + 31.), w = max(fwidth(g.x) * .9, .05); vec2 of = (vec2(h2, fract(h2 * 71.)) - .5) * .6; float m = pow(h, l == 0 ? 26. : 14.) * (l == 0 ? 5. : 1.2); c += mix(vec3(1., .82, .66), vec3(.72, .84, 1.), fract(h2 * 13.)) * m * smoothstep(w, 0., length(r - of)) * min(1., .012 / (w * w)) * 3.; }
        float band = exp(-pow(dot(d, normalize(vec3(.35, .8, .48))) * 3.2, 2.)); c += band * (.012 + .05 * pow(fbm(d * 6., 4), 3.)) * vec3(.62, .70, 1.); return c * .5; }
      void main(){ vec3 d = normalize(vD); vec3 C = normalize(uPl.xyz); float sr = sin(uPl.w), b = dot(d, C), h2 = 1. - b * b, r2 = sr * sr; vec3 c = vec3(0.);
        float thick = sr * .035; bool hit = b > 0. && h2 < r2;
        if(hit){ float t = b - sqrt(r2 - h2); vec3 n = normalize(d * t - C), s = n; float cs = cos(uSpin), sn = sin(uSpin); s.xz = mat2(cs, -sn, sn, cs) * s.xz;
          float day = dot(n, uSunD), mu = max(dot(n, -d), 0.); float px = fwidth(h2) / r2; int oc = px < .002 ? 7 : 5;
          float land = fbm(s * 2.6 + 3., oc) + .22 * fbm(s * 9., 4) - .60, dry = fbm(s * 5. + 9., 3); vec3 g = mix(mix(vec3(.05, .10, .035), vec3(.26, .19, .10), smoothstep(.40, .62, dry)), vec3(.7, .74, .78), smoothstep(.72, .86, abs(s.y) + .12 * dry)); vec3 sea = vec3(.010, .035, .075); float ln = smoothstep(-.012, .012, land); vec3 al = mix(sea, g, ln);
          vec3 cq = s * 3.4 + vec3(0., 0., uSpin * .7); float cl = smoothstep(.50, .74, fbm(cq + 1.6 * fbm(cq * 1.3 + 5., 4), oc)); al = mix(al, vec3(.82), cl * .92);
          float lit = smoothstep(-.10, .28, day); vec3 warm = mix(vec3(1.3, .45, .16), vec3(1.), smoothstep(-.02, .30, day)); c = al * lit * warm * 2.2; vec3 hv = normalize(uSunD - d); c += (1. - ln) * (1. - cl) * pow(max(dot(n, hv), 0.), 90.) * 2.4 * lit * warm;
          float air = pow(1. - mu, 3.2); c = mix(c, vec3(.26, .50, 1.) * 1.5 * lit * warm, clamp(air * .92 + .07, 0., 1.));
          vec3 town = normalize(vec3(-.55, .28, .79)); float q = acos(clamp(dot(n, town), -1., 1.)); c += uTown * vec3(1., .66, .30) * step(.62, hash(floor(n.xy * 900.))) * exp(-q * q * 9000.) * (1. - lit) * 1.5;
        } else { float e = (sqrt(h2) - sr) / thick; if(b > 0. && e < 9.){ vec3 n = normalize(d - C * b); float day = dot(n, uSunD); vec3 warm = mix(vec3(1.4, .42, .14), vec3(.34, .60, 1.), smoothstep(-.05, .42, day)); c += warm * smoothstep(-.22, .35, day) * exp(-e * 1.7) * 2.4 * smoothstep(9., 4., e); c += warm * smoothstep(-.1, .5, day) * exp(-e * .55) * .10 * smoothstep(9., 4., e); } c += stars(d) * uStars * (1. - .0 * r2); 
          float sd = acos(clamp(dot(d, uSunD), -1., 1.)); c += vec3(1., .93, .82) * (smoothstep(.0052, .0046, sd) * 900. + .02 / (sd * sd * 60. + .02) ); }
        o = vec4(enc(c * uBright), 1.); }` });
    this.mesh = new THREE.Mesh(new THREE.BoxGeometry(2, 2, 2), this.mat); this.mesh.frustumCulled = false; this.mesh.renderOrder = 50; this.mesh.userData.noShadow = true;
  }
  /** c: direction to the planet's centre, half: its angular radius, s: direction to the sun (web axes) */
  set(c, half, s, o = {}) { this.u.uPl.value.set(c.x, c.y, c.z, half); this.u.uSunD.value.copy(s).normalize(); this.u.uSpin.value = o.spin ?? .4; this.u.uStars.value = o.stars ?? 1; this.u.uBright.value = o.bright ?? 1; this.u.uTown.value = o.town ?? 0; }
}
/** the top of the water: ripples, the reflected room, see-through where you look down */
export class Water {
  constructor(shared, room, z, half, len) {
    this.u = { ...room.u, uEnc: ENC, uTime: shared.uTime, uEye: shared.uEye, uRefl: shared.uRefl, uRes: shared.uRes, uLampP: shared.uLampP, uLampC: shared.uLampC, uZ: { value: z }, uCalm: { value: 1 } };
    this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: this.u, vertexShader: 'precision highp float; in vec3 position; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; out vec3 vP; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }',
      fragmentShader: GLSL + /* glsl */`in vec3 vP; layout(location=0) out vec4 o; uniform float uTime, uCalm; uniform vec3 uEye, uLampP, uLampC; uniform sampler2D uRefl; uniform vec2 uRes;
      vec2 rip(vec2 p){ vec2 g = vec2(0.); float a = .010; mat2 r = mat2(.8, .6, -.6, .8); vec2 q = p * .9; for(int i = 0; i < 5; i++){ float w = uTime * (.35 + .12 * float(i)); g += a * vec2(cos(q.x + w + sin(q.y * .7 + w * .6)), cos(q.y * 1.1 - w * .8 + sin(q.x * .8))); q = r * q * 1.83 + 1.7; a *= .74; } return g; }
      void main(){ vec3 d = uEye - vP; float L = length(d); vec3 V = d / L; vec2 g = rip(vP.xz) * uCalm; vec3 N = normalize(vec3(g.x, 1., g.y)); float F = .02 + .98 * pow(1. - max(dot(N, V), 0.), 5.); vec2 s = gl_FragCoord.xy / uRes; float at = 1. / (1. + .06 * L); vec3 c = textureLod(uRefl, clamp(s + vec2(g.x, g.y * 1.6) * 2.2 * at, .002, .998), clamp(L * .02, 0., 2.)).rgb;
        vec3 l = uLampP - vP; float d2 = dot(l, l); l /= sqrt(d2); vec3 h = normalize(l + V); float sp = pow(max(dot(N, h), 0.), 700.) * 60. / (d2 + .2); c = c * F + uLampC * sp * .05; o = vec4(c * F / (F + uEnc * max(c.r, max(c.g, c.b)) + 1e-4), F); }` });
    const g = new THREE.PlaneGeometry(half * 2, len); g.rotateX(-Math.PI / 2); this.mesh = new THREE.Mesh(g, this.mat); this.mesh.position.set(0, z, -len / 2); this.mesh.userData.noShadow = this.mesh.userData.noMirror = true; this.mesh.renderOrder = 60;
  }
}
