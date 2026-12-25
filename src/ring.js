// The ring. One mesh covers everything from the snow outside the door to the far side
// of the world: grid spacing grows with distance from the lamp, so detail is always
// where the zoom is.
import * as THREE from 'three';
import { noise2, fbm2, ridged2, rng } from './noise.js';
import { G, share, RING_R, RING_W, smooth, lerp } from './world.js';
import { AIR, AIR_UNIFORMS } from './air.js';

const HW = RING_W / 2, HALF = Math.PI * RING_R;
export const GROUND_Y = -1.35;
export const LAKE = -46;
const TOP_OCT = 25;                 // 2^25 m: continents

/** Height near the house, metres above the doorstep. */
function valley(x, z) {
  const r = Math.hypot(x, z);
  const mz = 700 * Math.sin(x / 4300 + 0.35) * smooth(300, 5000, Math.abs(x)) - 160;
  const off = Math.abs(z - mz);
  const wall = smooth(620, 6800, off + 420 * noise2(x / 1900, z / 1900));
  const peaks = ridged2(x / 6100 + 4.2, z / 6100 + 1.7, 8);
  let h = -61 + 15 * fbm2(x / 900, z / 900, 5);
  h += wall * (420 + 3100 * peaks * peaks * 1.5) + smooth(210, 2300, off) * 230 * (0.45 + fbm2(x / 1300 + 9, z / 1300, 4));
  h += smooth(260, -900, x) * 34 + smooth(-150, -3500, x) * 240;
  h += smooth(9000, 30000, x) * 40;
  const knoll = 1 - smooth(26, 430, r + 60 * noise2(x / 130, z / 130) * smooth(20, 90, r));
  const drift = 0.9 * fbm2(x / 26, z / 26, 3) * smooth(9, 40, r) - 0.012 * Math.max(0, r - 8);
  return lerp(h, drift, knoll);
}
/** Height everywhere. Returns metres and signed "above water". */
export function groundHeight(x, z) {
  const r = Math.max(Math.abs(x), Math.abs(z));
  const rr = Math.hypot(x, z) * (1 + 0.45 * noise2(x / 3.3e4 + 7, z / 3.3e4));
  const near = 1 - smooth(2e4, 7.5e4, Math.max(rr, r * 0.75));
  let h = 0, w = 0;
  if (near > 0) {
    const v = valley(x, z);
    h = Math.max(v, LAKE); w = v - LAKE;
  }
  if (near < 1) {
    const k = Math.log2(Math.max(0.15 * r, 1));
    let c = 0.16 * Math.exp(-((r / 5e6) ** 2)) + 0.03;
    for (let j = TOP_OCT; j >= 12; j--) {
      const own = Math.min(1, Math.max(0, j - k));      // octaves finer than the mesh belong to the shader
      if (own <= 0) break;
      const cell = 2 ** j;
      c += own * 0.42 * Math.pow(2, (j - TOP_OCT) * 0.62) * noise2(x / cell + j * 7.31, z / cell - j * 3.17);
    }
    const ww = c * 9000;
    const mm = smooth(0.05, 0.4, fbm2(x / 2.6e6 + 3, z / 2.6e6, 4) + 0.40 * Math.exp(-((rr / 2.6e5) ** 2)));
    const g = ww > 0 && r < 4e6 ? (1 - smooth(4e5, 4e6, r)) * (Math.min(ww, 1500) * 0.4 + mm * smooth(0, 500, ww) * 4200 * ridged2(x / 3.1e4, z / 3.1e4, 5)) : 0;
    h = lerp(g, h, near); w = lerp(ww, w, near);
  }
  const rim = smooth(HW * 0.9925, HW * 0.999, Math.abs(z));
  return [h + rim * 9e5, w + rim * 1e5];
}

function axis(max, q) {
  const out = [0]; let r = 0;
  while (r < max) {
    const dense = smooth(500, 1500, r) * (1 - smooth(3.5e4, 9e4, r));
    r += Math.max(3 / q, r * lerp(0.055, 0.0135, dense) / q);
    out.push(Math.min(r, max));
  }
  return [...out.slice(1).reverse().map(v => -v), ...out];
}

