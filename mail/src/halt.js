// The platform: everything within reach, the two ships, and three thousand letters.
import * as THREE from 'three';
import { model } from './load.js';
import { F, mat } from './air.js';
import { DECK } from './farrow.js';
import { SUNDAYS_LEFT, landsOn, CAUGHT, aboard } from './physics.js';
import { hand } from './sheet.js';
import { SUNDAYS } from './story.js';

const lerp = (a, b, t) => a + (b - a) * t;
export const DOOR = new THREE.Vector3(3.55, DECK, -6.2);                       // where the step is, once a ship is in
const N = { uNear: { value: null }, uNearMat: { value: new THREE.Matrix4() }, uDoorMap: { value: null }, uDoorMat: { value: new THREE.Matrix4() }, uDoor: { value: 0 }, uShip: { value: new THREE.Vector3() }, uLamps: { value: 1 }, uDust: { value: 0 }, uIn: { value: new THREE.Vector3(1, .62, .30) } };
const LIGHT = /* glsl */`
uniform sampler2D uNear,uDoorMap; uniform mat4 uNearMat,uDoorMat; uniform float uDoor,uLamps,uDust; uniform vec3 uIn;
float look(sampler2D m,mat4 M,vec3 p,float bias,float soft){ vec4 h=M*vec4(p,1.); if(h.w<=0.) return 0.; vec3 q=h.xyz/h.w; if(any(lessThan(q,vec3(.001)))||any(greaterThan(q,vec3(.999)))) return 1.; float s=0.; float a=6.283*hash12(gl_FragCoord.xy+fract(uTime)*61.); vec2 r=vec2(cos(a),sin(a)); vec2 px=soft/vec2(textureSize(m,0)); for(int i=0;i<8;i++){ float k=sqrt((float(i)+.5)/8.); s+=step(q.z-bias,texture2D(m,q.xy+r*k*px).r); r=mat2(-.737,.675,-.675,-.737)*r; } return s/8.; }
vec3 lights(vec3 p,vec3 n,float open,out float sun){                       // everything that shines on the platform
  sun=uSun.y>-.05?look(uNear,uNearMat,p+n*.02,.0009,2.2):0.; sun=mix(sun,.4+.6*sun,uLapse*.6); vec3 c=uSunCol*max(dot(n,uSun),0.)*sun+uAmb*open*(.6+.4*n.y)+uSunCol*.04*open;
  for(int i=0;i<3;i++){ vec3 l=vec3(-3.05,${DECK.toFixed(1)}+3.2,-(float(i)<.5?1.9:4.6+9.9*float(i)))-p; float d=dot(l,l); l/=sqrt(d); c+=vec3(1.,.60,.28)*uLamps*3.4*(max(dot(n,l),0.)*.9+.1*open)*smoothstep(-.1,.45,l.y)/(d*.35+.6); }
  if(uDoor>.001){ vec3 l=vec3(${(DOOR.x + 1.6).toFixed(2)},${(DECK + 1.75).toFixed(2)},${DOOR.z.toFixed(2)})-p; float d=dot(l,l); l/=sqrt(d); c+=uIn*uDoor*7.*max(dot(n,l)*.85+.15,0.)*look(uDoorMap,uDoorMat,p+n*.03,.0016,5.)*smoothstep(${(DOOR.x + .1).toFixed(2)},${(DOOR.x - .3).toFixed(2)},p.x)/(d*.13+.55); }
  return c; }`;
