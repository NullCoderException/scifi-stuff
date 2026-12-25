// Spruces under snow. Each branch is a bent card wearing the photographed spray from tools/spray.py.
import { grab } from './load.js';
import * as THREE from 'three';
import { rng } from './noise.js';
import { share } from './world.js';
import { AIR, AIR_UNIFORMS } from './air.js';

const map = { value: null };
export async function loadTrees(renderer) {
  const r = await grab('assets/spray.webp');
  const t = new THREE.Texture(await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none' })); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); t.needsUpdate = true; map.value = t;
}

/** detail 2 is the one you stand next to, 0 the one on the far shore. Nine metres tall. */
export function spruce(seed, detail) {
  const r = rng(seed), P = [], N = [], U = [], A = [], I = [], H = 9, up = new THREE.Vector3(0, 1, 0);
  const V = (p, n, u, v, ao) => { P.push(p.x, p.y, p.z); N.push(n.x, n.y, n.z); U.push(u, v); A.push(ao); return P.length / 3 - 1; };
  // trunk; u<0 marks bark
  const seg = detail ? 9 : 5, tall = detail ? 8 : 2, wob = r() * 6;
  for (let j = 0; j <= tall; j++) for (let i = 0; i <= seg; i++) { const y = j / tall * H * .985, a = i / seg * Math.PI * 2, q = .155 * (1 - j / tall * .93) + (j ? 0 : .05), n = new THREE.Vector3(Math.cos(a), .05, Math.sin(a)); V(new THREE.Vector3(n.x * q + .03 * Math.sin(y * .7 + wob), y, n.z * q), n, -1 - i / seg, y, .32); }
  for (let j = 0; j < tall; j++) for (let i = 0; i < seg; i++) { const a = j * (seg + 1) + i; I.push(a, a + seg + 1, a + 1, a + 1, a + seg + 1, a + seg + 2); }
  // a branch: a strip along a curve that leaves the trunk, sags with its load, and turns up at the tip
  const card = (o, dir, L, W, sag, lift, droop, ao0, half, n) => {
    const side = new THREE.Vector3().crossVectors(up, dir).normalize(), first = P.length / 3, across = detail ? 2 : 1, v0 = half ? .5 : 0, flip = r() < .5, tw = (r() - .5) * .5;
    for (let j = 0; j <= n; j++) {
      const t = j / n, c = o.clone().addScaledVector(dir, L * t); c.y += L * (lift * t - sag * t * t + sag * .42 * t ** 4);
      const slope = lift - 2 * sag * t + 1.68 * sag * t ** 3, tan = dir.clone().addScaledVector(up, slope).normalize(), nor = new THREE.Vector3().crossVectors(tan, side).normalize(); if (nor.y < 0) nor.negate();
      for (let i = 0; i <= across; i++) {
        const k = i / across * 2 - 1, p = c.clone().addScaledVector(side, k * W * .5); p.y -= Math.abs(k) * droop * W * Math.sin(Math.min(1, t * 1.6) * Math.PI * .5) - k * tw * W * .3;
        const nn = nor.clone().addScaledVector(side, k * droop * .9).addScaledVector(dir, .25).normalize();
        V(p, nn, .015 + t * .97, v0 + .5 * (flip ? 1 - i / across : i / across), Math.min(1, ao0 + (1 - ao0) * t ** .8));
      }
    }
    const w = across + 1; for (let j = 0; j < n; j++) for (let i = 0; i < across; i++) { const a = first + j * w + i; I.push(a, a + w, a + 1, a + 1, a + w, a + w + 1); }
  };
  const step = [.62, .33, .29][detail], per = [5, 8, 7][detail]; let k = r() * 6;
  for (let y = .95; y < H - .25; y += step * (1.05 - .55 * y / H)) {
    const f = (y - .95) / (H - 1.2), R = (Math.pow(1 - f, .86) * 2.15 + .16) * (.90 + r() * .2), m = Math.max(4, Math.round(per * (1 - f * .35)));
    for (let i = 0; i < m; i++) {
      k += 2.399963; const L = R * (.72 + r() * .42), a = k + (r() - .5) * .5, dir = new THREE.Vector3(Math.cos(a), 0, Math.sin(a)), o = new THREE.Vector3(0, y + (r() - .5) * step, 0), old = 1 - f, lift = -.10 - .28 * old + .75 * f * f + (r() - .5) * .16, sag = .10 + .34 * old, load = r() < .62;
      const W = Math.min(L * .62, .95) * [1.35, 1.2, 1][detail], ao = .16 + .25 * f;
      card(o, dir, L, W, sag, lift, .30, ao, load, [2, 3, 4][detail]);
      if (detail === 2 && L > .7) for (const s of [-1, 1]) { // hung lower, seen between the others
        const b = a + s * (.42 + r() * .2), d2 = new THREE.Vector3(Math.cos(b), 0, Math.sin(b)), q = o.clone().addScaledVector(dir, L * .16); q.y += L * .16 * lift - .05 - r() * .06; card(q, d2, L * (.62 + r() * .16), W * .8, sag * 1.15, lift - .10, .34, ao * .9, !load, 3);
      }
    }
  }
  for (let i = 0; i < 3; i++) { const a = i * 2.1 + k, dir = new THREE.Vector3(Math.cos(a) * .22, 0, Math.sin(a) * .22); card(new THREE.Vector3(0, H - .75, 0), dir.normalize(), .30, .26, .2, 2.4, .1, .7, false, 2); }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aUv', new THREE.Float32BufferAttribute(U, 2)); g.setAttribute('aAo', new THREE.Float32BufferAttribute(A, 1)); g.setIndex(I); return g;
}

const VERT = /* glsl */`
${AIR}
attribute vec2 aUv; attribute float aAo;
centroid varying vec3 vPos,vN; centroid varying vec2 vUv; varying float vW,vAo; flat varying float vSeed;
void main(){ vec4 p=instanceMatrix*vec4(position,1.); vSeed=fract(instanceMatrix[3].x*.137+instanceMatrix[3].z*.219); float y=position.y;
  p.x+=sin(uTime*.7+vSeed*40.)*.0045*y*y*.5; p.y+=sin(uTime*1.3+vSeed*70.+position.x*2.+position.z*3.)*.010*length(position.xz);
  vPos=p.xyz; vN=normalize(mat3(instanceMatrix)*normal); vUv=aUv; vAo=aAo; gl_Position=projectionMatrix*viewMatrix*p; vW=gl_Position.w; }`;
const FRAG = /* glsl */`
${AIR}
centroid varying vec3 vPos,vN; centroid varying vec2 vUv; varying float vW,vAo; flat varying float vSeed; uniform sampler2D uSpray;
void main(){
  vec3 toP=vPos-uCam; float dist=length(toP); vec3 V=toP/dist, n=normalize(vN), alb; float a=1., under=0., snow=0.;
  if(vUv.x<-.5){ float b=vnoise(vec2(vUv.x*60.,vUv.y*9.)); alb=vec3(.105,.075,.058)*(.5+b); snow=smoothstep(.55,.8,vnoise(vPos.xz*9.+vPos.y*3.)-n.x*.35)*.8; }
  else { vec3 t=texture2D(uSpray,vUv).rgb; vec2 px=fwidth(vUv)*1024.; float lod=max(0.,log2(max(max(px.x,px.y),1e-3)));
    a=clamp((t.b*(1.+lod*.32)-mix(.42,.30,smoothstep(1.,3.5,lod)))/max(fwidth(t.b)*1.2,mix(.14,.34,smoothstep(1.,3.5,lod)))+.5,0.,1.); if(a<.04) discard;
    under=gl_FrontFacing?0.:1.; under=dot(n,V)>0.?1.:0.;
    float tone=t.r*t.r; float mid=1.-abs(fract(vUv.y*2.)-.5)*2.; float lie=vnoise(vPos.xz*2.3+vPos.y*1.1+vSeed*50.)*.9+mid*.55+max(vN.y,0.)*.35+smoothstep(1.,3.5,lod)*.10+t.r*.35;
    snow=max(t.g,smoothstep(1.10,1.38,lie+.22*smoothstep(4.5,8.,vPos.y+1.35)))*(1.-under*.30); alb=mix(vec3(.040,.085,.060),vec3(.075,.105,.050),vSeed)*(.5+1.1*tone); alb=mix(alb,vec3(.80,.86,.95)*(.62+.38*t.r),mix(smoothstep(.25,.75,snow),clamp(snow,0.,1.)*.8+.1,smoothstep(1.,3.,lod))); n=normalize(n+vec3((vnoise(vUv*70.)-.5)*smoothstep(4.,2.,lod),.25,(vnoise(vUv*70.+9.)-.5)*smoothstep(4.,2.,lod))*.5); if(under>.5) n=normalize(n*vec3(1.,-.35,1.)); }
  writeDepth(vW);
  float sh=dist<250.?shadow(vPos,normalize(vN+vec3(0.,.6,0.))*2.):1.; float ao=mix(.14,1.,vAo)*(1.-under*.35);
  vec3 amb=nightLight(alb,n,vPos,0.); vec3 col=amb*ao+(nightLight(alb,n,vPos,sh)-amb)*mix(.45,1.,vAo)+alb*lampLight(vPos,n)*(.4+.6*ao);
  float rim=pow(max(dot(V,ARCH_DIR),0.),3.); col+=ARCH_COL*alb*rim*(.35+.65*under)*.5*sh*vAo;       // light coming through
  float tau=airDepth(uCam.y+1.35,vPos.y+1.35,dist,abs(V.y),1.); col=mix(airGlow(normalize(vec3(V.x,max(V.y,0.),V.z))),col,exp(-tau));
  gl_FragColor=vec4(max(col,0.),a);
}`;

export const depthMaterial = () => new THREE.ShaderMaterial({ side: THREE.DoubleSide, uniforms: { uSpray: map },
  vertexShader: `attribute vec2 aUv; varying vec2 vUv; void main(){ vUv=aUv; gl_Position=projectionMatrix*modelViewMatrix*instanceMatrix*vec4(position,1.); }`,
  fragmentShader: `varying vec2 vUv; uniform sampler2D uSpray; void main(){ if(vUv.x>-.5&&texture2D(uSpray,vUv).b<.45) discard; 
#ifdef USE_REVERSED_DEPTH_BUFFER
    gl_FragColor=vec4(1.-gl_FragCoord.z,0.,0.,1.);
#else
    gl_FragColor=vec4(gl_FragCoord.z,0.,0.,1.);
#endif
  }` });

/** spots: [{m: Matrix4, d: metres from the clearing}] */
export function plant(spots, phone) {
  const g = new THREE.Group(), mat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, alphaToCoverage: true, uniforms: { ...share(...AIR_UNIFORMS), uSpray: map } }), depth = depthMaterial();
  const cut = phone ? [12, 50] : [24, 90], SECTORS = 8, shapes = [2, 2, 1, 1, 0, 0].map((detail, i) => spruce(40 + i * 7, detail)), bins = new Map();
  spots.forEach((s, i) => {
    const kind = (s.d < cut[0] ? 0 : s.d < cut[1] ? 1 : 2) * 2 + i % 2, e = s.m.elements, side = Math.floor((Math.atan2(e[14], e[12]) / (2 * Math.PI) + 0.5) * SECTORS) % SECTORS, key = kind * SECTORS + side;
    if (!bins.has(key)) bins.set(key, []); bins.get(key).push(s.m);
  });
  // one mesh for each shape and direction, so that the trees behind the camera are skipped
  for (const [key, b] of bins) { const m = new THREE.InstancedMesh(shapes[Math.floor(key / SECTORS)], mat, b.length); b.forEach((q, k) => m.setMatrixAt(k, q)); m.computeBoundingSphere(); m.userData.depth = depth; g.add(m); }
  return g;
}
