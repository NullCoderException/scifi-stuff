// Shared GPU pieces: material textures, the one surface shader, reflection probes, the lamp's shadow.
import * as THREE from 'three';
export const V3 = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, smooth = (a, b, x) => { const t = clamp((x - a) / (b - a)); return t * t * (3 - 2 * t); };
export const NLAY = 3, NGLOW = 12;

export async function bitmap(url) { const r = await fetch(url); if (!r.ok) throw Error(`${r.status} ${url}`); return createImageBitmap(await r.blob(), { imageOrientation: 'flipY', colorSpaceConversion: 'none', premultiplyAlpha: 'none' }); }
export async function image(url, { mips = false, aniso = 1 } = {}) {
  const t = new THREE.Texture(await bitmap(url)); t.flipY = false; t.generateMipmaps = mips; t.minFilter = mips ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.magFilter = THREE.LinearFilter; t.colorSpace = THREE.NoColorSpace; t.anisotropy = aniso; t.needsUpdate = true;
  t.onUpdate = () => { t.image.close?.(); t.onUpdate = null; }; return t;
}
/** every material's textures as two layered textures */
export async function materials(renderer, base, small, tick) {
  const list = await fetch(base + 'materials.json').then(r => r.json()), n = list.length, size = small ? 512 : 1024, gl = renderer.getContext(), out = { list };
  for (const k of ['a', 'n']) {
    const tex = new THREE.DataArrayTexture(null, size, size, n); tex.format = THREE.RGBAFormat; tex.type = THREE.UnsignedByteType; tex.wrapS = tex.wrapT = THREE.RepeatWrapping; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.magFilter = THREE.LinearFilter; tex.anisotropy = small ? 4 : 12; tex.generateMipmaps = false; if (k === 'a') tex.colorSpace = THREE.SRGBColorSpace;
    const h = gl.createTexture(), levels = Math.log2(size) + 1; gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, h); gl.texStorage3D(gl.TEXTURE_2D_ARRAY, levels, k === 'a' ? gl.SRGB8_ALPHA8 : gl.RGBA8, size, size, n);
    await Promise.all(list.map(async (_, i) => {
      let b = await bitmap(`${base}${i}_${k}.webp`); if (small) b = await createImageBitmap(b, { resizeWidth: size, resizeHeight: size, resizeQuality: 'high' });
      gl.activeTexture(gl.TEXTURE0); gl.bindTexture(gl.TEXTURE_2D_ARRAY, h); gl.pixelStorei(gl.UNPACK_FLIP_Y_WEBGL, false); gl.pixelStorei(gl.UNPACK_PREMULTIPLY_ALPHA_WEBGL, false); gl.pixelStorei(gl.UNPACK_ALIGNMENT, 4); gl.pixelStorei(gl.UNPACK_COLORSPACE_CONVERSION_WEBGL, gl.NONE); gl.texSubImage3D(gl.TEXTURE_2D_ARRAY, 0, 0, 0, i, size, size, 1, gl.RGBA, gl.UNSIGNED_BYTE, b); b.close(); tick?.();
    }));
    gl.bindTexture(gl.TEXTURE_2D_ARRAY, h); gl.generateMipmap(gl.TEXTURE_2D_ARRAY); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MIN_FILTER, gl.LINEAR_MIPMAP_LINEAR); gl.texParameteri(gl.TEXTURE_2D_ARRAY, gl.TEXTURE_MAG_FILTER, gl.LINEAR);
    const af = gl.getExtension('EXT_texture_filter_anisotropic'); if (af) gl.texParameterf(gl.TEXTURE_2D_ARRAY, af.TEXTURE_MAX_ANISOTROPY_EXT, tex.anisotropy); renderer.resetState();
    const p = renderer.properties.get(tex); p.__webglTexture = h; p.__webglInit = true; p.__version = tex.version = 1; out[k] = tex;
  }
  return out;
}
export const GLSL = /* glsl */`
precision highp float; precision highp int; precision highp sampler2DArray; precision highp samplerCube;
#define NLAY ${NLAY}
#define NGLOW ${NGLOW}
#define PI 3.14159265
vec3 unlog(vec3 e, float m){ return exp2((e - 1.) * 11.) * m * step(.002, e); }
float lum(vec3 c){ return dot(c, vec3(.2126, .7152, .0722)); }
float hash(vec2 p){ vec3 q = fract(vec3(p.xyx) * .1031); q += dot(q, q.yzx + 33.33); return fract((q.x + q.y) * q.z); }
float ign(vec2 p){ return fract(52.9829189 * fract(dot(p, vec2(.06711056, .00583715)))); }
`;
const VERT = /* glsl */`${GLSL}
in vec3 position; in vec2 nor, uv; in float mat; in vec3 tint;
#ifdef LM
in vec2 uv1; out vec2 vUv1;
#endif
#ifdef VL
in vec3 lit0, lit1, lit2; out vec3 vLit0, vLit1, vLit2;
#endif
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform vec4 uSway; uniform float uTime;
out vec3 vP, vN, vTint; out vec2 vUv; flat out int vMat;
void main(){
  vec2 o = nor * 2. - 1.; vec3 n = vec3(o, 1. - abs(o.x) - abs(o.y)); if(n.z < 0.) n.xy = (1. - abs(n.yx)) * vec2(n.x >= 0. ? 1. : -1., n.y >= 0. ? 1. : -1.);
  n = vec3(n.x, n.z, -n.y); vec4 w = modelMatrix * vec4(position, 1.);
  vP = w.xyz; vN = mat3(modelMatrix) * n; vUv = uv; vTint = tint; vMat = int(mat + .5);
#ifdef LM
  vUv1 = uv1;
#endif
#ifdef VL
  vLit0 = lit0; vLit1 = lit1; vLit2 = lit2;
#endif
  gl_Position = projectionMatrix * viewMatrix * w;
}`;
const FRAG = /* glsl */`${GLSL}
in vec3 vP, vN, vTint; in vec2 vUv; flat in int vMat; layout(location=0) out vec4 o;
#ifdef LM
in vec2 vUv1; uniform sampler2D uLm0, uLm1, uLm2;
#endif
#ifdef VL
in vec3 vLit0, vLit1, vLit2;
#endif
uniform vec3 uLmS;                                   // scale of each layer's map
uniform sampler2DArray uAlb, uNrm; uniform vec2 uMat[32];
uniform float uK[NLAY], uK2[NLAY]; uniform vec4 uWave[NLAY]; uniform vec2 uWaveF[NLAY];  // a layer goes from uK2 (behind the front) to uK (ahead of it)
uniform vec2 uGlow[NGLOW]; uniform float uFlick, uTime, uDyn, uExtra;
uniform samplerCube uP0[NLAY], uP1[NLAY]; uniform vec3 uPPos[2], uPLo[2], uPHi[2];
uniform vec3 uLampP, uLampC, uEye; uniform samplerCube uShadow; uniform float uShadowOn;
uniform sampler2D uRefl; uniform vec4 uReflOn; uniform vec2 uRes; uniform float uClip; uniform vec4 uFog; uniform vec3 uWet;
float kAt(int i, vec3 p){ float c = dot(p, uWave[i].xyz); return mix(uK[i], uK2[i], smoothstep(0., uWave[i].w, uWaveF[i].x - c)); }
vec3 box(vec3 p, vec3 r, int k){ vec3 a = (uPHi[k] - p) / r, b = (uPLo[k] - p) / r, m = max(a, b); return p + r * max(0., min(min(m.x, m.y), m.z)) - uPPos[k]; }
vec3 probe(vec3 p, vec3 r, float lod, vec3 k, float w){
  vec3 c = vec3(0.), r0 = lod > 4.5 ? r : box(p, r, 0), r1 = lod > 4.5 ? r : box(p, r, 1);
  if(w < .999){ c += (textureLod(uP0[0], r0, lod).rgb * k.x + textureLod(uP0[1], r0, lod).rgb * k.y + textureLod(uP0[2], r0, lod).rgb * k.z) * (1. - w); }
  if(w > .001){ c += (textureLod(uP1[0], r1, lod).rgb * k.x + textureLod(uP1[1], r1, lod).rgb * k.y + textureLod(uP1[2], r1, lod).rgb * k.z) * w; }
  return c; }
float ggx(float nh, float a){ float d = nh * nh * (a * a - 1.) + 1.; return a * a / (PI * d * d); }
void main(){
  if(uClip > -900. && vP.y < uClip) discard;
  vec3 k = vec3(kAt(0, vP), kAt(1, vP), kAt(2, vP));
  if(vMat >= 128){ vec2 g = uGlow[vMat - 128]; vec3 t = pow(vTint, vec3(2.2)); int l = int(g.y); vec3 v = normalize(uEye - vP); o = vec4(t * g.x * (l == 0 ? k.x : l == 1 ? k.y : k.z) * mix(.55, 1., abs(dot(normalize(vN), v))), 1.); return; }
  vec2 m = uMat[vMat]; vec2 st = vUv / m.x; vec4 al = texture(uAlb, vec3(st, float(vMat))); vec3 nr = texture(uNrm, vec3(st, float(vMat))).rgb;
  vec3 V = normalize(uEye - vP), N = normalize(vN); if(!gl_FrontFacing) N = -N; vec3 Ng = N;
  vec3 dx = dFdx(vP), dy = dFdy(vP); vec2 du = dFdx(vUv), dv = dFdy(vUv); vec3 p1 = cross(dy, N), p2 = cross(N, dx), Tn = p1 * du.x + p2 * dv.x, Bn = p1 * du.y + p2 * dv.y; float iv = inversesqrt(max(max(dot(Tn, Tn), dot(Bn, Bn)), 1e-20));
  vec2 nm = nr.xy * 2. - 1.; N = normalize(Tn * iv * nm.x + Bn * iv * nm.y + N * sqrt(max(.05, 1. - dot(nm, nm)))); if(dot(N, V) < .02) N = normalize(N + V * (.03 - dot(N, V)));
  vec3 alb = al.rgb * pow(vTint, vec3(2.2)); float rough = nr.z, metal = m.y; if(uDyn < .5) { float wet = uWet.x * smoothstep(.75, 1., Ng.y); rough = mix(rough, uWet.y, wet); alb *= 1. - .35 * wet; }
  // screen-space spread of the normal widens the highlight instead of sparkling
  vec3 nx = dFdx(N), ny = dFdy(N); float vr = min(.18, .5 * (dot(nx, nx) + dot(ny, ny))); float a = sqrt(rough * rough * rough * rough + vr); rough = sqrt(a);
  float d0 = distance(vP, uPPos[0]), d1 = distance(vP, uPPos[1]), w = smoothstep(.35, .65, d0 / (d0 + d1 + 1e-4));
  vec3 iN = probe(vP, N, 6., k, w), iG = probe(vP, Ng, 6., k, w), E;
#ifdef LM
  E = unlog(texture(uLm0, vUv1).rgb, uLmS.x) * k.x;
#ifdef LAY2
  E += unlog(texture(uLm1, vUv1).rgb, uLmS.y) * k.y;
#endif
#ifdef LAY3
  E += unlog(texture(uLm2, vUv1).rgb, uLmS.z) * k.z;
#endif
#elif defined(VL)
  E = unlog(vLit0, uLmS.x) * k.x + unlog(vLit1, uLmS.y) * k.y + unlog(vLit2, uLmS.z) * k.z;
#else
  E = iG;
#endif
  float occ = clamp(lum(E) / (lum(iG) + 1e-4), 0., 1.6);
  E *= clamp((iN + 1e-4) / (iG + 1e-4), .55, 1.6);
  vec3 F0 = mix(vec3(.04), alb, metal), Rr = reflect(-V, N); float nv = max(dot(N, V), .001);
  vec3 F = F0 + (max(vec3(1. - rough), F0) - F0) * pow(1. - nv, 5.);
  vec3 spec = probe(vP, mix(Rr, N, rough * rough), rough * 6., k, w) * mix(1., occ, .85);
  if(uReflOn.x > .5 && abs(vP.y - uReflOn.y) < .03 && Ng.y > .98){ vec2 s = gl_FragCoord.xy / uRes; vec2 off = N.xz * uReflOn.z; float dist = distance(uEye, vP); vec3 rf = textureLod(uRefl, vec2(s.x + off.x / (1. + .15 * dist), s.y + off.y / (1. + .15 * dist)), clamp(rough * uReflOn.w, 0., 6.)).rgb; spec = mix(rf, spec, smoothstep(.45, .75, rough)); }
  vec3 c = alb * (1. - metal) * E + spec * F;
  // the lamp in your hand
  vec3 L = uLampP - vP; float d2 = dot(L, L), d = sqrt(d2);
  if(uLampC.r > 0. && d < 40.){ L /= d; float nl = dot(N, L), sh = 1.;
    if(uShadowOn > .5 && d > .25){ vec3 t1 = normalize(cross(L, vec3(.3, 1., .1))), t2 = cross(L, t1); float s = 0., bias = .02 + .012 * d * (1.2 - abs(dot(Ng, L))), ph = ign(gl_FragCoord.xy) * 6.283; for(int i = 0; i < 6; i++){ float q = float(i) * 1.0472 + ph, rr = (.012 + .010 * float(i & 1)) * d * .55; s += step(d - bias, texture(uShadow, -(L * d) + (t1 * cos(q) + t2 * sin(q)) * rr).r); } sh = s / 6.; }
    vec3 H = normalize(L + V); float nh = max(dot(N, H), 0.), vh = max(dot(V, H), 0.), g = .5 / mix(2. * max(nl, 0.) * nv, max(nl, 0.) + nv, a) ;
    vec3 Fl = F0 + (1. - F0) * pow(1. - vh, 5.); float at = 1. / (d2 + .03) * smoothstep(40., 20., d);
    c += uLampC * at * sh * max(nl, 0.) * (alb * (1. - metal) / PI + min(ggx(nh, max(a, .02)) * g, 40.) * Fl) + alb * uLampC * .012 / (1.5 + d2) * (1. - metal); }
  float df = distance(uEye, vP); c = mix(c, uFog.rgb, 1. - exp(-df * uFog.w));
  o = vec4(max(c, 0.), 1.);
}`;
const SHADOWF = /* glsl */`${GLSL} in vec3 vP; uniform vec3 uLampP; layout(location=0) out vec4 o; void main(){ o = vec4(distance(vP, uLampP)); }`;
const SHADOWV = /* glsl */`${GLSL} in vec3 position; uniform mat4 modelMatrix, viewMatrix, projectionMatrix; out vec3 vP; void main(){ vec4 w = modelMatrix * vec4(position, 1.); vP = w.xyz; gl_Position = projectionMatrix * viewMatrix * w; }`;