const VERT = /* glsl */`
${AIR}
attribute vec4 aP; attribute vec2 aSlope;
centroid varying vec3 vPos,vN,vUp; centroid varying vec4 vP; centroid varying float vW;
void main(){
  float h=aP.z+${GROUND_Y.toFixed(3)};
  vPos=ringPos(aP.x,aP.y,h); vP=aP; vUp=ringUp(aP.x);
  vN=normalize(vUp-aSlope.x*ringTan(aP.x)-aSlope.y*vec3(0,0,1));
  gl_Position=projectionMatrix*modelViewMatrix*vec4(vPos,1.);
  vW=gl_Position.w;
}`;

const FRAG = /* glsl */`
${AIR}
// centroid: at a ridge line MSAA would otherwise evaluate these outside the triangle
centroid varying vec3 vPos,vN,vUp; centroid varying vec4 vP; centroid varying float vW;

// Fractal noise with cells between top (metres) and the pixel footprint: value, gradient.
vec3 windowed(vec2 p,float top,float foot,float rough){
  float k=log2(top),j0=floor(k),f=k-j0; vec3 s=vec3(0.);
  for(int i=0;i<8;i++){
    float j=j0+1.-float(i), c=exp2(j); if(c<foot*1.4) break;
    float w=(i==0?f:1.)*smoothstep(foot*1.4,foot*4.,c);
    vec3 n=noised(p/c+vec2(j*7.31,-j*3.17));
    float a=w*exp2((j-j0)*rough); s+=vec3(n.x*a,n.yz*a);
  }
  return s;
}
// Arch as seen in the lake: ray against the inside of the ring, from the bottom.
vec3 archSky(vec3 d){
  vec3 sky=airGlow(d);
  float t=2.*d.y/max(d.x*d.x+d.y*d.y,1e-4);
  float z=d.z*t*R; float x=atan(d.x*t,1.-d.y*t);
  vec3 up=vec3(-sin(x),cos(x),0.);
  float day=smoothstep(-.02,.10,dot(up,uSun));
  float band=smoothstep(HW,HW*.97,abs(z));
  float tex=.55+.6*vnoise(vec2(x*60.,z/HW*3.));
  return mix(sky,mix(vec3(.012,.018,.035),vec3(.62,.82,1.05)*tex,day),band*exp(-.16/max(d.y,.035)));
}
float footprints(vec2 p,out vec2 g){
  g=vec2(0.); float u=-p.x-.75; if(u<0.||u>48.) return 0.;
  float best=0.;
  for(int k=0;k<2;k++){                                  // out, and back again
    float side0=k==0?.0:.55;
    float zc=2.15+(1.-cos(u*.085))*1.9+sin(u*.33+side0*3.)*.22+side0;
    float st=.66, id=floor(u/st+side0), lu=(fract(u/st+side0)-.5)*st, sgn=mod(id,2.)*2.-1.;
    vec2 q=vec2(lu,p.y-zc-sgn*.13+.05*(hash11(id+side0*91.)-.5));
    q.y*=1.+.35*smoothstep(0.,-.14,q.x);
    float d=length(q/vec2(.155,.066));
    float m=1.-smoothstep(.62,1.12,d);
    if(m>best){ best=m; } g+=q/vec2(.155,.066)*exp(-pow((d-.95)*4.,2.))*(sgn*0.+1.);
  }
  return best*(1.-smoothstep(30.,48.,u));
}
vec3 backOfRing(float foot){
  // Underside: keels, conduits, docks, and a lot of lit windows.
  vec2 p=vP.xy; vec3 n=-vUp; float sun=max(dot(n,uSun),0.);
  float k=floor(log2(foot*26.)/2.)*2.; float c=exp2(k);
  vec3 col=vec3(.10,.105,.115); float lights=0.;
  for(int i=0;i<3;i++){ float cc=min(c*exp2(float(i)*2.),6e7); vec2 q=p/cc*vec2(.5,1.); vec2 id=floor(q),f=fract(q);
    float hsh=hash12(id+float(i)*17.+k); col*=.72+.55*hsh;
    float e=min(min(f.x,1.-f.x),min(f.y,1.-f.y)); col*=mix(.55,1.,smoothstep(.0,.05,e));
    lights+=step(.93,hsh)*smoothstep(.2,.0,abs(f.y-.5))*.5; }
  float keel=smoothstep(.985,1.,cos(p.y/HW*3.14159*6.)); col+=keel*.10;
  return col*(sun*1.15+.006)+vec3(1.,.66,.32)*(lights*.34+keel*.20);
}
void main(){
  vec2 p=vP.xy; float r=length(p);
  vec3 toP=vPos-uCam; float dist=length(toP); vec3 V=toP/dist;
  float foot=max(dist*uPix/max(abs(dot(V,vUp)),.06),.004);
  float camH=uCam.y+1.35;
  writeDepth(vW);
  // the hull is only ever seen from far below; nearby back faces are just slivers of steep hillside
  if(!gl_FrontFacing&&dist>2e7&&dot(V,vUp)>0.){ gl_FragColor=vec4(backOfRing(foot),1.); return; }

  // --- what kind of place is this
  float local=1.-smoothstep(1.6e4,7e4,r);
  float top=min(.15*max(abs(p.x),abs(p.y)),exp2(25.));
  float j0=log2(max(top,1.));
  vec2 bend=(vec2(vnoise(p/1.1e7),vnoise(p/1.1e7+31.))-.5)*1.1e7*smoothstep(2e6,2e7,r)+(vec2(vnoise(p/1.7e6),vnoise(p/1.7e6+31.))-.5)*1.5e6*smoothstep(4e5,4e6,r);
  vec3 cont=windowed(p+bend,max(top,4096.),foot,.44);
  float amp=.21*exp2((min(j0,25.)-25.)*.62)*9000.*2.;
  float w=mix(vP.w+cont.x*amp, vP.w+(vnoise(p/40.)+vnoise(p/9.)-1.)*3., local);
  float land=smoothstep(-1.,1.,w/max(fwidth(w),1e-3));
  float rim=smoothstep(HW*.992,HW*.9945,abs(p.y));

  // --- relief
  vec3 det=windowed(p*1.03+3.7,clamp(r*.02,1.2,2e4),foot,.92);
  float steep=1.-dot(vN,vUp);
  float bump=mix(.10,.55,smoothstep(.02,.22,steep))*smoothstep(3.,120.,r)+.045;
  bump*=mix(1.,.55,smoothstep(1e5,1e7,dist));
  vec3 n=normalize(vN-bump*(det.y*ringTan(p.x)+det.z*vec3(0,0,1))*.42);
  float sparkle=0.;

  // --- colour
  vec3 biome=windowed(p*.77+91.,clamp(top*2.,3e4,3e7),foot,.5);
  float dry=smoothstep(-.35,.55,biome.x), cold=smoothstep(.60,1.10,abs(p.y)/HW+biome.x*.22);
  float winter=max(1.-smoothstep(2e5,3.5e6,r+biome.x*9e5),cold*.9);
  vec3 veg=mix(vec3(.045,.095,.040),vec3(.27,.20,.105),dry);
  veg=mix(veg,vec3(.20,.19,.17),smoothstep(.10,.42,steep+vP.z/9000.));
  vec3 snow=vec3(.80,.86,.95);
  float slopeN=1.-dot(n,vUp);
  float rock=smoothstep(.20,.42,slopeN+det.x*.05)*smoothstep(60.,900.,r);
  vec3 winterCol=mix(snow,vec3(.085,.090,.105),rock);
  float forest=smoothstep(.02,.30,vnoise(p/310.)+vnoise(p/77.)*.5-.62)*smoothstep(120.,420.,r)*(1.-smoothstep(500.,1500.,vP.z+det.x*160.))*(1.-rock);
  forest*=(1.-smoothstep(3e4,2e5,r))*(1.-smoothstep(12.,60.,foot));
  winterCol=mix(winterCol,vec3(.028,.043,.050)*(1.+.8*vnoise(p/9.)),forest*.9);
  vec3 alb=mix(veg,winterCol,winter);
  alb*=1.+det.x*.16;

  vec2 fg; float fp=0.;
  if(r<60.){ fp=footprints(p,fg); n=normalize(n+vec3(-fg.x,0.,fg.y)*.55); alb*=1.-.34*fp;
    vec3 dn=noised(p*vec2(.55,1.4)+vec2(0.,p.x*.2)); n=normalize(n-vec3(dn.y,0.,dn.z)*.05); }

  // --- light
  float ndS=dot(n,uSun),upS=dot(vUp,uSun);
  float day=smoothstep(-.035,.12,upS);
  vec3 sunCol=mix(vec3(1.5,.42,.12),vec3(1.62,1.52,1.38),smoothstep(-.01,.22,upS));
  float sh=r<160.?shadow(vPos,vUp):1.;
  vec3 night=nightLight(alb,n,vPos,sh);
  vec3 lit=alb*sunCol*max(ndS,0.)*day*1.0+alb*vec3(.10,.17,.30)*day;
  vec3 col=lit+night*(1.-day);
  if(r<90.) col+=alb*lampLight(vPos,n)*(1.-.45*fp);

  // --- water
  vec3 Rf=reflect(V,vUp);
  if(land<.999){
    vec3 wn=vec3(0.);
    float frz=local;
    vec2 wp=p; vec3 wv=noised(wp*vec2(.02,.11))+noised(wp*vec2(.13,.41)+uTime*.03*vec2(0.,1.))*.5;
    float ruff=.018/(1.+foot*.35);
    vec3 rr=normalize(Rf+vec3(wv.y,0.,wv.z)*ruff); rr.y=abs(rr.y);
    float fres=.03+.97*pow(1.-max(dot(-V,vUp),0.),5.);
    vec3 sky=archSky(rr);
    // mountains reflected: anything low, away from the open end of the valley
    float ridge=.085+.05*vnoise(vec2(atan(rr.z,rr.x)*9.,2.)); float open=smoothstep(.10,.34,abs(atan(rr.z,rr.x)));
    sky=mix(sky,vec3(.010,.018,.034),(1.-smoothstep(ridge*.75,ridge,rr.y))*open*local);
    float glaze=smoothstep(.45,.75,fbm(wp/230.))*.55+.05;             // snow lying on the ice
    vec3 ice=mix(vec3(.006,.013,.020)+sky*mix(fres,1.,.12),snow*vec3(.07,.11,.18),glaze*(1.-fres*.7));
    vec3 deep=mix(vec3(.010,.055,.130),vec3(.035,.200,.230),smoothstep(-700.,0.,w)); deep*=mix(.45,1.,day);
    float gl=pow(max(dot(normalize(reflect(V,vUp)),uSun),0.),120.)*day;
    vec3 sea=deep*(sunCol*max(upS,0.)*1.3+.05)*day+deep*.10+sunCol*gl*1.4+fres*vec3(.05,.10,.19)*(day+.05)*.6;
    col=mix(mix(sea,ice,frz),col,land);
  }
  // --- people: webs of light at every size, on the night side
  if(r>6e3){
    // towns as separate points, gathered along coasts and valleys, never as drawn lines
    float web=0.; float k=max(log2(foot*6.),7.),kf=floor(k),ff=k-kf;
    for(int i=0;i<5;i++){ float jj=kf+float(i),c=exp2(jj); if(c>2e6) break; float ww=i==0?1.-ff:(i==4?ff:1.);
      vec2 q=p/c+mod(jj,7.)*13.7,id=floor(q); vec2 pt=.2+.6*hash22(id+jj); float hs=hash12(id*1.7+jj*3.1);
      float dens=smoothstep(.60,.92,vnoise(id/19.+5.))*.75+smoothstep(.07,.0,abs(vnoise(id/13.+jj)-.5))*smoothstep(.45,.80,vnoise(id/41.+2.))*.60+.006;
      vec2 e=q-id-pt; float on=step(1.-dens*.80,hs), px=c/foot, rad=.80+.75*pow(fract(hs*17.),3.); web+=ww*on*exp(-dot(e,e)*px*px/(rad*rad))*(.5+2.2*pow(fract(hs*91.),3.)); }
    web*=1.7*(1.-smoothstep(.02,.10,steep)); web+=.22*pow(smoothstep(.45,.95,vnoise(p/max(foot*95.,2e4)+5.)),2.)*vnoise(p/max(foot*9.,2e3));
    float up=mix(land,1.,.05)*(1.-rim)*smoothstep(6e3,4e4,r);
    web+=smoothstep(4e4,6e5,foot)*(.035+2.6*pow(vnoise(p/1.5e7+3.),2.)*pow(vnoise(p/2.6e6+8.),3.)*(.4+1.2*vnoise(p/6e5)));
    vec3 lc=mix(vec3(1.,.55,.20),vec3(.75,.90,1.),smoothstep(.55,.85,vnoise(p/2.3e6)));
    float pulse=0.;
    float wx=abs(p.x)/(3.14159*R)-uThought; pulse=exp(-pow(wx*16.,2.))*step(0.,uThought);
    col+=lc*web*up*(1.-day)*(.42+pulse*3.5)*smoothstep(3.0,5.2,uS+1.2*smoothstep(1e4,1e5,r));
    col+=vec3(1.,.72,.40)*pulse*.05*(1.-rim);
  }
  // --- rim wall
  if(rim>0.){ float seg=.75+.25*step(.5,fract(p.x/9e6)); vec3 wall=vec3(.42,.45,.50)*seg*(sunCol*max(ndS*.5+.35,0.)*day+.012);
    wall+=vec3(1.,.70,.38)*smoothstep(.93,1.,vnoise(vec2(p.x/6e5,p.y/6e4)))*1.2*smoothstep(1e5,2e6,camH); col=mix(col,wall,rim); }

  // --- clouds, once we are above them
  float cv=smoothstep(4.55,5.8,log2(max(camH,1.))*.30103+smoothstep(2e5,3e6,dist)*2.); cv=max(cv,smoothstep(4e5,4e7,dist))*(1.-rim);
  if(cv>0.){
    vec3 cp=vec3(vPos.xy-vec2(0.,R),vPos.z);
    vec2 wq=p/9e6; vec2 warp=vec2(vnoise(wq+3.),vnoise(wq+17.))-.5;
    vec2 cq=p+warp*9e6;
    vec2 w2=vec2(vnoise(cq/2.4e6),vnoise(cq/2.4e6+9.))-.5; cq+=w2*2.6e6; vec3 c1=windowed(cq*vec2(1.,1.5)+2e6,1.6e7,foot,.36);
    float cov=smoothstep(.10,1.25,c1.x*.8+.34*sin(p.y/HW*9.+warp.x*6.)-.02);
    cov*=smoothstep(6e4,9e5,dist*.6+r*.4);
    vec3 cn=normalize(vUp-.35*(c1.y*ringTan(p.x)+c1.z*vec3(0,0,1)));
    vec3 cc=vec3(.92)*(sunCol*max(dot(cn,uSun)*.8+.2*max(upS,0.),0.)*day+vec3(.10,.16,.26)*day)+vec3(.030,.045,.075)*(1.-day);
    col=mix(col,cc,cov*cv*.93);
  }
  // --- air
  float hp=max(vP.z,0.);
  float tau=airDepth(camH,hp,dist,abs(V.y),abs(dot(V,vUp)))*(1.-rim*.8*smoothstep(1e5,2e6,camH));
  tau*=1.+2.4*smoothstep(1e5,3e6,camH)*day; float T=exp(-tau);
  float nightAir=exp(-max(camH,0.)/3e4);
  vec3 haze=airGlow(normalize(vec3(V.x,max(V.y,.0),V.z)))*nightAir*.95;
  vec3 dayAir=mix(vec3(.75,.30,.12),vec3(.17,.38,.84),smoothstep(-.02,.16,upS))*day*.80;
  vec3 spaceAir=dayAir+vec3(.004,.010,.022);
  haze=mix(spaceAir,haze,nightAir);
  col=mix(haze,col,T);
  gl_FragColor=vec4(max(col,0.),1.);
}`;

