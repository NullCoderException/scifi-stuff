// Shared GLSL for everything that lives inside the ring's atmosphere:
// ring coordinates, sky, fog, the light of the arch, and the lamp in the window.
import { GLSL_NOISE } from './noise.js';
import { RING_R, RING_W } from './world.js';

export const AIR = /* glsl */`
precision highp float;
${GLSL_NOISE}
const float R=${RING_R.toExponential(6)};
const float HW=${(RING_W / 2).toExponential(6)};
const float H=8500.;
uniform float uTime,uS,uFlame,uPix,uLogF,uAir,uThought;
uniform vec3 uCam,uSun;
uniform sampler2D uShadowMap; uniform mat4 uShadowMat;

// The daylit far side of the ring is the brightest thing in the night.
const vec3 ARCH_DIR=vec3(.770,.560,-.305);
const vec3 ARCH_COL=vec3(.40,.60,.92);

vec3 ringUp(float x){ float a=x/R; return vec3(-sin(a),cos(a),0.); }
vec3 ringTan(float x){ float a=x/R; return vec3(cos(a),sin(a),0.); }
// GPU sin() is only good to about 1e-7 absolute, which is 200 metres out here. Near home, use the series.
float sinP(float a){ return abs(a)<.2? a*(1.-a*a/6.*(1.-a*a/20.)) : sin(a); }
vec3 ringPos(float x,float z,float h){ float a=x/R,s=sinP(a*.5); return vec3((R-h)*sinP(a), 2.*R*s*s+h*cos(a), z); }

// Twilight. d is a unit direction, up is +y at the house.
vec3 airGlow(vec3 d){
  float el=max(d.y,0.);
  float west=max(0.,dot(normalize(d.xz+1e-5),normalize(uSun.xz)));
  float east=max(0.,-dot(normalize(d.xz+1e-5),normalize(uSun.xz)));
  vec3 zen=vec3(.0045,.0105,.030);
  vec3 hor=mix(vec3(.022,.050,.105),vec3(.060,.125,.200),pow(east,2.));
  vec3 c=mix(zen,hor,exp(-el*5.5));
  c+=vec3(.55,.20,.085)*pow(west,3.)*exp(-el*9.);
  c+=vec3(.16,.08,.13)*pow(west,2.)*exp(-el*3.6);
  return c;
}
// optical depth between the camera (height hc) and a point at height hp, dist metres off
float airDepth(float hc,float hp,float dist,float elC,float elP){
  float a=exp(-max(hc,0.)/H),b=exp(-max(hp,0.)/H);
  float dh=(hp-hc)/H;
  float flatT=dist/H*(abs(dh)<1e-3?a:(a-b)/dh);
  float ends=a/max(elC,.035)+b/max(elP,.05);
  return .16*mix(min(flatT,40.),ends,smoothstep(1e5,6e5,dist));
}
// Lamp light leaving through one small window, with its glazing bars.
float windowPattern(vec2 q,float soft){
  float zin=smoothstep(-.47-soft,-.47+soft,q.x)*(1.-smoothstep(.47-soft,.47+soft,q.x));
  float yin=smoothstep(-.30-soft,-.30+soft,q.y)*(1.-smoothstep(.66-soft,.66+soft,q.y));
  float bar=min(smoothstep(.012,.028+soft,abs(abs(q.x)-.185)),smoothstep(.012,.028+soft,abs(q.y-.36)));
  return zin*yin*mix(1.,bar,.85);
}
vec3 lampLight(vec3 p,vec3 n){
  float d2=dot(p,p); vec3 l=-p/sqrt(d2);
  float nl=max(dot(n,l),0.);
  vec3 col=vec3(1.,.53,.20)*uFlame;
  if(p.x>-.24){ return p.x<5.6&&abs(p.z-.8)<2.6? vec3(1.,.62,.33)*uFlame*(nl*.70+.30)*2.6/(d2+.55) : vec3(0.); }
  vec2 q=p.zy*(-.25/p.x);
  float w=windowPattern(q,.006+.0009*sqrt(d2));
  float wide=exp(-dot(q,q)*1.2)*.10;            // bounce from inside the room
  return col*(w+wide)*(nl*.9+.1)*15./(d2+5.)*exp(-sqrt(d2)*.075);
}
#ifdef gl_FragColor   // fragment stage only
float shadow(vec3 p,vec3 n){
  vec4 s=uShadowMat*vec4(p+n*.06,1.); vec3 c=s.xyz/s.w*.5+.5;
  if(any(lessThan(c.xy,vec2(.005)))||any(greaterThan(c.xy,vec2(.995)))) return 1.;
  float r=6.2832*hash12(gl_FragCoord.xy), k=0.;
  for(int i=0;i<8;i++){ float a=r+float(i)*2.4,ra=sqrt((float(i)+.5)/8.)*.0011;
    k+=step(c.z-.0006,texture2D(uShadowMap,c.xy+ra*vec2(cos(a),sin(a))).r); }
  vec2 e=smoothstep(vec2(.5),vec2(.42),abs(c.xy-.5));
  return mix(1.,k/8.,e.x*e.y);
}
// Reversed float depth keeps its precision from the lamp to the far side of the ring, and lets the GPU skip hidden pixels.
// Browsers that can't do it get logarithmic depth, written by hand, which looks the same but shades everything.
#ifdef USE_REVERSED_DEPTH_BUFFER
#define writeDepth(w)
#else
void writeDepth(float w){ gl_FragDepth=log2(max(1e-6,1.+w))*uLogF; }
#endif
#endif
vec3 nightLight(vec3 alb,vec3 n,vec3 p,float sh){
  float back=max(dot(n,normalize(ARCH_DIR)),0.);
  vec3 amb=mix(vec3(.012,.020,.038),vec3(.040,.066,.115),n.y*.5+.5);
  amb+=vec3(.034,.016,.012)*max(0.,dot(n,normalize(vec3(uSun.x,.12,uSun.z))));
  return alb*(amb+ARCH_COL*back*.42*sh);
}
`;
export const AIR_UNIFORMS = ['uTime', 'uS', 'uFlame', 'uPix', 'uLogF', 'uAir', 'uThought', 'uCam', 'uSun', 'uShadowMap', 'uShadowMat'];