export function surface(kind, shared, own = {}, defs = {}) {
  return new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: VERT, fragmentShader: FRAG, defines: { ...(kind ? { [kind]: 1 } : {}), ...defs }, uniforms: { ...shared, ...own }, side: THREE.DoubleSide });
}
export const fsq = (() => { const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array([-1, -1, 0, 3, -1, 0, -1, 3, 0]), 3)); const cam = new THREE.Camera(), m = new THREE.Mesh(g); m.frustumCulled = false; const sc = new THREE.Scene(); sc.add(m); return (r, mat, target, face = 0, level = 0) => { m.material = mat; r.setRenderTarget(target, face, level); r.render(sc, cam); }; })();
export const pass = (frag, uniforms, extra = {}) => new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, depthTest: false, depthWrite: false, vertexShader: 'precision highp float; in vec3 position; out vec2 vUv; void main(){ vUv = position.xy * .5 + .5; gl_Position = vec4(position.xy, 0., 1.); }', fragmentShader: GLSL + 'in vec2 vUv; layout(location=0) out vec4 o;\n' + frag, uniforms, ...extra });

// ---- probes: equirectangular pictures from Cycles, blurred by roughness into a cube's mip levels
const PROBE = pass(`uniform sampler2D uT; uniform float uS, uR; uniform mat3 uF;
vec3 env(vec3 d, float l){ vec2 u = vec2(atan(d.x, -d.z) / 6.2831853 + .5, asin(clamp(d.y, -1., 1.)) / PI + .5); return unlog(textureLod(uT, u, l).rgb, uS); }
void main(){ vec3 N = normalize(uF * vec3(vUv * 2. - 1., 1.)); if(uR < .01){ o = vec4(env(N, 0.), 1.); return; }
  vec3 T = normalize(abs(N.y) < .9 ? cross(N, vec3(0, 1, 0)) : cross(N, vec3(1, 0, 0))), B = cross(N, T); vec3 c = vec3(0.); float ws = 0., a = uR * uR; const int n = 96;
  for(int i = 0; i < n; i++){ float u = (float(i) + .5) / float(n), ph = float(i) * 2.39996323, ct, st;
    if(uR > .95){ ct = sqrt(1. - u); st = sqrt(u); vec3 L = T * cos(ph) * st + B * sin(ph) * st + N * ct; c += min(env(L, 5.), vec3(60.)); ws += 1.; }
    else { ct = sqrt((1. - u) / (1. + (a * a - 1.) * u)); st = sqrt(1. - ct * ct); vec3 H = T * cos(ph) * st + B * sin(ph) * st + N * ct, L = 2. * dot(N, H) * H - N; float nl = dot(N, L); if(nl > 0.){ c += min(env(L, 1. + 4. * uR), vec3(120.)) * nl; ws += nl; } } }
  o = vec4(c / max(ws, 1e-4), 1.); }`, { uT: { value: null }, uS: { value: 1 }, uR: { value: 0 }, uF: { value: new THREE.Matrix3() } });
