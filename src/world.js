// The one coordinate system. Metres, 64-bit, and the origin is a lamp flame.
import * as THREE from 'three';

export const LY = 9.4607e15;
export const C = 299792458;

/** Ring radius for one gravity at one turn per day: g / w^2. */
export const RING_R = 1.8558e9;
export const RING_W = 1.8e8;
export const AU = 1.496e11;

const v = (x, y, z) => new THREE.Vector3(x, y, z);

/** Just after sunset at the house: the sun is a little below the floor of the world. */
export const SUN_DIR = v(-0.925, -0.145, 0.351).normalize();
export const SUN_POS = SUN_DIR.clone().multiplyScalar(AU);
export const RING_CENTER = v(0, RING_R, 0);

/** The hole: fed to fifteen million suns. */
export const HOLE_RS = 4.43e10;
export const HOLE_DIST = 3.5e13;
export const HOLE_DIR = v(0.80, 0.40, -0.45).normalize();
export const HOLE_POS = HOLE_DIR.clone().multiplyScalar(HOLE_DIST);
export const HOLE_AXIS = v(-0.35, 0.86, 0.37).normalize();

/** The galaxy's pole, tipped against the ring. */
export const GAL_AXIS = v(0.22, 0.90, 0.38).normalize();

/** Uniforms every shader may share. */
export const G = {
  uTime: { value: 0 },
  uS: { value: 1.4 },
  uFlame: { value: 0.75 },
  uPix: { value: 0.001 },
  uAspect: { value: 1.6 },
  uCam: { value: v(0, 0, 0) },
  uSun: { value: SUN_DIR },
  uLogF: { value: 1 },
  uThought: { value: 0 },
  uShadowMap: { value: null },
  uShadowMat: { value: new THREE.Matrix4() },
  uAir: { value: 1 },
  uFade: { value: 1 },
};
export const share = (...names) => Object.fromEntries(names.map(n => [n, G[n]]));

export const smooth = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t); };
export const lerp = (a, b, t) => a + (b - a) * t;
/** 1 inside [a,b], easing out over `e` at either side. */
export const windowed = (s, a, b, e = 0.4) => smooth(a - e, a, s) * (1 - smooth(b, b + e, s));

/** A basis with `axis` as Y. */
export function basisFromAxis(axis) {
  const y = axis.clone().normalize();
  const x = v(1, 0, 0); x.addScaledVector(y, -x.dot(y)).normalize();
  const z = x.clone().cross(y);
  return new THREE.Matrix4().makeBasis(x, y, z);
}
