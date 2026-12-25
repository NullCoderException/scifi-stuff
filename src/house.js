// The house. Everything here is in metres, and the lamp flame is at (0,0,0).
import * as THREE from 'three';
import { noise2, fbm2, rng } from './noise.js';
import { G, share } from './world.js';
import { AIR, AIR_UNIFORMS } from './air.js';
import { groundHeight, GROUND_Y } from './ring.js';
import { plant } from './trees.js';
import { buildCabin, SHINE, env, canSpot } from './cabin.js';

export const lamp = { oil: { value: 0.12 }, pour: { value: 0 } };

// material kinds, read by the shader
const PLAIN = 0, TREE = 5, BRASS = 6;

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
${SHINE}
void main(){
  writeDepth(vW);
  vec3 n=normalize(vN); vec3 toP=vPos-uCam; float dist=length(toP); vec3 V=toP/dist;
  float foot=dist*uPix; vec3 alb=vC; float gloss=0.;
  bool inside=vPos.x>-.235&&vPos.x<5.66&&vPos.z>-1.58&&vPos.z<3.18&&vPos.y<1.33+1.33*(1.-abs(vPos.z-.8)/2.4);
  if(vK<.5){ alb*=.9+.2*vnoise(vPos.xy*9.+vPos.z*7.); }
  else if(vK<5.5){ alb*=.7+.7*vSeed; alb*=.75+.5*vnoise(vL.xz*7.+vL.y*5.); }
  else if(vK<6.5){ gloss=1.; n=normalize(n+(vec3(vnoise(vPos.zy*160.),vnoise(vPos.xz*170.+3.),vnoise(vPos.xy*150.+7.))-.5)*.10); }
  // snow settles on whatever faces up, outside
  float up=n.y+(vnoise(vPos.xz*3.)+vnoise(vPos.xz*11.+vPos.y*5.)*.5-.75)*.5;
  float sn=(inside||vK==4.||vK==6.)?0.:smoothstep(.42,.72,up);
  if(vK>4.5&&vK<5.5) sn=smoothstep(.42,.80,up+vL.y*.02);
  alb=mix(alb,vec3(.80,.86,.95),sn);
  vec3 col;
  if(inside){ col=alb*lampLight(vPos,n)+alb*vec3(.16,.080,.036)*uFlame; 
    if(gloss>0.){ vec3 h=reflect(V,n); vec3 l=normalize(-vPos); float nv=max(dot(n,-V),0.); vec3 F=vC*1.2+(1.-vC)*pow(1.-nv,5.);
      col=col*.10+roomAt(vPos,h,1.2)*F+vec3(1.,.62,.33)*uFlame*2.6/(dot(vPos,vPos)+.55)*min(ggx(max(dot(n,normalize(l-V)),0.),.035),30.)*max(dot(n,l),0.)*.25*F; }
    float win=smoothstep(.55,-.2,vPos.x)*max(-n.x*.8+n.y*.25+.1,0.); col+=alb*vec3(.055,.095,.17)*win*(1.-gloss*.7); }
  else { float sh=dist<250.?shadow(vPos,n):1.; col=nightLight(alb,n,vPos,sh)+alb*lampLight(vPos,n);
    if(vK>4.5){ float rimL=pow(1.-max(dot(-V,n),0.),2.5)*max(dot(V,ARCH_DIR),0.); col+=ARCH_COL*alb*rimL*.55*sh; } }
  float tau=airDepth(uCam.y+1.35,vPos.y+1.35,dist,abs(V.y),1.); vec3 haze=airGlow(normalize(vec3(V.x,max(V.y,0.),V.z)));
  col=mix(haze,col,exp(-tau));
  gl_FragColor=vec4(max(col,0.),1.);
}`;

function fenceGeometry() {
  const b = new Builder(), r = rng(5);
  // fence, down toward the path
  for (let i = 0; i < 15; i++) { const x = -3.2 - i * 1.9, z = -3.4 - i * 0.28 + Math.sin(i) * 0.12, y = groundHeight(x, z)[0] + GROUND_Y; b.box(x - 0.05, x + 0.05, y - 0.3, y + 0.85, z - 0.05, z + 0.05, 0x4a3a2c, PLAIN, [0, i, (r() - 0.5) * 0.12]);
    if (i < 14 && i !== 8) { const x2 = x - 1.9, z2 = -3.4 - (i + 1) * 0.28 + Math.sin(i + 1) * 0.12, y2 = groundHeight(x2, z2)[0] + GROUND_Y; for (const h of [0.35, 0.68]) b.bar([x, y + h, z], [x2, y2 + h, z2], 0.028, 0x54402e); } }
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
  const mat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: { ...share(...AIR_UNIFORMS), uEnv: env }, side: THREE.DoubleSide });
  const house = new THREE.Mesh(fenceGeometry(), mat); casters.add(house, buildCabin());

  // forest
  const r = rng(11), spots = [];
  let guard = 0; const want = Math.round(1500 * quality);
  let n = 0;
  while (n < want && guard++ < 90000) {
    const a = r() * Math.PI * 2, d = 11 + Math.pow(r(), 1.7) * 620, x = Math.cos(a) * d + 2, z = Math.sin(a) * d;
    if (x < 1 && Math.abs(z - 1.5) < 8 + -x * 0.36) continue;                          // where we stand
    if (x > 0 && z < 0.10 * x - 4 && z > -0.62 * x - 9) continue;                       // the view down the valley
    if (fbm2(x / 70 + 3, z / 70, 3) + 0.10 < r() * 0.4) continue;
    const [h, w] = groundHeight(x, z); if (w < 3) continue;
    const s = 0.55 + r() * 0.85;
    spots.push({ d: Math.hypot(x + 8, z), m: new THREE.Matrix4().compose(new THREE.Vector3(x, h + GROUND_Y - 0.25, z), new THREE.Quaternion().setFromEuler(new THREE.Euler((r() - .5) * .06, r() * 6.3, (r() - .5) * .06)), new THREE.Vector3(s * (0.85 + r() * 0.3), s, s * (0.85 + r() * 0.3))) });
    n++;
  }
  casters.add(plant(spots, quality < 0.7));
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
    canSpot.at.value.set(can.position.x, can.position.z); canSpot.down.value = 1 - e;
    can.rotation.set(0.55 * Math.max(0, e - 0.3) / 0.7, 0, 0);
    const tip = new THREE.Vector3(0, 0.17, 0.17).applyEuler(can.rotation).add(can.position);
    const len = Math.max(0.002, tip.y + 0.133); stream.visible = t > 0.6; stream.scale.y = len; stream.position.set(tip.x, tip.y - len / 2, tip.z);
  }
  return { group, casters, update, veil: [can, glass, chimney, flame, glow, frost, stream, snow, smoke] };
}

/** One look from the arch, kept. */
export function bakeShadow(renderer, casters) {
  const dir = new THREE.Vector3(0.770, 0.560, -0.305).normalize(), size = 62;
  const cam = new THREE.OrthographicCamera(-size, size, size, -size, 1, 420);
  cam.position.copy(dir).multiplyScalar(210).add(new THREE.Vector3(-8, 0, 0)); cam.lookAt(-8, 0, 0); cam.updateMatrixWorld();
  const rt = new THREE.WebGLRenderTarget(3072, 3072, { type: THREE.FloatType, format: THREE.RedFormat, minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter });
  const scene = new THREE.Scene(), parent = casters.parent;
  scene.add(casters); const over = new THREE.ShaderMaterial({ side: THREE.DoubleSide,
    vertexShader: `void main(){ vec4 p=vec4(position,1.);\n#ifdef USE_INSTANCING\n p=instanceMatrix*p;\n#endif\n gl_Position=projectionMatrix*modelViewMatrix*p; }`,
    fragmentShader: `void main(){
#ifdef USE_REVERSED_DEPTH_BUFFER
 gl_FragColor=vec4(1.-gl_FragCoord.z,0.,0.,1.);
#else
 gl_FragColor=vec4(gl_FragCoord.z,0.,0.,1.);
#endif
 }` });
  const own = []; casters.traverse(o => { if (o.isMesh) { own.push([o, o.material]); o.material = o.userData.depth || over; } });
  renderer.setRenderTarget(rt); renderer.setClearColor(0xffffff, 1); renderer.clear(); renderer.render(scene, cam); renderer.setRenderTarget(null);
  own.forEach(([o, m]) => { o.material = m; }); parent.add(casters);
  G.uShadowMap.value = rt.texture;
  const plain = new THREE.OrthographicCamera(-size, size, size, -size, 1, 420);      // rendering may have reversed the depth in cam's own matrix
  G.uShadowMat.value.multiplyMatrices(plain.projectionMatrix, cam.matrixWorldInverse);
}