const THING_V = /* glsl */`attribute vec4 aNor,aCol,aLook; varying vec3 vP,vN,vC,vO; varying vec4 vL; void main(){ vec4 p=modelMatrix*vec4(position,1.); vP=p.xyz; vO=position; vN=mat3(modelMatrix)*(aNor.xyz/(THINGS)); vC=aCol.rgb*aCol.rgb; vL=vec4(aLook.xyz,aCol.a); gl_Position=projectionMatrix*viewMatrix*p; }`;
const THING_F = LIGHT + /* glsl */`
varying vec3 vP,vN,vC,vO; varying vec4 vL; uniform float uKind,uGlow;
uniform vec3 uShip;
void main(){ if(uKind==3.){ vec3 q=vP-uShip; if(q.x<0.&&abs(q.z+6.2)<.945&&q.y>.0&&q.y<2.84) discard; } vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec3 v=vP-uCam; float dist=length(v); vec3 V=v/dist; vec3 alb=vC; float rough=vL.x,metal=vL.y,em=vL.z*8.,open=vL.w*vL.w;
  float g=vnoise(vP.xz*31.+vP.y*17.),g2=vnoise(vP.zy*7.+vP.x*5.); alb*=.80+.28*g+.14*g2;
  if(uKind==1.){ float w=fbm(vP.xz*1.3),m=smoothstep(.62,.80,fbm(vP.xz*2.7+4.)+.35*(1.-open)); alb*=.50+.42*w; float moss=m*smoothstep(-.2,.6,uForest)*(1.-smoothstep(200.,1200.,uSnow-1100.)*0.); alb=mix(alb,vec3(.085,.105,.035),moss*.55*step(.5,n.y)); float worn=smoothstep(.9,.0,abs(vP.x-.9)/1.4); alb*=1.+.10*worn; float sn=smoothstep(500.,100.,uSnow); alb=mix(alb,vec3(.82,.86,.92),sn*smoothstep(.3,.8,n.y)); }
  float sun; vec3 L=lights(vP,n,open,sun); vec3 col=alb*L*(1.-metal*.75); vec3 F0=mix(vec3(.035),vC,metal); vec3 R=reflect(V,n); float fr=pow(1.-max(dot(-V,n),0.),5.); vec3 Fz=F0+(1.-F0)*fr*(1.-rough); float gl=1.-rough;
  col+=sky(normalize(vec3(R.x,abs(R.y)*.9+.05,R.z)),0.)*Fz*open*gl; vec3 H=normalize(uSun-V); float e=exp2(2.+9.*gl); col+=uSunCol*sun*pow(max(dot(n,H),0.),e)*e*.05*Fz*step(0.,dot(n,uSun)); 
  if(uDoor>.001){ vec3 l=normalize(vec3(${(DOOR.x + 1.6).toFixed(2)},${(DECK + 1.75).toFixed(2)},${DOOR.z.toFixed(2)})-vP); vec3 h=normalize(l-V); col+=uIn*uDoor*pow(max(dot(n,h),0.),e*.5)*e*.03*Fz; }
  if(uKind==4.){ vec3 q=vP-uShip; float a=(.35+.65*max(n.y*.3+.7,0.))*(.55+.6*smoothstep(-7.2,-5.2,q.x)); col=alb*uIn*uDoor*2.6*a*mix(.5,1.,open); }
  if(em>.5) col=vC*uGlow;
  col=haze(col,vP); gl_FragColor=vec4(col,1.); }`;
// The letters. Each has a place to land and a moment to land there; between the two it does what paper does.
const POST_V = /* glsl */`
attribute vec4 iRest,iWhen; uniform float uDay,uHere; varying vec3 vP,vN; varying vec2 vU; varying float vR,vAir; 
mat3 turn(vec3 a,float t){ float c=cos(t),s=sin(t),k=1.-c; return mat3(c+a.x*a.x*k,a.x*a.y*k+a.z*s,a.x*a.z*k-a.y*s,a.y*a.x*k-a.z*s,c+a.y*a.y*k,a.y*a.z*k+a.x*s,a.z*a.x*k+a.y*s,a.z*a.y*k-a.x*s,c+a.z*a.z*k); }
void main(){ float t=(uDay-iWhen.x)/iWhen.y; if(t<=0.||uHere<.5){ gl_Position=vec4(2.,2.,2.,1.); return; } float k=1.-min(t,1.); vAir=smoothstep(0.,.03,k); float h=k*iWhen.w; float r=iWhen.z,s=fract(r*7.13)*2.-1.,w=uTime*(1.1+r)+r*40.;
  vec3 q=vec3(position.xy*vec2(.074,.105)*2.,0.); float fly=smoothstep(0.,.10,k); q.z+=(.020*cos(position.x*2.6+r*9.)*(1.+2.*fly*sin(w*2.1))+.014*position.y*position.y*s)*(.35+fly)+.004;
  vec3 n=vec3(.10*sin(position.x*3.+r*9.),0.,1.); mat3 lie=mat3(cos(iRest.w),0.,-sin(iRest.w), -sin(iRest.w),0.,-cos(iRest.w), 0.,1.,0.); mat3 T=turn(normalize(vec3(sin(r*50.),.35,cos(r*31.))),fly*(2.6*sin(w*.8)+w*.9*step(.6,fract(r*3.7)))); q=T*lie*q; vN=T*lie*n;
  vec3 c=iRest.xyz+vec3(fly*(sin(w*.9)*.55+k*7.*sin(r*9.))-k*k*9.,h,fly*(cos(w*.7+r*3.)*.55+k*6.*cos(r*17.))-k*k*14.); vP=c+q; vU=uv; vR=r; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const POST_F = LIGHT + /* glsl */`
