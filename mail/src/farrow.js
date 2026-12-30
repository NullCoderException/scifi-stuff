// Farrow, from the platform, in any year from nought to forty thousand.
import * as THREE from 'three';
import { json, inflate } from './load.js';
import { F, mat, skyDome } from './air.js';
export const DECK = 40;
const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
const hump = (y, a, b, c, d) => smooth(a, b, y) * (1 - smooth(c, d, y));
const rng = s => () => { s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };

/** The long history: how much wood, ice, water and town there is. */
export function history(y) {
  const cold = hump(y, 9500, 12600, 14400, 18200);
  F.uYear.value = y; F.uSnow.value = 1150 - 1250 * cold + 160 * Math.sin(y / 700) + 200 * hump(y, 24000, 27000, 29000, 33000);
  F.uIce.value = -8 + 53 * hump(y, 10800, 13000, 13900, 17600);
  F.uSea.value = -7 * hump(y, 8500, 12000, 15000, 19000) + 2.6 * hump(y, 5200, 7400, 8200, 9600) + 1.0 * hump(y, 30000, 32000, 34000, 37000);
  F.uForest.value = Math.max(.06, (1 - .35 * smooth(150, 700, y) - .60 * smooth(900, 2400, y) + .95 * smooth(4200, 9000, y) - 1.3 * smooth(9600, 12200, y) + 1.25 * smooth(18200, 22500, y) - .2 * smooth(25500, 28000, y) + .12 * smooth(34000, 38000, y)));
  F.uCity.value = hump(y, 950, 2500, 4200, 9000); F.uFields.value = Math.max(hump(y, 60, 260, 1400, 2300) * .8, hump(y, 22900, 25500, 27000, 29500) * .5, smooth(34500, 38500, y) * .9);
  F.uOrbit.value = smooth(31500, 36500, y); F.uMist.value = .8 + .5 * hump(y, 26000, 27200, 27600, 29500);
}