export function* buildRing(quality) {
  const xs = axis(HALF, quality), zs = axis(HW, quality);
  const nx = xs.length, nz = zs.length;
  const aP = new Float32Array(nx * nz * 4), aS = new Float32Array(nx * nz * 2);
  for (let j = 0; j < nz; j++) {
    for (let i = 0; i < nx; i++) {
      const o = (j * nx + i) * 4, [h, w] = groundHeight(xs[i], zs[j]);
      aP[o] = xs[i]; aP[o + 1] = zs[j]; aP[o + 2] = h; aP[o + 3] = w;
    }
    if (j % 24 === 0) yield j / nz * 0.9;
  }
  for (let j = 0; j < nz; j++) for (let i = 0; i < nx; i++) {
    const a = Math.max(0, i - 1), b = Math.min(nx - 1, i + 1), c = Math.max(0, j - 1), d = Math.min(nz - 1, j + 1);
    const o = (j * nx + i) * 2;
    aS[o] = (aP[(j * nx + b) * 4 + 2] - aP[(j * nx + a) * 4 + 2]) / (xs[b] - xs[a]);
    aS[o + 1] = (aP[(d * nx + i) * 4 + 2] - aP[(c * nx + i) * 4 + 2]) / (zs[d] - zs[c]);
  }
  yield 0.95;
  const idx = new Uint32Array((nx - 1) * (nz - 1) * 6); let k = 0;
  for (let j = 0; j < nz - 1; j++) for (let i = 0; i < nx - 1; i++) {
    const a = j * nx + i, b = a + 1, c = a + nx, d = c + 1;
    idx[k++] = a; idx[k++] = c; idx[k++] = b; idx[k++] = b; idx[k++] = c; idx[k++] = d;
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('aP', new THREE.BufferAttribute(aP, 4));
  g.setAttribute('aSlope', new THREE.BufferAttribute(aS, 2));
  g.setIndex(new THREE.BufferAttribute(idx, 1));
  const m = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: share(...AIR_UNIFORMS), side: THREE.DoubleSide });
  const mesh = new THREE.Mesh(g, m);
  mesh.frustumCulled = false;
  return { mesh, vertices: nx * nz };
}

