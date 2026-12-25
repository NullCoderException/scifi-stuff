// The cabin: geometry and lightmaps from tools/house.py, and the materials it's made of.
import { grab } from './load.js';
import * as THREE from 'three';
import { share } from './world.js';
import { AIR, AIR_UNIFORMS } from './air.js';

const D = { meta: null, bin: null, tex: {} };
export const env = { value: null };               // the room as the lamp sees it, for brass and glass
export const canSpot = { at: { value: new THREE.Vector2() }, down: { value: 1 } };

export async function inflate(url) {
  const r = await grab(url);
  const text = atob((await r.json()).gzip), raw = new Uint8Array(text.length); for (let i = 0; i < raw.length; i++) raw[i] = text.charCodeAt(i);
  return new Response(new Blob([raw]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
}
export async function lightmap(url, renderer) {
  const r = await grab(url);
  const t = new THREE.Texture(await createImageBitmap(await r.blob(), { colorSpaceConversion: 'none', imageOrientation: 'none' }));
  t.flipY = false; t.colorSpace = THREE.NoColorSpace; t.generateMipmaps = true; t.minFilter = THREE.LinearMipmapLinearFilter; t.anisotropy = Math.min(8, renderer.capabilities.getMaxAnisotropy()); t.needsUpdate = true; return t;
}
export async function loadCabin(renderer) {
  const names = ['near-lamp', 'near-sky', 'in-lamp', 'in-sky', 'out-sky'];
  const [meta, bin, ...tx] = await Promise.all([fetch('assets/house.json').then(r => r.json()), inflate('assets/house-data.json'), ...names.map(n => lightmap(`assets/house-${n}.webp`, renderer))]);
  D.meta = meta; D.bin = bin; names.forEach((n, i) => { D.tex[n] = tx[i]; });
}

/** Reflections off anything polished. `h` is where the reflection points, `lod` how blurred. */
export const SHINE = /* glsl */`
uniform samplerCube uEnv;
vec3 roomAt(vec3 p,vec3 h,float lod){           // the map was taken at the flame; lean the ray so near things line up
  vec3 q=normalize(p*.55+h*1.6); return textureLod(uEnv,vec3(-q.x,q.yz),lod).rgb*uFlame/.8; }
float ggx(float nh,float a){ float a2=a*a,d=nh*nh*(a2-1.)+1.; return a2/(3.14159*d*d); }
`;

const VERT = /* glsl */`
${AIR}
attribute vec4 aCol; attribute vec4 aGrain; attribute vec2 aUv; attribute float aKind; attribute vec4 aNor;
centroid varying vec3 vPos,vN,vC,vG; centroid varying vec2 vUv; varying float vW; flat varying float vK;
void main(){ vec4 p=modelMatrix*vec4(position,1.); vPos=p.xyz; vN=aNor.xyz; vC=aCol.rgb*aCol.rgb; vG=aGrain.xyz*81.92-16.; vUv=aUv; vK=aKind; gl_Position=projectionMatrix*viewMatrix*p; vW=gl_Position.w; }`;

const FRAG = /* glsl */`
${AIR}
${SHINE}
centroid varying vec3 vPos,vN,vC,vG; centroid varying vec2 vUv; varying float vW; flat varying float vK;
uniform sampler2D uLampMap,uSkyMap; uniform vec2 uCan; uniform float uCanDown;
float stroke(vec2 q,vec2 a,vec2 b,float w){ vec2 d=b-a; float t=clamp(dot(q-a,d)/dot(d,d),0.,1.); float l=length(q-a-d*t); return 1.-smoothstep(w*.4,w,l); }
// Four strokes and a slash, over and over, on every wall indoors.
float tallies(vec2 p,float foot){
  vec2 c=p/vec2(.115,.074); float row=floor(c.y); c.x+=hash11(row)*.7; vec2 id=vec2(floor(c.x),row); vec2 q=fract(c)-.5;
  float h=hash12(id); q+=(hash22(id)-.5)*vec2(.10,.10); q.x+=q.y*(h-.5)*.25;
  float m=0.,w=.042; for(int i=0;i<4;i++){ float x=-.27+float(i)*.18+(hash12(id+float(i)*7.)-.5)*.05; m=max(m,stroke(q,vec2(x,-.33+hash12(id+float(i))*.1),vec2(x+.02,.33-hash12(id-float(i))*.1),w)); }
  m=max(m,stroke(q,vec2(-.40,-.20),vec2(.40,.20),w));
  return mix(m*(.55+.45*h),.24,smoothstep(.006,.028,foot));
}
// Sawn timber: x runs down the grain. Returns tone, and leaves the height in b.
float timber(vec3 g,float foot,out float b){
  float w=vnoise(vec2(g.x*1.1+g.z*7.,g.y*5.))*2.; float rings=g.y*34.+w*2.6+vnoise(vec2(g.x*.5,g.y*2.+g.z))*5.;
  vec2 kq=vec2(g.x*.9+g.z*3.3,g.y*4.5+g.z); vec2 ki=floor(kq),kf=fract(kq)-.5-(hash22(ki)-.5)*.5; float kn=step(.80,hash12(ki+3.)); float kd=length(kf*vec2(1.1,.23)*9.); rings+=kn*3.2*exp(-kd*.9);
  float late=pow(.5+.5*sin(rings*6.2832*.5),2.5); float fine=smoothstep(.0008,.00025,foot);
  float fib=vnoise(vec2(g.x*14.,g.y*620.)), pore=vnoise(vec2(g.x*42.,g.y*980.)); float far=vnoise(vec2(g.x*2.4,g.y*70.));
  float t=.74+.30*far-.26*late*smoothstep(.02,.004,foot); t*=mix(1.,.80+.40*fib,smoothstep(.004,.0010,foot)); t-=fine*.16*smoothstep(.62,.85,pore);
  t*=mix(1.,.42,kn*smoothstep(1.15,.55,kd)); b=(late*.5+fib*.35*fine)*smoothstep(.006,.001,foot); return t;
}
void main(){
  writeDepth(vW);
  vec3 toP=vPos-uCam; float dist=length(toP); vec3 V=toP/dist; vec3 n=normalize(vN); if(!gl_FrontFacing&&(vK==0.||vK==10.)) n=-n;
  float foot=dist*uPix/max(.25,abs(dot(V,n))); vec3 alb=vC, emis=vec3(0.); float rough=1., spec=.0, metal=0., h=0.; bool snowy=false;
  if(vK==0.){ alb*=.92+.16*vnoise(vPos.xy*90.+vPos.z*70.); rough=.6; spec=.03; }
  else if(vK==1.||vK==2.){
    alb*=timber(vG,foot,h); rough=.42; spec=.045;
    if(vK==2.){ vec2 u=abs(vN.x)>.6?vPos.zy:vPos.xy; float t=tallies(u+vec2(3.7,.02),foot); alb=mix(alb,vec3(.88,.74,.55),t*.80); spec=.02; rough=.6; h-=t; }
  }
  else if(vK==3.){ float a=vnoise(vG.xy*38.+vG.z*21.),b=vnoise(vG.yz*110.+vG.x*60.); alb*=.62+.42*a+.34*b; h=b*.7+a*.5; alb=mix(alb,vec3(.13,.15,.10),smoothstep(.60,.85,vnoise(vG.xz*9.))*.35); }
  else if(vK==4.){ emis=vC*vC*(.55+.45*vnoise(vec2(uTime*.6,vPos.z*9.)))*.75; emis.g+=emis.r*.10; alb=vec3(.02); }
  else if(vK==5.){ alb*=.7+.6*vnoise(vPos.zy*60.+vPos.x*50.); rough=.42; spec=.06; h=vnoise(vPos.zy*240.+vPos.x*200.)*.4; }
  else if(vK==6.){ metal=1.; float sm=vnoise(vPos.zy*31.+vPos.x*23.); rough=.10+.26*smoothstep(.35,.85,sm); alb*=mix(1.,.62,smoothstep(.45,.95,vnoise(vPos.xy*47.+vPos.z*39.))*.7); }
  else if(vK==7.){ alb=vec3(.80,.86,.95); snowy=true; h=(vnoise(vPos.xz*7.+vPos.y*5.)*2.+vnoise(vPos.xz*45.)*smoothstep(.02,.004,foot))*.35; }
  else if(vK==8.){ // logs, bark long gone, checked by the cold
    float a=vnoise(vec2(vG.x*2.2+vG.z*5.,vG.y*26.)),b=vnoise(vec2(vG.x*9.,vG.y*170.+vG.z)); float ck=vnoise(vec2(vG.x*1.3+vG.z*9.,vG.y*21.+vnoise(vec2(vG.x*3.,vG.z))*1.5)); float crack=smoothstep(.055,.0,abs(ck-.5))*smoothstep(.45,.65,vnoise(vec2(vG.x*.9,vG.y*9.+vG.z*3.)));
    alb*=(.55+.5*a+.35*(b-.3)*smoothstep(.008,.002,foot))*mix(1.,.25,crack*smoothstep(.02,.006,foot)); alb=mix(alb,vec3(dot(alb,vec3(.33)))*vec3(.95,1.,1.08),.35); h=a*.5+b*.35-crack*1.4;
    float rime=smoothstep(.55,.95,vnoise(vPos.xz*vec2(3.)+vPos.y*4.)+.35*smoothstep(-.7,-1.2,vPos.y)); alb=mix(alb,vec3(.6,.67,.78),rime*.13); }
  else if(vK==9.){ float r=length(vG.xy)+.006*vnoise(vG.xy*40.+vG.z); float ring=.5+.5*sin(r*620.+vnoise(vec2(r*30.,vG.z))*4.); float a=atan(vG.y,vG.x); float ray=smoothstep(.09,.0,abs(fract(a*1.1+vG.z)-.5))*smoothstep(.004,.03,r); alb*=(.62+.42*mix(.5,ring,smoothstep(.004,.001,foot)))*(1.-.6*ray)*mix(.8,1.,smoothstep(.0,.04,r)); h=-ray; }
  else if(vK==10.){ vec2 q=vG.xy*vec2(330.,330.); float we=sin(q.x)*sin(q.y); alb*=.86+.22*vnoise(vG.xy*22.+vG.z)+.18*we*smoothstep(.003,.0008,foot); h=we*.5*smoothstep(.003,.0008,foot); spec=.0; float fz=pow(1.-abs(dot(n,V)),3.); alb*=1.+fz*1.2; }
  else if(vK==11.){ rough=.08; spec=.05; alb=vec3(.30,.40,.52); }
  else if(vK==12.){ rough=.09; spec=.055; alb*=.75; }
  if(h!=0.){ vec3 dx=dFdx(vPos),dy=dFdy(vPos); float k=snowy?.05:.0011; vec3 r1=cross(dy,n),r2=cross(n,dx); float det=dot(dx,r1); vec3 g=sign(det)*(dFdx(h)*r1+dFdy(h)*r2)*k; vec3 m=abs(det)*n-g; n=normalize(mix(n,normalize(m),step(1e-14,dot(m,m))*.8)); }

  vec3 sky=texture2D(uSkyMap,vUv).rgb; float ao=sky.r*sky.r*1.5; float d2=dot(vPos,vPos); vec3 col; vec3 R=reflect(V,n); vec3 l=-vPos/sqrt(d2); float nv=max(dot(n,-V),.02);
  vec3 flameCol=vec3(1.,.62,.33)*uFlame*2.6/(d2*mix(1.,.42,smoothstep(1.,9.,d2))+.55);
  #ifdef INDOORS
    vec3 lm=texture2D(uLampMap,vUv).rgb; lm*=lm*4.; float nl=max(dot(normalize(vN),l),0.); float vis=clamp(lm.g/max(nl,.12),0.,1.);
    lm*=mix(1.,clamp((dot(n,l)+.12)/(nl+.12),.3,1.7),vis);
    if(vPos.x<.27&&vN.y>.8&&vPos.y>-.31&&vPos.y<-.285) lm*=1.-.8*exp(-pow(length(vPos.xz-uCan)/.066,4.))*uCanDown;
    if(vPos.x<.27&&vN.y>.8&&vPos.y>-.31&&vPos.y<-.285) lm=mix(lm,vec3(.62,.42,.26),.55*exp(-pow(length(vPos.xz)/.13,4.)));   // light through the oil
    vec3 E=lm*flameCol; if(vK==12.) E*=2.2; col=alb*E*(1.-metal)+alb*vec3(.045,.080,.145)*ao*(1.-metal);
    vec3 hv=normalize(l-V); float sp=ggx(max(dot(n,hv),0.),max(rough*rough,.012))*max(dot(n,l),0.)*vis*.25/max(nv,.25);
    vec3 F0=mix(vec3(spec),vC*1.25,metal); vec3 F=F0+(1.-F0)*pow(1.-nv,5.)*(1.-rough)*step(.001,spec+metal);
    float amb=clamp(max(lm.g,ao)*2.+.25,0.,1.);
    col+=flameCol*min(sp,40.)*F+roomAt(vPos,R,rough*6.)*F*mix(amb,1.,metal*.6);
    if(vPos.x<-.235||metal>0.){ float sh=metal>0.?1.:shadow(vPos,n); col+=(nightLight(alb,n,vPos,sh)-nightLight(alb,n,vPos,0.))*(1.-metal*.7)*step(vPos.x,-.2); }
  #else
    if(vK==7.){ float g=smoothstep(-1.20,-1.34,vPos.y); n=normalize(mix(n,vec3(0.,1.,0.),g)); ao=mix(ao,.9,g); }   // where the drift meets the field
    float sh=dist<250.?shadow(vPos,n):1.; vec3 a0=nightLight(alb,n,vPos,0.); col=a0*min(ao*1.15,1.1)+(nightLight(alb,n,vPos,sh)-a0)+alb*lampLight(vPos,n)*mix(.5,1.,ao);
    if(spec>0.||metal>0.){ vec3 F=vec3(spec)+pow(1.-nv,5.)*(1.-rough); F=mix(F,vC,metal); vec3 hv=normalize(ARCH_DIR-V); col+=airGlow(normalize(vec3(R.x,abs(R.y),R.z)))*F*ao+ARCH_COL*F*min(ggx(max(dot(n,hv),0.),max(rough*rough,.02)),20.)*sh*.3; }
    if(vK==11.){ float th=pow(1.-nv,1.5); col=mix(airGlow(normalize(V+n*.4))*.8+vec3(.02,.035,.06),col,.35+.5*th); }
    if(vK==7.){ vec2 q=vPos.xz*190.; float gl=step(.985,hash12(floor(q)))*smoothstep(.006,.002,foot); col+=gl*ARCH_COL*sh*pow(max(dot(normalize(hash22(floor(q)).xyx-.5+n),normalize(ARCH_DIR-V)),0.),30.)*2.; }
  #endif
  float tau=airDepth(uCam.y+1.35,vPos.y+1.35,dist,abs(V.y),1.); vec3 haze=airGlow(normalize(vec3(V.x,max(V.y,0.),V.z)));
  col=mix(haze,col,exp(-tau))+emis; { float m=max(col.r,max(col.g,col.b)); if(m>1.6) col*=(1.6+(m-1.6)/(1.+(m-1.6)*.6))/m; } /* a glint brighter than white only makes its edges crawl */ gl_FragColor=vec4(max(col,0.),1.);
}`;

export function buildCabin() {
  const g = new THREE.Group(); const dark = new THREE.WebGLCubeRenderTarget(1).texture; env.value ??= dark;
  for (const [name, e] of Object.entries(D.meta)) {
    const geo = new THREE.BufferGeometry(), n = e.verts, at = (T, k, c) => new T(D.bin, e[k], c);
    const pos = at(Uint16Array, 'pos', n * 4), kind = new Uint8Array(n); for (let i = 0; i < n; i++) kind[i] = pos[i * 4 + 3];
    geo.setAttribute('position', new THREE.BufferAttribute(pos, 4, true)); geo.setAttribute('aKind', new THREE.BufferAttribute(kind, 1));
    geo.setAttribute('aNor', new THREE.BufferAttribute(at(Int8Array, 'nor', n * 4), 4, true)); geo.setAttribute('aCol', new THREE.BufferAttribute(at(Uint8Array, 'col', n * 4), 4, true));
    geo.setAttribute('aUv', new THREE.BufferAttribute(at(Uint16Array, 'uv', n * 2), 2, true)); geo.setAttribute('aGrain', new THREE.BufferAttribute(at(Uint16Array, 'grain', n * 4), 4, true));
    geo.setIndex(new THREE.BufferAttribute(at(Uint32Array, 'idx', e.tris * 3), 1));
    const mat = new THREE.ShaderMaterial({ vertexShader: VERT, fragmentShader: FRAG, side: THREE.DoubleSide, defines: name === 'out' ? {} : { INDOORS: 1 },
      uniforms: { ...share(...AIR_UNIFORMS), uEnv: env, uCan: canSpot.at, uCanDown: canSpot.down, uSkyMap: { value: D.tex[`${name}-sky`] }, uLampMap: { value: D.tex[`${name}-lamp`] || null } } });
    const m = new THREE.Mesh(geo, mat); m.name = name; m.position.fromArray(e.lo); m.scale.set(e.hi[0] - e.lo[0], e.hi[1] - e.lo[1], e.hi[2] - e.lo[2]); m.frustumCulled = false; g.add(m);
  }
  D.bin = null; return g;
}

/** What the lamp sees, once, for things to reflect. */
export function lookAround(renderer, scene, hide, G) {
  const rt = new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
  const cam = new THREE.CubeCamera(0.09, 3e4, rt), was = hide.map(o => o.visible), pix = G.uPix.value, c = G.uCam.value.clone(), f = G.uFlame.value;
  hide.forEach(o => { o.visible = false; }); G.uCam.value.set(0, 0, 0); G.uPix.value = 2 / 256; G.uFlame.value = .8; renderer.autoClear = true; cam.update(renderer, scene); renderer.autoClear = false;
  hide.forEach((o, i) => { o.visible = was[i]; }); G.uCam.value.copy(c); G.uPix.value = pix; G.uFlame.value = f; env.value = rt.texture;
}