varying vec3 vP,vN; varying vec2 vU; varying float vR,vAir; uniform sampler2D uPages;
void main(){ vec3 n=normalize(vN); bool back=!gl_FrontFacing; if(back) n=-n; vec2 cell=vec2(floor(fract(vR*13.7)*6.),floor(fract(vR*29.3)*4.)); vec2 u=vU; if(back) u.x=1.-u.x; vec2 st=(cell+clamp(u,.004,.996))/vec2(6.,4.); float ink=textureGrad(uPages,st,dFdx(vU)/vec2(6.,4.),dFdy(vU)/vec2(6.,4.)).r; if(back) ink=mix(1.,ink,.13);
  vec3 alb=mix(vec3(.045,.06,.16),vec3(.80,.745,.62)*(.92+.12*fract(vR*5.3)),ink); float s,s2; vec3 L=lights(vP,n,.9,s)+lights(vP,-n,.8,s2)*vec3(.34,.27,.18)*vAir; float edge=min(min(vU.x,1.-vU.x)/.7,min(vU.y,1.-vU.y)); L*=mix(mix(.62,1.,smoothstep(0.,.05,edge)),1.,vAir); gl_FragColor=vec4(haze(alb*L,vP),1.); }`;

export async function buildHalt(renderer, quality = 1) {
  const M = await model('halt'), scene = new THREE.Scene(), casters = new THREE.Scene(), out = {}, dark = new THREE.ShaderMaterial({ vertexShader: `void main(){ gl_Position=projectionMatrix*viewMatrix*modelMatrix*vec4(position,1.); }`, fragmentShader: `void main(){ gl_FragColor=vec4(1.); }`, side: THREE.DoubleSide, colorWrite: false }); const board = timetable(renderer);
  const put = (name, kind = 0, parent = scene) => { const m = M[name], glow = { value: 1 }, hold = new THREE.Group(), o = new THREE.Mesh(m.geo, mat(THING_V.replace('THINGS', `vec3(${m.size.toArray().map(x => Math.max(x, 1e-3).toFixed(5)).join(',')})*vec3(${m.size.toArray().map(x => Math.max(x, 1e-3).toFixed(5)).join(',')})*1.`), THING_F, { ...N, uKind: { value: kind }, uGlow: glow }, { side: THREE.DoubleSide })); o.position.copy(m.lo); o.scale.copy(m.size); o.frustumCulled = false; hold.add(o); hold.glow = glow; hold.caster = new THREE.Mesh(m.geo, dark); hold.caster.frustumCulled = false; hold.caster.matrixAutoUpdate = false; hold.body = o; casters.add(hold.caster); parent.add(hold); out[name] = hold; return hold; };
  for (const [n, k] of [['deck', 1], ['lamps', 0], ['bulbs', 0], ['bench', 0], ['sign', 0], ['ines', 0], ['master', 0], ['broom', 0], ['dov', 0], ['lemon', 0]]) put(n, k).position.y = DECK;
  const ship = new THREE.Group(); scene.add(ship); for (const n of ["ship", "door", "inside"]) put(n, { ship: 3, door: 0, inside: 4 }[n], ship); out.vessel = ship; out.master.add(out.broom); out.broom.position.set(.02, .99, -.40);
  // boards
  { const s = mat(`varying vec3 vP; varying vec2 vU; void main(){ vU=uv; vP=(modelMatrix*vec4(position,1.)).xyz; gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`, LIGHT + `varying vec3 vP; varying vec2 vU; uniform sampler2D uT; void main(){ float s; vec3 a=texture2D(uT,vU).rgb; a*=a; gl_FragColor=vec4(haze(a*lights(vP,vec3(0.,0.,1.),1.,s),vP),1.); }`, { ...N, uT: { value: board } }); for (const [w, h, y, u0, u1] of [[1.92, .48, 2.05, .62, 1], [1.42, .74, 1.18, 0, .60]]) { const g = new THREE.PlaneGeometry(w, h), a = g.attributes.uv; for (let i = 0; i < 4; i++) a.setY(i, lerp(u0, u1, a.getY(i))); const o = new THREE.Mesh(g, s); o.position.set(-2.75, DECK + y, -8.6 + .038); o.frustumCulled = false; scene.add(o); } }
  // the post
  const c = SUNDAYS_LEFT, P = new Float32Array(c * 4), W = new Float32Array(c * 4), pile = new Map(); let seed = 5; const r = () => { seed = seed * 16807 % 2147483647; return seed / 2147483647; };
  for (let i = 0; i < c; i++) { let x, z; const q = r(); if (q < .30) { x = -.9 + (r() + r() - 1) * 2.4; z = -3.4 - (r() + r() - 1) * 2.6; } else if (q < .44) { x = -3.85 + r() * r() * 1.3; z = -r() * 15 + 2; } else { x = -3.9 + r() * 7.3; z = 3 - 18 * r() ** 1.2; } if (x > -1.95 && x < .3 && z > -4.25 && z < -3.55 && r() < .75) { x += r() < .5 ? -1.5 : 1.4; } const k = `${Math.round(x / .3)},${Math.round(z / .3)}`, n = (pile.get(k) || 0) + 1; pile.set(k, n); const seat = x > -2 && x < .18 && z < -3.62 && z > -4.1; P.set([Math.min(3.45, Math.max(-3.92, x)), DECK + (seat ? .475 : .003) + n * .0045, z, r() * 6.28], i * 4); const year = CAUGHT + (aboard('dov') - CAUGHT) * (i + 1) / c; W.set([landsOn(year), 1.0 + .5 * r(), r(), 15 + 9 * r()], i * 4); }
  const quad = new THREE.PlaneGeometry(1, 1, 5, 7), g = new THREE.InstancedBufferGeometry(); g.index = quad.index; for (const k in quad.attributes) g.setAttribute(k, quad.attributes[k]); { } g.setAttribute('iRest', new THREE.InstancedBufferAttribute(P, 4)); g.setAttribute('iWhen', new THREE.InstancedBufferAttribute(W, 4)); g.instanceCount = c;
  const day = { value: -1 }, here = { value: 0 }, post = new THREE.Mesh(g, mat(POST_V, POST_F, { ...N, uDay: day, uHere: here, uPages: { value: pages(renderer) } }, { side: THREE.DoubleSide })); post.frustumCulled = false; scene.add(post); out.post = { day, here, mesh: post };

  // ---- shadows: the sun's, and the one that comes out of the door
  const mk = s => new THREE.WebGLRenderTarget(s, s, { depthTexture: new THREE.DepthTexture(s, s, THREE.UnsignedIntType), minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }), a = mk(quality > .7 ? 2048 : 1024), b = mk(quality > .7 ? 2048 : 1024); N.uNear.value = a.depthTexture; N.uDoorMap.value = b.depthTexture;
  const sun = new THREE.OrthographicCamera(-15, 15, 15, -15, 1, 160), lamp = new THREE.PerspectiveCamera(96, 1, .25, 30), bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1), mid = new THREE.Vector3(0, DECK, -7); lamp.position.set(DOOR.x + 1.6, DECK + 1.75, DOOR.z); lamp.lookAt(DOOR.x - 5, DECK + .1, DOOR.z + .7); lamp.updateMatrixWorld(); N.uDoorMat.value.copy(bias).multiply(lamp.projectionMatrix).multiply(lamp.matrixWorldInverse);
  Object.assign(out, { scene, N,
    cast() {
      scene.updateMatrixWorld(); const shown = o => { for (; o; o = o.parent) if (!o.visible) return false; return true; }; for (const k in out) { const h = out[k]; if (h?.caster) { h.caster.visible = shown(h); h.caster.matrix.copy(h.body.matrixWorld); } }
      if (F.uSun.value.y > -.05) { sun.position.copy(mid).addScaledVector(F.uSun.value.clone().setY(Math.max(.05, F.uSun.value.y)).normalize(), 90); sun.lookAt(mid); sun.updateMatrixWorld(); N.uNearMat.value.copy(bias).multiply(sun.projectionMatrix).multiply(sun.matrixWorldInverse); renderer.setRenderTarget(a); renderer.clear(); renderer.render(casters, sun); }
      if (N.uDoor.value > .001) { const s = ['ship', 'door', 'inside', 'deck'].map(k => out[k].caster); s.forEach(q => { q.visible = false; }); renderer.setRenderTarget(b); renderer.clear(); renderer.render(casters, lamp); }
    },
    /** 0 is a star over the bay, 1 is alongside. */
    berth(t, away = 0) { ship.visible = t > .001 && away < 1; const e = 1 - (1 - t) ** 3; ship.position.set(DOOR.x + 7.62 + (1 - e) * 240 + away ** 2 * 60, DECK + (1 - e) ** 1.3 * 420 + away ** 2 * 380, (1 - e) * -2600 - away ** 2 * 1800); N.uShip.value.copy(ship.position); ship.rotation.set((1 - e) * .14, Math.PI * 0 + (1 - e) * .10, 0); },
  });
  return out;
}

function timetable(renderer) {
  const c = document.createElement('canvas'); c.width = 1024; c.height = 1024; const x = c.getContext('2d'); x.fillStyle = '#12382c'; x.fillRect(0, 0, 1024, 1024); x.fillStyle = '#f1e8cf'; x.textBaseline = 'middle'; x.textAlign = 'center'; x.font = '600 138px Overpass, sans-serif'; x.save(); x.scale(1, 1.53); x.fillText('Farrow Halt', 512, 200 / 1.53, 960); x.restore(); x.strokeStyle = '#f1e8cf'; x.lineWidth = 7; x.strokeRect(20, 20, 984, 350);
  x.fillStyle = '#f3ecd8'; x.fillRect(0, 410, 1024, 614); x.fillStyle = '#17251f'; x.font = '600 74px Overpass, sans-serif'; x.fillText('Arrivals', 512, 478); x.fillRect(50, 528, 924, 5); x.textAlign = 'left'; for (const [i, [a, b, d]] of [['4.00', 'Mill Road', 'Year 40,000'], ['4.30', 'Quarry Road', 'Year 40,000']].entries()) { const y = 612 + i * 118; x.font = '600 76px Overpass, sans-serif'; x.fillText(a, 56, y); x.fillText(b, 250, y); x.font = '400 46px Overpass, sans-serif'; x.textAlign = 'right'; x.fillText(d, 968, y); x.textAlign = 'left'; } x.fillRect(50, 800, 924, 3); x.font = '400 48px Overpass, sans-serif'; x.fillText('No other services.', 56, 868); x.fillText('Please use the bench.', 56, 938);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); return t;
}
/** Twenty-four of his Sundays, small, for the ones that are only passing. */
function pages(renderer) {
  const c = document.createElement('canvas'); c.width = 6 * 340; c.height = 4 * 480; const x = c.getContext('2d'); x.fillStyle = '#fff'; x.fillRect(0, 0, c.width, c.height); x.fillStyle = '#000'; for (let i = 0; i < 24; i++) hand(x, 'dov', `Ines,\n\n${SUNDAYS[(i * 5) % SUNDAYS.length][1]}\n\n${i % 3 ? SUNDAYS[(i * 7 + 3) % SUNDAYS.length][1] + '\n\n' : ''}Dov`, (i % 6) * 340 + 34, Math.floor(i / 6) * 480 + 52, 276, 24);
  const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); return t;
}