const LAND_V = /* glsl */`
attribute float aH,aAo,aFlow; uniform vec2 uH; varying vec3 vP; varying vec2 vK;
void main(){ vP=vec3(position.x,mix(uH.x,uH.y,aH),position.z); vK=vec2(aAo,aFlow); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const LAND_F = /* glsl */`
varying vec3 vP; varying vec2 vK; uniform sampler2D uNorm; uniform vec4 uFan;
void main(){
  if(vP.y<uClip) discard; float dist=length(vP-uCam); vec2 fan=vec2(atan(vP.x,-vP.z)/uFan.x*.5+.5,log(length(vP.xz)/uFan.y)/uFan.z); vec3 n=normalize(texture2D(uNorm,fan).xyz*2.-1.); float slope=1.-n.y;
  float a=fbm(vP.xz/90.),b=fbm(vP.xz/14.+3.),c=vnoise(vP.xz/2.3); float fine=smoothstep(2600.,300.,dist);
  { vec3 dx=dFdx(vP),dy=dFdy(vP); float h=(b*5.+c*.8*fine)*smoothstep(4000.,500.,dist); vec3 r1=cross(dy,n),r2=cross(n,dx); float det=dot(dx,r1); vec3 g=sign(det)*(dFdx(h)*r1+dFdy(h)*r2); vec3 m=abs(det)*n-g*.35; if(dot(m,m)>1e-12) n=normalize(mix(n,normalize(m),.6)); }
  vec3 grass=mix(vec3(.115,.150,.040),vec3(.205,.190,.075),a)*(.75+.5*b); vec3 rock=mix(vec3(.19,.175,.16),vec3(.33,.31,.285),b)*(1.+.35*(vnoise(vec2(vP.y/16.+a*5.,b*2.))-.5)*fine)*(1.-.45*smoothstep(.35,.9,vK.y)); vec3 wood=vec3(.030,.055,.020)*(.6+.9*b);
  float up=vP.y+120.*(a-.5); float trees=uForest*smoothstep(900.,520.,up)*smoothstep(3.,9.,vP.y)*smoothstep(.45,.22,slope)*smoothstep(.36,.52,fbm(vP.xz/420.+.7)+.30*vK.y+.12*uForest);
  vec3 alb=mix(grass,rock,smoothstep(.16,.34,slope+.12*(b-.5)+smoothstep(700.,1500.,up)*.3)); alb=mix(alb,wood,trees*.92);
  // fields: hedged strips on the gentle ground
  if(uFields>.01){ vec2 f=mat2(.88,.47,-.47,.88)*vP.xz/vec2(120.,70.)+a*.8; vec2 id=floor(f),q=fract(f); float hedge=min(min(q.x,1.-q.x)*1.7,min(q.y,1.-q.y)); float k=uFields*smoothstep(.13,.07,slope)*smoothstep(260.,120.,vP.y)*smoothstep(4.,12.,vP.y)*step(.38,hash12(id+3.)); vec3 crop=mix(vec3(.24,.21,.075),vec3(.13,.17,.05),hash12(id)); crop=mix(crop,vec3(.17,.115,.07),step(.8,hash12(id+9.))); alb=mix(alb,mix(crop*(.85+.3*b),wood*1.2,smoothstep(.07,.03,hedge)*fine),k*.85); }
  alb=mix(alb,vec3(.40,.35,.26),smoothstep(3.4,1.4,vP.y-uSea+1.5*(b-.5))*smoothstep(.3,.1,slope));               // beach
  float town=uCity*smoothstep(2700.,900.,length(vP.xz-vec2(-260.,-1500.))+500.*(a-.5))*smoothstep(.40,.2,slope)*smoothstep(2.,5.,vP.y); alb=mix(alb,vec3(.17,.165,.16)*(.7+.6*b),town*.9);
  float sn=smoothstep(uSnow-130.,uSnow+90.,up+260.*(b-.5)*.5)*smoothstep(.55,.30,slope+.10*(b-.5)); alb=mix(alb,vec3(.80,.84,.90),sn);
  float ao=mix(.35,1.,vK.x*vK.x); float sh=sunShadow(vP+n*3.,.0012); float nl=max(dot(n,uSun),0.); sh=mix(sh,.35+.65*sh,uLapse*.6);
  vec3 col=alb*(uSunCol*nl*sh+uAmb*ao*(.55+.45*n.y)+uSunCol*.05*ao); 
  // street lamps
  if(town>.02){ vec2 g=vP.xz/34.; vec2 id=floor(g); float l=smoothstep(.10,.0,length(fract(g)-.5-.3*(vec2(hash12(id),hash12(id+7.))-.5))); float far=smoothstep(400.,2600.,dist); col+=vec3(1.,.58,.24)*town*uNight*mix(l*3.,.10,far); }
  col=haze(col,vP); gl_FragColor=vec4(col,1.); }`;

const SEA_F = /* glsl */`
varying vec3 vP; uniform sampler2D uMirror; uniform vec2 uRes; uniform float uFlat;
vec3 wave(vec2 p,float t){ float e=.35; float k=0.; vec2 g=vec2(0.); float a=1.; for(int i=0;i<4;i++){ vec2 q=p+vec2(t*(1.1+.3*float(i)),-t*.7); g+=a*vec2(vnoise(q+vec2(e,0.))-vnoise(q-vec2(e,0.)),vnoise(q+vec2(0.,e))-vnoise(q-vec2(0.,e))); p=mat2(1.5,1.1,-1.1,1.5)*p; a*=.55; } return vec3(g,k); }
void main(){
  vec3 v=vP-uCam; float dist=length(v); vec3 V=v/dist; float t=uTime*(1.-uLapse*.9); float near=smoothstep(1500.,40.,dist),mid=smoothstep(9000.,500.,dist);
  vec2 g=wave(vP.xz/7.5,t*.35).xy*.17*mid+wave(vP.xz/1.6,t*.9).xy*.10*near+wave(vP.xz/70.,t*.06).xy*.05; g*=(1.-.72*uLapse); vec3 n=normalize(vec3(-g.x,1.,-g.y));
  vec3 R=reflect(V,n); R.y=abs(R.y)+.004; R=normalize(R); float fr=.02+.98*pow(1.-max(dot(-V,n),0.),5.); fr=min(fr,.86);
  vec2 uv=gl_FragCoord.xy/uRes; uv.y=1.-uv.y; uv+=vec2(g.x*.12,g.y*.55)*mix(.30,1.,near); vec4 m=texture2D(uMirror,clamp(uv,.002,.998)); vec3 ref=mix(sky(R,0.),m.rgb,m.a);
  vec3 deep=mix(vec3(.006,.030,.040),vec3(.018,.085,.095),smoothstep(-.1,.4,uSun.y)*.8)*(uAmb*1.3+uSunCol*max(uSun.y,0.)*.35);
  vec3 col=mix(deep,ref,fr); vec3 H=normalize(uSun-V); float rough=mix(900.,120.,smoothstep(200.,6000.,dist)); col+=uSunCol*pow(max(dot(n,H),0.),rough)*min(8.,rough*.012)*smoothstep(-.03,.05,uSun.y)*(1.-uLapse*.6);
  if(uClip>-1e4) discard; gl_FragColor=vec4(haze(col,vP),1.); }`;
const ICE_F = /* glsl */`
varying vec3 vP; float H(vec2 p){ float a=fbm(p/260.),r=1.-abs(vnoise(p/46.+a*3.)*2.-1.); return a*16.+pow(r,6.)*-7.+fbm(p/22.)*3.; }
void main(){ if(uIce<uSea+.1) discard; float dist=length(vP-uCam); float e=1.2+dist*.002; float h=H(vP.xz); vec3 n=normalize(vec3(H(vP.xz-vec2(e,0.))-H(vP.xz+vec2(e,0.)),2.*e,H(vP.xz-vec2(0.,e))-H(vP.xz+vec2(0.,e))));
  vec3 alb=mix(vec3(.22,.50,.66),vec3(.86,.90,.94),smoothstep(1.,9.,h)); gl_FragColor=vec4(haze(alb*(uSunCol*max(dot(n,uSun),0.)+uAmb),vP),1.); }`;

// ---- things people build. Each knows the year it goes up and the year it comes down.
const LIFE = /* glsl */`attribute vec4 iPos; attribute vec4 iBox; attribute vec4 iLife; varying vec3 vP,vN,vL; varying vec4 vS; varying float vAge;
float alive(){ float up=smoothstep(iLife.x,iLife.x+iLife.w,uYear),dn=smoothstep(iLife.y,iLife.y+iLife.w*2.5,uYear); return up*(1.-dn*(1.-iLife.z)); }`;
const HOUSE_V = LIFE + /* glsl */`attribute vec3 aN;
void main(){ float k=alive(); vec3 q=position*vec3(iBox.x,iBox.y*k,iBox.z); vL=position; float c=cos(iBox.w),s=sin(iBox.w); q.xz=mat2(c,-s,s,c)*q.xz; vN=aN; vN.xz=mat2(c,-s,s,c)*vN.xz; vP=iPos.xyz+q-vec3(0.,1.2,0.); vS=vec4(iBox.xyz,iPos.w); vAge=smoothstep(iLife.y-200.,iLife.y+400.,uYear); gl_Position=k<.004?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const HOUSE_F = /* glsl */`
varying vec3 vP,vN,vL; varying vec4 vS; varying float vAge;
void main(){ if(vP.y<uClip) discard; vec3 n=normalize(vN); float dist=length(vP-uCam); float r=vS.w; bool roof=n.y>.2; vec3 wall=mix(mix(vec3(.62,.55,.43),vec3(.72,.70,.64),fract(r*7.)),vec3(.50,.34,.24),step(.78,fract(r*13.))),tile=mix(vec3(.34,.13,.075),vec3(.16,.15,.15),step(.62,fract(r*29.)));
  vec3 alb=roof?tile*(.8+.4*vnoise(vP.xz*2.)):wall*(.85+.2*vnoise(vP.xz*.7+vP.y)); vec3 em=vec3(0.);
  if(!roof){ vec2 u=vec2(abs(n.x)>.7||abs(vL.x)>.499?vL.z*vS.z:vL.x*vS.x,(vL.y)*vS.y)/vec2(2.7,2.9); vec2 id=floor(u),f=fract(u)-.5; float w=smoothstep(.02,-.02,max(abs(f.x)-.17,abs(f.y)-.24))*step(0.,id.y); float blur=smoothstep(500.,1500.,dist); w=mix(w,.16,blur); float on=step(.45,hash12(id+r*91.)); alb=mix(alb,vec3(.05,.06,.07),w*.9); em=vec3(1.,.56,.22)*w*on*(uNight*3.2)*(1.-vAge); }
  float sh=sunShadow(vP+n*1.5,.0010); sh=mix(sh,.4+.6*sh,uLapse*.6); vec3 col=alb*(uSunCol*max(dot(n,uSun),0.)*sh+uAmb*(.62+.38*n.y)*mix(.55,1.,smoothstep(0.,.5,vL.y)))+em; gl_FragColor=vec4(haze(col,vP),1.); }`;
const TOWER_F = /* glsl */`
varying vec3 vP,vN,vL; varying vec4 vS; varying float vAge;
void main(){ if(vP.y<uClip) discard; vec3 n=normalize(vN); vec3 v=vP-uCam; float dist=length(v); vec3 V=v/dist; float r=vS.w; vec3 base=mix(vec3(.56,.54,.50),mix(vec3(.33,.36,.40),vec3(.55,.44,.33),fract(r*17.)),step(.45,fract(r*5.))); vec3 alb=base,em=vec3(0.); float gl=0.;
  if(n.y<.5){ float ax=abs(n.x)>abs(n.z)?vL.z*vS.z:vL.x*vS.x; vec2 u=vec2(ax,vL.y*vS.y)/vec2(3.4,3.7); vec2 id=floor(u),f=fract(u)-.5; float strip=step(.5,fract(r*41.)); float blur=smoothstep(900.,3200.,dist); float w=smoothstep(.03,-.03,max((abs(f.x)-mix(.30,.46,strip)),abs(f.y)-.28)); w=mix(w,.42,blur); gl=w; alb=mix(base,vec3(.06,.075,.09),w*.85);
    float on=step(.52,hash12(id+r*57.)),fl=step(.72,hash12(vec2(id.y,r*31.))); float lit=mix(max(on,fl),.62,blur*.7); vec3 tint=mix(vec3(1.,.66,.34),vec3(.70,.86,1.),step(.68,hash12(id*3.+r))); em=mix(tint,vec3(1.,.66,.36),blur)*w*lit*uNight*1.05*(1.-vAge)*mix(.75,1.3,fract(r*3.)); }
  float green=vAge*smoothstep(.30,.62,fbm(vP.xz*.06+vP.y*.05)+.25*max(n.y,0.)); alb=mix(alb,vec3(.055,.085,.030),green*.85); alb*=1.-.35*vAge;
  float sh=sunShadow(vP+n*2.,.0010); sh=mix(sh,.4+.6*sh,uLapse*.6); vec3 col=alb*(uSunCol*max(dot(n,uSun),0.)*sh+uAmb*(.60+.40*n.y)*mix(.35,1.,smoothstep(0.,90.,vL.y*vS.y)))+em; vec3 R=reflect(V,n); float fr=.05+.6*pow(1.-max(dot(-V,n),0.),4.); col+=air(normalize(vec3(R.x,abs(R.y)+.02,R.z)))*gl*fr*(1.-vAge)*(.5+.5*sh); gl_FragColor=vec4(haze(col,vP),1.); }`;
const GROWN_V = LIFE + /* glsl */`attribute vec3 aN;
void main(){ float k=alive(); float h=smoothstep(iLife.x,iLife.x+iLife.w*4.,uYear); vec3 q=position; float cap=smoothstep(.74,.97,q.y); q.xz*=mix(iBox.x*(.35+.65*h),iBox.z*h,cap); q.xz+=vec2(sin(iBox.w),cos(iBox.w))*iBox.y*.10*pow(position.y,2.); q.y*=iBox.y*k; vL=position; vN=normalize(vec3(aN.x/mix(iBox.x,iBox.z,cap),aN.y/iBox.y,aN.z/mix(iBox.x,iBox.z,cap))); vP=iPos.xyz+q-vec3(0.,6.,0.); vS=vec4(iBox.xyz,iPos.w); vAge=smoothstep(33000.,39000.,uYear)*(1.-.4*fract(iPos.w*7.)); gl_Position=k<.004?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const GROWN_F = /* glsl */`
varying vec3 vP,vN,vL; varying vec4 vS; varying float vAge;
void main(){ if(vP.y<uClip) discard; vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec3 v=vP-uCam; float dist=length(v); vec3 V=v/dist; float a=atan(vL.z,vL.x); float rib=.5+.5*sin(a*24.+vL.y*5.); vec3 alb=mix(vec3(.70,.66,.58),vec3(.86,.82,.74),rib); alb=mix(alb,vec3(.10,.15,.055),smoothstep(.35,.75,vAge*(.6+.7*fbm(vP.xz*.02+vP.y*.013))+.25*max(n.y,0.)*vAge));
  float cap=smoothstep(.76,.97,vL.y); float sh=sunShadow(vP+n*4.,.0012); sh=mix(sh,.4+.6*sh,uLapse*.6); vec3 col=alb*(uSunCol*max(dot(n,uSun),0.)*sh+uAmb*(.6+.4*n.y)); col+=alb*vec3(1.,.8,.55)*uSunCol*cap*max(-dot(n,uSun),0.)*.40;                      // light through the canopy
  float ring=floor(vL.y*vS.y/11.); float cell=hash12(vec2(floor(a*vS.x*.55+ring*.37),ring)); float far=smoothstep(1500.,5000.,dist); float w=mix(step(.55,cell)*smoothstep(.36,.22,abs(fract(vL.y*vS.y/11.)-.5)),.12,far)*(1.-cap*.6); col+=vec3(.55,.95,.80)*w*uNight*1.6*(1.-vAge*.85); col+=vec3(.45,1.,.80)*pow(rib,8.)*cap*uNight*.35*(1.-vAge); gl_FragColor=vec4(haze(col,vP),1.); }`;
const TREE_V = /* glsl */`attribute vec4 iPos; varying vec3 vP,vN; varying float vR;
void main(){ float want=uForest*1.12-.06; float k=smoothstep(iPos.w,iPos.w+.10,want)*(1.-smoothstep(uSnow-60.,uSnow+160.,iPos.y+200.*fract(iPos.w*37.)))*step(uSea+1.5,iPos.y); float s=(7.+9.*fract(iPos.w*91.))*k; float pine=step(.45,fract(iPos.w*53.)+smoothstep(80.,420.,iPos.y)*.5); vec3 q=position; q.xz*=mix(.62,mix(.50,.05,smoothstep(-.4,1.,q.y)),pine); q.y=q.y*mix(.62,1.05,pine)+.55; vP=iPos.xyz+q*s; vN=normalize(vec3(position.x,position.y*.7+.25,position.z)); vR=fract(iPos.w*17.); gl_Position=k<.01?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(vP,1.); }`;
const TREE_F = /* glsl */`varying vec3 vP,vN; varying float vR;
void main(){ if(vP.y<uClip) discard; vec3 n=normalize(vN+.7*(vec3(vnoise(vP.xz*1.1),vnoise(vP.yz*1.1),vnoise(vP.xy*1.1))-.5)); vec3 alb=mix(vec3(.034,.062,.020),vec3(.085,.105,.030),vR)*(.7+.6*vnoise(vP.xy*.9+vP.z)); float sh=sunShadow(vP+n*2.,.0012); vec3 col=alb*(uSunCol*(max(dot(n,uSun),0.)*.85+.12)*sh+uAmb*(.55+.45*n.y)); gl_FragColor=vec4(haze(col,vP),1.); }`;
const SHADOW_F = `void main(){ gl_FragColor=vec4(1.); }`;

function inst(geo, n, attrs) { const g = new THREE.InstancedBufferGeometry(); g.index = geo.index; for (const k in geo.attributes) g.setAttribute(k, geo.attributes[k]); for (const [k, a] of Object.entries(attrs)) g.setAttribute(k, new THREE.InstancedBufferAttribute(a, 4)); g.instanceCount = n; return g; }
function flat(tris) { const P = [], N = []; for (const [a, b, c] of tris) { const u = new THREE.Vector3(...b).sub(new THREE.Vector3(...a)), w = new THREE.Vector3(...c).sub(new THREE.Vector3(...a)), n = u.cross(w).normalize(); P.push(...a, ...b, ...c); for (let i = 0; i < 3; i++) N.push(n.x, n.y, n.z); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('aN', new THREE.Float32BufferAttribute(N, 3)); return g; }
const quad = (a, b, c, d) => [[a, b, c], [a, c, d]];
function gable() { const h = .62, w = .5, o = .58, y = h - .04, T = []; const c = [[-w, 0, w], [w, 0, w], [w, 0, -w], [-w, 0, -w]], t = c.map(([x, , z]) => [x, h, z]); for (let i = 0; i < 4; i++) T.push(...quad(c[i], c[(i + 1) % 4], t[(i + 1) % 4], t[i])); T.push([t[0], t[1], [0, 1, w]], [t[2], t[3], [0, 1, -w]], ...quad([o, y, o], [o, y, -o], [0, 1.02, -o], [0, 1.02, o]), ...quad([-o, y, -o], [-o, y, o], [0, 1.02, o], [0, 1.02, -o])); return flat(T); }
function setback() { const T = []; const b = (s, y0, y1, r = 1) => { const c = [[-s, y0, s * r], [s, y0, s * r], [s, y0, -s * r], [-s, y0, -s * r]], t = c.map(([x, , z]) => [x, y1, z]); for (let i = 0; i < 4; i++) T.push(...quad(c[i], c[(i + 1) % 4], t[(i + 1) % 4], t[i])); T.push(...quad(...t)); }; b(.5, 0, .55); b(.40, .55, .84, .9); b(.27, .84, .96); b(.04, .96, 1.12); return flat(T); }
function grown() { const nu = 72, nv = 48, P = [], I = []; const R = y => y < .76 ? 1 + .9 * Math.pow(1 - y, 5) - .35 * Math.sin(Math.min(1, y / .76) * Math.PI) : 0; for (let j = 0; j <= nv; j++) for (let i = 0; i <= nu; i++) { const v = j / nv, a = i / nu * Math.PI * 2; let y, r; if (v < .62) { y = v / .62 * .76; r = R(y); } else { const t = (v - .62) / .38; y = .76 + .22 * Math.sin(t * Math.PI / 2) ** .8 - .05 * t * t; r = .75 + .25 * t; r = t < .02 ? .8 : .08 + .92 * t ** 1.6 * (1 + .07 * Math.sin(a * 12) * t); if (t < .3) r = Math.max(r, .72 * (1 - t / .3) * .3); } const f = 1 + .05 * Math.sin(a * 6); P.push(Math.cos(a) * r * f, y, Math.sin(a) * r * f); } for (let j = 0; j < nv; j++) for (let i = 0; i < nu; i++) { const a = j * (nu + 1) + i; I.push(a, a + nu + 1, a + 1, a + 1, a + nu + 1, a + nu + 2); } const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setIndex(I); g.computeVertexNormals(); g.setAttribute('aN', g.attributes.normal); return g; }

export async function buildFarrow(renderer, quality = 1) {
  const [m, bin] = await Promise.all([json('assets/farrow.json'), inflate('assets/farrow-data.json')]); const n = m.na * m.nr, H = new Uint16Array(bin, 0, n), ao = new Uint8Array(bin, n * 2, n), flow = new Uint8Array(bin, n * 3, n), at = Math.ceil(n * 4 / 4) * 4, plots = new Float32Array(bin, at, m.plots * 3), wood = new Float32Array(bin, at + m.plots * 12, m.trees * 3);
  const scene = new THREE.Scene(), casters = new THREE.Scene(), sky = skyDome(); scene.add(sky); const cast = (geo, vs, extra) => { const o = new THREE.Mesh(geo, new THREE.ShaderMaterial({ vertexShader: 'precision highp float; uniform float uYear,uForest,uSnow,uSea;' + vs, fragmentShader: SHADOW_F, uniforms: { ...F, ...extra }, side: THREE.DoubleSide, colorWrite: false })); o.frustumCulled = false; casters.add(o); };
  // land
  { const pos = new Float32Array(n * 3), Y = i => m.lo + (m.hi - m.lo) * H[i] / 65535, nor = new Uint8Array(n * 4), idx = new Uint32Array((m.na - 1) * (m.nr - 1) * 6), lr = Math.log(m.r1 / m.r0);
    for (let j = 0, k = 0; j < m.na; j++) { const a = -m.a + 2 * m.a * j / (m.na - 1), s = Math.sin(a), c = Math.cos(a); for (let i = 0; i < m.nr; i++, k++) { const r = m.r0 * Math.exp(lr * i / (m.nr - 1)); pos[k * 3] = s * r; pos[k * 3 + 1] = Y(k); pos[k * 3 + 2] = -c * r; } }
    const u = new THREE.Vector3(), w = new THREE.Vector3(); for (let j = 0, k = 0; j < m.na; j++) for (let i = 0; i < m.nr; i++, k++) { const a = j < m.na - 1 ? k + m.nr : k, b = j ? k - m.nr : k, c = i < m.nr - 1 ? k + 1 : k, d = i ? k - 1 : k; u.set(pos[a * 3] - pos[b * 3], pos[a * 3 + 1] - pos[b * 3 + 1], pos[a * 3 + 2] - pos[b * 3 + 2]); w.set(pos[c * 3] - pos[d * 3], pos[c * 3 + 1] - pos[d * 3 + 1], pos[c * 3 + 2] - pos[d * 3 + 2]); u.cross(w).normalize(); if (u.y < 0) u.negate(); const o = (i * m.na + j) * 4; nor[o] = u.x * 127 + 128; nor[o + 1] = u.y * 127 + 128; nor[o + 2] = u.z * 127 + 128; nor[o + 3] = 255; }
    let q = 0; for (let j = 0; j < m.na - 1; j++) for (let i = 0; i < m.nr - 1; i++) { const a = j * m.nr + i, b = a + m.nr; if (H[a] + H[b] + H[a + 1] + H[b + 1] === 0) continue; idx.set([a, a + 1, b, b, a + 1, b + 1], q); q += 6; }
    const nt = new THREE.DataTexture(nor, m.na, m.nr, THREE.RGBAFormat); nt.minFilter = nt.magFilter = THREE.LinearFilter; nt.needsUpdate = true;
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(pos, 3)); g.setAttribute('aH', new THREE.BufferAttribute(H, 1, true)); g.setAttribute('aAo', new THREE.BufferAttribute(ao, 1, true)); g.setAttribute('aFlow', new THREE.BufferAttribute(flow, 1, true)); g.setIndex(new THREE.BufferAttribute(idx.slice(0, q), 1));
    const ex = { uH: { value: new THREE.Vector2(m.lo, m.hi) }, uNorm: { value: nt }, uFan: { value: new THREE.Vector4(m.a, m.r0, lr, 0) } }; const o = new THREE.Mesh(g, mat(LAND_V, LAND_F, ex, { side: THREE.DoubleSide })); o.frustumCulled = false; scene.add(o); cast(g, LAND_V, ex); }
  // sea and ice
  const mirror = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType }), seaU = { uMirror: { value: mirror.texture }, uRes: { value: new THREE.Vector2(1, 1) }, uFlat: { value: 0 } }; const plane = new THREE.PlaneGeometry(120000, 120000, 1, 1).rotateX(-Math.PI / 2);
  const sea = new THREE.Mesh(plane, mat(`varying vec3 vP; void main(){ vP=vec3(position.x,uSea,position.z); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`, SEA_F, seaU, { side: THREE.DoubleSide })); sea.frustumCulled = false; scene.add(sea);
  const ice = new THREE.Mesh(plane, mat(`varying vec3 vP; void main(){ vP=vec3(position.x,uIce,position.z); gl_Position=projectionMatrix*viewMatrix*vec4(vP,1.); }`, ICE_F, {}, { side: THREE.DoubleSide })); ice.frustumCulled = false; scene.add(ice);
  // houses, in five waves
  const r = rng(9), pick = (list, f) => { const A = [], B = [], C = []; for (const i of list) { const e = f(i, [plots[i * 3], plots[i * 3 + 2], plots[i * 3 + 1]]); if (!e) continue; A.push(...e[0], r()); B.push(...e[1]); C.push(...e[2]); } return [A.length / 4, { iPos: new Float32Array(A), iBox: new Float32Array(B), iLife: new Float32Array(C) }]; };
  const all = [...Array(m.plots).keys()], some = (n0, a = 0, b = m.plots) => { const s = new Set(); while (s.size < n0) s.add(a + Math.floor(r() * (b - a))); return [...s]; };
  const home = (birth, death, big = 1) => (i, p) => [p, [9 * big * (.8 + .5 * r()), 8.5 * big * (.8 + .6 * r()), 13 * big * (.8 + .6 * r()), Math.atan2(p[0] + 260, p[2] + 1500) + (r() < .5 ? 0 : 1.571) + .25 * (r() - .5)], [birth(i), death(i), 0, 12 + 20 * r()]];
  const H1 = pick([...all.slice(0, 700), ...some(260, 700, 5000)], home(i => 38 + 900 * (i / 5000) ** .5 * (.4 + r()), () => 950 + 1300 * r())), H2 = pick(some(Math.round(5200 * quality), 2500), home(i => 900 + 1500 * r(), () => 4300 + 4200 * r(), 1.15)), H3 = pick(some(620, 0, 3500), home(() => 22750 + 3800 * r(), () => 26800 + 4200 * r(), .9)), H4 = pick([...some(520, 0, 1800), ...some(240, 1800)], home(() => 34200 + 4800 * r(), () => 1e6, 1.0));
  const join = (...L) => { const c = L.reduce((s, [k]) => s + k, 0), o = {}; for (const k of ['iPos', 'iBox', 'iLife']) { o[k] = new Float32Array(c * 4); let a = 0; for (const [, d] of L) { o[k].set(d[k], a); a += d[k].length; } } return [c, o]; };
  const add = (geo, [c, a], vs, fs, opt = {}) => { const g = inst(geo, c, a), o = new THREE.Mesh(g, mat(vs, fs, {}, opt)); o.frustumCulled = false; scene.add(o); cast(g, vs); return o; };
  add(gable(), join(H1, H2, H3, H4), HOUSE_V, HOUSE_F);
  const T = pick(all.slice(0, 7200).filter(() => r() < .52 * quality + .1), (i, p) => { const c = Math.exp(-((Math.hypot(p[0] + 520, p[2] + 1750) / 620) ** 2)), c2 = Math.exp(-((Math.hypot(p[0] - 520, p[2] + 2700) / 420) ** 2)), h = 16 + 34 * r() + (300 * c + 210 * c2) * r() ** 1.7, w = 13 + 16 * r() + h * .05, born = 950 + 1500 * r() * (1 - .5 * c) + h * 1.2; return [p, [w, h, w * (.7 + .6 * r()), Math.round(r() * 3) * 1.571 + .35], [born, 4700 + 3600 * r(), .10 + .38 * r() * r(), 40 + h * .25]]; });
  // what the ice leaves standing: nothing
  for (let i = 0; i < T[0]; i++) if (r() < .5) T[1].iLife[i * 4 + 2] *= .3; add(setback(), T, HOUSE_V.replace('float k=alive();', 'float k=alive()*(1.-smoothstep(11200.,12800.,uYear+900.*iPos.w)*.985);'), TOWER_F);
  const spots = [[-1500, -2300], [-820, -2900], [-300, -3900], [420, -3650], [-2300, -1500], [-1250, -4600], [900, -4700], [-2600, -3400], [200, -5600], [1450, -3300], [-900, -1250], [90, -1700], [640, -2050], [-3300, -2400], [-600, -6600], [1700, -6200], [-1900, -900], [330, -2650]]; let gi = 0;
  add(grown(), pick(spots.map((_, i) => i), i => { const [x, z] = spots[i], big = .7 + .6 * r(); gi++; return [[x, -4, z], [26 * big + 8, (i > 10 && i < 13 ? 420 : 620) * big + 160 * r(), 210 * big + 60 * r(), r() * 6.28], [23900 + i * 190 + 400 * r(), i % 3 === 1 ? 33500 + 2500 * r() : 1e6, .16, 900]]; }), GROWN_V, GROWN_F, { side: THREE.DoubleSide });
  // trees
  { const k = Math.round(m.trees * (.4 + .6 * quality)), a = new Float32Array(k * 4); for (let i = 0; i < k; i++) { a[i * 4] = wood[i * 3]; a[i * 4 + 1] = wood[i * 3 + 2]; a[i * 4 + 2] = wood[i * 3 + 1]; a[i * 4 + 3] = r(); } add(new THREE.IcosahedronGeometry(1, 1), [k, { iPos: a }], TREE_V, TREE_F); }
  // boats at three different times, and what flew over the city
  { const T2 = [], w = .5; T2.push(...quad([-w, .3, 1.6], [w, .3, 1.6], [w * .5, -.1, 1.4], [-w * .5, -.1, 1.4]), ...quad([w, .3, 1.6], [0, .45, -2.1], [0, 0, -1.7], [w * .5, -.1, 1.4]), ...quad([0, .45, -2.1], [-w, .3, 1.6], [-w * .5, -.1, 1.4], [0, 0, -1.7]), [[-w, .3, 1.6], [0, .45, -2.1], [w, .3, 1.6]], [[0, .6, -1.7], [0, .6, 1.2], [0, 3.6, -.1]], [[0, .6, 1.2], [0, .6, -1.7], [0, 3.6, -.1]]); const c = 34, P = new Float32Array(c * 4), L = new Float32Array(c * 4), B = new Float32Array(c * 4); for (let i = 0; i < c; i++) { const a = r() * 6.28, d = 160 + 620 * r() ** .7; P.set([330 + Math.cos(a) * d, 0, -1050 + Math.sin(a) * d, r()], i * 4); const e = i % 3; L.set([[60 + 200 * r(), 1300, 0, 20], [22750, 30500, 0, 60], [34500 + 1500 * r(), 1e6, 0, 60]][e], i * 4); const s = 2.4 + 2.2 * r(); B.set([s, s, s, r() * 6.28], i * 4); }
    const o = new THREE.Mesh(inst(flat(T2), c, { iPos: P, iBox: B, iLife: L }), mat(LIFE + `attribute vec3 aN; void main(){ float k=alive(); vec3 q=position*iBox.xyz; float t=uTime*(1.-uLapse)*.25+iPos.w*60.,a=iBox.w+t*.04; float c=cos(a),s=sin(a); q.y+=.12*sin(t*5.); q.xy+=vec2(-q.y,q.x)*.05*sin(t*3.); q.xz=mat2(c,-s,s,c)*q.xz; vN=aN; vN.xz=mat2(c,-s,s,c)*vN.xz; vL=position; vS=vec4(iPos.w); vAge=0.; vP=vec3(iPos.x+cos(t*.05+iPos.w*9.)*50.,uSea,iPos.z+sin(t*.05+iPos.w*9.)*50.)+q; gl_Position=k<.5?vec4(2.,2.,2.,1.):projectionMatrix*viewMatrix*vec4(vP,1.); }`, `varying vec3 vP,vN,vL; varying vec4 vS; varying float vAge; void main(){ if(vP.y<uClip) discard; vec3 n=normalize(vN); if(!gl_FrontFacing) n=-n; vec3 alb=vL.y>.59?mix(vec3(.75,.68,.54),vec3(.55,.16,.09),step(.7,vS.x)):vec3(.16,.11,.08); vec3 col=alb*(uSunCol*(max(dot(n,uSun),0.)*.8+.15)+uAmb); if(length(vL-vec3(0.,.55,1.1))<.25) col+=vec3(1.,.6,.25)*uNight*4.; gl_FragColor=vec4(haze(col,vP),1.); }`, {}, { side: THREE.DoubleSide })); o.frustumCulled = false; scene.add(o); }
  { const c = 900, P = new Float32Array(c * 4); for (let i = 0; i < c; i++) P.set([Math.floor(r() * 7), r(), r(), r()], i * 4); const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(c * 3), 3)); g.setAttribute('iPos', new THREE.BufferAttribute(P, 4)); const o = new THREE.Points(g, mat(`attribute vec4 iPos; varying float vA; uniform float uDpr; void main(){ float w=smoothstep(1700.,2500.,uYear)*(1.-smoothstep(4200.,5200.,uYear)); float l=iPos.x; float dir=mod(l,2.)*2.-1.; float t=fract(iPos.y+dir*uTime*(.004+.002*fract(l*.37))*(1.-uLapse*.6)); float a=l*.62+.3; vec3 p=vec3(-300.,150.+l*42.,-1900.)+vec3(cos(a),0.,sin(a))*(t-.5)*9000.+vec3(-sin(a),0.,cos(a))*((l-3.)*260.+500.*sin(t*4.+l)); p.y+=8.*iPos.z; vA=w*(.25+uNight)*smoothstep(0.,.1,t)*smoothstep(1.,.9,t); vec4 q=viewMatrix*vec4(p,1.); gl_Position=projectionMatrix*q; gl_PointSize=vA<.01?0.:clamp(3000./-q.z,1.1,3.2)*uDpr; }`, `varying float vA; void main(){ float d=length(gl_PointCoord-.5); gl_FragColor=vec4(vec3(1.,.85,.62)*smoothstep(.5,.1,d)*vA*1.5,0.); }`, { uDpr: { value: renderer.getPixelRatio() } }, { transparent: true, depthWrite: false, blending: THREE.CustomBlending, blendSrc: THREE.OneFactor, blendDst: THREE.OneFactor })); o.frustumCulled = false; scene.add(o); }

  // ---- shadow and reflection
  const S = Math.round(quality > .7 ? 3072 : 1536), shadow = new THREE.WebGLRenderTarget(S, S, { depthTexture: new THREE.DepthTexture(S, S, THREE.UnsignedIntType), minFilter: THREE.NearestFilter, magFilter: THREE.NearestFilter }); F.uShadowMap.value = shadow.depthTexture; const sc = new THREE.OrthographicCamera(-2300, 2300, 2300, -2300, 10, 16000), bias = new THREE.Matrix4().set(.5, 0, 0, .5, 0, .5, 0, .5, 0, 0, .5, .5, 0, 0, 0, 1), mc = new THREE.PerspectiveCamera();
  const mid = new THREE.Vector3(-250, 60, -2300);
  return { scene, mirror,
    size(w, h) { seaU.uRes.value.set(w, h); mirror.setSize(Math.max(2, w >> 1), Math.max(2, h >> 1)); },
    cast() { if (F.uSun.value.y < -.05) return; sc.position.copy(mid).addScaledVector(F.uSun.value.clone().setY(Math.max(.07, F.uSun.value.y)).normalize(), 8000); sc.lookAt(mid); sc.updateMatrixWorld(); F.uShadowMat.value.copy(bias).multiply(sc.projectionMatrix).multiply(sc.matrixWorldInverse); renderer.setRenderTarget(shadow); renderer.clear(); renderer.render(casters, sc); },
    reflect(cam) { const s = F.uSea.value; mc.projectionMatrix.copy(cam.projectionMatrix); mc.projectionMatrixInverse.copy(cam.projectionMatrixInverse); mc.matrixAutoUpdate = false; mc.matrixWorldAutoUpdate = false; mc.matrixWorld.set(1, 0, 0, 0, 0, -1, 0, 2 * s, 0, 0, 1, 0, 0, 0, 0, 1).multiply(cam.matrixWorld).multiply(new THREE.Matrix4().makeScale(1, -1, 1)); mc.matrixWorldInverse.copy(mc.matrixWorld).invert(); F.uClip.value = s + .05; sky.visible = ice.visible = sea.visible = false; renderer.setRenderTarget(mirror); renderer.setClearColor(0, 0); renderer.clear(); renderer.render(scene, mc); sky.visible = ice.visible = sea.visible = true; F.uClip.value = -1e5; } };
}

/** The sun, and everything that follows from where it is. `day` 0 is sunrise, .25 noon, .5 sunset. */
const SET = new THREE.Vector3(.40, 0, -.92).normalize(), TOP = new THREE.Vector3(-.34, .80, -.10).normalize(), tmp = new THREE.Vector3(), MEAN = new THREE.Vector3(-.62, .52, -.12).normalize();
export function weather(day, lapse = 0, cloud = .45, season = 0) {
  const a = (day - .5) * Math.PI * 2, s = F.uSun.value; tmp.copy(SET).multiplyScalar(Math.cos(a)).addScaledVector(TOP, -Math.sin(a)).normalize(); F.uTrail.value.copy(MEAN); s.copy(tmp).lerp(MEAN, lapse).normalize(); 
  const y = s.y, up = smooth(-.05, .10, y); F.uSunCol.value.set(1, .36 + .56 * smooth(0, .42, y), .12 + .72 * smooth(.02, .55, y)).multiplyScalar(3.3 * up * (.55 + .45 * smooth(0, .3, y)));
  const d = smooth(-.18, .25, y), low = Math.exp(-(((y - .02) / .17) ** 2)); F.uAmb.value.set(.020 + .23 * d + .12 * low, .030 + .30 * d + .05 * low, .062 + .42 * d + .05 * low); F.uNight.value = (1 - smooth(-.10, .10, y)) * (1 - lapse) + .32 * lapse; F.uLapse.value = lapse; F.uCloud.value = cloud + .05 * season;
}
