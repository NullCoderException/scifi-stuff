// The weather at Farrow. One set of uniforms and one sky, shared by everything out of doors.
import * as THREE from 'three';
const v3 = (...a) => ({ value: new THREE.Vector3(...a) }), f = value => ({ value });
export const F = {
  uTime: f(0), uYear: f(0), uSun: v3(0, .4, -1), uSunCol: v3(1, 1, 1), uAmb: v3(.3, .4, .5), uNight: f(0), uLapse: f(0), uCam: v3(), uSea: f(0), uIce: f(-60), uForest: f(1), uSnow: f(900), uCity: f(0), uFields: f(0),
  uCloud: f(.45), uMist: f(1), uOrbit: f(0), uClip: f(-1e5), uShadowMap: f(null), uShadowMat: f(new THREE.Matrix4()), uTrail: v3(),
};
/** Where the big planet hangs. It never moves: Farrow always keeps the same face to it. */
export const PLANET = new THREE.Vector3(.455, .25, -.86).normalize();
const g3 = v => `vec3(${v.x.toFixed(4)},${v.y.toFixed(4)},${v.z.toFixed(4)})`;

const BASE = /* glsl */`
precision highp float;
uniform float uTime,uYear,uNight,uLapse,uSea,uIce,uForest,uSnow,uCity,uFields,uCloud,uMist,uOrbit,uClip; uniform vec3 uSun,uSunCol,uAmb,uCam,uTrail; uniform sampler2D uShadowMap; uniform mat4 uShadowMat;
float hash12(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
float hash13(vec3 q){ q=fract(q*.1031); q+=dot(q,q.zyx+31.32); return fract((q.x+q.y)*q.z); }
float vnoise(vec2 p){ vec2 i=floor(p),f=p-i; f=f*f*(3.-2.*f); return mix(mix(hash12(i),hash12(i+vec2(1,0)),f.x),mix(hash12(i+vec2(0,1)),hash12(i+vec2(1,1)),f.x),f.y); }
float fbm(vec2 p){ float s=0.,a=.5; for(int i=0;i<5;i++){ s+=a*vnoise(p); p=mat2(1.6,1.2,-1.2,1.6)*p+7.; a*=.5; } return s; }
`;
export const AIR = BASE + /* glsl */`
// the air with nothing in it
vec3 air(vec3 d){
  float day=smoothstep(-.16,.22,uSun.y),low=exp(-pow((uSun.y-.02)/.17,2.)); float y=max(d.y,0.);
  vec3 zen=mix(vec3(.0035,.0060,.0150),vec3(.050,.130,.330),day),hor=mix(vec3(.0100,.0150,.0290),vec3(.33,.43,.54),day); float s=dot(normalize(vec3(d.x,0.,d.z)),normalize(vec3(uSun.x,1e-4,uSun.z)))*.5+.5;
  hor=mix(hor,mix(vec3(.34,.25,.36),vec3(1.35,.56,.17),pow(s,3.)),low*.80); zen=mix(zen,vec3(.075,.095,.24),low*.55);
  vec3 c=mix(hor,zen,1.-exp(-y*mix(4.2,3.0,low))); float m=max(dot(d,uSun),0.); c+=uSunCol*(.06*pow(m,7.)+.35*pow(m,90.))*(1.-.5*uLapse); return c; }
float star(vec3 d){ vec3 q=d*210.,i=floor(q); float h=hash13(i); vec3 o=fract(q)-.5; return step(.992,h)*smoothstep(.42,.0,length(o))*(h-.992)*125.; }
vec3 planet(vec3 d,vec3 c,out float hide){
  const vec3 P=${g3(PLANET)}; const float R=.150; vec3 X=normalize(cross(vec3(.34,1.,.10),P)),Y=cross(P,X); vec2 q=vec2(dot(d,X),dot(d,Y))/R; float z=dot(d,P); hide=0.; if(z<.5) return c;
  float r=length(q),day=smoothstep(-.1,.2,uSun.y); float aa=fwidth(r)*1.2+.002; vec3 col=vec3(0.); float a=0.;
  vec3 n=X*q.x+Y*q.y-P*sqrt(max(0.,1.-r*r)); float lit=smoothstep(-.10,.75,dot(n,uTrail)); float b=q.y+.05*sin(q.x*2.+1.); float band=.5+.24*sin(b*19.+1.5*sin(b*7.))+.17*sin(b*43.+q.x*.6)+.10*(vnoise(vec2(q.x*3.+uTime*.002,b*24.))-.5);
  vec3 body=mix(vec3(.46,.30,.20),vec3(.95,.80,.60),band); body=mix(body,vec3(.72,.36,.22),smoothstep(.16,.0,length((q-vec2(.30,-.32))*vec2(1.,2.1)))*.7);
  // the ring and its shadow, tipped nearly edge on
  float e=q.y/.155,rr=length(vec2(q.x,e)); float ring=smoothstep(1.28,1.34,rr)*(1.-smoothstep(2.16,2.20,rr))*(.35+.65*vnoise(vec2(rr*38.,3.)))*(1.-.85*smoothstep(.022,.0,abs(rr-1.84)-.014)); float front=step(q.y,0.);
  body*=1.-.55*smoothstep(.10,.0,abs(q.y-.16+.10*q.x*q.x)-.03)*step(r,1.); float disc=1.-smoothstep(1.-aa,1.,r);
  col=body*lit*disc; a=disc; float rs=ring*mix(1.-disc,1.,front); vec3 rc=vec3(.90,.80,.66)*(.25+.75*smoothstep(-.4,.6,dot(-P,uTrail)+.6)); rc*=1.-.8*(1.-front)*smoothstep(1.,.9,abs(q.x))*0.; col=mix(col,rc,rs*.8); a=max(a,rs*.8);
  hide=a; float haze=exp(-max(d.y,0.)*5.); float k=mix(.95,.55,day)*(1.-haze*.75); return c*(1.-a*.85*(1.-day*.75)*(1.-haze))+col*k*mix(.62,.42,day); }
vec3 sky(vec3 d,float full){
  vec3 c=air(d); if(d.y<-.02) return c; float hide=0.; 
  if(full>.5){
    if(uNight>.02&&uLapse<.98) c+=vec3(.8,.9,1.)*star(d)*uNight*.8*smoothstep(0.,.2,d.y)*(1.-uLapse);
    if(uOrbit>.001){ vec3 n=normalize(vec3(-.36,.80,.48)); float w=dot(d,n)-.30; float th=atan(dot(d,vec3(.8,.6,0.)),dot(d,vec3(0.,0.,-1.))); float g=exp(-pow(w/.0045,2.)),cell=hash12(vec2(floor(th*900.),floor(w*900.))); c+=(vec3(1.,.86,.62)*step(.80,cell)*2.2+vec3(.12,.14,.18))*g*uOrbit*(.30+uNight); c+=vec3(.6,.75,1.)*exp(-pow(w/.03,2.))*.035*uOrbit; }
    c=planet(d,c,hide);
  }
  // cloud, on a flat sheet a couple of kilometres up
  vec2 p=d.xz/(max(d.y,.0)+.075); float t=uTime*.004; vec2 w=vec2(t,t*.35); vec2 q=mix(p,vec2(dot(p,vec2(.94,.34))*.16,dot(p,vec2(-.34,.94))*1.25),uLapse*.75); float n=fbm(q*.62+w)+.35*fbm(q*2.1-w*1.6)-.17; float m=smoothstep(1.-uCloud-.12,1.-uCloud+.34,n)*smoothstep(.0,.10,d.y);
  float th=smoothstep(1.-uCloud,1.-uCloud+.6,n+.0*w.x); float sd=max(dot(d,uSun),0.); vec3 lit=uSunCol*(.42+.9*pow(sd,10.))+uAmb*.9; vec3 cc=mix(lit,uAmb*.55+air(vec3(d.x,.05,d.z))*.25,th*.75); c=mix(c,cc,m*.80*(1.-.25*hide));
  if(full>.5){ float sd2=dot(d,uSun); c+=uSunCol*(smoothstep(.99985,.99993,sd2)*40.+pow(max(sd2,0.),1800.)*3.)*(1.-m)*(1.-hide)*(1.-uLapse);
    float arc=dot(d,normalize(cross(uTrail,uSun)+1e-5)); } 
  return c; }
vec3 haze(vec3 col,vec3 p){ vec3 v=p-uCam; float l=length(v); vec3 d=v/l; float h=max(p.y,0.)*.5+uCam.y*.5; float t=l*(3.0e-5+1.5e-4*uMist*exp(-h/210.)); return mix(air(normalize(vec3(d.x,max(d.y,.015),d.z))),col,exp(-t)); }
float sunShadow(vec3 p,float bias){ vec3 q=(uShadowMat*vec4(p,1.)).xyz; if(any(lessThan(q,vec3(.002)))||any(greaterThan(q,vec3(.998)))) return 1.; float s=0.; vec2 px=1./vec2(textureSize(uShadowMap,0)); for(int i=0;i<4;i++){ vec2 o=(vec2(float(i%2),float(i/2))-.5)*1.4; vec2 u=q.xy/px+o-.5,b=floor(u),f=u-b; b=(b+.5)*px; float a=step(q.z-bias,texture2D(uShadowMap,b).r),c=step(q.z-bias,texture2D(uShadowMap,b+vec2(px.x,0.)).r),d=step(q.z-bias,texture2D(uShadowMap,b+vec2(0.,px.y)).r),e=step(q.z-bias,texture2D(uShadowMap,b+px).r); s+=mix(mix(a,c,f.x),mix(d,e,f.x),f.y); } return s*.25; }
`;
export const mat = (vertexShader, fragmentShader, extra = {}, opt = {}) => new THREE.ShaderMaterial({ vertexShader: BASE + vertexShader, fragmentShader: AIR + fragmentShader, uniforms: { ...F, ...extra }, ...opt });
export function skyDome() {
  const m = new THREE.Mesh(new THREE.PlaneGeometry(2, 2), mat(`varying vec3 vD; uniform mat4 uInv; void main(){ vec4 a=uInv*vec4(position.xy,1.,1.); vD=a.xyz/a.w-cameraPosition; gl_Position=vec4(position.xy,1.,1.); }`, `varying vec3 vD; void main(){ gl_FragColor=vec4(sky(normalize(vD),1.),1.); }`, { uInv: { value: new THREE.Matrix4() } }, { depthTest: false, depthWrite: false }));
  m.frustumCulled = false; m.renderOrder = -10; m.onBeforeRender = (r, s, cam) => { m.material.uniforms.uInv.value.multiplyMatrices(cam.matrixWorld, cam.projectionMatrixInverse); m.material.uniformsNeedUpdate = true; }; return m;
}