const FACES = [[0, 0, -1, 0, -1, 0, 1, 0, 0], [0, 0, 1, 0, -1, 0, -1, 0, 0], [1, 0, 0, 0, 0, 1, 0, 1, 0], [1, 0, 0, 0, 0, -1, 0, -1, 0], [1, 0, 0, 0, -1, 0, 0, 0, 1], [-1, 0, 0, 0, -1, 0, 0, 0, -1]];
export function probeCube(renderer, tex, scale, size = 128) {
  const levels = 7, rt = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, format: THREE.RGBAFormat, generateMipmaps: false, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter, depthBuffer: false }); rt.texture.mipmaps = Array.from({ length: levels }, () => ({}));
  tex.generateMipmaps = true; tex.minFilter = THREE.LinearMipmapLinearFilter; tex.wrapS = THREE.RepeatWrapping; tex.needsUpdate = true;
  PROBE.uniforms.uT.value = tex; PROBE.uniforms.uS.value = scale;
  for (let l = 0; l < levels; l++) for (let f = 0; f < 6; f++) { const m = FACES[f]; PROBE.uniforms.uF.value.set(m[0], m[3], m[6], m[1], m[4], m[7], m[2], m[5], m[8]); PROBE.uniforms.uR.value = l / 6; fsq(renderer, PROBE, rt, f, l); }
  renderer.setRenderTarget(null); return rt;
}
export function blackCube() { const d = new Uint8Array(4), t = new THREE.CubeTexture(Array.from({ length: 6 }, () => { const x = new THREE.DataTexture(d, 1, 1); x.needsUpdate = true; return x; })); t.needsUpdate = true; return t; }
export class LampShadow {
  constructor(size) { this.rt = new THREE.WebGLCubeRenderTarget(size, { type: THREE.HalfFloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter, generateMipmaps: false }); this.cam = new THREE.CubeCamera(.05, 22, this.rt); this.u = { uLampP: { value: V3() } }; this.mat = new THREE.RawShaderMaterial({ glslVersion: THREE.GLSL3, vertexShader: SHADOWV, fragmentShader: SHADOWF, uniforms: this.u, side: THREE.DoubleSide }); }
  render(renderer, scene, p) { this.u.uLampP.value.copy(p); this.cam.position.copy(p); this.cam.updateMatrixWorld(); const o = scene.overrideMaterial, c = renderer.getClearColor(new THREE.Color()), a = renderer.getClearAlpha(); scene.overrideMaterial = this.mat; renderer.setClearColor(new THREE.Color(1000, 1000, 1000), 1); const hid = []; scene.traverse(q => { if (q.userData.noShadow && q.visible) { hid.push(q); q.visible = false; } }); this.cam.update(renderer, scene); hid.forEach(q => q.visible = true); scene.overrideMaterial = o; renderer.setClearColor(c, a); }
}
