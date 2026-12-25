// The ring. One mesh covers everything from the snow outside the door to the far side
// of the world: grid spacing grows with distance from the lamp, so detail is always
// where the zoom is.
import { grab } from './load.js';
import * as THREE from 'three';
import { noise2, fbm2, ridged2, rng } from './noise.js';
import { G, share, RING_R, RING_W, smooth, lerp } from './world.js';
import { AIR, AIR_UNIFORMS } from './air.js';

const HW = RING_W / 2, HALF = Math.PI * RING_R;
export const GROUND_Y = -1.35;
export const LAKE = -46;
const TOP_OCT = 25;                 // 2^25 m: continents

// The valley was grown by tools/terrain.py: uplift, rivers, scree. Loaded before anything asks for a height.
const T = { n: 0, span: 1, h: null, relief: { value: null }, cover: { value: null } };
// Beyond it, tools/ground.py: the nearest thousand kilometres (b) and the country around that (c).
const N = { n: 0, h: null, landB: { value: null }, landM: { value: null }, landC: { value: null }, lifeB: { value: null }, lifeM: { value: null }, lifeC: { value: null }, spans: { value: new THREE.Vector3(1, 1, 1) } };
function decode(b, lo, hi) { // 16-bit heights as two byte planes side by side
  const c = document.createElement('canvas'); c.width = b.width; c.height = b.height; const x = c.getContext('2d', { willReadFrequently: true }); x.drawImage(b, 0, 0);
  const d = x.getImageData(0, 0, c.width, c.height).data, n = b.height, h = new Float32Array(n * n);
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { const o = j * c.width + i; h[j * n + i] = lo + (d[o * 4] * 256 + d[(o + n) * 4]) / 65535 * (hi - lo); }
  return h;
}
async function bitmap(url) {
  const r = await grab(url);
  return createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', premultiplyAlpha: 'none' });
}
export async function loadTerrain(renderer) {
  const json = u => fetch(u).then(r => r.json());
  const [meta, near, hb, nb, ...tx] = await Promise.all([json('assets/terrain.json'), json('assets/ground.json'), ...['height.png', 'height-b.png', 'relief.webp', 'cover.webp', 'land-b.webp', 'land-m.webp', 'land-c.webp', 'life-b.webp', 'life-m.webp', 'life-c.webp'].map(f => bitmap(`assets/${f}`))]);
  Object.assign(T, { n: hb.height, h: decode(hb, meta.lo, meta.hi), span: meta.span }); Object.assign(N, { n: nb.height, h: decode(nb, near.lo, near.hi) }); N.spans.value.fromArray(near.spans);
  [T.relief, T.cover, N.landB, N.landM, N.landC, N.lifeB, N.lifeM, N.lifeC].forEach((slot, i) => { const t = new THREE.Texture(tx[i]); t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.minFilter = THREE.LinearMipmapLinearFilter; t.magFilter = THREE.LinearFilter; t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); t.needsUpdate = true; slot.value = t; });
}
function sample({ n, h }, span, x, z) { // Catmull-Rom
  const u = (x / span + 0.5) * n - 0.5, v = (z / span + 0.5) * n - 0.5, i = Math.floor(u), j = Math.floor(v), f = u - i, g = v - j, cl = q => q < 0 ? 0 : q >= n ? n - 1 : q;
  const cr = (a, b, c, d, t) => b + 0.5 * t * (c - a + t * (2 * a - 5 * b + 4 * c - d + t * (3 * (b - c) + d - a)));
  const row = q => { const o = cl(q) * n; return cr(h[o + cl(i - 1)], h[o + cl(i)], h[o + cl(i + 1)], h[o + cl(i + 2)], f); };
  return cr(row(j - 1), row(j), row(j + 1), row(j + 2), g);
}
const grown = (x, z) => sample(T, T.span, x, z);
/** Height near the house, metres above the doorstep. */
function valley(x, z) {
  const r = Math.hypot(x, z), k = smooth(70, 260, r);
  const drift = 0.9 * fbm2(x / 26, z / 26, 3) * smooth(9, 40, r) - 0.012 * Math.max(0, r - 8);
  return k > 0 ? lerp(drift, grown(x, z), k) : drift;
}
/** Height everywhere. Returns metres and signed "above water". */
export function groundHeight(x, z) {
  const r = Math.max(Math.abs(x), Math.abs(z));
  const rr = Math.hypot(x, z) * (1 + 0.45 * noise2(x / 3.3e4 + 7, z / 3.3e4));
  const near = 1 - smooth(2.0e4, 3.0e4, Math.max(rr * 0.8, r));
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
    let gg = g, wg = ww; const kb = 1 - smooth(3.4e5, 4.6e5, r);
    if (kb > 0) { const b = sample(N, N.spans.value.x, x, z); gg = lerp(g, Math.max(0, b * 2) * lerp(0.12, 1, smooth(2.5e4, 9e4, rr)), kb); wg = lerp(ww, b * 40, kb); }
    h = lerp(gg, h, near); w = lerp(wg, w, near);
  }
  const rim = smooth(HW * 0.9925, HW * 0.999, Math.abs(z));
  return [h + rim * 9e5, w + rim * 1e5];
}

