// Everything beyond the ring, one layer per scale. Each layer keeps its own units and its own
// origin so that 32-bit GPUs never see a number they can't hold.
import * as THREE from 'three';
import { rng, GLSL_NOISE } from './noise.js';
import { ribbons } from './ribbons.js';
import { inflate } from './cabin.js';
import { G, share, windowed, smooth, basisFromAxis, SUN_POS, SUN_DIR, HOLE_POS, HOLE_RS, HOLE_AXIS, GAL_AXIS, LY, RING_R, AU } from './world.js';

const ADD = { transparent: true, depthWrite: false, blending: THREE.AdditiveBlending };
const starColor = (t) => { // 0 cool .. 1 hot
  const s = [[1, .48, .22], [1, .70, .42], [1, .88, .70], [.92, .95, 1], [.62, .76, 1]], x = Math.min(3.999, Math.max(0, t * 4)), i = Math.floor(x), f = x - i;
  return s[i].map((v, k) => v + (s[i + 1][k] - v) * f);
};
const pointsMat = (vert, uniforms = {}, extra = {}) => new THREE.ShaderMaterial({
  uniforms: { ...share('uTime', 'uPix', 'uThought', 'uS'), uFade: { value: 1 }, ...uniforms }, ...ADD, depthTest: false, ...extra,
  vertexShader: `precision highp float; ${GLSL_NOISE} uniform float uTime,uPix,uThought,uFade,uS; attribute vec3 aCol; attribute vec2 aPar; varying vec3 vC; varying float vK; void main(){ vK=0.; ${vert} }`,
  fragmentShader: `precision highp float; varying vec3 vC; varying float vK; void main(){ float r=length(gl_PointCoord-.5)*2.; float a=exp(-r*r*4.5)*.5+exp(-r*r*26.)*1.4; gl_FragColor=vec4(vC*a*(1.-smoothstep(.75,1.,r)),1.); }`,
});
function points(pos, col, par, mat) {
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('aCol', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('aPar', new THREE.Float32BufferAttribute(par, 2));
  const p = new THREE.Points(g, mat); p.frustumCulled = false; return p;
}
const gauss = r => Math.sqrt(-2 * Math.log(1 - r() * 0.99999)) * Math.cos(6.28318 * r());
const layer = (o) => ({ scene: new THREE.Scene(), origin: new THREE.Vector3(), near: 0.01, far: 1000, opacity: () => 1, ...o });

// ---------------------------------------------------------------- the sky at the middle of the galaxy
export function buildBackdrop(q) {
  const L = layer({ name: 'backdrop', infinite: true, near: 0.1, far: 10, opacity: s => 1 - smooth(17.3, 18.9, s) });
  const M = basisFromAxis(GAL_AXIS), inv = new THREE.Matrix3().setFromMatrix4(M.clone().transpose());
  const dome = new THREE.Mesh(new THREE.SphereGeometry(5, 32, 24), new THREE.ShaderMaterial({
    side: THREE.BackSide, depthTest: false, depthWrite: false, uniforms: { uFade: { value: 1 }, uM: { value: inv } },
    vertexShader: `varying vec3 vD; void main(){ vD=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `precision highp float; ${GLSL_NOISE} varying vec3 vD; uniform float uFade; uniform mat3 uM; void main(){ vec3 d=normalize(uM*normalize(vD));
      vec3 w=d*2.3+vec3(fbm3(d*3.),fbm3(d*3.+9.),fbm3(d*3.+19.))*1.3; float lat=abs(d.y+.10*(fbm3(d*2.)-.5));
      float band=exp(-lat*4.2), wide=exp(-lat*1.3); float dust=smoothstep(.36,.68,fbm3(w*1.9)); float fine=fbm3(w*6.);
      vec3 c=mix(vec3(.034,.020,.013),vec3(.105,.062,.036),fine)*band*1.15+vec3(.010,.012,.022)*wide;
      c*=mix(1.,.17,dust*smoothstep(.05,.75,band)); c+=vec3(.045,.010,.018)*smoothstep(.58,.80,fbm3(w*3.3+4.))*band+vec3(.004,.016,.026)*smoothstep(.5,.8,fbm3(w*2.1+14.))*wide;
      gl_FragColor=vec4(c*uFade,1.); }` }));
  L.scene.add(dome);
  const r = rng(3), pos = [], col = [], par = [], v = new THREE.Vector3();
  for (let i = 0; i < 26000 * q; i++) {
    const a = r() * 6.28318, y = r() < 0.62 ? gauss(r) * 0.24 : r() * 2 - 1; if (Math.abs(y) >= 1) continue;
    const k = Math.sqrt(1 - y * y); v.set(Math.cos(a) * k, y, Math.sin(a) * k).applyMatrix4(M).multiplyScalar(4);
    const m = Math.pow(r(), 9); pos.push(v.x, v.y, v.z); col.push(...starColor(0.15 + r() * 0.85)); par.push(0.05 + m * 1.5, r());
  }
  L.scene.add(points(pos, col, par, pointsMat(`gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); float m=aPar.x; gl_PointSize=(1.7+sqrt(m)*4.2)*uDpr;
    vC=aCol*(.16+m*2.8)*uFade*(1.-.35*uTw*sin(uTime*(1.+3.*aPar.y)+aPar.y*90.));`, { uDpr: G.uDpr ??= { value: 1 }, uTw: { value: 0 } })));
  L.scene.children[1].material.vertexShader = 'uniform float uDpr,uTw;' + L.scene.children[1].material.vertexShader;
  return L;
}

// ---------------------------------------------------------------- a ship, stopping to look
const S = { meta: null, bin: null };
export async function loadShip() { [S.meta, S.bin] = await Promise.all([fetch('assets/ship.json').then(r => r.json()), inflate('assets/ship-data.json')]); }
export function buildShip(q) {
  const L = layer({ name: 'ship', unit: 1e5, near: 0.4, far: 6000, opacity: s => windowed(s, 6.55, 8.4, 0.35) });
  const e = S.meta, n = e.verts, g = new THREE.BufferGeometry(), at = (T, k, c) => new T(S.bin, e[k], c), pos0 = at(Uint16Array, 'pos', n * 4), kind = new Uint8Array(n); for (let i = 0; i < n; i++) kind[i] = pos0[i * 4 + 3];
  g.setAttribute('position', new THREE.BufferAttribute(pos0, 4, true)); g.setAttribute('aKind', new THREE.BufferAttribute(kind, 1)); g.setAttribute('aNor', new THREE.BufferAttribute(at(Int8Array, 'nor', n * 4), 4, true)); g.setAttribute('aCol', new THREE.BufferAttribute(at(Uint8Array, 'col', n * 4), 4, true)); g.setAttribute('aLit', new THREE.BufferAttribute(at(Uint8Array, 'lit', n * 4), 4, true)); g.setIndex(new THREE.BufferAttribute(at(Uint32Array, 'idx', e.tris * 3), 1));
  const ship = new THREE.Group(), lo = new THREE.Vector3(...e.lo), size = new THREE.Vector3(...e.hi).sub(lo);
  // HULL 0, PARK 1, TOWER 2, RIB 3, SUN 4, WATER 5, ENGINE 6, FACE 7, DECK 8
  const body = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, uniforms: { ...share('uTime', 'uPix'), uFade: { value: 1 }, uEye: { value: new THREE.Vector3() }, uArch: { value: new THREE.Vector3() }, uLo: { value: lo }, uSize: { value: size } },
    vertexShader: `attribute vec4 aCol,aNor,aLit; attribute float aKind; uniform vec3 uLo,uSize; varying vec3 vP,vN,vC; varying vec4 vL; varying float vD; flat varying float vK; void main(){ vP=uLo+position*uSize; vN=aNor.xyz; vC=aCol.rgb*aCol.rgb; vL=aLit; vK=aKind; vec4 v=modelViewMatrix*vec4(vP,1.); vD=length(v.xyz); gl_Position=projectionMatrix*v; }`,
    fragmentShader: `precision highp float; ${GLSL_NOISE} varying vec3 vP,vN,vC; varying vec4 vL; varying float vD; flat varying float vK; uniform float uTime,uPix,uFade; uniform vec3 uEye,uArch;
      // lit rooms: fade to their average once they're smaller than a pixel
      float rooms(vec2 w,vec2 per,float keep,float foot,out float tint){ vec2 q=w*per,id=floor(q),f=fract(q); float h=hash12(id); tint=hash12(id+7.); float on=step(1.-keep,h)*step(.30,vnoise(id*vec2(.05,.4)+3.)); float a=smoothstep(.12,.24,f.x)*smoothstep(.92,.80,f.x)*smoothstep(.22,.34,f.y)*smoothstep(.82,.70,f.y); return mix(on*a,keep*.32,smoothstep(.25,.9,foot*max(per.x,per.y))); }
      void main(){ vec3 n=normalize(vN),V=normalize(vP-uEye); float foot=vD*uPix, nv=abs(dot(n,V)); vec3 lm=vL.rgb*vL.rgb*2.5; float ao=vL.a*vL.a*1.2; vec3 alb=vC, em=vec3(0.); float gloss=0.,t=0.;
        vec2 side=vec2(abs(n.x)>.7?vP.z:vP.x,vP.y);
        if(vK==0.){ vec2 pq=vec2(vP.x*1.7,(abs(n.y)>.75?vP.z:vP.y)*4.); float r=floor(pq.y); vec2 id=vec2(floor(pq.x+hash11(r)*7.),r); vec2 f=fract(vec2(pq.x+hash11(r)*7.,pq.y)); float e=min(min(f.x,1.-f.x)/1.7,min(f.y,1.-f.y)/4.); alb*=.72+.5*hash12(id)*mix(.6,1.,vnoise(vP.xy*9.+vP.z*7.)); alb*=mix(.55,1.,smoothstep(foot*.3,foot*.8+.008,e)); gloss=.35;
          if(abs(n.y)<.80){ float w=rooms(side,vec2(24.,34.),.13,foot,t)*step(.44,vnoise(vec2(vP.x*.7,floor(vP.y*7.)))); em+=mix(vec3(1.,.60,.26),vec3(.62,.84,1.),step(.86,t))*w*1.5; }
          else em+=vec3(1.,.72,.42)*pow(vnoise(vP.xz*vec2(6.,15.)),7.)*.7; }
        else if(vK==1.){ float f1=fbm(vP.xz*2.6+vP.y*2.),f2=vnoise(vP.xz*31.); vec3 wood=vec3(.028,.075,.030), mead=vec3(.16,.22,.07), crop=mix(vec3(.30,.25,.10),vec3(.12,.20,.06),step(.5,hash12(floor(vP.xz*mat2(.9,.43,-.43,.9)*vec2(5.,9.))))); float hi=smoothstep(.7,1.1,vC.b); vec3 g=mix(mead,wood,smoothstep(.42,.56,f1)); g=mix(g,crop,smoothstep(.55,.62,vnoise(vP.xz*.9+5.))*smoothstep(.52,.44,f1)*step(n.y,2.)); g*=mix(1.,.70+.6*f2,smoothstep(.06,.015,foot)); g=mix(g,vec3(.20,.18,.16),smoothstep(.80,.55,n.y)*.8); alb=mix(g,vec3(.80,.85,.92),smoothstep(.25,.6,vC.b)); float path=smoothstep(.022+foot*.6,.0,abs(fbm(vP.xz*1.3+9.)-.5)*1.2)*step(vC.b,.2); alb=mix(alb,vec3(.42,.36,.26),path*.5);
          float town=pow(vnoise(vP.xz*vec2(16.,16.)+3.),6.)*smoothstep(.42,.66,vnoise(vP.xz*1.1+7.)); em+=vec3(1.,.68,.34)*town*.8*step(vC.b,.2); }
        else if(vK==2.){ float w=rooms(vec2(side.x,vP.y),vec2(46.,58.),.55,foot,t)*step(abs(n.y),.6); em+=mix(vec3(1.,.66,.32),vec3(.75,.88,1.),step(.72,t))*w*1.35; gloss=.5; }
        else if(vK==3.||vK==8.) { gloss=.6; if(vK==3.) em+=vec3(1.,.25,.12)*0.; }
        else if(vK==4.) em=vec3(1.,.82,.56)*2.6;
        else if(vK==5.){ alb=vec3(.010,.035,.055); gloss=1.; n=normalize(n+vec3(vnoise(vP.xz*40.+uTime*.2)-.5,0.,vnoise(vP.xz*40.+9.-uTime*.2)-.5)*.06); }
        else if(vK==6.) em=mix(vec3(.25,.55,1.3),vec3(1.6,2.0,2.6),smoothstep(.5,1.,-n.x))*(1.1+.12*sin(uTime*2.+vP.z*4.));
        else if(vK==7.){ float w=rooms(vec2(vP.x,vP.y),vec2(30.,26.),.62,foot,t); em+=vec3(1.,.66,.32)*w*.9; float pil=smoothstep(.10,.03+foot*2.,abs(fract(vP.x*6.)-.5)-.38); alb*=.75+.35*pil; }
        float al=max(dot(n,uArch),0.); vec3 c=alb*(lm*vec3(1.35,1.12,.86)*1.5+ao*(vec3(.30,.44,.70)*al*1.0+vec3(.020,.032,.058)));
        float fr=pow(1.-nv,4.); vec3 R=reflect(V,n); c+=gloss*(vec3(.16,.27,.48)*ao*(fr*.55+.02)+vec3(.55,.72,1.)*pow(max(dot(R,uArch),0.),24.)*ao*.35);
        if(vK==5.){ float sun=exp(-pow(R.z/max(R.y,.05)*2.2+vP.z*.55,2.)*2.); float wide=exp(-pow((R.z/max(R.y,.05)*2.2+vP.z*.55)*.45,2.)); c=vec3(.030,.095,.150)+vec3(.10,.17,.24)*fr+vec3(1.,.80,.52)*(sun*.55+wide*.16); }
        gl_FragColor=vec4(c+em,uFade); }` })); S.bin = null;
  ship.add(body);
  body.frustumCulled = false;
  // engine light, and the glow of the sunline in the air of the valley
  const hz = new THREE.Mesh(new THREE.PlaneGeometry(1, 1), new THREE.ShaderMaterial({ ...ADD, side: THREE.DoubleSide, uniforms: { uFade: { value: 1 } }, vertexShader: `varying vec2 vQ; void main(){ vQ=position.xy*2.; vec4 a=modelViewMatrix*vec4(-12.,3.1,0.,1.),b=modelViewMatrix*vec4(13.,3.1,0.,1.); vec2 d=normalize(b.xy/-b.z-a.xy/-a.z); vec4 c=mix(a,b,position.x+.5); c.xy+=d*sign(position.x)*2.2+vec2(-d.y,d.x)*position.y*5.2; gl_Position=projectionMatrix*c; }`,
    fragmentShader: `precision highp float; varying vec2 vQ; uniform float uFade; void main(){ float r=abs(vQ.y); float e=smoothstep(1.,.72,abs(vQ.x))*smoothstep(1.,.5,r); gl_FragColor=vec4(vec3(1.,.70,.40)*(.010/(r+.05)+.035*exp(-r*2.4))*e*uFade*.5,1.); }` })); hz.frustumCulled = false; hz.renderOrder = 2; ship.add(hz);
  // small craft, and geese
  const r = rng(21), pos = [], col = [], par = [];
  for (let i = 0; i < 420 * q; i++) { const a = r() * 6.283, d = 1 + r() * 1.1, y = gauss(r) * 2.2; pos.push(Math.cos(a) * 18 * d, y - .4, Math.sin(a) * 7.4 * d); col.push(...(r() < .7 ? [1, .72, .4] : [.6, .85, 1])); par.push(0.4 + r(), r()); }
  ship.add(points(pos, col, par, pointsMat(`float a=uTime*(.012+.02*aPar.y)*(aPar.y>.5?1.:-1.); vec3 p=position; p.xz=mat2(cos(a),sin(a),-sin(a),cos(a))*(p.xz/vec2(19.,8.))*vec2(19.,8.); vec4 v=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*v; gl_PointSize=clamp(.10*aPar.x/(length(v.xyz)*uPix),2.,9.); vC=aCol*uFade*.8;`, {}, { depthTest: true })));
  L.scene.add(ship); L.ship = ship;
  L.update = (cam) => { const e = cam.position.clone(); ship.updateMatrixWorld(); ship.worldToLocal(e); for (const c of ship.children) if (c.material.uniforms.uEye) c.material.uniforms.uEye.value.copy(e);
    ship.children[0].material.uniforms.uArch.value.set(.77, .56, -.305).normalize().applyQuaternion(ship.quaternion.clone().invert()); };
  return L;
}

// ---------------------------------------------------------------- the swarm
export function buildSwarm(q) {
  const U = 1e10, L = layer({ name: 'swarm', unit: U, origin: SUN_POS.clone(), near: 0.02, far: 4000, opacity: s => 1 - smooth(14.2, 15.2, s) });
  const AX = new THREE.Vector3(0.28, 0.90, -0.33).normalize(), M = basisFromAxis(AX), r = rng(9);
  const bands = []; for (let i = 0; i < 19; i++) { const f = i / 18, inc = 0.10 + 1.32 * f, az = i * 2.39996; bands.push({ n: new THREE.Vector3(Math.sin(inc) * Math.cos(az), Math.cos(inc), Math.sin(inc) * Math.sin(az)).applyMatrix4(M), R: 3.4 + 9.6 * (1 - f) ** 0.8 * (i ? 1 : 1.04) + 0.25 * (i % 3), w: 0.016 + 0.030 * r() + (i === 0 ? 0.035 : 0), tint: r() }); }
  const n = Math.round(150000 * q), u = new Float32Array(n * 3), v = new Float32Array(n * 3), a = new Float32Array(n * 4), t = new Float32Array(n);
  const tmp = new THREE.Vector3(), X = new THREE.Vector3(), Y = new THREE.Vector3();
  const tot = bands.reduce((s, b) => s + b.R, 0);
  for (let i = 0; i < n; i++) {
    let pick = r() * tot, b = bands[0]; for (b of bands) if ((pick -= b.R) < 0) break;
    let lat; do { lat = gauss(r) * 0.55; } while (Math.abs(lat) > 1 || Math.sin(lat * 19 + b.tint * 9) > 0.72);       // ruled like a page
    tmp.copy(b.n); X.set(1, 0, 0).addScaledVector(tmp, -tmp.x).normalize(); Y.crossVectors(tmp, X);
    const k = lat * b.w * 2.2, rad = b.R * (1 + gauss(r) * 0.0025), ph = r() * 6.28318;
    // small circles, tipped as a family
    const c = Math.cos(k), s = Math.sin(k); void s;
    u.set([X.x * c, X.y * c, X.z * c], i * 3); v.set([Y.x * c, Y.y * c, Y.z * c], i * 3);
    a.set([rad, ph, 0.006 + 0.020 * Math.pow(r(), 3) + 0.010 * (b.R / 13), b.tint], i * 4); t[i] = Math.sin(k) * rad;
  }
  const g = new THREE.InstancedBufferGeometry(), hex = new THREE.CircleGeometry(1, 6); g.setAttribute('position', hex.attributes.position); g.setIndex(hex.index);
  g.setAttribute('aU', new THREE.InstancedBufferAttribute(u, 3)); g.setAttribute('aV', new THREE.InstancedBufferAttribute(v, 3)); g.setAttribute('aA', new THREE.InstancedBufferAttribute(a, 4)); g.setAttribute('aT', new THREE.InstancedBufferAttribute(t, 1)); g.instanceCount = n;
  const plates = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: true, uniforms: { ...share('uTime', 'uPix', 'uThought'), uFade: { value: 1 } },
    vertexShader: `precision highp float; attribute vec3 aU,aV; attribute vec4 aA; attribute float aT; varying vec2 vQ; varying float vI,vTint,vFace,vR,vWave; uniform float uTime,uPix,uThought;
      void main(){ float w=.030*pow(6./aA.x,1.5); float an=aA.y+uTime*w; float c=cos(an),s=sin(an); vec3 e=aU*c+aV*s, tg=normalize(-aU*s+aV*c); vec3 ax=normalize(cross(aU,aV)); vec3 p=e*aA.x+ax*aT; vec3 nn=normalize(p); vec3 bt=normalize(cross(nn,tg)); tg=cross(bt,nn);
        vec4 mv=modelViewMatrix*vec4(p,1.); float d=length(mv.xyz); float sz=aA.z, mn=d*uPix*1.7; float k=max(sz,mn); vI=min(1.,(sz*sz)/(mn*mn)); vI=pow(vI,.55);
        vQ=position.xy; vec3 q=p+(tg*position.x+bt*position.y)*k; vec3 ey=(inverse(viewMatrix)*vec4(0.,0.,0.,1.)).xyz; vFace=dot(normalize(ey-p),nn); vTint=aA.w; vR=aA.x;
        float dw=length(p)/15.-uThought; vWave=step(0.,uThought)*exp(-dw*dw*420.);
        gl_Position=projectionMatrix*modelViewMatrix*vec4(q,1.); }`,
    fragmentShader: `precision highp float; varying vec2 vQ; varying float vI,vTint,vFace,vR,vWave; uniform float uFade; void main(){ float r=length(vQ); float edge=smoothstep(.72,.90,r);
        vec3 lit=vec3(2.5,1.62,.86)*(18./(vR*vR)+.13)*(.4+.6*max(-vFace,0.)); vec3 tint=mix(vec3(1.,.36,.10),vec3(.35,.62,1.),smoothstep(.55,.75,vTint));
        vec3 back=vec3(.022,.016,.014)+tint*(.10+edge*.55); vec3 c=mix(lit,back,smoothstep(-.03,.03,vFace)); c+=vec3(2.6,1.9,1.2)*vWave;
        gl_FragColor=vec4(c,vI*uFade); }` }));
  plates.frustumCulled = false; plates.renderOrder = 2; L.scene.add(plates);

  // the star, and its glare
  const star = new THREE.Mesh(new THREE.SphereGeometry(0.16, 48, 32), new THREE.ShaderMaterial({ uniforms: share('uTime'), vertexShader: `varying vec3 vP,vV; void main(){ vP=position; vec4 v=modelViewMatrix*vec4(position,1.); vV=normalize(mat3(modelViewMatrix)*position)*vec3(1.); gl_Position=projectionMatrix*v; }`,
    fragmentShader: `precision highp float; ${GLSL_NOISE} varying vec3 vP,vV; uniform float uTime; void main(){ float m=pow(max(vV.z,0.),.5); float n=fbm3(vP*60.+uTime*.05); gl_FragColor=vec4(mix(vec3(9.,3.2,.7),vec3(15.,11.,7.),m*(.6+.6*n)),1.); }` })); L.scene.add(star);
  const glare = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ ...ADD, depthTest: false, uniforms: { ...share('uTime', 'uPix'), uFade: { value: 1 } },
    vertexShader: `varying vec2 vQ; varying float vK; uniform float uPix; void main(){ vQ=position.xy; vec4 c=modelViewMatrix*vec4(0.,0.,0.,1.); float d=length(c.xyz); float s=max(26.,d*uPix*26.); vK=s/26.; c.xy+=position.xy*s; gl_Position=projectionMatrix*c; if(c.z>0.) gl_Position=vec4(2.,2.,2.,1.); }`,
    fragmentShader: `precision highp float; varying vec2 vQ; varying float vK; uniform float uFade,uTime; void main(){ float r=length(vQ); float e=1.-smoothstep(.55,1.,r); float a=atan(vQ.y,vQ.x); float ray=.75+.25*sin(a*7.+1.3)*sin(a*13.+uTime*.05)*sin(a*3.);
      vec3 c=vec3(1.,.80,.55)*.0016/(r*r+.00014)+vec3(1.,.50,.20)*.013/(r+.035)*ray+vec3(.9,.36,.12)*.022*exp(-r*2.4); gl_FragColor=vec4(c*e*uFade,1.); }` })); glare.frustumCulled = false; glare.renderOrder = 1; L.scene.add(glare);

  // under the loose plates, the woven ones: bands of panel wide enough to read as cloth
  { const P = [], A = [], B = [], C = [], I = [], seg = 320, X = new THREE.Vector3(), Y = new THREE.Vector3();
    bands.forEach((b, i) => { const half = Math.min(.17, b.w * 1.9 + .012); X.set(1, 0, 0).addScaledVector(b.n, -b.n.x).normalize(); Y.crossVectors(b.n, X);
      for (let j = 0; j <= seg; j++) for (const k of [-1, 1]) { const t = j / seg * Math.PI * 2, c = Math.cos(t) * Math.cos(half), d = Math.sin(t) * Math.cos(half), e = Math.sin(half) * k; P.push((X.x * c + Y.x * d + b.n.x * e) * b.R, (X.y * c + Y.y * d + b.n.y * e) * b.R, (X.z * c + Y.z * d + b.n.z * e) * b.R); A.push(t, k, b.R, b.tint); B.push(half, i); void C; }
      const o = i * (seg + 1) * 2; for (let j = 0; j < seg; j++) { const q = o + j * 2; I.push(q, q + 2, q + 1, q + 1, q + 2, q + 3); } });
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aA', new THREE.Float32BufferAttribute(A, 4)); g.setAttribute('aB', new THREE.Float32BufferAttribute(B, 2)); g.setIndex(I);
    const cloth = new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, depthWrite: true, uniforms: { ...share('uTime', 'uPix', 'uThought'), uFade: { value: 1 }, uEye: { value: new THREE.Vector3() } },
      vertexShader: `attribute vec4 aA; attribute vec2 aB; varying vec4 vA; varying vec3 vP; varying float vD; flat varying vec2 vB; void main(){ vA=aA; vB=aB; vP=position; vec4 v=modelViewMatrix*vec4(position,1.); vD=length(v.xyz); gl_Position=projectionMatrix*v; }`,
      fragmentShader: `precision highp float; ${GLSL_NOISE} varying vec4 vA; varying vec3 vP; varying float vD; flat varying vec2 vB; uniform float uTime,uPix,uThought,uFade; uniform vec3 uEye;
        void main(){ float Rr=vA.z; vec3 nn=normalize(vP),V=normalize(vP-uEye); float gr=abs(dot(nn,V)); float foot=vD*uPix; float ang=vA.x+uTime*.0045*pow(6./Rr,1.5); float rows=floor(9.+vB.x*150.); float cols=floor(6.2832*Rr/(2.*vB.x*Rr/rows*2.3));
          vec2 q=vec2(ang/6.2832*cols,(vA.y*.5+.5)*rows); vec2 id=vec2(mod(floor(q.x),cols),floor(q.y)),f=fract(q); float h=hash12(id+vB.y*17.); float px=foot/(2.*vB.x*Rr/rows)/max(gr,.2);
          float torn=vnoise(vec2(ang*7.+vB.y*5.,vA.y*1.7+vB.y))*.65+vnoise(vec2(ang*31.,vA.y*4.+vB.y*3.))*.35; float keep=smoothstep(.36,.60,torn)*mix(1.,.45,pow(abs(vA.y),3.)); float on=step(h,keep*.94); vec2 m=smoothstep(vec2(.0),vec2(.05,.09)+px*.6,min(f,1.-f)); float far=smoothstep(.16,.55,px); float pan=mix(on*m.x*m.y,keep*.80,far); h=mix(h,.5,far); float fine=smoothstep(.7,.2,foot*26./max(gr,.2)); if(pan<.03) discard;
          float in_=step(0.,dot(nn,V)); vec3 lit=mix(vec3(2.1,1.30,.66),vec3(1.5,1.35,1.2),step(.86,h))*(21./(Rr*Rr)+.03)*(.30+1.0*h*h)*(.25+.75*gr)*(.55+.9*torn);
          vec3 tint=mix(vec3(1.,.42,.13),vec3(.34,.62,1.),smoothstep(.50,.72,vA.w)); float seam=1.-m.x*m.y; float ct=mix(.035,pow(vnoise(vec2(ang*Rr*26.,vA.y*vB.x*Rr*26.+vB.y)),9.),fine)*smoothstep(.35,.7,vnoise(vec2(ang*Rr*2.2,vA.y*2.+vB.y))); vec3 back=vec3(.016,.013,.013)*(.6+h)+tint*(.030+seam*.20*(1.-smoothstep(.2,.8,px))+ct*4.+.05*pow(1.-gr,2.));
          vec3 c=mix(back,lit,in_); float dw=length(vP)/15.-uThought; c+=vec3(2.4,1.7,1.)*step(0.,uThought)*exp(-dw*dw*420.); gl_FragColor=vec4(c,pan*uFade); }` }));
    cloth.frustumCulled = false; cloth.renderOrder = 1.5; L.scene.add(cloth); L.update = cam => cloth.material.uniforms.uEye.value.copy(cam.position); }

  // a little is lifted off each year, so that it will last: two plumes, soft at the edges
  const plume = new THREE.Mesh(new THREE.PlaneGeometry(1, 1, 16, 128), new THREE.ShaderMaterial({ ...ADD, side: THREE.DoubleSide, uniforms: { ...share('uTime'), uFade: { value: 1 }, uAx: { value: AX } },
    vertexShader: `uniform vec3 uAx; varying vec2 vQ; void main(){ vQ=position.xy*2.; vec4 c=modelViewMatrix*vec4(uAx*vQ.y*46.,1.); vec3 a=normalize(mat3(modelViewMatrix)*uAx); vec3 s=normalize(cross(a,normalize(c.xyz))); c.xyz+=s*vQ.x*(1.1+abs(vQ.y)*9.5); gl_Position=projectionMatrix*c; }`,
    fragmentShader: `precision highp float; ${GLSL_NOISE} varying vec2 vQ; uniform float uFade,uTime; void main(){ float y=abs(vQ.y),x=vQ.x*(1.+y*.15); float w=vnoise(vec2(y*2.6-uTime*.03,sign(vQ.y)*3.))-.5; x+=w*.16*y; float n=fbm(vec2(x*3.6+sign(vQ.y)*7.,y*5.5-uTime*.045)); float strand=pow(1.-abs(2.*vnoise(vec2(x*5.+w*2.,y*3.-uTime*.03+9.))-1.),3.);
      float core=exp(-x*x*16.),skirt=exp(-x*x*4.); float fall=pow(1.-y,2.4)*smoothstep(.0,.05,y); vec3 c=mix(vec3(1.,.66,.38),vec3(.38,.56,1.),smoothstep(.02,.45,y)); gl_FragColor=vec4(c*(core*.34*(.5+n)+skirt*(.12+.20*strand*n))*fall*(1.-smoothstep(.75,1.,abs(vQ.x)))*uFade*.75,1.); }` })); plume.frustumCulled = false; plume.renderOrder = 1; L.scene.add(plume);

  // other rings, other mornings
  const orb = []; for (let i = 0; i < 46; i++) { const a0 = r() * 6.283, R = 14.2 + r() * 9, c = new THREE.Vector3(Math.cos(a0) * R, gauss(r) * 0.8, Math.sin(a0) * R).applyMatrix4(M), nrm = new THREE.Vector3(gauss(r), gauss(r), gauss(r)).normalize(), B = basisFromAxis(nrm), rr = 0.1857;
    const pt = k => { const q2 = new THREE.Vector3(Math.cos(k) * rr, 0, Math.sin(k) * rr).applyMatrix4(B).add(c); return [q2.x, q2.y, q2.z]; }; for (let k = 0; k < 18; k++) orb.push([pt(k / 18 * 6.2832), pt((k + 1) / 18 * 6.2832), r(), 1]); }
  L.scene.add(ribbons(orb, { width: 0.006, minPx: 0.8, frag: `gl_FragColor=vec4(vec3(.62,.82,1.)*e*(.15+.85*vI)*.45*uFade,1.);` }));
  L.bands = bands; return L;
}

// ---------------------------------------------------------------- the hole
export function buildHole(cube) {
  const L = layer({ name: 'hole', unit: HOLE_RS, origin: HOLE_POS.clone(), near: 0.02, far: 40000, opacity: s => 1 - smooth(15.2, 16.4, s) });
  const M = basisFromAxis(HOLE_AXIS), toLocal = new THREE.Matrix3().setFromMatrix4(M.clone().transpose()), toWorld = new THREE.Matrix3().setFromMatrix4(M);
  const m = new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    uniforms: { ...share('uTime', 'uS', 'uThought'), uFade: { value: 1 }, uSky: { value: cube }, uL: { value: toLocal }, uW: { value: toWorld }, uEye: { value: new THREE.Vector3() }, uHome: { value: HOLE_POS.clone().negate().normalize() }, uSwarm: { value: 1 } },
    vertexShader: `varying vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `precision highp float; ${GLSL_NOISE} varying vec3 vP; uniform float uTime,uS,uFade,uSwarm,uThought; uniform samplerCube uSky; uniform mat3 uL,uW; uniform vec3 uEye,uHome;
      const float OUT=46.;
      vec4 disk(vec3 p,vec3 v){ float r=length(p.xz); if(r<2.9||r>25.) return vec4(0.);
        float a=atan(p.z,p.x); float om=1./pow(r,1.5); float ph=a-uTime*om*2.2;
        // grooves: everything anyone asked us to remember
        float gr=0.; float lr=r*2.6; float id=floor(lr); float g1=fract(lr); float data=vnoise(vec2((a-uTime*1.7/pow((id+.5)/2.6,1.5))*(6.+id*2.2),id*7.3)); 
        gr=smoothstep(.05,.22,g1)*smoothstep(1.,.80,g1); float bits=mix(.68,1.28,smoothstep(.35,.62,data));
        float turb=fbm(vec2(ph*3.,r*.9))*.8+fbm(vec2(ph*9.+r,r*2.7))*.5; float tear=smoothstep(.25,.85,turb);
        float rim=smoothstep(2.9,3.7,r)*(1.-smoothstep(17.,25.,r+turb*5.-3.)); float gap=1.-.9*smoothstep(.35,.0,abs(r-9.3))-.8*smoothstep(.22,.0,abs(r-14.6));
        float T=pow(3.4/r,.80); vec3 c=mix(vec3(.95,.16,.025),vec3(1.,.50,.16),smoothstep(.18,.50,T)); c=mix(c,vec3(1.,.86,.68),smoothstep(.45,1.,T));
        vec3 t=normalize(vec3(-p.z,0.,p.x)); float beta=min(.62,sqrt(.5/max(r-1.,.6))); float D=sqrt(1.-beta*beta)/(1.+beta*dot(t,v)); float gz=sqrt(max(0.,1.-1.5/r)); float k=pow(D*gz,3.2);
        c=mix(c,vec3(.75,.85,1.),clamp((D-1.25)*.9,0.,.55));
        float I=(pow(T,2.1)*3.4+.10)*k*mix(.48,1.,gr)*bits*(.35+tear*1.1)*gap; float al=rim*mix(.45,.93,gr)*gap; return vec4(c*I*rim,al); }
      void main(){ vec3 ro=uL*uEye, rd=normalize(uL*(vP-uEye)); float b0=dot(ro,rd); float c0=dot(ro,ro)-OUT*OUT; float disc=b0*b0-c0; if(disc<0.) discard; float t0=max(-b0-sqrt(disc),0.);
        vec3 p=ro+rd*t0,v=rd; float imp=length(cross(ro,rd)); float K=1.-smoothstep(16.,42.,imp); vec3 hh=cross(p,v); float h2=dot(hh,hh);
        vec3 col=vec3(0.); float tr=1.; float r=length(p); p+=v*hash12(gl_FragCoord.xy)*.02*r; bool cap=false; float minr=r;
        for(int i=0;i<190;i++){ r=length(p); minr=min(minr,r); if(r<1.02){ cap=true; break; } if(r>OUT*1.02&&dot(p,v)>0.) break; if(tr<.01) break;
          float dt=clamp(r*.085,.02,3.); if(abs(p.y)<r*.12) dt=min(dt,max(.03,r*.05)); vec3 a=-1.5*h2*K*p/(r*r*r*r*r); vec3 v1=v+a*dt*.5; vec3 np=p+v1*dt; float nr=length(np); vec3 a2=-1.5*h2*K*np/(nr*nr*nr*nr*nr); vec3 nv=v1+a2*dt*.5;
          if(p.y*np.y<0.){ float f=p.y/(p.y-np.y); vec4 d=disk(mix(p,np,f),normalize(mix(v,nv,f))); col+=tr*d.rgb; tr*=1.-d.a; }
          float gr=length(p.xz); col+=tr*vec3(1.,.42,.12)*.010*dt*exp(-abs(p.y)*2.2/(.3+gr*.06))*smoothstep(2.6,4.,gr)*exp(-gr*.16);
          p=np; v=nv; }
        float edge=(1.-smoothstep(36.,43.,imp))*smoothstep(520.,180.,length(uEye)); float a=1.; 
        if(!cap){ vec3 d=normalize(uW*v); vec3 sky=textureCube(uSky,d).rgb; vec3 hv=uHome; float hd=max(0.,1.-dot(d,hv)); sky+=uSwarm*(vec3(1.,.72,.42)*(.00000085/(hd+.00000022))+vec3(1.,.5,.2)*.000014/(hd+.00005)); col+=tr*sky*edge; a=1.-tr*(1.-edge); }
        col+=vec3(1.,.70,.42)*.20*exp(-pow((minr-1.5)*7.,2.))*tr*(cap?0.:1.);
        gl_FragColor=vec4(col*uFade,a*uFade); }` });
  const s = new THREE.Mesh(new THREE.SphereGeometry(47.5, 40, 28), m); s.frustumCulled = false; L.scene.add(s);
  L.update = (cam, s) => { m.uniforms.uEye.value.copy(cam.position); m.uniforms.uSwarm.value = 1 - smooth(13.9, 14.8, s); };
  return L;
}

// ---------------------------------------------------------------- between the stars
const NEB = { bin: null };
export async function loadNebula() { NEB.bin = await inflate('assets/nebula-data.json'); }
export function buildMail(q) {
  const L = layer({ name: 'mail', unit: LY, near: 0.0005, far: 6000, opacity: s => windowed(s, 16.95, 18.5, 0.6) });
  const r = rng(31), pos = [], col = [], par = [], inhabited = [[0, 0, 0]];
  for (let i = 0; i < 16000 * q; i++) {
    const d = 5 + Math.pow(r(), 0.62) * 170, y = r() * 2 - 1, a = r() * 6.28318, k = Math.sqrt(1 - y * y), p = [Math.cos(a) * k * d, y * d * 0.8, Math.sin(a) * k * d];
    pos.push(...p); col.push(...starColor(r() < 0.6 ? r() * 0.5 : 0.4 + r() * 0.6)); par.push(0.12 + Math.pow(r(), 12) * 2.6, r());
    if (d < 62 && inhabited.length < 430 && r() < 0.42) inhabited.push(p);
  }
  L.scene.add(points(pos, col, par, pointsMat(`vec4 v=modelViewMatrix*vec4(position,1.); float d=length(v.xyz); gl_Position=projectionMatrix*v; float m=aPar.x*42./(d+7.); gl_PointSize=clamp(2.2+3.4*sqrt(m),2.,26.); vC=aCol*min(m*1.1,3.2)*uFade;`)));
  const edges = [], seen = new Set(), dist = (a, b) => Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
  inhabited.forEach((p, i) => { const near = inhabited.map((o, j) => [dist(p, o), j]).sort((x, y) => x[0] - y[0]).slice(1, i ? 4 : 9); for (const [, j] of near) { const k = Math.min(i, j) + ',' + Math.max(i, j); if (!seen.has(k)) { seen.add(k); edges.push([p, inhabited[j], r(), 1]); } } });
  L.scene.add(ribbons(edges, { width: 0.02, minPx: 1.0, frag: `float base=.065; float n=3.+floor(vL*.25); float ph=fract(vT*n*.5-uTime*.055*(vS.x>.5?1.:-1.)-vS.x*7.); float pk=smoothstep(.86,.985,ph)*(1.-smoothstep(.985,1.,ph)); float dw=length(vP)/70.-uThought; float w=step(0.,uThought)*exp(-dw*dw*260.);
    vec3 c=mix(vec3(1.,.62,.26),vec3(.45,.80,1.),smoothstep(.72,.80,vS.x)); gl_FragColor=vec4(c*(base+pk*2.4+w*2.8)*e*(.4+.6*vI)*uFade,1.);` }));
  const hp = [], hc = [], hq = []; inhabited.forEach((p, i) => { hp.push(...p); hc.push(1, .66, .32); hq.push(i ? 0.5 + r() * .7 : 2.4, r()); });
  L.scene.add(points(hp, hc, hq, pointsMat(`vec4 v=modelViewMatrix*vec4(position,1.); float d=length(v.xyz); gl_Position=projectionMatrix*v; float dw=length(position)/70.-uThought; float w=step(0.,uThought)*exp(-dw*dw*260.); float m=aPar.x*60./(d+6.); gl_PointSize=clamp(4.+4.*sqrt(m)+w*9.,3.,40.); vC=aCol*(min(m,2.4)*.8+w*2.5)*uFade;`)));

  // the raked garden: gas and starlight, worked out beforehand in tools/nebula.py
  const T = Math.round(Math.cbrt(NEB.bin.byteLength / 2)), tex = new THREE.Data3DTexture(new Uint8Array(NEB.bin), T, T, T); NEB.bin = null; tex.format = THREE.RGFormat; tex.type = THREE.UnsignedByteType; tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.wrapS = tex.wrapT = tex.wrapR = THREE.MirroredRepeatWrapping; tex.unpackAlignment = 1; tex.needsUpdate = true;
  const neb = new THREE.Mesh(new THREE.SphereGeometry(30, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, depthTest: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, glslVersion: THREE.GLSL3, defines: { STEPS: q > .7 ? 88 : 52 },
    uniforms: { ...share('uTime'), uFade: { value: 1 }, uN: { value: tex }, uEye: { value: new THREE.Vector3() } }, vertexShader: `out vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `precision highp float; precision highp sampler3D; ${GLSL_NOISE} in vec3 vP; out vec4 o; uniform sampler3D uN; uniform vec3 uEye; uniform float uFade,uTime; const float RR=30.;
      void main(){ vec3 rd=normalize(vP-uEye); float b=dot(uEye,rd),c=dot(uEye,uEye)-RR*RR,D=b*b-c; if(D<0.) discard; D=sqrt(D); float t=max(-b-D,0.),t1=-b+D;
        vec2 sl=(vec2(-17.,17.)-uEye.y)/(abs(rd.y)<1e-4?1e-4:rd.y); t=max(t,min(sl.x,sl.y)); t1=min(t1,max(sl.x,sl.y)); if(t1<=t) discard;
        float dt=(t1-t)/float(STEPS); t+=dt*hash12(gl_FragCoord.xy+fract(uTime)*61.); vec3 col=vec3(0.),T=vec3(1.);
        for(int i=0;i<STEPS;i++){ vec3 p=uEye+rd*t; vec2 g=texture(uN,p/(2.*RR)+.5).rg; float d=g.r*g.r*3.2; if(d>.01){ float k=texture(uN,p/11.+.5).r,k2=texture(uN,p.zxy/4.3+.5).r; d*=.45+1.0*smoothstep(.05,.62,k)+.5*smoothstep(.1,.6,k2); d=max(d,0.); }
          if(d>.004){ float l=g.g*g.g, r=length(p)/RR; float fall=1./(.10+r*r*2.6); float ang=dot(p,rd)/(length(p)+.01); float ph=.62+.9*pow(max(ang*-.5+.5,0.),4.);
            vec3 hot=vec3(.16,.62,.74),red=vec3(1.,.25,.27),amber=vec3(1.,.60,.30); vec3 e=mix(red,hot,smoothstep(.45,.92,l)*smoothstep(1.1,.2,d)*smoothstep(.75,.25,r)); e=mix(e,amber,smoothstep(.32,.10,r)*.85); e=mix(e,vec3(.42,.30,.62),smoothstep(.55,.95,r)*.7);
            vec3 sig=d*vec3(.30,.40,.52); vec3 a=1.-exp(-sig*dt); col+=T*a*(e*l*min(fall,2.3)*ph*.50+vec3(.012,.007,.010)); T*=1.-a; if(T.r<.02) break; }
          t+=dt; }
        float g=length(cross(uEye,rd)); col+=vec3(1.,.80,.58)*(.05/(g*g*.5+.06)+.10/(g+.8)*.25)*T; o=vec4(col*uFade,(1.-dot(T,vec3(.333)))*uFade); }` }));
  neb.quaternion.setFromEuler(new THREE.Euler(.62, .4, -.42));
  neb.frustumCulled = false; L.nebula = neb; L.inhabited = inhabited;
  // It is soft all over, so it is worked out at half size and laid in behind the stars.
  const half = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthBuffer: false }), only = new THREE.Scene(); only.add(neb);
  const lay = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ transparent: true, depthWrite: false, depthTest: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, uniforms: { uFade: { value: 1 }, t: { value: half.texture } },
    vertexShader: `varying vec2 vU; void main(){ vU=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`, fragmentShader: `varying vec2 vU; uniform sampler2D t; uniform float uFade; void main(){ gl_FragColor=texture2D(t,vU)*uFade; }` }));
  lay.renderOrder = -1; lay.frustumCulled = false; L.scene.add(lay);
  L.update = (cam, s, renderer) => {
    neb.material.uniforms.uEye.value.copy(cam.position).sub(neb.position).applyQuaternion(neb.quaternion.clone().invert());
    const to = renderer.getRenderTarget(), w = Math.ceil(to.width / 2), h = Math.ceil(to.height / 2); if (half.width !== w || half.height !== h) half.setSize(w, h);
    renderer.setRenderTarget(half); renderer.setClearColor(0x000000, 0); renderer.clear(); renderer.render(only, cam); renderer.setClearColor(0x000000, 1); renderer.setRenderTarget(to);
  };
  return L;
}

// ---------------------------------------------------------------- all of it
const GALAXY = /* glsl */`
${GLSL_NOISE}
// r: old stars, g: young arms, b: dust, a: glowing gas. p in thousands of light years.
vec4 galaxy(vec2 p){
  float r=length(p); vec2 wob=vec2(fbm(p*.11+3.),fbm(p*.11+11.))-.48; vec2 q=p+wob*7.*smoothstep(3.,16.,r); r=length(q); float th=atan(q.y,q.x);
  float sp=log(max(r,1.)/4.)/.262; float a2=th-sp; float m2=.5+.5*cos(a2*2.); float m4=.5+.5*cos(a2*4.+1.1+wob.x*3.);
  float disc=exp(-r/14.5)*(1.-smoothstep(40.,55.,r+wob.y*18.));
  float cl=fbm(q*.62+5.),fi=fbm(q*2.1+9.); float arm=pow(m2,3.4)*1.15+pow(m4,6.)*.42*smoothstep(9.,20.,r); arm*=smoothstep(4.2,10.,r);
  float ca=cos(.55),sa=sin(.55); vec2 bq=vec2(ca*p.x+sa*p.y,-sa*p.x+ca*p.y); float bar=exp(-pow(length(bq*vec2(.21,.68)),1.7)); float bulge=exp(-length(p)*.50)*5.5;
  float old=disc*(1.15+.35*arm)*(.75+.5*fi)+bar*1.15+bulge;
  float young=arm*(1.-smoothstep(38.,53.,r+wob.x*12.))*exp(-r/33.)*pow(cl*1.55,2.2)*(.55+fi);
  float lane=pow(.5+.5*cos(a2*2.+.62),7.); float dust=(lane*1.3+.42*pow(m4,3.))*smoothstep(3.,8.,r)*exp(-r/26.)*smoothstep(.28,.66,fbm(q*1.05+21.))*(.45+1.1*fbm(q*3.4+2.));
  dust+=.55*exp(-pow(abs(bq.y+.22*bq.x)-.6,2.)*3.)*bar*fi;
  float h2=pow(arm,1.4)*smoothstep(.60,.80,vnoise(q*1.25+40.))*smoothstep(.42,.75,vnoise(q*3.1+4.))*exp(-r/36.)*(1.-smoothstep(36.,48.,r));
  return vec4(old,young,dust,h2);
}`;
export function buildGalaxy(renderer, q) {
  const U = 1000 * LY, L = layer({ name: 'galaxy', unit: U, near: 0.01, far: 5000, opacity: s => smooth(18.3, 20.4, s) ** 1.6 });
  const size = q > 0.7 ? 1536 : 1024, HALF = 58, opt = { type: THREE.HalfFloatType, format: THREE.RGBAFormat, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter, magFilter: THREE.LinearFilter };
  const rt = new THREE.WebGLRenderTarget(size, size, opt), small = new THREE.WebGLRenderTarget(384, 384, { type: THREE.FloatType });
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ depthTest: false, vertexShader: `varying vec2 vU; void main(){ vU=position.xy*${HALF}.; gl_Position=vec4(position.xy,0.,1.); }`, fragmentShader: `precision highp float; ${GALAXY} varying vec2 vU; void main(){ gl_FragColor=galaxy(vU); }` })); quad.frustumCulled = false;
  const sc = new THREE.Scene(); sc.add(quad); const oc = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1); for (const t of [rt, small]) { renderer.setRenderTarget(t); renderer.render(sc, oc); }
  const px = new Float32Array(384 * 384 * 4); renderer.readRenderTargetPixels(small, 0, 0, 384, 384, px); renderer.setRenderTarget(null); small.dispose();
  const den = (x, z) => { const i = Math.floor((x / HALF * .5 + .5) * 384), j = Math.floor((z / HALF * .5 + .5) * 384); if (i < 0 || j < 0 || i > 383 || j > 383) return [0, 0, 0, 0]; const o = (j * 384 + i) * 4; return [px[o], px[o + 1], px[o + 2], px[o + 3]]; };

  const root = new THREE.Group(); root.applyMatrix4(basisFromAxis(GAL_AXIS)); L.scene.add(root); L.root = root;
  const vol = new THREE.Mesh(new THREE.SphereGeometry(60, 48, 32), new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthTest: false, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    uniforms: { ...share('uThought', 'uTime'), uFade: { value: 1 }, uTex: { value: rt.texture }, uEye: { value: new THREE.Vector3() } }, vertexShader: `varying vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `precision highp float; ${GLSL_NOISE} varying vec3 vP; uniform sampler2D uTex; uniform vec3 uEye; uniform float uFade,uThought,uTime;
      void main(){ vec3 rd=normalize(vP-uEye); const float HH=5.5; float iy=1./(abs(rd.y)<1e-4?1e-4:rd.y); float a=(-HH-uEye.y)*iy,b=(HH-uEye.y)*iy; float t0=max(min(a,b),0.),t1=max(a,b);
        float bb=dot(uEye.xz,rd.xz),aa=dot(rd.xz,rd.xz)+1e-6,cc=dot(uEye.xz,uEye.xz)-56.*56.; float D=bb*bb-aa*cc; if(D<0.||t1<0.) discard; D=sqrt(D); t0=max(t0,(-bb-D)/aa); t1=min(t1,(-bb+D)/aa); if(t1<=t0) discard;
        const int N=44; float dt=(t1-t0)/float(N); float t=t0+dt*hash12(gl_FragCoord.xy); vec3 col=vec3(0.); vec3 T=vec3(1.);
        for(int i=0;i<N;i++){ vec3 p=uEye+rd*t; float r=length(p.xz); vec4 g=texture2D(uTex,p.xz/${(HALF * 2).toFixed(1)}+.5); float bul=exp(-r*.42); float hOld=.65+2.9*bul,hY=.30; float vo=exp(-abs(p.y)/hOld)/hOld,vy=exp(-abs(p.y)/hY)/hY,vd=exp(-abs(p.y)/.26)/.26;
          float front=r-uThought*56.; float w=step(0.,uThought)*(exp(-front*front*.35)+.30*exp(min(front,0.)*.16)*step(front,0.));
          vec3 e=vec3(1.,.60,.31)*g.r*vo*.105+vec3(.32,.56,1.)*g.g*vy*.40+vec3(1.,.20,.36)*g.a*vy*.55; e+=vec3(1.,.62,.24)*w*(g.g*vy*.42+g.r*vo*.035);
          T*=exp(-vec3(.55,.85,1.25)*g.b*vd*dt*1.05); col+=T*e*dt; t+=dt; }
        gl_FragColor=vec4(col*uFade,(1.-dot(T,vec3(.333)))*uFade); }` })); vol.frustumCulled = false; root.add(vol);

  const r = rng(101), pos = [], col = [], par = [], nodes = []; let guard = 0; const want = 170000 * q;
  while (pos.length / 3 < want && guard++ < 6e6) { const R = Math.sqrt(r()) * 54, a = r() * 6.28318, x = Math.cos(a) * R, z = Math.sin(a) * R, g = den(x, z), w = g[0] * .30 + g[1] * 1.25; if (r() > w) continue;
    const young = r() < g[1] * 1.25 / w, y = gauss(r) * (young ? .22 : .5 + 1.9 * Math.exp(-R * .4)); pos.push(x, y, z); const c = young ? starColor(.72 + r() * .28) : starColor(.08 + r() * .5); col.push(...c); par.push(.10 + Math.pow(r(), 14) * (young ? 2.4 : 1.2), r());
    if (g[1] > .22 && nodes.length < 5200 && r() < .10) nodes.push([x, y * .7, z]); }
  root.add(points(pos, col, par, pointsMat(`vec4 v=modelViewMatrix*vec4(position,1.); float d=length(v.xyz); gl_Position=projectionMatrix*v; float m=aPar.x*70./(d+4.); gl_PointSize=clamp(1.5+2.8*sqrt(m),1.5,16.); float rr=length(position.xz); float f=rr-uThought*56.; float w=step(0.,uThought)*exp(-f*f*.45); vC=(aCol*min(m,2.2)*.46+vec3(1.,.66,.28)*w*.35)*uFade;`)));
  // where people are
  const edges = [], cell = 2.2, grid = new Map(), key = (x, z) => Math.floor(x / cell) + ',' + Math.floor(z / cell); nodes.forEach((n, i) => { const k = key(n[0], n[2]); (grid.get(k) || grid.set(k, []).get(k)).push(i); });
  nodes.forEach((n, i) => { const c = []; for (let a = -1; a < 2; a++) for (let b = -1; b < 2; b++) for (const j of grid.get(key(n[0] + a * cell, n[2] + b * cell)) || []) if (j > i) c.push([Math.hypot(n[0] - nodes[j][0], n[2] - nodes[j][2]), j]); c.sort((x, y) => x[0] - y[0]); for (const [d, j] of c.slice(0, 2)) if (d < 2.6) edges.push([n, nodes[j], r(), 1]); });
  root.add(ribbons(edges, { width: 0.02, minPx: 0.8, frag: `float f=length(vP.xz)-uThought*56.; float w=step(0.,uThought)*(exp(-f*f*.30)+.22*exp(min(f,0.)*.10)*step(f,0.)); gl_FragColor=vec4(vec3(1.,.60,.22)*(.10+w*1.7)*e*(.35+.65*vI)*uFade,1.);` }));

  // the others
  const gp = [], gc = [], gs = [], far = new THREE.Vector3(); const smudges = 700;
  for (let i = 0; i < smudges; i++) { far.set(gauss(r), gauss(r), gauss(r)).normalize().multiplyScalar(2600); gp.push(far.x, far.y, far.z); const t = r(); gc.push(...(t < .6 ? [1, .78, .56] : [.62, .76, 1])); gs.push(4 + Math.pow(r(), 5) * 34, r()); }
  const answer = new THREE.Vector3(-0.42, 0.60, -0.68); L.answer = answer; L.smudges = null;
  gp.push(0, 0, 0); gc.push(1, .72, .40); gs.push(26, 2.5);
  const sg = new THREE.BufferGeometry(); sg.setAttribute('position', new THREE.Float32BufferAttribute(gp, 3)); sg.setAttribute('aCol', new THREE.Float32BufferAttribute(gc, 3)); sg.setAttribute('aPar', new THREE.Float32BufferAttribute(gs, 2));
  const sm = new THREE.Points(sg, new THREE.ShaderMaterial({ ...ADD, depthTest: false, uniforms: { ...share('uTime'), uFade: { value: 1 }, uDpr: G.uDpr }, vertexShader: `attribute vec3 aCol; attribute vec2 aPar; varying vec3 vC; varying float vA; uniform float uTime,uDpr; void main(){ vA=aPar.y; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); gl_PointSize=aPar.x*uDpr; float b=1.; if(aPar.y>2.){ float t=mod(uTime,7.); b=.35+2.2*(exp(-pow((t-1.)*4.,2.))+exp(-pow((t-1.9)*4.,2.))+exp(-pow((t-3.6)*3.,2.))); } vC=aCol*b; }`,
    fragmentShader: `precision highp float; varying vec3 vC; varying float vA; uniform float uFade; void main(){ vec2 q=(gl_PointCoord-.5)*2.; float a=vA*40.; q=mat2(cos(a),sin(a),-sin(a),cos(a))*q; float k=fract(vA*7.3); q.y*=1.+k*4.; float r=length(q); float s=.7+.3*cos(2.*atan(q.y,q.x)-r*7.); gl_FragColor=vec4(vC*(exp(-r*5.)*.42*s+exp(-r*r*70.)*.7)*(1.-smoothstep(.7,1.,r))*uFade,1.); }` })); sm.frustumCulled = false; sm.renderOrder = -5; L.scene.add(sm);
  L.setAnswer = (v) => { const a = sg.attributes.position; a.setXYZ(smudges, v.x, v.y, v.z); a.needsUpdate = true; };
  L.update = (cam) => vol.material.uniforms.uEye.value.copy(cam.position).applyQuaternion(root.quaternion.clone().invert());
  return L;
}
