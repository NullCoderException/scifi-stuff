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
// Edges are averaged over four samples. One very bright sample would drown a dark bar in front of it, so each sample is squeezed
// before the average (enc) and stretched again after it (dec). ENC is 0 where a picture is not multisampled, such as the mirror.
export const ENC = { value: 1.5 };
export const GLSL = /* glsl */`
precision highp float; precision highp int; precision highp sampler2DArray; precision highp samplerCube;
#define NLAY ${NLAY}
#define NGLOW ${NGLOW}
#define PI 3.14159265
vec3 unlog(vec3 e, float m){ e = clamp(e, 0., 1.); return exp2((e - 1.) * 11.) * m * step(.002, e); }
uniform float uEnc; vec3 enc(vec3 c){ return c / (1. + uEnc * max(c.r, max(c.g, c.b))); } vec3 dec(vec3 c){ return c / max(1. - uEnc * max(c.r, max(c.g, c.b)), .003); }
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
in vec3 lit0, lit1, lit2; centroid out vec3 vLit0, vLit1, vLit2;
#endif
uniform mat4 modelMatrix, viewMatrix, projectionMatrix; uniform vec4 uSway; uniform float uTime, uCut;
out vec3 vP, vN, vTint; out vec2 vUv; flat out int vMat;
void main(){
  vec2 o = nor * 2. - 1.; vec3 n = vec3(o, 1. - abs(o.x) - abs(o.y)); if(n.z < 0.) n.xy = (1. - abs(n.yx)) * vec2(n.x >= 0. ? 1. : -1., n.y >= 0. ? 1. : -1.);
  n = vec3(n.x, n.z, -n.y); vec4 w = modelMatrix * vec4(position, 1.); w.z = min(w.z, uCut);       // nothing may stick out of the face of the hill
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
centroid in vec3 vLit0, vLit1, vLit2;
#endif
uniform vec3 uLmS;                                   // scale of each layer's map
uniform sampler2DArray uAlb, uNrm; uniform vec2 uMat[32];
uniform float uK[NLAY], uK2[NLAY]; uniform vec4 uWave[NLAY]; uniform vec2 uWaveF[NLAY];  // a layer goes from uK2 (behind the front) to uK (ahead of it)
uniform vec3 uGlow[NGLOW]; uniform vec4 uWater; uniform vec3 uAbsorb; uniform vec4 uCaus; uniform float uFlick, uTime, uDyn, uExtra;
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
// caustics: light bent by the ripples, thrown on whatever is near
float caus(vec2 p, float t){ mat3 m = mat3(-2., -1., 2., 3., -2., 1., 1., 2., 2.); vec3 a = vec3(p, t) * m * .2, b = a * m * .4, c = b * m * .3; float d = min(min(length(.5 - fract(a)), length(.5 - fract(b))), length(.5 - fract(c))); return pow(d, 7.) * 25.; }
vec3 water(vec3 c, vec3 p){ if(uWater.y < .5 || p.y > uWater.x || uEye.y < uWater.x) return c; float d = distance(uEye, p) * (uWater.x - p.y) / max(uEye.y - p.y, .01) ; return c * exp(-d * uAbsorb) + uWater.z * vec3(.05, .28, .27) * (1. - exp(-d * .10)) * kAt(0, p); }
vec3 seen(vec3 c, vec3 p){ c = water(c, p); return mix(c, uFog.rgb * kAt(0, mix(uEye, p, .6)), 1. - exp(-distance(uEye, p) * uFog.w)); }
/** glowing faces: 1 a lit room behind a window, 2 the ship's far windows, 3 the wall of cells, 4 daylight through a doorway */
vec3 glowface(vec3 t, vec3 g, vec3 V, vec3 N){
  int ty = int(g.z + .5); vec2 fw = fwidth(vUv);
  if(ty == 1){ float h = hash(floor(vTint.rg * 251.) + floor(vP.xz * .37) + floor(vP.y * .3) * 7.), h2 = fract(h * 17.31), h3 = fract(h * 91.7);
    vec3 dx = dFdx(vP), dy = dFdy(vP); vec2 du = dFdx(vUv), dv = dFdy(vUv); float D = du.x * dv.y - du.y * dv.x; vec3 T = normalize((dx * dv.y - dy * du.y) / (abs(D) < 1e-12 ? 1e-12 : D)), B = vec3(0., 1., 0.);
    vec3 r = vec3(dot(-V, T), dot(-V, B), max(dot(-V, -N), .03)), q = vec3(vUv.x, mod(vUv.y, 3.4), 0.), lo = vec3(-1.7, 0., 0.), hi = vec3(1.7, 2.75, 2.2 + 1.6 * h2);
    vec3 a = (hi - q) / r, b = (lo - q) / r, m = max(a, b); float s = min(min(m.x, m.y), m.z); vec3 e = q + r * s; vec3 lamp = vec3((h - .5) * 1.4, 2.15, 1.2); float L = 1. / (.35 + dot(e - lamp, e - lamp));
    vec3 pap = mix(vec3(.9, .62, .38), h3 < .25 ? vec3(.55, .66, .52) : h3 < .5 ? vec3(.85, .5, .42) : h3 < .75 ? vec3(.62, .60, .72) : vec3(.95, .85, .62), .75); vec3 w = m.z <= min(m.x, m.y) + 1e-4 ? pap * (.85 + .15 * step(.5, fract(e.x * 4.))) : m.y < m.x ? (r.y < 0. ? vec3(.34, .20, .11) : vec3(.95, .9, .8)) : pap * .8;
    if(m.z <= min(m.x, m.y) + 1e-4){ vec2 p1 = abs(e.xy - vec2((h2 - .5) * 1.6, 1.62)); w = mix(w, vec3(.16, .13, .12) + .3 * vec3(h, h2, h3), step(p1.x, .32) * step(p1.y, .22)); w = mix(w, vec3(.30, .17, .09), step(e.y, .78 + .5 * step(.6, h)) * step(abs(e.x + (h - .5) * 1.8), .52)); }
    float ds = length(cross(lamp - q, normalize(r))); vec3 c = w * L * 2.6 + vec3(1., .72, .40) * (smoothstep(.20, .15, ds) * 9. * step(dot(lamp - q, normalize(r)), s * length(r)) + .012 / (ds * ds + .02));
    float cu = .5 + .5 * sin(vUv.x * 46. + sin(vUv.y * 3.) * .6), hang = smoothstep(.02, -.02, abs(vUv.x) * 0. + (.30 + .22 * h2) - abs(vUv.x)); if(h3 > .35) c = mix(c, vec3(.75, .42, .24) * (.35 + .45 * cu) * (.4 + h), hang * .92);
    float far = smoothstep(.02, .12, max(fw.x, fw.y)); return t * mix(c, vec3(1., .72, .45) * .85 * (.5 + h), far) * .62; }
  if(ty == 2){ vec2 c = floor(vUv), f = fract(vUv); float h = hash(c + 3.), on = step(.46, h) * (.35 + 1.3 * fract(h * 37.)), aa = clamp(1.4 * max(fw.x, fw.y), 0., 1.); vec2 e = smoothstep(vec2(.16, .22), vec2(.24, .30), f) * smoothstep(vec2(.84, .78), vec2(.76, .70), f); vec3 cc = mix(vec3(1.05, .80, .52), vec3(.95, 1., 1.08), step(.88, fract(h * 91.))); return t * mix(cc * on * e.x * e.y * 2.2, vec3(1., .8, .55) * .55 * (.55 + .9 * hash(floor(vUv / vec2(9., 1.)))), aa); }
  if(ty == 3){ vec2 c = vec2(mod(floor(vUv.x), 240.), floor(vUv.y)), f = fract(vUv); float h = hash(c + 11.), h2 = fract(h * 57.3), on = step(.06, h) * (h2 < .3 ? .2 : h2 < .6 ? .5 : h2 < .9 ? 1. : 2.2), aa = smoothstep(.10, .9, max(fw.x, fw.y)); vec2 e = smoothstep(vec2(.02), vec2(.07, .10), f) * smoothstep(vec2(.98), vec2(.93, .90), f); vec3 am = mix(vec3(1., .52, .16), vec3(1., .70, .34), fract(h * 13.7));
    float fil = smoothstep(.035, .012, abs(f.x - .5 - .05 * sin(h * 40.))) * smoothstep(.26, .30, f.y) * smoothstep(.72, .66, f.y); vec3 n = am * on * (e.x * e.y * (.10 + .20 * (1. - f.y)) + fil * 6.) + vec3(.035, .022, .010) * (1. - e.x * e.y);
    return mix(n, vec3(1., .60, .24) * .30 * (.72 + .56 * hash(floor(vUv / 3.))), aa); }
  if(ty == 4){ return mix(t, vec3(lum(t)), .45) * (.22 + .55 * exp(-max(vP.y - .1, 0.) * .55) + .10 * sin(vP.y * 1.9 + 1.)); }
  if(ty == 5){ vec2 q = vec2(vP.x + vP.z * .6, vP.y); float h = clamp(vP.y / 23., 0., 1.); vec3 c = mix(vec3(.46, .60, .74), vec3(.12, .29, .60), smoothstep(.0, .8, h)); vec2 p = q * vec2(.07, .13) + vec2(uTime * .012, 0.); float n = 0., a = .5; for(int i = 0; i < 5; i++){ vec2 e = floor(p), f = fract(p); f = f * f * (3. - 2. * f); n += a * mix(mix(hash(e), hash(e + vec2(1, 0)), f.x), mix(hash(e + vec2(0, 1)), hash(e + 1.), f.x), f.y); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 4.; a *= .5; } c = mix(c, vec3(.95, .92, .88), smoothstep(.46, .70, n) * .85); return c * .8; }
  if(ty == 6){ vec2 q = fract(vP.xy * vec2(.0, .0)); float h = clamp((vP.y - 5.) / 14., 0., 1.); return t * mix(1.15, .82, h); }
  return t * mix(.55, 1., abs(dot(N, V))); }
float ggx(float nh, float a){ float d = nh * nh * (a * a - 1.) + 1.; return a * a / (PI * d * d); }
void main(){
  if(uClip > -900. && vP.y < uClip) discard;
  vec3 k = vec3(kAt(0, vP), kAt(1, vP), kAt(2, vP));
  if(vMat >= 128){ vec3 g = uGlow[vMat - 128]; int l = int(g.y); vec3 V = normalize(uEye - vP), N = normalize(vN); vec3 c = glowface(pow(clamp(vTint, 0., 1.), vec3(2.2)), g, V, N) * g.x * (l == 0 ? k.x : l == 1 ? k.y : k.z); o = vec4(enc(max(seen(c, vP), 0.)), 1.); return; }
  vec2 m = uMat[vMat]; vec2 st = vUv / m.x; vec4 al = texture(uAlb, vec3(st, float(vMat))); vec3 nr = texture(uNrm, vec3(st, float(vMat))).rgb;
  vec3 V = normalize(uEye - vP), N = normalize(vN); if(!gl_FrontFacing) N = -N; vec3 Ng = N;
  vec3 dx = dFdx(vP), dy = dFdy(vP); vec2 du = dFdx(vUv), dv = dFdy(vUv); vec3 p1 = cross(dy, N), p2 = cross(N, dx), Tn = p1 * du.x + p2 * dv.x, Bn = p1 * du.y + p2 * dv.y; float iv = inversesqrt(max(max(dot(Tn, Tn), dot(Bn, Bn)), 1e-20));
  vec2 nm = nr.xy * 2. - 1.; N = normalize(Tn * iv * nm.x + Bn * iv * nm.y + N * sqrt(max(.05, 1. - dot(nm, nm)))); if(dot(N, V) < .02) N = normalize(N + V * (.03 - dot(N, V)));
  vec3 alb = al.rgb * pow(clamp(vTint, 0., 1.), vec3(2.2)); float rough = nr.z, metal = m.y; if(uDyn < .5) { float wet = uWet.x * smoothstep(.75, 1., Ng.y); rough = mix(rough, uWet.y, wet); alb *= 1. - .35 * wet; }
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
  if(uCaus.x > 0.){ float ds = abs(vP.y - uWater.x); vec2 cp = abs(Ng.y) > .6 ? vP.xz : vec2(vP.x + vP.z, vP.y * .6); E *= 1. + uCaus.x * (caus(cp * uCaus.y, uTime * .55) - .32) * exp(-ds * uCaus.z); }
  vec3 F0 = mix(vec3(.04), alb, metal), Rr = reflect(-V, N); float nv = max(dot(N, V), .001);
  vec3 F = F0 + (max(vec3(1. - rough), F0) - F0) * pow(1. - nv, 5.);
  vec3 spec = probe(vP, mix(Rr, N, rough * rough), rough * 6., k, w) * mix(1., occ, .85);
  if(uReflOn.x > .5 && abs(vP.y - uReflOn.y) < .16 && Ng.y > .9){ vec2 s = gl_FragCoord.xy / uRes; vec2 off = N.xz * uReflOn.z; float dist = distance(uEye, vP); vec3 rf = textureLod(uRefl, vec2(s.x + off.x / (1. + .15 * dist), s.y + off.y / (1. + .15 * dist)), clamp(rough * uReflOn.w, 0., 6.)).rgb; spec = mix(rf, spec, max(smoothstep(.45, .75, rough), smoothstep(.02, .16, abs(vP.y - uReflOn.y)))); }
  vec3 c = alb * (1. - metal) * E + spec * F;
  // the lamp in your hand
  vec3 L = uLampP - vP; float d2 = dot(L, L), d = sqrt(d2);
  if(uLampC.r > 0. && d < 40.){ L /= d; float nl = dot(N, L), sh = 1.;
    if(uShadowOn > .5 && d > .25){ vec3 t1 = normalize(cross(L, vec3(.3, 1., .1))), t2 = cross(L, t1); float s = 0., bias = .02 + .012 * d * (1.2 - abs(dot(Ng, L))), ph = ign(gl_FragCoord.xy) * 6.283; for(int i = 0; i < 6; i++){ float q = float(i) * 1.0472 + ph, rr = (.012 + .010 * float(i & 1)) * d * .55; s += step(d - bias, texture(uShadow, -(L * d) + (t1 * cos(q) + t2 * sin(q)) * rr).r); } sh = s / 6.; }
    vec3 H = normalize(L + V); float nh = max(dot(N, H), 0.), vh = max(dot(V, H), 0.), g = .5 / mix(2. * max(nl, 0.) * nv, max(nl, 0.) + nv, a) ;
    vec3 Fl = F0 + (1. - F0) * pow(1. - vh, 5.); float at = 1. / (d2 + .03) * smoothstep(40., 20., d);
    c += uLampC * at * sh * max(nl, 0.) * (alb * (1. - metal) / PI + min(ggx(nh, max(a, .02)) * g, 40.) * Fl) + alb * uLampC * .012 / (1.5 + d2) * (1. - metal); }
  o = vec4(enc(max(seen(c, vP), 0.)), 1.);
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
