// Lines that never get thinner than a pixel, with mail moving along them.
import * as THREE from 'three';
import { G, share } from './world.js';

export function ribbons(edges, { width = 0.02, minPx = 1.1, vert = '', frag, uniforms = {} }) {
  const n = edges.length, A = new Float32Array(n * 3), B = new Float32Array(n * 3), S = new Float32Array(n * 2);
  edges.forEach(([a, b, seed, w = 1], i) => { A.set(a, i * 3); B.set(b, i * 3); S[i * 2] = seed; S[i * 2 + 1] = w; });
  const g = new THREE.InstancedBufferGeometry();
  const seg = 10, p = [], ix = [];
  for (let i = 0; i <= seg; i++) p.push(i / seg, -1, 0, i / seg, 1, 0);
  for (let i = 0; i < seg; i++) { const k = i * 2; ix.push(k, k + 2, k + 1, k + 1, k + 2, k + 3); }
  g.setAttribute('position', new THREE.Float32BufferAttribute(p, 3)); g.setIndex(ix);
  g.setAttribute('aA', new THREE.InstancedBufferAttribute(A, 3)); g.setAttribute('aB', new THREE.InstancedBufferAttribute(B, 3));
  g.setAttribute('aS', new THREE.InstancedBufferAttribute(S, 2)); g.instanceCount = n;
  const m = new THREE.ShaderMaterial({
    uniforms: { ...share('uTime', 'uPix', 'uThought', 'uS'), uFade: { value: 1 }, ...uniforms }, transparent: true, depthWrite: false, depthTest: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending,
    vertexShader: `precision highp float; attribute vec3 aA,aB; attribute vec2 aS; varying float vT,vX,vL,vI; varying vec2 vS; varying vec3 vP; uniform float uPix,uTime,uS;
      vec3 bend(float t){ vec3 d=aB-aA; float l=length(d); vec3 k=normalize(cross(d,vec3(sin(aS.x*40.),cos(aS.x*23.),sin(aS.x*71.)))); return mix(aA,aB,t)+k*l*.13*sin(t*3.14159); }
      void main(){ vT=position.x; vX=position.y; vS=aS; vL=length(aB-aA); vec3 a=bend(position.x),b=bend(position.x+.02); vP=a;
        vec4 v=modelViewMatrix*vec4(a,1.),v2=modelViewMatrix*vec4(b,1.); float d=length(v.xyz); float w=${width.toFixed(5)}*aS.y,mn=d*uPix*${minPx.toFixed(2)}; vI=min(1.,w/mn);
        vec3 s=normalize(cross(v2.xyz-v.xyz,v.xyz)); v.xyz+=s*position.y*clamp(w,mn,mn*3.2); gl_Position=projectionMatrix*v; ${vert} }`,
    fragmentShader: `precision highp float; varying float vT,vX,vL,vI; varying vec2 vS; varying vec3 vP; uniform float uTime,uThought,uFade,uS; void main(){ float e=1.-vX*vX; ${frag} }`,
  });
  const mesh = new THREE.Mesh(g, m); mesh.frustumCulled = false; return mesh;
}
