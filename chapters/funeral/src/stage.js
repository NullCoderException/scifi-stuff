// What is particular to each room on screen: floor, water, sky, air, exposure, and what its switch does.
import * as THREE from 'three';
import { V3, lerp, smooth, clamp } from './gl.js';
import { Sky, Water } from './sky.js';
const web = p => V3(p[0], p[2], -p[1]), Z = V3(0, 0, 1), FAR = V3(0, 0, -1);
const part = (r, n) => r.parts['P' + n], turn = (r, n, ax, a) => { const p = part(r, n); if (p) p.rotation[ax] = a; };
/** d is how far through switching off we are, 0..1; flip is how far the handle itself has moved, 0..1 */
export const STAGES = {
  hall: { floor: 0, bump: .10, blur: 7, exp: [1.0, .35, -1, 1.6], lamp: 30, len: 9, dust: 1,
    init(r, p) { const m = r.info.meta, u = p.mShaft.uniforms; u.uMode.value = 1; u.uSun.value.copy(web(m.sun)); u.uWin.value.copy(web(m.window.c)); u.uWinP.value.set(m.window.r, 0, 0, 0); u.uCol.value.set(1, .82, .62).multiplyScalar(.012); r.waveDir(0, Z, 10); r.waveDir(1, Z, 60); r.kinds({ way: 4 }); r.shaftCol = u.uCol.value.clone(); this.sky(V3(.30, .02, -.95), .30, V3(-.75, .45, .2), { spin: 1.7 }); },
    set(r, p, d) { r.front[0].x = lerp(-150, 14, smooth(0, .7, d)); r.k2[0] = 0; const s = smooth(.68, .98, d), u = p.mShaft.uniforms; u.uShut.value = s; r.k[1] = lerp(1, .004, Math.pow(s, .7)); const w = 13.6 * (1 - s); for (const [n, q] of [['shl', -1], ['shr', 1]]) { const o = part(r, n); if (o) o.position.x = q * w; } },
    flip(r, f) { turn(r, 'lever', 'x', -1.5 * f); } },
  street: { floor: 0, bump: .16, blur: 5, exp: [1.15, .3, -1, 1.7], lamp: 16, len: 10, fog: [.10, .055, .028, .0022], dust: .5,
    init(r) { r.waveDir(0, V3(0, -.55, 1).normalize(), 3); r.waveDir(1, Z, 8); r.kinds({ win: 1, way: 4 }); },
    set(r, p, d) { r.front[0].x = lerp(-175, 14, smooth(0, .86, d)); r.front[1].x = lerp(-175, 14, smooth(.25, .95, d)); r.k2[1] = .012; },
    flip(r, f) { turn(r, 'toggle', 'x', .5 * f); } },
  orchard: { exp: [1.05, .35, -1, 1.7], lamp: 20, len: 9, leaves: 1, dust: .8,
    init(r, p) { const u = p.mShaft.uniforms, s = web(r.info.meta.sun); u.uMode.value = 2; u.uSun.value.copy(s); u.uWin.value.set(6, 10.6, -57); u.uWinP.value.set(3.6, 57, 1.25, 3); u.uCol.value.set(1, .74, .42).multiplyScalar(.016); r.waveDir(0, FAR, 2); r.kinds({ way: 4 }); this.sky(V3(-.86, .10, -.50), .50, V3(-.62, .52, .58), { spin: 1.1 }); this.front = 0; },
    set(r, p, d) { r.front[0].x = lerp(-6, 122, smooth(0, .92, d)); r.k2[0] = 0; r.k[1] = lerp(1, .5, d); p.mShaft.uniforms.uShut.value = smooth(.3, .9, d); },
    flip(r, f) { turn(r, 'knife', 'z', 0); const k = part(r, 'knife'); if (k) k.rotation.set(0, 0, 1.25 * f); } },
  cistern: { exp: [.9, .35, -1.2, 1.8], lamp: 16, len: 12, shafts: true, fog: [.012, .040, .036, .010],
    init(r, p, sh) { const m = r.info.meta.water; r.u.uWater.value.set(m.z, 1, 1, 0); r.u.uAbsorb.value.set(...m.absorb); r.u.uCaus.value.set(1.1, .5, .10, 0); r.waveDir(0, FAR, 4); r.kinds({ way: 4 }); this.water = new Water(sh, r, m.z, 90, 125); r.scene.add(this.water.mesh); this.floor = m.z; sh.uReflOn.value.x = 0; this.wet = true; },
    set(r, p, d, t) { r.front[0].x = lerp(-8, 134, smooth(0, .94, d)); r.k2[0] = 0; const f = part(r, 'fish'); if (f) f.rotation.y = t * .16; turn(r, 'needle', 'z', lerp(-1.1, 2.35, smooth(.5, 1, d))); },
    flip(r, f) { turn(r, 'wheel', 'z', -f * Math.PI * 4); } },
  stacks: { exp: [1.25, .3, -1.4, 1.9], lamp: 9, len: 17, fog: [.050, .026, .010, .0085], dust: .8,
    init(r) { r.waveDir(0, V3(0, -1, 0), 5); r.kinds({ wall: 3, way: 4 }); r.glowOf('wall').x = 1.5; },
    set(r, p, d) { r.front[0].x = lerp(-95, 330, Math.pow(d, 1.35)); r.k2[0] = 0; },
    flip(r, f) { const c = part(r, 'chain'); if (c) { c.userData.y ??= c.position.y; c.position.y = c.userData.y - .07 * Math.sin(Math.min(1, f) * Math.PI); } } },
  bridge: { exp: [1.5, .3, -1, 2], lamp: 12, len: 6, boats: true,
    init(r) { r.waveDir(1, V3(1, 0, 0), 3); this.sky(V3(-.50, -.52, -.69), .62, V3(-.80, .10, -.59), { spin: 2.2, town: 1 }); },
    set(r, p, d) { r.front[1].x = lerp(-14, 14, smooth(0, .9, d)); r.k2[1] = 0; },
    flip(r, f) { turn(r, 'lever', 'z', -f * 2.25); } },
  cupboard: { exp: [1.35, .3, -1, 1.8], lamp: 2.4, len: 1, dust: .3,
    init(r) { r.k[0] = 1; }, set(r) { r.k[0] = 1; r.k[1] = 1; },
    flip(r, f) { turn(r, 'handle', 'z', lerp(.70, -.80, f)); } },
  outside: { exp: [1, .3, -1, 1.6], lamp: 0, len: 7, near: .05, far: 4000,
    init(r) { r.kinds({ win: 2 }); for (const n of ['win', 'glass', 'rose', 'bridge']) { const g = r.glowOf(n); g.y = 2; g.x *= 3.2; } r.k[0] = .30; r.k[1] = .75; r.waveDir(2, V3(1, 0, 0), 9); const s = web(r.info.meta.sun).negate(); this.sky(V3(.30, -.80, -.52), .92, s, { spin: .9, town: 1 }); },
    set(r, p, d) { const e = this.span || [-205, -205]; r.front[2].x = lerp(e[0], e[1], d); r.k[2] = 1; r.k2[2] = 0; }, flip() { } },
  skiff: { exp: [1, .3, -1, 1.6], lamp: 0, init() { }, set() { }, flip() { } },
};
export function stage(room, post, shared) {
  const s = { floor: undefined, bump: .1, blur: 6, exp: [1, .4, -1, 2], shafts: true, lamp: 5, len: 8, ...(STAGES[room.name] || {}) }; s.enter = () => { shared.uReflOn.value.set(s.floor === undefined ? 0 : 1, s.floor || 0, s.bump, s.blur); const u = post.mShaft.uniforms; u.uMode.value = 0; u.uShut.value = 0; u.uDust.value = 1; u.uGlowP.value.forEach(g => g.set(0, 0, 0, 0)); post.mOut.uniforms.uExp.value.set(...s.exp); }; s.enter();
  s.sky = (c, h, sun, o) => { s.skyBox = new Sky(); s.sky0 = [c.normalize(), h, sun, o]; s.skyBox.set(...s.sky0); room.scene.add(s.skyBox.mesh); }; if (s.fog) room.u.uFog.value.set(...s.fog);
  const init = s.init, set = s.set, flip = s.flip; init?.call(s, room, post, shared); s.set = (d, t = 0) => { set?.call(s, room, post, d, t, shared); }; s.flip = f => flip?.call(s, room, clamp(f)); s.flip(0); s.look = () => post.mOut.uniforms.uExp.value.set(...s.exp); s.look(); return s;
}
