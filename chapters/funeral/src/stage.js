// What is particular to each room on screen: floor, shafts, exposure, and what its switch does.
import * as THREE from 'three';
import { V3, lerp, smooth } from './gl.js';
const web = p => V3(p[0], p[2], -p[1]);
export const STAGES = {
  hall: { floor: 0, bump: .10, blur: 7, exp: [1.0, .35, -1, 1.6], views: [{ pos: [0, 6, 1.65], aim: [0, 60, 9], fov: 50 }],
    init(r, p) { const m = r.info.meta, u = p.mShaft.uniforms; u.uMode.value = 1; u.uSun.value.copy(web(m.sun)); u.uWin.value.copy(web(m.window.c)); u.uWinP.value.set(m.window.r, 0, 0, 0); u.uCol.value.set(1, .82, .62).multiplyScalar(.012); r.waveDir(0, V3(0, 0, 1), 10); },
    set(r, p, d) { r.front[0].x = lerp(-150, 14, smooth(0, .75, d)); r.k2[0] = 0; const s = smooth(.72, 1, d); p.mShaft.uniforms.uShut.value = s; r.k[1] = lerp(1, .012, s); } },
};
export function stage(room, post, shared) {
  const s = { floor: undefined, bump: .1, blur: 6, exp: [1, .4, -1, 2], shafts: true, ...(STAGES[room.name] || {}) }; shared.uReflOn.value.set(s.floor === undefined ? 0 : 1, s.floor || 0, s.bump, s.blur); post.mOut.uniforms.uExp.value.set(...s.exp); const u = post.mShaft.uniforms; u.uMode.value = 0; u.uShut.value = 0; u.uDust.value = 1; u.uGlowP.value.forEach(g => g.set(0, 0, 0, 0)); s.init?.(room, post, shared); const f = s.set; s.set = (d, t) => f?.(room, post, d, t, shared); return s;
}
