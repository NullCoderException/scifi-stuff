// Everything beyond the ring, one layer per scale. Each layer keeps its own units and its own
// origin so that 32-bit GPUs never see a number they can't hold.
import * as THREE from 'three';
import { rng, GLSL_NOISE } from './noise.js';
import { ribbons } from './ribbons.js';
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
export function buildShip(q) {
  const L = layer({ name: 'ship', unit: 1e5, near: 0.4, far: 6000, opacity: s => windowed(s, 6.55, 8.4, 0.35) });
  const slabs = [[15.0, 5.0, 0.55, -1.75, 0.6], [22, 7.2, 0.6, -0.95, 0.2], [30, 9.0, 0.7, 0, 0], [25, 7.4, 0.5, 0.95, -0.9], [18.5, 5.6, 0.45, 1.7, -1.9], [12, 3.7, 0.4, 2.32, -2.6], [6.5, 2.0, 0.35, 2.85, -3.1]];
  const P = [], N = [], K = [], seg = 220;
  const prof = [[0.90, -1], [0.985, -0.55], [1, -0.1], [1, 0.35], [0.985, 0.7], [0.955, 1]];
  for (const [len, wid, th, y0, x0] of slabs) {
    const at = (i, k) => { const a = (i / seg) * Math.PI * 2, [s, h] = prof[k], c = Math.cos(a), z = Math.sin(a), taper = 1 - 0.32 * Math.max(0, c) ** 2;
      return new THREE.Vector3(x0 + Math.sign(c) * Math.abs(c) ** 0.72 * len / 2 * (1 - (1 - s) * wid / len), y0 + h * th / 2, Math.sign(z) * Math.abs(z) ** 0.86 * wid / 2 * s * taper); };
    const tri = (a, b, c, k) => { const n = b.clone().sub(a).cross(c.clone().sub(a)).normalize(); for (const v of [a, b, c]) { P.push(v.x, v.y, v.z); N.push(n.x, n.y, n.z); K.push(k, y0 + th / 2); } };
    for (let i = 0; i < seg; i++) {
      for (let k = 0; k < prof.length - 1; k++) { const a = at(i, k), b = at(i + 1, k), c = at(i, k + 1), d = at(i + 1, k + 1); tri(a, c, b, 0); tri(b, c, d, 0); }
      const t = new THREE.Vector3(x0, y0 + th / 2, 0), b = new THREE.Vector3(x0, y0 - th / 2, 0); tri(t, at(i + 1, 5), at(i, 5), 1); tri(b, at(i, 0), at(i + 1, 0), 2);
    }
  }
  // towers, stood along the terraces
  { const t = rng(55); for (let i = 0; i < 520; i++) { const S = slabs[1 + Math.floor(t() * 6)], [len, wid, th, y0, x0] = S, fx = (t() * 2 - 1), fz = (t() * 2 - 1); if (fx * fx * 1.5 + fz * fz > 0.82) continue;
      const mid = Math.exp(-((fx * 1.8) ** 2)), hh = (0.12 + Math.pow(t(), 3) * 1.5 * mid + 0.15 * t()) * (S === slabs[6] ? 2.4 : 1), w = 0.05 + t() * 0.09, d = 0.05 + t() * 0.12, X = x0 + fx * len / 2, Z = fz * wid / 2, Y = y0 + th / 2;
      const g0 = new THREE.CylinderGeometry(w * 0.45, w, hh, 5).toNonIndexed(), p = g0.attributes.position, n = g0.attributes.normal; for (let k = 0; k < p.count; k++) { P.push(X + p.getX(k), Y + hh / 2 + p.getY(k), Z + p.getZ(k) * d / w); N.push(n.getX(k), n.getY(k), n.getZ(k)); K.push(3, y0 - 9); } } }
  const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(N, 3)); g.setAttribute('aK', new THREE.Float32BufferAttribute(K, 2));
  const ship = new THREE.Group();
  ship.add(new THREE.Mesh(g, new THREE.ShaderMaterial({ side: THREE.DoubleSide, transparent: true, uniforms: { ...share('uTime', 'uPix'), uFade: { value: 1 }, uEye: { value: new THREE.Vector3() }, uArch: { value: new THREE.Vector3() } },
    vertexShader: `attribute vec2 aK; varying vec3 vP,vN; varying vec2 vK; varying float vD; void main(){ vP=position; vN=normal; vK=aK; vec4 v=modelViewMatrix*vec4(position,1.); vD=length(v.xyz); gl_Position=projectionMatrix*v; }`,
    fragmentShader: `precision highp float; ${GLSL_NOISE} varying vec3 vP,vN; varying vec2 vK; varying float vD; uniform float uTime,uPix,uFade; uniform vec3 uEye,uArch;
      void main(){ vec3 n=normalize(vN),V=normalize(vP-uEye); if(dot(n,V)>0.) n=-n; float foot=vD*uPix; float al=max(dot(n,uArch),0.);
        float pn=vnoise(floor(vP.xz*vec2(3.,5.)))*.5+vnoise(floor(vP.xz*vec2(11.,17.)+vP.y*3.))*.5; vec3 base=vec3(.30,.32,.36)*(.6+.7*pn); vec3 c=base*(vec3(.34,.50,.78)*al*1.15+vec3(.018,.026,.045));
        float fres=pow(1.-abs(dot(n,V)),3.); c+=vec3(.20,.34,.60)*fres*.30;
        if(vK.x<.5||vK.x>2.5){ vec2 w=vec2(abs(n.x)>.7?vP.z:vP.x,vP.y); vec2 q=w*vec2(17.,26.); vec2 id=floor(q),f=fract(q); float on=step(.50,hash12(id))*step(.35,vnoise(id*.13+3.)); float fine=smoothstep(.13,.02,foot*3.);
            float win=on*smoothstep(.10,.25,f.x)*smoothstep(.95,.8,f.x)*smoothstep(.2,.35,f.y)*smoothstep(.85,.7,f.y); c+=mix(vec3(1.,.62,.28),vec3(.7,.88,1.),step(.82,hash12(id+7.)))*mix(.05,win*1.1,fine);
            float deck=smoothstep(.022+foot,.0,abs(vP.y-vK.y+.09)); c+=vec3(1.,.74,.42)*deck*.26*(.3+.7*vnoise(vec2(vP.x*2.+vK.y*9.,vP.z*2.))); }
        else if(vK.x<1.5){ vec2 u=vP.xz; float hgt=fbm(u*1.6); float lake=smoothstep(.40,.36,hgt); vec3 park=mix(vec3(.05,.15,.055),vec3(.20,.23,.09),fbm(u*4.3)); park=mix(park,vec3(.03,.13,.19),lake);
            float path=smoothstep(.035,.0,abs(fbm(u*2.2+4.)-.5)); float sunline=exp(-pow(vP.z*.55,2.)); float city=pow(vnoise(u*23.),7.)*smoothstep(.45,.65,vnoise(u*1.3+7.));
            float shade=smoothstep(0.,.35,abs(fbm(u*.7+2.)-.45)*3.); c=park*vec3(1.30,1.05,.76)*(.16+.62*sunline*shade)+vec3(1.,.70,.36)*(path*.10+city*1.9); }
        else c+=vec3(1.,.80,.52)*(smoothstep(.16,.0,abs(vP.z))*1.2+.04+.35*pow(vnoise(vP.xz*vec2(5.,14.)),6.));
        gl_FragColor=vec4(c,uFade); }` })));
  // the field that keeps the weather in
  const field = new THREE.Mesh(new THREE.SphereGeometry(1, 64, 40), new THREE.ShaderMaterial({ ...ADD, side: THREE.FrontSide, uniforms: { ...share('uTime'), uFade: { value: 1 }, uEye: { value: new THREE.Vector3() } },
    vertexShader: `varying vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `precision highp float; ${GLSL_NOISE} varying vec3 vP; uniform float uTime,uFade; uniform vec3 uEye; void main(){ vec3 S=vec3(17.6,4.9,6.6); vec3 n=normalize(vP/S),V=normalize(vP*S-uEye); float f=pow(1.-abs(dot(n,V)),3.2);
      float sh=.7+.5*vnoise3(vP*vec3(9.,5.,5.)+uTime*.12); vec3 c=mix(vec3(.10,.32,.52),vec3(.32,.30,.60),vnoise3(vP*3.+5.)); gl_FragColor=vec4(c*f*sh*.62*uFade,1.); }` }));
  field.scale.set(17.6, 4.9, 6.6); ship.add(field);
  // small craft, and geese
  const r = rng(21), pos = [], col = [], par = [];
  for (let i = 0; i < 420 * q; i++) { const a = r() * 6.283, d = 1 + r() * 1.1, y = gauss(r) * 2.2; pos.push(Math.cos(a) * 19 * d, y, Math.sin(a) * 8 * d); col.push(...(r() < .7 ? [1, .72, .4] : [.6, .85, 1])); par.push(0.4 + r(), r()); }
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
  const bands = []; for (let i = 0; i < 13; i++) { const f = i / 12, inc = 0.10 + 1.32 * f, az = i * 2.39996; bands.push({ n: new THREE.Vector3(Math.sin(inc) * Math.cos(az), Math.cos(inc), Math.sin(inc) * Math.sin(az)).applyMatrix4(M), R: 3.4 + 9.6 * (1 - f) ** 0.8 * (i ? 1 : 1.04) + 0.25 * (i % 3), w: 0.016 + 0.030 * r() + (i === 0 ? 0.035 : 0), tint: r() }); }
  const n = Math.round(120000 * q), u = new Float32Array(n * 3), v = new Float32Array(n * 3), a = new Float32Array(n * 4), t = new Float32Array(n);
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
        vec4 mv=modelViewMatrix*vec4(p,1.); float d=length(mv.xyz); float sz=aA.z, mn=d*uPix*1.0; float k=max(sz,mn); vI=min(1.,(sz*sz)/(mn*mn)); vI=pow(vI,.55);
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

  // a little is lifted off each year, so that it will last
  const P = [], jets = []; for (const s of [-1, 1]) for (let i = 0; i < 5; i++) jets.push([[0, 0, 0], [AX.x * s * 74 + gauss(r) * 1.2, AX.y * s * 74 + gauss(r), AX.z * s * 74 + gauss(r) * 1.2], r(), 1 + r()]); void P;
  const jet = ribbons(jets, { width: 0.05, minPx: 0.9, frag: `float f=pow(1.-vT,1.8); float k=.5+.5*sin(vT*90.-uTime*2.4+vS.x*30.); gl_FragColor=vec4(mix(vec3(.55,.68,1.),vec3(1.,.62,.32),f)*f*e*vI*(.30+.5*k)*uFade,1.);` }); L.scene.add(jet);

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
  L.scene.add(ribbons(edges, { width: 0.02, minPx: 1.0, frag: `float base=.14; float n=3.+floor(vL*.25); float ph=fract(vT*n*.5-uTime*.055*(vS.x>.5?1.:-1.)-vS.x*7.); float pk=smoothstep(.86,.985,ph)*(1.-smoothstep(.985,1.,ph)); float dw=length(vP)/70.-uThought; float w=step(0.,uThought)*exp(-dw*dw*260.);
    vec3 c=mix(vec3(1.,.62,.26),vec3(.45,.80,1.),smoothstep(.72,.80,vS.x)); gl_FragColor=vec4(c*(base+pk*2.4+w*2.8)*e*(.4+.6*vI)*uFade,1.);` }));
  const hp = [], hc = [], hq = []; inhabited.forEach((p, i) => { hp.push(...p); hc.push(1, .66, .32); hq.push(i ? 0.5 + r() * .7 : 2.4, r()); });
  L.scene.add(points(hp, hc, hq, pointsMat(`vec4 v=modelViewMatrix*vec4(position,1.); float d=length(v.xyz); gl_Position=projectionMatrix*v; float dw=length(position)/70.-uThought; float w=step(0.,uThought)*exp(-dw*dw*260.); float m=aPar.x*60./(d+6.); gl_PointSize=clamp(4.+4.*sqrt(m)+w*9.,3.,40.); vC=aCol*(min(m,2.4)*.8+w*2.5)*uFade;`)));

  // the combed garden
  const T = 64, d3 = new Uint8Array(T * T * T * 2), h = (x, y, z, s) => { let n = (Math.imul(x, 374761393) + Math.imul(y, 668265263) + Math.imul(z, 2147483647 ^ 0x5bd1e995) + Math.imul(s, 1274126177)) | 0; n = Math.imul(n ^ (n >>> 13), 1103515245); return ((n ^ (n >>> 16)) >>> 0) / 4294967296; };
  const pn = (x, y, z, p, s) => { const X = x / T * p, Y = y / T * p, Z = z / T * p, i = Math.floor(X), j = Math.floor(Y), k = Math.floor(Z), S = t => t * t * (3 - 2 * t), u = S(X - i), v = S(Y - j), w = S(Z - k), g = (a, b, c) => h((i + a) % p, (j + b) % p, (k + c) % p, s), l = (a, b, t) => a + (b - a) * t;
    return l(l(l(g(0, 0, 0), g(1, 0, 0), u), l(g(0, 1, 0), g(1, 1, 0), u), v), l(l(g(0, 0, 1), g(1, 0, 1), u), l(g(0, 1, 1), g(1, 1, 1), u), v), w); };
  for (let z = 0, i = 0; z < T; z++) for (let y = 0; y < T; y++) for (let x = 0; x < T; x++, i += 2) { d3[i] = 255 * (pn(x, y, z, 4, 1) * .5 + pn(x, y, z, 8, 2) * .27 + pn(x, y, z, 16, 3) * .15 + pn(x, y, z, 32, 4) * .08); d3[i + 1] = 255 * (pn(x, y, z, 5, 7) * .5 + pn(x, y, z, 11, 8) * .3 + pn(x, y, z, 23, 9) * .2); }
  const tex = new THREE.Data3DTexture(d3, T, T, T); tex.format = THREE.RGFormat; tex.type = THREE.UnsignedByteType; tex.minFilter = tex.magFilter = THREE.LinearFilter; tex.wrapS = tex.wrapT = tex.wrapR = THREE.RepeatWrapping; tex.unpackAlignment = 1; tex.needsUpdate = true;
  const neb = new THREE.Mesh(new THREE.SphereGeometry(30, 32, 24), new THREE.ShaderMaterial({ side: THREE.BackSide, transparent: true, depthWrite: false, depthTest: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor, glslVersion: THREE.GLSL3,
    uniforms: { ...share('uTime'), uFade: { value: 1 }, uN: { value: tex }, uEye: { value: new THREE.Vector3() } }, vertexShader: `out vec3 vP; void main(){ vP=position; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); }`,
    fragmentShader: `precision highp float; precision highp sampler3D; ${GLSL_NOISE} in vec3 vP; out vec4 o; uniform sampler3D uN; uniform vec3 uEye; uniform float uFade,uTime; const float RR=30.;
      vec4 den(vec3 p){ float r=length(p)/RR; vec3 w=p/46.; vec2 a=texture(uN,w).rg; vec3 q=p+(vec3(a.r,a.g,texture(uN,w+.37).r)-.5)*10.; vec2 b=texture(uN,q/21.).rg;
        // rows: the cloud has been combed, by people with time
        float an=atan(q.z,q.x), rad=length(q.xz); float row=an*4.+rad*.42-q.y*.10; float comb=.5+.5*sin(row*2.4+b.r*2.4); comb=mix(1.,smoothstep(.12,.95,comb),.86);
        float sh=smoothstep(1.,.50,r)*smoothstep(.05,.34,r+.14*a.g); float d=max(0.,(a.r*.75+b.r*.65-.56))*3.8*comb*sh; d*=.4+1.5*smoothstep(.35,.7,b.g); return vec4(d,row,b.g,r); }
      void main(){ vec3 rd=normalize(vP-uEye); float b=dot(uEye,rd),c=dot(uEye,uEye)-RR*RR,D=b*b-c; if(D<0.) discard; D=sqrt(D); float t=max(-b-D,0.),t1=-b+D; float dt=(t1-t)/54.; t+=dt*hash12(gl_FragCoord.xy+fract(uTime)*61.); vec3 col=vec3(0.); float T=1.;
        for(int i=0;i<54;i++){ vec3 p=uEye+rd*t; vec4 d=den(p); if(d.x>.002){ vec3 l=-p/(length(p)+.01); float s=den(p+l*2.6).x; float lit=exp(-s*2.6)*(11./(3.+dot(p,p)*.05));
            vec3 e=mix(vec3(.95,.22,.30),vec3(.10,.62,.66),smoothstep(.15,.75,d.w+(d.z-.5)*.8)); e=mix(e,vec3(1.,.66,.34),smoothstep(.42,.0,d.w)*.9); float a=1.-exp(-d.x*dt*.42); col+=T*a*(e*lit*.62+e*.045); T*=1.-a; if(T<.02) break; } t+=dt; }
        float g=length(cross(uEye,rd)); col+=vec3(1.,.78,.55)*(.05/(g*g*.5+.10))*T; o=vec4(col*uFade,(1.-T)*uFade); }` }));
  neb.renderOrder = -1; neb.frustumCulled = false; L.scene.add(neb); L.nebula = neb; L.inhabited = inhabited;
  L.update = (cam) => neb.material.uniforms.uEye.value.copy(cam.position).sub(neb.position).applyQuaternion(neb.quaternion.clone().invert());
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
  const quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), new THREE.ShaderMaterial({ vertexShader: `varying vec2 vU; void main(){ vU=position.xy*${HALF}.; gl_Position=vec4(position.xy,0.,1.); }`, fragmentShader: `precision highp float; ${GALAXY} varying vec2 vU; void main(){ gl_FragColor=galaxy(vU); }` })); quad.frustumCulled = false;
  const sc = new THREE.Scene(); sc.add(quad); const oc = new THREE.Camera(); for (const t of [rt, small]) { renderer.setRenderTarget(t); renderer.render(sc, oc); }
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