/** Sky: the air itself, laid over all of space while we are inside it. */
export function buildSky() {
  const m = new THREE.ShaderMaterial({
    uniforms: { ...share(...AIR_UNIFORMS) },
    vertexShader: `varying vec3 vD; void main(){ vD=position; vec4 p=projectionMatrix*mat4(mat3(modelViewMatrix))*vec4(position,1.); gl_Position=p.xyww; }`,
    fragmentShader: `${AIR}
      varying vec3 vD;
      void main(){ vec3 d=normalize(vD); float hc=max(uCam.y+1.35,0.);
        float dens=exp(-hc/H);
        float tau=.16*dens/max(d.y+.02,.035)*step(-.2,d.y);
        float thin=smoothstep(.0,.5,dens);
        vec3 c=airGlow(vec3(d.x,max(d.y,0.),d.z))*thin;
        gl_FragColor=vec4(c,1.-exp(-tau*2.2)*(1.-.0*thin)); }`,
    blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneMinusSrcAlphaFactor,
    side: THREE.BackSide, depthTest: false, depthWrite: false, transparent: true,
  });
  const mesh = new THREE.Mesh(new THREE.SphereGeometry(1, 48, 32), m);
  mesh.frustumCulled = false; mesh.renderOrder = -10;
  return mesh;
}

