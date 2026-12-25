// Bloom, exposure, film.
import * as THREE from 'three';
const VS = `varying vec2 vU; void main(){ vU=position.xy*.5+.5; gl_Position=vec4(position.xy,0.,1.); }`;
export class Post {
  constructor(renderer, samples) {
    this.r = renderer; this.quad = new THREE.Mesh(new THREE.PlaneGeometry(2, 2)); this.quad.frustumCulled = false; this.sc = new THREE.Scene(); this.sc.add(this.quad); this.cam = new THREE.OrthographicCamera(-1, 1, 1, -1, 0, 1);
    const o = { type: THREE.HalfFloatType, depthBuffer: false };
    this.main = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, samples, resolveDepthBuffer: false, depthTexture: renderer.capabilities.reversedDepthBuffer ? new THREE.DepthTexture(4, 4, THREE.FloatType) : null }); this.mips = [...Array(7)].map(() => new THREE.WebGLRenderTarget(4, 4, o)); this.ups = [...Array(6)].map(() => new THREE.WebGLRenderTarget(4, 4, o));
    const mk = (fs, u) => new THREE.ShaderMaterial({ vertexShader: VS, fragmentShader: `precision highp float; varying vec2 vU; ${fs}`, uniforms: u, depthTest: false, depthWrite: false });
    this.down = mk(`uniform sampler2D t; uniform vec2 px; uniform float first; vec3 s(vec2 o){ vec3 c=texture2D(t,vU+o*px).rgb; c=min(c,vec3(60.)); return first>.5?c/(1.+max(c.r,max(c.g,c.b))*.06):c; }
      void main(){ vec3 c=s(vec2(0.))*.125+(s(vec2(-1,-1))+s(vec2(1,-1))+s(vec2(-1,1))+s(vec2(1,1)))*.125+(s(vec2(-2,0))+s(vec2(2,0))+s(vec2(0,2))+s(vec2(0,-2)))*.0625+(s(vec2(-2,-2))+s(vec2(2,-2))+s(vec2(-2,2))+s(vec2(2,2)))*.03125; if(!(c.r+c.g+c.b<1e6)) c=vec3(0.); gl_FragColor=vec4(c,1.); }`, { t: { value: null }, px: { value: new THREE.Vector2() }, first: { value: 0 } });
    this.up = mk(`uniform sampler2D t,b; uniform vec2 px; uniform float k; void main(){ vec3 c=vec3(0.); for(int i=-1;i<2;i++) for(int j=-1;j<2;j++){ float w=(2.-abs(float(i)))*(2.-abs(float(j)))/16.; c+=w*texture2D(t,vU+vec2(i,j)*px).rgb; } gl_FragColor=vec4(texture2D(b,vU).rgb+c*k,1.); }`, { t: { value: null }, b: { value: null }, px: { value: new THREE.Vector2() }, k: { value: 0.9 } });
    this.final = mk(`uniform sampler2D t,b; uniform float ex,bl,time,rush,black; uniform vec2 res;
      vec3 aces(vec3 x){ const mat3 A=mat3(.59719,.07600,.02840,.35458,.90834,.13383,.04823,.01566,.83777),B=mat3(1.60475,-.10208,-.00327,-.53108,1.10813,-.07276,-.07367,-.00605,1.07602); x=A*x; x=(x*(x+.0245786)-.000090537)/(x*(.983729*x+.4329510)+.238081); return clamp(B*x,0.,1.); }
      float h(vec2 p){ vec3 q=fract(vec3(p.xyx)*.1031); q+=dot(q,q.yzx+33.33); return fract((q.x+q.y)*q.z); }
      void main(){ vec2 c=vU-.5; vec3 s;
        if(rush>.002){ s=vec3(0.); float j=h(gl_FragCoord.xy+time); for(int i=0;i<12;i++){ float k=(float(i)+j)/12.; float z=1.-rush*k*.22; s+=vec3(texture2D(t,.5+c*z*(1.+rush*.010)).r,texture2D(t,.5+c*z).g,texture2D(t,.5+c*z*(1.-rush*.010)).b); } s/=12.; }
        else { float ab=dot(c,c)*.0022; s=vec3(texture2D(t,vU+c*ab).r,texture2D(t,vU).g,texture2D(t,vU-c*ab).b); }
        s=min(s,vec3(80.)); vec3 g=texture2D(b,vU).rgb; vec3 x=(s+g*bl)*ex; float v=1.-dot(c*vec2(min(1.,res.x/res.y*.62),1.),c)*.75; x*=v; x=aces(x*1.15); x=pow(x,vec3(1./2.2)); x=mix(x,x*x*(3.-2.*x),.16);
        x+=(h(gl_FragCoord.xy+fract(time)*vec2(311.,173.))-.5)*.022; gl_FragColor=vec4(x*black,1.); }`, { t: { value: null }, b: { value: null }, ex: { value: 1 }, bl: { value: .08 }, time: { value: 0 }, rush: { value: 0 }, black: { value: 1 }, res: { value: new THREE.Vector2() } });
  }
  size(w, h) { this.w = w; this.h = h; this.main.setSize(w, h); let a = w, b = h; this.mips.forEach((m, i) => { a = Math.max(2, a >> 1); b = Math.max(2, b >> 1); m.setSize(a, b); if (i < 6) this.ups[i].setSize(a, b); }); }
  pass(m, to) { this.quad.material = m; this.r.setRenderTarget(to); this.r.render(this.sc, this.cam); }
  render(p) {
    let src = this.main; const D = this.down.uniforms, U = this.up.uniforms, F = this.final.uniforms;
    this.mips.forEach((m, i) => { D.t.value = src.texture; D.px.value.set(1 / src.width, 1 / src.height); D.first.value = i ? 0 : 1; this.pass(this.down, m); src = m; });
    let low = this.mips[6]; for (let i = 5; i >= 0; i--) { U.t.value = low.texture; U.b.value = this.mips[i].texture; U.px.value.set(1 / low.width, 1 / low.height); this.pass(this.up, this.ups[i]); low = this.ups[i]; }
    F.t.value = this.main.texture; F.b.value = low.texture; F.ex.value = p.exposure; F.bl.value = p.bloom; F.time.value = p.time % 100; F.rush.value = p.rush; F.black.value = p.black; F.res.value.set(this.w, this.h); this.pass(this.final, null);
  }
}
