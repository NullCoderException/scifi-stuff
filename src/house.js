// The house. Everything here is in metres, and the lamp flame is at (0,0,0).
import * as THREE from 'three';
import { noise2, fbm2, rng } from './noise.js';
import { G, share } from './world.js';
import { AIR, AIR_UNIFORMS } from './air.js';
import { groundHeight, GROUND_Y } from './ring.js';

export const lamp = { oil: { value: 0.12 }, pour: { value: 0 }, tally: { value: 0 } };

// material kinds, read by the shader
const PLAIN = 0, PLANK = 1, TALLY = 2, STONE = 3, GLOW = 4, TREE = 5, BRASS = 6, SNOW = 7;

/** Turn a profile; `sub` > 1 smooths it into a curve first. */
function lathe(pts, seg, sub) {
  let v = pts.map(([x, y]) => new THREE.Vector2(x, y)); if (sub > 1) v = new THREE.SplineCurve(v).getPoints(pts.length * sub);
  return new THREE.LatheGeometry(v, seg);
}

class Builder {
  constructor() { this.p = []; this.n = []; this.c = []; this.k = []; }
  add(geo, color, kind = PLAIN, mat = null, colorFn = null) {
    const g = geo.index ? geo.toNonIndexed() : geo.clone(); if (mat) g.applyMatrix4(mat);
    const p = g.attributes.position, n = g.attributes.normal, c = new THREE.Color(color);
    for (let i = 0; i < p.count; i++) {
      this.p.push(p.getX(i), p.getY(i), p.getZ(i)); this.n.push(n.getX(i), n.getY(i), n.getZ(i));
      const f = colorFn ? colorFn(p.getX(i), p.getY(i), p.getZ(i)) : 1;
      this.c.push(c.r * f, c.g * f, c.b * f); this.k.push(kind);
    }
    return this;
  }
  box(x0, x1, y0, y1, z0, z1, color, kind, rot) {
    const g = new THREE.BoxGeometry(x1 - x0, y1 - y0, z1 - z0);
    const m = new THREE.Matrix4().makeTranslation((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
    if (rot) m.multiply(new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(...rot)));
    return this.add(g, color, kind, m);
  }
  /** a round bar between two points */
  bar(a, b, r, color, kind = PLAIN, seg = 7) {
    const A = new THREE.Vector3(...a), B = new THREE.Vector3(...b), d = B.clone().sub(A);
    const g = new THREE.CylinderGeometry(r, r, d.length(), seg);
    const q = new THREE.Quaternion().setFromUnitVectors(new THREE.Vector3(0, 1, 0), d.clone().normalize());
    return this.add(g, color, kind, new THREE.Matrix4().compose(A.add(B).multiplyScalar(0.5), q, new THREE.Vector3(1, 1, 1)));
  }
  build() {
    const g = new THREE.BufferGeometry();
    for (const [n, a, s] of [['position', this.p, 3], ['normal', this.n, 3], ['aCol', this.c, 3], ['aKind', this.k, 1]])
      g.setAttribute(n, new THREE.Float32BufferAttribute(a, s));
    return g;
  }
}

const VERT = /* glsl */`
${AIR}
attribute vec3 aCol; attribute float aKind;
centroid varying vec3 vPos,vN,vC,vL; centroid varying float vK,vW,vSeed;
void main(){
  vec4 p=vec4(position,1.); vec3 n=normal; vSeed=0.; vL=position;
  #ifdef USE_INSTANCING
    p=instanceMatrix*p; n=mat3(instanceMatrix)*n; vSeed=fract(instanceMatrix[3].x*.137+instanceMatrix[3].z*.219);
    p.x+=sin(uTime*.7+vSeed*40.)*.006*position.y*position.y;
  #endif
  p=modelMatrix*p; vPos=p.xyz; vN=normalize(mat3(modelMatrix)*n); vC=aCol; vK=aKind;
  gl_Position=projectionMatrix*viewMatrix*p; vW=gl_Position.w;
}`;

const FRAG = /* glsl */`
${AIR}
centroid varying vec3 vPos,vN,vC,vL; centroid varying float vK,vW,vSeed;
uniform float uTally,uCanDown; uniform vec2 uCan;
float stroke(vec2 q,vec2 a,vec2 b,float w){ vec2 d=b-a; float t=clamp(dot(q-a,d)/dot(d,d),0.,1.); float l=length(q-a-d*t); return 1.-smoothstep(w*.5,w,l); }
// Four strokes and a slash, over and over, on every surface indoors.
float tallies(vec2 p,float foot){
  vec2 c=p/vec2(.115,.074); float row=floor(c.y); c.x+=hash11(row)*.7; vec2 id=vec2(floor(c.x),row); vec2 q=fract(c)-.5;
  float h=hash12(id); q+=(hash22(id)-.5)*vec2(.10,.10); q.x+=q.y*(h-.5)*.25;
  float m=0.,w=.042; for(int i=0;i<4;i++){ float x=-.27+float(i)*.18+(hash12(id+float(i)*7.)-.5)*.05; m=max(m,stroke(q,vec2(x,-.33+hash12(id+float(i))*.1),vec2(x+.02,.33-hash12(id-float(i))*.1),w)); }
  m=max(m,stroke(q,vec2(-.40,-.20),vec2(.40,.20),w)); 
  return mix(m*(.55+.45*h),.24,smoothstep(.006,.028,foot));
}
void main(){
  writeDepth(vW);
  vec3 n=normalize(vN); vec3 toP=vPos-uCam; float dist=length(toP); vec3 V=toP/dist; if(dot(n,V)>0.&&vK>1.5&&vK<2.5) n=-n;
  float foot=dist*uPix; vec3 alb=vC; vec3 emis=vec3(0.); float gloss=0.;
  bool inside=vPos.x>-.235&&vPos.x<5.66&&vPos.z>-1.58&&vPos.z<3.18&&vPos.y<1.33+1.33*(1.-abs(vPos.z-.8)/2.4);
  if(vK<.5){ alb*=.9+.2*vnoise(vPos.xy*9.+vPos.z*7.); }
  else if(vK<1.5||(vK<2.5)){
    bool vert=vK<1.5; vec2 u=abs(n.x)>.6?vPos.zy:(abs(n.z)>.6?vPos.xy:vPos.xz);
    float b=u.y/.17; float id=floor(b); float f=fract(b);
    float grain=vnoise(vec2(u.x*3.+id*13.,u.y*70.))*.6+vnoise(vec2(u.x*.9+id*3.,u.y*19.))*.5;
    alb*=(.62+.5*hash11(id+3.))*(.62+.6*grain);
    float gap=smoothstep(.0,.055,f)*smoothstep(1.,.945,f); alb*=mix(1.,mix(.25,1.,gap),1.-smoothstep(.03,.12,foot));
    if(vK>1.5){ float t=tallies(u+vec2(3.7,.02),foot); alb=mix(alb,vec3(.92,.80,.62),t*.8); }
    else if(!inside){ float rime=smoothstep(.55,.95,vnoise(u*vec2(2.,6.))+.35*smoothstep(-.7,-1.3,vPos.y)); alb=mix(alb,vec3(.6,.67,.78),rime*.16); }
  }
  else if(vK<3.5){ vec2 u=abs(n.x)>.6?vPos.zy:vPos.xy; u.y/=.16; float r=floor(u.y); u.x=u.x/.27+hash11(r)*.9; vec2 f=fract(vec2(u.x,u.y)); float e=min(min(f.x,1.-f.x)*1.6,min(f.y,1.-f.y));
    alb*=(.55+.7*hash12(vec2(floor(u.x),r)))*mix(.35,1.,smoothstep(.03,.13,e)); }
  else if(vK<4.5){ emis=vC*uFlame; alb=vec3(0.); }
  else if(vK<5.5){ alb*=.7+.7*vSeed; alb*=.75+.5*vnoise(vL.xz*7.+vL.y*5.); }
  else if(vK<6.5){ gloss=1.; n=normalize(n+(vec3(vnoise(vPos.zy*160.),vnoise(vPos.xz*170.+3.),vnoise(vPos.xy*150.+7.))-.5)*.10); }
  // snow settles on whatever faces up, outside
  float up=n.y+(vnoise(vPos.xz*3.)+vnoise(vPos.xz*11.+vPos.y*5.)*.5-.75)*.5;
  float sn=(inside||vK==4.||vK==6.)?0.:smoothstep(.42,.72,up);
  if(vK>4.5&&vK<5.5) sn=smoothstep(.42,.80,up+vL.y*.02);
  if(vK>6.5) sn=1.;
  alb=mix(alb,vec3(.80,.86,.95),sn);
  vec3 col;
  if(inside){ col=alb*lampLight(vPos,n)+alb*vec3(.16,.080,.036)*uFlame; 
    if(gloss>0.){ // metal: a dark room, a lit sill, blue night behind you, and the flame
      vec3 h=reflect(V,n); vec3 l=normalize(vec3(0.,.02,0.)-vPos); float fr=.75+.25*pow(1.-abs(dot(n,V)),3.);
      vec3 env=vec3(.030,.013,.005)*uFlame+vec3(.50,.23,.075)*uFlame*smoothstep(.05,-.55,h.y)*.75+vec3(.13,.21,.36)*smoothstep(.55,.95,-h.x)*smoothstep(-.35,.15,h.y);
      env+=vec3(1.,.66,.32)*uFlame*(pow(max(dot(h,l),0.),42.)*9.+pow(max(dot(h,l),0.),7.)*.55); col=mix(col*.16,vC*env*1.5*fr,.92); }
    if(vPos.x<.26&&n.y>.8&&vPos.y>-.31&&vPos.y<-.285){ // things sit on the sill, they don't float
      float ao=1.; ao*=1.-.75*exp(-pow(length(vPos.xz)/.068,4.)); ao*=1.-.8*exp(-pow(length(vPos.xz-uCan)/.066,4.))*uCanDown; for(int i=0;i<4;i++){ vec2 q=i==0?vec2(.02,.17):i==1?vec2(-.05,.25):i==2?vec2(.022,.34):vec2(-.06,.35); vec2 e=vPos.xz-q; vec2 o=normalize(q)*.012; ao*=1.-.6*exp(-dot(e-o,e-o)/.0006); }
      col*=ao; }
    float win=smoothstep(.55,-.2,vPos.x)*max(-n.x*.8+n.y*.25+.1,0.); col+=alb*vec3(.055,.095,.17)*win; }
  else { float sh=dist<250.?shadow(vPos,n):1.; col=nightLight(alb,n,vPos,sh)+alb*lampLight(vPos,n);
    if(vK>4.5){ float rimL=pow(1.-max(dot(-V,n),0.),2.5)*max(dot(V,ARCH_DIR),0.); col+=ARCH_COL*alb*rimL*.55*sh; } }
  float tau=airDepth(uCam.y+1.35,vPos.y+1.35,dist,abs(V.y),1.); vec3 haze=airGlow(normalize(vec3(V.x,max(V.y,0.),V.z)));
  col=mix(haze,col,exp(-tau))+emis;
  gl_FragColor=vec4(max(col,0.),1.);
}`;

function treeGeometry(seed) {
  const r = rng(seed), b = new Builder();
  b.add(new THREE.CylinderGeometry(0.07, 0.17, 2.4, 6), 0x2a1d14, PLAIN, new THREE.Matrix4().makeTranslation(0, 1, 0));
  const tiers = 11, H = 9;
  for (let t = 0; t < tiers; t++) {
    const f = t / (tiers - 1), y = 1.0 + f * (H - 1.7), R = (1 - f) ** 0.85 * 2.05 + 0.18, drop = 0.42 + R * 0.34, seg = 15;
    const p = [], ring = [];
    for (let i = 0; i < seg * 2; i++) {
      const a = (i / (seg * 2)) * Math.PI * 2 + t * 0.7, tip = i % 2 === 0, k = tip ? R * (0.78 + r() * 0.36) : R * (0.42 + r() * 0.1);
      ring.push([Math.cos(a) * k, y - (tip ? drop * (0.85 + r() * 0.35) : drop * 0.38), Math.sin(a) * k]);
    }
    const top = [0, y + 0.95 * (1 - f * 0.25), 0];
    for (let i = 0; i < seg * 2; i++) { const a = ring[i], c = ring[(i + 1) % (seg * 2)]; p.push(...top, ...c, ...a, 0, y - drop * 0.15, 0, ...a, ...c); }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.computeVertexNormals();
    { const q = g.attributes.position, m = g.attributes.normal, u = new THREE.Vector3(); for (let i = 0; i < q.count; i++) { u.set(q.getX(i), 0, q.getZ(i)); const l = u.length(); u.divideScalar(Math.max(l, .05)); u.y = 0.75 - 0.5 * Math.min(1, l / R); const f = m.getY(i) < 0 ? -0.15 : 0.45; u.normalize().multiplyScalar(1.5 * (f > 0 ? 1 : 0)).add(new THREE.Vector3().fromBufferAttribute(m, i)).normalize(); m.setXYZ(i, u.x, u.y, u.z); } }
    b.add(g, 0x1c3a2e, TREE);
  }
  return b.build();
}

function houseGeometry() {
  const b = new Builder(), wood = 0x5a3a24, inner = 0x4a2f1d, X0 = -0.25, X1 = 5.7, Z0 = -1.6, Z1 = 3.2, Y0 = GROUND_Y - 0.4, Y1 = 1.35, t = 0.12;
  // front wall around the window
  b.box(X0, X0 + t, Y0, Y1, Z0, -0.47, wood, PLANK).box(X0, X0 + t, Y0, Y1, 0.47, Z1, wood, PLANK);
  b.box(X0, X0 + t, Y0, -0.30, -0.47, 0.47, wood, PLANK).box(X0, X0 + t, 0.66, Y1, -0.47, 0.47, wood, PLANK);
  b.box(X0, X1, Y0, Y1, Z0, Z0 + t, wood, PLANK).box(X0, X1, Y0, Y1, Z1 - t, Z1, wood, PLANK).box(X1 - t, X1, Y0, Y1, Z0, Z1, wood, PLANK);
  // indoors, every wall is kept count on
  b.box(X1 - t - 0.03, X1 - t - 0.01, -1.3, 2.6, Z0 + t, Z1 - t, inner, TALLY);
  b.box(X0 + t, X1 - t, -1.3, Y1, Z0 + t, Z0 + t + 0.02, inner, TALLY).box(X0 + t, X1 - t, -1.3, Y1, Z1 - t - 0.02, Z1 - t, inner, TALLY);
  b.box(2.5, 2.56, -1.3, 1.9, -0.55, 0.12, 0x6a4326, TALLY);                       // a post in the middle of the room
  b.box(X0 + t, X1 - t, -1.36, -1.3, Z0 + t, Z1 - t, 0x3b2517, PLANK);
  for (let i = 0; i < 5; i++) b.box(0.5 + i * 1.1, 0.62 + i * 1.1, 1.28, 1.42, Z0, Z1, 0x3b2517, PLAIN);
  // roof
  const mid = (Z0 + Z1) / 2, half = (Z1 - Z0) / 2 + 0.42, rise = 1.5, ang = Math.atan2(rise, half), len = Math.hypot(rise, half);
  for (const s of [-1, 1]) {
    const m = new THREE.Matrix4().makeTranslation((X0 + X1) / 2, Y1 + rise / 2 + 0.02, mid + s * half / 2).multiply(new THREE.Matrix4().makeRotationX(s * ang));
    b.add(new THREE.BoxGeometry(X1 - X0 + 0.9, 0.1, len + 0.05), 0x2b1c12, PLAIN, m);
    const sg = new THREE.BoxGeometry(X1 - X0 + 0.98, 0.3, len + 0.06, 40, 2, 16), p = sg.attributes.position;
    for (let i = 0; i < p.count; i++) {
      const x = p.getX(i), y = p.getY(i), z = p.getZ(i), ex = Math.min(1, ((X1 - X0 + 0.98) / 2 - Math.abs(x)) * 5), ez = Math.min(1, (len / 2 + 0.03 - s * z) * 4);
      if (y > 0) p.setY(i, y * (0.55 + 0.45 * Math.sqrt(Math.max(0, Math.min(ex, ez)))) + 0.06 * fbm2(x * 1.1 + s * 9, z * 1.1, 3));
      else if (y < 0 && ez < 0.3) p.setY(i, y - 0.05 * Math.abs(noise2(x * 2.3, s)));
    }
    sg.computeVertexNormals();
    b.add(sg, 0xffffff, SNOW, m.clone().multiply(new THREE.Matrix4().makeTranslation(0, 0.19, 0)));
  }
  // gables
  for (const x of [X0 + t / 2, X1 - t / 2]) {
    const s = new THREE.Shape(); s.moveTo(Z0, 0); s.lineTo(Z1, 0); s.lineTo(mid, 1.32); s.closePath();
    const g = new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false });
    b.add(g, wood, PLANK, new THREE.Matrix4().makeTranslation(x - t / 2, Y1, 0).multiply(new THREE.Matrix4().makeRotationY(-Math.PI / 2)).multiply(new THREE.Matrix4().makeTranslation(0, 0, -t)));
  }
  b.box(3.4, 4.0, 1.5, 3.5, 1.5, 2.1, 0x6b6a70, STONE).box(3.34, 4.06, 3.5, 3.6, 1.44, 2.16, 0x55555c, STONE);
  b.box(X0 - 0.02, X1 + 0.02, Y0, -1.12, Z0 - 0.02, Z1 + 0.02, 0x5d5d66, STONE);
  // window frame, bars, sill
  const f = 0x8a6a48;
  b.box(-0.29, -0.2, -0.37, -0.30, -0.56, 0.56, f).box(-0.28, -0.2, 0.66, 0.74, -0.55, 0.55, f).box(-0.28, -0.2, -0.33, 0.7, -0.54, -0.47, f).box(-0.28, -0.2, -0.33, 0.7, 0.47, 0.54, f);
  for (const z of [-0.185, 0.185]) b.box(-0.262, -0.228, -0.30, 0.66, z - 0.011, z + 0.011, f);
  b.box(-0.262, -0.228, 0.347, 0.373, -0.47, 0.47, f);
  b.box(-0.2, 0.24, -0.33, -0.295, -0.62, 0.62, 0x8a5f3c, PLANK);
  b.box(-0.36, -0.24, -0.33, -0.27, -0.55, 0.55, 0xffffff, SNOW);
  // door and step
  b.box(-0.29, -0.22, -1.12, 0.72, 1.7, 2.6, 0x31505a, PLANK).box(-0.31, -0.2, 0.72, 0.8, 1.62, 2.68, f).box(-0.31, -0.2, -1.12, 0.74, 1.62, 1.7, f).box(-0.31, -0.2, -1.12, 0.74, 2.6, 2.68, f);
  b.box(-0.9, -0.25, -1.36, -1.2, 1.6, 2.7, 0x77777f, STONE).bar([-0.33, -0.28, 1.82], [-0.33, -0.14, 1.82], 0.014, 0xb8893c, BRASS);
  // a borrowed ladder, some split logs
  for (const z of [3.42, 3.42]) { void z; }
  b.bar([0.9, -1.4, 3.85], [0.9, 1.75, 3.28], 0.03, 0x7a5a3a).bar([1.35, -1.4, 3.85], [1.35, 1.75, 3.28], 0.03, 0x7a5a3a);
  for (let i = 1; i < 10; i++) { const k = i / 10; b.bar([0.9, -1.4 + 3.15 * k, 3.85 - 0.57 * k], [1.35, -1.4 + 3.15 * k, 3.85 - 0.57 * k], 0.018, 0x8a6a44); }
  const r = rng(5);
  for (let y = 0; y < 5; y++) for (let i = 0; i < 9; i++) b.bar([-0.72 + r() * 0.05, -1.25 + y * 0.135, -1.45 + i * 0.145 + (y % 2) * 0.07], [-0.3, -1.25 + y * 0.135, -1.45 + i * 0.145 + (y % 2) * 0.07], 0.066, [0x7a5a3c, 0x6a4a30, 0x8b6b48][i % 3], PLAIN, 8);
  // fence, down toward the path
  for (let i = 0; i < 15; i++) { const x = -3.2 - i * 1.9, z = -3.4 - i * 0.28 + Math.sin(i) * 0.12, y = groundHeight(x, z)[0] + GROUND_Y; b.box(x - 0.05, x + 0.05, y - 0.3, y + 0.85, z - 0.05, z + 0.05, 0x4a3a2c, PLAIN, [0, i, (r() - 0.5) * 0.12]);
    if (i < 14 && i !== 8) { const x2 = x - 1.9, z2 = -3.4 - (i + 1) * 0.28 + Math.sin(i + 1) * 0.12, y2 = groundHeight(x2, z2)[0] + GROUND_Y; for (const h of [0.35, 0.68]) b.bar([x, y + h, z], [x2, y2 + h, z2], 0.028, 0x54402e); } }
  // furniture: a chair turned toward the window, a table, and shelves of oil for whoever is next
  const w = 0x8a5b34;
  b.box(1.5, 1.95, -0.86, -0.82, 0.75, 1.2, w); for (const [x, z] of [[1.52, 0.77], [1.93, 0.77], [1.52, 1.18], [1.93, 1.18]]) b.bar([x, -1.3, z], [x, x > 1.7 ? -0.1 : -0.84, z], 0.02, w);
  for (const y of [-0.6, -0.42, -0.24]) b.box(1.915, 1.945, y, y + 0.09, 0.77, 1.18, w);
  b.box(3.2, 4.1, -0.62, -0.57, -0.9, 0.5, w); for (const [x, z] of [[3.25, -0.85], [4.05, -0.85], [3.25, 0.45], [4.05, 0.45]]) b.bar([x, -1.3, z], [x, -0.6, z], 0.03, w);
  b.box(3.45, 3.75, -0.57, -0.53, -0.45, -0.05, 0xd8c8a0).box(3.44, 3.76, -0.575, -0.55, -0.47, -0.03, 0x6a2a22);
  for (const y of [0.0, 0.5, 1.0]) { b.box(5.2, 5.5, y, y + 0.03, -1.3, 2.7, w); for (let i = 0; i < 17; i++) { const z = -1.15 + i * 0.23 + r() * 0.04, h = 0.16 + r() * 0.12, q = 0.05 + r() * 0.025;
    b.add(new THREE.CylinderGeometry(q * 0.85, q, h, 10), [0xb07a35, 0x9a8a78, 0x7a3a28, 0x3f6a70, 0xc4a468][Math.floor(r() * 5)], BRASS, new THREE.Matrix4().makeTranslation(5.33, y + 0.03 + h / 2, z)); } }
  // things people left on the sill
  b.add(new THREE.SphereGeometry(0.018, 10, 8), 0xb8c4d0, BRASS, new THREE.Matrix4().makeTranslation(0.02, -0.278, 0.17));
  b.add(new THREE.ConeGeometry(0.022, 0.05, 5), 0x4a7a5a, PLAIN, new THREE.Matrix4().makeTranslation(-0.05, -0.27, 0.25));
  b.box(0.0, 0.045, -0.295, -0.26, 0.31, 0.37, 0xa03a2a, PLAIN, [0, 0.4, 0]);
  b.add(new THREE.TorusGeometry(0.022, 0.005, 6, 16), 0xd0a040, BRASS, new THREE.Matrix4().makeTranslation(-0.06, -0.288, 0.35).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2)));
  // brass of the lamp
  const L = pts => lathe(pts, 48, 1);
  b.add(L([[0, -0.295], [0.062, -0.295], [0.064, -0.285], [0.03, -0.272], [0.018, -0.262], [0.016, -0.25]]), 0xd09a48, BRASS);
  b.add(L([[0.024, -0.135], [0.03, -0.13], [0.03, -0.112], [0.02, -0.105], [0.022, -0.09], [0.04, -0.075], [0.04, -0.064], [0.012, -0.05], [0.009, -0.034], [0, -0.034]]), 0xd09a48, BRASS);
  b.bar([0.028, -0.1, 0.0], [0.028, -0.1, -0.055], 0.004, 0xd09a48, BRASS).add(new THREE.CylinderGeometry(0.014, 0.014, 0.005, 14), 0xd09a48, BRASS, new THREE.Matrix4().makeTranslation(0.028, -0.1, -0.057).multiply(new THREE.Matrix4().makeRotationX(Math.PI / 2)));
  return b.build();
}

