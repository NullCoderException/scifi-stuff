// The way out. Keyed on s = log10(metres from the lamp).
import * as THREE from 'three';
import { SUN_DIR, HOLE_DIR, GAL_AXIS, smooth } from './world.js';

const V = (x, y, z) => new THREE.Vector3(x, y, z);
const hx = V(0, 1, 0).cross(HOLE_DIR).normalize(), hy = HOLE_DIR.clone().cross(hx).normalize();
const galSide = V(0.55, 0, 0.83).addScaledVector(GAL_AXIS, -V(0.55, 0, 0.83).dot(GAL_AXIS)).normalize();
const gal = el => galSide.clone().multiplyScalar(Math.cos(el)).addScaledVector(GAL_AXIS, Math.sin(el));

// [s, direction from lamp to camera, look-at point as a multiple of distance, field of view]
const KEYS = [
  [-0.10, V(-0.985, 0.105, -0.16), V(0.0, 0.00, 0.035), 40],
  [0.25, V(-0.975, 0.10, -0.20), V(0.0, 0.02, 0.10), 42],
  [0.85, V(-0.96, 0.11, 0.05), V(0.2, 0.12, -0.02), 46],
  [1.36, V(-0.965, 0.060, 0.255), V(0.45, 0.225, -0.075), 52],
  [2.10, V(-0.93, 0.20, 0.30), V(0.45, 0.16, -0.10), 52],
  [2.90, V(-0.90, 0.36, 0.24), V(0.55, 0.12, -0.04), 52],
  [3.55, V(-0.90, 0.40, 0.18), V(0.70, 0.16, -0.02), 52],
  [4.60, V(-0.80, 0.56, 0.22), V(0.55, 0.13, 0.0), 50],
  [5.60, V(-0.66, 0.72, 0.22), V(0.50, 0.10, 0.0), 48],
  [6.60, V(-0.52, 0.80, 0.30), V(0.45, 0.05, -0.05), 46],
  [7.35, V(-0.50, 0.74, 0.45), V(0.42, 0.02, -0.12), 46],
  [8.30, V(-0.50, 0.55, 0.67), V(0.28, 0.12, -0.10), 46],
  [9.00, V(-0.74, 0.46, 0.50), V(0.20, 0.30, -0.08), 50],
  [9.554, V(-0.838, 0.352, 0.419), V(0.07, 0.44, -0.10), 54],
  [10.40, V(-0.40, 0.42, 0.82), V(0.0, 0.08, 0.0), 46],
  [11.72, V(0.34, 0.44, 0.83), SUN_DIR.clone().multiplyScalar(0.285), 42],
  [12.60, V(0.70, 0.46, 0.50), V(0, 0, 0), 44],
  [13.20, HOLE_DIR.clone().addScaledVector(hx, -0.08).addScaledVector(hy, 0.13), V(0, 0, 0), 46],
  [13.566, HOLE_DIR.clone().addScaledVector(hx, -0.012).addScaledVector(hy, 0.018), hx.clone().multiplyScalar(-0.004).addScaledVector(hy, -0.011).addScaledVector(HOLE_DIR, 0.94), 52],
  [14.30, HOLE_DIR.clone().addScaledVector(hx, -0.05).addScaledVector(hy, 0.05), V(0, 0, 0), 46],
  [15.60, V(0.82, 0.30, 0.10), V(0, 0, 0), 46],
  [17.55, V(0.62, 0.30, 0.72), V(0.0, 0, 0), 48],
  [18.60, gal(0.30), V(0, 0, 0), 48],
  [19.80, gal(0.42), V(0, 0, 0), 46],
  [21.02, gal(0.62), V(0, 0, 0), 44],
  [22.00, gal(0.78), V(0, 0, 0), 44],
];
const KEY_UP = [[-0.1, V(0, 1, 0)], [8.2, V(0, 1, 0)], [9.554, V(0.12, 0.42, 0.90)], [10.5, V(0.2, 0.9, 0.30)], [11.7, V(0.28, 0.90, -0.33)], [13.2, V(-0.05, 0.98, 0.15)], [15, V(0, 1, 0)], [17.5, V(0.1, 1, 0.1)], [18.6, GAL_AXIS], [22, GAL_AXIS]];
KEYS.forEach(k => k[1].normalize());
export const S_MIN = 0.0, S_MAX = 21.6;