function axis(max, q) {
  const out = [0]; let r = 0;
  while (r < max) {
    const dense = smooth(500, 1500, r) * (1 - smooth(3.5e4, 9e4, r));
    r += Math.max(3 / q, r * lerp(0.055, 0.0105, dense) / q);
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

uniform sampler2D uRelief,uCover,uLandB,uLandM,uLandC,uLifeB,uLifeM,uLifeC; uniform float uSpan; uniform vec3 uSpans;
// The ground is made of dozens of layers of noise, so here the four corners of a cell come from one lookup (see buildHash)
// instead of four hashes. Same numbers around home; past 256 cells they repeat.
uniform highp sampler2D uHash;
vec4 corners(vec2 i){ return texelFetch(uHash,ivec2(i)&255,0); }
float tnoise(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); vec4 c=corners(i); vec2 m=mix(c.xz,c.yw,f.x); return mix(m.x,m.y,f.y); }
vec3 tnoised(vec2 p){ vec2 i=floor(p),f=p-i; vec2 u=f*f*(3.-2.*f), du=6.*f*(1.-f); vec4 c=corners(i);
  float k1=c.y-c.x,k2=c.z-c.x,k3=c.x-c.y-c.z+c.w;
  return vec3(c.x+k1*u.x+k2*u.y+k3*u.x*u.y, du*vec2(k1+k3*u.y,k2+k3*u.x))*2.-vec3(1,0,0); }
#define vnoise tnoise
#define noised tnoised
vec2 slopeOf(vec2 e){ e=e*2.-1.; return sign(e)*e*e*1.5; }
float shoreOf(float e){ e=e*2.-1.; return sign(e)*e*e*48.; }       // map pixels to the water's edge
// Fractal noise with cells between top (metres) and the pixel footprint: value, gradient.
vec3 windowed(vec2 p,float top,float foot,float rough,int most){
  float k=log2(top),j0=floor(k),f=k-j0; vec3 s=vec3(0.);
  for(int i=0;i<most;i++){
    float j=j0+1.-float(i), c=exp2(j); if(c<foot*1.4) break;
    float w=(i==0?f:1.)*smoothstep(foot*1.4,foot*4.,c);
    vec3 n=noised(p/c+vec2(j*7.31,-j*3.17));
    float a=w*exp2((j-j0)*rough); s+=vec3(n.x*a,n.yz*a);
  }
  return s;
}
vec3 windowed(vec2 p,float top,float foot,float rough){ return windowed(p,top,foot,rough,8); }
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
void chart(sampler2D A,sampler2D B,vec2 p,float span,float n,float k,inout vec2 sg,inout float wm,inout vec3 Li,inout float gw){
  vec2 u=p/span+.5; vec3 a=texture2D(A,u).rgb,b=texture2D(B,u).rgb; float px=span/n, sh=shoreOf(a.z), ed=0., nr=smoothstep(6.,3.,abs(sh));
  if(nr>0.) ed=nr*(vnoise(p/px*.8)+vnoise(p/px*2.3)*.5+vnoise(p/px*6.9)*.25-.87)*1.6;      // ragged only where there is an edge
 
  sg+=k*slopeOf(a.xy); wm+=k*(sh+ed); Li+=k*b; gw+=k; }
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
  // three sizes of plate, handed on smoothly as you back away, with seams never thinner than a pixel
  float lk=log2(foot*26.)/2., k=floor(lk)*2., fr=fract(lk);
  vec3 col=vec3(.10,.105,.115); float lights=0.;
  for(int i=0;i<3;i++){ float o=k+float(i)*2., wt=i==0?1.-fr:i==2?fr:1.; float cc=min(exp2(o),6e7), px=foot/cc; vec2 q=p/cc*vec2(.5,1.); vec2 id=floor(q),f=fract(q);
    float hsh=hash12(id+mod(o,64.)*8.5); col*=mix(1.,.72+.55*hsh,wt);
    float e=min(min(f.x,1.-f.x)*2.,min(f.y,1.-f.y)), wd=max(.06,px*1.6); col*=1.-.45*wt*min(1.,.06/wd)*smoothstep(wd,0.,e);
    lights+=wt*step(.93,hsh)*smoothstep(.2,.0,abs(f.y-.5))*.5; }
  float keel=mix(smoothstep(.985,1.,cos(p.y/HW*3.14159*6.)),.03,smoothstep(.35,1.4,foot/(.0092*HW))); col+=keel*.10;
  return col*(sun*1.15+.006)+vec3(1.,.66,.32)*(lights*.34+keel*.20);
}
// Bedding on a cliff: noise in (along the face, height), seen on whichever side the slope looks.
float beds(vec2 p,float h,vec2 sl,float foot){
  float k=smoothstep(-.35,.35,abs(sl.x)-abs(sl.y)), s=0., a=.5, L=310.; h+=p.x*.11-p.y*.07;
  for(int i=0;i<6;i++){ float f=smoothstep(.5,2.,L*.24/foot); if(f<=0.) break;
    float o=float(i)*7.3; s+=a*f*(mix(vnoise(vec2(p.x/L+o,h/(L*.24))),vnoise(vec2(p.y/L-o,h/(L*.24)+3.)),k)-.5)*2.; L*=.42; a*=.72; }
  return s;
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
  float local=1.-smoothstep(2.0e4,3.0e4,r);
  float grown=(1.-smoothstep(1.9e4,2.8e4,r))*smoothstep(70.,260.,r); vec2 tuv=p/uSpan+.5;
  vec3 rel=texture2D(uRelief,tuv).rgb, cov=texture2D(uCover,tuv).rgb; vec2 sl=rel.xy*2.-1.; sl=sign(sl)*sl*sl*3.;
  float ao=mix(1.,rel.z,grown), castLit=mix(1.,cov.x,grown);
  float top=min(.15*max(abs(p.x),abs(p.y)),exp2(25.));
  float j0=log2(max(top,1.));
  // mapped country, dissolving into the unmapped
  float mm=max(abs(p.x),abs(p.y)), kc=1.-smoothstep(1.9e7,2.7e7,mm+(vnoise(p/2.6e6)-.5)*5e6), km=1.-smoothstep(2.5e6,3.35e6,mm+(vnoise(p/4e5)-.5)*6e5), kb=1.-smoothstep(3.6e5,4.7e5,mm+(vnoise(p/6e4)-.5)*8e4); km*=1.-kb; kc*=1.-kb; kc=min(kc,1.-km);
  vec3 Li=vec3(0.); float wm=0.; vec2 sg=vec2(0.); float gw=0.;
  if(kc>0.) chart(uLandC,uLifeC,p,uSpans.z,4096.,kc,sg,wm,Li,gw);
  if(km>0.) chart(uLandM,uLifeM,p,uSpans.y,2048.,km,sg,wm,Li,gw);
  if(kb>0.) chart(uLandB,uLifeB,p,uSpans.x,2048.,kb,sg,wm,Li,gw);
  float bare=1.-gw*(1.-local), w=0.;      // how much of the shoreline is still down to noise
  if(local>=1.) w=vP.w+(vnoise(p/40.)+vnoise(p/9.)-1.)*3.;
  else if(bare>.001){
    vec2 bend=vec2(0.); if(r>2e6) bend+=(vec2(vnoise(p/1.1e7),vnoise(p/1.1e7+31.))-.5)*1.1e7*smoothstep(2e6,2e7,r); if(r>4e5) bend+=(vec2(vnoise(p/1.7e6),vnoise(p/1.7e6+31.))-.5)*1.5e6*smoothstep(4e5,4e6,r);
    float amp=.21*exp2((min(j0,25.)-25.)*.62)*9000.*2.;
    w=mix(vP.w+windowed(p+bend,max(top,4096.),foot,.44).x*amp, vP.w+(vnoise(p/40.)+vnoise(p/9.)-1.)*3., local);
  }
  if(gw>0.) w=mix(w,wm/gw*60.,gw*(1.-local));
  float land=smoothstep(-1.,1.,w/max(fwidth(w),1e-3));
  float rim=smoothstep(HW*.992,HW*.9945,abs(p.y));

  // --- relief
  vec3 det=windowed(p*1.03+3.7,clamp(r*.02,1.2,2e4),foot,.92);
  vec3 nG=normalize(vUp-sl.x*ringTan(p.x)-sl.y*vec3(0,0,1)); vec3 nB=normalize(mix(vN,nG,grown)); float out_=(1.-grown)*gw*land; nB=normalize(mix(nB,normalize(vUp-sg.x*1.25*ringTan(p.x)-sg.y*1.25*vec3(0,0,1)),out_*(1.-local)));
  float steep=1.-dot(nB,vUp);
  float bump=mix(.10,.55,smoothstep(.02,.22,steep))*smoothstep(3.,120.,r)+.045;
  bump*=mix(1.,.55,smoothstep(1e5,1e7,dist))*mix(1.,.55,grown);
  vec3 n=normalize(nB-bump*(det.y*ringTan(p.x)+det.z*vec3(0,0,1))*.42);
  float sparkle=0.;

  // --- colour
  vec3 biome=windowed(p*.77+91.,clamp(top*2.,3e4,3e7),foot,.5,r<2e5?4:7);
  float dry=smoothstep(-.35,.55,biome.x), cold=smoothstep(.60,1.10,abs(p.y)/HW+biome.x*.22);
  dry=mix(dry,smoothstep(.15,.85,Li.g/max(gw,1e-3)),gw*(1.-local));
  float winter=max(1.-smoothstep(2e5,3.5e6,r+biome.x*9e5),cold*.9);
  float high=Li.b/max(gw,1e-3), fz=(vnoise(p/3.1e5)+vnoise(p/9e4)*.5+vnoise(p/2.6e4)*.25-.87);
  winter=mix(winter,max(1.-smoothstep(9e5,2.6e6,r+biome.x*9e5+fz*1.3e6-high*1.8e6),smoothstep(.62,.95,high+fz*.35)*(1.-kc)),gw*(1.-local));
  vec3 veg=mix(vec3(.045,.095,.040),vec3(.27,.20,.105),dry);
  veg=mix(veg,vec3(.20,.19,.17),smoothstep(.10,.42,steep+vP.z/9000.));
  vec3 snow=vec3(.80,.86,.95);
  float slopeN=1.-dot(n,vUp);
  float rock=smoothstep(.20,.42,slopeN+det.x*.05)*smoothstep(60.,900.,r);
  float bed=0.;
  if(grown>0.&&length(sl)>.35){ bed=beds(p,vP.z,sl,foot*.5); rock=mix(rock,smoothstep(.84,1.16,length(sl)+det.x*.22-bed*1.5),grown); n=normalize(n+vUp*bed*.55*grown); }
  else rock*=1.-grown;
  vec3 stone=mix(vec3(.075,.078,.090),vec3(.140,.125,.118),smoothstep(-.3,.5,biome.x+det.x*.5))*(1.+.35*sin(vP.z*.021+det.x*5.+biome.x*9.))*(1.25+bed*.9);
  vec3 winterCol=mix(snow*mix(1.,.86,grown*cov.z),stone,rock);
  float forest=0.; if(r>120.&&r<2e5&&foot<60.){ forest=smoothstep(.02,.30,vnoise(p/310.)*.8+vnoise(p/77.)*.45+vnoise(p/23.)*.3-.70)*smoothstep(120.,420.,r)*(1.-smoothstep(500.,1500.,vP.z+det.x*160.))*(1.-rock);
  forest*=(1.-smoothstep(3e4,2e5,r))*(1.-smoothstep(12.,60.,foot));
  winterCol=mix(winterCol,vec3(.028,.043,.050)*(1.+.8*vnoise(p/9.))+snow*.16*smoothstep(.45,.8,vnoise(p/6.+4.)),forest*.86); }
  vec3 alb=mix(veg,winterCol,winter);
  alb*=1.+det.x*.16;

  vec2 fg; float fp=0.;
  if(r<60.){ fp=footprints(p,fg); n=normalize(n+vec3(-fg.x,0.,fg.y)*.55); alb*=1.-.34*fp;
    vec3 dn=noised(p*vec2(.55,1.4)+vec2(0.,p.x*.2)); n=normalize(n-vec3(dn.y,0.,dn.z)*.05); }

  // --- light
  float ndS=dot(n,uSun),upS=dot(vUp,uSun);
  float day=smoothstep(-.035,.12,upS);
  vec3 sunCol=mix(vec3(1.5,.42,.12),vec3(1.62,1.52,1.38),smoothstep(-.01,.22,upS));
  float sh=(r<160.?shadow(vPos,vUp):1.)*castLit; alb*=mix(1.,ao,.75);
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
    float glaze=frz>0.?smoothstep(.45,.75,fbm(wp/230.))*.55+.05:0.;             // snow lying on the ice
    vec3 ice=mix(vec3(.006,.013,.020)+sky*mix(fres,1.,.12),snow*vec3(.07,.11,.18),glaze*(1.-fres*.7));
    vec3 deep=mix(vec3(.010,.055,.130),vec3(.035,.200,.230),smoothstep(-700.,0.,w)); deep*=mix(.45,1.,day);
    float gl=pow(max(dot(normalize(reflect(V,vUp)),uSun),0.),120.)*day;
    vec3 sea=deep*(sunCol*max(upS,0.)*1.3+.05)*day+deep*.10+sunCol*gl*1.4+fres*vec3(.05,.10,.19)*(day+.05)*.6;
    col=mix(mix(sea,ice,frz),col,land);
  }
  // --- people: webs of light at every size, on the night side
  float lamps=(1.-day)*smoothstep(3.0,5.2,uS+1.2*smoothstep(1e4,1e5,r));
  if(r>6e3&&lamps>0.){
    // towns as separate points, gathered along coasts and valleys, never as drawn lines
    float web=0.; float k=max(log2(foot*6.),7.),kf=floor(k),ff=k-kf;
    for(int i=0;i<5;i++){ float jj=kf+float(i),c=exp2(jj); if(c>2e6) break; float ww=i==0?1.-ff:(i==4?ff:1.);
      vec2 q=p/c+mod(jj,7.)*13.7,id=floor(q); vec2 pt=.08+.84*hash22(id+jj); float hs=hash12(id*1.7+jj*3.1);
      float dens=0.; if(gw*(1.-local)<.999) dens=smoothstep(.60,.92,vnoise(id/19.+5.))*.75+smoothstep(.07,.0,abs(vnoise(id/13.+jj)-.5))*smoothstep(.45,.80,vnoise(id/41.+2.))*.60+.006;
      dens=mix(dens,Li.r*Li.r*.95+.002,gw*(1.-local));
      vec2 e=q-id-pt; float on=step(1.-dens*.80,hs), px=c/foot, rad=.80+.75*pow(fract(hs*17.),3.); web+=ww*on*exp(-dot(e,e)*px*px/(rad*rad))*(.5+2.2*pow(fract(hs*91.),3.)); }
    web*=1.7*mix(1.-smoothstep(.02,.10,steep),1.,gw); web+=gw*(1.-local)*pow(Li.r,2.6)*.85*(.55+.9*vnoise(p/max(foot*2.2,300.))); web+=.22*pow(smoothstep(.45,.95,vnoise(p/max(foot*95.,2e4)+5.)),2.)*vnoise(p/max(foot*9.,2e3));
    float up=mix(land,1.,.05)*(1.-rim)*smoothstep(6e3,4e4,r);
    if(foot>4e4) web+=smoothstep(4e4,6e5,foot)*(.035+2.6*pow(vnoise(p/1.5e7+3.),2.)*pow(vnoise(p/2.6e6+8.),3.)*(.4+1.2*vnoise(p/6e5)));
    vec3 lc=mix(vec3(1.,.55,.20),vec3(.75,.90,1.),smoothstep(.55,.85,vnoise(p/2.3e6)));
    float pulse=0.;
    float wx=abs(p.x)/(3.14159*R)-uThought; pulse=exp(-pow(wx*16.,2.))*step(0.,uThought);
    col+=lc*web*up*(.42+pulse*3.5)*lamps;
    col+=vec3(1.,.72,.40)*pulse*.05*(1.-rim)*min(1.,lamps*4.);
  }
  // --- rim wall
  if(rim>0.){ float seg=.75+.25*step(.5,fract(p.x/9e6)); vec3 wall=vec3(.42,.45,.50)*seg*(sunCol*max(ndS*.5+.35,0.)*day+.012);
    wall+=vec3(1.,.70,.38)*smoothstep(.93,1.,vnoise(vec2(p.x/6e5,p.y/6e4)))*1.2*smoothstep(1e5,2e6,camH); col=mix(col,wall,rim); }

  // --- clouds, once we are above them
  float cv=smoothstep(4.55,5.8,log2(max(camH,1.))*.30103+smoothstep(2e5,3e6,dist)*2.); cv=max(cv,smoothstep(4e5,4e7,dist))*(1.-rim);
  if(cv>0.&&dist*.6+r*.4>6e4){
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

/** hash12 from noise.js at every cell corner: (x,y), (x+1,y), (x,y+1), (x+1,y+1) */
function buildHash() {
  const N = 256, fr = v => v - Math.floor(v), px = new Uint16Array(N * N * 4), at = (v, lo) => ((v - lo) & 255) + lo;      // exact over the cells the widest layers use, which start off-centre
 
  const hash = (x, y) => { x = at(x, -56); y = at(y, -176); let a = fr(x * .1031), b = fr(y * .1031), c = a; const d = a * (b + 33.33) + b * (c + 33.33) + c * (a + 33.33); a += d; b += d; c += d; return fr((a + b) * c); };
  for (let y = 0; y < N; y++) for (let x = 0; x < N; x++) [[0, 0], [1, 0], [0, 1], [1, 1]].forEach(([i, j], k) => { px[(y * N + x) * 4 + k] = THREE.DataUtils.toHalfFloat(hash(x + i, y + j)); });
  const t = new THREE.DataTexture(px, N, N, THREE.RGBAFormat, THREE.HalfFloatType); t.minFilter = t.magFilter = THREE.NearestFilter; t.needsUpdate = true; return t;
}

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
  const pA = new THREE.BufferAttribute(aP, 4), sA = new THREE.BufferAttribute(aS, 2);
  const m = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, uniforms: { ...share(...AIR_UNIFORMS), uHash: { value: buildHash() }, uRelief: T.relief, uCover: T.cover, uLandB: N.landB, uLandM: N.landM, uLandC: N.landC, uLifeB: N.lifeB, uLifeM: N.lifeM, uLifeC: N.lifeC, uSpans: N.spans, uSpan: { value: T.span } }, side: THREE.DoubleSide });
  // The grid is a cross of fine rows, so far from both axes its cells are long and thin. Merge vertices, in steps of
  // two, until a cell is about as big as its distance from the lamp calls for. Every tile merges alike, so nothing cracks.
  const BLOCK = 32, to = new Uint32Array(nx * nz), near = (v, i, n) => { const a = v[i], b = v[Math.min(n - 1, i + BLOCK)]; return a <= 0 && b >= 0 ? 0 : Math.min(Math.abs(a), Math.abs(b)); };
  const cell = r => Math.max(3, r * lerp(0.055, 0.0105, smooth(500, 1500, r) * (1 - smooth(3.5e4, 9e4, r)))) / quality;
  const merge = (size, step) => { let k = 1; while (k < BLOCK && k * 2 * step <= size * 1.15) k *= 2; return k; };
  for (let J = 0; J < nz; J += BLOCK) for (let I = 0; I < nx; I += BLOCK) {
    const i1 = Math.min(nx - 1, I + BLOCK), j1 = Math.min(nz - 1, J + BLOCK), size = cell(Math.hypot(near(xs, I, nx), near(zs, J, nz)));
    let dx = 0, dz = 0; for (let i = I; i < i1; i++) dx = Math.max(dx, xs[i + 1] - xs[i]); for (let j = J; j < j1; j++) dz = Math.max(dz, zs[j + 1] - zs[j]);
    const a = merge(size, dx || 1e12), b = Math.max(Math.abs(zs[J]), Math.abs(zs[j1])) > HW * 0.9 ? 1 : merge(Math.min(size, HW * 0.012), dz || 1e12);     // the rim wall keeps every row
    for (let j = J; j < Math.min(nz, J + BLOCK); j++) for (let i = I; i < Math.min(nx, I + BLOCK); i++) to[j * nx + i] = (j === nz - 1 ? j : j - (j - J) % b) * nx + (i === nx - 1 ? i : i - (i - I) % a);
  }
  // cut into tiles, so that whatever is behind the camera costs nothing
  const mesh = new THREE.Group(), TILE = 128, at = new THREE.Vector3(), box = new THREE.Box3();
  const spot = o => { const t = aP[o] / RING_R, q = RING_R - aP[o + 2] - GROUND_Y, half = Math.sin(t / 2); return at.set(q * Math.sin(t), aP[o + 2] + GROUND_Y + 2 * q * half * half, aP[o + 1]); };
  for (let J = 0; J < nz - 1; J += TILE) for (let I = 0; I < nx - 1; I += TILE) {
    const j1 = Math.min(nz - 1, J + TILE), i1 = Math.min(nx - 1, I + TILE), idx = new Uint32Array((j1 - J) * (i1 - I) * 6); let k = 0;
    box.makeEmpty();
    for (let j = J; j <= j1; j++) for (let i = I; i <= i1; i++) box.expandByPoint(spot((j * nx + i) * 4));
    for (let j = J; j < j1; j++) for (let i = I; i < i1; i++) {
      const o = j * nx + i, a = to[o], b = to[o + 1], c = to[o + nx], d = to[o + nx + 1], tri = (p, q, r) => { if (p !== q && q !== r && r !== p) { idx[k++] = p; idx[k++] = q; idx[k++] = r; } };
      // split along whichever diagonal follows the ridge, or skylines come out as saw teeth
      if (Math.abs(aP[a * 4 + 2] - aP[d * 4 + 2]) < Math.abs(aP[b * 4 + 2] - aP[c * 4 + 2])) { tri(a, c, d); tri(a, d, b); } else { tri(a, c, b); tri(b, c, d); }
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('aP', pA); g.setAttribute('aSlope', sA); g.setIndex(new THREE.BufferAttribute(idx.slice(0, k), 1));
    g.boundingSphere = box.getBoundingSphere(new THREE.Sphere()); g.boundingSphere.radius = g.boundingSphere.radius * 1.03 + 2; mesh.add(new THREE.Mesh(g, m));
  }
  // nearest tiles first, so that a hillside hides what is behind it before that is shaded
  const order = eye => { for (const c of mesh.children) { const b = c.geometry.boundingSphere; c.renderOrder = Math.max(0, b.center.distanceTo(eye) - b.radius); } };
  return { mesh, order, vertices: nx * nz };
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
        gl_PointSize=min(s,64.);
#ifdef USE_REVERSED_DEPTH_BUFFER
        gl_Position.z*=1.005;
#endif
        if(uS>6.) gl_Position=vec4(2.,2.,2.,1.); }`,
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
