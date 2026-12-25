// Puts the puppets back together and moves them. Angles are radians; the puppet faces the camera (+z) at yaw 0.
import * as THREE from 'three';
import { V3, surface, clamp, lerp } from './gl.js';
const J = { torso: [0, 0, 0], head: [0, .43, 0], uaL: [.142, .372, 0], uaR: [-.142, .372, 0], faL: [0, -.235, 0], faR: [0, -.235, 0], thL: [.072, 0, 0], thR: [-.072, 0, 0], shL: [0, -.33, 0], shR: [0, -.33, 0] }, UP = { head: 'torso', uaL: 'torso', uaR: 'torso', faL: 'uaL', faR: 'uaR', shL: 'thL', shR: 'thR' };
/** poses: [pitch, yaw, roll] a joint. Pitch forward is positive for the head and torso; arms and thighs swing forward with negative pitch. */
export const POSE = {
  stand: { uaL: [.02, 0, .10], uaR: [.02, 0, -.10], faL: [-.22, 0, 0], faR: [-.22, 0, 0] },
  lean: { torso: [.24, 0, 0], head: [.12, 0, 0], uaL: [-.62, 0, .24], uaR: [-.62, 0, -.24], faL: [-.30, 0, 0], faR: [-.30, 0, 0] },
  sit: { torso: [-.03, 0, 0], thL: [-1.50, 0, .06], thR: [-1.50, 0, -.06], shL: [1.42, 0, 0], shR: [1.42, 0, 0], uaL: [-.42, 0, .14], uaR: [-.42, 0, -.14], faL: [-.86, 0, -.2], faR: [-.86, 0, .2] },
  search: { torso: [.10, 0, 0], head: [.10, 0, 0], uaL: [.05, 0, .16], uaR: [-.75, 0, -.12], faL: [-1.5, 0, -.5], faR: [-2.1, 0, .3] },
  reach: { torso: [-.04, 0, 0], head: [-.22, 0, 0], uaL: [-2.0, 0, .12], uaR: [-1.9, 0, -.12], faL: [-.5, 0, 0], faR: [-.6, 0, 0] },
  carry: { uaL: [.05, 0, .12], uaR: [.04, 0, -.16], faL: [-.35, 0, 0], faR: [-.10, 0, 0] },
  jump: { torso: [-.10, 0, 0], head: [-.12, 0, 0], uaL: [-.9, 0, .85], uaR: [-.9, 0, -.85], faL: [-1.4, 0, 0], faR: [-1.4, 0, 0] },
};
export class Puppet {
  constructor(people, prefix, shared) {
    this.shared = shared; this.root = new THREE.Group(); this.body = new THREE.Group(); this.root.add(this.body); this.j = {}; this.a = {}; this.goal = {}; this.look = V3(); this.lookK = 0; this.t = Math.random() * 9; this.walk = 0; this.stride = 0; this.hop = 0; this.hopV = 0; this.mats = new Map(); this.meshes = [];
    for (const n in J) { const g = this.j[n] = new THREE.Group(); g.position.set(...J[n]); g.rotation.order = 'YXZ'; this.a[n] = V3(); this.goal[n] = V3(); }
    for (const n in J) { (UP[n] ? this.j[UP[n]] : this.body).add(this.j[n]); const p = people.parts['P' + prefix + n]; for (const m of [...p.children]) { m.position.set(0, 0, 0); m.frustumCulled = false; this.j[n].add(m); this.meshes.push(m); } }
    this.awake = [...this.j.head.children]; this.nap = [...(people.parts['P' + prefix + 'nap']?.children || [])]; for (const m of this.nap) { m.position.set(0, 0, 0); m.frustumCulled = false; m.visible = false; this.j.head.add(m); this.meshes.push(m); }
    this.hand = new THREE.Group(); this.hand.position.set(0, -.235, .01); this.j.faR.add(this.hand);
  }
  add(group) { const list = [...group.children]; for (const m of list) { m.position.set(0, 0, 0); m.frustumCulled = false; this.hand.add(m); this.meshes.push(m); } this.held = list; }
  /** only the head, with its eyes shut: the rest is under the covers */
  sleep(on) { this.meshes.forEach(m => { m.visible = !on && !this.nap.includes(m); }); this.nap.forEach(m => { m.visible = on; }); }
  hold(on) { this.held?.forEach(m => { m.visible = on; }); }
  /** move into a room: be lit by it */
  enter(room, pos, yaw, pose, snap = true) {
    let m = this.mats.get(room); if (!m) this.mats.set(room, m = surface('', this.shared, { ...room.u, uLmS: { value: V3(1, 1, 1) }, uDyn: { value: 1 } })); this.meshes.forEach(q => { q.material = m; }); room.scene.add(this.root); this.root.position.copy(pos); this.root.rotation.y = yaw; this.root.visible = true; this.set(pose, snap); this.lookK = 0; this.walk = 0; this.room = room; return this;
  }
  set(pose, snap) { this.pose = pose; const p = POSE[pose]; for (const n in J) { this.goal[n].set(...(p[n] || [0, 0, 0])); if (snap) this.a[n].copy(this.goal[n]); } this.sitK = pose === 'sit' ? 1 : 0; if (snap) this.sit = this.sitK; }
  jump() { this.hopV = 2.1; this.set('jump'); this.back = .75; }
  lookAt(p, k = 1) { if (p) this.look.copy(p); this.lookK = p ? k : 0; }
  update(dt, t) {
    const e = 1 - Math.exp(-dt * (this.pose === 'jump' ? 16 : 5)), s = Math.sin; this.t += dt; const T = this.t; this.sit = lerp(this.sit ?? 0, this.sitK || 0, e); if (this.back && (this.back -= dt) <= 0) { this.back = 0; this.set(this.after || 'stand'); }
    this.hopV -= 7.5 * dt; this.hop = Math.max(0, this.hop + this.hopV * dt); if (this.hop === 0) this.hopV = Math.max(this.hopV, 0);
    for (const n in J) { this.a[n].lerp(this.goal[n], e); this.j[n].rotation.set(this.a[n].x, this.a[n].y, this.a[n].z); }
    this.j.torso.rotation.x += .012 * s(T * 1.5); this.j.torso.rotation.z += .010 * s(T * .53); this.j.head.rotation.z += .025 * s(T * .37 + 1); this.j.uaL.rotation.x += .02 * s(T * .9); this.j.uaR.rotation.x += .02 * s(T * .8 + 2);
    this.body.position.y = lerp(.735, .47, this.sit) + this.hop + .003 * s(T * 1.5);
    this.w = lerp(this.w || 0, this.walk, 1 - Math.exp(-dt * 6)); if (this.w > .01) { this.stride += dt * 5.6 * this.w; const q = s(this.stride), w = this.w; this.j.thL.rotation.x += -.46 * q * w; this.j.thR.rotation.x += .46 * q * w; this.j.shL.rotation.x += (.18 + .55 * Math.max(0, -Math.cos(this.stride))) * w * .8; this.j.shR.rotation.x += (.18 + .55 * Math.max(0, Math.cos(this.stride))) * w * .8; this.j.uaL.rotation.x += .34 * q * w; this.j.uaR.rotation.x += -.10 * q * w; this.body.position.y += -.018 + .022 * Math.abs(Math.cos(this.stride)) * w; this.j.torso.rotation.x += .05 * w; this.j.torso.rotation.z += .03 * q * w; }
    // look at something, within what a neck can do
    if (this.lookK > 0) { this.root.updateMatrixWorld(true); const h = this.j.head.getWorldPosition(V3()); h.y += .15; const d = this.look.clone().sub(h), yaw = this.root.rotation.y + this.j.torso.rotation.y; const a = ((Math.atan2(d.x, d.z) - yaw + 9.42478) % 6.28319) - 3.14159, p = -Math.atan2(d.y, Math.hypot(d.x, d.z)); this.hy = lerp(this.hy || 0, clamp(a, -1.0, 1.0) * this.lookK, 1 - Math.exp(-dt * 3.5)); this.hp = lerp(this.hp || 0, clamp(p - this.a.torso.x, -.55, .6) * this.lookK, 1 - Math.exp(-dt * 3.5)); } else { this.hy = (this.hy || 0) * Math.exp(-dt * 3); this.hp = (this.hp || 0) * Math.exp(-dt * 3); }
    this.j.head.rotation.y += this.hy + .05 * s(T * .41); this.j.head.rotation.x += this.hp + .02 * s(T * .63);
  }
}