function hermite(keys, s, get, out) {
  let i = 0; while (i < keys.length - 2 && s > keys[i + 1][0]) i++;
  const k0 = keys[Math.max(0, i - 1)], k1 = keys[i], k2 = keys[i + 1], k3 = keys[Math.min(keys.length - 1, i + 2)];
  const h = k2[0] - k1[0], t = Math.min(1, Math.max(0, (s - k1[0]) / h)), t2 = t * t, t3 = t2 * t;
  const a = 2 * t3 - 3 * t2 + 1, b = t3 - 2 * t2 + t, c = -2 * t3 + 3 * t2, d = t3 - t2;
  const p0 = get(k0), p1 = get(k1), p2 = get(k2), p3 = get(k3), n = out.length;
  for (let q = 0; q < n; q++) {
    const s1 = (p1[q] - p0[q]) / Math.max(1e-6, k1[0] - k0[0]), s2 = (p2[q] - p1[q]) / h, s3 = (p3[q] - p2[q]) / Math.max(1e-6, k3[0] - k2[0]);
    const lim = (x, y) => (x * y <= 0 ? 0 : (2 * x * y) / (x + y));           // never overshoot
    const m1 = k0 === k1 ? s2 : lim(s1, s2), m2 = k2 === k3 ? s2 : lim(s2, s3);
    out[q] = a * p1[q] + b * h * m1 + c * p2[q] + d * h * m2;
  }
  return out;
}
const A = v => (v._a ??= v.toArray());
const o3 = [0, 0, 0], o1 = [0], m = new THREE.Matrix4(), eye = V(0, 0, 0), look = V(0, 0, 0), up = V(0, 1, 0);

/** Fills `pos` (metres), `quat`, returns fov. Portrait screens get a wider lens. */
export function viewAt(s, pos, quat, aspect = 1.6, yaw = 0, pitch = 0) {
  const d = 10 ** s;
  hermite(KEYS, s, k => A(k[1]), o3); eye.fromArray(o3).normalize();
  hermite(KEYS, s, k => A(k[2]), o3); look.fromArray(o3);
  hermite(KEY_UP, s, k => A(k[1]), o3); up.fromArray(o3).normalize();
  if (yaw || pitch) {
    const right = up.clone().cross(eye).normalize(), q = new THREE.Quaternion().setFromAxisAngle(up, yaw).multiply(new THREE.Quaternion().setFromAxisAngle(right, -pitch));
    eye.applyQuaternion(q); look.applyQuaternion(q);
    const floor = s < 5 ? 0.02 + 0.03 * smooth(1, 2.5, s) : -9; if (eye.y < floor) { eye.y = floor; eye.normalize(); }
  }
  m.lookAt(eye, look, up); quat.setFromRotationMatrix(m);
  pos.copy(eye).multiplyScalar(d);
  hermite(KEYS, s, k => [k[3]], o1); let fov = o1[0];
  if (aspect < 1.25) { const h = 2 * Math.atan(Math.tan(fov * Math.PI / 360) * 1.25); fov = Math.min(84, 2 * Math.atan(Math.tan(h / 2) / Math.max(aspect, 0.42)) * 180 / Math.PI); }
  return fov;
}

/** A world position that will sit at screen point (nx, ny) at `s`, `k` times the zoom distance away. */
export function place(s, nx, ny, k, aspect = 1.6) {
  const p = V(0, 0, 0), q = new THREE.Quaternion(), f = viewAt(s, p, q, aspect), t = Math.tan(f * Math.PI / 360);
  return V(nx * t * aspect, ny * t, -1).applyQuaternion(q).multiplyScalar(k * 10 ** s).add(p);
}
