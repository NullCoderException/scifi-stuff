// The cabins. Each is one path-traced picture of a whole room, hung back on the shape of the room it was taken of,
// so that you can turn your head and lean. The shaft of light and the dust in it are added live.
import * as THREE from 'three';
import { picture } from './load.js';
const EYE = [0, -2.45, 1.42], rel = ([x, y, z]) => new THREE.Vector3(x - EYE[0], z - EYE[2], -(y - EYE[1])), dir = ([x, y, z]) => new THREE.Vector3(x, z, -y).normalize();
export const spot = rel, WIN = rel([.48, 1.6, 2.0]), RAY = dir([-.25, -.94, -.72]), WR = .34; const LON = 105, LAT = [-74, 66], D = Math.PI / 180;

const VS = `uniform sampler2D uDepth; varying vec3 vP; void main(){ float d=1./(texture2D(uDepth,vec2(uv.x,uv.y)).r*2.4+.1); vP=position*d; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const FS = /* glsl */`precision highp float; varying vec3 vP; uniform sampler2D uMap,uNext; uniform float uMix,uGain,uTime,uBeam,uSoft; uniform vec3 uTint,uCam;
const vec3 W=vec3(${WIN.toArray().map(x => x.toFixed(4)).join(',')}),R=vec3(${RAY.toArray().map(x => x.toFixed(5)).join(',')});
float h(vec3 q){ q=fract(q*.1031); q+=dot(q,q.zyx+31.32); return fract((q.x+q.y)*q.z); } float vn(vec3 p){ vec3 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(mix(h(i),h(i+vec3(1,0,0)),f.x),mix(h(i+vec3(0,1,0)),h(i+vec3(1,1,0)),f.x),f.y),mix(mix(h(i+vec3(0,0,1)),h(i+vec3(1,0,1)),f.x),mix(h(i+vec3(0,1,1)),h(i+vec3(1,1,1)),f.x),f.y),f.z); }
// The picture is looked up by direction from where it was taken. Carrying uv across the mesh instead would bend
// everything near an edge, because the two ends of a triangle there are at different depths.
void main(){ vec3 e=normalize(vP); vec2 vU=vec2(.5+.5*atan(e.x,-e.z)/${(LON * D).toFixed(6)},1.-(asin(e.y)-(${(LAT[0] * D).toFixed(6)}))/${((LAT[1] - LAT[0]) * D).toFixed(6)}); vec3 c=texture2D(uMap,vU).rgb; if(uSoft>.01){ vec3 s=vec3(0.); float a=0.; for(int i=0;i<18;i++){ float r=sqrt((float(i)+.5)/18.)*uSoft; s+=texture2D(uMap,vU+vec2(cos(a),sin(a)*1.5)*r*.0042,3.2*uSoft).rgb; a+=2.39996; } c=s/18.; } c=pow(c,vec3(2.2))*uGain;
  // the shaft: how much of this line of sight runs through it
  vec3 v=vP-uCam; float T=length(v); vec3 d=v/T,o=uCam-W; vec3 a=d-R*dot(d,R),b=o-R*dot(o,R); float A=dot(a,a),B=dot(a,b),C=dot(b,b)-${(WR * WR).toFixed(5)}; float q=B*B-A*C; float l=0.; if(q>0.&&A>1e-6){ q=sqrt(q); float t0=max((-B-q)/A,0.),t1=min((-B+q)/A,T); float wall=(W.z-uCam.z)/d.z; if(wall>0.) t1=min(t1,wall); if(t1>t0){ l=(t1-t0); vec3 m=uCam+d*mix(t0,t1,.5); m-=R*uTime*.02; l*=.45+.55*vn(m*3.+vec3(0.,uTime*.03,0.))+.35*vn(m*9.-uTime*.04); } }
  c+=uTint*l*uBeam; gl_FragColor=vec4(c,1.); }`;
const DV = `attribute vec4 aS; uniform float uTime,uPx; uniform vec3 uCam; varying float vA; void main(){ float t=uTime*(.006+.010*fract(aS.w*7.)); vec3 R=vec3(${RAY.toArray().map(x => x.toFixed(5)).join(',')}); vec3 X=normalize(cross(R,vec3(0.,1.,0.))),Y=cross(R,X); float k=fract(aS.z+t*.3); vec2 q=aS.xy*${WR.toFixed(2)}+.03*vec2(sin(uTime*.21+aS.w*40.),cos(uTime*.17+aS.w*70.)); vec3 p=vec3(${WIN.toArray().map(x => x.toFixed(4)).join(',')})+R*(k*3.3)+X*q.x+Y*q.y+vec3(0.,.05*sin(uTime*.09+aS.w*20.),0.); float r=length(aS.xy); vA=smoothstep(1.,.86,length(q)/${WR.toFixed(2)})*smoothstep(0.,.06,k)*smoothstep(1.,.9,k)*(.35+.65*pow(.5+.5*sin(uTime*(.5+aS.w)+aS.w*90.),3.)); vec4 m=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*m; gl_PointSize=clamp(uPx*(.0011+.0016*fract(aS.w*13.))/-m.z,1.,9.); }`;

export class Cabin {
  constructor(renderer, big) {
    this.r = renderer; this.big = big; this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(56, 1, .05, 30); this.cache = {}; const a = Math.min(8, renderer.capabilities.getMaxAnisotropy()); this.aniso = a;
    const g = new THREE.PlaneGeometry(1, 1, 420, 280), p = g.attributes.position, u = g.attributes.uv; for (let i = 0; i < p.count; i++) { const x = u.getX(i), y = u.getY(i), lo = (x * 2 - 1) * LON * D, la = (LAT[0] + (LAT[1] - LAT[0]) * y) * D; p.setXYZ(i, Math.sin(lo) * Math.cos(la), Math.sin(la), -Math.cos(lo) * Math.cos(la)); u.setY(i, 1 - y); }
    this.u = { uMap: { value: null }, uNext: { value: null }, uDepth: { value: null }, uMix: { value: 0 }, uGain: { value: 1 }, uTime: { value: 0 }, uBeam: { value: .1 }, uSoft: { value: 0 }, uTint: { value: new THREE.Vector3(1, .6, .3) }, uCam: { value: this.cam.position }, uPx: { value: 800 } };
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: FS, uniforms: this.u, side: THREE.DoubleSide })); m.frustumCulled = false; this.scene.add(m);
    const n = 420, S = new Float32Array(n * 4); for (let i = 0; i < n; i++) { const q = Math.sqrt(Math.random()), w = Math.random() * 6.283; S.set([q * Math.cos(w), q * Math.sin(w), Math.random(), Math.random()], i * 4); } const dg = new THREE.BufferGeometry(); dg.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 3), 3)); dg.setAttribute('aS', new THREE.BufferAttribute(S, 4));
    const dust = new THREE.Points(dg, new THREE.ShaderMaterial({ vertexShader: DV, fragmentShader: `varying float vA; uniform vec3 uTint; void main(){ gl_FragColor=vec4(uTint*vA*1.5*smoothstep(.5,.1,length(gl_PointCoord-.5)),0.); }`, uniforms: this.u, transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor })); dust.frustumCulled = false; this.scene.add(dust); this.yaw = this.pitch = this.y = this.p = 0; this.lean = [0, 0];
  }
  load(name) { return this.cache[name] ??= Promise.all([picture(`assets/${name}${this.big ? '' : '-small'}.webp`, { mips: true, aniso: this.aniso }), picture(`assets/${name}-depth.png`)]); }
  async enter(name) { const [m, d] = await this.load(name); this.u.uMap.value = m; this.u.uDepth.value = d; const his = name.startsWith('dov'); this.name = name; this.u.uTint.value.set(...(his ? [1, .52, .19] : [.72, .87, 1])); this.u.uBeam.value = his ? .085 : .12; }
  drop(name) { const c = this.cache[name]; if (c && name !== this.name) { delete this.cache[name]; c.then(a => a.forEach(t => { t.image?.close?.(); t.dispose(); })); } }
  /** Where a thing in the room is on screen, or null when it's behind you. */
  project(at, W, H) { const v = spot(at).project(this.cam); return v.z > 1 ? null : [(v.x * .5 + .5) * W, (.5 - v.y * .5) * H]; }
  update(t, dt, W, H, { shift = 0, push = 0, soft = 0 }) {
    const k = 1 - Math.exp(-dt * 5); this.y += (this.yaw - this.y) * k; this.p += (this.pitch - this.p) * k; const c = this.cam, tall = W / H < .8; c.fov = (tall ? 66 : 56) - push * 22; c.aspect = W / H; c.updateProjectionMatrix(); c.position.set(this.lean[0] * .045 + .006 * Math.sin(t * .37), this.lean[1] * -.03 + .005 * Math.sin(t * .53), -.03 * Math.sin(t * .21) * .3 - push * .10);
    const aim = Math.atan2(-WIN.x, -WIN.z), up = Math.atan2(WIN.y, -WIN.z); c.rotation.set((-.10 + this.p) * (1 - push) + up * push, (shift + this.y) * (1 - push) + aim * push, 0, 'YXZ'); c.updateMatrixWorld(); this.u.uTime.value = t; this.u.uSoft.value = soft; this.u.uPx.value = H * this.r.getPixelRatio();
  }
}