function canGeometry() {
  const b = new Builder(), L = pts => lathe(pts, 48, 1);
  b.add(L([[0, 0], [0.055, 0], [0.058, 0.004], [0.058, 0.085], [0.05, 0.1], [0.022, 0.118], [0.02, 0.135], [0, 0.137]]), 0xb87a3a, BRASS);
  let prev = [0, 0.03, 0.055]; for (let i = 1; i <= 9; i++) { const t = i / 9, p = [0, 0.03 + 0.13 * t * t * (3 - 2 * t) + 0.012 * t, 0.055 + 0.115 * t]; b.bar(prev, p, 0.0095 - 0.0052 * t, 0xb87a3a, BRASS, 9); prev = p; }
  const h = []; for (let i = 0; i <= 10; i++) { const a = -1.1 + 2.5 * (i / 10); h.push([0, 0.062 + Math.sin(a) * 0.045, -0.055 - Math.cos(a) * 0.04]); }
  for (let i = 0; i < 10; i++) b.bar(h[i], h[i + 1], 0.005, 0x9a6428, BRASS, 7);
  return b.build();
}

export function buildHouse(quality) {
  const group = new THREE.Group(), casters = new THREE.Group();
  const mat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: { ...share(...AIR_UNIFORMS), uTally: lamp.tally, uCan: { value: new THREE.Vector2() }, uCanDown: { value: 1 } }, side: THREE.DoubleSide });
  const house = new THREE.Mesh(houseGeometry(), mat); casters.add(house);

  // forest
  const r = rng(11), spots = [[], [], []];
  let guard = 0; const want = Math.round(1500 * quality);
  let n = 0;
  while (n < want && guard++ < 90000) {
    const a = r() * Math.PI * 2, d = 11 + Math.pow(r(), 1.7) * 620, x = Math.cos(a) * d + 2, z = Math.sin(a) * d;
    if (x < 1 && Math.abs(z - 1.5) < 8 + -x * 0.36) continue;                          // where we stand
    if (x > 0 && z < 0.10 * x - 4 && z > -0.62 * x - 9) continue;                       // the view down the valley
    if (fbm2(x / 70 + 3, z / 70, 3) + 0.10 < r() * 0.4) continue;
    const [h, w] = groundHeight(x, z); if (w < 3) continue;
    const s = 0.55 + r() * 0.85;
    spots[n % 3].push(new THREE.Matrix4().compose(new THREE.Vector3(x, h + GROUND_Y - 0.25, z), new THREE.Quaternion().setFromEuler(new THREE.Euler((r() - .5) * .06, r() * 6.3, (r() - .5) * .06)), new THREE.Vector3(s * (0.85 + r() * 0.3), s, s * (0.85 + r() * 0.3))));
    n++;
  }
  spots.forEach((s, i) => { const m = new THREE.InstancedMesh(treeGeometry(40 + i), mat, s.length); s.forEach((q, k) => m.setMatrixAt(k, q)); m.frustumCulled = false; casters.add(m); });
  group.add(casters);

  const can = new THREE.Mesh(canGeometry(), mat); group.add(can);

  // glass and oil
  const L = pts => lathe(pts, 64, 6);
  const glassMat = new THREE.ShaderMaterial({
    uniforms: { ...share(...AIR_UNIFORMS), uOil: lamp.oil }, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    vertexShader: `${AIR} varying vec3 vP,vN; varying float vW; void main(){ vP=position; vN=normal; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); vW=gl_Position.w; }`,
    fragmentShader: `${AIR} varying vec3 vP,vN; varying float vW; uniform float uOil;
      void main(){ writeDepth(vW); vec3 V=normalize(vP-uCam),n=normalize(vN); if(dot(n,V)>0.) n=-n; float f=pow(1.-abs(dot(n,V)),2.6);
        vec3 fl=vec3(1.,.56,.20)*uFlame; vec3 l=normalize(-vP); vec3 r=reflect(V,n);
        vec3 c=vec3(.10,.15,.23)*f*.9+fl*f*.55+fl*pow(max(dot(r,l),0.),30.)*.6; float a=f*.35;
        float side=smoothstep(.93,1.,abs(n.z)); c+=vec3(.16,.22,.32)*side*.25;
        if(vP.y<-.13){ float lev=mix(-.246,-.150,uOil)+sin(vP.z*60.+uTime*3.)*.0006; float o=1.-smoothstep(lev-.0012,lev+.0012,vP.y);
          float thick=abs(dot(n,V)); c+=o*vec3(.50,.155,.014)*(.12+.50*uFlame)*(.25+thick*.6)+vec3(1.,.62,.2)*uFlame*exp(-pow((vP.y-lev)*620.,2.))*.7; a=mix(a,.72,o); }
        gl_FragColor=vec4(c,a); }`,
  });
  const glass = new THREE.Mesh(L([[0.016, -0.25], [0.04, -0.243], [0.062, -0.222], [0.068, -0.195], [0.062, -0.166], [0.04, -0.145], [0.024, -0.135]]), glassMat);
  const chimney = new THREE.Mesh(L([[0.036, -0.066], [0.040, -0.045], [0.047, -0.015], [0.047, 0.012], [0.040, 0.045], [0.031, 0.085], [0.028, 0.13], [0.0285, 0.175], [0.031, 0.18]]), glassMat);
  glass.renderOrder = 3; chimney.renderOrder = 6; group.add(glass, chimney);

  // flame
  const flame = new THREE.Mesh(new THREE.PlaneGeometry(0.12, 0.2), new THREE.ShaderMaterial({
    uniforms: share(...AIR_UNIFORMS), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, side: THREE.DoubleSide,
    vertexShader: `${AIR} varying vec2 vU; varying float vW; void main(){ vU=position.xy; vec3 f=normalize(vec3(uCam.x,0.,uCam.z)); vec3 s=vec3(f.z,0.,-f.x); vec3 p=s*position.x+vec3(0.,position.y,0.); gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); vW=gl_Position.w; }`,
    fragmentShader: `${AIR} varying vec2 vU; varying float vW; void main(){ writeDepth(vW); float k=clamp(uFlame,0.,1.3); vec2 q=vU; float h=mix(.014,.066,k); float y=(q.y+.034)/h;
      q.x+=(vnoise(vec2(uTime*2.3,q.y*18.-uTime*3.))-.5)*.010*smoothstep(.0,1.,y)*(1.6-k);
      float w=mix(.0055,.0125,k)*sqrt(max(y,0.))*pow(max(1.-y,0.),.62)*1.9; float d=abs(q.x)/max(w,1e-4);
      float body=(1.-smoothstep(.55,1.05,d))*step(0.,y)*step(y,1.); float core=(1.-smoothstep(.0,.62,d))*smoothstep(.10,.42,y);
      vec3 c=mix(vec3(1.4,.40,.05),vec3(3.6,2.1,.85),core)*body*smoothstep(.0,.3,y)+vec3(.05,.12,.5)*body*(1.-smoothstep(.0,.35,y));
      float g=exp(-dot(vU,vU)*1700.); c+=vec3(1.,.42,.10)*g*.35*k; float e=smoothstep(.06,.035,abs(vU.x))*smoothstep(.1,.07,abs(vU.y));
      gl_FragColor=vec4(c*(.45+k*.75)*e,1.); }`,
  })); flame.renderOrder = 5; flame.frustumCulled = false; group.add(flame);

  // the light in the window, never smaller than a few pixels
  const glow = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute([0, 0.02, 0], 3)), new THREE.ShaderMaterial({
    uniforms: share(...AIR_UNIFORMS), transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `${AIR} varying float vA; void main(){ gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); float d=gl_Position.w; gl_PointSize=clamp(2.6/(d*uPix),7.,150.);
      vA=uFlame*(.10*smoothstep(3.,16.,d)+.9*smoothstep(80.,900.,d))*(1.-smoothstep(4.9,5.8,uS))*step(uCam.x,0.); }`,
    fragmentShader: `precision highp float; varying float vA; void main(){ float r=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(vec3(1.,.55,.20)*(exp(-r*r*6.)*.6+exp(-r*r*60.)*2.)*vA*(1.-smoothstep(.7,1.,r)),1.); }`,
  })); glow.frustumCulled = false; glow.renderOrder = 7; group.add(glow);

  // frost creeping in from the corners of the glass
  const frost = new THREE.Mesh(new THREE.PlaneGeometry(0.94, 0.96), new THREE.ShaderMaterial({
    uniforms: share(...AIR_UNIFORMS), transparent: true, depthWrite: false, side: THREE.DoubleSide,
    vertexShader: `${AIR} varying vec2 vU; varying float vW; void main(){ vU=position.xy; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); vW=gl_Position.w; }`,
    fragmentShader: `${AIR} varying vec2 vU; varying float vW; void main(){ writeDepth(vW); vec2 q=vU; vec2 pane=vec2(abs(q.x)<.185?abs(q.x)/.174:abs(abs(q.x)-.33)/.137, q.y>.18?abs(q.y-.335)/.145:abs(q.y+.155)/.325);
      float e=pow(max(pane.x,pane.y),3.)*.7+pow(pane.x*pane.y,2.)*.9; float a=0.; vec2 s=q*26.; 
      for(int i=0;i<4;i++){ float n=1.-abs(vnoise(s)*2.-1.); a+=pow(n,7.)/float(i+1); s=mat2(1.4,1.1,-1.1,1.4)*s+3.; }
      float f=smoothstep(.62,1.5,e+a*.22)*(.55+.45*a); vec3 c=vec3(.10,.15,.23)*1.3+vec3(1.,.55,.22)*uFlame*.34*exp(-dot(q+vec2(0.,.18),q+vec2(0.,.18))*7.);
      gl_FragColor=vec4(c*(.8+a*.2),clamp(f,0.,1.)*.62); }`,
  })); frost.position.set(-0.245, 0.18, 0); frost.rotation.y = -Math.PI / 2; frost.renderOrder = 8; group.add(frost);

  // oil, falling
  const stream = new THREE.Mesh(new THREE.CylinderGeometry(0.0016, 0.0011, 1, 8), new THREE.ShaderMaterial({ uniforms: { ...share(...AIR_UNIFORMS), uPour: lamp.pour }, transparent: true,
    vertexShader: `${AIR} varying float vW; varying vec3 vN; void main(){ vN=normal; gl_Position=projectionMatrix*modelViewMatrix*vec4(position,1.); vW=gl_Position.w; }`,
    fragmentShader: `${AIR} varying float vW; varying vec3 vN; uniform float uPour; void main(){ writeDepth(vW); gl_FragColor=vec4(vec3(1.,.52,.12)*(.35+uFlame)*(.6+.4*abs(vN.z)),smoothstep(.5,.9,uPour)); }` })); group.add(stream);

  // snow
  const N = Math.round(6000 * quality), sp = new Float32Array(N * 3); for (let i = 0; i < N * 3; i++) sp[i] = r();
  const snow = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(sp, 3)), new THREE.ShaderMaterial({
    uniforms: share(...AIR_UNIFORMS), transparent: true, depthWrite: false, blending: THREE.AdditiveBlending,
    vertexShader: `${AIR} varying float vA,vW; varying vec3 vC; void main(){ float B=34.; vec3 o=position*B; float s=position.x*7.+position.z*13.;
      o+=vec3(-uTime*(.35+.2*fract(s)),-uTime*(.55+.4*fract(s*3.)),uTime*.12)+.35*vec3(sin(uTime*.7+s*9.),0.,cos(uTime*.6+s*7.));
      vec3 c=uCam+vec3(12.,0.,0.); vec3 p=mod(o-c+B*.5,B)-B*.5+c; 
      gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); vW=gl_Position.w; float d=length(p-uCam); float px=.011/(d*uPix); gl_PointSize=clamp(px,1.6,14.);
      bool indoors=p.x>-.25&&p.x<5.7&&p.z>-1.6&&p.z<3.2&&p.y<2.8;
      vA=min(1.,px*.55)*smoothstep(.3,1.6,d)*smoothstep(17.,10.,d)*(1.-smoothstep(1.6,2.3,uS))*(indoors?0.:1.);
      vC=vec3(.13,.19,.29)+lampLight(p,normalize(-p))*.8; }`,
    fragmentShader: `${AIR} varying float vA,vW; varying vec3 vC; void main(){ writeDepth(vW); float r=length(gl_PointCoord-.5)*2.; gl_FragColor=vec4(vC*vA*(1.-smoothstep(.3,1.,r)),1.); }`,
  })); snow.frustumCulled = false; group.add(snow);

  // chimney smoke
  const sm = new Float32Array(40 * 3); for (let i = 0; i < 40; i++) sm[i * 3] = i / 40;
  const smoke = new THREE.Points(new THREE.BufferGeometry().setAttribute('position', new THREE.BufferAttribute(sm, 3)), new THREE.ShaderMaterial({
    uniforms: share(...AIR_UNIFORMS), transparent: true, depthWrite: false,
    vertexShader: `${AIR} varying float vA,vW,vS; void main(){ float t=fract(position.x+uTime*.035); vS=position.x*50.; vec3 p=vec3(3.7,3.6,1.8)+vec3(-2.2*t*t+.25*sin(t*9.+vS),6.5*t,1.6*t*t+.2*cos(t*7.+vS));
      gl_Position=projectionMatrix*viewMatrix*vec4(p,1.); vW=gl_Position.w; gl_PointSize=clamp((.35+t*1.9)/(length(p-uCam)*uPix),1.,200.); vA=.13*smoothstep(0.,.08,t)*pow(1.-t,1.6)*(1.-smoothstep(2.4,3.2,uS)); }`,
    fragmentShader: `${AIR} varying float vA,vW,vS; void main(){ writeDepth(vW); vec2 q=gl_PointCoord-.5; float r=length(q)*2.; float n=vnoise(q*5.+vS); gl_FragColor=vec4(vec3(.16,.21,.31),vA*smoothstep(1.,.1,r+n*.5-.2)); }`,
  })); smoke.frustumCulled = false; group.add(smoke);

  function update() {
    const t = lamp.pour.value, e = t * t * (3 - 2 * t);
    // from its place on the sill to the filler cap, tipping as it arrives
    can.position.set(0.05 + 0.02 * e, -0.295 + 0.17 * e, -0.27 + 0.085 * e);
    mat.uniforms.uCan.value.set(can.position.x, can.position.z); mat.uniforms.uCanDown.value = 1 - e;
    can.rotation.set(0.55 * Math.max(0, e - 0.3) / 0.7, 0, 0);
    const tip = new THREE.Vector3(0, 0.17, 0.17).applyEuler(can.rotation).add(can.position);
    const len = Math.max(0.002, tip.y + 0.133); stream.visible = t > 0.6; stream.scale.y = len; stream.position.set(tip.x, tip.y - len / 2, tip.z);
  }
  return { group, casters, update };
}