/** The neighbours, and the spires. */
export function buildNeighbours() {
  const r = rng(77), pos = [], par = [], col = [];
  const put = (x, y, z, size, c, tw = 0) => { pos.push(x, y, z); par.push(size, tw); col.push(...c); };
  const warm = () => [1, 0.52 + r() * 0.16, 0.18 + r() * 0.14];
  let n = 0, guard = 0;
  const hamlets = [...Array(26)].map(() => [300 + Math.pow(r(), 1.3) * 7600, (r() - 0.5) * 3600]);
  while (n < 400 && guard++ < 60000) {
    const c = hamlets[Math.floor(r() * hamlets.length)], s = 60 + r() * 260;
    const x = c[0] + (r() - 0.5) * s * 2, z = c[1] + (r() - 0.5) * s * 2;
    const [h, w] = groundHeight(x, z);
    if (w < 2 || w > 260 || Math.hypot(x, z) < 160) continue;
    put(x, h + 1 + (r() < 0.1 ? 40 + r() * 90 : 2), z, 2.2 + r() * 2.2, warm(), r());   // some of them live in the air
    n++;
  }
  // slow lanterns crossing the valley
  for (let i = 0; i < 26; i++) put(500 + r() * 7000, 60 + r() * 500, (r() - 0.5) * 3000, 2.6, i % 3 ? [0.6, 0.85, 1] : [1, 0.6, 0.25], 2 + r());
  const spires = [[14500, -1900, 3.1e5], [23500, 2500, 4.4e5], [41000, -11500, 6.5e5]];
  for (const [x, z, h] of spires) {
    const y0 = groundHeight(x, z)[0];
    for (let i = 0; i < 90; i++) { const t = i / 90; put(x, y0 + h * Math.pow(t, 2.2), z, 7 + t * 60, i % 9 ? [0.75, 0.88, 1] : [1, 0.6, 0.3], 4 + r()); }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setAttribute('aPar', new THREE.Float32BufferAttribute(par, 2));
  g.setAttribute('aCol', new THREE.Float32BufferAttribute(col, 3));
  const m = new THREE.ShaderMaterial({
    uniforms: { ...share(...AIR_UNIFORMS), uRes: { value: 1 } },
    vertexShader: `${AIR} attribute vec2 aPar; attribute vec3 aCol; varying vec3 vC; varying float vW; uniform float uRes;
      void main(){ vec3 p=position; float k=floor(aPar.y),f=fract(aPar.y);
        if(k==2.){ p.x+=sin(uTime*.013+f*90.)*700.; p.z+=cos(uTime*.011+f*70.)*900.; p.y+=sin(uTime*.05+f*50.)*20.; }
        vec4 v=modelViewMatrix*vec4(p,1.); gl_Position=projectionMatrix*v; vW=gl_Position.w;
        float d=length(v.xyz), px=aPar.x/(d*uPix); float s=max(px*3.,2.4*uRes);
        float hc=uCam.y+1.35; float T=exp(-airDepth(hc,p.y,d,1.,1.)*.8);
        vC=aCol*T*min(1.,.25+px*px*.5)*(k==0.?1.7+.4*sin(uTime*(.4+f)+f*60.):1.1)*(1.-smoothstep(k==4.?3.9:5.0,k==4.?4.7:5.9,uS));
        gl_PointSize=min(s,64.); if(uS>6.) gl_Position=vec4(2.,2.,2.,1.); }`,
    fragmentShader: `${AIR} varying vec3 vC; varying float vW; void main(){ float r=length(gl_PointCoord-.5)*2.; float a=exp(-r*r*5.)+.5*exp(-r*r*40.);
        writeDepth(vW*.995); gl_FragColor=vec4(vC*a*(1.-smoothstep(.8,1.,r)),1.); }`,
    blending: THREE.AdditiveBlending, depthWrite: false, transparent: true,
  });
  const pts = new THREE.Points(g, m); pts.frustumCulled = false;

  // the spires themselves: ribbons that never get thinner than a pixel
  const sp = [], sd = [];
  for (const [x, z, h] of spires) {
    const y0 = groundHeight(x, z)[0] - 30;
    for (let i = 0; i < 40; i++) {
      const a = y0 + h * (i / 40) ** 2, b = y0 + h * ((i + 1) / 40) ** 2;
      for (const [y, s] of [[a, -1], [a, 1], [b, 1], [a, -1], [b, 1], [b, -1]]) { sp.push(x, y, z); sd.push(s); }
    }
  }
  const sg = new THREE.BufferGeometry();
  sg.setAttribute('position', new THREE.Float32BufferAttribute(sp, 3));
  sg.setAttribute('aSide', new THREE.Float32BufferAttribute(sd, 1));
  const sm = new THREE.ShaderMaterial({
    uniforms: share(...AIR_UNIFORMS), side: THREE.DoubleSide, transparent: true, depthWrite: false,
    vertexShader: `${AIR} attribute float aSide; varying vec3 vP; varying float vW,vA,vS;
      void main(){ vec3 p=position; vec3 d=p-uCam; float l=length(d); vec3 side=normalize(cross(d,vec3(0,1,0)));
        float w=55.+120.*exp(-p.y/2600.), mn=l*uPix*.8; vA=min(1.,w/mn); p+=side*aSide*max(w,mn); vP=p; vS=aSide;
        gl_Position=projectionMatrix*modelViewMatrix*vec4(p,1.); vW=gl_Position.w; }`,
    fragmentShader: `${AIR} varying vec3 vP; varying float vW,vA,vS;
      void main(){ writeDepth(vW); vec3 d=vP-uCam; float l=length(d); float T=exp(-airDepth(uCam.y+1.35,vP.y,l,1.,1.));
        vec3 c=vec3(.05,.085,.14)*(1.2+vS)+vec3(.9,.42,.18)*smoothstep(3e4,2.2e5,vP.y)*.55;
        gl_FragColor=vec4(mix(airGlow(normalize(d)),c,T),vA*(1.-smoothstep(3.9,4.7,uS))); }`,
  });
  const spire = new THREE.Mesh(sg, sm); spire.frustumCulled = false;
  return { points: pts, spire, spires };
}