/** One look from the arch, kept. */
export function bakeShadow(renderer, casters) {
  const dir = new THREE.Vector3(0.770, 0.560, -0.305).normalize(), size = 62;
  const cam = new THREE.OrthographicCamera(-size, size, size, -size, 1, 420);
  cam.position.copy(dir).multiplyScalar(210).add(new THREE.Vector3(-8, 0, 0)); cam.lookAt(-8, 0, 0); cam.updateMatrixWorld();
  const rt = new THREE.WebGLRenderTarget(3072, 3072, { type: THREE.FloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  const scene = new THREE.Scene(), parent = casters.parent;
  scene.add(casters);
  scene.overrideMaterial = new THREE.ShaderMaterial({ side: THREE.DoubleSide,
    vertexShader: `void main(){ vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\n p=instanceMatrix*p;\n#endif\n gl_Position=projectionMatrix*modelViewMatrix*p; }`,
    fragmentShader: `void main(){ gl_FragColor=vec4(gl_FragCoord.z,0.,0.,1.); }` });
  renderer.setRenderTarget(rt); renderer.setClearColor(0xffffff, 1); renderer.clear(); renderer.render(scene, cam); renderer.setRenderTarget(null);
  parent.add(casters);
  G.uShadowMap.value = rt.texture;
  G.uShadowMat.value.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse);
}
